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
#include "BossBook.h"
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
			SLATE_ARGUMENT(TFunction<void(TArray<FVector2D>&)>, Path)
		SLATE_END_ARGS()

		/**
		 * The mark of a place with monsters (/Game/UI/MapMarks): mob an aqua target, elite crossed swords, boss a crown,
		 * a little larger. Size is the half width of a mob's mark.
		 */
		static void Mark(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geometry, FVector2D At, int32 Tier, float Size, float Boss = 1.45f)
		{
			const FSlateBrush* Sign = BossBook::Mark(Tier);
			if (!Sign) { return; }
			const float R = Size * (Tier == 2 ? Boss : 1.f);
			if (Tier == 2)      // a dark disc with a border, as on the painted picture
			{
				static const FSlateBrush* Disc = nullptr;
				if (!Disc) { Disc = new FSlateRoundedBoxBrush(FLinearColor(0.012f, 0.004f, 0.004f, 1.f), FLinearColor(1.f, 0.44f, 0.11f, 1.f), 2.f); }
				FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f((R + 2.5f) * 2.f), FSlateLayoutTransform(FVector2f(At) - FVector2f(R + 2.5f))), Disc, ESlateDrawEffect::None, FLinearColor(0.012f, 0.004f, 0.004f, 1.f));
			}
			FSlateDrawElement::MakeBox(Out, Layer + 1, Geometry.ToPaintGeometry(FVector2f(R * 2.f), FSlateLayoutTransform(FVector2f(At) - FVector2f(R))), Sign);
		}

		/** The hero: a green arrow with a dark edge. Scale 1 is 15 long. */
		static void HeroArrow(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geometry, FVector2D At, FVector2D Forward, float Scale)
		{
			const FVector2D Side(-Forward.Y, Forward.X);
			const TArray<FVector2D> Rim = { At + Forward * 9 * Scale, At + (Forward * -6 + Side * 6) * Scale, At - Forward * 2.5 * Scale,
				At + (Forward * -6 - Side * 6) * Scale, At + Forward * 9 * Scale };
			FSlateDrawElement::MakeLines(Out, Layer, Geometry.ToPaintGeometry(), Rim, ESlateDrawEffect::None, FLinearColor(0.f, 0.03f, 0.f), true, 3.f + 1.5f * Scale);
			TArray<FSlateVertex> Verts;
			for (int32 I = 0; I < 4; ++I)
			{
				Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Geometry.GetAccumulatedRenderTransform(), FVector2f(Rim[I]), FVector2f(0.5f, 0.5f),
					I == 0 ? FColor(150, 255, 130) : FColor(30, 215, 50)));
			}
			FSlateDrawElement::MakeCustomVerts(Out, Layer + 1, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush")), Verts, { 0, 1, 2, 0, 2, 3 }, nullptr, 0, 0);
		}

		/** The way the hero still has to go, as green dashes on a dark line, and a ring round the place he goes to. */
		static void Way(FSlateWindowElementList& Out, int32 Layer, const FGeometry& Geometry, const TArray<FVector2D>& Points, float Scale)
		{
			if (Points.Num() < 2) { return; }
			FSlateDrawElement::MakeLines(Out, Layer, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::None, FLinearColor(0.f, 0.03f, 0.f, 0.85f), true, 7.f * Scale);
			// the dashes run toward the goal
			const double Dash = 11.0 * Scale, Period = 18.0 * Scale;
			double Next = FMath::Fmod(FPlatformTime::Seconds() * 28.0 * Scale, Period) - Period;
			double Passed = 0;
			for (int32 I = 0; I + 1 < Points.Num(); ++I)
			{
				const FVector2D Along = Points[I + 1] - Points[I];
				const double Length = Along.Size();
				for (; Length > 0.01 && Next < Passed + Length; Next += Period)
				{
					const double A = FMath::Max(Next - Passed, 0.0), B = FMath::Min(Next + Dash - Passed, Length);
					if (B > A) { FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2D>{ Points[I] + Along * (A / Length), Points[I] + Along * (B / Length) },
						ESlateDrawEffect::None, FLinearColor(0.12f, 1.f, 0.2f), true, 3.5f * Scale); }
					if (Next + Dash > Passed + Length) { break; }      // the rest of this dash is on the next piece
				}
				Passed += Length;
			}
			const double Beat = 0.5 + 0.5 * FMath::Sin(FPlatformTime::Seconds() * 5.0);
			for (const double R : { 5.0 * Scale, (11.0 + 4.0 * Beat) * Scale })
			{
				TArray<FVector2D> Ring;
				for (int32 I = 0; I <= 24; ++I) { Ring.Add(Points.Last() + FVector2D(FMath::Cos(I * UE_TWO_PI / 24), FMath::Sin(I * UE_TWO_PI / 24) * 0.75) * R); }
				FSlateDrawElement::MakeLines(Out, Layer + 3, Geometry.ToPaintGeometry(), Ring, ESlateDrawEffect::None, FLinearColor(0.f, 0.03f, 0.f, 0.85f), true, 6.f * Scale);
				FSlateDrawElement::MakeLines(Out, Layer + 4, Geometry.ToPaintGeometry(), Ring, ESlateDrawEffect::None, FLinearColor(0.12f, 1.f, 0.2f), true, 3.f * Scale);
			}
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
		static constexpr float BossScale = 1.82f;      // BOSS in paint_maps.py: the names on the picture keep clear of a mark this big
		static float BigMark(const FVector2D& Inner) { return IsPainted() ? FMath::Max(9.f, float(Inner.X) * 0.0118f) : 17.f; }

		TWeakObjectPtr<UMiniMap> Owner;
		const FSlateBrush* Picture = nullptr;

		void Construct(const FArguments& Args)
		{
			bBig = Args._Big;
			Opacity = Args._Opacity;
			OnOpen = Args._OnOpen;
			OnPick = Args._OnPick;
			Path = Args._Path;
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
					Mark(Out, Layer + 2, Geometry, At + UvOf(FVector(Tiles[Tier].X - 128, Tiles[Tier].Y - 128, 0) * 100.0, PaintedYaw) * Size, Tier, BigMark(Size), BossScale);
				}
				TArray<FVector2D> Points;      // and a hero on his way
				for (const FIntPoint Tile : { FIntPoint(150, 150), FIntPoint(150, 120), FIntPoint(120, 90), FIntPoint(120, 60) })
				{
					Points.Add(At + UvOf(FVector(Tile.X - 128, Tile.Y - 128, 0) * 100.0, PaintedYaw) * Size);
				}
				Way(Out, Layer + 2, Geometry, Points, 1.f);
				HeroArrow(Out, Layer + 7, Geometry, Points[0], (Points[1] - Points[0]).GetSafeNormal(), 3.f);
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

			// The way he goes, on both maps.
			TArray<FVector2D> Points;
			if (Path) { Path(Points); }
			if (Points.Num())
			{
				for (FVector2D& Point : Points) { Point = bBig ? Start + Point * Inner : Middle + (Point - Uv) / View * Inner; }
				Points.Insert(Middle, 0);
				Out.PushClip(FSlateClippingZone(Geometry.ToPaintGeometry(FVector2f(Inner), FSlateLayoutTransform(FVector2f(Start)))));
				Way(Out, Layer + 2, Geometry, Points, bBig ? 1.f : 0.8f);
				Out.PopClip();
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
				Mark(Out, Layer + 4, Geometry, At, Spot.Tier, bBig ? BigMark(Inner) : 12.f, bBig ? BossScale : 1.45f);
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

			HeroArrow(Out, Layer + 7, Geometry, Middle, Forward, bBig ? 3.f : 1.6f);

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
		TFunction<void(TArray<FVector2D>&)> Path;
	};

	/** The two buttons of the big map, one under the other: the same width, corners and edge. */
	constexpr float MapButtonWidth = 136.f, MapButtonCorner = 16.f, MapButtonEdge = 3.f;
	/** When the big map opened. Its buttons wait a moment: they lie where the small map was, and a double tap would close it at once. */
	double MapOpenedAt = 0;
	bool MapButtonsRest() { return FPlatformTime::Seconds() - MapOpenedAt < 0.45; }

	/** The red close button: only a tap that began on it closes, never the end of the tap that opened the map. */
	class SCloseButton : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SCloseButton) {}
			SLATE_EVENT(FSimpleDelegate, OnClose)
		SLATE_END_ARGS()

		static constexpr float Width = MapButtonWidth, Height = 88.f;
		FSimpleDelegate OnClose;
		bool bDown = false;

		void Construct(const FArguments& Args) { OnClose = Args._OnClose; }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Width, Height); }

		virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { return Press(); }
		virtual FReply OnMouseButtonDoubleClick(const FGeometry&, const FPointerEvent&) override { return Press(); }
		virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override { return Release(Geometry, Event); }
		virtual FReply OnTouchStarted(const FGeometry&, const FPointerEvent&) override { return Press(); }
		virtual FReply OnTouchEnded(const FGeometry& Geometry, const FPointerEvent& Event) override { return Release(Geometry, Event); }
		virtual void OnMouseCaptureLost(const FCaptureLostEvent&) override { bDown = false; }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			// made with new: Live Coding does not run the constructors of new static objects
			static const FSlateBrush* RedPlate = nullptr;
			if (!RedPlate) { RedPlate = new FSlateRoundedBoxBrush(FLinearColor::White, MapButtonCorner, FLinearColor(1.f, 0.42f, 0.36f, 1.f), MapButtonEdge, FVector2f(Width, Height)); }
			static const FSlateBrush* RedShine = nullptr;
			if (!RedShine) { RedShine = new FSlateRoundedBoxBrush(FLinearColor::White, MapButtonCorner - 5.f, FVector2f(Width - 12.f, Height * 0.42f)); }
			static const FSlateBrush* CrossBar = nullptr;
			if (!CrossBar) { CrossBar = new FSlateRoundedBoxBrush(FLinearColor::White, 5.f, FVector2f(10.f, 10.f)); }
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Width, Height), FSlateLayoutTransform()), RedPlate,
				ESlateDrawEffect::None, bDown ? FLinearColor(0.25f, 0.008f, 0.008f, 1.f) : FLinearColor(0.52f, 0.018f, 0.018f, 0.97f));
			FSlateDrawElement::MakeBox(Out, Layer + 1, Geometry.ToPaintGeometry(FVector2f(Width - 12.f, Height * 0.42f), FSlateLayoutTransform(FVector2f(6.f, 6.f))), RedShine,
				ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, bDown ? 0.03f : 0.09f));
			// The X: two bars, turned a quarter eighth either way, crossing in the middle; first a dark edge, then white.
			for (const float Grow : { 5.f, 0.f })
			{
				const float Length = 48.f + Grow, Thick = 10.f + Grow;
				for (const float Degrees : { 45.f, -45.f })
				{
					FSlateDrawElement::MakeRotatedBox(Out, Grow > 0.f ? Layer + 2 : Layer + 3,
						Geometry.ToPaintGeometry(FVector2f(Length, Thick), FSlateLayoutTransform(FVector2f((Width - Length) / 2.f, (Height - Thick) / 2.f))),
						CrossBar, ESlateDrawEffect::None, FMath::DegreesToRadians(Degrees), TOptional<FVector2f>(), FSlateDrawElement::RelativeToElement, Grow > 0.f ? FLinearColor(0.12f, 0.f, 0.f, 0.75f) : FLinearColor::White);
				}
			}
			return Layer + 4;
		}

	private:
		FReply Press()
		{
			if (MapButtonsRest()) { return FReply::Handled(); }
			bDown = true;
			return FReply::Handled().CaptureMouse(AsShared());
		}
		FReply Release(const FGeometry& Geometry, const FPointerEvent& Event)
		{
			const bool bClose = bDown && Geometry.IsUnderLocation(Event.GetScreenSpacePosition());
			bDown = false;
			if (bClose) { OnClose.ExecuteIfBound(); }
			return FReply::Handled().ReleaseMouseCapture();
		}
	};

	/**
	 * A sliding switch with two labels, Tap on the left and Ghost on the right: a plate like the close button, whose knob glides over to the
	 * chosen side. A tap anywhere on it flips it.
	 */
	class SModeSwitch : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SModeSwitch) {}
			SLATE_ARGUMENT(TFunction<bool()>, IsRight)
			SLATE_ARGUMENT(TFunction<void()>, OnFlip)
		SLATE_END_ARGS()

		static constexpr float Width = MapButtonWidth, Height = 66.f;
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
			static const FSlateBrush* SwitchPlate = nullptr;
			if (!SwitchPlate) { SwitchPlate = new FSlateRoundedBoxBrush(FLinearColor::White, MapButtonCorner, FLinearColor(0.42f, 0.75f, 0.9f, 1.f), MapButtonEdge, FVector2f(Width, Height)); }
			static const FSlateBrush* SwitchKnob = nullptr;
			if (!SwitchKnob) { SwitchKnob = new FSlateRoundedBoxBrush(FLinearColor::White, MapButtonCorner - 5.f, FVector2f(Width / 2.f - 8.f, Height - 14.f)); }
			const float Eased = Position * Position * (3.f - 2.f * Position);
			const bool bRight = IsRight && IsRight();
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Width, Height), FSlateLayoutTransform()), SwitchPlate,
				ESlateDrawEffect::None, FLinearColor(0.04f, 0.06f, 0.08f, 0.9f));
			const FLinearColor Left(0.15f, 0.55f, 0.85f, 1.f), Right(0.55f, 0.45f, 0.85f, 1.f);
			FSlateDrawElement::MakeBox(Out, Layer + 1,
				Geometry.ToPaintGeometry(FVector2f(Width / 2.f - 8.f, Height - 14.f), FSlateLayoutTransform(FVector2f(7.f + Eased * (Width / 2.f - 6.f), 7.f))),
				SwitchKnob, ESlateDrawEffect::None, FMath::Lerp(Left, Right, Eased));
			const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 14);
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
		void Flip() { if (OnFlip && !MapButtonsRest()) { OnFlip(); } }
	};

	constexpr float QuestWidth = 240.f;
	const FSlateBrush* QuestDot()
	{
		static const FSlateBrush* Dot = nullptr;
		if (!Dot) { Dot = new FSlateRoundedBoxBrush(FLinearColor::White, 4.5f); }
		return Dot;
	}

	/** Dark glass with a thin golden edge; its lower right corner is cut off. */
	class SCutPanel : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SCutPanel) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FVector2f S(Geometry.GetLocalSize());
			constexpr float Cut = 17.f;
			const FVector2f Rim[] = { { 0.f, 0.f }, { S.X, 0.f }, { S.X, S.Y - Cut }, { S.X - Cut, S.Y }, { 0.f, S.Y } };
			TArray<FSlateVertex> Verts;
			for (const FVector2f& P : Rim)
			{
				const float Down = P.X / FMath::Max(S.X, 1.f) * 0.5f + P.Y / FMath::Max(S.Y, 1.f) * 0.5f;      // a little darker to the lower right
				Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Geometry.GetAccumulatedRenderTransform(), P, FVector2f(0.5f, 0.5f),
					FColor(uint8(FMath::Lerp(12.f, 4.f, Down)), uint8(FMath::Lerp(30.f, 13.f, Down)), uint8(FMath::Lerp(46.f, 24.f, Down)), 218)));
			}
			FSlateDrawElement::MakeCustomVerts(Out, Layer, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush")), Verts, { 0, 1, 2, 0, 2, 3, 0, 3, 4 }, nullptr, 0, 0);
			TArray<FVector2f> Edge(Rim, UE_ARRAY_COUNT(Rim));
			Edge.Add(Rim[0]);
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Edge, ESlateDrawEffect::None, FLinearColor(0.62f, 0.4f, 0.13f, 0.75f), true, 1.5f);
			return Layer + 1;
		}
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

			TSharedRef<SMapView> Small = SNew(SMapView).OnOpen(FSimpleDelegate::CreateLambda([this]() { Mode = EMode::Big; MapOpenedAt = FPlatformTime::Seconds(); }))
				.Path([this](TArray<FVector2D>& Out) { PathUv(Out); });
			TSharedRef<SMapView> Big = SNew(SMapView).Big(true)
				.Opacity_Lambda([this]() { return Mode == EMode::Ghost ? 0.35f : 1.f; })
				.OnPick([this](FVector2D Uv) { WalkTo(Uv); })
				.Path([this](TArray<FVector2D>& Out) { PathUv(Out); });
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
					.HAlign(HAlign_Right)
					[ SNew(SBox).WidthOverride(WidgetSize).HeightOverride(WidgetSize + 18.f) [ Small ] ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0, 6, 0, 0)
					[
						QuestBox()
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
					// Close on top, the mode switch under it. Both are equally wide.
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
		/** The quest: its number, name and how far, then [Info] [Auto], on dark glass with a golden edge and a cut corner. */
		TSharedRef<SWidget> QuestBox()
		{
			// a line of UServerLink::QuestLabel: "Quest 1/6: name", how far, "Auto: what it does"
			auto Piece = [this](int32 Which) -> FString
			{
				const UServerLink* Server = Link();
				TArray<FString> Lines;
				(Server ? Server->QuestLabel().ToString() : bShot ? FString(TEXT("Quest 1/6: Teeth in the Shallows\n12 / 40\nAuto: walking to Reef Shallows")) : FString()).ParseIntoArrayLines(Lines);
				FString Number, Name;
				const bool bNamed = Lines.Num() && Lines[0].Split(TEXT(": "), &Number, &Name);
				if (Which == 0) { return bNamed ? Number.ToUpper() : FString(TEXT("QUEST")); }
				if (Which == 1) { return bNamed ? Name : Lines.Num() ? Lines[0] : FString(); }
				return FString::Join(MakeArrayView(Lines).RightChop(FMath::Min(1, Lines.Num())), TEXT("\n"));
			};
			auto Style = [](const FLinearColor& Tone)
			{
				FButtonStyle* Made = new FButtonStyle;      // twice, for the whole game
				auto Face = [&Tone](float Strength) { return FSlateRoundedBoxBrush(FLinearColor(Tone.R * Strength, Tone.G * Strength, Tone.B * Strength, 0.85f), 5.f, Tone.CopyWithNewOpacity(0.65f), 1.5f); };
				Made->SetNormal(Face(0.16f)).SetHovered(Face(0.28f)).SetPressed(Face(0.42f)).SetNormalPadding(0.f).SetPressedPadding(0.f);
				return Made;
			};
			const FLinearColor Aqua(0.03f, 0.55f, 0.68f), Amber(0.72f, 0.42f, 0.08f);
			static FButtonStyle* InfoLook = nullptr;
			static FButtonStyle* AutoLook = nullptr;
			if (!InfoLook) { InfoLook = Style(Aqua); AutoLook = Style(Amber); }
			auto Font = [](const char* Weight, int32 Size) { return FCoreStyle::GetDefaultFontStyle(Weight, Size); };
			const TSharedRef<SVerticalBox> Lines = SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
					[ SNew(STextBlock).Font(Font("Bold", 10)).ColorAndOpacity(FLinearColor(0.95f, 0.6f, 0.12f)).Text_Lambda([Piece]() { return FText::FromString(Piece(0)); }) ]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						// amber; green while the quest runs by itself
						SNew(SBox).WidthOverride(9.f).HeightOverride(9.f)
						[
							SNew(SImage).Image(QuestDot())
							.ColorAndOpacity_Lambda([this]() { const UServerLink* Server = Link(); return FSlateColor(Server && Server->IsAuto() ? FLinearColor(0.1f, 0.85f, 0.3f) : FLinearColor(1.f, 0.55f, 0.05f)); })
						]
					]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 5, 0, 0)
				[ SNew(STextBlock).AutoWrapText(true).Font(Font("Bold", 13)).Text_Lambda([Piece]() { return FText::FromString(Piece(1)); }) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 3, 0, 9)
				[ SNew(STextBlock).AutoWrapText(true).Font(Font("Regular", 11)).ColorAndOpacity(FLinearColor(0.5f, 0.6f, 0.68f)).Text_Lambda([Piece]() { return FText::FromString(Piece(2)); }) ]
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 4, 0)
					[
						SNew(SButton).ButtonStyle(InfoLook).HAlign(HAlign_Center).ContentPadding(FMargin(4, 8)).IsFocusable(false)
						.OnClicked_Lambda([this]() { if (UServerLink* Server = Link()) { Server->ShowQuestInfo(); } return FReply::Handled(); })
						[ SNew(STextBlock).Font(Font("Bold", 11)).ColorAndOpacity(FLinearColor(0.5f, 0.9f, 1.f)).Text(FText::FromString(TEXT("INFO"))) ]
					]
					+ SHorizontalBox::Slot().FillWidth(1).Padding(4, 0, 0, 0)
					[
						SNew(SButton).ButtonStyle(AutoLook).HAlign(HAlign_Center).ContentPadding(FMargin(4, 8)).IsFocusable(false)
						.OnClicked_Lambda([this]() { if (UServerLink* Server = Link()) { Server->SetAuto(!Server->IsAuto()); } return FReply::Handled(); })
						[
							SNew(STextBlock).Font(Font("Bold", 11))
							.ColorAndOpacity_Lambda([this]() { const UServerLink* Server = Link(); return FSlateColor(Server && Server->IsAuto() ? FLinearColor(0.25f, 0.95f, 0.4f) : FLinearColor(1.f, 0.8f, 0.42f)); })
							.Text_Lambda([this]() { const UServerLink* Server = Link(); return FText::FromString(Server && Server->IsAuto() ? TEXT("AUTO: ON") : TEXT("AUTO")); })
						]
					]
				];
			return SNew(SBox).WidthOverride(QuestWidth)
				.Visibility_Lambda([this]() { const UServerLink* Server = Link(); return bShot || (Server && Server->HasQuestLine()) ? EVisibility::Visible : EVisibility::Collapsed; })
				[
					SNew(SOverlay)
					+ SOverlay::Slot() [ SNew(SCutPanel) ]
					+ SOverlay::Slot().Padding(FMargin(13, 11, 13, 13)) [ Lines ]
				];
		}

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
			if (Route.Num()) { Order(*Hero, Route[0]); }
		}
		bool Walking() const { return Route.Num() > 0; }

	private:
		/** The rest of the route as places on the picture (0..1), without the hero himself. */
		void PathUv(TArray<FVector2D>& Out) const
		{
			const APawn* Hero = Walker.Get();
			int32 X = 0, Y = 0;
			if (!Route.Num() || !Hero || !Owner.IsValid() || !ReadHero(*Hero, TEXT("TileX"), X) || !ReadHero(*Hero, TEXT("TileY"), Y)) { return; }
			FIntPoint From(X, Y);
			auto Add = [&](FIntPoint Tile)
			{
				FVector2D Uv;
				if (Tile != From && Owner->Place(FVector(Tile.X * 100.0, Tile.Y * 100.0, 0.0), Uv)) { Out.Add(Uv); }
			};
			for (const FIntPoint Corner : Route)
			{
				// one order walks aslant first, then straight
				const FIntPoint Off = Corner - From;
				const int32 Aslant = FMath::Min(FMath::Abs(Off.X), FMath::Abs(Off.Y));
				const FIntPoint Turn = From + FIntPoint(FMath::Sign(Off.X), FMath::Sign(Off.Y)) * Aslant;
				if (Turn != Corner) { Add(Turn); }
				Add(Corner);
				From = Corner;
			}
		}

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
			if (Route.Num())
			{
				if (UServerLink* Server = Link()) { Server->WalkedOnMap(); }      // the player leads now
				Order(*Hero, Route[0]);
			}
		}

		TWeakObjectPtr<UMiniMap> Owner;
		TWeakObjectPtr<APawn> Walker;
		TArray<FIntPoint> Route;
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
	if (Args[0] != TEXT("quest")) { Root->Toggle(); }      // quest 1 <file>: the small map and the quest box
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
