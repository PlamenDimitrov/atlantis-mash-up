#include "ServerLink.h"

#include "ServerPicker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/PlayerController.h"
#include "GameMaps.h"
#include "GameProtocol.h"
#include "Kismet/GameplayStatics.h"
#include "Styling/CoreStyle.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	const FLinearColor Gold(0.94f, 0.77f, 0.43f);
	const FLinearColor Aqua(0.49f, 0.85f, 0.89f);
}

bool UServerLink::IsClientScreen() const
{
	return bClientMode && (State != EState::Online || bClientEntering);
}

void UServerLink::OpenClient()
{
	Disconnect(TEXT("Sign in to play"));
	bAutoTried = bClientMode = true;
	if (ClientPassword) { ClientPassword->SetText(FText::GetEmpty()); }
	TickClientScreen();
}

void UServerLink::TickClientScreen()
{
	UWorld* Current = World();
	if (!Current || !Current->HasBegunPlay() || !GEngine || !GEngine->GameViewport) { return; }
	const bool bMenuLevel = LevelName() == GameMaps::ClientLevel;
	if (bMenuLevel)
	{
		if (!bClientMode) { SetStatus(TEXT("Sign in to play")); }
		bClientMode = true;
		bClientMenuTravel = false;
	}
	if (!IsClientScreen())
	{
		CloseClientScreen();
		return;
	}
	if (!bMenuLevel && !bClientMenuTravel && State == EState::Offline)
	{
		bClientMenuTravel = true;
		UGameplayStatics::OpenLevel(Current, FName(GameMaps::ClientPackage), true, TEXT("game=/Script/Engine.GameModeBase"));
	}
	APlayerController* Controller = Current->GetFirstPlayerController();
	if (Current == ClientScreenWorld.Get() || !Controller) { return; }
	if (!ClientScreen) { ClientScreen = BuildClientScreen(); }
	GEngine->GameViewport->RemoveViewportWidgetContent(ClientScreen.ToSharedRef());
	GEngine->GameViewport->AddViewportWidgetContent(ClientScreen.ToSharedRef(), 40);
	ClientScreenWorld = Current;
	bClientScreenAttached = true;
	Controller->bShowMouseCursor = true;
	FInputModeUIOnly Mode;
	if (State == EState::Offline) { Mode.SetWidgetToFocus(ClientAccount); }
	Controller->SetInputMode(Mode);
}

void UServerLink::CloseClientScreen()
{
	if (ClientScreen && bClientScreenAttached && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(ClientScreen.ToSharedRef());
		if (UWorld* Current = World())
		{
			if (APlayerController* Controller = Current->GetFirstPlayerController())
			{
				FInputModeGameAndUI Mode;
				Mode.SetHideCursorDuringCapture(false);
				Controller->SetInputMode(Mode);
				FSlateApplication::Get().SetAllUserFocusToGameViewport();
			}
		}
	}
	ClientScreenWorld.Reset();
	bClientScreenAttached = false;
}

TSharedRef<SWidget> UServerLink::BuildClientScreen()
{
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	const FSlateFontInfo FieldFont = FCoreStyle::GetDefaultFontStyle("Regular", 15);
	TWeakObjectPtr<UServerLink> Self(this);
	auto Submit = [Self]()
	{
		if (Self.IsValid() && Self->State == EState::Offline) { Self->Login(0); }
		return FReply::Handled();
	};
	return SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(0.012f, 0.038f, 0.06f))
		.HAlign(HAlign_Center).VAlign(VAlign_Center).Padding(18)
		[
			SNew(SBox).WidthOverride(440)
			[
				SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(0.032f, 0.09f, 0.12f)).Padding(26)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 6)
					[
						SNew(STextBlock).Text(FText::FromString(TEXT("ATLANTIS MASHUP")))
						.Font(FCoreStyle::GetDefaultFontStyle("Bold", 28)).ColorAndOpacity(Gold)
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 18)
					[
						SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular", 13)).ColorAndOpacity(Aqua).AutoWrapText(true)
						.Text_Lambda([Self]() { return Self.IsValid() ? FText::FromString(Self->Status) : FText(); })
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SVerticalBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() &&
							(Self->State == EState::Offline || Self->State == EState::LoggingIn) ? EVisibility::Visible : EVisibility::Collapsed; })
						.IsEnabled_Lambda([Self]() { return Self.IsValid() && Self->State == EState::Offline; })
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)
						[
							ServerPicker::Make(FieldFont, FMargin(10))
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 8)
						[ SAssignNew(ClientAccount, SEditableTextBox).Font(FieldFont).Padding(10).HintText(FText::FromString(TEXT("Account"))) ]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 12)
						[
							SAssignNew(ClientPassword, SEditableTextBox).Font(FieldFont).Padding(10).HintText(FText::FromString(TEXT("Password"))).IsPassword(true)
							.OnTextCommitted_Lambda([Submit](const FText&, ETextCommit::Type How) { if (How == ETextCommit::OnEnter) { Submit(); } })
						]
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SButton).HAlign(HAlign_Center).ContentPadding(10).OnClicked_Lambda(Submit)
							[ SNew(STextBlock).Font(FieldFont).Text(FText::FromString(TEXT("Log in"))) ]
						]
					]
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(SVerticalBox)
						.Visibility_Lambda([Self]() { return Self.IsValid() && Self->State == EState::Choosing ? EVisibility::Visible : EVisibility::Collapsed; })
						+ SVerticalBox::Slot().AutoHeight()
						[
							SNew(SBox).MaxDesiredHeight(270)
							[ SNew(SScrollBox) + SScrollBox::Slot() [ SAssignNew(ClientRoster, SVerticalBox) ] ]
						]
						+ SVerticalBox::Slot().AutoHeight().Padding(0, 8, 0, 0)
						[
							SNew(SButton).HAlign(HAlign_Center).ContentPadding(8)
							.OnClicked_Lambda([Self]()
							{
								if (Self.IsValid()) { Self->Disconnect(TEXT("Sign in to play")); }
								return FReply::Handled();
							})
							[ SNew(STextBlock).Text(FText::FromString(TEXT("Back to login"))) ]
						]
					]
				]
			]
		];
}

void UServerLink::EnterWorld()
{
	UE_LOG(LogTemp, Display, TEXT("Client screen: enter world with hero %u (state %d)"), ClientPick, static_cast<int32>(State));
	if (State != EState::Choosing) { return; }
	for (const FHeroEntry& Entry : Heroes)
	{
		if (Entry.Id == ClientPick)
		{
			HeroId = Entry.Id;
			HeroName = Entry.Name;
			bClientEntering = true;
			if (bForceTcp) { StartTcp(); }
			else { StartUdp(); }
			return;
		}
	}
}

void UServerLink::RebuildClientRoster()
{
	if (!ClientRoster) { return; }
	ClientRoster->ClearChildren();
	if (!Heroes.ContainsByPredicate([this](const FHeroEntry& Entry) { return Entry.Id == ClientPick; }))
	{
		ClientPick = Heroes.Num() ? Heroes[0].Id : 0;
	}
	TWeakObjectPtr<UServerLink> Self(this);
	for (const FHeroEntry& Entry : Heroes)
	{
		const GameMaps::FDestination* Map = GameMaps::Find(Entry.MapId);
		ClientRoster->AddSlot().AutoHeight().Padding(0, 0, 0, 6)
		[
			SNew(SButton).ContentPadding(10)
			.ButtonColorAndOpacity_Lambda([Self, Id = Entry.Id]()
			{
				return Self.IsValid() && Self->ClientPick == Id ? FLinearColor(0.2f, 0.65f, 0.85f) : FLinearColor(0.16f, 0.16f, 0.2f);
			})
			.OnClicked_Lambda([Self, Id = Entry.Id]()
			{
				if (Self.IsValid()) { Self->ClientPick = Id; Self->EnterWorld(); }
				return FReply::Handled();
			})
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight()
				[ SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 16)).ColorAndOpacity(Gold).Text(FText::FromString(Entry.Name)) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 4, 0, 0)
				[
					SNew(STextBlock).ColorAndOpacity(Aqua).Text(FText::FromString(FString::Printf(
						TEXT("Level %d  ·  %s  ·  %s"), Entry.Level, *Entry.Class, Map ? Map->Label : TEXT("Unknown map"))))
				]
			]
		];
	}
}

bool UServerLink::CanTravel() const
{
	return State == EState::Online && TravelTo.IsEmpty() && !PendingPlace && !IsClientScreen() && RequestedMap == 0;
}

bool UServerLink::TravelToMap(uint8 MapId)
{
	if (!CanTravel() || !GameMaps::Find(MapId) || !GameMaps::MayTeleport(MapId)) { return false; }
	Focus(0, 0, false);
	RequestedMap = MapId;
	MapRequestedAt = FPlatformTime::Seconds();
	bMoveUnacked = false;
	SendMapTravel();
	return true;
}

void UServerLink::SendMapTravel()
{
	GameProtocol::FMapTravel Travel;
	Travel.MapId = RequestedMap;
	MapLastSent = FPlatformTime::Seconds();
	Send(Travel.Write());
}
