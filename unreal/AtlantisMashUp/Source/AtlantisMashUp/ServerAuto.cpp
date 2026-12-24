#include "ServerAuto.h"

#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/PlayerController.h"
#include "Misc/ConfigCacheIni.h"
#include "UObject/UnrealType.h"
#include "GameFramework/Pawn.h"
#include "GameMaps.h"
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
	/** The keeper of a city, who takes and gives its quests (the same tiles as CityNpc.cpp). */
	FIntPoint KeeperOf(int32 MapId) { return MapId == 2 ? FIntPoint(46 - TileOffset, 47 - TileOffset) : FIntPoint(210 - TileOffset, 48 - TileOffset); }
	const TCHAR* CityOf(int32 MapId) { return MapId == 2 ? TEXT("Water City") : TEXT("Land City"); }
	constexpr int32 MostDeaths = 3;
	constexpr int32 MostStuck = 6;

	/** Auto attack. Not members of UServerLink: Live Coding cannot add those. */
	struct FHunt
	{
		bool bOn = false;
		int32 Range = 0;                       // 0: not read yet
		double NextAt = 0, QuietUntil = 0, AskedAt = 0;
		// the last time something changed in this fight: the hero moved or the monster was hurt
		uint32 Mob = 0;
		FIntPoint Tile = FIntPoint::ZeroValue;
		uint8 Percent = 0;
		double ChangedAt = 0;
		TMap<uint32, double> Skip;             // until when
		bool bSpot = false, bReturning = false;
		FIntPoint Spot = FIntPoint::ZeroValue; // the tile it farms around
		uint8 SpotMap = 0;
		double FoughtAt = 0, BackAt = 0;
	};
	FHunt& Hunt() { static FHunt* It = new FHunt; return *It; }
	const TCHAR* const HuntSection = TEXT("AutoFight");
}

bool AutoFight::IsOn() { return Hunt().bOn; }

void AutoFight::Toggle()
{
	FHunt& H = Hunt();
	H.bOn = !H.bOn;
	H.NextAt = H.QuietUntil = 0;
	H.Mob = 0;
	H.Skip.Reset();
	H.bSpot = H.bReturning = false;
}

int32 AutoFight::Range()
{
	FHunt& H = Hunt();
	if (!H.Range)
	{
		H.Range = 8;
		GConfig->GetInt(HuntSection, TEXT("Range"), H.Range, GGameUserSettingsIni);
		H.Range = FMath::Clamp(H.Range, Least(), Most());
	}
	return H.Range;
}

void AutoFight::SetRange(int32 Tiles)
{
	Hunt().Range = FMath::Clamp(Tiles, Least(), Most());
	GConfig->SetInt(HuntSection, TEXT("Range"), Hunt().Range, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

bool AutoFight::Takes(uint32 Mob, const FVector& Feet)
{
	const FHunt& H = Hunt();
	const double* Until = H.Skip.Find(Mob);
	return H.bSpot && FVector::Dist2D(Feet, FVector(H.Spot.X * 100.0, H.Spot.Y * 100.0, 0.0)) <= AutoFight::Range() * 100.0 + 1.0
		&& !(Until && FPlatformTime::Seconds() < *Until);
}

uint32& AutoFight::Chosen() { static uint32* It = new uint32(0); return *It; }

/** On the way to a monster auto picked: one that is by now at least 1.5 tiles closer (it came back, or walked up), or 0. */
static uint32 CloserMob(const TArray<Mobs::FView>& Shown, const Mobs::FView& Target, const FVector& Here, int32 Reach, double Now, TFunctionRef<bool(const Mobs::FView&)> Fits)
{
	if (Target.Id != AutoFight::Chosen()) { return 0; }
	const int32 Dx = FMath::RoundToInt((Target.Feet.X - Here.X) / 100.0), Dy = FMath::RoundToInt((Target.Feet.Y - Here.Y) / 100.0);
	if (Dx * Dx + Dy * Dy <= Reach * (Reach + 1)) { return 0; }      // already fighting it
	// one given up is not taken again for a while, or two monsters round a wall would send him to and fro
	static TMap<uint32, double>* Left = new TMap<uint32, double>;
	for (auto It = Left->CreateIterator(); It; ++It) { if (Now > It->Value) { It.RemoveCurrent(); } }
	double Nearest = FVector::Dist2D(Here, Target.Feet) - 150.0;
	uint32 Best = 0;
	for (const Mobs::FView& Mob : Shown)
	{
		const double Away = FVector::Dist2D(Here, Mob.Feet);
		if (Away < Nearest && Mob.Id != Target.Id && !Mobs::IsFriend(Mob.Id) && !Left->Contains(Mob.Id) && Fits(Mob)) { Best = Mob.Id; Nearest = Away; }
	}
	if (Best) { Left->Add(Target.Id, Now + 8.0); AutoFight::Chosen() = Best; }
	return Best;
}

bool WalkedByHand(const APlayerController& Controller)
{
	const FBoolProperty* Stick = FindFProperty<FBoolProperty>(Controller.GetClass(), TEXT("bStickActive"));
	return (Stick && Stick->GetPropertyValue_InContainer(&Controller)) || Controller.IsInputKeyDown(EKeys::W)
		|| Controller.IsInputKeyDown(EKeys::A) || Controller.IsInputKeyDown(EKeys::S) || Controller.IsInputKeyDown(EKeys::D);
}

void UServerLink::TickFight(double Now)
{
	FHunt& H = Hunt();
	if (!H.bOn) { return; }
	if (State != EState::Online) { H.bOn = false; return; }
	APawn* Own = Hero();
	const APlayerController* Controller = Own ? Cast<APlayerController>(Own->GetController()) : nullptr;
	if (!Controller || !TravelTo.IsEmpty() || PendingPlace) { return; }
	if (bAuto) { H.bSpot = H.bReturning = false; H.Mob = 0; return; }      // the quest leads him; the spot is where he is afterwards
	// the player's own walking and taps come first; auto attack goes on a moment after, around the place he was walked to
	const bool bByHand = WalkedByHand(*Controller);
	if (bByHand || Controller->IsInputKeyDown(EKeys::LeftMouseButton)) { H.QuietUntil = Now + 0.6; H.bReturning = false; }
	if (bByHand) { H.bSpot = false; }
	int32 X = 0, Y = 0;
	if (Now < H.NextAt || !ReadTile(TEXT("TileX"), X) || !ReadTile(TEXT("TileY"), Y)) { return; }
	H.NextAt = Now + 0.15;

	const FIntPoint Here(X, Y);
	auto Away = [&H, Here]() { return FMath::Max(FMath::Abs(Here.X - H.Spot.X), FMath::Abs(Here.Y - H.Spot.Y)); };
	if (H.bSpot && (H.SpotMap != ActiveMapId || Away() > AutoFight::Range() + 25)) { H.bSpot = false; }      // died or teleported: not walking back

	TArray<Mobs::FView> Shown;
	Mobs::Visible(Shown);
	const Mobs::FView* Target = TargetMob ? Shown.FindByPredicate([this](const Mobs::FView& Mob) { return Mob.Id == TargetMob; }) : nullptr;
	if (bAttacking && Target)
	{
		H.FoughtAt = Now;
		H.bReturning = false;
		if (!H.bSpot) { H.bSpot = true; H.Spot = Here; H.SpotMap = ActiveMapId; }
		if (const uint32 Closer = CloserMob(Shown, *Target, Own->GetActorLocation(), AttackReach, Now, [](const Mobs::FView& Mob) { return AutoFight::Takes(Mob.Id, Mob.Feet); }))
		{
			Focus(Closer, 0, true);
			return;
		}
		if (H.Mob != TargetMob || H.Tile != Here || H.Percent != Target->Percent)
		{
			H.Mob = TargetMob;
			H.Tile = Here;
			H.Percent = Target->Percent;
			H.ChangedAt = Now;
		}
		else if (Now - H.ChangedAt > 8.0)
		{
			// behind a wall, or the hero stands where fighting is not allowed: try another one
			H.Skip.Add(TargetMob, Now + 20.0);
			Focus(0, 0, false);
			return;
		}
		FVector Feet;
		bool bInRange = false;
		const int32 Skill = SkillOfHero();
		if (Skill >= 0 && Skill < UE_ARRAY_COUNT(SkillReadyAt) && SkillReadyAt[Skill] <= Now && Now - H.AskedAt > 0.5 && !bAimingGrenade
			&& GrenadeTarget(Feet, bInRange) && bInRange)
		{
			H.AskedAt = Now;                  // the server casts it at the end of the hit going on now
			Pad(ActionPad::EAction::ThrowGrenade);
		}
		return;
	}
	const UMiniMap* Map = GetGameInstance() ? GetGameInstance()->GetSubsystem<UMiniMap>() : nullptr;
	if (!H.bReturning && ((Map && Map->IsWalking()) || IsStepping()))
	{
		if (Now - H.FoughtAt > 1.0) { H.bSpot = false; }        // the player tapped the ground: that is the new spot
		return;
	}
	if (Now < H.QuietUntil) { return; }
	if (!H.bSpot) { H.bSpot = true; H.Spot = Here; H.SpotMap = ActiveMapId; }
	if (Target && !Mobs::IsFriend(TargetMob) && AutoFight::Takes(TargetMob, Target->Feet))
	{
		Focus(TargetMob, 0, true);            // the one the player tapped
		return;
	}
	AttackNext(*Own);
	if (bAttacking) { H.bReturning = false; return; }
	// nothing left: back to the spot, still looking for monsters on the way
	if (Away() <= 1) { H.bReturning = false; return; }
	if (UFunction* Order = Own->FindFunction(FName(TEXT("GridOrder"))); Order && Order->ParmsSize == 8 && Now - H.BackAt > 1.5)
	{
		H.BackAt = Now;
		H.bReturning = true;
		struct { int32 X; int32 Y; } Params{ H.Spot.X, H.Spot.Y };
		Own->ProcessEvent(Order, &Params);
	}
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
	const TCHAR* City = CityOf(GameMaps::QuestMap[FMath::Min<int32>(Quest - Quests.GetData(), UE_ARRAY_COUNT(GameMaps::QuestMap) - 1)]);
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
	FString Progress = QuestStatus == 0 ? FString::Printf(TEXT("Not taken. Talk to the vault keeper in %s to accept it."), City)
		: QuestStatus == 2 ? FString::Printf(TEXT("Done. Hand it in to the vault keeper in %s."), City) : FString::Printf(TEXT("Progress: %d / %d"), QuestProgress, QuestNeed);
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

void UServerLink::Manual(const TCHAR* Why)
{
	if (!bAuto && !AutoFight::IsOn()) { return; }
	if (AutoFight::IsOn()) { AutoFight::Toggle(); }
	StopAuto(Why);
}

void UServerLink::WalkedOnMap()
{
	Manual(TEXT("Auto off: walking by the map"));
	if (bAttacking) { Focus(0, 0, false); }
}

void UServerLink::TickAuto(double Now)
{
	if (!bAuto || Now < AutoNextAt) { return; }
	AutoNextAt = Now + 0.4;
	APawn* Own = Hero();
	const int32 Level = Hud ? Hud->Level() : 0;
	if (!Own || State != EState::Online || !TravelTo.IsEmpty() || PendingPlace || Level <= 0) { return; }
	const FQuest* Quest = QuestStatus < 3 ? CurrentQuest() : nullptr;
	if (!Quest) { StopAuto(TEXT("Auto: no quest left")); return; }
	const int32 QuestMap = GameMaps::QuestMap[FMath::Min<int32>(Quest - Quests.GetData(), UE_ARRAY_COUNT(GameMaps::QuestMap) - 1)];
	if (MobSpots::CurrentMap != QuestMap) { StopAuto(*FString::Printf(TEXT("Your quests are in %s"), CityOf(QuestMap))); return; }
	const FIntPoint KeeperTile = KeeperOf(QuestMap);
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
			if (Spot.MapId != QuestMap || Spot.Tier != 0) { continue; }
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
		if (Skill >= 0 && Skill < UE_ARRAY_COUNT(SkillReadyAt) && SkillReadyAt[Skill] <= FPlatformTime::Seconds()) { Pad(ActionPad::EAction::ThrowGrenade); }
	}
	if (!bAttacking) { AttackNext(*Own); return; }
	TArray<Mobs::FView> Shown;
	Mobs::Visible(Shown);
	const Mobs::FView* Fought = Shown.FindByPredicate([this](const Mobs::FView& Mob) { return Mob.Id == TargetMob; });
	const uint32 Closer = !Fought ? 0 : CloserMob(Shown, *Fought, Own->GetActorLocation(), AttackReach, Now, [Prefer](const Mobs::FView& Mob)
	{
		uint8 Kind = 0;
		return !Prefer || (Mobs::TypeOf(Mob.Id, Kind) && Kind == Prefer);
	});
	if (Closer) { Focus(Closer, 0, true); }
}
