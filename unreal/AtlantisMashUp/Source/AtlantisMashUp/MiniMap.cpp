#include "MiniMap.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/SBoxPanel.h"

#include "MobSpots.h"
#include "WalkMap.h"
#include "GameMaps.h"
#include "ServerLink.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SLeafWidget.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr float MapSize = 25600.f;   // 256 tiles of 1 m, centred on the world origin
	constexpr float ViewSize = 4000.f;   // the small map shows 40 m around the hero
	constexpr float WidgetSize = 180.f;  // the small map
	constexpr int32 PictureSize = 2048;  // the longer side of the picture

	// What the picture covers, seen the way the game camera looks: its top left corner (right, up)
	// and its size (width, height). Set when the level is photographed.
	FVector2D FrameCorner(-MapSize / 2, MapSize / 2);
	FVector2D FrameSize(MapSize, MapSize);

	/** The part of the level that has something in it, inside the 256 tiles the server knows. */
	void FrameLevel(UWorld& World, float Yaw)
	{
		const FRotator Turn(0.f, -Yaw, 0.f);
		const FBox2D Playable(FVector2D(-MapSize / 2, -MapSize / 2), FVector2D(MapSize / 2, MapSize / 2));
		FBox2D Seen(ForceInit);
		for (TActorIterator<AActor> It(&World); It; ++It)
		{
			if (It->IsHidden() || It->IsA<APawn>())
			{
				continue;
			}
			It->ForEachComponent<UStaticMeshComponent>(false, [&](const UStaticMeshComponent* Mesh)
			{
				const FBox Box = Mesh->Bounds.GetBox();
				const FVector2D Min(FMath::Max(Box.Min.X, Playable.Min.X), FMath::Max(Box.Min.Y, Playable.Min.Y));
				const FVector2D Max(FMath::Min(Box.Max.X, Playable.Max.X), FMath::Min(Box.Max.Y, Playable.Max.Y));
				// Only what the hero can stand on or walk into: not the sky dome or decorations.
				const bool bSolid = Mesh->IsQueryCollisionEnabled() && Mesh->GetCollisionResponseToChannel(ECC_Visibility) == ECR_Block;
				if (!bSolid || !Mesh->IsVisible() || Min.X >= Max.X || Min.Y >= Max.Y)
				{
					return;
				}
				for (const FVector2D& Corner : { Min, Max, FVector2D(Min.X, Max.Y), FVector2D(Max.X, Min.Y) })
				{
					const FVector At = Turn.RotateVector(FVector(Corner.X, Corner.Y, 0));
					Seen += FVector2D(At.Y, At.X); // right, up
				}
			});
		}
		if (!Seen.bIsValid)
		{
			Seen = FBox2D(FVector2D(-MapSize / 2, -MapSize / 2), FVector2D(MapSize / 2, MapSize / 2));
		}
		const FVector2D Size = Seen.GetSize() * 1.04; // a thin margin
		FrameSize = FVector2D(FMath::Max(Size.X, 1000.0), FMath::Max(Size.Y, 1000.0));
		FrameCorner = FVector2D(Seen.GetCenter().X - FrameSize.X / 2, Seen.GetCenter().Y + FrameSize.Y / 2);
	}

	// The same rules the hero's own step uses (StepNext in BP_TopDownCharacter).
	constexpr float TileCm = 100.f;
	constexpr float CapsuleRadius = 35.f, CapsuleHalfHeight = 70.f, FootToCentre = 98.f;
	constexpr int32 MostTilesSearched = 20000; // keeps a tap on an unreachable spot from freezing the game

	/** Can the hero step from one tile to a neighbour? Z is its height there, and becomes the height at To. */
	bool CanStep(const UWorld& World, const FCollisionQueryParams& Params, FIntPoint From, FIntPoint To, float& Z)
	{
		if (FMath::Abs(To.X) > 127 || FMath::Abs(To.Y) > 127)
		{
			return false;
		}
		// the walk map too, or the way leads over tiles the hero then refuses, and it stops at their edge
		const APlayerController* Player = World.GetFirstPlayerController();
		if (Player && UWalkMapLibrary::IsStepBlocked(Player->GetPawn(), From.X, From.Y, To.X, To.Y))
		{
			return false;
		}
		const FVector A(From.X * TileCm, From.Y * TileCm, Z), Over(To.X * TileCm, To.Y * TileCm, Z);
		FHitResult Floor, Wall;
		if (!World.LineTraceSingleByChannel(Floor, Over + FVector(0, 0, 300), Over - FVector(0, 0, 600), ECC_Visibility, Params))
		{
			return false;
		}
		const FVector B(Over.X, Over.Y, Floor.ImpactPoint.Z + FootToCentre);
		if (FMath::Abs(B.Z - Z) > FVector::Dist2D(A, B) * 0.85f
			|| World.SweepSingleByChannel(Wall, A, B, FQuat::Identity, ECC_Visibility,
				FCollisionShape::MakeCapsule(CapsuleRadius, CapsuleHalfHeight), Params))
		{
			return false;
		}
		Z = B.Z;
		return true;
	}

	/** Would a single order get there? The hero goes diagonally first, then straight. */
	bool Walkable(const UWorld& World, const FCollisionQueryParams& Params, FIntPoint From, FIntPoint To, float Z)
	{
		while (From != To)
		{
			const FIntPoint Next(From.X + FMath::Sign(To.X - From.X), From.Y + FMath::Sign(To.Y - From.Y));
			if (!CanStep(World, Params, From, Next, Z))
			{
				return false;
			}
			From = Next;
		}
		return true;
	}

	/** Corner tiles of a way around walls. If Goal cannot be reached, leads as close to it as it can. */
	TArray<FIntPoint> FindRoute(const UWorld& World, const APawn& Hero, FIntPoint Start, FIntPoint Goal)
	{
		struct FNode { float Cost; float Z; FIntPoint From; bool bDone; };
		struct FOpen { float Score; FIntPoint Tile; };
		auto Cheaper = [](const FOpen& A, const FOpen& B) { return A.Score < B.Score; };
		auto Distance = [](FIntPoint A, FIntPoint B)
		{
			const int32 X = FMath::Abs(A.X - B.X), Y = FMath::Abs(A.Y - B.Y);
			return FMath::Max(X, Y) + 0.4142f * FMath::Min(X, Y);
		};
		FCollisionQueryParams Params;
		Params.AddIgnoredActor(&Hero);

		TMap<FIntPoint, FNode> Nodes;
		TArray<FOpen> Open;
		Nodes.Add(Start, { 0.f, static_cast<float>(Hero.GetActorLocation().Z), Start, false });
		Open.HeapPush({ Distance(Start, Goal), Start }, Cheaper);
		FIntPoint Closest = Start;
		for (int32 Searched = 0; Open.Num() && Searched < MostTilesSearched && Closest != Goal; )
		{
			FOpen Best;
			Open.HeapPop(Best, Cheaper);
			FNode& Node = Nodes[Best.Tile];
			if (Node.bDone)
			{
				continue;
			}
			Node.bDone = true;
			++Searched;
			if (Distance(Best.Tile, Goal) < Distance(Closest, Goal))
			{
				Closest = Best.Tile;
			}
			const float Cost = Node.Cost, Height = Node.Z; // Node moves when the map grows
			for (int32 DX = -1; DX <= 1; ++DX)
			{
				for (int32 DY = -1; DY <= 1; ++DY)
				{
					const FIntPoint Next = Best.Tile + FIntPoint(DX, DY);
					const float NextCost = Cost + (DX && DY ? 1.4142f : 1.f);
					const FNode* Known = Nodes.Find(Next);
					float Z = Height;
					if ((!DX && !DY) || (Known && (Known->bDone || Known->Cost <= NextCost))
						|| !CanStep(World, Params, Best.Tile, Next, Z))
					{
						continue;
					}
					Nodes.Add(Next, { NextCost, Z, Best.Tile, false });
					Open.HeapPush({ NextCost + 1.001f * Distance(Next, Goal), Next }, Cheaper);
				}
			}
		}

		TArray<FIntPoint> Path;
		for (FIntPoint Tile = Closest; Tile != Start; Tile = Nodes[Tile].From)
		{
			Path.Insert(Tile, 0);
		}
		// Keep only the corners: from each one, the farthest tile that a single order reaches.
		TArray<FIntPoint> Corners;
		FIntPoint At = Start;
		for (int32 I = 0; I < Path.Num(); )
		{
			int32 Far = I;
			while (Far + 1 < Path.Num() && Walkable(World, Params, At, Path[Far + 1], Nodes[At].Z))
			{
				++Far;
			}
			At = Path[Far];
			Corners.Add(At);
			I = Far + 1;
		}
		return Corners;
	}

	bool ReadHero(const APawn& Hero, const TCHAR* Name, int32& Out)
	{
		const FIntProperty* Property = FindFProperty<FIntProperty>(Hero.GetClass(), Name);
		if (Property)
		{
			Out = Property->GetPropertyValue_InContainer(&Hero);
		}
		return Property != nullptr;
	}

	/** The same order a tap on the ground gives; the server link notices it by itself. */
	void Order(APawn& Hero, FIntPoint Tile)
	{
		struct { int32 X; int32 Y; } Params{ Tile.X, Tile.Y };
		UFunction* Event = Hero.FindFunction(TEXT("GridOrder"));
		if (Event && Event->ParmsSize == sizeof(Params))
		{
			Hero.ProcessEvent(Event, &Params);
		}
	}

	/** Draws the map: the small one in the corner, or the whole level. */
	class SMapView : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SMapView) : _Big(false) {}
			SLATE_ARGUMENT(bool, Big)
			SLATE_ATTRIBUTE(float, Opacity)
			SLATE_EVENT(FSimpleDelegate, OnOpen)
			SLATE_ARGUMENT(TFunction<void(FVector2D)>, OnPick)
			SLATE_ARGUMENT(TFunction<bool(FVector2D&)>, Target)
		SLATE_END_ARGS()

		/**
		 * The mark of a place with monsters: a skull on a disc. Mob: red. Elite: purple with a gold ring. Boss: larger,
		 * black with a red ring.
		 */
		static void Skull(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geometry, FVector2D At, int32 Tier, float Size)
		{
			static const FSlateRoundedBoxBrush Dot(FLinearColor::White, 32.f, FVector2f(64.f, 64.f));
			auto Oval = [&](FVector2D Centre, FVector2D Half, FLinearColor Color, int32 On)
			{
				const FVector2D All = Half * 2.0;
				const FSlateRoundedBoxBrush Round(FLinearColor::White, FMath::Min(Half.X, Half.Y), FVector2f(All));
				FSlateDrawElement::MakeBox(Out, On, Geometry.ToPaintGeometry(FVector2f(All), FSlateLayoutTransform(FVector2f(Centre - Half))),
					&Round, ESlateDrawEffect::None, Color);
			};
			const float R = Size * (Tier >= 2 ? 1.4f : 1.f);
			const FLinearColor Ground = Tier >= 2 ? FLinearColor(0.02f, 0.f, 0.f) : Tier == 1 ? FLinearColor(0.2f, 0.02f, 0.45f) : FLinearColor(0.6f, 0.02f, 0.01f);
			const FLinearColor Ring = Tier >= 2 ? FLinearColor(0.9f, 0.04f, 0.02f) : Tier == 1 ? FLinearColor(1.f, 0.65f, 0.1f) : FLinearColor(0.03f, 0.f, 0.f);
			const FLinearColor Bone(0.9f, 0.86f, 0.72f);
			Oval(At, FVector2D(R, R), Ring, Layer);
			Oval(At, FVector2D(R, R) * 0.82, Ground, Layer + 1);
			Oval(At + FVector2D(0, -0.10) * R, FVector2D(0.52, 0.45) * R, Bone, Layer + 2);
			Oval(At + FVector2D(0, 0.30) * R, FVector2D(0.28, 0.24) * R, Bone, Layer + 2);
			Oval(At + FVector2D(-0.22, -0.08) * R, FVector2D(0.15, 0.16) * R, Ground, Layer + 3);
			Oval(At + FVector2D(0.22, -0.08) * R, FVector2D(0.15, 0.16) * R, Ground, Layer + 3);
		}

		TWeakObjectPtr<UMiniMap> Owner;
		const FSlateBrush* Picture = nullptr;

		void Construct(const FArguments& Args)
		{
			bBig = Args._Big;
			Opacity = Args._Opacity;
			OnOpen = Args._OnOpen;
			OnPick = Args._OnPick;
			Target = Args._Target;
		}

		/** The size comes from whoever holds the map: it follows the screen. */
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(100.f, 100.f); }

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override { return Tap(Geometry, Event); }
		virtual FReply OnMouseButtonDoubleClick(const FGeometry& Geometry, const FPointerEvent& Event) override { return Tap(Geometry, Event); }
		virtual FReply OnTouchStarted(const FGeometry& Geometry, const FPointerEvent& Event) override { return Tap(Geometry, Event); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
			auto Box = [&](FVector2D At, FVector2D Size, const FSlateBrush* Brush, FLinearColor Color, ESlateDrawEffect Effect, int32 On)
			{
				FSlateDrawElement::MakeBox(Out, On, Geometry.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(At))), Brush, Effect, Color);
			};
			const float Alpha = Opacity.Get(1.f);
			const bool bSolid = Alpha >= 1.f;
			if (bSolid)
			{
				Box(FVector2D::ZeroVector, FVector2D(Geometry.GetLocalSize()), White, FLinearColor(0.02f, 0.03f, 0.04f, 0.85f), ESlateDrawEffect::None, Layer);
			}

			FVector2D Uv, Forward;
			FString Label;
			if (!Owner.IsValid() || !Picture || !Owner->Locate(Uv, Forward, Label))
			{
				return Layer;
			}

			// The small map is a square with a line of text under it.
			const FVector2D Inner = bBig ? FVector2D(Geometry.GetLocalSize()) - FVector2D(4, 4) : FVector2D(WidgetSize - 4.f, WidgetSize - 4.f);
			if (Inner.X <= 0 || Inner.Y <= 0)
			{
				return Layer;
			}
			FVector2D Middle = FVector2D(2, 2) + Inner / 2;
			if (bBig)
			{
				// Everything in the level, stretched to the screen's shape whatever its own size is.
				Forward = (Forward * Inner / FrameSize).GetSafeNormal();
				Box(FVector2D(2, 2), Inner, Picture, FLinearColor(1, 1, 1, Alpha), ESlateDrawEffect::IgnoreTextureAlpha, Layer + 1);
				Middle = FVector2D(2, 2) + Uv * Inner;
				FVector2D Goal;
				if (Target && Target(Goal))
				{
					Box(FVector2D(2, 2) + Goal * Inner - FVector2D(5, 5), FVector2D(10, 10), White, FLinearColor(0.1f, 0.85f, 0.25f), ESlateDrawEffect::None, Layer + 2);
				}
			}
			else
			{
				// The part of the picture around the hero; past the edge of the map it stays dark.
				const FVector2D Half = FVector2D(ViewSize / 2, ViewSize / 2) / FrameSize;
				const FVector2D From = Uv - Half, To = Uv + Half;
				const FVector2D A(FMath::Clamp(From.X, 0.0, 1.0), FMath::Clamp(From.Y, 0.0, 1.0));
				const FVector2D B(FMath::Clamp(To.X, 0.0, 1.0), FMath::Clamp(To.Y, 0.0, 1.0));
				if (B.X > A.X && B.Y > A.Y)
				{
					FSlateBrush Part = *Picture;
					Part.SetUVRegion(FBox2f(FVector2f(A), FVector2f(B)));
					Box(FVector2D(2, 2) + (A - From) / (Half * 2) * Inner, (B - A) / (Half * 2) * Inner, &Part, FLinearColor::White,
						ESlateDrawEffect::IgnoreTextureAlpha, Layer + 1);
				}
			}

			// Where monsters live. The big map also says what and how strong.
			for (const MobSpots::FSpot& Spot : MobSpots::All)
			{
				FVector2D SpotUv;
				if (Spot.MapId != MobSpots::CurrentMap || !Owner->Place(FVector(Spot.Tile.X * 100.0, Spot.Tile.Y * 100.0, 0.0), SpotUv))
				{
					continue;
				}
				const FVector2D At = bBig ? FVector2D(2, 2) + SpotUv * Inner
					: Middle + (SpotUv - Uv) * FrameSize / ViewSize * Inner;
				if (At.X < 10 || At.Y < 10 || At.X > Inner.X - 6 || At.Y > Inner.Y - 6)
				{
					continue;
				}
				Skull(Out, Layer + 2, Geometry, At, Spot.Tier, bBig ? 13.f : 8.f);
				if (bBig)
				{
					const TCHAR* Kind = Spot.Tier >= 2 ? TEXT("BOSS ") : Spot.Tier == 1 ? TEXT("ELITE ") : TEXT("");
					const FString Text = FString::Printf(TEXT("%s%d+ LVL"), Kind, Spot.MinLevel);
					FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 11);
					Font.OutlineSettings.OutlineSize = 2;
					FSlateDrawElement::MakeText(Out, Layer + 6,
						Geometry.ToPaintGeometry(FVector2f(120.f, 18.f), FSlateLayoutTransform(FVector2f(At + FVector2D(-34.0, 17.0)))),
						Text, Font, ESlateDrawEffect::None, FLinearColor(1.f, 0.9f, 0.75f));
				}
			}

			// The hero: an arrow.
			const FVector2D Side(-Forward.Y, Forward.X);
			const TArray<FVector2D> Arrow = { Middle + Forward * 9, Middle - Forward * 6 + Side * 6, Middle - Forward * 2,
				Middle - Forward * 6 - Side * 6, Middle + Forward * 9 };
			FSlateDrawElement::MakeLines(Out, Layer + 7, Geometry.ToPaintGeometry(), Arrow, ESlateDrawEffect::None, FLinearColor::Black, true, 5.f);
			FSlateDrawElement::MakeLines(Out, Layer + 8, Geometry.ToPaintGeometry(), Arrow, ESlateDrawEffect::None, FLinearColor(1.f, 0.85f, 0.1f), true, 2.5f);

			FSlateDrawElement::MakeText(Out, Layer + 3,
				Geometry.ToPaintGeometry(FVector2f(Inner.X - 8.f, 18.f), FSlateLayoutTransform(FVector2f(6.f, bBig ? 6.f : WidgetSize + 1.f))),
				Label, FCoreStyle::GetDefaultFontStyle("Regular", bBig ? 12 : 10), ESlateDrawEffect::None, FLinearColor::White);
			return Layer + 8;
		}

		virtual bool ComputeVolatility() const override { return true; } // repainted every frame

	private:
		FReply Tap(const FGeometry& Geometry, const FPointerEvent& Event)
		{
			if (!bBig)
			{
				OnOpen.ExecuteIfBound();
			}
			else if (OnPick)
			{
				const FVector2D Inner = FVector2D(Geometry.GetLocalSize()) - FVector2D(4, 4);
				const FVector2D At = FVector2D(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
				OnPick((At - FVector2D(2, 2)) / Inner);
			}
			return FReply::Handled(); // the ground under the map must not get this tap
		}

		bool bBig = false;
		TAttribute<float> Opacity;
		FSimpleDelegate OnOpen;
		TFunction<void(FVector2D)> OnPick;
		TFunction<bool(FVector2D&)> Target;
	};

	/** A round close button, big enough for a thumb: a dark disc with a light ring and an X drawn from two bars. */
	class SCloseButton : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SCloseButton) {}
			SLATE_EVENT(FSimpleDelegate, OnClose)
		SLATE_END_ARGS()

		static constexpr float Size = 104.f;     // twice as big as it was
		FSimpleDelegate OnClose;
		bool bDown = false;

		void Construct(const FArguments& Args) { OnClose = Args._OnClose; }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Size, Size); }

		virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { bDown = true; return FReply::Handled().CaptureMouse(AsShared()); }
		virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override { return Release(Geometry, Event); }
		virtual FReply OnTouchStarted(const FGeometry&, const FPointerEvent&) override { bDown = true; return FReply::Handled().CaptureMouse(AsShared()); }
		virtual FReply OnTouchEnded(const FGeometry& Geometry, const FPointerEvent& Event) override { return Release(Geometry, Event); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			static const FSlateRoundedBoxBrush Disc(FLinearColor::White, Size / 2.f, FLinearColor(0.75f, 0.8f, 0.85f, 1.f), 4.f, FVector2f(Size, Size));
			static const FSlateRoundedBoxBrush Bar(FLinearColor::White, 4.f, FVector2f(8.f, 8.f));
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Size, Size), FSlateLayoutTransform()), &Disc,
				ESlateDrawEffect::None, bDown ? FLinearColor(0.55f, 0.12f, 0.12f, 0.95f) : FLinearColor(0.04f, 0.06f, 0.08f, 0.9f));
			// The X: two bars, turned a quarter eighth either way, crossing in the middle.
			const float Length = 44.f, Thick = 8.f;
			for (const float Degrees : { 45.f, -45.f })
			{
				FSlateDrawElement::MakeRotatedBox(Out, Layer + 1,
					Geometry.ToPaintGeometry(FVector2f(Length, Thick), FSlateLayoutTransform(FVector2f((Size - Length) / 2.f, (Size - Thick) / 2.f))),
					&Bar, ESlateDrawEffect::None, FMath::DegreesToRadians(Degrees), TOptional<FVector2f>(), FSlateDrawElement::RelativeToElement, FLinearColor::White);
			}
			return Layer + 2;
		}

	private:
		FReply Release(const FGeometry& Geometry, const FPointerEvent& Event)
		{
			const bool bInside = Geometry.IsUnderLocation(Event.GetScreenSpacePosition());
			bDown = false;
			if (bInside) { OnClose.ExecuteIfBound(); }
			return FReply::Handled().ReleaseMouseCapture();
		}
	};

	/**
	 * A sliding switch with two labels, Tap on the left and Ghost on the right: a pill whose knob glides over to the
	 * chosen side. A tap anywhere on it flips it.
	 */
	class SModeSwitch : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SModeSwitch) {}
			SLATE_ARGUMENT(TFunction<bool()>, IsRight)
			SLATE_ARGUMENT(TFunction<void()>, OnFlip)
		SLATE_END_ARGS()

		static constexpr float Width = 128.f, Height = 44.f;
		TFunction<bool()> IsRight;
		TFunction<void()> OnFlip;
		float Position = 0.f; // 0 left, 1 right: the knob glides

		void Construct(const FArguments& Args) { IsRight = Args._IsRight; OnFlip = Args._OnFlip; }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Width, Height); }

		virtual void Tick(const FGeometry&, const double, const float DeltaTime) override
		{
			const float Goal = IsRight && IsRight() ? 1.f : 0.f;
			Position = FMath::FInterpConstantTo(Position, Goal, DeltaTime, 7.f);
		}

		virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { Flip(); return FReply::Handled(); }
		virtual FReply OnTouchStarted(const FGeometry&, const FPointerEvent&) override { Flip(); return FReply::Handled(); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			static const FSlateRoundedBoxBrush Track(FLinearColor::White, Height / 2.f, FLinearColor(0.75f, 0.8f, 0.85f, 1.f), 2.f, FVector2f(Width, Height));
			static const FSlateRoundedBoxBrush Knob(FLinearColor::White, (Height - 8.f) / 2.f, FVector2f(Width / 2.f - 4.f, Height - 8.f));
			const float Eased = Position * Position * (3.f - 2.f * Position);
			const bool bRight = IsRight && IsRight();
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Width, Height), FSlateLayoutTransform()), &Track,
				ESlateDrawEffect::None, FLinearColor(0.04f, 0.06f, 0.08f, 0.9f));
			const FLinearColor Left(0.15f, 0.55f, 0.85f, 1.f), Right(0.55f, 0.45f, 0.85f, 1.f);
			FSlateDrawElement::MakeBox(Out, Layer + 1,
				Geometry.ToPaintGeometry(FVector2f(Width / 2.f - 4.f, Height - 8.f), FSlateLayoutTransform(FVector2f(4.f + Eased * (Width / 2.f), 4.f))),
				&Knob, ESlateDrawEffect::None, FMath::Lerp(Left, Right, Eased));
			const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 12);
			TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
			auto Label = [&](const TCHAR* Text, float CenterX, bool bOn)
			{
				const FVector2D Size = Measure->Measure(Text, Font);
				FSlateDrawElement::MakeText(Out, Layer + 2,
					Geometry.ToPaintGeometry(FVector2f(Size), FSlateLayoutTransform(FVector2f(CenterX - Size.X / 2.f, (Height - Size.Y) / 2.f))),
					Text, Font, ESlateDrawEffect::None, bOn ? FLinearColor::White : FLinearColor(0.6f, 0.65f, 0.7f));
			};
			Label(TEXT("Tap"), Width * 0.25f, !bRight);
			Label(TEXT("Ghost"), Width * 0.75f, bRight);
			return Layer + 3;
		}

	private:
		void Flip() { if (OnFlip) { OnFlip(); } }
	};

	/**
	 * Small map, big map (tap to walk) or ghost map (see-through, taps go to the ground), and the
	 * buttons between them. It also walks the hero along the corners of a tapped route.
	 */
	class SMiniMapRoot : public SCompoundWidget
	{
	public:
		enum class EMode : uint8 { Small, Big, Ghost };

		SLATE_BEGIN_ARGS(SMiniMapRoot) {}
		SLATE_END_ARGS()

		/** Tab: opens the big map, and closes it again. */
		void Toggle() { Mode = Mode == EMode::Small ? EMode::Big : EMode::Small; }

		void Construct(const FArguments&, UMiniMap* InOwner, const FSlateBrush* Picture)
		{
			Owner = InOwner;
			SetVisibility(EVisibility::SelfHitTestInvisible);

			TSharedRef<SMapView> Small = SNew(SMapView).OnOpen(FSimpleDelegate::CreateLambda([this]() { Mode = EMode::Big; }));
			TSharedRef<SMapView> Big = SNew(SMapView).Big(true)
				.Opacity_Lambda([this]() { return Mode == EMode::Ghost ? 0.35f : 0.85f; })
				.OnPick([this](FVector2D Uv) { WalkTo(Uv); })
				.Target([this](FVector2D& Out) { Out = TargetUv; return Route.Num() > 0; });
			Small->Owner = Big->Owner = InOwner;
			Small->Picture = Big->Picture = Picture;

			TSharedRef<SVerticalBox> Destinations = SNew(SVerticalBox);
			for (const GameMaps::FDestination& Map : GameMaps::All)
			{
				Destinations->AddSlot().AutoHeight().Padding(0, 0, 0, 3)
				[
					SNew(SButton).ContentPadding(8)
					.IsEnabled_Lambda([this]() { const UServerLink* Server = Link(); return Server && Server->CanTravel(); })
					.OnClicked_Lambda([this, Id = Map.Id]()
					{
						if (UServerLink* Server = Link(); Server && Server->TravelToMap(Id))
						{
							Route.Reset();
							bDestinations = false;
						}
						return FReply::Handled();
					})
					[ SNew(STextBlock).Text(FText::FromString(Map.Label)) ]
				];
			}
			ChildSlot
			[
				SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
				+ SOverlay::Slot().Padding(20.f, 20.f, 20.f + SCloseButton::Size + 12.f, 20.f) // the buttons sit in a column at the right
				[
					SNew(SBox)
					.Visibility_Lambda([this]()
					{
						return Mode == EMode::Small ? EVisibility::Collapsed
							: Mode == EMode::Big ? EVisibility::SelfHitTestInvisible : EVisibility::HitTestInvisible;
					})
					[ Big ]
				]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 20.f, 20.f, 0.f)
				[
					SNew(SVerticalBox)
					.Visibility_Lambda([this]() { return Mode == EMode::Small ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
					+ SVerticalBox::Slot().AutoHeight()
					[ SNew(SBox).WidthOverride(WidgetSize).HeightOverride(WidgetSize + 18.f) [ Small ] ]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 0)
					[
						// the quest: what it is and how far, then [Info] [Auto]
						SNew(SBox).WidthOverride(WidgetSize)
						.Visibility_Lambda([this]() { const UServerLink* Server = Link(); return Server && Server->HasQuestLine() ? EVisibility::Visible : EVisibility::Collapsed; })
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()
							[
								SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.8f)).Padding(5)
								[
									SNew(STextBlock).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Regular", 10))
									.ColorAndOpacity(FLinearColor(0.94f, 0.77f, 0.43f))
									.Text_Lambda([this]() { const UServerLink* Server = Link(); return Server ? Server->QuestLabel() : FText(); })
								]
							]
							+ SVerticalBox::Slot().AutoHeight().Padding(0, 3, 0, 0)
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 2, 0)
								[
									SNew(SButton).HAlign(HAlign_Center).ContentPadding(5).IsFocusable(false)
									.OnClicked_Lambda([this]() { if (UServerLink* Server = Link()) { Server->ShowQuestInfo(); } return FReply::Handled(); })
									[ SNew(STextBlock).Text(FText::FromString(TEXT("Info"))) ]
								]
								+ SHorizontalBox::Slot().FillWidth(1).Padding(2, 0, 0, 0)
								[
									SNew(SButton).HAlign(HAlign_Center).ContentPadding(5).IsFocusable(false)
									.ButtonColorAndOpacity_Lambda([this]() { const UServerLink* Server = Link(); return Server && Server->IsAuto() ? FLinearColor(0.2f, 0.8f, 0.3f) : FLinearColor::White; })
									.OnClicked_Lambda([this]() { if (UServerLink* Server = Link()) { Server->SetAuto(!Server->IsAuto()); } return FReply::Handled(); })
									[
										SNew(STextBlock).Text_Lambda([this]() { const UServerLink* Server = Link(); return FText::FromString(Server && Server->IsAuto() ? TEXT("Auto: ON") : TEXT("Auto")); })
									]
								]
							]
						]
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)
					[
						SNew(SButton).HAlign(HAlign_Center).ContentPadding(7)
						.Visibility_Lambda([this]() { return Link() ? EVisibility::Visible : EVisibility::Collapsed; })
						.OnClicked_Lambda([this]() { bDestinations = !bDestinations; return FReply::Handled(); })
						[ SNew(STextBlock).Text(FText::FromString(TEXT("Destinations"))) ]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBorder).Padding(5)
						.Visibility_Lambda([this]() { return bDestinations ? EVisibility::Visible : EVisibility::Collapsed; })
						[ Destinations ]
					]
				]
				+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 20.f, 20.f, 0.f)
				[
					// Close on top, the mode switch under it. The switch is wider than the button: it hangs to the left.
					SNew(SVerticalBox)
					.Visibility_Lambda([this]() { return Mode == EMode::Small ? EVisibility::Collapsed : EVisibility::SelfHitTestInvisible; })
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right)
					[ SNew(SCloseButton).OnClose(FSimpleDelegate::CreateLambda([this]() { Mode = EMode::Small; })) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0.f, 12.f, 0.f, 0.f)
					[
						SNew(SModeSwitch)
						.IsRight([this]() { return Mode == EMode::Ghost; })
						.OnFlip([this]() { Mode = Mode == EMode::Ghost ? EMode::Big : EMode::Ghost; })
					]
				]
			];
		}

		virtual void Tick(const FGeometry&, const double, const float) override
		{
			if (!Route.Num())
			{
				return;
			}
			APawn* Hero = CurrentHero();
			int32 X = 0, Y = 0, GoalX = 0, GoalY = 0;
			if (!Hero || Hero != Walker.Get() || !ReadHero(*Hero, TEXT("TileX"), X) || !ReadHero(*Hero, TEXT("TileY"), Y)
				|| !ReadHero(*Hero, TEXT("GoalX"), GoalX) || !ReadHero(*Hero, TEXT("GoalY"), GoalY)
				|| FIntPoint(GoalX, GoalY) != Route[0]) // a new order, a correction or a wall ends the route
			{
				Route.Reset();
				return;
			}
			if (FIntPoint(X, Y) == Route[0]) // ordered as the corner is reached, so the walk does not pause
			{
				Route.RemoveAt(0);
				if (Route.Num())
				{
					Order(*Hero, Route[0]);
				}
			}
		}

	private:
		UServerLink* Link() const
		{
			UGameInstance* Game = Owner.IsValid() ? Owner->GetGameInstance() : nullptr;
			return Game ? Game->GetSubsystem<UServerLink>() : nullptr;
		}

		APawn* CurrentHero() const
		{
			const UWorld* World = Owner.IsValid() && Owner->GetGameInstance() ? Owner->GetGameInstance()->GetWorld() : nullptr;
			const APlayerController* Controller = World ? World->GetFirstPlayerController() : nullptr;
			return Controller ? Controller->GetPawn() : nullptr;
		}

	public:
		/** A tile instead of a spot on the picture (auto mode). */
		void WalkToTile(FIntPoint Goal)
		{
			APawn* Hero = CurrentHero();
			int32 X = 0, Y = 0;
			if (!Hero || !ReadHero(*Hero, TEXT("TileX"), X) || !ReadHero(*Hero, TEXT("TileY"), Y)) { return; }
			Route = FindRoute(*Hero->GetWorld(), *Hero, FIntPoint(X, Y), Goal);
			Walker = Hero;
			FVector2D Uv;
			TargetUv = Owner.IsValid() && Owner->Place(FVector(Goal.X * 100.0, Goal.Y * 100.0, 0.0), Uv) ? Uv : FVector2D::ZeroVector;
			if (Route.Num()) { Order(*Hero, Route[0]); }
		}
		bool Walking() const { return Route.Num() > 0; }

	private:
		void WalkTo(FVector2D Uv)
		{
			APawn* Hero = CurrentHero();
			int32 X = 0, Y = 0;
			if (!Hero || Uv.X < 0 || Uv.X > 1 || Uv.Y < 0 || Uv.Y > 1
				|| !ReadHero(*Hero, TEXT("TileX"), X) || !ReadHero(*Hero, TEXT("TileY"), Y))
			{
				return;
			}
			const APlayerController* Controller = Hero->GetWorld()->GetFirstPlayerController();
			const float Yaw = Controller && Controller->PlayerCameraManager ? Controller->PlayerCameraManager->GetCameraRotation().Yaw : 0.f;
			// The reverse of UMiniMap::Locate.
			const FVector At = FRotator(0.f, Yaw, 0.f).RotateVector(FVector(FrameCorner.Y - Uv.Y * FrameSize.Y, FrameCorner.X + Uv.X * FrameSize.X, 0));
			const FIntPoint Goal(FMath::RoundToInt32(At.X / TileCm), FMath::RoundToInt32(At.Y / TileCm));

			Route = FindRoute(*Hero->GetWorld(), *Hero, FIntPoint(X, Y), Goal);
			Walker = Hero;
			TargetUv = Uv;
			if (Route.Num())
			{
				Order(*Hero, Route[0]);
			}
		}

		TWeakObjectPtr<UMiniMap> Owner;
		TWeakObjectPtr<APawn> Walker;
		TArray<FIntPoint> Route;
		FVector2D TargetUv = FVector2D::ZeroVector;
		EMode Mode = EMode::Small;
		bool bDestinations = false;
	};
}

void UMiniMap::GoTo(FIntPoint Tile)
{
	if (Widget) { StaticCastSharedPtr<SMiniMapRoot>(Widget)->WalkToTile(Tile); }
}

bool UMiniMap::IsWalking() const
{
	return Widget && StaticCastSharedPtr<SMiniMapRoot>(Widget)->Walking();
}

void UMiniMap::Deinitialize()
{
	if (Widget && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Widget.ToSharedRef());
	}
	Widget.Reset();
	Super::Deinitialize();
}

void UMiniMap::Tick(float DeltaTime)
{
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || !World->HasBegunPlay() || !GEngine || !GEngine->GameViewport)
	{
		return;
	}
	const UServerLink* Server = GetGameInstance()->GetSubsystem<UServerLink>();
	if (UGameplayStatics::GetCurrentLevelName(World) == GameMaps::ClientLevel || (Server && Server->IsClientScreen()))
	{
		if (Widget)
		{
			GEngine->GameViewport->RemoveViewportWidgetContent(Widget.ToSharedRef());
			Widget.Reset();
			ShownIn.Reset();
		}
		return;
	}
	if (World != ShownIn.Get()) // first level, or a new one: loading clears the screen
	{
		ShownIn = World;
		Age = 0.f;
		Photos = 0;
		Picture = UKismetRenderingLibrary::CreateRenderTarget2D(World, PictureSize, PictureSize, RTF_RGBA8_SRGB, FLinearColor::Black);
		Brush = FSlateBrush();
		Brush.SetResourceObject(Picture);
		Brush.ImageSize = FVector2D(PictureSize, PictureSize);

		if (Widget)
		{
			GEngine->GameViewport->RemoveViewportWidgetContent(Widget.ToSharedRef());
		}
		Widget = SNew(SMiniMapRoot, this, &Brush);
		GEngine->GameViewport->AddViewportWidgetContent(Widget.ToSharedRef(), 5);
	}

	if (const APlayerController* Controller = World->GetFirstPlayerController();
		Widget && Controller && Controller->WasInputKeyJustPressed(EKeys::Tab))
	{
		static_cast<SMiniMapRoot*>(Widget.Get())->Toggle();
	}

	// The camera was turned: photograph again, so that up on the map stays up on the screen (once Ctrl is let go).
	if (const APlayerController* Controller = World->GetFirstPlayerController(); Photos >= 2 && Controller && Controller->PlayerCameraManager
		&& !Controller->IsInputKeyDown(EKeys::LeftControl) && !Controller->IsInputKeyDown(EKeys::RightControl)
		&& FMath::Abs(FMath::FindDeltaAngleDegrees(Yaw, static_cast<float>(Controller->PlayerCameraManager->GetCameraRotation().Yaw))) > 1.f)
	{
		Photograph(*World);
	}

	// Once shortly after loading, and once more in case materials were still being prepared.
	Age += DeltaTime;
	if ((Photos == 0 && Age > 0.3f) || (Photos == 1 && Age > 4.f))
	{
		Photograph(*World);
		++Photos;
	}
}

void UMiniMap::Photograph(UWorld& World)
{
	const APlayerController* Controller = World.GetFirstPlayerController();
	// Turned the same way as the game camera, so up on the minimap is up on the screen.
	Yaw = Controller && Controller->PlayerCameraManager ? Controller->PlayerCameraManager->GetCameraRotation().Yaw : 0.f;

	FrameLevel(World, Yaw);
	const double Pixels = PictureSize / FMath::Max(FrameSize.X, FrameSize.Y);
	Picture->ResizeTarget(FMath::Max(16, FMath::RoundToInt32(FrameSize.X * Pixels)), FMath::Max(16, FMath::RoundToInt32(FrameSize.Y * Pixels)));
	Brush.ImageSize = FVector2D(Picture->SizeX, Picture->SizeY);
	const FVector Centre = FRotator(0.f, Yaw, 0.f).RotateVector(
		FVector(FrameCorner.Y - FrameSize.Y / 2, FrameCorner.X + FrameSize.X / 2, 0));

	ASceneCapture2D* Camera = World.SpawnActor<ASceneCapture2D>(Centre + FVector(0, 0, 20000), FRotator(-90.f, Yaw, 0.f));
	if (!Camera)
	{
		return;
	}
	USceneCaptureComponent2D* Capture = Camera->GetCaptureComponent2D();
	Capture->ProjectionType = ECameraProjectionMode::Orthographic;
	Capture->OrthoWidth = FrameSize.X;
	Capture->TextureTarget = Picture;
	Capture->CaptureSource = SCS_BaseColor; // flat colours: no shadows or exposure, like a drawn map
	Capture->bCaptureEveryFrame = false;
	Capture->bCaptureOnMovement = false;
	Capture->ShowFlags.SetSkeletalMeshes(false); // heroes are not part of the map
	Capture->CaptureScene();
	Camera->Destroy();
}

bool UMiniMap::Place(const FVector& Point, FVector2D& OutUv) const
{
	const FVector At = FRotator(0.f, -Yaw, 0.f).RotateVector(Point);
	OutUv = FVector2D(At.Y - FrameCorner.X, FrameCorner.Y - At.X) / FrameSize;
	return Photos > 0;
}

bool UMiniMap::Locate(FVector2D& OutUv, FVector2D& OutForward, FString& OutLabel) const
{
	const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	const APlayerController* Controller = World ? World->GetFirstPlayerController() : nullptr;
	const APawn* Hero = Controller ? Controller->GetPawn() : nullptr;
	if (!Hero || Photos == 0)
	{
		return false;
	}
	const FRotator Turn(0.f, -Yaw, 0.f);
	const FVector At = Turn.RotateVector(Hero->GetActorLocation());
	const FVector Ahead = Turn.RotateVector(Hero->GetActorForwardVector());
	OutUv = FVector2D(At.Y - FrameCorner.X, FrameCorner.Y - At.X) / FrameSize;
	OutForward = FVector2D(Ahead.Y, -Ahead.X).GetSafeNormal();

	FString Name = UGameplayStatics::GetCurrentLevelName(World, true);
	Name.RemoveFromStart(TEXT("L_"));
	const FVector Where = Hero->GetActorLocation();
	// The same numbers as the server and the admin page: client tile + 128.
	OutLabel = FString::Printf(TEXT("%s   %d, %d"), *Name, FMath::RoundToInt32(Where.X / 100.0) + 128, FMath::RoundToInt32(Where.Y / 100.0) + 128);
	return true;
}
