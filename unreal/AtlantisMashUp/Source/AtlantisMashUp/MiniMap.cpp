#include "MiniMap.h"
#include "Widgets/Text/STextBlock.h"
#include "Widgets/SBoxPanel.h"

#include "MobSpots.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Widgets/SWindow.h"
#include "WalkMap.h"
#include "GameMaps.h"
#include "ServerLink.h"
#include "TapShield.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/Texture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "UObject/StrongObjectPtr.h"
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
#include "Widgets/Layout/SScrollBox.h"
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

	/**
	 * The painted map of a level (/Game/UI/Maps, made by game/unreal_export/paint_maps.py), seen from the usual direction of the
	 * camera. It stays as it is when the camera turns. A level without one is photographed instead.
	 */
	constexpr float PaintedYaw = 45.f;
	bool& IsPainted() { static bool bPainted = false; return bPainted; }

	/** Takes the painted map of a level (without L_) into the brush, and sets the frame from the numbers the painter wrote. */
	bool TakePainted(const FString& Level, FSlateBrush& Brush)
	{
		static TStrongObjectPtr<UTexture2D> Kept;       // only the map of the level one is in stays loaded
		Kept.Reset();
		IsPainted() = false;
		FString Text;
		TArray<FString> N;
		const FString Asset = TEXT("T_Map_") + Level;
		if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("WalkMaps") / (Level + TEXT(".txt")))) || Text.ParseIntoArrayWS(N) < 6) { return false; }
		Kept.Reset(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/Maps/%s.%s"), *Asset, *Asset)));
		if (!Kept.IsValid()) { return false; }
		// picture width and height, pixels per tile, where the middle of the map lies, how much the tilt flattens it
		const double W = FCString::Atod(*N[0]), H = FCString::Atod(*N[1]), Tile = FCString::Atod(*N[2]) / 100.0, U = FCString::Atod(*N[3]), V = FCString::Atod(*N[4]), Flat = FCString::Atod(*N[5]);
		FrameSize = FVector2D(W / Tile, H / (Tile * Flat));
		FrameCorner = FVector2D(-U / Tile, V / (Tile * Flat));
		Brush = FSlateBrush();
		Brush.SetResourceObject(Kept.Get());
		Brush.ImageSize = FVector2D(W, H);
		return IsPainted() = true;
	}

	FVector2D UvOf(const FVector& Point, float Yaw)
	{
		const FVector At = FRotator(0.f, -Yaw, 0.f).RotateVector(Point);
		return FVector2D(At.Y - FrameCorner.X, FrameCorner.Y - At.X) / FrameSize;
	}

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
		 * The mark of a place with monsters (/Game/UI/MapMarks): mob an aqua target, elite crossed swords, boss a crown,
		 * a little larger. Size is the half width of a mob's mark.
		 */
		static void Mark(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geometry, FVector2D At, int32 Tier, float Size)
		{
			static const TCHAR* Names[] = { TEXT("Mob"), TEXT("Elite"), TEXT("Boss") };
			static TStrongObjectPtr<UTexture2D> Textures[3];
			static FSlateBrush Brushes[3];
			Tier = FMath::Clamp(Tier, 0, 2);
			if (!Textures[Tier].IsValid())
			{
				Textures[Tier].Reset(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/MapMarks/T_Mark_%s.T_Mark_%s"), Names[Tier], Names[Tier])));
				if (!Textures[Tier].IsValid()) { return; }
				Brushes[Tier].SetResourceObject(Textures[Tier].Get());
				Brushes[Tier].DrawAs = ESlateBrushDrawType::Image;
				Brushes[Tier].ImageSize = FVector2f(128.f, 128.f);
			}
			const float R = Size * (Tier == 2 ? 1.2f : 1.f);
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(R * 2.f), FSlateLayoutTransform(FVector2f(At) - FVector2f(R))), &Brushes[Tier]);
		}

		/** Where the big map lies in its widget. A painted map keeps its shape, a photo fills the room. */
		void Room(const FGeometry& Geometry, FVector2D& Start, FVector2D& Inner) const
		{
			const FVector2D All(Geometry.GetLocalSize());
			Inner = All - FVector2D(4, 4);
			if (IsPainted() && Picture && Inner.X > 0 && Inner.Y > 0)
			{
				const FVector2D Shape(Picture->ImageSize);
				Inner = Shape * FMath::Min(Inner.X / Shape.X, Inner.Y / Shape.Y);
			}
			Start = (All - Inner) / 2;
		}
		/** Marks keep the size the painted names leave room for. */
		static float BigMark(const FVector2D& Inner) { return IsPainted() ? FMath::Max(9.f, float(Inner.X) * 0.0118f) : 17.f; }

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
			if (bSolid && !(bBig && IsPainted()))
			{
				Box(FVector2D::ZeroVector, FVector2D(Geometry.GetLocalSize()), White, FLinearColor(0.02f, 0.03f, 0.04f, 0.85f), ESlateDrawEffect::None, Layer);
			}

#if !UE_BUILD_SHIPPING
			if (!Owner.IsValid() && bBig && Picture)       // only Atlantis.MapShot shows a map without a hero: a mob, an elite and the boss of Land City
			{
				FVector2D At, Size;
				Room(Geometry, At, Size);
				Box(At, Size, Picture, FLinearColor::White, ESlateDrawEffect::IgnoreTextureAlpha, Layer + 1);
				const FIntPoint Tiles[] = { { 138, 36 }, { 236, 204 }, { 128, 116 } };
				for (int32 Tier = 0; Tier < 3; ++Tier)
				{
					Mark(Out, Layer + 2, Geometry, At + UvOf(FVector(Tiles[Tier].X - 128, Tiles[Tier].Y - 128, 0) * 100.0, PaintedYaw) * Size, Tier, BigMark(Size));
				}
			}
#endif
			FVector2D Uv, Forward;
			FString Label;
			if (!Owner.IsValid() || !Picture || !Owner->Locate(Uv, Forward, Label))
			{
				return Layer;
			}

			// The small map is a square with a line of text under it.
			FVector2D Start(2, 2), Inner(WidgetSize - 4.f, WidgetSize - 4.f);
			if (bBig) { Room(Geometry, Start, Inner); }
			if (Inner.X <= 0 || Inner.Y <= 0)
			{
				return Layer;
			}
			FVector2D Middle = Start + Inner / 2;
			// What the small map shows, as a part of the picture. A painted map is flattened by its tilt, so its part is square in pixels.
			FVector2D View = FVector2D(ViewSize, ViewSize) / FrameSize;
			if (IsPainted()) { View.X *= 1.4; View.Y = View.X * Picture->ImageSize.X / Picture->ImageSize.Y; }
			if (bBig)
			{
				Forward = (Forward * Inner / FrameSize).GetSafeNormal();
				Box(Start, Inner, Picture, FLinearColor(1, 1, 1, Alpha), ESlateDrawEffect::IgnoreTextureAlpha, Layer + 1);
				Middle = Start + Uv * Inner;
				FVector2D Goal;
				if (Target && Target(Goal))
				{
					Box(Start + Goal * Inner - FVector2D(5, 5), FVector2D(10, 10), White, FLinearColor(0.1f, 0.85f, 0.25f), ESlateDrawEffect::None, Layer + 2);
				}
			}
			else
			{
				// The part of the picture around the hero; past the edge of the map it stays dark.
				const FVector2D Half = View / 2;
				Forward = (Forward / FrameSize / View).GetSafeNormal();
				const FVector2D From = Uv - Half, To = Uv + Half;
				const FVector2D A(FMath::Clamp(From.X, 0.0, 1.0), FMath::Clamp(From.Y, 0.0, 1.0));
				const FVector2D B(FMath::Clamp(To.X, 0.0, 1.0), FMath::Clamp(To.Y, 0.0, 1.0));
				if (B.X > A.X && B.Y > A.Y)
				{
					FSlateBrush Part = *Picture;
					Part.SetUVRegion(FBox2f(FVector2f(A), FVector2f(B)));
					Box(Start + (A - From) / (Half * 2) * Inner, (B - A) / (Half * 2) * Inner, &Part, FLinearColor::White,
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
				const FVector2D At = bBig ? Start + SpotUv * Inner
					: Middle + (SpotUv - Uv) / View * Inner;
				if (At.X < Start.X + 8 || At.Y < Start.Y + 8 || At.X > Start.X + Inner.X - 8 || At.Y > Start.Y + Inner.Y - 8)
				{
					continue;
				}
				Mark(Out, Layer + 2, Geometry, At, Spot.Tier, bBig ? BigMark(Inner) : 12.f);
				if (bBig && !IsPainted())      // a painted map has the names on it
				{
					const TCHAR* Kind = Spot.Tier >= 2 ? TEXT("BOSS ") : Spot.Tier == 1 ? TEXT("ELITE ") : TEXT("");
					const FString Text = FString::Printf(TEXT("%s%d+ LVL"), Kind, Spot.MinLevel);
					FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 11);
					Font.OutlineSettings.OutlineSize = 2;
					FSlateDrawElement::MakeText(Out, Layer + 6,
						Geometry.ToPaintGeometry(FVector2f(120.f, 18.f), FSlateLayoutTransform(FVector2f(At + FVector2D(-34.0, 21.0)))),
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
				Geometry.ToPaintGeometry(FVector2f(Inner.X - 8.f, 18.f), FSlateLayoutTransform(bBig ? FVector2f(Start) + FVector2f(Inner.X * 0.05f, Inner.Y * 0.95f) : FVector2f(6.f, WidgetSize + 1.f))),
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
				FVector2D Start, Inner;
				Room(Geometry, Start, Inner);
				const FVector2D At = FVector2D(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
				if (Inner.X > 0 && Inner.Y > 0) { OnPick((At - Start) / Inner); }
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
		static constexpr float ListWidth = 250.f;     // the teleport list
		static inline bool bShot = false;             // for the picture of Atlantis.MapShot: no server needed

		SLATE_BEGIN_ARGS(SMiniMapRoot) {}
		SLATE_END_ARGS()

		/** The big map lies over everything else on the screen; the small one and the ghost under the windows. */
		bool IsBig() const { return Mode == EMode::Big; }
		bool bOnTop = false;

		/** Tab: opens the big map, and closes it again. */
		void Toggle() { Mode = Mode == EMode::Small ? EMode::Big : EMode::Small; }

		void Construct(const FArguments&, UMiniMap* InOwner, const FSlateBrush* Picture)
		{
			Owner = InOwner;
			SetVisibility(EVisibility::SelfHitTestInvisible);

			TSharedRef<SMapView> Small = SNew(SMapView).OnOpen(FSimpleDelegate::CreateLambda([this]() { Mode = EMode::Big; }));
			TSharedRef<SMapView> Big = SNew(SMapView).Big(true)
				.Opacity_Lambda([this]() { return Mode == EMode::Ghost ? 0.35f : 1.f; })
				.OnPick([this](FVector2D Uv) { WalkTo(Uv); })
				.Target([this](FVector2D& Out) { Out = TargetUv; return Route.Num() > 0; });
			Small->Owner = Big->Owner = InOwner;
			Small->Picture = Big->Picture = Picture;

			// The teleport list beside the big map: every city with its levels. It costs nothing.
			TSharedRef<SScrollBox> Teleports = SNew(SScrollBox).ScrollBarVisibility(EVisibility::Collapsed)
				+ SScrollBox::Slot().Padding(4, 2, 4, 8)
				[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 16)).ColorAndOpacity(FLinearColor(0.94f, 0.77f, 0.43f)).Text(FText::FromString(TEXT("Teleport"))) ];
			for (const GameMaps::FCity& City : GameMaps::Cities())
			{
				const int32 Id = City.Id;
				Teleports->AddSlot().Padding(0, 0, 0, 6)
				[
					SNew(SButton).ContentPadding(FMargin(12, 8)).IsFocusable(false)
					.IsEnabled_Lambda([this, Id]()
					{
						const UServerLink* Server = Link();
						return bShot ? GameMaps::MayTeleport(Id) : Server && Server->CanTravel() && GameMaps::MayTeleport(Id) && MobSpots::CurrentMap != Id;
					})
					.OnClicked_Lambda([this, Id]()
					{
						if (UServerLink* Server = Link(); Server && Server->TravelToMap(Id))
						{
							Route.Reset();
							Mode = EMode::Small;
						}
						return FReply::Handled();
					})
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight()
						[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 14)).Text(FText::FromString(City.Name)) ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 2, 0, 0)
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().FillWidth(1.f)
							[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 11)).Text(FText::FromString(FString::Printf(TEXT("LVL %d-%d"), FMath::Max(1, City.First), City.First + 100))) ]
							+ SHorizontalBox::Slot().AutoWidth()
							[
								SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 11))
								.ColorAndOpacity_Lambda([Id]()
								{
									return FSlateColor(Id && (MobSpots::CurrentMap == Id || GameMaps::MayTeleport(Id)) ? FLinearColor(0.5f, 0.9f, 0.55f)
										: Id && GameMaps::TeleportLevel[Id] > 0 ? FLinearColor(1.f, 0.45f, 0.35f) : FLinearColor(0.6f, 0.65f, 0.7f));
								})
								.Text_Lambda([Id]()
								{
									const int32 Needs = Id ? GameMaps::TeleportLevel[Id] : 0;
									return FText::FromString(Id && MobSpots::CurrentMap == Id ? FString(TEXT("You are here")) : Needs <= 0 ? FString(TEXT("Not open yet"))
										: GameMaps::MayTeleport(Id) ? FString(TEXT("Teleport")) : FString::Printf(TEXT("From level %d"), Needs));
								})
							]
						]
					]
				];
			}
			ChildSlot
			[
				SNew(SOverlay).Visibility(EVisibility::SelfHitTestInvisible)
				+ SOverlay::Slot()      // behind the big map nothing else shows, and no tap goes through
				[
					SNew(STapShield).Visibility_Lambda([this]() { return Mode == EMode::Big ? EVisibility::Visible : EVisibility::Collapsed; })
					[ SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.014f, 0.018f, 1.f)) ]
				]
				+ SOverlay::Slot().Padding(12.f + ListWidth + 8.f, 12.f, 20.f + SModeSwitch::Width + 8.f, 12.f) // the teleport list at the left, the buttons at the right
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
				]
				+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Fill).Padding(12.f, 12.f, 0.f, 12.f)
				[
					SNew(SBox).WidthOverride(ListWidth)
					.Visibility_Lambda([this]() { return bShot || (Mode == EMode::Big && Link()) ? EVisibility::Visible : EVisibility::Collapsed; })
					[
						SNew(STapShield)
						[
							SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.9f)).Padding(8)
							[ Teleports ]
						]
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
			const float Yaw = IsPainted() ? PaintedYaw : Controller && Controller->PlayerCameraManager ? Controller->PlayerCameraManager->GetCameraRotation().Yaw : 0.f;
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
		FString Level = UGameplayStatics::GetCurrentLevelName(World, true);
		Level.RemoveFromStart(TEXT("L_"));
		if (TakePainted(Level, Brush))
		{
			Picture = nullptr;
			Yaw = PaintedYaw;
			Photos = 2;
		}
		else
		{
			Picture = UKismetRenderingLibrary::CreateRenderTarget2D(World, PictureSize, PictureSize, RTF_RGBA8_SRGB, FLinearColor::Black);
			Brush = FSlateBrush();
			Brush.SetResourceObject(Picture);
			Brush.ImageSize = FVector2D(PictureSize, PictureSize);
		}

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
	if (SMiniMapRoot* Root = static_cast<SMiniMapRoot*>(Widget.Get()); Root && Root->bOnTop != Root->IsBig())
	{
		Root->bOnTop = Root->IsBig();
		GEngine->GameViewport->RemoveViewportWidgetContent(Widget.ToSharedRef());
		GEngine->GameViewport->AddViewportWidgetContent(Widget.ToSharedRef(), Root->bOnTop ? 30 : 5);
	}
	if (IsPainted()) { return; }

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
	OutUv = UvOf(Point, Yaw);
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
	const FVector Ahead = Turn.RotateVector(Hero->GetActorForwardVector());
	OutUv = UvOf(Hero->GetActorLocation(), Yaw);
	OutForward = FVector2D(Ahead.Y, -Ahead.X).GetSafeNormal();

	FString Name = UGameplayStatics::GetCurrentLevelName(World, true);
	Name.RemoveFromStart(TEXT("L_"));
	const FVector Where = Hero->GetActorLocation();
	// The same numbers as the server and the admin page: client tile + 128.
	OutLabel = FString::Printf(TEXT("%s   %d, %d"), *Name, FMath::RoundToInt32(Where.X / 100.0) + 128, FMath::RoundToInt32(Where.Y / 100.0) + 128);
	return true;
}

#if !UE_BUILD_SHIPPING
static FAutoConsoleCommand MapShot(TEXT("Atlantis.MapShot"), TEXT("Saves a picture of the big map with the teleport list: hero level, map, file"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
{
	bool bPlaying = false;
	for (const FWorldContext& Context : GEngine->GetWorldContexts()) { bPlaying |= Context.WorldType == EWorldType::PIE || Context.WorldType == EWorldType::Game; }
	if (Args.Num() < 3 || bPlaying) { return; }     // never while a hero is in the world
	const int32 Before = MobSpots::CurrentMap, LevelBefore = GameMaps::HeroLevel;
	GameMaps::HeroLevel = FCString::Atoi(*Args[0]);
	MobSpots::CurrentMap = FCString::Atoi(*Args[1]);
	GameMaps::TeleportLevel[1] = GameMaps::TeleportLevel[2] = 70;
	SMiniMapRoot::bShot = true;
	FSlateBrush Painted;
	const bool bPainted = TakePainted(TEXT("LandCity"), Painted);
	TSharedRef<SMiniMapRoot> Root = SNew(SMiniMapRoot, nullptr, bPainted ? &Painted : nullptr);
	Root->Toggle();
	TSharedRef<SWindow> Window = SNew(SWindow).ClientSize(FVector2D(1280, 720)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize) [ Root ];
	FSlateApplication::Get().AddWindow(Window);
	FSlateApplication::Get().ForceRedrawWindow(Window);
	TArray<FColor> Pixels;
	FIntVector Size;
	if (FSlateApplication::Get().TakeScreenshot(Window, Pixels, Size))
	{
		for (FColor& Pixel : Pixels) { Pixel.A = 255; }
		TArray64<uint8> Png;
		FImageUtils::PNGCompressImageArray(Size.X, Size.Y, TArrayView64<const FColor>(Pixels.GetData(), Pixels.Num()), Png);
		FFileHelper::SaveArrayToFile(Png, *Args[2]);
	}
	Window->SetContent(SNullWidget::NullWidget);
	Window->RequestDestroyWindow();
	FSlateBrush Nothing;
	TakePainted(FString(), Nothing);
	SMiniMapRoot::bShot = false;
	GameMaps::HeroLevel = LevelBefore;
	MobSpots::CurrentMap = Before;
	FMemory::Memzero(GameMaps::TeleportLevel);
}));
#endif
