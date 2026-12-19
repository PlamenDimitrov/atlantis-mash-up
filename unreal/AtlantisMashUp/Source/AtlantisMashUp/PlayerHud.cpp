#include "PlayerHud.h"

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
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	const TCHAR* ItemsUrl = TEXT("http://127.0.0.1:8095/game/api/items");
	constexpr float Cell = 24.f;          // one inventory cell on the screen
	constexpr float Portrait = 64.f;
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
}

/** The grid: lines, then every item as a box of its size with its picture, name and count. Taps do nothing yet. */
class SInventoryGrid : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SInventoryGrid) {}
	SLATE_END_ARGS()

	TWeakPtr<FPlayerHud> Owner;

	void Construct(const FArguments&) {}

	/** A tap picks the item under it (or nothing); it is always taken here, so it never reaches the game and sends the hero walking. */
	virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
	{
		TSharedPtr<FPlayerHud> Hud = Owner.Pin();
		if (Hud.IsValid())
		{
			const FVector2f P = Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition());
			const int32 CX = FMath::FloorToInt(P.X / Cell), CY = FMath::FloorToInt(P.Y / Cell);
			Hud->Selected = 0;
			for (const FPlayerHud::FItem& Item : Hud->Items)
			{
				const FPlayerHud::FInfo* Info = Hud->Info.Find(Item.Id);
				const int32 W = Info ? Info->Width : 1, H = Info ? Info->Height : 1;
				if (!Item.bEquipped && CX >= Item.X && CX < Item.X + W && CY >= Item.Y && CY < Item.Y + H)
				{
					Hud->Selected = Item.InstanceId;
					break;
				}
			}
		}
		return FReply::Handled();
	}
	virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }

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
			Box(At, Size, White(), FLinearColor(0.1f, 0.22f, 0.27f, 1.f), Layer + 2);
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
		return Layer + 6;
	}
};

/**
 * The hero panel: the seven places of a hero in the order of its picture (helm on top; weapon 1, armor, weapon 2;
 * gloves, pants, boots). A place shows the worn item's picture, or only its name when empty (the hero then wears the
 * basic leather clothes, grade 0, which are never shown and never come off).
 */
class SEquipmentPanel : public SLeafWidget
{
public:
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
				ESlateDrawEffect::None, Worn ? FLinearColor(0.1f, 0.22f, 0.27f, 1.f) : FLinearColor(0.05f, 0.07f, 0.09f, 1.f));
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

FPlayerHud::FPlayerHud() {}
FPlayerHud::~FPlayerHud() { Detach(); }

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
	const FSlateFontInfo Big = FCoreStyle::GetDefaultFontStyle("Bold", 22);
	TWeakPtr<FPlayerHud> Self = AsShared();

	// A bar: dark back, coloured fill (a sized box inside), numbers on top.
	auto Bar = [Self, Small](bool bHealth)
	{
		return SNew(SBox).HeightOverride(18.f).WidthOverride(170.f)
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
					return Max ? 170.f * FMath::Clamp(static_cast<float>(Value) / Max, 0.f, 1.f) : 0.f;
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

	// The root lets taps past its empty corners; the parts keep theirs, so a tap on them never sends the hero walking.
	SAssignNew(Root, SBox).HAlign(HAlign_Left).VAlign(VAlign_Bottom).Padding(FMargin(12.f, 0.f, 0.f, 12.f))
	.Visibility(EVisibility::SelfHitTestInvisible)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
		[
			SNew(SBox).WidthOverride(Portrait).HeightOverride(Portrait)
			[
				SNew(SOverlay)
				+ SOverlay::Slot() [ SNew(SBorder).BorderImage(Round()).BorderBackgroundColor(FLinearColor(0.05f, 0.1f, 0.14f, 0.92f)) ]
				+ SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Center)
				[
					SNew(STextBlock).Font(Big).ShadowOffset(FVector2D(1, 1))
					.Text_Lambda([Self]()
					{
						TSharedPtr<FPlayerHud> Hud = Self.Pin();
						return Hud && !Hud->HeroName.IsEmpty() ? FText::FromString(Hud->HeroName.Left(1).ToUpper()) : FText();
					})
				]
			]
		]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(8.f, 0.f, 0.f, 0.f)
		[
			SNew(SVerticalBox)
			+ SVerticalBox::Slot().AutoHeight()
			[
				SNew(STextBlock).Font(Small).ShadowOffset(FVector2D(1, 1))
				.Text_Lambda([Self]()
				{
					TSharedPtr<FPlayerHud> Hud = Self.Pin();
					return Hud ? FText::FromString(FString::Printf(TEXT("%s  %s"), *Hud->HeroName, *Hud->ClassName)) : FText();
				})
			]
			+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 2.f, 0.f, 0.f) [ Bar(true) ]
			+ SVerticalBox::Slot().AutoHeight().Padding(0.f, 3.f, 0.f, 0.f) [ Bar(false) ]
		]
		+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(10.f, 0.f, 0.f, 0.f)
		[
			SNew(SButton).IsFocusable(false)
			.OnClicked_Lambda([Self]()
			{
				if (TSharedPtr<FPlayerHud> Hud = Self.Pin()) { Hud->ToggleWindow(); }
				return FReply::Handled();
			})
			[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 12)).Text(FText::FromString(TEXT("Inventory"))) ]
		]
	];

	SAssignNew(Grid, SInventoryGrid);
	Grid->Owner = AsShared();
	TSharedPtr<SEquipmentPanel> Doll;
	SAssignNew(Doll, SEquipmentPanel);
	Doll->Owner = AsShared();
	// The inventory window: title, close button, then the scrolling grid. Centred; it keeps the taps that fall on it.
	SAssignNew(Window, SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
	.Visibility_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud && Hud->bOpen ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
	[
		SNew(SBorder).BorderImage(White()).BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.95f)).Padding(8.f)
		// Every tap on the window (titles, gaps, borders) stops here, so it never sends the hero walking.
		.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		.OnMouseButtonUp_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
		[
			SNew(SBox).HeightOverride(560.f)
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
										SNew(SBox).WidthOverride(72.f).HeightOverride(72.f)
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
										.Text_Lambda([Self]() { TSharedPtr<FPlayerHud> Hud = Self.Pin(); return Hud ? Hud->Describe() : FText(); })
									]
								]
							]
						]
					]
					+ SHorizontalBox::Slot().AutoWidth()
					[
						SNew(SScrollBox)
						+ SScrollBox::Slot() [ Grid.ToSharedRef() ]
					]
				]
			]
		]
	];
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
	if (GEngine && GEngine->GameViewport && Root)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Root.ToSharedRef());
		GEngine->GameViewport->RemoveViewportWidgetContent(Window.ToSharedRef());
	}
}

void FPlayerHud::Hide()
{
	bOpen = false;
	Items.Reset();
	Got.Reset();
	SetVitals(0, 0, 0, 0);
	SetHero(FString(), FString());
	Detach();
}

void FPlayerHud::ToggleWindow()
{
	bOpen = !bOpen;
	Selected = 0;
	if (bOpen)
	{
		Items.Reset();
		Got.Reset();
		OpenedAt = FPlatformTime::Seconds();
		if (OnOpenInventory) { OnOpenInventory(); }
	}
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
		return FText::FromString(TEXT("Tap an item to see it."));
	}
	const FInfo* Entry = Info.Find(Item->Id);
	if (!Entry || Entry->Name.IsEmpty())
	{
		return FText::FromString(FString::Printf(TEXT("Item %d"), Item->Id));
	}
	auto Nice = [](FString Text) { Text = Text.ToLower(); if (!Text.IsEmpty()) { Text[0] = FChar::ToUpper(Text[0]); } return Text; };
	const bool bPotion = Entry->Slot == TEXT("POTION");
	FString Out = Entry->Name + TEXT("\n");
	Out += Nice(Entry->Slot) + (Entry->Grade > 0 ? FString::Printf(TEXT(", grade %d"), Entry->Grade) : FString()) + TEXT("\n");
	Out += Entry->HeroClass.IsEmpty() ? TEXT("For every class\n") : FString::Printf(TEXT("For %s only\n"), *Nice(Entry->HeroClass));
	Out += FString::Printf(TEXT("Size %d x %d\n"), Entry->Width, Entry->Height);
	if (Item->Quantity > 1) { Out += FString::Printf(TEXT("Quantity %d\n"), Item->Quantity); }
	Out += Item->bEquipped ? TEXT("Worn") : bPotion ? TEXT("Used from the backpack") : TEXT("In the backpack");
	return FText::FromString(Out);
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
	if (Got.Num() != Count)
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
	Request->SetURL(ItemsUrl);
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
	Request->SetURL(FString::Printf(TEXT("%s/%d/thumb"), ItemsUrl, ItemId));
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
