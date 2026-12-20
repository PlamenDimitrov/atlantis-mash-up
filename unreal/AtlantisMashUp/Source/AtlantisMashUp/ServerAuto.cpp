#include "ServerAuto.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/Pawn.h"
#include "GameProtocol.h"
#include "HeroFx.h"
#include "MiniMap.h"
#include "MobSpots.h"
#include "Mobs.h"
#include "PlayerHud.h"
#include "ServerLink.h"
#include "Styling/CoreStyle.h"
#include "TapShield.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	constexpr int32 TileOffset = 128;                         // server tile = client tile + 128
	const FIntPoint KeeperTile(210 - TileOffset, 48 - TileOffset); // the Land City keeper (server tile 210, 48)
	constexpr int32 MostDeaths = 3;
	constexpr int32 MostStuck = 6;
}

FText UServerLink::QuestLabel() const
{
	if (!QuestTotal) { return FText::FromString(TEXT("No quests for this hero")); }
	const FQuest* Quest = QuestStatus < 3 ? CurrentQuest() : nullptr;
	if (!Quest) { return FText::FromString(TEXT("All quests done")); }
	FString Out = FString::Printf(TEXT("Quest %d/%d: %s\n"), QuestStep, QuestTotal, *Quest->Title);
	Out += QuestStatus == 0 ? TEXT("Not taken yet") : QuestStatus == 2 ? TEXT("Done: hand it in")
		: *FString::Printf(TEXT("%d / %d"), QuestProgress, QuestNeed);
	if (bAuto && !AutoNote.IsEmpty()) { Out += TEXT("\nAuto: ") + AutoNote; }
	return FText::FromString(Out);
}

FText UServerLink::QuestInfoText() const
{
	const FQuest* Quest = QuestStatus < 3 ? CurrentQuest() : nullptr;
	if (!Quest) { return FText::FromString(QuestTotal ? TEXT("You have done every quest of your line.") : TEXT("This hero has no quest line yet.")); }
	const FIntPoint Where(Quest->TargetX, Quest->TargetY);
	FString How;
	if (Quest->Kind == TEXT("KILL"))
	{
		How = FString::Printf(TEXT("Kill %d x %s. They live in %s (a skull on the map, near tile %d, %d)."), Quest->Need, *Quest->MobName, *Quest->Region, Where.X, Where.Y);
	}
	else if (Quest->Kind == TEXT("SKILL"))
	{
		How = FString::Printf(TEXT("Use your class skill %d times in a fight, for example in the camp near tile %d, %d."), Quest->Need, Where.X, Where.Y);
	}
	else
	{
		How = FString::Printf(TEXT("Walk to tile %d, %d (%s)."), Where.X, Where.Y, *Quest->Region.Left(0));
		How.ReplaceInline(TEXT(" ()"), TEXT(""));
	}
	FString Progress = QuestStatus == 0 ? TEXT("Not taken. Talk to the city keeper in Land City to accept it.")
		: QuestStatus == 2 ? TEXT("Done. Hand it in to the city keeper.") : FString::Printf(TEXT("Progress: %d / %d"), QuestProgress, QuestNeed);
	return FText::FromString(FString::Printf(TEXT("%s\n\n%s\n\nHow: %s\nRecommended hero level: %d\n%s\n\n%s"),
		*Quest->Title, *Quest->Description, *How, Quest->MinLevel, *Quest->Reward, *Progress));
}

void UServerLink::ShowQuestInfo()
{
	if (QuestInfoWidget || !GEngine || !GEngine->GameViewport) { return; }
	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
	QuestInfoWidget = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Center).Visibility(EVisibility::SelfHitTestInvisible)
	[
		SNew(SBox).WidthOverride(460)
		[
			SNew(STapShield)
			[
				SNew(SBorder).BorderImage(White).BorderBackgroundColor(FLinearColor(0.028f, 0.08f, 0.105f, 0.98f)).Padding(18)
				[
					SNew(SVerticalBox)
					+ SVerticalBox::Slot().AutoHeight()
					[
						SNew(STextBlock).AutoWrapText(true).Font(FCoreStyle::GetDefaultFontStyle("Regular", 13))
						.Text_Lambda([Self]() { return Self.IsValid() ? Self->QuestInfoText() : FText(); })
					]
					+ SVerticalBox::Slot().AutoHeight().Padding(0, 12, 0, 0)
					[
						SNew(SButton).HAlign(HAlign_Center).ContentPadding(8)
						.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->CloseQuestInfo(); } return FReply::Handled(); })
						[ SNew(STextBlock).Text(FText::FromString(TEXT("Close"))) ]
					]
				]
			]
		]
	];
	GEngine->GameViewport->AddViewportWidgetContent(QuestInfoWidget.ToSharedRef(), 21);
}

void UServerLink::CloseQuestInfo()
{
	if (QuestInfoWidget && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(QuestInfoWidget.ToSharedRef());
	}
	QuestInfoWidget.Reset();
}

void UServerLink::SetAuto(bool bOn)
{
	if (bOn == bAuto) { return; }
	if (bOn && (State != EState::Online || QuestStatus >= 3 || !CurrentQuest()))
	{
		return;
	}
	bAuto = bOn;
	AutoDeaths = AutoStuck = 0;
	AutoGoal = FIntPoint(MAX_int32, MAX_int32);
	AutoNextAt = 0;
	AutoPrefer = 0;
	AutoNote = bOn ? TEXT("starting") : FString();
	GameProtocol::FQuestRequest Request;
	Request.Action = bOn ? 2 : 3;      // the server only notes it, for its event log
	Send(Request.Write());
}

void UServerLink::StopAuto(const TCHAR* Why)
{
	SetAuto(false);
	if (APawn* Own = Hero(); Own && Why) { HeroFx::Note(*Own, Why, FLinearColor(1.f, 0.75f, 0.3f), 60.f); }
}

void UServerLink::TickAuto(double Now)
{
	if (!bAuto || Now < AutoNextAt) { return; }
	AutoNextAt = Now + 0.4;
	APawn* Own = Hero();
	const int32 Level = Hud ? Hud->Level() : 0;
	if (!Own || State != EState::Online || !TravelTo.IsEmpty() || PendingPlace || Level <= 0) { return; }
	if (MobSpots::CurrentMap != 1) { StopAuto(TEXT("Auto works in Land City only")); return; }
	const FQuest* Quest = QuestStatus < 3 ? CurrentQuest() : nullptr;
	if (!Quest) { StopAuto(TEXT("Auto: no quest left")); return; }
	if (AutoDeaths >= MostDeaths) { StopAuto(TEXT("Auto stopped: died 3 times. Gain levels first")); return; }
	int32 X = 0, Y = 0;
	if (!ReadTile(TEXT("TileX"), X) || !ReadTile(TEXT("TileY"), Y)) { return; }
	const FIntPoint Here(X, Y);
	auto Near = [Here](FIntPoint Tile, int32 Radius) { return FMath::Max(FMath::Abs(Tile.X - Here.X), FMath::Abs(Tile.Y - Here.Y)) <= Radius; };
	UMiniMap* Map = GetGameInstance() ? GetGameInstance()->GetSubsystem<UMiniMap>() : nullptr;
	if (!Map) { return; }
	// Walks there along the map's own route finder; gives up when the hero does not get anywhere.
	auto Go = [&](FIntPoint Tile, const TCHAR* Note) -> bool
	{
		AutoNote = Note;
		if (Map->IsWalking() && AutoGoal == Tile) { return true; }
		if (AutoGoal == Tile && Now - AutoOrderAt < 1.5) { return true; }
		AutoStuck = (AutoGoal == Tile && Here == AutoOrderFrom) ? AutoStuck + 1 : 0;
		if (AutoStuck >= MostStuck) { StopAuto(TEXT("Auto stopped: cannot reach the place")); return false; }
		AutoGoal = Tile;
		AutoOrderAt = Now;
		AutoOrderFrom = Here;
		Map->GoTo(Tile);
		return true;
	};

	if (QuestStatus == 0 || QuestStatus == 2)
	{
		if (!Near(KeeperTile, 2))
		{
			Go(KeeperTile, QuestStatus == 0 ? TEXT("going to take the quest") : TEXT("going to hand in"));
			return;
		}
		AutoNote = QuestStatus == 0 ? TEXT("taking the quest") : TEXT("handing in");
		if (Now - AutoAskedAt > 1.5) { AutoAskedAt = Now; AskQuest(1); }
		return;
	}

	// The quest is taken. Too low for it: farm the best camp the hero's level allows, then go on.
	FIntPoint Target(Quest->TargetX - TileOffset, Quest->TargetY - TileOffset);
	uint8 Prefer = 0;
	bool bGrind = Level < Quest->MinLevel;
	if (bGrind)
	{
		const MobSpots::FSpot* Best = nullptr;
		for (const MobSpots::FSpot& Spot : MobSpots::All)
		{
			if (Spot.MapId != 1 || Spot.Tier != 0) { continue; }
			const bool bFits = Spot.MaxLevel <= Level;
			if (!Best || (bFits && (Best->MaxLevel > Level || Spot.MaxLevel > Best->MaxLevel)) || (!bFits && Best->MaxLevel > Level && Spot.MaxLevel < Best->MaxLevel))
			{
				Best = &Spot;
			}
		}
		if (Best) { Target = Best->Tile; }
	}
	else if (Quest->Kind == TEXT("VISIT"))
	{
		if (!Near(Target, 1)) { Go(Target, TEXT("walking to the place")); }
		else { AutoNote = TEXT("arrived"); }
		return;
	}
	else if (Quest->Kind == TEXT("KILL"))
	{
		Prefer = static_cast<uint8>(Quest->MobId);
	}
	AutoPrefer = Prefer;
	if (!bAttacking && !Near(Target, 7))
	{
		Go(Target, bGrind ? TEXT("going to a camp to gain levels") : TEXT("going to the hunting ground"));
		return;
	}
	AutoStuck = 0;
	AutoNote = bGrind ? TEXT("gaining levels") : TEXT("fighting");
	if (!bGrind && Quest->Kind == TEXT("SKILL"))
	{
		const int32 Skill = SkillOfHero();
		if (Skill >= 0 && Skill < 4 && SkillReadyAt[Skill] <= FPlatformTime::Seconds()) { Pad(ActionPad::EAction::ThrowGrenade); }
	}
	if (!bAttacking) { AttackNext(*Own); }
}
