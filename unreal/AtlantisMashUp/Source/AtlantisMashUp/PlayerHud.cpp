#include "PlayerHud.h"

#include "ClientEndpoint.h"
#include "ActionPad.h"
#include "HudArt.h"
#include "StoneArt.h"
#include "DamageArt.h"
#include "ExpArt.h"
#include "Gains.h"
#include "HeroFx.h"
#include "ServerAuto.h"
#include "SkillMenu.h"
#include "ArenaMenu.h"
#include "BossBook.h"
#include "Leaderboard.h"
#include "MobSpells.h"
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
#include "Widgets/SOverlay.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr float Cell = 36.f;          // one inventory cell on the screen
	constexpr float RoundButton = 82.f;   // the bag, skills and stats buttons at the right edge

	const FSlateBrush* White() { return FCoreStyle::Get().GetBrush("WhiteBrush"); }

	/** A round glass button with a white sign; Number: points waiting to be spent, 0 for none. */
	int32 PaintRound(FSlateWindowElementList& Out, const FGeometry& Geometry, int32 Layer, HudArt::EPart Sign, int32 Number)
	{
		const HudArt::FPen Pen{ Out, Geometry };
		const float R = RoundButton / 2.f;
		Pen.Picture(Layer, FVector2f(R, R), R, HudArt::EPart::Button);
		Pen.Picture(Layer + 1, FVector2f(R, R), R * 0.68f, Sign);
		if (Number > 0) { Pen.Badge(Layer + 2, FVector2f(R * 1.7f, R * 0.3f), Number, true); }
		return Layer + 4;
	}

	struct FPlace { const TCHAR* Slot; const TCHAR* Label; int32 Col, Row; };
	const FPlace Places[] = {
		{ TEXT("HELM"), TEXT("Helm"), 1, 0 }, { TEXT("WEAPON"), TEXT("Weapon 1"), 0, 1 }, { TEXT("ARMOR"), TEXT("Armor"), 1, 1 },
		{ TEXT("OFFHAND"), TEXT("Weapon 2"), 2, 1 }, { TEXT("GLOVES"), TEXT("Gloves"), 0, 2 }, { TEXT("PANTS"), TEXT("Pants"), 1, 2 },
		{ TEXT("BOOTS"), TEXT("Boots"), 2, 2 } };

	const FLinearColor Chosen(1.f, 0.85f, 0.2f, 1.f);

	/** The soft white outline of every item picture, by item: tinted, it is the glow behind a rare one. */
	TMap<int32, TSharedPtr<FSlateDynamicImageBrush>> Halos;

	/** The picture's shape (BGRA), blurred and white. */
	void MakeHalo(int32 ItemId, const TArray<uint8>& Raw, int32 Wide, int32 High)
	{
		if (Halos.Contains(ItemId) || Raw.Num() < Wide * High * 4 || Wide < 8 || High < 8) { return; }
		TArray<float> From, To;
		From.SetNumUninitialized(Wide * High);
		To.SetNumUninitialized(Wide * High);
		for (int32 i = 0; i < Wide * High; ++i) { From[i] = Raw[i * 4 + 3] / 255.f; }
		const int32 Reach = FMath::Max(1, Wide / 28);
		for (int32 Pass = 0; Pass < 6; ++Pass)      // three soft passes along each way
		{
			const bool bAcross = Pass % 2 == 0;
			for (int32 Y = 0; Y < High; ++Y)
			{
				for (int32 X = 0; X < Wide; ++X)
				{
					float Sum = 0;
					for (int32 k = -Reach; k <= Reach; ++k)
					{
						const int32 AtX = X + (bAcross ? k : 0), AtY = Y + (bAcross ? 0 : k);
						if (AtX >= 0 && AtX < Wide && AtY >= 0 && AtY < High) { Sum += From[AtY * Wide + AtX]; }
					}
					To[Y * Wide + X] = Sum / (2 * Reach + 1);
				}
			}
			Swap(From, To);
		}
		TArray<uint8> Out;
		Out.Init(255, Wide * High * 4);
		for (int32 i = 0; i < Wide * High; ++i) { Out[i * 4 + 3] = static_cast<uint8>(FMath::Clamp(From[i] * 1.6f, 0.f, 1.f) * 255.f); }
		Halos.Add(ItemId, FSlateDynamicImageBrush::CreateWithImageData(FName(*FString::Printf(TEXT("ItemHalo%d"), ItemId)), FVector2f(Wide, High), Out));
	}

	/** Mage and Medic deal magic damage, Rifle and Warrior physical (DamageKind.java). Class: 0 rifle, 1 mage, 2 warrior, 3 medic. */
	const TCHAR* School(int32 HeroClass) { return HeroClass == 1 || HeroClass == 3 ? TEXT("magic") : TEXT("physical"); }
	/** The attribute that raises a class's own damage: 0 strength, 1 agility, 2 energy. */
	int32 MainAttribute(int32 HeroClass) { return HeroClass == 2 ? 0 : HeroClass == 0 ? 1 : 2; }

	// The same as in ItemService.java.
	constexpr int32 WeaponStone = 991, ArmorStone = 992, LevelsPerGrade = 15, SafeEvery = 3;

	/** An item's damage or armor with its rare half more and 5 % of the base a level, with a decimal when it has one. */
	FString Worth(int32 Base, bool bRare, int32 Plus)
	{
		const int32 Tenths = FMath::RoundToInt(Base * ((bRare ? 30 : 20) + Plus) / 2.f);
		return Tenths % 10 ? FString::Printf(TEXT("%d.%d"), Tenths / 10, Tenths % 10) : FString::FromInt(Tenths / 10);
	}

	/** In the top left corner of an item's picture: its grade (G1; 0 for what has none), and the upgrade level after it (under it in a cell of one). */
	void PaintGrade(FSlateWindowElementList& Out, const FGeometry& Geometry, int32 Layer, const FVector2f& At, float Wide, int32 Grade, int32 Plus)
	{
		float X = 0.f;
		auto Write = [&](const FString& Text, int32 Points, float Down, const FLinearColor& Color)
		{
			FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", Points);
			Font.OutlineSettings.OutlineSize = 1;
			FSlateDrawElement::MakeText(Out, Layer, Geometry.ToPaintGeometry(FVector2f(40.f, 18.f), FSlateLayoutTransform(At + FVector2f(X, Down))),
				Text, Font, ESlateDrawEffect::None, Color);
			X += FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, Font).X + 3.f;
		};
		if (Grade > 0) { Write(FString::Printf(TEXT("G%d"), Grade), 11, 0.f, FLinearColor::White); }
		const bool bUnder = Grade > 0 && Wide < 50.f;
		if (bUnder) { X = 0.f; }
		if (Plus > 0) { Write(FString::Printf(TEXT("+%d"), Plus), 9, Grade <= 0 ? 0.f : bUnder ? 16.f : 2.f, FLinearColor(1.f, 0.78f, 0.25f)); }
	}

	/** A rare item's cell: a blue ground, a breathing light round the picture (drawn after this, over Layer + 1) and a blue frame. */
	void PaintRare(FSlateWindowElementList& Out, const FGeometry& Geometry, int32 Layer, int32 FrameLayer, const FVector2f& At, const FVector2f& Size,
		const FVector2f& PictureAt, const FVector2f& PictureSize, int32 ItemId, float Alpha)
	{
		const float Pulse = 0.5f + 0.5f * FMath::Sin(FPlatformTime::Seconds() * 3.2);
		auto Fill = [&](int32 L, const FVector2f& Pos, const FVector2f& Wide, const FSlateBrush* Brush, FLinearColor Tint)
		{
			Tint.A *= Alpha;
			FSlateDrawElement::MakeBox(Out, L, Geometry.ToPaintGeometry(Wide, FSlateLayoutTransform(Pos)), Brush, ESlateDrawEffect::None, Tint);
		};
		Fill(Layer, At, Size, White(), FLinearColor(0.012f, 0.07f + 0.05f * Pulse, 0.27f + 0.13f * Pulse, 1.f));
		if (const TSharedPtr<FSlateDynamicImageBrush>* Halo = Halos.Find(ItemId))
		{
			const FVector2f Grow = PictureSize * 0.04f;
			Fill(Layer + 1, PictureAt - Grow, PictureSize + Grow * 2.f, Halo->Get(), FLinearColor(0.4f, 0.78f, 1.f, 0.55f + 0.45f * Pulse));
		}
		const FLinearColor Frame(0.06f, 0.35f + 0.15f * Pulse, 1.f, 1.f);
		Fill(FrameLayer, At, FVector2f(Size.X, 1.5f), White(), Frame);
		Fill(FrameLayer, At + FVector2f(0.f, Size.Y - 1.5f), FVector2f(Size.X, 1.5f), White(), Frame);
		Fill(FrameLayer, At, FVector2f(1.5f, Size.Y), White(), Frame);
		Fill(FrameLayer, At + FVector2f(Size.X - 1.5f, 0.f), FVector2f(1.5f, Size.Y), White(), Frame);
	}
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
			const FPlayerHud::FItem* Worn = Hud.IsValid() ? Hud->WornIn(Place.Slot) : nullptr;
			const FPlayerHud::FInfo* Info = Worn ? Hud->Info.Find(Worn->Id) : nullptr;
			if (Worn && Worn->bRare) { PaintRare(Out, Geometry, Layer, Layer + 3, At, Size, At + FVector2f(2.f, 2.f), Size - FVector2f(4.f, 4.f), Worn->Id, 1.f); }
			else FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), White(),
				ESlateDrawEffect::None, Worn ? FLinearColor(0.1f, 0.22f, 0.27f, 1.f) : FLinearColor(0.05f, 0.07f, 0.09f, 1.f));
			if (Info && Info->Thumb.IsValid())
			{
				FSlateDrawElement::MakeBox(Out, Layer + 2, Geometry.ToPaintGeometry(Size - FVector2f(4.f, 4.f), FSlateLayoutTransform(At + FVector2f(2.f, 2.f))),
					Info->Thumb.Get(), ESlateDrawEffect::None, FLinearColor::White);
			}
			FSlateDrawElement::MakeText(Out, Layer + 4, Geometry.ToPaintGeometry(FVector2f(Box, 12.f), FSlateLayoutTransform(At + FVector2f(3.f, High - 13.f))),
				Place.Label, Font, ESlateDrawEffect::None, Worn ? FLinearColor::White : FLinearColor(0.5f, 0.55f, 0.6f));
			if (Worn) { PaintGrade(Out, Geometry, Layer + 4, At + FVector2f(3.f, 1.f), Box, Hud->IsGear(Worn->Id) ? Info->Grade : 0, Worn->Plus); }
			if (Worn && Worn->InstanceId == Hud->Selected)
			{
				auto Edge = [&](FVector2f From, FVector2f Extent)
				{
					FSlateDrawElement::MakeBox(Out, Layer + 5, Geometry.ToPaintGeometry(Extent, FSlateLayoutTransform(From)), White(), ESlateDrawEffect::None, Chosen);
				};
				Edge(At, FVector2f(Size.X, 2.f));
				Edge(At + FVector2f(0.f, Size.Y - 2.f), FVector2f(Size.X, 2.f));
				Edge(At, FVector2f(2.f, Size.Y));
				Edge(At + FVector2f(Size.X - 2.f, 0.f), FVector2f(2.f, Size.Y));
			}
		}
		return Layer + 6;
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
				// let go on the Weapon 2 place: into the second hand (the server allows that for the Warrior's swords only)
				const FVector2f On = Hud->Doll->GetTickSpaceGeometry().AbsoluteToLocal(Event.GetScreenSpacePosition());
				const FVector2f Step(SEquipmentPanel::Box + SEquipmentPanel::Gap, SEquipmentPanel::Box * 1.25f + SEquipmentPanel::Gap);
				const bool bSecond = FMath::FloorToInt(On.X / Step.X) == 2 && FMath::FloorToInt(On.Y / Step.Y) == 1;
				if (Hud->CanWear(Item)) { Hud->Wear(Item, bSecond ? 2 : 1); }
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
			const float Side = FMath::Min(Size.X, Size.Y);
			const FVector2f PictureAt = At + (Size - FVector2f(Side, Side)) * 0.5f;
			if (Item.bRare) { PaintRare(Out, Geometry, Layer + 2, Layer + 5, At, Size, PictureAt, FVector2f(Side, Side), Item.Id, bLifted ? 0.4f : 1.f); }
			else { Box(At, Size, White(), FLinearColor(0.1f, 0.22f, 0.27f, bLifted ? 0.4f : 1.f), Layer + 2); }
			if (Info && Info->Thumb.IsValid())
			{
				Box(PictureAt, FVector2f(Side, Side), Info->Thumb.Get(), FLinearColor::White, Layer + 4);
			}
			if (Item.Quantity > 1)
			{
				FSlateFontInfo Edged = Font;
				Edged.OutlineSettings.OutlineSize = 1;
				FSlateDrawElement::MakeText(Out, Layer + 6,
					Geometry.ToPaintGeometry(FVector2f(Size.X, 12.f), FSlateLayoutTransform(At + FVector2f(2.f, 0.f))),
					FString::Printf(TEXT("x%d"), Item.Quantity), Edged, ESlateDrawEffect::None, FLinearColor::White);
			}
			PaintGrade(Out, Geometry, Layer + 6, At + FVector2f(3.f, 1.f), Size.X, Hud->IsGear(Item.Id) ? Hud->Info[Item.Id].Grade : 0, Item.Plus);
			if (Item.InstanceId == Hud->Selected)
			{
				Box(At, FVector2f(Size.X, 2.f), White(), Chosen, Layer + 7);
				Box(At + FVector2f(0.f, Size.Y - 2.f), FVector2f(Size.X, 2.f), White(), Chosen, Layer + 7);
				Box(At, FVector2f(2.f, Size.Y), White(), Chosen, Layer + 7);
				Box(At + FVector2f(Size.X - 2.f, 0.f), FVector2f(2.f, Size.Y), White(), Chosen, Layer + 7);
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
					Hud->FitsAt(Held, To.X, To.Y) ? FLinearColor(0.1f, 0.8f, 0.3f, 0.35f) : FLinearColor(0.9f, 0.15f, 0.1f, 0.35f), Layer + 8);
				if (Info && Info->Thumb.IsValid())
				{
					const float Side = FMath::Min(Size.X, Size.Y);
					Box(Pointer - FVector2f(Side, Side) * 0.5f, FVector2f(Side, Side), Info->Thumb.Get(), FLinearColor::White, Layer + 9);
				}
			}
		}
		return Layer + 10;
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
FPlayerHud::~FPlayerHud()
{
	Detach();
	Halos.Empty();
}

/** The round button with a bag on it that opens the inventory. */
class SBagButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SBagButton) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(RoundButton, RoundButton); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		// picked up gold: the amount left of the button, and a coin that drops into the bag
		PaintRound(Out, Geometry, Layer, HudArt::EPart::Bag, 0);
		const HudArt::FPen Pen{ Out, Geometry };
		constexpr float R = RoundButton / 2.f, Fall = 0.35f;
		const float Age = Gains::Paint(Pen, Layer + 5, FVector2f(-10.f, R), 1.f, Gains::Gold, Args.GetDeltaTime());
		if (Age >= 0.f && Age < Fall)
		{
			const float T = Age / Fall;
			Pen.Picture(Layer + 4, FVector2f(R, FMath::Lerp(-26.f, R, T * T)), 17.f, HudArt::EPart::Coin, FLinearColor(1.f, 1.f, 1.f, FMath::Min((1.f - T) * 4.f, 1.f)));
		}
		else if (Age >= Fall && Age < Fall + 0.35f)      // a short golden light when it is in
		{
			const float T = (Age - Fall) / 0.35f;
			Pen.Picture(Layer + 4, FVector2f(R, R), R * (0.6f + 0.5f * T), StoneArt::Part(StoneArt::Star), FLinearColor(1.f, 0.75f, 0.2f, 1.f - T));
		}
		return Layer + 6;
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override
	{
		if (TSharedPtr<FPlayerHud> Hud = Owner.Pin()) { Hud->ToggleWindow(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The round button beside the bag: switches between auto attack (golden) and manual (also the Z key). */
class SAutoButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SAutoButton) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(RoundButton, RoundButton); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		const HudArt::FPen Pen{ Out, Geometry };
		const float R = RoundButton / 2.f;
		const bool bOn = AutoFight::IsOn();
		const FLinearColor Tint = bOn ? FLinearColor(1.f, 0.72f, 0.2f, 1.f) : FLinearColor::White;
		Pen.Picture(Layer, FVector2f(R, R), R, HudArt::EPart::Button);
		if (bOn)
		{
			static const FSlateRoundedBoxBrush Warm(FLinearColor(0.3f, 0.12f, 0.02f, 0.55f), R * 0.96f, FLinearColor(1.f, 0.5f, 0.1f, 0.7f), 4.f);
			Pen.Box(Layer + 1, FVector2f(R * 0.04f, R * 0.04f), FVector2f(R * 1.92f, R * 1.92f), Warm);
		}
		Pen.Picture(Layer + 2, FVector2f(R, R * 0.86f), R * 0.62f, HudArt::EPart::Auto, Tint);
		Pen.Text(Layer + 3, FVector2f(R, R * 1.6f), 0.5f, bOn ? TEXT("AUTO") : TEXT("MANUAL"), bOn ? 11 : 9, Tint);
		return Layer + 4;
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { AutoFight::Toggle(); return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The round button left of the skills one: opens the stats window. A number on it: points waiting to be spent. */
class SStatsButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SStatsButton) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(RoundButton, RoundButton); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		const TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		return PaintRound(Out, Geometry, Layer, HudArt::EPart::Stats, Hud ? Hud->Progress.Points : 0);
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override
	{
		if (TSharedPtr<FPlayerHud> Hud = Owner.Pin()) { Hud->ToggleStats(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** The round button above the inventory one: opens the skill menu. A number on it: skill points waiting to be spent. */
class SSkillsButton : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SSkillsButton) {}
	SLATE_END_ARGS()

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(RoundButton, RoundButton); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		return PaintRound(Out, Geometry, Layer, HudArt::EPart::Tree, SkillMenu::Points());
	}

	virtual FReply OnMouseButtonDown(const FGeometry&, const FPointerEvent&) override { SkillMenu::Toggle(); return FReply::Handled(); }
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/**
 * The top left corner, after the controls design: damage and armor, the bars of health and mana, then the large gear
 * of the settings. The boss book, the events and the leaderboard fold out of the MENU button left of the minimap (SEventButtons). Gold is in the bag. Level and experience are at the bottom of the screen (SExpBar).
 */
class SStatBox : public SLeafWidget
{
public:
	BLOCK_MAP_TAPS()
	SLATE_BEGIN_ARGS(SStatBox) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;
	static constexpr float GearX = 68.f, GearY = 244.f, GearR = 60.f;

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(600.f, 308.f); }

	virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		const TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (!Hud) { return Layer; }
		using HudArt::EPart;
		const HudArt::FPen Pen{ Out, Geometry };
		const FSlateResourceHandle Plain = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*White());
		// a piece with a slanted right end and its own colour at the left and the right
		auto Slab = [&](int32 L, float X, float Y, float Wide, float High, float Slant, const FColor& Left, const FColor& Right)
		{
			const FSlateRenderTransform& Turn = Geometry.GetAccumulatedRenderTransform();
			auto Corner = [&](float Cx, float Cy, const FColor& C) { return FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, FVector2f(Cx, Cy), FVector2f(0.5f, 0.5f), C); };
			const float Cut = FMath::Min(Slant, Wide);
			const TArray<FSlateVertex> Verts = { Corner(X, Y, Left), Corner(X + Wide, Y, Right), Corner(X + Wide - Cut, Y + High, Right), Corner(X, Y + High, Left) };
			const TArray<SlateIndex> Indices = { 0, 1, 2, 0, 2, 3 };
			FSlateDrawElement::MakeCustomVerts(Out, L, Plain, Verts, Indices, nullptr, 0, 0);
		};
		// thin bright edge, dark glass, the filling and a light on its upper half; the name at the left, the numbers at the right
		auto Bar = [&](float Y, float Wide, float High, float Part, const FColor& From, const FColor& To, const FColor& Edge, const TCHAR* Name, const FString& Text, int32 Size)
		{
			const float Slant = High * 0.5f;
			Slab(Layer, 8.f, Y, Wide, High, Slant, Edge, Edge);
			Slab(Layer + 1, 9.5f, Y + 1.5f, Wide - 3.8f, High - 3.f, Slant - 1.5f, FColor(4, 12, 22, 255), FColor(8, 22, 36, 255));
			const float Fill = (Wide - 9.f) * FMath::Clamp(Part, 0.f, 1.f);
			if (Fill > 1.f)
			{
				Slab(Layer + 2, 12.f, Y + 4.f, Fill, High - 8.f, Slant - 4.f, From, To);
				Slab(Layer + 3, 12.f, Y + 4.f, Fill, (High - 8.f) * 0.42f, (Slant - 4.f) * 0.42f, FColor(255, 255, 255, 34), FColor(255, 255, 255, 52));
			}
			Pen.Text(Layer + 4, FVector2f(24.f, Y + High / 2), 0.f, Name, 13, FLinearColor(0.8f, 0.95f, 0.9f));
			Pen.Text(Layer + 4, FVector2f(8.f + Wide - Slant - 12.f, Y + High / 2), 1.f, Text, Size);
		};
		auto Of = [](uint32 Value, uint32 Max) { return Max ? float(double(Value) / Max) : 0.f; };
		auto Count = [](uint32 Value) { return Amount(Value); };

		// damage and armor on top, by their pictures alone
		static const FSlateRoundedBoxBrush Chip(FLinearColor(0.015f, 0.03f, 0.04f, 0.88f), 8.f, FLinearColor(0.14f, 0.2f, 0.24f, 1.f), 1.5f);
		auto Value = [&](float X, float Y, float Wide, float High, EPart Sign, const FString& Number, int32 Size)
		{
			Pen.Box(Layer + 5, FVector2f(X, Y), FVector2f(Wide, High), Chip);
			Pen.Picture(Layer + 6, FVector2f(X + High * 0.55f, Y + High / 2), High * 0.42f, Sign);
			Pen.Text(Layer + 6, FVector2f(X + High * 1.08f, Y + High / 2), 0.f, Number, Size);
		};
		Value(8.f, 2.f, 288.f, 62.f, EPart::Blade, Count(Hud->Dmg), 25);      // the highest hit; the whole range is on the stats page
		Value(304.f, 2.f, 288.f, 62.f, EPart::Shield, Count(Hud->Armor), 25);

		Bar(74.f, 584.f, 54.f, Of(Hud->Hp, Hud->MaxHp), FColor(5, 122, 85), FColor(74, 222, 128), FColor(40, 150, 110, 200), TEXT("HP"), Count(Hud->Hp) + TEXT(" / ") + Count(Hud->MaxHp), 23);
		Bar(135.f, 490.f, 41.f, Of(Hud->Mana, Hud->MaxMana), FColor(29, 78, 216), FColor(34, 196, 226), FColor(34, 130, 165, 200), TEXT("MP"), Count(Hud->Mana) + TEXT(" / ") + Count(Hud->MaxMana), 18);

		Pen.Picture(Layer + 5, FVector2f(GearX, GearY), GearR, EPart::Button);
		Pen.Picture(Layer + 6, FVector2f(GearX, GearY), GearR * 0.82f, EPart::Gear);
		return Layer + 10;
	}

	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		const FVector2f P(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
		const TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (Hud && FMath::Abs(P.X - GearX) <= GearR + 6.f && FMath::Abs(P.Y - GearY) <= GearR + 6.f) { Hud->bSettings = !Hud->bSettings; }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
};

/** Left of the minimap: one MENU button. A tap slides the bosses, the events and the leaderboard out to its left, the next one folds them. */
class SEventButtons : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SEventButtons) {}
	SLATE_END_ARGS()

	static constexpr float R = 48.f, Step = 118.f, Closed = 118.f;
	static constexpr int32 Count = 3;

	/** Kept over level changes. */
	static bool& Open() { static bool bOpen = false; return bOpen; }
	/** 0 folded, 1 out. */
	static float& Slide() { static float Part = 0.f; return Part; }

	void Construct(const FArguments&) {}
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Closed + (Open() ? Step * Count : 0.f), 124.f); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		const HudArt::FPen Pen{ Out, Geometry };
		const float MenuX = float(Geometry.GetLocalSize().X) - Closed / 2.f;
		float& Part = Slide();
		Part = Open() ? FMath::FInterpTo(Part, 1.f, Args.GetDeltaTime(), 14.f) : 0.f;
		const int32 Left = ArenaMenu::LobbySeconds();
		const FString Clock = FString::Printf(TEXT("%d:%02d"), Left / 60, Left % 60);
		const FLinearColor Bright(0.45f, 0.9f, 1.f);
		for (int32 i = 0; Open() && i < Count; ++i)
		{
			static const TCHAR* const Names[] = { TEXT("BOSSES"), TEXT("EVENTS"), TEXT("RANKS") };
			const FSlateBrush* Sign = i == 0 ? BossBook::Mark(2) : i == 1 ? ArenaMenu::Mark() : Leaderboard::Mark();
			const float X = MenuX - Step * (Count - i) * Part;
			const bool bWaiting = i == 1 && Left;
			Pen.Picture(Layer, FVector2f(X, R), R, HudArt::EPart::Button);
			if (Sign) { Pen.Picture(Layer + 1, FVector2f(X, R), R * 0.68f, Sign); }
			if (Part > 0.9f) { Pen.Text(Layer + 2, FVector2f(X, R * 2.f + 8.f), 0.5f, bWaiting ? TEXT("EVENTS ") + Clock : FString(Names[i]), 13, bWaiting ? Bright : FLinearColor::White); }
		}
		Pen.Picture(Layer + 3, FVector2f(MenuX, R), R, HudArt::EPart::Button);
		auto Line = [&](const FVector2f& From, const FVector2f& To)
		{
			const FVector2f Mid(MenuX, R);
			FSlateDrawElement::MakeLines(Out, Layer + 4, Geometry.ToPaintGeometry(), TArray<FVector2f>{ Mid + From, Mid + To }, ESlateDrawEffect::None, FLinearColor(0.8f, 0.95f, 1.f), true, 6.f * Geometry.Scale);
		};
		if (Open()) { Line(FVector2f(-8.f, -16.f), FVector2f(9.f, 0.f)); Line(FVector2f(9.f, 0.f), FVector2f(-8.f, 16.f)); }      // an arrow: push them back in
		else { for (const float Y : { -13.f, 0.f, 13.f }) { Line(FVector2f(-18.f, Y), FVector2f(18.f, Y)); } }
		const bool bTell = Left && !Open();      // a lobby is open and its button is folded away
		Pen.Text(Layer + 5, FVector2f(MenuX, R * 2.f + 8.f), 0.5f, bTell ? TEXT("EVENT ") + Clock : FString(TEXT("MENU")), 13, bTell ? Bright : FLinearColor::White);
		return Layer + 7;
	}

	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		const float FromRight = float(Geometry.GetLocalSize().X - Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()).X);
		if (FromRight < Closed)
		{
			Open() = !Open();
			Slide() = 0.f;
			Invalidate(EInvalidateWidgetReason::Layout);
			return FReply::Handled();
		}
		const int32 Which = Count - 1 - FMath::Clamp(FMath::FloorToInt((FromRight - Closed) / Step), 0, Count - 1);
		if (Which != 0) { BossBook::Close(); }
		if (Which != 1) { ArenaMenu::Close(); }
		if (Which != 2) { Leaderboard::Close(); }
		if (Which == 0) { BossBook::Toggle(); } else if (Which == 1) { ArenaMenu::Toggle(); } else { Leaderboard::Toggle(); }
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
	BLOCK_MAP_TAPS()
};

/** Along the whole bottom edge: the level in a round at the left, the experience as a dark bar, 80 % opaque. Lets every tap through. */
class SExpBar : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SExpBar) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;
	/** What the bar shows now; it glides to the real value. */
	mutable float Shown = -1.f;
	mutable int32 ShownLevel = 0;
	mutable FSlateBrush Fill;

	void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }
	virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(960.f, 92.f); }

	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
		int32 Layer, const FWidgetStyle&, bool) const override
	{
		const TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (!Hud || !Hud->Level() || !ExpArt::Piece(0)) { return Layer; }
		const HudArt::FPen Pen{ Out, Geometry };
		const FPlayerHud::FProgress& Xp = Hud->GetProgress();
		const bool bFull = !Xp.ExpNext;      // the last level
		const double Part = bFull ? 1.0 : FMath::Clamp(double(Xp.Exp) / Xp.ExpNext, 0.0, 1.0);
		if (Shown < 0.f || ShownLevel != Xp.Level) { Shown = ShownLevel ? 0.f : float(Part); ShownLevel = Xp.Level; }      // a new level fills from the start
		Shown = FMath::FInterpTo(Shown, float(Part), Args.GetDeltaTime(), 5.f);
		const float Breath = 0.5f + 0.5f * float(FMath::Sin(FSlateApplication::Get().GetCurrentTime() * 2.2));

		auto Teal = [](float Strength) { return FLinearColor(0.06f, 0.95f, 0.85f, Strength); };
		constexpr float High = 44.f, Round = 92.f, From = 46.f, Start = 84.f;      // the filling starts where the round ends
		const FVector2f Size(Geometry.GetLocalSize());
		const float Top = Size.Y - High, Wide = Size.X - Start;
		auto Box = [&](int32 L, float X, float Y, float W, float H, const FLinearColor& Tint)
		{
			FSlateDrawElement::MakeBox(Out, L, Geometry.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), White(), ESlateDrawEffect::None, Tint);
		};
		Box(Layer, From, Top, Size.X - From, High, FLinearColor(0.002f, 0.007f, 0.016f, 0.8f));
		const float Filled = Wide * Shown;
		if (Filled > 0.5f)
		{
			Fill = *ExpArt::Piece(ExpArt::Filling);
			Fill.SetUVRegion(ExpArt::Region(0.f, 322.f, 1024.f * Shown, 28.f));      // half pixels away from its neighbours in the picture
			FSlateDrawElement::MakeBox(Out, Layer + 1, Geometry.ToPaintGeometry(FVector2f(Filled, High), FSlateLayoutTransform(FVector2f(Start, Top))), &Fill, ESlateDrawEffect::None, FLinearColor(1.f, 1.f, 1.f, 0.8f));
			Box(Layer + 2, Start + Filled - 2.f, Top, 3.f, High, FLinearColor(1.f, 0.82f, 0.45f, 0.55f + 0.35f * Breath));
		}
		for (int32 i = 1; i < 10; ++i) { Box(Layer + 2, Start + Wide * i / 10, Top + 3.f, 1.5f, High, FLinearColor(1.f, 1.f, 1.f, 0.13f)); }      // a line at every 10 %
		Box(Layer + 3, From, Top, Size.X - From, 2.5f, FLinearColor(0.56f, 0.36f, 0.12f, 0.9f));
		Box(Layer + 3, From, Top + 2.5f, Size.X - From, 1.5f, FLinearColor(0.02f, 0.4f, 0.48f, 0.55f));

		FSlateDrawElement::MakeBox(Out, Layer + 4, Geometry.ToPaintGeometry(FVector2f(Round, Round), FSlateLayoutTransform(FVector2f(4.f, Size.Y - Round))), ExpArt::Piece(ExpArt::Medallion));
		const FVector2f Heart(4.f + Round / 2, Size.Y - Round / 2);
		Pen.Text(Layer + 5, Heart - FVector2f(0.f, 22.f), 0.5f, TEXT("LVL"), 9, FLinearColor(0.12f, 0.66f, 0.76f));
		const FString Level = FString::FromInt(Xp.Level);
		ExpArt::Write(Pen, Layer + 5, Heart + FVector2f(0.f, 8.f), 0.5f, Level, Level.Len() > 2 ? 30.f : 36.f, Teal(0.5f + 0.4f * Breath));
		const float Middle = Top + 3.f + High / 2;
		const FLinearColor Shade(0.f, 0.01f, 0.02f, 0.95f);      // on the filling a shadow reads better than a light
		Pen.Text(Layer + 5, FVector2f(112.f, Middle - 1.f), 0.f, TEXT("EXP"), 13, FLinearColor(0.88f, 0.58f, 0.16f));
		ExpArt::Write(Pen, Layer + 5, FVector2f(164.f, Middle), 0.f, bFull ? FString(TEXT("100%")) : Amount(Xp.Exp) + TEXT(" / ") + Amount(Xp.ExpNext), 27.f, Shade);
		if (!bFull)      // 53.2 %, rounded down so that 100 never shows before the level comes
		{
			static const FSlateRoundedBoxBrush Badge(FLinearColor(0.004f, 0.012f, 0.025f, 0.85f), 6.f, FLinearColor(0.5f, 0.32f, 0.1f, 0.9f), 1.5f);
			Pen.Box(Layer + 4, FVector2f(Size.X - 116.f, Top + 7.f), FVector2f(104.f, High - 11.f), Badge);
			ExpArt::Write(Pen, Layer + 5, FVector2f(Size.X - 64.f, Middle), 0.5f, FString::Printf(TEXT("%.1f%%"), FMath::FloorToDouble(Part * 1000.0) / 10.0), 24.f, Teal(0.4f + 0.4f * Breath));
		}
		Gains::Paint(Pen, Layer + 7, FVector2f(164.f, Top - 14.f), 0.f, Gains::Exp, Args.GetDeltaTime());      // just above the numbers
		return Layer + 8;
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
	// The hero panel top left, the bag, skills and stats buttons at the right edge above the attack buttons (ActionPad). The bottom
	// left is the joystick's. The root lets taps past everything but these.
	// a slider for a thumb: a thick bar and a large round knob
	// (set by hand, not in the declaration: Live Coding skips that for a static it adds, and a slider without a style crashes)
	static FSliderStyle* Wide = nullptr;
	if (!Wide)
	{
		const FSlateRoundedBoxBrush Bar(FLinearColor(0.1f, 0.14f, 0.16f, 1.f), 5.f, FLinearColor(0.35f, 0.42f, 0.46f, 1.f), 1.5f, FVector2f(10.f, 10.f));
		const FSlateRoundedBoxBrush Knob(FLinearColor(1.f, 0.6f, 0.12f, 1.f), 15.f, FLinearColor(1.f, 0.9f, 0.65f, 1.f), 2.5f, FVector2f(30.f, 30.f));
		Wide = new FSliderStyle;
		Wide->SetNormalBarImage(Bar).SetHoveredBarImage(Bar).SetDisabledBarImage(Bar).SetNormalThumbImage(Knob).SetHoveredThumbImage(Knob)
			.SetDisabledThumbImage(Knob).SetBarThickness(10.f);
	}
	TSharedRef<SBagButton> Bag = SNew(SBagButton);
	Bag->Owner = AsShared();
	TSharedRef<SStatBox> Stats = SNew(SStatBox);
	Stats->Owner = AsShared();
	TSharedRef<SExpBar> Experience = SNew(SExpBar);
	Experience->Owner = AsShared();
	TSharedRef<SStatsButton> StatsButton = SNew(SStatsButton);
	StatsButton->Owner = AsShared();
	SAssignNew(Root, SOverlay)
	.Visibility(EVisibility::SelfHitTestInvisible)
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Top).Padding(0.f, 18.f, 20.f + 180.f + 12.f, 0.f)      // the minimap is 180 wide
	[ SNew(SEventButtons) ]
	+ SOverlay::Slot().HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(12.f, 8.f, 0.f, 0.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left) [ Stats ]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(8.f, 6.f, 0.f, 0.f)
		[
			SNew(STapShield)
			.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bSettings ? EVisibility::Visible : EVisibility::Collapsed; })
			[
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(8.f)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 0.f, 0.f, 6.f)
					[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 12)).Text(FText::FromString(TEXT("Settings"))) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
					[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 12)).Text(FText::FromString(TEXT("Auto attack range"))) ]
					+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 4.f, 0.f, 10.f)
					[
						// a slider that locks on whole tiles; kept when let go
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center)
						[
							SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 16)).ColorAndOpacity(FLinearColor(1.f, 0.72f, 0.2f, 1.f))
							.Text_Lambda([]() { const int32 Tiles = AutoFight::Range(); return FText::FromString(FString::Printf(TEXT("%d %s"), Tiles, Tiles == 1 ? TEXT("tile") : TEXT("tiles"))); })
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f)
						[
							SNew(SBox).WidthOverride(250.f).HeightOverride(34.f)
							[
								SNew(SSlider).Style(Wide).IsFocusable(false).Orientation(Orient_Horizontal)
								.MinValue(float(AutoFight::Least())).MaxValue(float(AutoFight::Most())).MouseUsesStep(true).StepSize(1.f)
								.Value_Lambda([]() { return float(AutoFight::Range()); })
								.OnValueChanged_Lambda([](float Value) { if (FMath::RoundToInt(Value) != AutoFight::Range()) { AutoFight::SetRange(FMath::RoundToInt(Value)); } })
							]
						]
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().FillWidth(1.f) [ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 10)).Text(FText::FromString(Amount(AutoFight::Least()))) ]
							+ SHorizontalBox::Slot().AutoWidth() [ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 10)).Text(FText::FromString(Amount(AutoFight::Most()))) ]
						]
					]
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
	]
	+ SOverlay::Slot().HAlign(HAlign_Fill).VAlign(VAlign_Bottom) [ Experience ]
	+ SOverlay::Slot().HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(0.f, 0.f, 22.f, 414.f)
	[
		SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right) [ Bag ]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right).Padding(0.f, 8.f) [ SNew(SSkillsButton) ]
		+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Right)
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 10.f, 0.f) [ SNew(SAutoButton) ]
			+ SHorizontalBox::Slot().AutoWidth() [ StatsButton ]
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
			SNew(SOverlay)
			+ SOverlay::Slot() [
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
							return FText::FromString(FString::Printf(TEXT("Inventory   %d items, %d worn     %s gold"), Hud ? Hud->Items.Num() : 0, Worn, *Amount(Hud ? Hud->Gold : 0)));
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
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
									[
										SNew(SButton).IsFocusable(false).HAlign(HAlign_Center)
										.Visibility_Lambda([Self]()
										{
											TSharedPtr<FPlayerHud> Hud = Self.Pin();
											const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
											return Item && Hud->IsGear(Item->Id) ? EVisibility::Visible : EVisibility::Collapsed;
										})
										.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->OpenUpgrade(); } return FReply::Handled(); })
										[ SNew(STextBlock).ColorAndOpacity(FLinearColor(1.f, 0.78f, 0.25f)).Text(FText::FromString(TEXT("Upgrade"))) ]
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
										Hud->PreviewTurn = Hud->PreviewGoal = 0.f; Hud->PreviewTilt = 4.f; Hud->PreviewZoom = 0.26f;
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
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center) [ BuildUpgradeWindow() ]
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
	bUpgrade = false;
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
	const FSlateFontInfo Head = FCoreStyle::GetDefaultFontStyle("Bold", 12);
	/** A filled bar with "name  now / most" on it. Amounts: now and most. */
	auto Bar = [Self](const TCHAR* Name, const FColor& Fill, TFunction<FVector2D(const FPlayerHud&)> Amounts)
	{
		return SNew(SOverlay)
			+ SOverlay::Slot() [ SNew(SBox).HeightOverride(24.f) [ SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.05f, 0.07f, 0.09f, 1.f)) ] ]
			+ SOverlay::Slot().HAlign(HAlign_Left)
			[
				SNew(SBox).HeightOverride(24.f)
				.WidthOverride_Lambda([Self, Amounts]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					const FVector2D Has = Hud ? Amounts(*Hud) : FVector2D::ZeroVector;
					return Has.Y > 0 ? 460.f * float(FMath::Clamp(Has.X / Has.Y, 0.0, 1.0)) : 0.f;
				})
				[ SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(Fill)) ]
			]
			+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
			[
				SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 11))
				.Text_Lambda([Self, Amounts, Label = FString(Name)]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					const FVector2D Has = Hud ? Amounts(*Hud) : FVector2D::ZeroVector;
					return FText::FromString(Has.Y > 0 ? FString::Printf(TEXT("%s  %s / %s"), *Label, *Amount(int64(Has.X)), *Amount(int64(Has.Y))) : Label);
				})
			];
	};
	auto Chance = [&Text, &Font, Self](int32 Which, const TCHAR* Name, uint8 Kind)
	{
		return SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f)
			[ SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor(FColor::FromHex(DamageArt::Look(Kind).Color))).Text(FText::FromString(Name)) ]
			+ SHorizontalBox::Slot().AutoWidth()
			[ Text(Font, [Which](const FPlayerHud& Hud) { const int32 Has = Hud.Progress.Chance[Which]; return Has % 100 ? FString::Printf(TEXT("%.2f%%"), Has / 100.f) : FString::Printf(TEXT("%d%%"), Has / 100); }) ];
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
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[ Text(Font, [Name, i](const FPlayerHud& Hud) { return FString::Printf(TEXT("%s: %d"), *Name, Hud.Progress.Attribute[i]); }) ]
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 8)).ColorAndOpacity(FLinearColor(1.f, 0.78f, 0.25f))
					.Visibility_Lambda([Self, i]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bLook && MainAttribute(Hud->LookClass) == i ? EVisibility::Visible : EVisibility::Collapsed; })
					.Text_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud ? FText::FromString(FString::Printf(TEXT("+1 %s damage a point"), School(Hud->LookClass))) : FText(); })
				]
			]
			+ SHorizontalBox::Slot().AutoWidth().Padding(4.f, 0.f) [ Add(i, 1) ]
			+ SHorizontalBox::Slot().AutoWidth() [ Add(i, 5) ]
		];
	}
	return SNew(SBox)
		.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bStats ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
		[
			SNew(SDPIScaler).DPIScale(1.8f)
			[
				SNew(STapShield)
				[
					SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(14.f)
					[
						SNew(SBox).WidthOverride(460.f)
						[
							SNew(SVerticalBox)
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 0.f, 0.f, 8.f)
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().FillWidth(1.f).VAlign(VAlign_Center)
								[ Text(Bold, [](const FPlayerHud& Hud) { return FString::Printf(TEXT("%s   level %d"), *Hud.HeroName, Hud.Progress.Level); }) ]
								+ SHorizontalBox::Slot().AutoWidth()
								[
									SNew(SButton).IsFocusable(false).ContentPadding(FMargin(10.f, 4.f))
									.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->ToggleStats(); } return FReply::Handled(); })
									[ SNew(STextBlock).Text(FText::FromString(TEXT("Close"))) ]
								]
							]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f)
							[ Bar(TEXT("HP"), FColor(40, 150, 66), [](const FPlayerHud& Hud) { return FVector2D(Hud.Hp, Hud.MaxHp); }) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f)
							[ Bar(TEXT("MP"), FColor(36, 104, 200), [](const FPlayerHud& Hud) { return FVector2D(Hud.Mana, Hud.MaxMana); }) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f)
							[ Bar(TEXT("EXP"), FColor(190, 120, 30), [](const FPlayerHud& Hud) { return FVector2D(Hud.Progress.Exp, Hud.Progress.ExpNext); }) ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 2.f)
							[ Text(Bold, [](const FPlayerHud& Hud) { return FString::Printf(TEXT("Points to add: %d"), Hud.Progress.Points); }) ]
							+ SVerticalBox::Slot().AutoHeight() [ Rows ]
							+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 12.f, 0.f, 0.f)
							[
								SNew(SHorizontalBox)
								+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f, 0.f, 14.f, 0.f)
								[
									SNew(SVerticalBox)
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Text(Head, [](const FPlayerHud& Hud) { return FString(Hud.LookClass == 1 || Hud.LookClass == 3 ? TEXT("Magic damage") : TEXT("Physical damage")); }) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Text(Font, [](const FPlayerHud& Hud) { return Hud.DamageRange(); }) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 2.f) [ Text(Head, [](const FPlayerHud&) { return FString(TEXT("Armor")); }) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Text(Font, [](const FPlayerHud& Hud) { return Amount(Hud.Armor); }) ]
								]
								+ SHorizontalBox::Slot().FillWidth(1.f)
								[
									SNew(SVerticalBox)
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Text(Head, [](const FPlayerHud&) { return FString(TEXT("Chance of a hit")); }) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Chance(0, TEXT("Double damage"), DamageArt::Double) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Chance(1, TEXT("True Strike"), DamageArt::TrueStrike) ]
									+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f) [ Chance(2, TEXT("Fatal damage"), DamageArt::Fatal) ]
								]
							]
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
		if (Item.bEquipped && Candidate && (Item.bSecondHand ? Slot == TEXT("OFFHAND") : Candidate->Slot == Slot)) { return &Item; }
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
	const bool bStone = Entry->Slot == TEXT("UPGRADE");
	FString Out = FullName(*Item) + TEXT("\n");
	Out += (bStone ? FString(TEXT("Upgrades")) : Nice(Entry->Slot)) + (Entry->Grade > 0 && !bStone ? FString::Printf(TEXT(", grade %d"), Entry->Grade) : FString()) + TEXT("\n");
	Out += Entry->HeroClass.IsEmpty() ? TEXT("For every class\n") : FString::Printf(TEXT("For %s only\n"), *Nice(Entry->HeroClass));
	if (Entry->Dmg > 0) { Out += FString::Printf(TEXT("+%s %s damage\n"), *Worth(Entry->Dmg, Item->bRare, Item->Plus),
		School(Entry->HeroClass == TEXT("MAGE") ? 1 : Entry->HeroClass == TEXT("MEDIC") ? 3 : 0)); }
	if (Entry->Armor > 0) { Out += FString::Printf(TEXT("+%s armor\n"), *Worth(Entry->Armor, Item->bRare, Item->Plus)); }
	if (Item->bRare && Entry->Slot == TEXT("OFFHAND") && Entry->Armor > 0) { Out += TEXT("+3% of all armor\n"); }
	if (Entry->Slot == TEXT("WEAPON") && Entry->HeroClass == TEXT("WARRIOR")) { Out += TEXT("Two can be worn: drag one to Weapon 2\n"); }
	if (Item->Quantity > 1) { Out += FString::Printf(TEXT("Quantity %d\n"), Item->Quantity); }
	if (Entry->Grade > 0 && !bPotion && !bStone) { Out += TEXT("Set: 2 pieces of a grade +30%, 4 +40%, all 7 +60%\n"); }
	Out += Moving ? TEXT("Tap a cell to put it there") : Item->bEquipped ? (Item->bSecondHand ? TEXT("Worn in the second hand") : TEXT("Worn")) : bPotion ? TEXT("Used from the backpack") : bStone ? TEXT("Tap a piece of gear, then Upgrade") : TEXT("In the backpack");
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
	return Entry && Entry->Slot != TEXT("POTION") && Entry->Slot != TEXT("UPGRADE");
}

void FPlayerHud::Wear(uint32 InstanceId, uint8 How)
{
	Moving = 0;
	if (OnEquipItem)
	{
		const FItem* Item = How != 0 ? Find(InstanceId) : nullptr;
		const FInfo* Entry = Item ? Info.Find(Item->Id) : nullptr;
		const FItem* Old = Entry ? WornIn(How == 2 ? FString(TEXT("OFFHAND")) : Entry->Slot) : nullptr;
		const bool bOffer = Old && HigherPiece(*Item) && Old->Plus > Item->Plus;
		OnEquipItem(InstanceId, How);
		if (bOffer)      // the piece it replaces has a higher level: offer to move it over
		{
			Selected = InstanceId;
			OpenUpgrade(TEXT("Your other piece has a higher level. Move it here for free?"));
		}
		Refresh();
	}
}

FString FPlayerHud::FullName(const FItem& Item) const
{
	return (Item.bRare ? TEXT("Rare ") : TEXT("")) + ItemName(Item.Id).ToString() + (Item.Plus > 0 ? FString::Printf(TEXT(" +%d"), Item.Plus) : FString());
}

const FPlayerHud::FStep* FPlayerHud::NextStep(const FItem& Item) const
{
	const FInfo* Entry = Info.Find(Item.Id);
	return Entry && Item.Plus < LevelsPerGrade * Entry->Grade && Steps.IsValidIndex(Item.Plus) ? &Steps[Item.Plus] : nullptr;
}

int32 FPlayerHud::StoneOf(int32 ItemId) const
{
	const FInfo* Entry = Info.Find(ItemId);
	return Entry && Entry->Armor > 0 ? ArmorStone : WeaponStone;
}

int32 FPlayerHud::StonesFor(int32 ItemId) const
{
	const int32 Stone = StoneOf(ItemId);
	int32 Count = 0;
	for (const FItem& Item : Items) { if (Item.Id == Stone) { Count += Item.Quantity; } }
	return Count;
}

const FPlayerHud::FItem* FPlayerHud::HigherPiece(const FItem& Item) const
{
	const FInfo* Entry = Info.Find(Item.Id);
	const FItem* Best = nullptr;
	if (!Entry || !IsGear(Item.Id) || Item.Plus >= LevelsPerGrade * Entry->Grade) { return nullptr; }
	for (const FItem& Other : Items)
	{
		const FInfo* Theirs = Info.Find(Other.Id);
		if (Theirs && Other.InstanceId != Item.InstanceId && Theirs->Slot == Entry->Slot && Theirs->HeroClass == Entry->HeroClass
			&& Other.Plus > Item.Plus && (!Best || Other.Plus > Best->Plus))
		{
			Best = &Other;
		}
	}
	return Best;
}

void FPlayerHud::OpenUpgrade(const FString& Note)
{
	Moving = 0;
	bUpgrade = true;
	UpgradeAsked = 0;
	UpgradeNote = Note;
	UpgradeColor = FLinearColor(1.f, 0.78f, 0.25f);
	FetchThumb(WeaponStone);
	FetchThumb(ArmorStone);
}

void FPlayerHud::SetUpgradeResult(uint32 InstanceId, uint8 Result, uint8 Plus, uint8 Fails)
{
	UpgradeAsked = 0;
	const FLinearColor Good(0.35f, 1.f, 0.45f), Bad(1.f, 0.4f, 0.3f);
	const TCHAR* Texts[] = { TEXT("Success! Now +%d"), TEXT("Failed. Back to +%d"), TEXT("Not enough stones"), TEXT("Not enough gold"),
		TEXT("This is the highest level of its grade"), TEXT("That did not work, please try again"), TEXT("Moved! Now +%d") };
	UpgradeNote = Result < UE_ARRAY_COUNT(Texts) ? FString(Texts[Result]).Replace(TEXT("%d"), *FString::FromInt(Plus)) : FString();
	UpgradeColor = Result == 0 || Result == 6 ? Good : Bad;
	if (Result != 5)
	{
		for (FItem& Item : Items) { if (Item.InstanceId == InstanceId) { Item.Plus = Plus; Item.Fails = Fails; } }
	}
	Refresh();
}

/** The upgrade window over the inventory: what the next level gives, costs and how likely it is. */
TSharedRef<SWidget> FPlayerHud::BuildUpgradeWindow()
{
	TWeakPtr<FPlayerHud> Self = AsShared();
	auto Line = [Self](int32 Size, const FLinearColor& Tint, TFunction<FString(const FPlayerHud&, const FItem&)> Say)
	{
		return SNew(STextBlock).AutoWrapText(true).Justification(ETextJustify::Center).Font(FCoreStyle::GetDefaultFontStyle(Size > 11 ? "Bold" : "Regular", Size)).ColorAndOpacity(Tint)
			.Text_Lambda([Self, Say]()
			{
				TSharedPtr<FPlayerHud> Hud = Self.Pin();
				const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
				return Item ? FText::FromString(Say(*Hud, *Item)) : FText();
			});
	};
	auto Picture = [Self](float Side, bool bStone)
	{
		return SNew(SBox).WidthOverride(Side).HeightOverride(Side)
			[
				SNew(SImage).Image_Lambda([Self, bStone]() -> const FSlateBrush*
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
					const FInfo* Entry = Item ? Hud->Info.Find(bStone ? Hud->StoneOf(Item->Id) : Item->Id) : nullptr;
					return Entry && Entry->Thumb.IsValid() ? Entry->Thumb.Get() : FCoreStyle::Get().GetBrush("NoBrush");
				})
			];
	};
	// three marks for the way to the next safe level
	TSharedRef<SHorizontalBox> Marks = SNew(SHorizontalBox);
	for (int32 Mark = 0; Mark < SafeEvery; ++Mark)
	{
		Marks->AddSlot().AutoWidth().Padding(3.f, 0.f)
		[
			SNew(SBox).WidthOverride(44.f).HeightOverride(9.f)
			[
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor_Lambda([Self, Mark]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
					return FSlateColor(Item && Item->Plus % SafeEvery > Mark ? FLinearColor(1.f, 0.72f, 0.2f) : FLinearColor(0.12f, 0.16f, 0.2f));
				})
			]
		];
	}
	const FLinearColor Soft(0.75f, 0.82f, 0.88f), GoldTint(1.f, 0.78f, 0.25f);
	auto Waiting = [](const FPlayerHud& Hud) { return Hud.UpgradeAsked > 0 && FPlatformTime::Seconds() - Hud.UpgradeAsked < 2.0; };
	return SNew(STapShield)
		.Visibility_Lambda([Self]()
		{
			TSharedPtr<FPlayerHud> Hud = Self.Pin();
			const FItem* Item = Hud && Hud->bUpgrade ? Hud->Find(Hud->Selected) : nullptr;
			return Item && Hud->IsGear(Item->Id) ? EVisibility::Visible : EVisibility::Collapsed;
		})
		[
			SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.55f, 0.4f, 0.15f, 1.f)).Padding(2.f)
			[
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.035f, 0.05f, 1.f)).Padding(14.f)
				[
					SNew(SBox).WidthOverride(270.f)
					[
						SNew(SVerticalBox)
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center) [ Picture(84.f, false) ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 6.f, 0.f, 0.f)
						[ Line(13, FLinearColor::White, [](const FPlayerHud& Hud, const FItem& Item) { return Hud.FullName(Item); }) ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 4.f, 0.f, 0.f)
						[
							Line(10, Soft, [](const FPlayerHud& Hud, const FItem& Item)
							{
								const FInfo* Entry = Hud.Info.Find(Item.Id);
								if (!Entry) { return FString(); }
								const bool bArmor = Entry->Armor > 0;
								const int32 Base = bArmor ? Entry->Armor : Entry->Dmg;
								if (!Hud.NextStep(Item)) { return FString::Printf(TEXT("+%d is the highest level of grade %d"), Item.Plus, Entry->Grade); }
								if (Base == 0) { return FString::Printf(TEXT("Drone damage: +%d%% to +%d%%"), Item.Plus * 5, Item.Plus * 5 + 5); }
								return FString::Printf(TEXT("%s: %s to %s"), bArmor ? TEXT("Armor") : TEXT("Damage"), *Worth(Base, Item.bRare, Item.Plus), *Worth(Base, Item.bRare, Item.Plus + 1));
							})
						]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 10.f, 0.f, 0.f) [ Marks ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 5.f, 0.f, 0.f)
						[
							Line(9, Soft, [](const FPlayerHud& Hud, const FItem& Item)
							{
								const FStep* Step = Hud.NextStep(Item);
								if (!Step) { return FString(); }
								const int32 Safe = Item.Plus - Item.Plus % SafeEvery, Left = Step->SureAfter - Item.Fails;
								return FString::Printf(TEXT("Safe at +%d, next safe level +%d\n%s"), Safe, Safe + SafeEvery, Left <= 0 ? *FString::Printf(TEXT("Guaranteed until +%d!"), Safe + SafeEvery)
									: *FString::Printf(TEXT("Guaranteed after %d more failure%s"), Left, Left == 1 ? TEXT("") : TEXT("s")));
							})
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
						[
							Line(14, GoldTint, [](const FPlayerHud& Hud, const FItem& Item)
							{
								const FStep* Step = Hud.NextStep(Item);
								return Step ? FString::Printf(TEXT("Chance %d%%"), Item.Fails >= Step->SureAfter ? 100 : Step->Chance) : FString();
							})
						]
						+ SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Center).Padding(0.f, 6.f, 0.f, 0.f)
						[
							SNew(SHorizontalBox)
							.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr; return Item && Hud->NextStep(*Item) ? EVisibility::Visible : EVisibility::Collapsed; })
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center) [ Picture(30.f, true) ]
							+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(6.f, 0.f, 0.f, 0.f)
							[
								Line(10, FLinearColor::White, [](const FPlayerHud& Hud, const FItem& Item)
								{
									const FStep* Step = Hud.NextStep(Item);
									return Step ? FString::Printf(TEXT("%d of your %s stones,  %s gold"), Step->Stones, *Amount(Hud.StonesFor(Item.Id)), *Amount(Step->Gold)) : FString();
								})
							]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
						[
							SNew(STextBlock).AutoWrapText(true).Justification(ETextJustify::Center).Font(FCoreStyle::GetDefaultFontStyle("Bold", 12))
							.ColorAndOpacity_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return FSlateColor(Hud ? Hud->UpgradeColor : FLinearColor::White); })
							.Text_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud ? FText::FromString(Hud->UpgradeNote) : FText(); })
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
						[
							SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ContentPadding(8.f)
							.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr; return Item && Hud->HigherPiece(*Item) ? EVisibility::Visible : EVisibility::Collapsed; })
							.IsEnabled_Lambda([Self, Waiting]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && !Waiting(*Hud); })
							.OnClicked_Lambda([Self]()
							{
								TSharedPtr<FPlayerHud> Hud = Self.Pin();
								const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
								const FItem* From = Item ? Hud->HigherPiece(*Item) : nullptr;
								if (From && Hud->OnMoveUpgrade) { Hud->UpgradeAsked = FPlatformTime::Seconds(); Hud->OnMoveUpgrade(From->InstanceId, Item->InstanceId); }
								return FReply::Handled();
							})
							[ Line(10, FLinearColor::White, [](const FPlayerHud& Hud, const FItem& Item) { const FItem* From = Hud.HigherPiece(Item); return From ? FString::Printf(TEXT("Move +%d here, free"), From->Plus) : FString(); }) ]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 8.f, 0.f, 0.f)
						[
							SNew(SHorizontalBox)
							+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0.f, 0.f, 3.f, 0.f)
							[
								SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ContentPadding(8.f).ButtonColorAndOpacity(FLinearColor(1.f, 0.65f, 0.15f))
								.IsEnabled_Lambda([Self, Waiting]()
								{
									TSharedPtr<FPlayerHud> Hud = Self.Pin();
									const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
									const FStep* Step = Item ? Hud->NextStep(*Item) : nullptr;
									return Step && !Waiting(*Hud) && Hud->StonesFor(Item->Id) >= Step->Stones && Hud->Gold >= uint32(Step->Gold);
								})
								.OnClicked_Lambda([Self]()
								{
									TSharedPtr<FPlayerHud> Hud = Self.Pin();
									const FItem* Item = Hud ? Hud->Find(Hud->Selected) : nullptr;
									if (Item && Hud->OnUpgrade)
									{
										Hud->UpgradeAsked = FPlatformTime::Seconds();
										Hud->UpgradeNote.Reset();
										Hud->OnUpgrade(Item->InstanceId, uint8(Item->Plus), uint8(Item->Fails));
									}
									return FReply::Handled();
								})
								[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 12)).Text(FText::FromString(TEXT("Upgrade"))) ]
							]
							+ SHorizontalBox::Slot().FillWidth(1.f).Padding(3.f, 0.f, 0.f, 0.f)
							[
								SNew(SButton).IsFocusable(false).HAlign(HAlign_Center).ContentPadding(8.f)
								.OnClicked_Lambda([Self]() { if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->bUpgrade = false; } return FReply::Handled(); })
								[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 12)).Text(FText::FromString(TEXT("Close"))) ]
							]
						]
					]
				]
			]
		];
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
	FetchSteps();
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

void FPlayerHud::FetchSteps()
{
	TWeakPtr<FPlayerHud> Self = AsShared();
	TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
	Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/upgrades")));
	Request->SetVerb(TEXT("GET"));
	Request->OnProcessRequestComplete().BindLambda([Self](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
	{
		TSharedPtr<FPlayerHud> Hud = Self.Pin();
		TArray<TSharedPtr<FJsonValue>> List;
		if (!Hud || !bOk || !Response.IsValid() || Response->GetResponseCode() != 200
			|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Response->GetContentAsString()), List)) { return; }
		Hud->Steps.Reset();
		for (const TSharedPtr<FJsonValue>& Value : List)
		{
			const TSharedPtr<FJsonObject> Object = Value->AsObject();
			if (!Object) { continue; }
			FStep& Step = Hud->Steps.AddDefaulted_GetRef();
			Object->TryGetNumberField(TEXT("stones"), Step.Stones);
			Object->TryGetNumberField(TEXT("gold"), Step.Gold);
			Object->TryGetNumberField(TEXT("chance"), Step.Chance);
			Object->TryGetNumberField(TEXT("sureAfter"), Step.SureAfter);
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
		MakeHalo(ItemId, Raw, Png->GetWidth(), Png->GetHeight());
	});
	Request->ProcessRequest();
}

#if !UE_BUILD_SHIPPING
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Widgets/SWindow.h"

/** Pairs of the same item, plain and rare, in the bag and worn. The first call only reads the item list, the second the pictures. */
namespace
{
	/** Both stones on the ground, for the test picture. */
	class SStoneShot : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SStoneShot) {} SLATE_END_ARGS()
		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(520, 260); }      // the kinds of damage, then the stones
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const HudArt::FPen Pen{ Out, Geometry };
			StoneArt::Paint(Pen, Layer, FVector2f(110.f, 118.f), 76.f, false, 1.f);
			StoneArt::Paint(Pen, Layer, FVector2f(320.f, 118.f), 76.f, true, 1.3f);
			const TCHAR* Made[] = { TEXT("1,250"), TEXT("2,500"), TEXT("3,750"), TEXT("420"), TEXT("1,250"), TEXT("1,250"), TEXT("84"), TEXT("+310"), TEXT("Miss") };
			for (int32 i = 0; i < 9; ++i)
			{
				DamageArt::Paint(Pen, Layer + 6, FVector2f(480.f + (i % 2) * 130.f, 20.f + (i / 2) * 42.f), Made[i], uint8(i), 0.4f);
			}
			return Layer + 8;
		}
	};
}

void FPlayerHud::Shot(const TArray<FString>& Args)
{
	if (Args.Num() == 1 && Args[0] == TEXT("drop"))      // in Play: both stones drop next to the hero
	{
		const UWorld* World = GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
		APawn* Own = World ? UGameplayStatics::GetPlayerPawn(World, 0) : nullptr;
		if (Own)
		{
			const FVector Feet = Own->GetActorLocation() - FVector(0, 0, Own->GetSimpleCollisionHalfHeight());
			HeroFx::DropStone(*Own, Feet + FVector(250, 150, 0), false, TEXT("Found: Weapon Upgrade Stone"));
			HeroFx::DropStone(*Own, Feet + FVector(250, -150, 0), true, TEXT("Found: Armor Upgrade Stone"));
		}
		return;
	}
	if (Args.Num() == 3 && Args[0] == TEXT("hud"))      // hud <class 0-3> <file>: the battle controls with made-up numbers
	{
		const int32 HeroClass = FMath::Clamp(FCString::Atoi(*Args[1]), 0, 3);
		static TSharedPtr<FPlayerHud> Controls;
		Controls = MakeShared<FPlayerHud>();
		Controls->SetVitals(1420, 1920, 410, 500);
		Controls->SetStats(16700, 20000, 71);
		Controls->HeroName = TEXT("Tester");
		Controls->SetGold(296700);
		Gains::Add(Gains::Exp, 1250, -0.8); Gains::Add(Gains::Exp, 3400, -0.1);
		Gains::Add(Gains::Gold, 96, -0.8); Gains::Add(Gains::Gold, 1340, -0.1);
		FProgress Xp;
		Xp.Level = 27; Xp.Exp = 61000; Xp.ExpNext = 114504; Xp.Points = 5; Xp.Attribute[0] = 60; Xp.Attribute[1] = 80; Xp.Attribute[2] = 165; Xp.Chance[0] = 1250; Xp.Chance[2] = 175;
		Controls->SetProgress(Xp);
		Controls->SetLook(uint8(HeroClass), 0, 0);
		Controls->Build();
		Controls->bStats = HeroClass == 3;
		SEventButtons::Open() = HeroClass != 1; SEventButtons::Slide() = 1.f;
		Controls->bSettings = HeroClass == 1;      // the Mage's picture: auto attack on, settings open
		if (AutoFight::IsOn() != Controls->bSettings) { AutoFight::Toggle(); }
		SkillMenu::Start(HeroClass, nullptr);
		const uint32 Made[3] = { 0x2315u, 0x21u, 0x1u };
		SkillMenu::SetState(27, 33, Made, 0);
		MobSpells::SetDebuff(MobSpells::Poison, 1, 20, 5000); MobSpells::SetDebuff(MobSpells::Stun, 1, 0, 900); MobSpells::SetDebuff(MobSpells::Sunder, 1, 30, 6000);
		const TSharedRef<SWidget> Pad = ActionPad::Create(nullptr, [HeroClass]() { ActionPad::FSkill S; S.Id = HeroClass == 2 ? -1 : HeroClass == 3 ? 2 : HeroClass; S.Left = HeroClass == 1 ? 1.8f : 0.f; S.Total = 3.f; return S; });
		const TSharedRef<SWindow> View = SNew(SWindow).ClientSize(FVector2D(1440, 810)).AutoCenter(EAutoCenter::PrimaryWorkArea)
			.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize)
			[
				SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.42f, 0.36f, 0.22f, 1.f)).Padding(0.f)
				[ SNew(SDPIScaler).DPIScale(0.75f) [ SNew(SOverlay) + SOverlay::Slot() [ Pad ] + SOverlay::Slot() [ Controls->Root.ToSharedRef() ] ] ]
			];
		FSlateApplication::Get().AddWindow(View);
		FSlateApplication::Get().ForceRedrawWindow(View);
		TArray<FColor> Seen;
		FIntVector Wide;
		if (FSlateApplication::Get().TakeScreenshot(View, Seen, Wide))
		{
			for (FColor& Pixel : Seen) { Pixel.A = 255; }
			TArray64<uint8> File;
			FImageUtils::PNGCompressImageArray(Wide.X, Wide.Y, TArrayView64<const FColor>(Seen.GetData(), Seen.Num()), File);
			FFileHelper::SaveArrayToFile(File, *Args[2]);
		}
		View->RequestDestroyWindow();
		SEventButtons::Open() = false;
		SkillMenu::Stop();
		MobSpells::Clear();
		if (AutoFight::IsOn()) { AutoFight::Toggle(); }
		return;
	}
	static TSharedPtr<FPlayerHud> Hud;
	if (Args.Num() < 1) { Hud.Reset(); return; }
	if (!Hud) { Hud = MakeShared<FPlayerHud>(); Hud->FetchCatalogue(); return; }
	Hud->Items.Reset();
	const int32 Ids[] = { 241, 241, 361, 361, 311, 311, 271, 271 }, Col[] = { 0, 2, 4, 5, 0, 2, 4, 6 }, Row[] = { 0, 0, 0, 0, 3, 3, 4, 4 };
	for (int32 i = 0; i < 8; ++i)
	{
		FItem& Item = Hud->Items.AddDefaulted_GetRef();
		Item.InstanceId = i + 1; Item.Id = Ids[i]; Item.X = Col[i]; Item.Y = Row[i]; Item.bRare = i % 2 == 1;
	}
	Hud->Items[1].Plus = 7; Hud->Items[1].Fails = 4; Hud->Items[4].Plus = 9; Hud->Items[3].Plus = 15;
	{ FItem& Red = Hud->Items.AddDefaulted_GetRef(); Red.InstanceId = 51; Red.Id = WeaponStone; Red.X = 6; Red.Y = 1; Red.Quantity = 12; }
	FItem& Stones = Hud->Items.AddDefaulted_GetRef();
	Stones.InstanceId = 50; Stones.Id = ArmorStone; Stones.X = 6; Stones.Y = 0; Stones.Quantity = 37;
	Hud->Gold = 12000;
	Hud->Selected = 2;
	Hud->OpenUpgrade(TEXT("Success! Now +7"));
	for (const int32 Id : { 311, 321, 341, 361 })
	{
		FItem& Item = Hud->Items.AddDefaulted_GetRef();
		Item.InstanceId = 100 + Id; Item.Id = Id; Item.bEquipped = true; Item.bRare = Id != 321;
	}
	for (const FItem& Item : Hud->Items) { Hud->FetchThumb(Item.Id); }
	TSharedRef<SInventoryGrid> Bag = SNew(SInventoryGrid);
	Bag->Owner = Hud;
	TSharedRef<SEquipmentPanel> Panel = SNew(SEquipmentPanel);
	Panel->Owner = Hud;
	TSharedRef<SWindow> Shown = SNew(SWindow).ClientSize(FVector2D(1640, 860)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize)
		[
			SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 1.f)).Padding(4.f)
			[
				SNew(SDPIScaler).DPIScale(2.f)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().Padding(0.f, 0.f, 8.f, 0.f) [ Bag ]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top) [ SNew(SVerticalBox) + SVerticalBox::Slot().AutoHeight() [ Panel ] + SVerticalBox::Slot().AutoHeight() [ SNew(SStoneShot) ] ]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Top).Padding(8.f, 0.f, 0.f, 0.f) [ Hud->BuildUpgradeWindow() ]
				]
			]
		];
	FSlateApplication::Get().AddWindow(Shown);
	FSlateApplication::Get().ForceRedrawWindow(Shown);
	TArray<FColor> Pixels;
	FIntVector Size;
	if (FSlateApplication::Get().TakeScreenshot(Shown, Pixels, Size))
	{
		for (FColor& Pixel : Pixels) { Pixel.A = 255; }
		TArray64<uint8> Png;
		FImageUtils::PNGCompressImageArray(Size.X, Size.Y, TArrayView64<const FColor>(Pixels.GetData(), Pixels.Num()), Png);
		FFileHelper::SaveArrayToFile(Png, *Args[0]);
	}
	Shown->RequestDestroyWindow();
}

static FAutoConsoleCommand BagShot(TEXT("Atlantis.BagShot"), TEXT("Saves a picture of plain and rare items in the bag: file (nothing: forget it)"),
	FConsoleCommandWithArgsDelegate::CreateStatic(&FPlayerHud::Shot));
#endif
