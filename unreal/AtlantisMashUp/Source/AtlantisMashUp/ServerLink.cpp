#include "ServerLink.h"
#include "Amount.h"

#include "MobSpots.h"
#include "QualityPreset.h"

#include "GameProtocol.h"
#include "GameMaps.h"
#include "ClientEndpoint.h"
#include "ServerPicker.h"
#include "HeroGear.h"
#include "ShotFx.h"
#include "PlayerHud.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Common/UdpSocketBuilder.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HttpModule.h"
#include "Kismet/GameplayStatics.h"
#include "OtherHeroes.h"
#include "HeroFx.h"
#include "Gains.h"
#include "Mobs.h"
#include "ServerAuto.h"
#include "SkillMenu.h"
#include "ArenaMenu.h"
#include "BossBook.h"
#include "Leaderboard.h"
#include "MobSpells.h"
#include "TapShield.h"
#include "GameFramework/PlayerController.h"
#include "IWebSocket.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Misc/ConfigCacheIni.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SocketSubsystem.h"
#include "Sockets.h"
#include "Styling/CoreStyle.h"
#include "UObject/UnrealType.h"
#include "WebSocketsModule.h"
#include "Widgets/Input/SButton.h"
#include "GameFramework/SpringArmComponent.h"
#include "Widgets/Input/SCheckBox.h"
#include "Widgets/Input/SComboBox.h"
#include "Widgets/Input/SSlider.h"
#include "Widgets/Input/SSpinBox.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SDPIScaler.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	const TCHAR* ConfigSection = TEXT("AtlantisDebugLogin");
	const TCHAR* TopMap = TEXT("Lvl_TopDown");                    // where the game starts and logout returns to
	const TCHAR* TopMapPath = TEXT("/Game/TopDown/Lvl_TopDown");
	constexpr int32 TileOffset = 128; // server tile = client tile + 128
	constexpr double UdpPatience = 2.0;
	constexpr double LostAfter = 5.0;

	constexpr int32 TeleportMaps = 8;     // the highest map id
	FString HeroClassName(int32 Number)
	{
		static const TCHAR* Names[] = { TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
		return Number >= 0 && Number <= 3 ? Names[Number] : TEXT("");
	}
	const FLinearColor OnlineGreen(0.1f, 0.85f, 0.25f);
	const FLinearColor OfflineGrey(0.25f, 0.25f, 0.28f);

	FString MapName(int32 Id)
	{
		const GameMaps::FDestination* Map = GameMaps::Find(Id);
		return Map ? Map->Label : TEXT("?");
	}

	const FSlateBrush* Circle()
	{
		static const FSlateRoundedBoxBrush Brush(FLinearColor::White, 6.f, FVector2f(12.f, 12.f));
		return &Brush;
	}
}

bool UServerLink::ShouldCreateSubsystem(UObject* Outer) const
{
#if UE_BUILD_SHIPPING
	return false;
#else
	return Super::ShouldCreateSubsystem(Outer);
#endif
}

void UServerLink::Deinitialize()
{
	Disconnect(TEXT("Not connected"));
	CloseClientScreen();
	if (Panel && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Panel.ToSharedRef());
	}
	Panel.Reset();
	if (Overlay && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
	}
	if (PadWidget && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(PadWidget.ToSharedRef());
	}
	PadWidget.Reset();
	Overlay.Reset();
	Quality.Reset();     // puts the screen settings back
	Super::Deinitialize();
}

void UServerLink::KeepPanelOnScreen()
{
	// Loading a level clears the screen, so the panel is put back once per level.
	UWorld* Current = World();
	if (!Current || Current == PanelWorld.Get() || !GEngine || !GEngine->GameViewport)
	{
		return;
	}
	if (!Panel)
	{
		BuildPanel();
	}
	GEngine->GameViewport->RemoveViewportWidgetContent(Panel.ToSharedRef());
	GEngine->GameViewport->AddViewportWidgetContent(Panel.ToSharedRef(), 10);
	if (!Hud)
	{
		Hud = MakeShared<FPlayerHud>();
		Hud->OnOpenInventory = [this]() { Send(GameProtocol::FInventoryRequest().Write()); };
		Hud->OnOpenStats = [this]() { Send(GameProtocol::FStatsRequest().Write()); };
		Hud->OnLogout = [this]() { OpenClient(); };
		Hud->OnAddStat = [this](int32 Attribute, int32 Count)
		{
			GameProtocol::FAddStat Add;
			Add.Stat = static_cast<uint8>(Attribute);
			Add.Count = static_cast<uint8>(Count);
			Send(Add.Write());
		};
		Hud->OnMoveItem = [this](uint32 Item, int32 X, int32 Y)
		{
			GameProtocol::FMoveItem Move;
			Move.InstanceId = Item;
			Move.X = static_cast<uint8>(X);
			Move.Y = static_cast<uint8>(Y);
			Send(Move.Write());
		};
		Hud->OnUpgrade = [this](uint32 Item, uint8 Plus, uint8 Fails)
		{
			GameProtocol::FUpgradeItem Ask;
			Ask.InstanceId = Item;
			Ask.Plus = Plus;
			Ask.Fails = Fails;
			Send(Ask.Write());
		};
		Hud->OnMoveUpgrade = [this](uint32 From, uint32 To)
		{
			GameProtocol::FTransferUpgrade Ask;
			Ask.FromId = From;
			Ask.ToId = To;
			Send(Ask.Write());
		};
		Hud->OnEquipAll = [this](uint8 Action)
		{
			GameProtocol::FEquipAll All;
			All.Action = Action;
			Send(All.Write());
		};
		Hud->OnEquipItem = [this](uint32 Item, uint8 How)
		{
			GameProtocol::FEquipItem Equip;
			Equip.InstanceId = Item;
			Equip.On = How;
			Send(Equip.Write());
		};
	}
	if (State == EState::Online) { Hud->Attach(); SkillMenu::Close(); BossBook::Close(); Leaderboard::Close(); ArenaMenu::Attach(); } // the screen was cleared by the level change
	PanelWorld = Current;
	RefreshQuality();
}

void UServerLink::SaveSettings() const
{
	GConfig->SetBool(ConfigSection, TEXT("Expanded"), bExpanded, GGameUserSettingsIni);
	GConfig->SetInt(ConfigSection, TEXT("Tab"), Tab, GGameUserSettingsIni);
	GConfig->SetFloat(ConfigSection, TEXT("Zoom"), Zoom, GGameUserSettingsIni);
	GConfig->SetFloat(ConfigSection, TEXT("Yaw"), Yaw, GGameUserSettingsIni);
	GConfig->SetFloat(ConfigSection, TEXT("Tilt"), Tilt, GGameUserSettingsIni);
	GConfig->SetInt(ConfigSection, TEXT("Gait"), Gait, GGameUserSettingsIni);
	GConfig->SetInt(ConfigSection, TEXT("TeleMap"), TeleMap, GGameUserSettingsIni);
	GConfig->SetInt(ConfigSection, TEXT("TeleX"), TeleX, GGameUserSettingsIni);
	GConfig->SetInt(ConfigSection, TEXT("TeleY"), TeleY, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

void UServerLink::ApplyCamera()
{
	APawn* Pawn = Hero();
	USpringArmComponent* Arm = Pawn ? Pawn->FindComponentByClass<USpringArmComponent>() : nullptr;
	if (!Arm)
	{
		return;
	}
	Arm->TargetArmLength = 120000.f / FMath::Max(Zoom, 1.f); // 1200 at 100%
	Arm->SetRelativeRotation(FRotator(-Tilt, Yaw, 0.f));     // the arm uses absolute rotation
	CameraPawn = Pawn;
}

void UServerLink::ResetCamera()
{
	Zoom = 100.f;
	Yaw = 45.f;
	Tilt = 50.f;
	ApplyCamera();
	SaveSettings();
}

void UServerLink::ApplySpeed() const
{
	double Running = 492.0;
	ReadNumber(TEXT("RunningSpeed"), Running);
	// The server decides on a map with zones (walking in a safe zone, swimming outside); elsewhere it echoes the choice.
	const uint8 Now = State == EState::Online ? ServerGait : Gait;
	// A step keeps the speed it began with, so being held is not a speed: GridMove.cpp lets the step wait.
	WriteNumber(TEXT("MoveSpeed"), (Now == 1 ? Running * 0.5 : Running) * FMath::Max(0.2f, MobSpells::Pace()));
	if (APawn* Pawn = Hero())
	{
		UHeroGear::SetSwimming(*Pawn, Now == 2);
	}
}

void UServerLink::ApplyGear()
{
	if (APawn* Pawn = Hero())
	{
		if (State == EState::Online) { UHeroGear::Dress(*Pawn, HeroClass, Gear, Rare); }
	}
	if (Hud) { Hud->SetLook(HeroClass, Gear, Rare); }
	RefreshQuality();
}

void UServerLink::RefreshQuality()
{
	if (Quality)
	{
		QualityPawn = Hero();
		QualityOthers = OtherHeroes::Revision();
		TArray<APawn*> Others;
		OtherHeroes::Pawns(Others);
		Quality->Refresh(QualityPawn.Get(), Others);
	}
}

void UServerLink::BuildPanel()
{
	FString Username, Password;
	GConfig->GetString(ConfigSection, TEXT("Username"), Username, GGameUserSettingsIni);
	GConfig->GetString(ConfigSection, TEXT("Password"), Password, GGameUserSettingsIni);
	int32 SavedGait = 0;
	GConfig->GetBool(ConfigSection, TEXT("Expanded"), bExpanded, GGameUserSettingsIni);
	GConfig->GetInt(ConfigSection, TEXT("Tab"), Tab, GGameUserSettingsIni);
	GConfig->GetFloat(ConfigSection, TEXT("Zoom"), Zoom, GGameUserSettingsIni);
	GConfig->GetFloat(ConfigSection, TEXT("Yaw"), Yaw, GGameUserSettingsIni);
	GConfig->GetFloat(ConfigSection, TEXT("Tilt"), Tilt, GGameUserSettingsIni);
	GConfig->GetInt(ConfigSection, TEXT("Gait"), SavedGait, GGameUserSettingsIni);
	Gait = SavedGait == 1 ? 1 : 0;
	Tab = FMath::Clamp(Tab, 0, 3);
	GConfig->GetInt(ConfigSection, TEXT("TeleMap"), TeleMap, GGameUserSettingsIni);
	GConfig->GetInt(ConfigSection, TEXT("TeleX"), TeleX, GGameUserSettingsIni);
	GConfig->GetInt(ConfigSection, TEXT("TeleY"), TeleY, GGameUserSettingsIni);
	TeleMap = FMath::Clamp(TeleMap, 1, TeleportMaps);
	TeleX = FMath::Clamp(TeleX, 0, 255);
	TeleY = FMath::Clamp(TeleY, 0, 255);

	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	const FLinearColor Selected(0.15f, 0.45f, 0.65f, 1.f), Idle(0.16f, 0.16f, 0.2f, 1.f);
	Quality = MakeShared<FQualityPreset>();
	LodChoices = { MakeShared<FString>(TEXT("LOD0 (full)")), MakeShared<FString>(TEXT("LOD1 (about half)")), MakeShared<FString>(TEXT("LOD2 (lightest)")) };

	UsernameBox = SNew(SEditableTextBox).HintText(FText::FromString(TEXT("Username"))).Text(FText::FromString(Username)).Font(Font);
	PasswordBox = SNew(SEditableTextBox).HintText(FText::FromString(TEXT("Password"))).Text(FText::FromString(Password)).IsPassword(true).Font(Font);

	auto TabButton = [Self, Font, Selected, Idle](const TCHAR* Label, int32 Index)
	{
		return SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.ButtonColorAndOpacity_Lambda([Self, Index, Selected, Idle]() { return Self.IsValid() && Self->Tab == Index ? Selected : Idle; })
			.OnClicked_Lambda([Self, Index]()
			{
				if (Self.IsValid()) { Self->Tab = Index; Self->SaveSettings(); }
				return FReply::Handled();
			})
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(Label)) ];
	};

	SAssignNew(HeroCombo, SComboBox<TSharedPtr<uint32>>)
		.OptionsSource(&HeroOptions)
		.IsEnabled_Lambda([Self]() { return Self.IsValid() && !Self->bClientMode; })
		.OnGenerateWidget_Lambda([Self, Font](TSharedPtr<uint32> Item)
		{
			FString Text;
			if (Self.IsValid() && Item.IsValid())
			{
				for (const FHeroEntry& Entry : Self->Heroes)
				{
					if (Entry.Id == *Item)
					{
						Text = FString::Printf(TEXT("%s%s  -  %s, level %d, %s"), Self->HeroId == Entry.Id ? TEXT("* ") : TEXT(""),
							*Entry.Name, *Entry.Class, Entry.Level, *MapName(Entry.MapId));
					}
				}
			}
			return SNew(STextBlock).Font(Font).Text(FText::FromString(Text));
		})
		.OnSelectionChanged_Lambda([Self](TSharedPtr<uint32> Item, ESelectInfo::Type How)
		{
			if (Self.IsValid() && Item.IsValid() && How != ESelectInfo::Direct) { Self->ChooseHero(*Item); }
		})
		[
			SNew(STextBlock).Font(Font)
			.Text_Lambda([Self]()
			{
				if (!Self.IsValid()) { return FText(); }
				for (const FHeroEntry& Entry : Self->Heroes)
				{
					if (Entry.Id == Self->HeroId && Self->HeroId != 0)
					{
						return FText::FromString(FString::Printf(TEXT("%s  -  %s, level %d"), *Entry.Name, *Entry.Class, Entry.Level));
					}
				}
				return FText::FromString(Self->Heroes.Num() ? TEXT("Choose a hero...") : TEXT("Heroes (log in first)"));
			})
		];

	// Collapsed: one small button, the state dot and a D. Expanded: the dropdown and the two tabs. The root lets clicks past its empty
	// corners; the panel itself keeps them, so a click on it never sends the hero walking.
	// opening the model detail list forgets the last pick: a list box ignores a tap on what it holds as chosen
	const TSharedRef<TWeakPtr<SComboBox<TSharedPtr<FString>>>> DetailBox = MakeShared<TWeakPtr<SComboBox<TSharedPtr<FString>>>>();
	SAssignNew(Panel, SBox)
	.HAlign(HAlign_Left)
	.VAlign(VAlign_Top)
	.Padding(FMargin(150.f, 230.f, 0.f, 0.f))       // under the hero panel, right of the settings gear
	.Visibility_Lambda([Self]() { return Self.IsValid() && !Self->IsClientScreen() ? EVisibility::SelfHitTestInvisible : EVisibility::Collapsed; })
	[
		SNew(SDPIScaler).DPIScale(1.4f)          // the whole debug window is 1.4x bigger
		[
		SNew(STapShield)
		[
		SNew(SBox).WidthOverride_Lambda([Self]() { return Self.IsValid() && Self->bExpanded ? FOptionalSize(340.f) : FOptionalSize(); })
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor_Lambda([Self]() { return FSlateColor(FLinearColor(0.02f, 0.03f, 0.04f, Self.IsValid() && Self->bExpanded ? 0.88f : 0.f)); })
			.Padding_Lambda([Self]() { return FMargin(Self.IsValid() && Self->bExpanded ? 10.f : 0.f); })
			.OnMouseButtonDown_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
			.OnMouseButtonUp_Lambda([](const FGeometry&, const FPointerEvent&) { return FReply::Handled(); })
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SButton)
					.IsFocusable(false)
					.ContentPadding(FMargin(4.f, 4.f))
					.OnClicked_Lambda([Self]()
					{
						if (Self.IsValid()) { Self->bExpanded = !Self->bExpanded; Self->SaveSettings(); }
						return FReply::Handled();
					})
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 5, 0)
						[
							SNew(SImage).Image(Circle())
							.ColorAndOpacity_Lambda([Self]() { return FSlateColor(Self.IsValid() && Self->State == EState::Online ? OnlineGreen : OfflineGrey); })
						]
						+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
						[
							SNew(STextBlock).Font(Font)
							.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->bExpanded ? TEXT("Debug menu  (collapse)") : TEXT("D")); })
						]
					]
				]
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SVerticalBox)
					.Visibility_Lambda([Self]() { return Self.IsValid() && Self->bExpanded ? EVisibility::Visible : EVisibility::Collapsed; })
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 4)
					[ HeroCombo.ToSharedRef() ]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 4)
					[
						SNew(SHorizontalBox)
						+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0, 0, 2, 0) [ TabButton(TEXT("Login"), 0) ]
						+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 2, 0) [ TabButton(TEXT("Environment"), 1) ]
						+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 2, 0) [ TabButton(TEXT("Hero"), 2) ]
						+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ TabButton(TEXT("Quality"), 3) ]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() && Self->Tab == 0 ? EVisibility::Visible : EVisibility::Collapsed; })
						[ BuildLoginTab() ]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() && Self->Tab == 1 ? EVisibility::Visible : EVisibility::Collapsed; })
						[ BuildEnvironmentTab() ]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() && Self->Tab == 2 ? EVisibility::Visible : EVisibility::Collapsed; })
						[ BuildHeroTab() ]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SVerticalBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() && Self->Tab == 3 ? EVisibility::Visible : EVisibility::Collapsed; })
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
						[
							SNew(SButton)
							.IsFocusable(false)
							.HAlign(HAlign_Center)
							.OnClicked_Lambda([Self]()
							{
								if (Self.IsValid() && Self->Quality)
								{
									TArray<APawn*> Others;
									OtherHeroes::Pawns(Others);
									Self->Quality->Cycle(Self->Hero(), Others);
								}
								return FReply::Handled();
							})
							[
								SNew(STextBlock).Font(Font)
								.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->Quality ? Self->Quality->Title() : FString()); })
							]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
						[
							// model detail: shows the preset's own, and can be forced by hand (the next preset puts it back)
							SAssignNew(*DetailBox, SComboBox<TSharedPtr<FString>>)
							.OptionsSource(&LodChoices)
							.OnComboBoxOpening_Lambda([DetailBox]() { if (const TSharedPtr<SComboBox<TSharedPtr<FString>>> Box = DetailBox->Pin()) { Box->ClearSelection(); } })
							.OnGenerateWidget_Lambda([Font](TSharedPtr<FString> Item) { return SNew(STextBlock).Font(Font).Text(FText::FromString(*Item)); })
							.OnSelectionChanged_Lambda([Self](TSharedPtr<FString> Item, ESelectInfo::Type Info)
							{
								if (Info == ESelectInfo::Direct || !Item || !Self.IsValid() || !Self->Quality) { return; }
								TArray<APawn*> Others;
								OtherHeroes::Pawns(Others);
								Self->Quality->SetLod(Self->LodChoices.IndexOfByPredicate([&Item](const TSharedPtr<FString>& Choice) { return Choice == Item; }), Self->Hero(), Others);
							})
							[
								SNew(STextBlock).Font(Font)
								.Text_Lambda([Self]()
								{
									const int32 Lod = Self.IsValid() && Self->Quality ? Self->Quality->Lod() : 0;
									return FText::FromString(FString::Printf(TEXT("Model detail: LOD%d%s"), Lod, Lod == 0 ? TEXT(" (full)") : Lod == 2 ? TEXT(" (lightest)") : TEXT("")));
								})
							]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
						[
							SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 9)).ColorAndOpacity(FLinearColor::White)
							.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->Quality ? Self->Quality->Readout() : FString()); })
						]
					]
				]
			]
		]
		]
		]
	];
	RebuildHeroList();
}

TSharedRef<SWidget> UServerLink::BuildLoginTab()
{
	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2) [ UsernameBox.ToSharedRef() ]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2) [ PasswordBox.ToSharedRef() ]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
		[
			ServerPicker::Make(Font, FMargin(4))
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
		[
			SNew(SCheckBox)
			.OnCheckStateChanged_Lambda([Self](ECheckBoxState Box) { if (Self.IsValid()) { Self->bForceTcp = Box == ECheckBoxState::Checked; } })
			[ SNew(STextBlock).Text(FText::FromString(TEXT("Use TCP (skip UDP)"))).Font(Font).ColorAndOpacity(FLinearColor::White) ]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.OnClicked_Lambda([Self]()
			{
				if (Self.IsValid())
				{
					if (Self->State == EState::Offline) { Self->Login(0); }
					else { Self->Disconnect(TEXT("Disconnected")); }
				}
				return FReply::Handled();
			})
			[
				SNew(STextBlock).Font(Font)
				.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->State != EState::Offline ? TEXT("Disconnect") : TEXT("Connect")); })
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 4)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->Logout(); } return FReply::Handled(); })
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Logout (forget account)"))) ]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 4)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->OpenClient(); } return FReply::Handled(); })
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Client login"))) ]
		]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(STextBlock).Font(Font).AutoWrapText(true).ColorAndOpacity(FLinearColor(0.6f, 0.9f, 1.f))
			.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() ? Self->Status : FString()); })
		];
}

TSharedRef<SWidget> UServerLink::BuildEnvironmentTab()
{
	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	const FLinearColor Selected(0.15f, 0.45f, 0.65f, 1.f), Idle(0.16f, 0.16f, 0.2f, 1.f);

	auto Label = [Font, Self](TFunction<FString(UServerLink&)> Text)
	{
		return SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor::White)
			.Text_Lambda([Self, Text]() { return Self.IsValid() ? FText::FromString(Text(*Self.Get())) : FText(); });
	};
	auto Slider = [Self](float Min, float Max, TFunction<float(UServerLink&)> Get, TFunction<void(UServerLink&, float)> Set)
	{
		return SNew(SSlider)
			.MinValue(Min).MaxValue(Max)
			.Value_Lambda([Self, Get]() { return Self.IsValid() ? Get(*Self.Get()) : 0.f; })
			.OnValueChanged_Lambda([Self, Set](float Value)
			{
				if (Self.IsValid()) { Set(*Self.Get(), Value); Self->ApplyCamera(); }
			})
			.OnMouseCaptureEnd_Lambda([Self]() { if (Self.IsValid()) { Self->SaveSettings(); } });
	};
	auto GaitButton = [Self, Font, Selected, Idle](const TCHAR* Text, uint8 Value)
	{
		return SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.ButtonColorAndOpacity_Lambda([Self, Value, Selected, Idle]() { return Self.IsValid() && Self->Gait == Value ? Selected : Idle; })
			.OnClicked_Lambda([Self, Value]()
			{
				if (Self.IsValid()) { Self->Gait = Value; Self->ApplySpeed(); Self->SaveSettings(); }
				return FReply::Handled();
			})
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(Text)) ];
	};

	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
		[ Label([](UServerLink& L) { return FString::Printf(TEXT("Zoom %d%%"), FMath::RoundToInt(L.Zoom)); }) ]
		+ SVerticalBox::Slot().AutoHeight()
		[ Slider(85.f, 400.f, [](UServerLink& L) { return L.Zoom; },
			[](UServerLink& L, float V) { L.Zoom = FMath::Abs(V - 100.f) < 6.f ? 100.f : V; }) ]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 2)
		[ Label([](UServerLink& L) { return FString::Printf(TEXT("Rotate %d"), FMath::RoundToInt(L.Yaw)); }) ]
		+ SVerticalBox::Slot().AutoHeight()
		[ Slider(-180.f, 180.f, [](UServerLink& L) { return L.Yaw; }, [](UServerLink& L, float V) { L.Yaw = V; }) ]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 2)
		[ Label([](UServerLink& L) { return FString::Printf(TEXT("Tilt %d"), FMath::RoundToInt(L.Tilt)); }) ]
		+ SVerticalBox::Slot().AutoHeight()
		[ Slider(15.f, 85.f, [](UServerLink& L) { return L.Tilt; }, [](UServerLink& L, float V) { L.Tilt = V; }) ]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 4)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->ResetCamera(); } return FReply::Handled(); })
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Reset to default camera"))) ]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 2)
		[ SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor::White).Text(FText::FromString(TEXT("Move (WaterCity: the zone decides)"))) ]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0, 0, 2, 0) [ GaitButton(TEXT("Running"), 0) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ GaitButton(TEXT("Walking (half speed)"), 1) ]
		];
}

TSharedRef<SWidget> UServerLink::BuildHeroTab()
{
	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 12);
	const FLinearColor Selected(0.15f, 0.45f, 0.65f, 1.f), Idle(0.16f, 0.16f, 0.2f, 1.f);
	const FLinearColor AimOnColour(0.95f, 0.55f, 0.1f, 1.f);

	auto MapButton = [Self, Font, Selected, Idle](int32 Id)
	{
		return SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.ButtonColorAndOpacity_Lambda([Self, Id, Selected, Idle]() { return Self.IsValid() && Self->TeleMap == Id ? Selected : Idle; })
			.OnClicked_Lambda([Self, Id]()
			{
				if (Self.IsValid()) { Self->TeleMap = Id; Self->SaveSettings(); }
				return FReply::Handled();
			})
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(MapName(Id))) ];
	};
	auto Tile = [Self, Font](bool bX)
	{
		return SNew(SSpinBox<int32>)
			.Font(Font)
			.MinValue(0).MaxValue(255).MinSliderValue(0).MaxSliderValue(255)
			.Value_Lambda([Self, bX]() { return Self.IsValid() ? (bX ? Self->TeleX : Self->TeleY) : 0; })
			.OnValueChanged_Lambda([Self, bX](int32 V) { if (Self.IsValid()) { (bX ? Self->TeleX : Self->TeleY) = V; } })
			.OnValueCommitted_Lambda([Self, bX](int32 V, ETextCommit::Type)
			{
				if (Self.IsValid()) { (bX ? Self->TeleX : Self->TeleY) = V; Self->SaveSettings(); }
			});
	};

	return SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.ButtonColorAndOpacity_Lambda([Self, AimOnColour, Idle]() { return Self.IsValid() && Self->IsAiming() ? AimOnColour : Idle; })
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->ToggleAim(); } return FReply::Handled(); })
			[
				SNew(STextBlock).Font(Font)
				.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->IsAiming() ? TEXT("Aim ON (click to switch off)") : TEXT("Aim OFF (click to switch on)")); })
			]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 2)
		[ SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor::White).Text(FText::FromString(TEXT("Teleport to map"))) ]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0, 0, 2, 0) [ MapButton(1) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 2, 0) [ MapButton(2) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ MapButton(3) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ MapButton(4) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ MapButton(8) ]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 2)
		[ SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor::White).Text(FText::FromString(TEXT("Tile X and Y (0 to 255, as on the walk map)"))) ]
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(SHorizontalBox)
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(0, 0, 2, 0) [ Tile(true) ]
			+ SHorizontalBox::Slot().FillWidth(1.f).Padding(2, 0, 0, 0) [ Tile(false) ]
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 4)
		[
			SNew(SButton)
			.IsFocusable(false)
			.HAlign(HAlign_Center)
			.IsEnabled_Lambda([Self]() { return Self.IsValid() && Self->State == EState::Online; })
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->SendTeleport(); } return FReply::Handled(); })
			[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Teleport"))) ]
		];
}

void UServerLink::ToggleAim() const
{
	if (APawn* Pawn = Hero())
	{
		if (UFunction* Function = Pawn->FindFunction(TEXT("ToggleAim"))) { Pawn->ProcessEvent(Function, nullptr); }
	}
}

bool UServerLink::IsAiming() const
{
	const APawn* Pawn = Hero();
	if (!Pawn) { return false; }
	for (const TCHAR* Name : { TEXT("bIsAiming"), TEXT("IsAiming") })
	{
		if (const FBoolProperty* Flag = CastField<FBoolProperty>(Pawn->GetClass()->FindPropertyByName(Name)))
		{
			return Flag->GetPropertyValue_InContainer(Pawn);
		}
	}
	return false;
}

void UServerLink::SendTeleport()
{
	if (State != EState::Online) { return; }
	GameProtocol::FTeleport Teleport;
	Teleport.MapId = static_cast<uint8>(FMath::Clamp(TeleMap, 1, TeleportMaps));
	Teleport.X = static_cast<uint8>(FMath::Clamp(TeleX, 0, 255));
	Teleport.Y = static_cast<uint8>(FMath::Clamp(TeleY, 0, 255));
	SaveSettings();
	Send(Teleport.Write());
}

void UServerLink::RebuildHeroList()
{
	HeroOptions.Reset();
	for (const FHeroEntry& Entry : Heroes)
	{
		HeroOptions.Add(MakeShared<uint32>(Entry.Id));
	}
	if (HeroCombo)
	{
		HeroCombo->RefreshOptions();
	}
	RebuildClientRoster();
}

void UServerLink::ChooseHero(uint32 Id)
{
	const bool bPlaying = State == EState::Online || State == EState::TryingUdp || State == EState::TryingTcp;
	if (State == EState::LoggingIn || (bPlaying && HeroId == Id))
	{
		return;
	}
	if (State == EState::Online)
	{
		GameProtocol::FLeave Leave;
		Send(Leave.Write()); // the old character leaves before the next one enters
	}
	CloseTransports();
	OtherHeroes::Clear();
	Mobs::Clear();
	HeroFx::Clear();
	TargetMob = TargetHero = 0;
	bAttacking = false;
	PendingPlace.Reset();
	TravelTo.Reset();
	Login(Id); // every entry uses a fresh session key
}

void UServerLink::Login(uint32 Wanted)
{
	const bool bClientLogin = IsClientScreen();
	const FString Username = (bClientLogin ? ClientAccount : UsernameBox)->GetText().ToString().TrimStartAndEnd();
	const FString Password = (bClientLogin ? ClientPassword : PasswordBox)->GetText().ToString();
	if (Username.IsEmpty() || Password.IsEmpty())
	{
		SetStatus(TEXT("Enter your account and password"));
		return;
	}
	if (!bClientLogin)
	{
		GConfig->SetString(ConfigSection, TEXT("Username"), *Username, GGameUserSettingsIni);
		GConfig->SetString(ConfigSection, TEXT("Password"), *Password, GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}

	TSharedRef<FJsonObject> Json = MakeShared<FJsonObject>();
	Json->SetStringField(TEXT("username"), Username);
	Json->SetStringField(TEXT("password"), Password);
	FString Body;
	FJsonSerializer::Serialize(Json, TJsonWriterFactory<>::Create(&Body));

	State = EState::LoggingIn;
	SetStatus(TEXT("Logging in..."));
	const uint32 This = ++Attempt;
	TWeakObjectPtr<UServerLink> Self(this);
	TSharedRef<IHttpRequest> Request = FHttpModule::Get().CreateRequest();
	Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/login")));
	Request->SetVerb(TEXT("POST"));
	Request->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
	Request->SetContentAsString(Body);
	Request->SetTimeout(10.f);
	Request->OnProcessRequestComplete().BindLambda([Self, This, Wanted](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
	{
		if (Self.IsValid() && Self->Attempt == This)
		{
			Self->OnLogin(Response.IsValid() ? Response->GetContentAsString() : FString(), bOk && Response.IsValid() ? Response->GetResponseCode() : 0, Wanted);
		}
	});
	if (!Request->ProcessRequest() && Attempt == This)
	{
		Disconnect(TEXT("Could not start the login request"));
	}
}

void UServerLink::OnLogin(const FString& Body, int32 Code, uint32 Wanted)
{
	if (Code != 200)
	{
		Disconnect(Code == 401 ? TEXT("Wrong username or password")
			: Code == 0 ? *FString::Printf(TEXT("No answer from %s. Is the server running, or the gateway open?"), *ClientEndpoint::Host())
			: *FString::Printf(TEXT("Login failed (%d)"), Code));
		return;
	}
	TSharedPtr<FJsonObject> Json;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Body), Json) || !Json)
	{
		Disconnect(TEXT("Unreadable login answer"));
		return;
	}
	if (Json->GetIntegerField(TEXT("version")) != GameProtocol::Version)
	{
		Disconnect(TEXT("Game protocol differs. Update the client and restart the backend."));
		return;
	}
	SessionKey = FCString::Strtoui64(*Json->GetStringField(TEXT("sessionKey")), nullptr, 10);
	UdpPort = Json->GetIntegerField(TEXT("udpPort"));
	HeroId = 0;
	Heroes.Reset();
	for (const TSharedPtr<FJsonValue>& Value : Json->GetArrayField(TEXT("heroes")))
	{
		const TSharedPtr<FJsonObject> Data = Value->AsObject();
		FHeroEntry& Entry = Heroes.AddDefaulted_GetRef();
		Entry.Id = static_cast<uint32>(Data->GetIntegerField(TEXT("id")));
		Entry.Slot = Data->GetIntegerField(TEXT("slot"));
		Entry.Level = Data->GetIntegerField(TEXT("level"));
		Entry.MapId = Data->GetIntegerField(TEXT("mapId"));
		Entry.Name = Data->GetStringField(TEXT("name"));
		Entry.Class = Data->GetStringField(TEXT("heroClass")).ToLower();
		if (Entry.Id == Wanted)
		{
			HeroId = Entry.Id;
			HeroName = Entry.Name;
		}
	}
	Quests.Reset();
	const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
	if (Json->TryGetArrayField(TEXT("quests"), Lines))
	{
		for (const TSharedPtr<FJsonValue>& Value : *Lines)
		{
			const TSharedPtr<FJsonObject> Data = Value->AsObject();
			FQuest& Quest = Quests.AddDefaulted_GetRef();
			if (Quests.Num() <= UE_ARRAY_COUNT(GameMaps::QuestMap)) { GameMaps::QuestMap[Quests.Num() - 1] = static_cast<uint8>(Data->GetIntegerField(TEXT("mapId"))); }
			Quest.HeroClass = Data->GetStringField(TEXT("heroClass"));
			Quest.Step = Data->GetIntegerField(TEXT("step"));
			Quest.Title = Data->GetStringField(TEXT("title"));
			Quest.Description = Data->GetStringField(TEXT("description"));
			const FString Kind = Data->GetStringField(TEXT("kind"));
			Quest.Kind = Kind;
			Quest.MobId = Data->HasTypedField<EJson::Number>(TEXT("mobId")) ? Data->GetIntegerField(TEXT("mobId")) : 0;
			Quest.Need = Data->GetIntegerField(TEXT("need"));
			Quest.MobName = Data->GetStringField(TEXT("mobName"));
			Quest.Region = Data->GetStringField(TEXT("region"));
			Quest.TargetX = Data->GetIntegerField(TEXT("targetX"));
			Quest.TargetY = Data->GetIntegerField(TEXT("targetY"));
			Quest.MinLevel = Data->GetIntegerField(TEXT("minLevel"));
			const int32 Need = Data->GetIntegerField(TEXT("need"));
			Quest.Reward = (Kind == TEXT("KILL") ? FString::Printf(TEXT("Kill %d.  "), Need) : Kind == TEXT("SKILL") ? FString::Printf(TEXT("Use the skill %d times.  "), Need) : FString())
				+ FString::Printf(TEXT("Reward: %s gold, %s exp"), *Amount(Data->GetIntegerField(TEXT("rewardGold"))), *Amount(Data->GetIntegerField(TEXT("rewardExp"))))
				+ (Data->GetBoolField(TEXT("rewardRareWeapon")) ? TEXT(", a rare weapon") : TEXT(""));
		}
	}
	FMemory::Memzero(GameMaps::TeleportLevel);
	if (Json->TryGetArrayField(TEXT("teleports"), Lines))
	{
		for (const TSharedPtr<FJsonValue>& Value : *Lines)
		{
			const int32 Id = Value->AsObject()->GetIntegerField(TEXT("id"));
			if (Id > 0 && Id < UE_ARRAY_COUNT(GameMaps::TeleportLevel)) { GameMaps::TeleportLevel[Id] = Value->AsObject()->GetIntegerField(TEXT("level")); }
		}
	}
	RebuildHeroList();
	if (HeroId == 0 && bPickFirst && Heroes.Num())
	{
		HeroId = Heroes[0].Id;
		HeroName = Heroes[0].Name;
	}
	bPickFirst = false;
	if (HeroId == 0)
	{
		State = EState::Choosing;
		if (IsClientScreen() && ClientPassword) { ClientPassword->SetText(FText::GetEmpty()); }
		SetStatus(Heroes.Num() ? TEXT("Choose a character") : TEXT("No characters yet. Add one in the admin page"));
		return;
	}
	if (!bClientMode)
	{
		// The debug login comes back to this hero after a restart. The client login always asks.
		GConfig->SetInt(ConfigSection, TEXT("LastHero"), static_cast<int32>(HeroId), GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}
	if (bForceTcp) { StartTcp(); }
	else { StartUdp(); }
}

void UServerLink::StartUdp()
{
	ISocketSubsystem* Sockets = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
	UdpServer = Sockets->CreateInternetAddr();
	bool bValid = false;
	UdpServer->SetIp(*ClientEndpoint::Host(), bValid);
	UdpServer->SetPort(UdpPort);
	Udp = FUdpSocketBuilder(TEXT("AtlantisUdp")).AsNonBlocking().Build();
	if (!Udp || !bValid) // a host name instead of an IP address goes over TCP
	{
		StartTcp();
		return;
	}
	State = EState::TryingUdp;
	StateSince = FPlatformTime::Seconds();
	SetStatus(TEXT("Connecting over UDP..."));
	SendEnter();
}

void UServerLink::StartTcp()
{
	CloseTransports();
	State = EState::TryingTcp;
	StateSince = FPlatformTime::Seconds();
	SetStatus(TEXT("Connecting over TCP..."));

	FModuleManager::LoadModuleChecked<FWebSocketsModule>(TEXT("WebSockets"));
	Tcp = FWebSocketsModule::Get().CreateWebSocket(ClientEndpoint::LocalUrl(TEXT("ws"), TEXT("/game/ws")));
	const uint32 This = Attempt;
	TWeakObjectPtr<UServerLink> Self(this);
	Tcp->OnConnected().AddLambda([Self, This]() { if (Self.IsValid() && Self->Attempt == This) { Self->SendEnter(); } });
	Tcp->OnConnectionError().AddLambda([Self, This](const FString&)
	{
		if (Self.IsValid() && Self->Attempt == This) { Self->Disconnect(TEXT("Could not connect over UDP or TCP")); }
	});
	Tcp->OnRawMessage().AddLambda([Self, This](const void* Data, SIZE_T Size, SIZE_T BytesRemaining)
	{
		if (!Self.IsValid() || Self->Attempt != This) { return; }
		Self->TcpBuffer.Append(static_cast<const uint8*>(Data), static_cast<int32>(Size));
		if (BytesRemaining == 0)
		{
			const TArray<uint8> Message = MoveTemp(Self->TcpBuffer);
			Self->TcpBuffer.Reset();
			Self->Receive(Message.GetData(), Message.Num());
		}
	});
	Tcp->Connect();
}

void UServerLink::CloseTransports()
{
	if (Udp)
	{
		Udp->Close();
		ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(Udp);
		Udp = nullptr;
	}
	if (Tcp)
	{
		Tcp->OnConnected().Clear();
		Tcp->OnConnectionError().Clear();
		Tcp->OnRawMessage().Clear();
		Tcp->Close();
		Tcp.Reset();
	}
	TcpBuffer.Reset();
}

void UServerLink::Disconnect(const FString& Why)
{
	CloseDialogue();
	if (State == EState::Online)
	{
		GameProtocol::FLeave Leave;
		Send(Leave.Write());
	}
	++Attempt;
	bPickFirst = false;
	bClientEntering = false;
	RequestedMap = 0;
	ActiveMapId = 0;
	CloseTransports();
	OtherHeroes::Clear();
	Mobs::Clear();
	HeroFx::Clear();
	TargetMob = TargetHero = 0;
	bAttacking = false;
	if (Hud) { Hud->Hide(); }
	SkillMenu::Stop();
	BossBook::Close();
	Leaderboard::Close();
	ArenaMenu::Stop();
	MobSpells::Clear();
	State = EState::Offline;
	PendingPlace.Reset();
	TravelTo.Reset();
	Heroes.Reset();
	RebuildHeroList();
	SetStatus(Why);
}

void UServerLink::AutoLogin()
{
	bAutoTried = true;
	// Only with an account saved by an earlier Connect. With the server down the status says so and the
	// game stays on the map it started on.
	if (!UsernameBox || !PasswordBox || UsernameBox->GetText().IsEmpty() || PasswordBox->GetText().IsEmpty())
	{
		return;
	}
	bPickFirst = true;          // used when the saved hero is not on this account any more
	int32 LastHero = 0;
	GConfig->GetInt(ConfigSection, TEXT("LastHero"), LastHero, GGameUserSettingsIni);
	Login(static_cast<uint32>(LastHero));
}

void UServerLink::Logout()
{
	Disconnect(TEXT("Logged out"));
	bAutoTried = true;
	GConfig->RemoveKey(ConfigSection, TEXT("Username"), GGameUserSettingsIni);
	GConfig->RemoveKey(ConfigSection, TEXT("Password"), GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
	if (UsernameBox) { UsernameBox->SetText(FText::GetEmpty()); }
	if (PasswordBox) { PasswordBox->SetText(FText::GetEmpty()); }
	if (World() && LevelName() != TopMap)
	{
		UGameplayStatics::OpenLevel(World(), FName(TopMapPath));
	}
}

void UServerLink::SendEnter()
{
	GameProtocol::FEnter Enter;
	Enter.Version = GameProtocol::Version;
	Enter.SessionKey = SessionKey;
	Enter.HeroId = HeroId;
	LastEnter = FPlatformTime::Seconds();
	Send(Enter.Write());
}

void UServerLink::Send(const TArray<uint8>& Message)
{
	if (Udp)
	{
		TArray<uint8> Packet;
		GameProtocol::Put<uint64>(Packet, SessionKey);
		Packet.Append(Message);
		int32 Sent = 0;
		Udp->SendTo(Packet.GetData(), Packet.Num(), Sent, *UdpServer);
	}
	else if (Tcp && Tcp->IsConnected())
	{
		Tcp->Send(Message.GetData(), Message.Num(), true);
	}
}

/** The ground in the middle of a server tile. */
static FVector OnGround(const APawn& Own, uint8 X, uint8 Y)
{
	FVector At((X - TileOffset) * 100.0, (Y - TileOffset) * 100.0, Own.GetActorLocation().Z);
	FHitResult Ground;
	FCollisionQueryParams Params;
	Params.AddIgnoredActor(&Own);
	if (Own.GetWorld()->LineTraceSingleByChannel(Ground, At + FVector(0, 0, 3000), At - FVector(0, 0, 3000), ECC_Visibility, Params))
	{
		At.Z = Ground.ImpactPoint.Z;
	}
	return At;
}

void UServerLink::Receive(const uint8* Data, int32 Length)
{
	if (Length < 1 || State == EState::Offline)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	GameProtocol::FWelcome Welcome;
	GameProtocol::FState Server;
	GameProtocol::FRejected Rejected;
	GameProtocol::FActor Actor;
	if (Welcome.Read(Data, Length))
	{
		const GameMaps::FDestination* Map = GameMaps::Find(Welcome.MapId);
		if (!Map || Welcome.HeroId != HeroId) { return; }
		CloseDialogue();
		if (RequestedMap == Welcome.MapId) { RequestedMap = 0; }
		if (ActiveMapId != Welcome.MapId)
		{
			OtherHeroes::Clear();
			Mobs::Clear();
			HeroFx::Clear();
		}
		if (bAuto && State == EState::Online && ActiveMapId == Welcome.MapId) { ++AutoDeaths; }   // put back at the spawn: it died
		ActiveMapId = Welcome.MapId;
		OtherHeroes::Remove(Welcome.HeroId); // it is the player now
		TargetMob = TargetHero = 0;           // a new place (or a death): nothing is focused
		bAttacking = false;
		LastHeard = Now;
		State = EState::Online;
		HeroClass = Welcome.HeroClass;
		MobSpots::CurrentMap = Welcome.MapId;
		MobSpots::All.Reset();                // the server tells them again now; the list outlives Play, so old places would stay
		const FIntPoint Tile(Welcome.X - TileOffset, Welcome.Y - TileOffset);
		PendingPlace = Tile;
		SentGoal = Tile;
		bMoveUnacked = false;
		MobSpells::Clear();                   // the server tells the ones that go on
		if (Hud)
		{
			Hud->SetHero(HeroName, HeroClassName(Welcome.HeroClass));
			Hud->Attach();
			ArenaMenu::Start([Self = TWeakObjectPtr<UServerLink>(this)](uint8 What)
			{
				GameProtocol::FArenaAsk Ask;
				Ask.Action = What;
				if (Self.IsValid()) { Self->Send(Ask.Write()); }
			});
			ArenaMenu::Attach();
			Leaderboard::SetHero(HeroId);
			SkillMenu::Start(HeroClass, [Self = TWeakObjectPtr<UServerLink>(this)](SkillMenu::EAsk What, uint8 Skill)
			{
				if (!Self.IsValid()) { return; }
				GameProtocol::FSkillRequest Ask;
				Ask.Action = static_cast<uint8>(What);
				Ask.Skill = Skill;
				Self->Send(Ask.Write());
			});
			for (double& Ready : SkillReadyAt) { Ready = 0; }
			Send(GameProtocol::FStatsRequest().Write());     // for the points badge, and to see a level go up
			QuestStatus = 3;
			QuestTotal = 0;
			Hud->SetQuest(FText());
			AskQuest(0);
		}
		SetStatus(FString::Printf(TEXT("%s in %s, over %s"), *HeroName, *MapName(Welcome.MapId), Udp ? TEXT("UDP") : TEXT("TCP")));
		const FString Level = Map->Level;
		if (TravelTo.IsEmpty() && LevelName() != Level)
		{
			TravelTo = Level;
			UGameplayStatics::OpenLevel(World(), FName(Map->Package));
		}
	}
	else if (Server.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		ServerGait = Server.Gait;
		if (bMoveUnacked && Server.AckSeq == Seq) { bMoveUnacked = false; }

		int32 X = 0, Y = 0;
		if (!PendingPlace && !bMoveUnacked && ReadTile(TEXT("TileX"), X) && ReadTile(TEXT("TileY"), Y))
		{
			const FIntPoint Truth(Server.X - TileOffset, Server.Y - TileOffset);
			const int32 Off = FMath::Max(FMath::Abs(Truth.X - X), FMath::Abs(Truth.Y - Y));
			const bool bServerStopped = Server.X == Server.GoalX && Server.Y == Server.GoalY;
			if (Off > 4 || (Off > 1 && bServerStopped && !IsStepping() && Now - IdleSince > 0.5))
			{
				UE_LOG(LogTemp, Warning, TEXT("ServerLink: put back from %d,%d to %d,%d (server goal %d,%d, off %d)"),
					X, Y, Truth.X, Truth.Y, Server.GoalX - TileOffset, Server.GoalY - TileOffset, Off);
				PendingPlace = Truth; // the server is right
				// Forget the old order, so once placed the hero tells the server to stop there too.
				// Without this the server walks on and pulls the hero after it again and again.
				SentGoal = FIntPoint(MAX_int32, MAX_int32);
			}
		}
	}
	else if (GameProtocol::FVitals Vitals; Vitals.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (Hud) { Hud->SetVitals(Vitals.Hp, Vitals.MaxHp, Vitals.Mana, Vitals.MaxMana); }
		if (Hud) { Hud->SetStats(Vitals.DmgMin, Vitals.DmgMax, Vitals.Armor); Hud->SetGold(Vitals.Gold); }
		if (Gear != Vitals.Gear || Rare != Vitals.Rare)
		{
			Gear = Vitals.Gear;
			Rare = Vitals.Rare;
			ApplyGear();
		}
		if (!Fight) { Fight = MakeShared<CombatOverlay::FState>(); }
		Fight->HeroHp = Vitals.Hp;
		Fight->HeroMaxHp = Vitals.MaxHp;
		AttackReach = Vitals.AttackRange;
		AttackSpeed = Vitals.AttackSpeed;
		HeroPace::Set(Hero(), AttackSpeed);
	}
	else if (GameProtocol::FMobSpot Spot; Spot.Read(Data, Length))
	{
		MobSpots::Add({ Spot.MapId, FIntPoint(Spot.X - TileOffset, Spot.Y - TileOffset), Spot.Tier, Spot.MinLevel, Spot.MaxLevel });
	}
	else if (GameProtocol::FInventoryItem Entry; Entry.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (Hud)
		{
			FPlayerHud::FItem Item;
			Item.InstanceId = Entry.InstanceId; Item.Id = Entry.ItemId; Item.X = Entry.X; Item.Y = Entry.Y; Item.Quantity = Entry.Quantity; Item.bEquipped = Entry.Equipped != 0; Item.bSecondHand = Entry.Equipped == 2; Item.bRare = Entry.Rare != 0; Item.Plus = Entry.Plus; Item.Fails = Entry.Fails;
			Hud->AddItem(Entry.Index, Entry.Count, Item);
		}
	}
	else if (GameProtocol::FUpgradeResult Upgraded; Upgraded.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (Hud) { Hud->SetUpgradeResult(Upgraded.InstanceId, Upgraded.Result, Upgraded.Plus, Upgraded.Fails); }
	}
	else if (GameProtocol::FVaultItem Vault; Vault.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		ReceiveVault(Vault);
	}
	else if (Actor.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		// Not while the hero's level is still loading: they would be put into the old one.
		APawn* Own = Hero();
		if (Own && TravelTo.IsEmpty() && !PendingPlace && Actor.HeroId != HeroId)
		{
			OtherHeroes::Seen(*Own, Actor.HeroId, Actor.Seq, Actor.HeroClass,
				FIntPoint(Actor.X - TileOffset, Actor.Y - TileOffset),
				FIntPoint(Actor.GoalX - TileOffset, Actor.GoalY - TileOffset), Actor.Gait, Actor.Gear, Actor.Rare);
		}
	}
	else if (GameProtocol::FProgress Progress; Progress.Read(Data, Length) && State == EState::Online)
	{
		GameMaps::HeroLevel = Progress.Level;
		LastHeard = Now;
		if (Hud)
		{
			const bool bLevelUp = Progress.Gained > 0 && Hud->Level() > 0 && Progress.Level > Hud->Level();
			Hud->SetProgress({ Progress.Level, Progress.Exp, Progress.ExpNext, { Progress.Strength, Progress.Agility, Progress.Energy }, Progress.Points,
				{ Progress.DoubleChance, Progress.TrueStrike, Progress.Fatal } });
			if (APawn* Own = Hero(); Own && Progress.Gained > 0)
			{
				Gains::Add(Gains::Exp, Progress.Gained);
				if (bLevelUp) { HeroFx::Note(*Own, FString::Printf(TEXT("LEVEL UP! %d"), Progress.Level), FLinearColor(0.4f, 1.f, 0.4f), 45.f); }
			}
		}
	}
	else if (GameProtocol::FQuest Quest; Quest.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		QuestStep = Quest.Step;
		QuestTotal = Quest.Total;
		QuestStatus = Quest.Status;
		QuestProgress = Quest.Progress;
		QuestNeed = Quest.Need;
	}
	else if (GameProtocol::FItemDrop Loot; Loot.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		APawn* Own = Hero();
		if (Own && Hud && Hud->IsStone(Loot.ItemId) && TravelTo.IsEmpty() && !PendingPlace)
		{
			const FVector At = OnGround(*Own, Loot.X, Loot.Y);
			HeroFx::DropStone(*Own, At, Loot.ItemId == 992, TEXT("Found: ") + Hud->ItemName(Loot.ItemId).ToString());
		}
		else if (Own && Hud)
		{
			HeroFx::Note(*Own, FString::Printf(TEXT("%s%s"), Loot.Rare ? TEXT("RARE DROP: ") : TEXT("Found: "), *Hud->ItemName(Loot.ItemId).ToString()),
				Loot.Rare ? FLinearColor(0.3f, 0.6f, 1.f) : FLinearColor::White, 90.f);
		}
	}
	else if (GameProtocol::FGoldDrop Drop; Drop.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		APawn* Own = Hero();
		if (Own && TravelTo.IsEmpty() && !PendingPlace)
		{
			const FVector At = OnGround(*Own, Drop.X, Drop.Y);
			HeroFx::DropGold(*Own, At, Drop.Amount, Drop.PickMs / 1000.f);
			Gains::Add(Gains::Gold, Drop.Amount, Drop.PickMs / 1000.0 + HeroFx::GoldFlySeconds);      // shown at the bag when the coins are with the hero
		}
	}
	else if (GameProtocol::FSkillCast Cast; Cast.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		APawn* Own = Hero();
		APawn* Thrower = Cast.CasterId == HeroId ? Own : OtherHeroes::Find(Cast.CasterId);
		if (Own && TravelTo.IsEmpty() && !PendingPlace)
		{
			const FVector At = OnGround(*Own, Cast.X, Cast.Y);
			const float Radius = Cast.Radius;          // hundredths of a tile are centimetres
			const FVector From = Thrower ? Thrower->GetActorLocation() + FVector(0, 0, 40) : At + FVector(0, 0, 100);
			bool bFirst = true;
			if (Thrower && Cast.Skill == 4)            // one message for each leg of the weapon's way
			{
				UHeroGear::ThrowWeapon(*Thrower, At + FVector(0, 0, 70), Cast.FlightMs / 1000.f, bFirst);
			}
			if (Thrower && bFirst && Cast.Skill != 4)  // the bounce follows a normal hit, which has its own cut
			{
				HeroFx::Shoot(*Thrower, At, false);      // a lunge
				UHeroGear::SpellClip(*Thrower, Cast.Skill);
			}
			if (Cast.Skill == 4)
			{
				// drawn by the weapon itself
			}
			else if (Cast.Skill == 0)
			{
				HeroFx::Throw(From, At, Cast.FlightMs / 1000.f, Radius);
			}
			else
			{
				HeroFx::Area(Cast.Skill, From, At, Radius);
			}
		}
	}
	else if (GameProtocol::FMobActor Mob; Mob.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		APawn* Own = Hero();
		if (Own && TravelTo.IsEmpty() && !PendingPlace)
		{
			Mobs::Seen(*Own, Mob.MobId, Mob.MobType, FIntPoint(Mob.X - TileOffset, Mob.Y - TileOffset),
				FIntPoint(Mob.GoalX - TileOffset, Mob.GoalY - TileOffset), Mob.HpPercent, Mob.State);
			if (Mob.State == 2 && Mob.MobId == TargetMob)
			{
				const bool bGoOn = bAttacking;
				TargetMob = 0;
				bAttacking = false;
				if (bGoOn && (bAuto || AutoFight::IsOn())) { AttackNext(*Own); }
				else if (bGoOn) { SendAttack(0); }      // manual: only the monster the player chose
			}
		}
	}
	else if (GameProtocol::FHeroSkills Skills; Skills.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		SkillMenu::SetState(Skills.Level, Skills.Points, { Skills.Branch1, Skills.Branch2, Skills.Branch3 }, Skills.Result);
	}
	else if (GameProtocol::FMobCast Spell; Spell.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (APawn* Own = Hero(); Own && TravelTo.IsEmpty() && !PendingPlace)
		{
			const FVector At = OnGround(*Own, Spell.X, Spell.Y);
			const double Born = FPlatformTime::Seconds();
			MobSpells::Begin({ Spell.MobId, Spell.Shape, OnGround(*Own, Spell.FromX, Spell.FromY), At, Spell.Size * 10.f,
				Spell.Shape == 3 ? Spell.Width * 10.f : float(Spell.Width), Spell.Effect, Born, Born + Spell.WarnMs / 1000.0 });
			Mobs::Cast(Spell.MobId, At, Spell.WarnMs / 1000.f);
		}
	}
	else if (GameProtocol::FArenaState Arena; Arena.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		const FString Call = ArenaMenu::Told(Arena);
		if (APawn* Own = Hero(); Own && !Call.IsEmpty() && TravelTo.IsEmpty()) { HeroFx::Note(*Own, Call, FLinearColor(0.5f, 0.9f, 1.f), 110.f); }
	}
	else if (GameProtocol::FDebuff Left; Left.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		const bool bNew = MobSpells::SetDebuff(Left.Effect, Left.Spell, Left.Value, Left.Ms);
		if (APawn* Own = Hero(); Own && bNew) { HeroFx::Note(*Own, MobSpells::Name(Left.Effect), MobSpells::Color(Left.Effect), 60.f); }
	}
	else if (GameProtocol::FSkillCooldown Cooldown; Cooldown.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (Cooldown.Skill < UE_ARRAY_COUNT(SkillReadyAt))
		{
			SkillCooldown[Cooldown.Skill] = Cooldown.Ms / 1000.f;
			SkillReadyAt[Cooldown.Skill] = FPlatformTime::Seconds() + SkillCooldown[Cooldown.Skill];
		}
	}
	else if (GameProtocol::FDamage Hit; Hit.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		float Lands = 0;       // seconds until a shot that takes time reaches the monster
		if (FVector At, Muzzle; !(Hit.Flags & (6 | 8 | 16 | 128)) && Mobs::LocationOf(Hit.TargetId, At))
		{
			APawn* Shooter = Hit.AttackerId == HeroId ? Hero() : OtherHeroes::Find(Hit.AttackerId);
			if (Shooter && UHeroGear::Swordsman(*Shooter))
			{
				HeroFx::Shoot(*Shooter, At, false);          // only turns him to the monster
				Lands = UHeroGear::Slash(*Shooter, At);
			}
			else if (Shooter && UHeroGear::WaterMuzzle(*Shooter, At, Muzzle))
			{
				HeroFx::Shoot(*Shooter, At, true, false, false);
				UHeroGear::WaterMuzzle(*Shooter, At, Muzzle);     // again, now that it has turned to the target
				Lands = ShotFx::Water(*Shooter, Muzzle, At, (Hit.Flags & 1) != 0);
			}
			else if (float Release; Shooter && UHeroGear::DrawSling(*Shooter, Muzzle, Release))
			{
				HeroFx::Shoot(*Shooter, At, true, false, false);     // turns the hero; the pouch point turns with it
				Muzzle = Shooter->GetActorLocation() + Shooter->GetActorRotation().RotateVector(FVector(45, 20, 30));
				Lands = ShotFx::Stone(*Shooter, Muzzle, At, (Hit.Flags & 1) != 0, Release);
			}
		}
		// the Medic's drone shoots on its own: from the drone, and she does not move for it
		if (FVector At, From; (Hit.Flags & 128) && Mobs::LocationOf(Hit.TargetId, At))
		{
			APawn* Owner = Hit.AttackerId == HeroId ? Hero() : OtherHeroes::Find(Hit.AttackerId);
			if (Owner && UHeroGear::DroneShot(*Owner, At, From))
			{
				Lands = ShotFx::Zap(*Owner, From, At, (Hit.Flags & 1) != 0);
			}
		}
		// the Medic's beam: from her relic to the monster, at once
		if (FVector At, From; !(Hit.Flags & (2 | 4 | 8 | 16 | 128)) && !Mobs::IsFriend(Hit.AttackerId) && Mobs::LocationOf(Hit.TargetId, At))
		{
			APawn* Shooter = Hit.AttackerId == HeroId ? Hero() : OtherHeroes::Find(Hit.AttackerId);
			if (Shooter && UHeroGear::BeamMuzzle(*Shooter, At, From))
			{
				HeroFx::Shoot(*Shooter, At, true, false, false);
				UHeroGear::BeamMuzzle(*Shooter, At, From);       // again, now that she has turned to the target
				const float Release = UHeroGear::CastSpell(*Shooter);
				ShotFx::Beam(*Shooter, From, At, Release);
				Lands = Release + 0.01f;                          // drawn: no other shot, the number waits for the beam
			}
		}
		// its jump from the monster to a friend it heals
		if (FVector From; (Hit.Flags & 16) && Hit.AttackerId >= 0x80000000u && Mobs::LocationOf(Hit.AttackerId, From))
		{
			FVector At;
			const APawn* Friend = !(Hit.Flags & 2) ? nullptr : Hit.TargetId == HeroId ? Hero() : OtherHeroes::Find(Hit.TargetId);
			if (APawn* Own = Hero(); Own && (Friend || Mobs::LocationOf(Hit.TargetId, At)))
			{
				ShotFx::Beam(*Own, From, Friend ? Friend->GetActorLocation() : At);
			}
		}
		// a monster's hit on a hero or a minion: every kind has its own look, and the number waits for it
		if (Hit.AttackerId >= 0x80000000u && !Mobs::IsFriend(Hit.AttackerId) && !(Hit.Flags & 16))
		{
			FVector At;
			const APawn* Struck = !(Hit.Flags & 2) ? nullptr : Hit.TargetId == HeroId ? Hero() : OtherHeroes::Find(Hit.TargetId);
			if (Struck) { At = Struck->GetActorLocation(); }
			if (APawn* Own = Hero(); Own && (Struck || (!(Hit.Flags & 2) && Mobs::LocationOf(Hit.TargetId, At))))
			{
				Lands = Mobs::Strike(*Own, Hit.AttackerId, At, (Hit.Flags & 1) != 0);
			}
		}
		// the Skeleton Archer's arrow
		if (FVector From, At; !(Hit.Flags & (2 | 16)) && Mobs::IsFriend(Hit.AttackerId)
			&& Mobs::LocationOf(Hit.AttackerId, From) && Mobs::LocationOf(Hit.TargetId, At))
		{
			HeroFx::Bolt(From, At);
		}
		Mobs::Damage(Hero(), HeroId, Hit.AttackerId, Hit.TargetId, Hit.Amount, Hit.Flags, Hit.HpPercent, Hit.Kind, Lands);
		// a boss's water jet
		if (FVector From; (Hit.Flags & 64) && Mobs::LocationOf(Hit.AttackerId, From))
		{
			if (const APawn* Struck = Hit.TargetId == HeroId ? Hero() : OtherHeroes::Find(Hit.TargetId))
			{
				HeroFx::Area(4, From, Struck->GetActorLocation() - FVector(0, 0, 80), 200.f);
			}
		}
		// a hero's hit (not a monster's): show the shot
		if (FVector At; Lands <= 0 && !(Hit.Flags & (6 | 128)) && Mobs::LocationOf(Hit.TargetId, At))
		{
			if (APawn* Shooter = Hit.AttackerId == HeroId ? Hero() : OtherHeroes::Find(Hit.AttackerId))
			{
				const bool bRevolver = (Hit.Flags & 8) != 0;
				HeroFx::Shoot(*Shooter, At, bRevolver || FVector::Dist2D(Shooter->GetActorLocation(), At) > 220.0, bRevolver);
				if (bRevolver)
				{
					UHeroGear::Draw(*Shooter, At);
				}
			}
		}
	}
	else if (Rejected.Read(Data, Length))
	{
		Disconnect(Rejected.Reason == GameProtocol::WrongVersion ? TEXT("Please update: message version differs")
			: Rejected.Reason == GameProtocol::LoggedInElsewhere ? TEXT("This account logged in somewhere else")
			: Rejected.Reason == GameProtocol::RemovedByAdmin ? TEXT("Removed by the admin")
			: TEXT("The server refused the session. Connect again"));
	}
}

namespace
{
	/** Ctrl is held: the note on screen and where the cursor was in the last frame. */
	TSharedPtr<SWidget> CameraNote;
	FVector2D CameraCursor;

	/**
	 * While Ctrl is held the wheel zooms and moving the mouse tilts (up, down) and turns (left, right) the camera. True once, when Ctrl is let go,
	 * so that the new view is saved.
	 */
	bool AdjustCamera(const APlayerController* Controller, float& Zoom, float& Yaw, float& Tilt, bool& bChanged)
	{
		bChanged = false;
		const bool bHeld = Controller && FSlateApplication::IsInitialized() && GEngine && GEngine->GameViewport
			&& (Controller->IsInputKeyDown(EKeys::LeftControl) || Controller->IsInputKeyDown(EKeys::RightControl));
		if (!bHeld)
		{
			if (!CameraNote)
			{
				return false;
			}
			if (GEngine && GEngine->GameViewport)
			{
				GEngine->GameViewport->RemoveViewportWidgetContent(CameraNote.ToSharedRef());
			}
			CameraNote.Reset();
			return true;
		}
		const FVector2D Cursor = FSlateApplication::Get().GetCursorPos();
		if (!CameraNote)
		{
			CameraCursor = Cursor;
			CameraNote = SNew(SBox).Visibility(EVisibility::HitTestInvisible).HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0.f, 90.f, 0.f, 0.f)
				[
					SNew(STextBlock).Text(FText::FromString(TEXT("Adjusting camera"))).Font(FCoreStyle::GetDefaultFontStyle("Bold", 18))
						.ShadowOffset(FVector2D(2.f, 2.f)).ShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.9f))
				];
			GEngine->GameViewport->AddViewportWidgetContent(CameraNote.ToSharedRef(), 20);
		}
		const float OldZoom = Zoom, OldYaw = Yaw, OldTilt = Tilt;
		// the same limits as the sliders in the debug menu
		if (Controller->WasInputKeyJustPressed(EKeys::MouseScrollUp)) { Zoom = FMath::Min(Zoom * 1.1f, 400.f); }
		if (Controller->WasInputKeyJustPressed(EKeys::MouseScrollDown)) { Zoom = FMath::Max(Zoom / 1.1f, 85.f); }
		Tilt = FMath::Clamp(Tilt + static_cast<float>(Cursor.Y - CameraCursor.Y) * 0.2f, 15.f, 85.f);
		Yaw = FRotator::NormalizeAxis(Yaw + static_cast<float>(Cursor.X - CameraCursor.X) * 0.25f);
		CameraCursor = Cursor;
		bChanged = Zoom != OldZoom || Yaw != OldYaw || Tilt != OldTilt;
		return false;
	}
}

void UServerLink::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	KeepPanelOnScreen();
	TickClientScreen();
	if (Quality && (Hero() != QualityPawn.Get() || OtherHeroes::Revision() != QualityOthers)) { RefreshQuality(); }
	if (!bClientMode && !bAutoTried && Panel && PanelWorld.IsValid() && State == EState::Offline)
	{
		AutoLogin();
	}
	OtherHeroes::Tick();
	Mobs::Tick(DeltaTime);
	HeroFx::Tick();
	KeepOverlayOnScreen();
	TickCity(Now);
	TickAuto(Now);
	TickFight(Now);
	FightInput(Now);
	bool bCameraMoved = false;
	const UWorld* Playing = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (AdjustCamera(Playing ? Playing->GetFirstPlayerController() : nullptr, Zoom, Yaw, Tilt, bCameraMoved))
	{
		SaveSettings();
	}
	if (bCameraMoved)
	{
		ApplyCamera();
	}
	if (APawn* Pawn = Hero())
	{
		if (Pawn != CameraPawn.Get()) { ApplyCamera(); } // a new level has a new hero with the default camera
		ApplySpeed();
	}
	if (!TravelTo.IsEmpty())
	{
		LastHeard = Now; // loading a level can stall the game; that is not a lost connection
		const APawn* Pawn = Hero();
		if (LevelName() == TravelTo && Pawn && Pawn->HasActorBegunPlay())
		{
			TravelTo.Reset();
			bClientEntering = false;
			IdleSince = Now;
		}
	}

	if (Udp)
	{
		uint8 Buffer[128];
		int32 Read = 0;
		TSharedRef<FInternetAddr> From = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->CreateInternetAddr();
		// Receive() may close the socket (rejected), so it is checked every round.
		while (Udp && Udp->RecvFrom(Buffer, sizeof(Buffer), Read, *From) && Read > 0)
		{
			Receive(Buffer, Read);
		}
	}

	switch (State)
	{
	case EState::TryingUdp:
		if (Now - StateSince > UdpPatience) { StartTcp(); }
		else if (Now - LastEnter > 0.5) { SendEnter(); }
		break;
	case EState::TryingTcp:
		if (Now - StateSince > 6.0) { Disconnect(TEXT("Could not connect over UDP or TCP")); }
		break;
	case EState::Online:
		if (Now - LastHeard > LostAfter)
		{
			// Same session: the server keeps the hero for a while.
			if (Udp) { StartTcp(); }
			else { Disconnect(TEXT("Connection lost")); }
			break;
		}
		if (Now - LastPing > 1.0)
		{
			LastPing = Now;
			GameProtocol::FPing Ping;
			Send(Ping.Write());
			if (Hud && Hud->Level() == 0) { Send(GameProtocol::FStatsRequest().Write()); }
		}
		if (Udp && bMoveUnacked && Now - LastMoveSent > 0.2)
		{
			LastMoveSent = Now;
			Send(LastMove);
		}
		if (Hud && Hud->NeedsInventory() && Now - LastInventoryAsk > 1.0) // UDP can lose a message
		{
			LastInventoryAsk = Now;
			Send(GameProtocol::FInventoryRequest().Write());
		}
		if (RequestedMap != 0 && Now - MapRequestedAt > 4.0) { RequestedMap = 0; }
		if (RequestedMap != 0 && Now - MapLastSent > 0.6) { SendMapTravel(); }
		if (TravelTo.IsEmpty() && RequestedMap == 0) { Follow(Now); }
		break;
	default:
		break;
	}
}

void UServerLink::Follow(double Now)
{
	int32 X, Y, GoalX, GoalY;
	if (!ReadTile(TEXT("TileX"), X) || !ReadTile(TEXT("TileY"), Y) || !ReadTile(TEXT("GoalX"), GoalX) || !ReadTile(TEXT("GoalY"), GoalY))
	{
		SetStatus(TEXT("Online, but the hero has no TileX/GoalX variables"));
		return;
	}
	// The map has tiles -128..127 (server 0..255). A hero outside it cannot be described to the server: it is
	// put on the nearest tile inside, once it stands still. (The server's tile is the truth, never the client's.)
	const FIntPoint Inside(FMath::Clamp(X, -TileOffset, 255 - TileOffset), FMath::Clamp(Y, -TileOffset, 255 - TileOffset));
	if (!PendingPlace && FIntPoint(X, Y) != Inside)
	{
		UE_LOG(LogTemp, Warning, TEXT("ServerLink: hero at %d,%d is outside the map, put on %d,%d"), X, Y, Inside.X, Inside.Y);
		PendingPlace = Inside;
		SentGoal = FIntPoint(MAX_int32, MAX_int32);
	}

	// A goal outside would be squeezed to the edge on the wire, so the two sides would disagree about
	// where the hero is going. Never aim past the edge.
	const int32 ClampedX = FMath::Clamp(GoalX, -TileOffset, 255 - TileOffset);
	const int32 ClampedY = FMath::Clamp(GoalY, -TileOffset, 255 - TileOffset);
	if (ClampedX != GoalX || ClampedY != GoalY)
	{
		GoalX = ClampedX;
		GoalY = ClampedY;
		WriteTile(TEXT("GoalX"), GoalX);
		WriteTile(TEXT("GoalY"), GoalY);
	}

	const bool bStepping = IsStepping();
	if (bStepping) { IdleSince = Now; }

	if (PendingPlace)
	{
		// Never in the middle of a step: ask the hero to stop at the next tile first.
		if (bStepping)
		{
			// Stop at the tile it is walking TO. TileX/TileY is the tile it is leaving: ordering that one
			// sends the hero back at the end of the step, and again and again (the "move loop").
			int32 NextX = X, NextY = Y;
			ReadTile(TEXT("NextX"), NextX);
			ReadTile(TEXT("NextY"), NextY);
			WriteTile(TEXT("GoalX"), NextX);
			WriteTile(TEXT("GoalY"), NextY);
		}
		else
		{
			const TCHAR* Classes[] = { TEXT("SetHeroRifle"), TEXT("SetHeroMage"), TEXT("SetHeroWarrior"), TEXT("SetHeroMedic") };
			APawn* Pawn = Hero();
			UFunction* Event = Pawn && HeroClass < UE_ARRAY_COUNT(Classes) ? Pawn->FindFunction(FName(Classes[HeroClass])) : nullptr;
			if (Event && Event->NumParms == 0) { Pawn->ProcessEvent(Event, nullptr); }
			if (Pawn) { UHeroGear::Dress(*Pawn, HeroClass, Gear, Rare); }
			if (Hud) { Hud->SetLook(HeroClass, Gear, Rare); }
			RefreshQuality();
			PlaceHero(PendingPlace->X, PendingPlace->Y);
			PendingPlace.Reset();
		}
		return;
	}

	if (MobSpells::Held())
	{
		// The server lets it stand: no orders, and none left for afterwards but the step it is in. (The tile it walks TO: see above.)
		int32 StayX = X, StayY = Y;
		if (bStepping && ReadTile(TEXT("NextX"), StayX) && ReadTile(TEXT("NextY"), StayY)) {}
		WriteTile(TEXT("GoalX"), StayX);
		WriteTile(TEXT("GoalY"), StayY);
		IdleSince = Now;
		return;
	}

	// At most 10 orders a second, whatever the hero's state does: a flickering goal must never flood the server.
	if (Now - LastMoveSent < 0.1)
	{
		return;
	}
	if (FIntPoint(GoalX, GoalY) != SentGoal || (Gait != SentGait && FIntPoint(X, Y) != FIntPoint(GoalX, GoalY)))
	{
		SendMove(X, Y, GoalX, GoalY); // a new order, or the same one at another speed
	}
	else if (!bStepping && Now - IdleSince > 0.3 && FIntPoint(X, Y) != SentGoal)
	{
		SendMove(X, Y, X, Y); // stopped short, for example at a wall
	}
}

void UServerLink::SendMove(int32 FromX, int32 FromY, int32 GoalX, int32 GoalY)
{
	auto Wire = [](int32 Tile) { return static_cast<uint8>(FMath::Clamp(Tile + TileOffset, 0, 255)); };
	GameProtocol::FMove Move;
	Move.Seq = ++Seq;
	Move.FromX = Wire(FromX);
	Move.FromY = Wire(FromY);
	Move.GoalX = Wire(GoalX);
	Move.GoalY = Wire(GoalY);
	Move.Gait = Gait;
	UE_LOG(LogTemp, Log, TEXT("ServerLink: move %d,%d -> %d,%d"), FromX, FromY, GoalX, GoalY);
	LastMove = Move.Write();
	LastMoveSent = FPlatformTime::Seconds();
	bMoveUnacked = true;
	SentGoal = FIntPoint(GoalX, GoalY);
	SentGait = Gait;
	Send(LastMove);
}

void UServerLink::PlaceHero(int32 TileX, int32 TileY)
{
	APawn* Pawn = Hero();
	if (!Pawn) { return; }
	WriteTile(TEXT("TileX"), TileX);
	WriteTile(TEXT("TileY"), TileY);
	WriteTile(TEXT("GoalX"), TileX);
	WriteTile(TEXT("GoalY"), TileY);

	// Height is never sent: each side reads it from its own ground.
	FVector Location(TileX * 100.0, TileY * 100.0, Pawn->GetActorLocation().Z);
	const ACharacter* Character = Cast<ACharacter>(Pawn);
	const float HalfHeight = Character ? Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 0.f;
	FHitResult Hit;
	FCollisionQueryParams Params;
	Params.AddIgnoredActor(Pawn);
	if (World()->LineTraceSingleByChannel(Hit, Location + FVector(0, 0, 3000), Location - FVector(0, 0, 3000), ECC_Visibility, Params))
	{
		Location.Z = Hit.ImpactPoint.Z + HalfHeight;
	}
	Pawn->SetActorLocation(Location, false, nullptr, ETeleportType::TeleportPhysics);
}

UWorld* UServerLink::World() const
{
	return GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
}

FString UServerLink::LevelName() const
{
	return World() ? UGameplayStatics::GetCurrentLevelName(World(), true) : FString();
}

APawn* UServerLink::Hero() const
{
	const APlayerController* Controller = World() ? World()->GetFirstPlayerController() : nullptr;
	return Controller ? Controller->GetPawn() : nullptr;
}

bool UServerLink::ReadTile(const TCHAR* Name, int32& Out) const
{
	const APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (!Property) { return false; }
	const void* Address = Property->ContainerPtrToValuePtr<void>(Pawn);
	Out = Property->IsInteger() ? static_cast<int32>(Property->GetSignedIntPropertyValue(Address))
		: FMath::RoundToInt32(Property->GetFloatingPointPropertyValue(Address));
	return true;
}

bool UServerLink::ReadNumber(const TCHAR* Name, double& Out) const
{
	const APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (!Property) { return false; }
	const void* Address = Property->ContainerPtrToValuePtr<void>(Pawn);
	Out = Property->IsInteger() ? static_cast<double>(Property->GetSignedIntPropertyValue(Address)) : Property->GetFloatingPointPropertyValue(Address);
	return true;
}

void UServerLink::WriteNumber(const TCHAR* Name, double Value) const
{
	APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (Property && !Property->IsInteger())
	{
		Property->SetFloatingPointPropertyValue(Property->ContainerPtrToValuePtr<void>(Pawn), Value);
	}
}

void UServerLink::WriteTile(const TCHAR* Name, int32 Value) const
{
	APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (!Property) { return; }
	void* Address = Property->ContainerPtrToValuePtr<void>(Pawn);
	if (Property->IsInteger()) { Property->SetIntPropertyValue(Address, static_cast<int64>(Value)); }
	else { Property->SetFloatingPointPropertyValue(Address, static_cast<double>(Value)); }
}

bool UServerLink::IsStepping() const
{
	const APawn* Pawn = Hero();
	const FBoolProperty* Property = Pawn ? FindFProperty<FBoolProperty>(Pawn->GetClass(), TEXT("bStepping")) : nullptr;
	return Property && Property->GetPropertyValue_InContainer(Pawn);
}

/** The server's rule for reach: a round area of tiles, range 1 being the eight tiles around. */
static bool Reaches(int32 Range, int32 Dx, int32 Dy)
{
	return Dx * Dx + Dy * Dy <= Range * (Range + 1);
}

/** Tells the server whom the hero attacks: the focused monster, or nobody. */
void UServerLink::SendAttack(uint32 Mob)
{
	GameProtocol::FAttack Attack;
	Attack.TargetId = Mob;
	Send(Attack.Write());
}

/** In auto (attack or quest) the nearest monster around is next after a kill. In manual the hero stops after the one he was sent at. */
void UServerLink::AttackNext(const APawn& Own)
{
	TArray<Mobs::FView> Shown;
	Mobs::Visible(Shown);           // the living ones
	const FVector Here = Own.GetActorLocation();
	uint32 Next = 0;
	const bool bFarm = AutoFight::IsOn() && !bAuto;       // auto attack picks what is near its spot
	double Nearest = bFarm ? 6000.0 : 900.0;              // else nine tiles: the camp around, not the whole map
	for (const Mobs::FView& Mob : Shown)
	{
		if (Mobs::IsFriend(Mob.Id) || (bFarm && !AutoFight::Takes(Mob.Id, Mob.Feet))) { continue; }
		uint8 Kind = 0;
		if (bAuto && AutoPrefer && (!Mobs::TypeOf(Mob.Id, Kind) || Kind != AutoPrefer)) { continue; }
		const double Away = FVector::Dist2D(Here, Mob.Feet);
		if (Away < Nearest)
		{
			Next = Mob.Id;
			Nearest = Away;
		}
	}
	if (Next)
	{
		AutoFight::Chosen() = Next;
		Focus(Next, 0, true);
	}
}

void UServerLink::Focus(uint32 Mob, uint32 Other, bool bAttack)
{
	const bool bWasAttacking = bAttacking;
	const bool bSame = bWasAttacking && bAttack && Mob == TargetMob;
	TargetMob = Mob;
	TargetHero = Other;
	bAttacking = bAttack && Mob != 0;
	// The server keeps attacking by itself, so tapping the sword again says nothing new. It is still repeated once in a
	// while: the order goes over UDP and may have been lost.
	static double LastOrder = 0;
	const double Time = FPlatformTime::Seconds();
	if ((bAttacking || bWasAttacking) && !(bSame && Time - LastOrder < 2.0))
	{
		LastOrder = Time;
		SendAttack(bAttacking ? Mob : 0);
	}
}

uint32 UServerLink::GrenadeTarget(FVector& OutFeet, bool& bOutInRange) const
{
	const APawn* Own = Hero();
	bOutInRange = false;
	if (!Own)
	{
		return 0;
	}
	const FVector Here = Own->GetActorLocation();
	auto InRange = [this, &Here](const FVector& At)
	{
		return Reaches(AttackReach, FMath::RoundToInt((At.X - Here.X) / 100.0), FMath::RoundToInt((At.Y - Here.Y) / 100.0));
	};
	TArray<Mobs::FView> Shown;
	Mobs::Visible(Shown);
	uint32 Best = 0;
	double Nearest = TNumericLimits<double>::Max();
	for (const Mobs::FView& Mob : Shown)
	{
		if (Mobs::IsFriend(Mob.Id) || (TargetMob && Mob.Id != TargetMob)) { continue; }
		const double Away = FVector::Dist2D(Here, Mob.Feet);
		if (Away < Nearest && (TargetMob || InRange(Mob.Feet)))
		{
			Best = Mob.Id;
			Nearest = Away;
			OutFeet = Mob.Feet;
			bOutInRange = InRange(Mob.Feet);
		}
	}
	return Best;
}

int32 UServerLink::SkillOfHero() const
{
	// hero class (rifle, mage, warrior, medic) to the skill he presses (grenade, nova, none, ripple); the warrior's is passive
	const int32 Skills[] = { 0, 1, -1, 2 };
	return HeroClass < UE_ARRAY_COUNT(Skills) ? Skills[HeroClass] : -1;
}

/** The next monster or hero after the focused one, going from the nearest outwards. */
void UServerLink::Pad(ActionPad::EAction Action)
{
	const APawn* Own = Hero();
	if (!Own || State != EState::Online)
	{
		bAimingGrenade = false;
		return;
	}
	if (Action == ActionPad::EAction::AimGrenade || Action == ActionPad::EAction::DropGrenade)
	{
		bAimingGrenade = Action == ActionPad::EAction::AimGrenade;
		return;
	}
	if (Action == ActionPad::EAction::ThrowGrenade)
	{
		bAimingGrenade = false;
		FVector Feet;
		bool bInRange = false;
		const uint32 Mob = GrenadeTarget(Feet, bInRange);
		const int32 Skill = SkillOfHero();
		// the drone ripple also heals, so it may go off with nobody to hurt
		if (Skill >= 0 && ((Mob && bInRange) || Skill == 2))
		{
			if (!TargetMob && Mob && bInRange) { Focus(Mob, 0, false); }   // shows which one was picked
			GameProtocol::FUseSkill Use;
			Use.Skill = static_cast<uint8>(Skill);
			Use.TargetId = bInRange ? Mob : 0;
			Send(Use.Write());
		}
		return;
	}
	const FVector Here = Own->GetActorLocation();
	TArray<TPair<double, uint32>> Near;
	auto Add = [&Near, &Here](uint32 Id, const FVector& At)
	{
		const double Away = FVector::Dist2D(Here, At);
		if (Away < 2500.0) { Near.Add({ Away, Id }); }
	};
	const bool bHeroes = Action == ActionPad::EAction::NextHero;
	if (bHeroes)
	{
		TArray<OtherHeroes::FView> Shown;
		OtherHeroes::Visible(Shown);
		for (const OtherHeroes::FView& Other : Shown) { Add(Other.Id, Other.Location); }
	}
	else
	{
		TArray<Mobs::FView> Shown;
		Mobs::Visible(Shown);
		for (const Mobs::FView& Mob : Shown) { if (!Mobs::IsFriend(Mob.Id)) { Add(Mob.Id, Mob.Feet); } }
	}
	Near.Sort([](const TPair<double, uint32>& A, const TPair<double, uint32>& B) { return A.Key < B.Key; });
	const uint32 Current = bHeroes ? TargetHero : TargetMob;
	if (Action == ActionPad::EAction::Attack)
	{
		Manual(TEXT("Auto off: you attack yourself"));
		// the sword: go for the focused monster, or the nearest one when none is focused
		const uint32 Mob = TargetMob ? TargetMob : Near.Num() ? Near[0].Value : 0;
		if (Mob) { Focus(Mob, 0, true); }
		return;
	}
	if (Near.Num() == 0)
	{
		return;
	}
	const int32 At = Near.IndexOfByPredicate([Current](const TPair<double, uint32>& P) { return P.Value == Current; });
	const uint32 Next = Near[(At + 1) % Near.Num()].Value;
	if (bHeroes)
	{
		Focus(0, Next, false);
	}
	else
	{
		Focus(Next, 0, bAttacking);     // an attack that is going on moves over to the new monster
	}
}

/**
 * The mouse or a tap on the world: on a monster attacks it, on a hero focuses it, on the ground lets go. The hero walks
 * into range of the monster it attacks; the server swings by itself while it is in range. Walking itself stays with the
 * hero Blueprint.
 */
void UServerLink::FightInput(double Now)
{
	APawn* Pawn = Hero();
	APlayerController* Controller = Pawn ? Cast<APlayerController>(Pawn->GetController()) : nullptr;
	if (!Controller || State != EState::Online || !TravelTo.IsEmpty())
	{
		return;
	}
	if (Hud && Controller->WasInputKeyJustPressed(EKeys::B))
	{
		SkillMenu::Close();
		BossBook::Close();
		Leaderboard::Close();
		Hud->ToggleBag();   // B opens and closes the bag
	}
	if (Hud && Controller->WasInputKeyJustPressed(EKeys::V))     // V the stats
	{
		SkillMenu::Close();
		BossBook::Close();
		Leaderboard::Close();
		Hud->ToggleStatsKey();
	}
	if (Controller->WasInputKeyJustPressed(EKeys::C))            // C the skills
	{
		BossBook::Close();
		Leaderboard::Close();
		SkillMenu::Toggle();
	}
	if (Controller->WasInputKeyJustPressed(EKeys::Z))            // Z auto attack
	{
		AutoFight::Toggle();
	}
	FHitResult Under;
	const uint32 HoverMob = Controller->GetHitResultUnderCursor(ECC_Camera, false, Under) ? Mobs::IdOf(Under.GetActor()) : 0;
	uint32 HoverHero = 0;
	FVector From, Way;
	if (!HoverMob && Controller->DeprojectMousePositionToWorld(From, Way))
	{
		// heroes do not block the cursor trace: take the one the line under the cursor passes closest
		double Best = 80.0;
		TArray<OtherHeroes::FView> Shown;
		OtherHeroes::Visible(Shown);
		for (const OtherHeroes::FView& Other : Shown)
		{
			const double Off = FMath::PointDistToLine(Other.Location, Way, From);
			if (Off < Best) { Best = Off; HoverHero = Other.Id; }
		}
	}
	if (Controller->WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		// a tap only selects; the sword starts the attack (a tap elsewhere lets go and stops it)
		if (HoverMob == 0 || HoverMob != TargetMob)
		{
			Focus(HoverMob, HoverHero, false);
		}
	}
	FIntPoint Goal;
	if (TargetMob != 0 && !Mobs::TileOf(TargetMob, Goal))
	{
		if (bAttacking)
		{
			SendAttack(0);              // or the server goes on shooting it, unseen, when it comes back into range
		}
		TargetMob = 0;                  // it died or went out of sight
		bAttacking = false;
	}
	if (TargetHero != 0)
	{
		TArray<OtherHeroes::FView> Shown;
		OtherHeroes::Visible(Shown);
		if (!Shown.ContainsByPredicate([this](const OtherHeroes::FView& Other) { return Other.Id == TargetHero; })) { TargetHero = 0; }
	}
	if (Fight)
	{
		Fight->Hover = HoverMob;
		Fight->HoverHero = HoverHero;
		Fight->Target = TargetMob;
		Fight->TargetHero = TargetHero;
		// the landing area of a held grenade: 2 tiles round the target, as the server counts it
		Fight->AimRadius = 0;
		if (bAimingGrenade)
		{
			const int32 Skill = SkillOfHero();
			const uint32 Mob = GrenadeTarget(Fight->AimAt, Fight->bAimInRange);
			if (Skill == 2 && (!Mob || !Fight->bAimInRange))
			{
				// round the medic itself
				const ACharacter* Body = Cast<ACharacter>(Pawn);
				Fight->AimAt = Pawn->GetActorLocation() - FVector(0, 0, Body ? Body->GetSimpleCollisionHalfHeight() : 0.f);
				Fight->bAimInRange = true;
				Fight->AimRadius = 367.f;
			}
			else if (Mob)
			{
				Fight->AimRadius = Skill == 0 ? 245.f : 367.f;
			}
		}
	}
	if (bAttacking != bAimRaised)
	{
		bAimRaised = bAttacking;
		HeroFx::Aim(*Pawn, bAttacking);
	}
	// Walking by hand (the joystick or WASD) ends the attack: the chase would otherwise pull the hero back.
	const bool bByHand = WalkedByHand(*Controller);
	if (bAuto && bByHand) { StopAuto(TEXT("Auto stopped: you moved the hero")); }
	if (bAttacking && bByHand)
	{
		bAttacking = false;
		SendAttack(0);
	}
	int32 X = 0, Y = 0;
	if (!bAttacking || !Mobs::TileOf(TargetMob, Goal) || !ReadTile(TEXT("TileX"), X) || !ReadTile(TEXT("TileY"), Y))
	{
		return;
	}
	// Measure from the tile the hero will stand on. In the middle of a step TileX is still the tile being left: stopping
	// "here" then meant walking back to it, and the next order sent it forward again, to and fro between two tiles.
	int32 AtX = X, AtY = Y;
	if (IsStepping() && (!ReadTile(TEXT("NextX"), AtX) || !ReadTile(TEXT("NextY"), AtY)))
	{
		return;
	}
	// one tile closer than the full range for a ranged hero, so a monster stepping back does not leave it at once;
	// a blade (2 tiles at most) strikes from its full reach
	const bool bInRange = Reaches(AttackReach > 2 ? AttackReach - 1 : AttackReach, Goal.X - AtX, Goal.Y - AtY);
	const FIntPoint Wanted = bInRange ? FIntPoint(AtX, AtY) : Goal;
	int32 GoalX = 0, GoalY = 0;
	if (!ReadTile(TEXT("GoalX"), GoalX) || !ReadTile(TEXT("GoalY"), GoalY) || FIntPoint(GoalX, GoalY) == Wanted)
	{
		return;                                     // already going there
	}
	static FIntPoint LastWanted(MAX_int32, MAX_int32);
	// A new destination goes out at once (it also overrides the walk the click itself ordered); the same one is retried slowly.
	if (UFunction* Order = Pawn->FindFunction(FName(TEXT("GridOrder"))); Order && Order->ParmsSize == 8 && (Wanted != LastWanted || Now - LastChase > 0.3))
	{
		LastChase = Now;
		LastWanted = Wanted;
		struct { int32 X; int32 Y; } Params{ Wanted.X, Wanted.Y };
		Pawn->ProcessEvent(Order, &Params);
	}
}

/** Puts the overlay on the viewport of the current level (a new level clears the viewport), and takes it off when offline. */
void UServerLink::KeepOverlayOnScreen()
{
	UWorld* Now = State == EState::Online && TravelTo.IsEmpty() ? World() : nullptr;
	if (Now == OverlayWorld.Get() && (Now != nullptr) == Overlay.IsValid())
	{
		if (Fight) { Fight->Controller = Now ? Now->GetFirstPlayerController() : nullptr; }
		return;
	}
	if (Overlay && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Overlay.ToSharedRef());
	}
	if (PadWidget && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(PadWidget.ToSharedRef());
	}
	PadWidget.Reset();
	Overlay.Reset();
	OverlayWorld = Now;
	if (Now && GEngine && GEngine->GameViewport)
	{
		if (!Fight) { Fight = MakeShared<CombatOverlay::FState>(); }
		Fight->Controller = Now->GetFirstPlayerController();
		Overlay = CombatOverlay::Create(Fight.ToSharedRef());
		GEngine->GameViewport->AddViewportWidgetContent(Overlay.ToSharedRef(), 4);
		TWeakObjectPtr<UServerLink> Self(this);
		PadWidget = ActionPad::Create([Self](ActionPad::EAction Action) { if (Self.IsValid()) { Self->Pad(Action); } },
			[Self]()
			{
				ActionPad::FSkill Skill;
				if (Self.IsValid() && Self->State == EState::Online)
				{
					Skill.Id = Self->SkillOfHero();
					if (Skill.Id >= 0)
					{
						Skill.Total = Self->SkillCooldown[Skill.Id];
						Skill.Left = FMath::Max(0.f, float(Self->SkillReadyAt[Skill.Id] - FPlatformTime::Seconds()));
					}
				}
				return Skill;
			});
		GEngine->GameViewport->AddViewportWidgetContent(PadWidget.ToSharedRef(), 5);
	}
}
