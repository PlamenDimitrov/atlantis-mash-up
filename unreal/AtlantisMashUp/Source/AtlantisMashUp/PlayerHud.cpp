#include "PlayerHud.h"

#include "ClientEndpoint.h"
#include "TapShield.h"
#include "HeroPreview.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HttpModule.h"
#include "IImageWrapper.h"
#include "IImageWrapperModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Modules/ModuleManager.h"
#include "Rendering/DrawElements.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SSlider.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr float Cell = 36.f;          // one inventory cell on the screen
	constexpr float Portrait = 64.f;     // the round inventory button
	constexpr float BarWidth = 300.f;
	const FLinearColor HpRed(0.85f, 0.15f, 0.15f);
	const FLinearColor ManaBlue(0.2f, 0.4f, 0.95f);

	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }

	const FSlateBrush* Round()
	{
		static const FSlateRoundedBoxBrush Brush(FLinearColor::White, Portrait / 2.f, FVector2f(Portrait, Portrait));
		return &Brush;
	}

	struct FPlace { const TCHAR* Slot; const TCHAR* Label; int32 Col, Row; };
	const FPlace Places[] = {
		{ TEXT("HELM"), TEXT("Helm"), 1, 0 }, { TEXT("WEAPON"), TEXT("Weapon 1"), 0, 1 }, { TEXT("ARMOR"), TEXT("Armor"), 1, 1 },
		{ TEXT("OFFHAND"), TEXT("Weapon 2"), 2, 1 }, { TEXT("GLOVES"), TEXT("Gloves"), 0, 2 }, { TEXT("PANTS"), TEXT("Pants"), 1, 2 },
		{ TEXT("BOOTS"), TEXT("Boots"), 2, 2 } };

	const FLinearColor Chosen(1.f, 0.85f, 0.2f, 1.f);
	const FLinearColor RareBlue(0.15f, 0.45f, 1.f, 1.f);
}

/**
 * The hero panel: the seven places of a hero in the order of its picture (helm on top; weapon 1, armor, weapon 2;
 * gloves, pants, boots). A place shows the worn item's picture, or only its name when empty (the hero then wears the
 * basic leather clothes, grade 0, which are never shown and never come off).
 */
class SEquipmentPanel : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SEquipmentPanel) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;
	static constexpr float Box = 64.f, Gap = 6.f;

	void Construct(const FArguments&) {}

	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (Hud.IsValid())
		{
			const FVector2f P = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
			const float High = Box * 1.25f;
			Hud->Selected = 0;
			for (const FPlace& Place : Places)
			{
				const float X = Place.Col * (Box + Gap), Y = Place.Row * (High + Gap);
				if (P.X >= X && P.X < X + Box && P.Y >= Y && P.Y < Y + High)
				{
					if (const FPlayerHud::FItem* Worn = Hud->WornIn(Place.Slot)) { Hud->Selected = Worn->InstanceId; }
					break;
				}
			}
		}
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }

	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(3 * Box + 2 * Gap, 3 * Box * 1.25f + 2 * Gap); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 8);
		const float High = Box * 1.25f;
		for (const FPlace& Place : Places)
		{
			const FVector2f At(Place.Col * (Box + Gap), Place.Row * (High + Gap)), Size(Box, High);
			const FPlayerHud::FItem* Worn = nullptr;
			const FPlayerHud::FInfo* Info = nullptr;
			if (Hud.IsValid())
			{
				for (const FPlayerHud::FItem& Item : Hud->Items)
				{
					const FPlayerHud::FInfo* Candidate = Hud->Info.Find(Item.Id);
					if (Item.bEquipped && Candidate && Candidate->Slot == Place.Slot) { Worn = &Item; Info = Candidate; break; }
				}
			}
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), White(),
				ESlateDrawEffect::None, Worn && Worn->bRare ? RareBlue * 0.45f : Worn ? FLinearColor(0.1f, 0.22f, 0.27f, 1.f) : FLinearColor(0.05f, 0.07f, 0.09f, 1.f));
			if (Info && Info->Thumb.IsValid())
			{
				FSlateDrawElement::MakeBox(Out, Layer + 1, Geometry.ToPaintGeometry(Size - FVector2f(4.f, 4.f), FSlateLayoutTransform(At + FVector2f(2.f, 2.f))),
					Info->Thumb.Get(), ESlateDrawEffect::None, FLinearColor::White);
			}
			FSlateDrawElement::MakeText(Out, Layer + 2, Geometry.ToPaintGeometry(FVector2f(Box, 12.f), FSlateLayoutTransform(At + FVector2f(3.f, High - 13.f))),
				Place.Label, Font, ESlateDrawEffect::None, Worn ? FLinearColor::White : FLinearColor(0.5f, 0.55f, 0.6f));
			if (Worn && Worn->InstanceId == Hud->Selected)
			{
				auto Edge = [&](FVector2f From, FVector2f Extent)
				{
					FSlateDrawElement::MakeBox(Out, Layer + 3, Geometry.ToPaintGeometry(Extent, FSlateLayoutTransform(From)), White(), ESlateDrawEffect::None, Chosen);
				};
				Edge(At, FVector2f(Size.X, 2.f));
				Edge(At + FVector2f(0.f, Size.Y - 2.f), FVector2f(Size.X, 2.f));
				Edge(At, FVector2f(2.f, Size.Y));
				Edge(At + FVector2f(Size.X - 2.f, 0.f), FVector2f(2.f, Size.Y));
			}
		}
		return Layer + 4;
	}
};

/**
 * The grid: lines, then every item as a box of its size with its picture, name and count. A tap picks an item; holding it
 * or dragging it picks it up, and letting go puts it on those cells, or wears it when let go on the hero panel.
 */
class SInventoryGrid : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SInventoryGrid) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;
	static constexpr double HoldSeconds = 0.4;
	static constexpr float DragFrom = 6.f;

	void Construct(const FArguments&) { SetCanTick(true); }

	/** Always taken here, so a tap never reaches the game and sends the hero walking. */
	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (!Hud.IsValid())
		{
			return FReply::Handled();
		}
		const FVector2f P = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
		const FIntPoint At(FMath::FloorToInt(P.X / Cell), FMath::FloorToInt(P.Y / Cell));
		if (Hud->Moving != 0) // the Move button was used: this tap says where to
		{
			Hud->MoveTo(Hud->Moving, At.X, At.Y);
			Hud->Moving = 0;
			return FReply::Handled();
		}
		Hud->Selected = 0;
		for (const FPlayerHud::FItem& Item : Hud->Items)
		{
			const FPlayerHud::FInfo* Info = Hud->Info.Find(Item.Id);
			const int32 W = Info ? Info->Width : 1, H = Info ? Info->Height : 1;
			if (!Item.bEquipped && At.X >= Item.X && At.X < Item.X + W && At.Y >= Item.Y && At.Y < Item.Y + H)
			{
				Hud->Selected = Item.InstanceId;
				Held = Item.InstanceId;
				Grab = At - FIntPoint(Item.X, Item.Y);
				Pressed = Pointer = P;
				PressedAt = FPlatformTime::Seconds();
				bDragging = false;
				return FReply::Handled().CaptureMouse(AsShared());
			}
		}
		return FReply::Handled();
	}

	virtual FReply OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		if (Held == 0)
		{
			return FReply::Unhandled();
		}
		Pointer = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
		bDragging = bDragging || (Pointer - Pressed).Size() > DragFrom;
		return FReply::Handled();
	}

	virtual void Tick(const FGeometry&, const double, const float) override
	{
		bDragging = bDragging || (Held != 0 && FPlatformTime::Seconds() - PressedAt > HoldSeconds);
	}

	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent& Event) override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		const uint32 Item = Held;
		const bool bDrop = bDragging;
		Held = 0;
		bDragging = false;
		if (Hud.IsValid() && Item != 0 && bDrop)
		{
			if (Hud->Doll.IsValid() && Hud->Doll->GetTickSpaceGeometry().IsUnderLocation(Event.GetScreenSpacePosition()))
			{
				if (Hud->CanWear(Item)) { Hud->Wear(Item, true); }
			}
			else
			{
				const FIntPoint To = DropCell();
				Hud->MoveTo(Item, To.X, To.Y);
			}
		}
		return FReply::Handled().ReleaseMouseCapture();
	}

	virtual void OnMouseCaptureLost(const FCaptureLostEvent&) override { Held = 0; bDragging = false; }

	virtual FVector2D ComputeDesiredSize(float) const override
	{
		return FVector2D(FPlayerHud::GridWidth * Cell, FPlayerHud::GridHeight * Cell);
	}

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		auto Box = [&](FVector2f At, FVector2f Size, const FSlateBrush* Brush, FLinearColor Color, int32 On)
		{
			FSlateDrawElement::MakeBox(Out, On, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), Brush,
				ESlateDrawEffect::None, Color);
		};
		Box(FVector2f::ZeroVector, FVector2f(FPlayerHud::GridWidth * Cell, FPlayerHud::GridHeight * Cell), White(),
			FLinearColor(0.03f, 0.04f, 0.05f, 1.f), Layer);
		const FLinearColor Line(0.16f, 0.2f, 0.24f, 1.f);
		for (int32 X = 0; X <= FPlayerHud::GridWidth; ++X)
		{
			Box(FVector2f(X * Cell - 0.5f, 0.f), FVector2f(1.f, FPlayerHud::GridHeight * Cell), White(), Line, Layer + 1);
		}
		for (int32 Y = 0; Y <= FPlayerHud::GridHeight; ++Y)
		{
			Box(FVector2f(0.f, Y * Cell - 0.5f), FVector2f(FPlayerHud::GridWidth * Cell, 1.f), White(), Line, Layer + 1);
		}
		if (!Hud.IsValid())
		{
			return Layer + 2;
		}
		const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 8);
		for (const FPlayerHud::FItem& Item : Hud->Items)
		{
			if (Item.bEquipped || Item.X >= FPlayerHud::GridWidth || Item.Y >= FPlayerHud::GridHeight)
			{
				continue;
			}
			const FPlayerHud::FInfo* Info = Hud->Info.Find(Item.Id);
			const int32 W = Info ? Info->Width : 1, H = Info ? Info->Height : 1;
			const FVector2f At(Item.X * Cell + 1.f, Item.Y * Cell + 1.f), Size(W * Cell - 2.f, H * Cell - 2.f);
			const bool bLifted = (bDragging && Item.InstanceId == Held) || Item.InstanceId == Hud->Moving;
			FLinearColor Back = Item.bRare ? RareBlue * 0.45f : FLinearColor(0.1f, 0.22f, 0.27f);
			Back.A = bLifted ? 0.4f : 1.f;
			Box(At, Size, White(), Back, Layer + 2);
			if (Info && Info->Thumb.IsValid())
			{
				const float Side = FMath::Min(Size.X, Size.Y);
				Box(At + (Size - FVector2f(Side, Side)) * 0.5f, FVector2f(Side, Side), Info->Thumb.Get(), FLinearColor::White, Layer + 3);
			}
			if (Item.Quantity > 1)
			{
				FSlateDrawElement::MakeText(Out, Layer + 4,
					Geometry.ToPaintGeometry(FVector2f(Size.X, 12.f), FSlateLayoutTransform(At + FVector2f(2.f, 0.f))),
					FString::Printf(TEXT("x%d"), Item.Quantity), Font, ESlateDrawEffect::None, FLinearColor::White);
			}
			if (Item.InstanceId == Hud->Selected)
			{
				Box(At, FVector2f(Size.X, 2.f), White(), Chosen, Layer + 5);
				Box(At + FVector2f(0.f, Size.Y - 2.f), FVector2f(Size.X, 2.f), White(), Chosen, Layer + 5);
				Box(At, FVector2f(2.f, Size.Y), White(), Chosen, Layer + 5);
				Box(At + FVector2f(Size.X - 2.f, 0.f), FVector2f(2.f, Size.Y), White(), Chosen, Layer + 5);
			}
		}
		// The picked up item follows the finger: green where it may lie, red where it may not.
		if (bDragging)
		{
			for (const FPlayerHud::FItem& Item : Hud->Items)
			{
				if (Item.InstanceId != Held) { continue; }
				const FPlayerHud::FInfo* Info = Hud->Info.Find(Item.Id);
				const int32 W = Info ? Info->Width : 1, H = Info ? Info->Height : 1;
				const FIntPoint To = DropCell();
				const FVector2f Size(W * Cell - 2.f, H * Cell - 2.f);
				Box(FVector2f(To.X * Cell + 1.f, To.Y * Cell + 1.f), Size, White(),
					Hud->FitsAt(Held, To.X, To.Y) ? FLinearColor(0.1f, 0.8f, 0.3f, 0.35f) : FLinearColor(0.9f, 0.15f, 0.1f, 0.35f), Layer + 6);
				if (Info && Info->Thumb.IsValid())
				{
					const float Side = FMath::Min(Size.X, Size.Y);
					Box(Pointer - FVector2f(Side, Side) * 0.5f, FVector2f(Side, Side), Info->Thumb.Get(), FLinearColor::White, Layer + 7);
				}
			}
		}
		return Layer + 8;
	}

private:
	FIntPoint DropCell() const { return FIntPoint(FMath::FloorToInt(Pointer.X / Cell), FMath::FloorToInt(Pointer.Y / Cell)) - Grab; }

	uint32 Held = 0;
	FIntPoint Grab = FIntPoint::ZeroValue;
	FVector2f Pressed = FVector2f::ZeroVector, Pointer = FVector2f::ZeroVector;
	double PressedAt = 0;
	bool bDragging = false;
};

FPlayerHud::FPlayerHud() {}

/**
 * The hero's picture in the inventory: hold the button and move up or down to tilt, the mouse wheel to turn the hero. The picture itself comes from
 * FHeroPreview; this only shows it and tells it what the player does.
 */
class SHeroPreviewView : public SCompoundWidget
{
public:
	SLATE_BEGIN_ARGS(SHeroPreviewView) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&, TSharedRef<FPlayerHud> InHud)
	{
		Hud = InHud;
		ChildSlot
		[
			SNew(SImage).Image_Lambda([this]() -> const FSlateBrush*
			{
				const TSharedPtr<FPlayerHud> Owner = Hud.Pin();
				return Owner && Owner->Preview && Owner->Preview->IsOpen() ? Owner->Preview->Brush() : FCoreStyle::Get().GetDefaultBrush();
			})
		];
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent& Event) override
	{
		if (Event.GetEffectingButton() != EKeys::LeftMouseButton) { return FReply::Unhandled(); }
		bDrag = true;
		return FReply::Handled().CaptureMouse(AsShared());
	}

	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent& Event) override
	{
		if (!bDrag || Event.GetEffectingButton() != EKeys::LeftMouseButton) { return FReply::Unhandled(); }
		bDrag = false;
		return FReply::Handled().ReleaseMouseCapture();
	}

	virtual FReply OnMouseMove(const FGeometry&, const FPointerEvent& Event) override
	{
		const TSharedPtr<FPlayerHud> Owner = Hud.Pin();
		if (!bDrag || !Owner) { return FReply::Unhandled(); }
		// holding the button and moving up or down tilts the camera
		Owner->PreviewTilt = FMath::Clamp(Owner->PreviewTilt + Event.GetCursorDelta().Y * 0.3f, -10.f, 60.f);
		Owner->PreviewView();
		return FReply::Handled();
	}

	virtual FReply OnMouseWheel(const FGeometry&, const FPointerEvent& Event) override
	{
		const TSharedPtr<FPlayerHud> Owner = Hud.Pin();
		if (!Owner) { return FReply::Unhandled(); }
		Owner->PreviewSpin(Event.GetWheelDelta() * 18.f);   // the wheel turns the hero a little, smoothly
		return FReply::Handled();
	}

private:
	TWeakPtr<FPlayerHud> Hud;
	bool bDrag = false;
};
FPlayerHud::~FPlayerHud() { Detach(); }

/** The round button with a bag on it that opens the inventory. */
class SBagButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SBagButton) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Portrait, Portrait); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), Round(), ESlateDrawEffect::None, FLinearColor(0.05f, 0.1f, 0.14f, 0.92f));
		auto Line = [&](std::initializer_list<FVector2f> Points, float Thickness)
		{
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2f>(Points), ESlateDrawEffect::None,
				FLinearColor(0.95f, 0.85f, 0.6f, 1.f), true, Thickness);
		};
		Line({ {20, 26}, {44, 26}, {50, 44}, {46, 50}, {18, 50}, {14, 44}, {20, 26} }, 3.f);      // the sack
		Line({ {25, 26}, {26, 17}, {32, 13}, {38, 17}, {39, 26} }, 3.f);                          // its handle
		Line({ {24, 37}, {40, 37} }, 2.5f);                                                       // the flap
		return Layer + 2;
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override
	{
		if (TSharedPtr<FPlayerHud> Hud = Owner.Pin()) { Hud->ToggleWindow(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The round button above the inventory one: opens the stats window. A number on it: points waiting to be spent. */
class SStatsButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SStatsButton) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Portrait, Portrait); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), Round(), ESlateDrawEffect::None, FLinearColor(0.05f, 0.1f, 0.14f, 0.92f));
		const FLinearColor Gold(0.95f, 0.85f, 0.6f, 1.f);
		for (int32 i = 0; i < 3; ++i)     // three rising columns
		{
			const float X = 20.f + 12.f * i, Top = 38.f - 11.f * i;
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2f>{ {X, 48}, {X, Top} },
				ESlateDrawEffect::None, Gold, true, 7.f);
		}
		const TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (Hud && Hud->Progress.Points > 0)
		{
			FSlateDrawElement::MakeBox(Out, Layer + 2, Geometry.ToPaintGeometry(FVector2f(30, 20), FSlateLayoutTransform(FVector2f(40, -4))),
				White(), ESlateDrawEffect::None, FLinearColor(0.8f, 0.15f, 0.1f, 1.f));
			FSlateDrawElement::MakeText(Out, Layer + 3, Geometry.ToPaintGeometry(FVector2f(28, 18), FSlateLayoutTransform(FVector2f(43, -3))),
				FString::FromInt(Hud->Progress.Points), FCoreStyle::GetDefaultFontStyle("Bold", 12), ESlateDrawEffect::None, FLinearColor::White);
		}
		return Layer + 4;
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override
	{
		if (TSharedPtr<FPlayerHud> Hud = Owner.Pin()) { Hud->ToggleStats(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The round gear button left of the inventory one: opens the settings menu. */
class SSettingsButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SSettingsButton) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Portrait, Portrait); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), Round(), ESlateDrawEffect::None, FLinearColor(0.05f, 0.1f, 0.14f, 0.92f));
		const FLinearColor Gold(0.95f, 0.85f, 0.6f, 1.f);
		const FVector2f Centre(32.f, 32.f);
		auto Spoke = [&](float Angle, float Radius) { return Centre + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Radius; };
		TArray<FVector2f> Ring;
		for (int32 i = 0; i <= 24; ++i) { Ring.Add(Spoke(UE_TWO_PI * i / 24.f, 11.f)); }
		FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Ring, ESlateDrawEffect::None, Gold, true, 4.f);
		for (int32 i = 0; i < 8; ++i)     // the teeth
		{
			const float Angle = UE_TWO_PI * i / 8.f;
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2f>{ Spoke(Angle, 12.f), Spoke(Angle, 18.f) },
				ESlateDrawEffect::None, Gold, true, 5.f);
		}
		return Layer + 2;
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override
	{
		if (TSharedPtr<FPlayerHud> Hud = Owner.Pin()) { Hud->bSettings = !Hud->bSettings; }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The top left corner: a sword with the damage, a shield with the armor. It only shows; taps pass to the map. */
class SStatBox : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SStatBox) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(140.f, 92.f); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (!Hud.IsValid())
		{
			return Layer;
		}
		FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), White(), ESlateDrawEffect::None, FLinearColor(0.02f, 0.03f, 0.04f, 0.8f));
		const FLinearColor Gold(0.95f, 0.85f, 0.6f, 1.f), Coin(1.f, 0.72f, 0.1f, 1.f);
		auto Line = [&](std::initializer_list<FVector2f> Points)
		{
			FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2f>(Points), ESlateDrawEffect::None, Gold, true, 2.5f);
		};
		Line({ {11, 29}, {29, 11}, {32, 8}, {31, 13}, {14, 31} });          // the blade
		Line({ {8, 24}, {18, 34} });                                        // the guard
		Line({ {13, 29}, {7, 35} });                                        // the grip
		Line({ {10, 40}, {30, 40}, {29, 52}, {20, 60}, {11, 52}, {10, 40} });   // the shield
		const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", 15);
		auto Text = [&](float Y, const FString& Value)
		{
			FSlateDrawElement::MakeText(Out, Layer + 1, Geometry.ToPaintGeometry(FVector2f(96.f, 24.f), FSlateLayoutTransform(FVector2f(42.f, Y))),
				Value, Font, ESlateDrawEffect::None, FLinearColor::White);
		};
		Text(10.f, FString::Printf(TEXT("dmg: %u"), Hud->Dmg));
		Text(39.f, FString::Printf(TEXT("armor: %u"), Hud->Armor));
		TArray<FVector2f> Round;
		for (int32 i = 0; i <= 20; ++i)
		{
			const float A = i * UE_TWO_PI / 20;
			Round.Add(FVector2f(20.f + FMath::Cos(A) * 10.f, 76.f + FMath::Sin(A) * 10.f));
		}
		FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Round, ESlateDrawEffect::None, Coin, true, 3.f);
		FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), TArray<FVector2f>{ {20, 71}, {20, 81} }, ESlateDrawEffect::None, Coin, true, 3.f);
		Text(65.f, FString::Printf(TEXT("gold: %u"), Hud->Gold));
		return Layer + 2;
	}
};

void FPlayerHud::SetVitals(uint32 NewHp, uint32 NewMaxHp, uint32 NewMana, uint32 NewMaxMana)
{
	Hp = NewHp;
	MaxHp = NewMaxHp;
	Mana = NewMana;
	MaxMana = NewMaxMana;
}

void FPlayerHud::SetHero(const FString& Name, const FString& HeroClass)
{
	HeroName = Name;
	ClassName = HeroClass;
}

void FPlayerHud::Build()
{
	const FSlateFontInfo Small = FCoreStyle::GetDefaultFontStyle("Regular", 10);
	TWeakPtr<FPlayerHud> Self = AsShared();
	// one labelled slider of the hero picture: 0 turn (0 to 360 degrees), 1 tilt (-10 to 60), 2 zoom (0 whole hero, 1 head)
	auto PreviewSlider = [Self, Small](const TCHAR* Label, int32 Kind) -> TSharedRef<SWidget>
	{
		return SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0.f, 0.f, 6.f, 0.f)
			[ SNew(SBox).WidthOverride(34.f) [ SNew(STextBlock).Font(Small).Text(FText::FromString(Label)) ] ]
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
			[
				SNew(SSlider).Orientation(Orient_Horizontal)
				.Value_Lambda([Self, Kind]()
				{
					const TSharedPtr<FPlayerHud> Hud = Self.Pin();
					if (!Hud) { return 0.f; }
					return Kind == 0 ? FMath::Fmod(Hud->PreviewTurn + 3600.f, 360.f) / 360.f : Kind == 1 ? (Hud->PreviewTilt + 10.f) / 70.f : (Hud->PreviewZoom - 0.26f) / 0.72f;
				})
				.OnValueChanged_Lambda([Self, Kind](float Value)
				{
					const TSharedPtr<FPlayerHud> Hud = Self.Pin();
					if (!Hud) { return; }
					if (Kind == 0) { Hud->PreviewTurn = Hud->PreviewGoal = Value * 360.f; }
					else if (Kind == 1) { Hud->PreviewTilt = Value * 70.f - 10.f; }
					else { Hud->PreviewZoom = 0.26f + Value * 0.72f; }
					Hud->PreviewView();
				})
			];
	};
	auto ExpFraction = [Self]()
	{
		const TSharedPtr<FPlayerHud> Hud = Self.Pin();
		if (!Hud || !Hud->Progress.Level) { return 0.f; }
		const FProgress& Xp = Hud->Progress;
		return Xp.ExpNext ? FMath::Clamp(static_cast<float>(Xp.Exp) / Xp.ExpNext, 0.f, 1.f) : 1.f;
	};
	static const FSlateRoundedBoxBrush ExpTrack(FLinearColor::White, 5.f,
		FLinearColor(0.55f, 0.41f, 0.22f), 1.f, FVector2f(300.f, 22.f));
	static const FSlateRoundedBoxBrush ExpFill(FLinearColor::White, 4.f, FVector2f(300.f, 20.f));

	// A bar: dark back, coloured fill (a sized box inside), numbers on top.
	auto Bar = [Self, Small](bool bHealth)
	{
		return SNew(SBox).HeightOverride(18.f).WidthOverride(BarWidth)
		[
			SNew(SOverlay)
			+ SOverlay::Slot() [ SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.02f, 0.03f, 0.9f)) ]
			+ SOverlay::Slot().HAlign(HAlign_Left)
			[
				SNew(SBox)
				.WidthOverride_Lambda([Self, bHealth]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					if (!Hud) { return 0.f; }
					const uint32 Value = bHealth ? Hud->Hp : Hud->Mana, Max = bHealth ? Hud->MaxHp : Hud->MaxMana;
					return Max ? BarWidth * FMath::Clamp(static_cast<float>(Value) / Max, 0.f, 1.f) : 0.f;
				})
				[ SNew(SBorder).BorderImage(White()).BorderBackgroundColor(bHealth ? HpRed : ManaBlue) ]
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(STextBlock).Font(Small).ShadowOffset(FVector2D(1, 1))
				.Text_Lambda([Self, bHealth]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					return Hud ? FText::FromString(FString::Printf(TEXT("%u / %u"), bHealth ? Hud->Hp : Hud->Mana, bHealth ? Hud->MaxHp : Hud->MaxMana)) : FText();
				})
			]
		];
	};

	// Health in the middle of the bottom edge, the inventory button above the attack buttons (ActionPad). The bottom
	// left is the joystick's. The root lets taps past everything but the button.
	TSharedRef<SBagButton> Bag = SNew(SBagButton);
	Bag->Owner = AsShared();
	TSharedRef<SStatBox> Stats = SNew(SStatBox);
	Stats->Owner = AsShared();
	Stats->SetVisibility(EVisibility::HitTestInvisible);
	TSharedRef<SStatsButton> StatsButton = SNew(SStatsButton);
	StatsButton->Owner = AsShared();
	TSharedRef<SSettingsButton> SettingsButton = SNew(SSettingsButton);
	SettingsButton->Owner = AsShared();
	SAssignNew(Root, SOverlay)
	.Visibility(EVisibility::SelfHitTestInvisible)
	+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(10.f, 10.f, 0.f, 0.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left) [ Stats ]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0.f, 6.f, 0.f, 0.f)
		[
			SNew(SBox).WidthOverride(260.f).Visibility(EVisibility::HitTestInvisible)
			[
				SNew(STextBlock).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Bold", 11))
				.ColorAndOpacity(FLinearColor(0.94f, 0.77f, 0.43f)).ShadowOffset(FVector2D(1, 1))
				.Text_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud ? Hud->QuestLine : FText(); })
			]
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 0.f, 8.f)
	[
		SNew(STapShield)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0, 0, 0, 4)
			[ Bar(true) ]
			+ SVerticalBox::Slot().AutoHeight()
			[
				SNew(SBox).WidthOverride(BarWidth).HeightOverride(22.f)
				[
					SNew(SOverlay)
					+ SOverlay::Slot()
					[ SNew(SBorder).BorderImage(&ExpTrack).BorderBackgroundColor(FLinearColor(0.055f, 0.07f, 0.08f)) ]
					+ SOverlay::Slot().HAlign(HAlign_Left).Padding(1)
					[
						SNew(SBox).WidthOverride_Lambda([ExpFraction]() { return (BarWidth - 2.f) * ExpFraction(); })
						[ SNew(SBorder).BorderImage(&ExpFill).BorderBackgroundColor(FLinearColor(0.17f, 0.48f, 0.52f)) ]
					]
					+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
					[
						SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 10)).ShadowOffset(FVector2D(1, 1))
						.Text_Lambda([Self]()
						{
							const TSharedPtr<FPlayerHud> Hud = Self.Pin();
							if (!Hud || !Hud->Progress.Level) { return FText::FromString(TEXT("Loading XP…")); }
							const FProgress& Xp = Hud->Progress;
							if (!Xp.ExpNext) { return FText::FromString(FString::Printf(TEXT("Level %d  ·  Max level"), Xp.Level)); }
							const uint32 Left = Xp.ExpNext - FMath::Min(Xp.Exp, Xp.ExpNext);
							const uint32 Percent = static_cast<uint64>(Xp.ExpNext - Left) * 100 / Xp.ExpNext;
							return FText::Format(FText::FromString(TEXT("Level {0}  ·  {1}%  ·  {2} XP left")),
								Xp.Level, Percent, FText::AsNumber(Left));
						})
					]
				]
			]
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 84.f, 320.f)
	[
		Bag
	]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 84.f, 320.f + Portrait + 10.f)
	[
		StatsButton
	]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 84.f + Portrait + 10.f, 320.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0.f, 0.f, 0.f, 8.f)
		[
			SNew(STapShield)
			.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bSettings ? EVisibility::Visible : EVisibility::Collapsed; })
			[
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(8.f)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 6.f)
					[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 12)).Text(FText::FromString(TEXT("Settings"))) ]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBox).WidthOverride(150.f)
						[
							SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ContentPadding(8.f)
							.OnClicked_Lambda([Self]()
							{
								if (TSharedPtr<FPlayerHud> Hud = Self.Pin())
								{
									Hud->bSettings = false;
									if (Hud->OnLogout) { Hud->OnLogout(); }
								}
								return FReply::Handled();
							})
							[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 12)).Text(FText::FromString(TEXT("Logout"))) ]
						]
					]
				]
			]
		]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right)
		[
			SettingsButton
		]
	]
	+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
	[
		BuildStatsWindow()
	];

	SAssignNew(Grid, SInventoryGrid);
	Grid->Owner = AsShared();
	SAssignNew(Doll, SEquipmentPanel);
	Doll->Owner = AsShared();
	// The inventory window: title, close button, then the scrolling grid. Centred; it keeps the taps that fall on it.
	SAssignNew(Window, SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
	.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bOpen ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
	[
		SNew(SDPIScaler).DPIScale(2.f)      // the whole inventory window is twice as big
		[
		SNew(STapShield)
		[
		SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(8.f)
		// Every tap on the window (titles, gaps, borders) stops here, so it never sends the hero walking.
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		.OnMouseButtonUp_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SBox).HeightOverride(570.f)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 6.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
					[
						SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 14))
						.Text_Lambda([Self]()
						{
							TSharedPtr<FPlayerHud> Hud = Self.Pin();
							int32 Worn = 0;
							if (Hud) { for (const FItem& Item : Hud->Items) { Worn += Item.bEquipped ? 1 : 0; } }
							return FText::FromString(FString::Printf(TEXT("Inventory   %d items, %d worn"), Hud ? Hud->Items.Num() : 0, Worn));
						})
					]
					+ SHorizontalBox::Slot().AutoWidth()
					[
						SNew(SButton).IsFocusable(false)
						.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->ToggleWindow(); } return FReply::Handled(); })
						[ SNew(STextBlock).Text(FText::FromString(TEXT("Close"))) ]
					]
				]
				+ SVerticalBox::Slot().FillHeight(1.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.f, 0.f, 10.f, 0.f)
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight() [ Doll.ToSharedRef() ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 10.f, 0.f, 0.f)
						[
							// Item view: what was tapped (in the grid or on the hero panel).
							SNew(SBox).WidthOverride(3 * 64.f + 2 * 6.f)
							[
								SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.05f, 0.08f, 0.1f, 1.f)).Padding(8.f)
								[
									SNew(SVerticalBox)
									+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
									[
										SNew(SBox).WidthOverride(56.f).HeightOverride(56.f)
										[
											SNew(SImage)
											.Image_Lambda([Self]() -> const FSlateBrush*
											{
												TSharedPtr<FPlayerHud> Hud = Self.Pin();
												const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
												const FInfo* Info = Item ? Hud->Info.Find(Item->Id) : nullptr;
												return Info && Info->Thumb.IsValid() ? Info->Thumb.Get() : FCoreStyle::Get().GetDefaultBrush();
											})
										]
									]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
									[
										SNew(STextBlock).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Regular", 10))
										.ColorAndOpacity_Lambda([Self]()
										{
											TSharedPtr<FPlayerHud> Hud = Self.Pin();
											const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
											return FSlateColor(Item && Item->bRare ? FLinearColor(0.35f, 0.65f, 1.f) : FLinearColor::White);
										})
										.Text_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud ? Hud->Describe() : FText(); })
									]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
									[
										SNew(SHorizontalBox)
										+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f, 0.f, 2.f, 0.f)
										[
											SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
											.Visibility_Lambda([Self]()
											{
												TSharedPtr<FPlayerHud> Hud = Self.Pin();
												const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
												return Item && !Item->bEquipped ? EVisibility::Visible : EVisibility::Collapsed;
											})
											.OnClicked_Lambda([Self]()
											{
												if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->Moving = Hud->Moving ? 0 : Hud->Selected; }
												return FReply::Handled();
											})
											[
												SNew(STextBlock).Text_Lambda([Self]()
												{
													TSharedPtr<FPlayerHud> Hud = Self.Pin();
													return FText::FromString(Hud && Hud->Moving ? TEXT("Cancel") : TEXT("Move"));
												})
											]
										]
										+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2.f, 0.f, 0.f, 0.f)
										[
											SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
											.Visibility_Lambda([Self]()
											{
												TSharedPtr<FPlayerHud> Hud = Self.Pin();
												const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
												return Item && (Item->bEquipped || Hud->CanWear(Item->InstanceId)) ? EVisibility::Visible : EVisibility::Collapsed;
											})
											.OnClicked_Lambda([Self]()
											{
												if (TSharedPtr<FPlayerHud> Hud = Self.Pin())
												{
													if (const FItem* Item = Hud->Find(Hud->Selected)) { Hud->Wear(Item->InstanceId, !Item->bEquipped); }
												}
												return FReply::Handled();
											})
											[
												SNew(STextBlock).Text_Lambda([Self]()
												{
													TSharedPtr<FPlayerHud> Hud = Self.Pin();
													const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
													return FText::FromString(Item && Item->bEquipped ? TEXT("Take off") : TEXT("Equip"));
												})
											]
										]
									]
								]
							]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 10.f, 0.f, 0.f)
						[
							// Test helpers: all gear off (the naked models), or the best of what the bag holds on.
							SNew(SBox).WidthOverride(3 * 64.f + 2 * 6.f)
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f, 0.f, 2.f, 0.f)
								[
									SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
									.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->UnequipAll(); } return FReply::Handled(); })
									[ SNew(STextBlock).Text(FText::FromString(TEXT("De-equip all"))) ]
								]
								+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2.f, 0.f, 0.f, 0.f)
								[
									SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
									.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->EquipBest(); } return FReply::Handled(); })
									[ SNew(STextBlock).Text(FText::FromString(TEXT("Equip best gear"))) ]
								]
							]
						]
					]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(0.f, 0.f, 10.f, 0.f)
					[
						// the hero's picture with its own light: drag to turn, wheel or slider to zoom
						SNew(SBox).WidthOverride(FHeroPreview::Width)
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()
							[
								SNew(SBox).HeightOverride(FHeroPreview::Height)
								[
									SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 1.f)).Padding(0.f)
									[ SNew(SHeroPreviewView, AsShared()) ]
								]
							]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f) [ PreviewSlider(TEXT("Turn"), 0) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f, 0.f, 0.f) [ PreviewSlider(TEXT("Tilt"), 1) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f, 0.f, 0.f) [ PreviewSlider(TEXT("Zoom"), 2) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
							[
								SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
								.OnClicked_Lambda([Self]()
								{
									if (TSharedPtr<FPlayerHud> Hud = Self.Pin())
									{
										Hud->PreviewTurn = Hud->PreviewGoal = 0.f; Hud->PreviewTilt = 4.f; Hud->PreviewZoom = 0.445f;
										Hud->PreviewView();
									}
									return FReply::Handled();
								})
								[ SNew(STextBlock).Text(FText::FromString(TEXT("Reset view"))) ]
							]
						]
					]
					+ SHorizontalBox::Slot().AutoWidth()
					[
						// seven cells wide; a finger drags the bag up and down, and it bounces at the ends
						SNew(SBox).WidthOverride(GridWidth * Cell + 18.f)
						[
							SNew(SScrollBox).Orientation(Orient_Vertical).AllowOverscroll(EAllowOverscroll::Yes)
							.ScrollBarThickness(FVector2D(14.f, 14.f))
							+ SScrollBox::Slot() [ Grid.ToSharedRef() ]
						]
					]
				]
			]
		]
		]
		]
	];
}

FText FPlayerHud::ItemName(int32 Id) const
{
	const FInfo* Item = Info.Find(Id);
	return Item ? FText::FromString(Item->Name) : FText::Format(FText::FromString(TEXT("Item {0}")), Id);
}

void FPlayerHud::Attach()
{
	if (!GEngine || !GEngine->GameViewport)
	{
		return;
	}
	if (!Root)
	{
		Build();
	}
	GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
	GEngine->GameViewport->RemoveViewportWidgetContent(Window.ToSharedRef());
	GEngine->GameViewport->AddViewportWidgetContent(Root.ToSharedRef(), 6);
	GEngine->GameViewport->AddViewportWidgetContent(Window.ToSharedRef(), 7);
	if (!bCatalogueAsked)
	{
		FetchCatalogue();
	}
}

void FPlayerHud::Detach()
{
	PreviewClose();
	if (GEngine && GEngine->GameViewport && Root)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
		GEngine->GameViewport->RemoveViewportWidgetContent(Window.ToSharedRef());
	}
}

void FPlayerHud::Hide()
{
	bOpen = false;
	bStats = false;
	bSettings = false;
	Progress = FProgress();
	Items.Reset();
	Got.Reset();
	SetVitals(0, 0, 0, 0);
	SetHero(FString(), FString());
	Detach();
}

void FPlayerHud::SetLook(uint8 HeroClass, uint32 Gear, uint8 Rare)
{
	LookClass = HeroClass;
	LookGear = Gear;
	LookRare = Rare;
	bLook = true;
	if (Preview && Preview->IsOpen()) { Preview->Dress(HeroClass, Gear, Rare); }
}

void FPlayerHud::PreviewOpen()
{
	UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
	APawn* Own = World ? UGameplayStatics::GetPlayerPawn(World, 0) : nullptr;
	if (!bLook || !Own) { return; }
	if (!Preview) { Preview = MakeShared<FHeroPreview>(); }
	Preview->Open(*World, *Own, LookClass, LookGear, LookRare);
	Preview->View(PreviewTurn, PreviewTilt, PreviewZoom);
}

void FPlayerHud::PreviewSpin(float Degrees)
{
	if (!SpinHandle.IsValid()) { PreviewGoal = PreviewTurn; }
	PreviewGoal += Degrees;
	if (SpinHandle.IsValid()) { return; }
	TWeakPtr<FPlayerHud> Self = AsShared();
	SpinHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Self](float Delta)
	{
		const TSharedPtr<FPlayerHud> Hud = Self.Pin();
		if (!Hud) { return false; }
		const float Left = Hud->PreviewGoal - Hud->PreviewTurn;
		const bool bDone = FMath::Abs(Left) < 0.3f;
		Hud->PreviewTurn = bDone ? Hud->PreviewGoal : Hud->PreviewTurn + Left * FMath::Min(1.f, Delta * 9.f);
		Hud->PreviewView();
		if (bDone) { Hud->SpinHandle.Reset(); }
		return !bDone;
	}));
}

void FPlayerHud::PreviewClose()
{
	if (SpinHandle.IsValid()) { FTSTicker::GetCoreTicker().RemoveTicker(SpinHandle); SpinHandle.Reset(); }
	if (Preview) { Preview->Close(); }
}

void FPlayerHud::PreviewView()
{
	if (Preview && Preview->IsOpen()) { Preview->View(PreviewTurn, PreviewTilt, PreviewZoom); }
}

void FPlayerHud::ToggleWindow()
{
	bOpen = !bOpen;
	if (bOpen) { PreviewOpen(); } else { PreviewClose(); }
	bStats = false;
	bSettings = false;
	Selected = 0;
	Moving = 0;
	if (bOpen)
	{
		Items.Reset();
		Got.Reset();
		OpenedAt = FPlatformTime::Seconds();
		if (OnOpenInventory) { OnOpenInventory(); }
	}
}

void FPlayerHud::ToggleStats()
{
	bStats = !bStats;
	bOpen = false;
	bSettings = false;
	if (bStats && OnOpenStats) { OnOpenStats(); }
}

/** Level and experience on top, then the three attributes, each with +1 and +5 while there are points to spend. */
TSharedRef<SWidget> FPlayerHud::BuildStatsWindow()
{
	TWeakPtr<FPlayerHud> Self = AsShared();
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	const FSlateFontInfo Bold = FCoreStyle::GetDefaultFontStyle("Bold", 14);
	auto Text = [Self](const FSlateFontInfo& Use, TFunction<FString(const FPlayerHud&)> Value)
	{
		return SNew(STextBlock).Font(Use).Text_Lambda([Self, Value]()
		{
			TSharedPtr<FPlayerHud> Hud = Self.Pin();
			return Hud ? FText::FromString(Value(*Hud)) : FText();
		});
	};
	auto Add = [Self, Font](int32 Attribute, int32 Count)
	{
		return SNew(SButton).IsFocusable(false)
			.IsEnabled_Lambda([Self, Count]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->Progress.Points >= Count; })
			.OnClicked_Lambda([Self, Attribute, Count]()
			{
				TSharedPtr<FPlayerHud> Hud = Self.Pin();
				if (Hud && Hud->OnAddStat) { Hud->OnAddStat(Attribute, Count); }
				return FReply::Handled();
			})
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(FString::Printf(TEXT("+%d"), Count))) ];
	};
	TSharedRef<SVerticalBox> Rows = SNew(SVerticalBox);
	const TCHAR* Names[] = { TEXT("Strength (STR)"), TEXT("Agility (AGI)"), TEXT("Energy (ENE)") };
	for (int32 i = 0; i < 3; ++i)
	{
		const FString Name = Names[i];
		Rows->AddSlot().AutoHeight().Padding(0.f, 3.f)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
			[ Text(Font, [Name, i](const FPlayerHud& Hud) { return FString::Printf(TEXT("%s: %d"), *Name, Hud.Progress.Attribute[i]); }) ]
			+ SHorizontalBox::Slot().AutoWidth().Padding(4.f, 0.f) [ Add(i, 1) ]
			+ SHorizontalBox::Slot().AutoWidth() [ Add(i, 5) ]
		];
	}
	return SNew(SBox)
		.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bStats ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
		[
			SNew(SDPIScaler).DPIScale(1.6f)
			[
				SNew(STapShield)
				[
					SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(10.f)
					[
						SNew(SBox).WidthOverride(300.f)
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight()
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
								[ Text(Bold, [](const FPlayerHud& Hud) { return FString::Printf(TEXT("%s   level %d"), *Hud.HeroName, Hud.Progress.Level); }) ]
								+ SHorizontalBox::Slot().AutoWidth()
								[
									SNew(SButton).IsFocusable(false)
									.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->ToggleStats(); } return FReply::Handled(); })
									[ SNew(STextBlock).Text(FText::FromString(TEXT("Close"))) ]
								]
							]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 2.f)
							[ Text(Font, [](const FPlayerHud& Hud) { return FString::Printf(TEXT("Experience %u / %u"), Hud.Progress.Exp, Hud.Progress.ExpNext); }) ]
							+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left)
							[
								SNew(SBox).HeightOverride(8.f)
								.WidthOverride_Lambda([Self]()
								{
									TSharedPtr<FPlayerHud> Hud = Self.Pin();
									return Hud && Hud->Progress.ExpNext ? 300.f * FMath::Clamp(float(Hud->Progress.Exp) / Hud->Progress.ExpNext, 0.f, 1.f) : 0.f;
								})
								[ SNew(SBorder).BorderImage(White()).BorderBackgroundColor(Chosen) ]
							]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 10.f, 0.f, 4.f)
							[ Text(Bold, [](const FPlayerHud& Hud) { return FString::Printf(TEXT("Points to add: %d"), Hud.Progress.Points); }) ]
							+ SVerticalBox::Slot().AutoHeight() [ Rows ]
						]
					]
				]
			]
		];
}

const FPlayerHud::FItem* FPlayerHud::Find(uint32 InstanceId) const
{
	for (const FItem& Item : Items)
	{
		if (InstanceId != 0 && Item.InstanceId == InstanceId) { return &Item; }
	}
	return nullptr;
}

const FPlayerHud::FItem* FPlayerHud::WornIn(const FString& Slot) const
{
	for (const FItem& Item : Items)
	{
		const FInfo* Candidate = Info.Find(Item.Id);
		if (Item.bEquipped && Candidate && Candidate->Slot == Slot) { return &Item; }
	}
	return nullptr;
}

/** The detail panel's text for the tapped item. */
FText FPlayerHud::Describe() const
{
	const FItem* Item = Find(Selected);
	if (!Item)
	{
		return FText::FromString(TEXT("Tap an item to see it.\nHold or drag it to move it."));
	}
	const FInfo* Entry = Info.Find(Item->Id);
	if (!Entry || Entry->Name.IsEmpty())
	{
		return FText::FromString(FString::Printf(TEXT("Item %d"), Item->Id));
	}
	auto Nice = [](FString Text) { Text = Text.ToLower(); if (!Text.IsEmpty()) { Text[0] = FChar::ToUpper(Text[0]); } return Text; };
	const bool bPotion = Entry->Slot == TEXT("POTION");
	FString Out = (Item->bRare ? TEXT("Rare ") : TEXT("")) + Entry->Name + TEXT("\n");
	Out += Nice(Entry->Slot) + (Entry->Grade > 0 ? FString::Printf(TEXT(", grade %d"), Entry->Grade) : FString()) + TEXT("\n");
	Out += Entry->HeroClass.IsEmpty() ? TEXT("For every class\n") : FString::Printf(TEXT("For %s only\n"), *Nice(Entry->HeroClass));
	if (Entry->Dmg > 0) { Out += FString::Printf(TEXT("+%d dmg\n"), Entry->Dmg * (Item->bRare ? 3 : 2) / 2); }
	if (Entry->Armor > 0) { Out += FString::Printf(TEXT("+%d armor\n"), Entry->Armor * (Item->bRare ? 3 : 2) / 2); }
	if (Item->Quantity > 1) { Out += FString::Printf(TEXT("Quantity %d\n"), Item->Quantity); }
	if (Entry->Grade > 0 && !bPotion) { Out += TEXT("Set: 2 pieces of a grade +30%, 4 +40%, all 7 +60%\n"); }
	Out += Moving ? TEXT("Tap a cell to put it there") : Item->bEquipped ? TEXT("Worn") : bPotion ? TEXT("Used from the backpack") : TEXT("In the backpack");
	return FText::FromString(Out);
}

bool FPlayerHud::FitsAt(uint32 InstanceId, int32 X, int32 Y) const
{
	const FItem* Item = Find(InstanceId);
	if (!Item)
	{
		return false;
	}
	auto SizeOf = [this](int32 Id) { const FInfo* Entry = Info.Find(Id); return Entry ? FIntPoint(Entry->Width, Entry->Height) : FIntPoint(1, 1); };
	const FIntPoint Size = SizeOf(Item->Id);
	if (X < 0 || Y < 0 || X + Size.X > GridWidth || Y + Size.Y > GridHeight)
	{
		return false;
	}
	for (const FItem& Other : Items)
	{
		const FIntPoint Theirs = SizeOf(Other.Id);
		if (!Other.bEquipped && Other.InstanceId != InstanceId && X < Other.X + Theirs.X && Other.X < X + Size.X
			&& Y < Other.Y + Theirs.Y && Other.Y < Y + Size.Y)
		{
			return false;
		}
	}
	return true;
}

void FPlayerHud::MoveTo(uint32 InstanceId, int32 X, int32 Y)
{
	const FItem* Item = Find(InstanceId);
	if (Item && !Item->bEquipped && (Item->X != X || Item->Y != Y) && FitsAt(InstanceId, X, Y) && OnMoveItem)
	{
		OnMoveItem(InstanceId, X, Y);
		Refresh();
	}
}

bool FPlayerHud::CanWear(uint32 InstanceId) const
{
	const FItem* Item = Find(InstanceId);
	const FInfo* Entry = Item ? Info.Find(Item->Id) : nullptr;
	return Entry && Entry->Slot != TEXT("POTION");
}

void FPlayerHud::Wear(uint32 InstanceId, bool bOn)
{
	Moving = 0;
	if (OnEquipItem)
	{
		OnEquipItem(InstanceId, bOn);
		Refresh();
	}
}

void FPlayerHud::UnequipAll()
{
	Moving = 0;
	if (OnEquipAll)
	{
		OnEquipAll(0);   // one message: the server takes everything off in one step
		Refresh();
	}
}

void FPlayerHud::EquipBest()
{
	Moving = 0;
	if (OnEquipAll)
	{
		OnEquipAll(1);   // one message: the server picks the best item of each place and puts them all on
		Refresh();
	}
}

void FPlayerHud::Refresh()
{
	for (bool& bGot : Got) { bGot = false; }
	OpenedAt = FPlatformTime::Seconds();
}

bool FPlayerHud::NeedsInventory() const
{
	if (!bOpen || FPlatformTime::Seconds() - OpenedAt < 1.0) { return false; }
	for (const bool bGot : Got) { if (!bGot) { return true; } }
	return Got.IsEmpty();
}

void FPlayerHud::AddItem(int32 Index, int32 Count, const FItem& Item)
{
	if (Count <= 0)
	{
		Items.Reset();
		Got.Init(true, 0);
		Got.Add(true); // an empty inventory is complete
		return;
	}
	if (Items.Num() != Count)
	{
		Items.Init(FItem(), Count);
		Got.Init(false, Count);
	}
	if (Index >= 0 && Index < Count)
	{
		Items[Index] = Item;
		Got[Index] = true;
		FetchThumb(Item.Id);
	}
}

void FPlayerHud::FetchCatalogue()
{
	bCatalogueAsked = true;
	TWeakPtr<FPlayerHud> Self = AsShared();
	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
	Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/items")));
	Request->SetVerb(TEXT("GET"));
	Request->OnProcessRequestComplete().BindLambda([Self](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
	{
		TSharedPtr<FPlayerHud> Hud = Self.Pin();
		if (!Hud) { return; }
		TArray<TSharedPtr<FJsonValue>> List;
		if (!bOk || !Response.IsValid() || Response->GetResponseCode() != 200
			|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Response->GetContentAsString()), List))
		{
			Hud->bCatalogueAsked = false; // asked again at the next level
			return;
		}
		for (const TSharedPtr<FJsonValue>& Value : List)
		{
			const TSharedPtr<FJsonObject> Object = Value->AsObject();
			if (!Object) { continue; }
			FInfo& Info = Hud->Info.FindOrAdd(static_cast<int32>(Object->GetNumberField(TEXT("id"))));
			Info.Name = Object->GetStringField(TEXT("name"));
			Info.Slot = Object->GetStringField(TEXT("slot"));
			Object->TryGetStringField(TEXT("heroClass"), Info.HeroClass); // null for potions
			Info.Grade = Object->HasTypedField<EJson::Number>(TEXT("grade")) ? static_cast<int32>(Object->GetNumberField(TEXT("grade"))) : 0;
			Info.Width = static_cast<int32>(Object->GetNumberField(TEXT("width")));
			Info.Height = static_cast<int32>(Object->GetNumberField(TEXT("height")));
			Object->TryGetNumberField(TEXT("dmg"), Info.Dmg);
			Object->TryGetNumberField(TEXT("armor"), Info.Armor);
		}
	});
	Request->ProcessRequest();
}

void FPlayerHud::FetchThumb(int32 ItemId)
{
	FInfo& Entry = Info.FindOrAdd(ItemId);
	if (Entry.bAsked)
	{
		return;
	}
	Entry.bAsked = true;
	TWeakPtr<FPlayerHud> Self = AsShared();
	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
	const FString Path = FString::Printf(TEXT("/game/api/items/%d/thumb"), ItemId);
	Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), *Path));
	Request->SetVerb(TEXT("GET"));
	Request->OnProcessRequestComplete().BindLambda([Self, ItemId](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
	{
		TSharedPtr<FPlayerHud> Hud = Self.Pin();
		if (!Hud || !bOk || !Response.IsValid() || Response->GetResponseCode() != 200) { return; }
		IImageWrapperModule& Images = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper"));
		TSharedPtr<IImageWrapper> Png = Images.CreateImageWrapper(EImageFormat::PNG);
		TArray<uint8> Raw;
		if (!Png || !Png->SetCompressed(Response->GetContent().GetData(), Response->GetContentLength())
			|| !Png->GetRaw(ERGBFormat::BGRA, 8, Raw))
		{
			return;
		}
		FInfo& Done = Hud->Info.FindOrAdd(ItemId);
		Done.Thumb = FSlateDynamicImageBrush::CreateWithImageData(FName(*FString::Printf(TEXT("ItemThumb%d"), ItemId)),
			FVector2f(Png->GetWidth(), Png->GetHeight()), Raw);
	});
	Request->ProcessRequest();
}
