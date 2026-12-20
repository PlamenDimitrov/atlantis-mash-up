#include "ServerLink.h"

#include "CityNpc.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "GameProtocol.h"
#include "PlayerHud.h"
#include "Styling/CoreStyle.h"
#include "TapShield.h"
#include "Widgets/Input/SButton.h"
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

void UServerLink::TickCity(double Now)
{
	UWorld* Current = World();
	if (!Current || !Current->HasBegunPlay() || IsClientScreen()) { return; }
	if (NpcWorld.Get() != Current)
	{
		CloseDialogue();
		NpcWorld = Current;
		ACityNpc::Populate(*Current, LevelName());
	}
	APlayerController* Controller = Current->GetFirstPlayerController();
	if (!Controller || !Controller->GetPawn() || !TravelTo.IsEmpty()) { return; }
	if (DialogueWidget && !DialogueNpc.IsValid()) { CloseDialogue(); }

	float X = 0, Y = 0;
	bool bPressed = false;
	Controller->GetInputTouchState(ETouchIndex::Touch1, X, Y, bPressed);
	FHitResult Hit;
	if (bPressed && !bNpcTouchDown)
	{
		Controller->GetHitResultAtScreenPosition(FVector2D(X, Y), ECC_Camera, FCollisionQueryParams(), Hit);
	}
	else if (Controller->WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		Controller->GetHitResultUnderCursor(ECC_Camera, false, Hit);
	}
	bNpcTouchDown = bPressed;
	if (ACityNpc* Npc = Cast<ACityNpc>(Hit.GetActor())) { InteractWith(*Npc); }

	if (VaultPacket.Num() && Now - VaultStartedAt > 8.0)
	{
		VaultPacket.Reset();
		VaultStatus = FText::FromString(TEXT("The vault did not respond. Select Refresh to check your items."));
		VaultBag->ClearChildren();
		VaultStorage->ClearChildren();
	}
	if (VaultPacket.Num() && Now - VaultSentAt > 0.8)
	{
		VaultSentAt = Now;
		Send(VaultPacket);
	}
}

void UServerLink::InteractWith(ACityNpc& Npc)
{
	if (DialogueNpc.Get() == &Npc || !GEngine || !GEngine->GameViewport) { return; }
	CloseDialogue();
	DialogueNpc = &Npc;
	if (State == EState::Online) { Focus(0, 0, false); }

	TWeakObjectPtr<UServerLink> Self(this);
	const auto Font = FCoreStyle::GetDefaultFontStyle("Regular", 13);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	TSharedRef<SVerticalBox> Body = SNew(SVerticalBox)
		+ SVerticalBox::Slot().AutoHeight()
		[
			SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 22))
			.Text(Npc.DisplayName).ColorAndOpacity(Gold)
		]
		+ SVerticalBox::Slot().AutoHeight().Padding(0, 6, 0, 12)
		[ SNew(STextBlock).Font(Font).Text(Npc.Dialogue).AutoWrapText(true) ];

	if (Npc.KeeperId != 0)
	{
		TSharedRef<SHorizontalBox> Columns = SNew(SHorizontalBox);
		for (bool bStorage : { false, true })
		{
			TSharedRef<SVerticalBox> Items = SNew(SVerticalBox);
			(bStorage ? VaultStorage : VaultBag) = Items;
			Columns->AddSlot().FillWidth(1).Padding(3)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(4)
				[
					SNew(STextBlock).Font(Font).ColorAndOpacity(Gold)
					.Text(FText::FromString(bStorage ? TEXT("Vault") : TEXT("Backpack")))
				]
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(SBox).MaxDesiredHeight(235)
					[
						SNew(SScrollBox).ConsumeMouseWheel(EConsumeMouseWheel::Always)
						+ SScrollBox::Slot() [ Items ]
					]
				]
			];
		}
		Body->AddSlot().AutoHeight()[ Columns ];
		Body->AddSlot().AutoHeight().Padding(0, 10)
		[
			SNew(STextBlock).ColorAndOpacity(Aqua).AutoWrapText(true)
			.Text_Lambda([Self]() { return Self.IsValid() ? Self->VaultStatus : FText(); })
		];
	}
	Body->AddSlot().AutoHeight().Padding(0, 8, 0, 0)
	[
		SNew(SHorizontalBox)
		+ SHorizontalBox::Slot().FillWidth(1).Padding(0, 0, 5, 0)
		[
			SNew(SButton).HAlign(HAlign_Center).ContentPadding(8)
			.Visibility(Npc.KeeperId != 0 ? EVisibility::Visible : EVisibility::Collapsed)
			.IsEnabled_Lambda([Self]() { return Self.IsValid() && Self->VaultPacket.IsEmpty(); })
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->AskVault(); } return FReply::Handled(); })
			[ SNew(STextBlock).Text(FText::FromString(TEXT("Refresh"))) ]
		]
		+ SHorizontalBox::Slot().FillWidth(1)
		[
			SNew(SButton).HAlign(HAlign_Center).ContentPadding(8)
			.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->CloseDialogue(); } return FReply::Handled(); })
			[ SNew(STextBlock).Text(FText::FromString(TEXT("Close"))) ]
		]
	];
	DialogueWidget = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center)
		.Visibility(EVisibility::SelfHitTestInvisible)
		[
			SNew(SBox).WidthOverride(Npc.KeeperId ? 570 : 430)
			[
				SNew(STapShield)
				[
					SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(0.028f, 0.08f, 0.105f, 0.98f))
					.Padding(18)[ Body ]
				]
			]
		];
	GEngine->GameViewport->AddViewportWidgetContent(DialogueWidget.ToSharedRef(), 22);
	if (Npc.KeeperId) { AskVault(); }
}

void UServerLink::CloseDialogue()
{
	if (DialogueWidget && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(DialogueWidget.ToSharedRef());
	}
	DialogueWidget.Reset();
	DialogueNpc.Reset();
	VaultBag.Reset();
	VaultStorage.Reset();
	VaultPacket.Reset();
	VaultEntries.Reset();
	VaultReceived.Reset();
}

void UServerLink::AskVault(uint32 InstanceId, bool bDeposit)
{
	if (!DialogueNpc.IsValid() || !VaultBag || !VaultStorage || VaultPacket.Num()) { return; }
	if (State != EState::Online)
	{
		VaultStatus = FText::FromString(TEXT("Sign in with a character to use the vault."));
		return;
	}
	VaultStatus = FText::FromString(InstanceId ? TEXT("Transferring item…") : TEXT("Opening vault…"));
	VaultEntries.Reset();
	VaultReceived.Reset();
	GameProtocol::FVaultRequest Request;
	Request.RequestId = ++VaultRequest;
	Request.KeeperId = static_cast<uint8>(DialogueNpc->KeeperId);
	Request.InstanceId = InstanceId;
	Request.Deposit = bDeposit ? 1 : 0;
	VaultPacket = Request.Write();
	VaultSentAt = VaultStartedAt = FPlatformTime::Seconds();
	Send(VaultPacket);
}

void UServerLink::ReceiveVault(const GameProtocol::FVaultItem& Entry)
{
	if (!VaultPacket.Num() || Entry.RequestId != VaultRequest || !VaultBag || !VaultStorage) { return; }
	if (Entry.Count > FPlayerHud::GridWidth * FPlayerHud::GridHeight + 80) { return; }
	if (Entry.Count)
	{
		if (Entry.Index >= Entry.Count) { return; }
		if (VaultEntries.IsEmpty())
		{
			VaultEntries.SetNum(Entry.Count);
			VaultReceived.Init(false, Entry.Count);
		}
		if (VaultEntries.Num() != Entry.Count) { return; }
		VaultEntries[Entry.Index] = { Entry.InstanceId, Entry.ItemId, Entry.Quantity, Entry.Stored != 0 };
		VaultReceived[Entry.Index] = true;
		if (VaultReceived.Contains(false)) { return; }
	}
	else
	{
		VaultEntries.Reset();
	}
	VaultPacket.Reset();
	const TCHAR* Message = TEXT("Choose an item to transfer it.");
	switch (Entry.Result)
	{
	case 1: Message = TEXT("Move closer to the keeper in the safe zone, then select Refresh."); break;
	case 2: Message = TEXT("The destination has no room for that item."); break;
	case 3: Message = TEXT("That item is no longer available."); break;
	case 4: Message = TEXT("The vault is unavailable. Select Refresh to retry."); break;
	}
	VaultStatus = FText::FromString(Message);
	PopulateVault();
}

void UServerLink::PopulateVault()
{
	VaultBag->ClearChildren();
	VaultStorage->ClearChildren();
	TWeakObjectPtr<UServerLink> Self(this);
	for (const FVaultEntry& Item : VaultEntries)
	{
		TSharedPtr<SVerticalBox>& List = Item.bStored ? VaultStorage : VaultBag;
		List->AddSlot().AutoHeight().Padding(0, 0, 0, 3)
		[
			SNew(SButton).ContentPadding(8)
			.IsEnabled_Lambda([Self]() { return Self.IsValid() && Self->VaultPacket.IsEmpty(); })
			.OnClicked_Lambda([Self, Item]()
			{
				if (Self.IsValid()) { Self->AskVault(Item.Id, !Item.bStored); }
				return FReply::Handled();
			})
			[
				SNew(STextBlock).AutoWrapText(true)
				.Text_Lambda([Self, Item]()
				{
					if (!Self.IsValid() || !Self->Hud) { return FText(); }
					return FText::Format(FText::FromString(Item.bStored ? TEXT("Withdraw {0} ×{1}") : TEXT("Deposit {0} ×{1}")),
						Self->Hud->ItemName(Item.Item), Item.Quantity);
				})
			]
		];
	}
}
