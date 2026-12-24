#pragma once

#include "CoreMinimal.h"
#include "ActionPad.h"
#include "CombatOverlay.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "ServerLink.generated.h"

class FSocket;
class FInternetAddr;
class IWebSocket;
class SWidget;
class FPlayerHud;
class FQualityPreset;
class SEditableTextBox;
class SVerticalBox;
class ACityNpc;
namespace GameProtocol { struct FVaultItem; }
template <typename ItemType> class SComboBox;

/**
 * Debug connection to the game server on this PC: the debug menu, UDP with TCP fallback, and
 * keeping the hero in step with the server. Not part of a shipping build.
 *
 * The debug menu is one button in the top-left corner that opens a panel: a hero dropdown (the heroes
 * of the logged-in account) and two tabs, Login (connection) and Environment (camera and gait). Whether
 * it is open, the tab, the camera and the gait are kept in Saved/Config, so they survive a restart.
 *
 * It belongs to the game instance, not to a level, so the connection stays open while the hero's
 * level is loaded.
 *
 * It does not move the hero itself. It watches the hero's tile and goal (BP_TopDownCharacter),
 * sends them when they change, and puts the hero back when the server disagrees.
 */
UCLASS()
class UServerLink : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override { return !IsTemplate(); }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UServerLink, STATGROUP_Tickables); }
	bool IsClientScreen() const;
	bool CanTravel() const;
	bool TravelToMap(uint8 MapId);
	void InteractWith(ACityNpc& Npc);

private:
	enum class EState : uint8 { Offline, LoggingIn, Choosing, TryingUdp, TryingTcp, Online };

	struct FHeroEntry
	{
		uint32 Id = 0;
		int32 Slot = 0, Level = 1, MapId = 1;
		FString Name, Class;
	};

	void BuildPanel();
	void KeepPanelOnScreen();
	void RebuildHeroList();
	void OpenClient();
	void TickClientScreen();
	void RebuildClientRoster();
	TSharedRef<SWidget> BuildClientScreen();
	void CloseClientScreen();
	TSharedRef<SWidget> BuildLoginTab();
	TSharedRef<SWidget> BuildEnvironmentTab();
	TSharedRef<SWidget> BuildHeroTab();
	/** Aim on or off, on the player's hero (the ToggleAim and bIsAiming of BP_TopDownCharacter). */
	void ToggleAim() const;
	bool IsAiming() const;
	/** Debug: asks the server to move the hero to a map and tile (server tile numbers, 0 to 255). */
	void SendTeleport();
	void SaveSettings() const;
	/** Puts the stored zoom, rotation and tilt on the hero's camera arm. */
	void ApplyCamera();
	void ResetCamera();
	/** Sets the hero's step speed from the chosen gait (running, or half of it for walking). */
	void ApplySpeed() const;
	/** Puts the gear the server reports on the own hero. */
	void ApplyGear();
	/** Wanted 0 only lists the characters; otherwise that character enters the world. */
	void Login(uint32 Wanted);
	void ChooseHero(uint32 Id);
	void Disconnect(const FString& Why);
	/** Forgets the saved account and goes back to the top map. */
	void Logout();
	/** Once per Play: logs in with the saved account and enters its first hero. */
	void AutoLogin();
	void OnLogin(const FString& Body, int32 Code, uint32 Wanted);
	void StartUdp();
	void StartTcp();
	void CloseTransports();
	void SendEnter();
	void Send(const TArray<uint8>& Message);
	void Receive(const uint8* Data, int32 Length);
	void SendMove(int32 FromX, int32 FromY, int32 GoalX, int32 GoalY);
	void Follow(double Now);
	/** Click a monster to attack it; walks the hero into range. */
	void FightInput(double Now);
	void PlaceHero(int32 TileX, int32 TileY);
	void SetStatus(const FString& Text) { Status = Text; }

	UWorld* World() const;
	FString LevelName() const;
	APawn* Hero() const;
	bool ReadTile(const TCHAR* Name, int32& Out) const;
	bool ReadNumber(const TCHAR* Name, double& Out) const;
	void WriteNumber(const TCHAR* Name, double Value) const;
	void WriteTile(const TCHAR* Name, int32 Value) const;
	bool IsStepping() const;

	EState State = EState::Offline;
	FString Status = TEXT("Not connected");
	TSharedPtr<SWidget> Panel;
	/** Health and mana, the Inventory button and the inventory window. */
	TSharedPtr<FPlayerHud> Hud;
	double LastInventoryAsk = 0;
	TSharedPtr<SEditableTextBox> UsernameBox, PasswordBox;
	TSharedPtr<SEditableTextBox> ClientAccount, ClientPassword;
	TSharedPtr<SVerticalBox> ClientRoster;
	TSharedPtr<SWidget> ClientScreen;
	TWeakObjectPtr<UWorld> ClientScreenWorld;
	bool bClientMode = false;
	bool bClientEntering = false;
	/** The character marked on the selection page; Enter world takes it. */
	uint32 ClientPick = 0;
	void EnterWorld();
	bool bClientMenuTravel = false;
	bool bClientScreenAttached = false;
	uint8 ActiveMapId = 0;
	uint8 RequestedMap = 0;
	double MapRequestedAt = 0, MapLastSent = 0;
	void SendMapTravel();
	void TickCity(double Now);
	void CloseDialogue();
	void AskVault(uint32 InstanceId = 0, bool bDeposit = false);
	void ReceiveVault(const GameProtocol::FVaultItem& Entry);
	void PopulateVault();
	TWeakObjectPtr<UWorld> NpcWorld;
	TWeakObjectPtr<ACityNpc> DialogueNpc;
	TSharedPtr<SWidget> DialogueWidget;
	TSharedPtr<SVerticalBox> VaultBag, VaultStorage;
	FText VaultStatus;
	struct FVaultEntry { uint32 Id = 0; uint16 Item = 0, Quantity = 0; bool bStored = false, bRare = false; uint8 Plus = 0; };
	TArray<FVaultEntry> VaultEntries;

	/** The quest lines, as the login answer lists them, and where this hero is in its own (the Quest message). */
	struct FQuest
	{
		FString HeroClass, Title, Description, Reward, Kind, MobName, Region;
		int32 Step = 0, MobId = 0, Need = 0, TargetX = 0, TargetY = 0, MinLevel = 1;   // target: server tile
	};
	TArray<FQuest> Quests;
	int32 QuestStep = 0, QuestStatus = 3, QuestProgress = 0, QuestNeed = 0, QuestTotal = 0;
	const FQuest* CurrentQuest() const;
	FText QuestTracker() const;
	TSharedRef<class SWidget> BuildQuestBox();
	void AskQuest(int32 Action);

public:
	// The quest panel under the minimap (MiniMap.cpp) and auto mode (ServerAuto.cpp).
	bool HasQuestLine() const { return State == EState::Online && QuestTotal > 0; }
	FText QuestLabel() const;
	FText QuestInfoText() const;
	void ShowQuestInfo();
	void CloseQuestInfo();
	bool IsAuto() const { return bAuto; }
	void SetAuto(bool bOn);
	/** The player takes over: auto attack and the quest auto both go off. */
	void Manual(const TCHAR* Why);
	/** The player sent the hero somewhere on the map: Manual, and a fight that is going on ends, or it would pull him back. */
	void WalkedOnMap();
private:
	void StopAuto(const TCHAR* Why);
	void TickAuto(double Now);
	void TickFight(double Now);      // auto attack (AutoFight in ServerAuto.h)
	bool bAuto = false;
	FString AutoNote;
	double AutoNextAt = 0, AutoOrderAt = 0, AutoAskedAt = 0;
	int32 AutoDeaths = 0, AutoStuck = 0;
	FIntPoint AutoGoal = FIntPoint(MAX_int32, MAX_int32), AutoOrderFrom = FIntPoint::ZeroValue;
	uint8 AutoPrefer = 0;          // the monster kind the quest wants, 0 for any
	TSharedPtr<SWidget> QuestInfoWidget;
	TBitArray<> VaultReceived;
	uint32 VaultRequest = 0;
	TArray<uint8> VaultPacket;
	double VaultSentAt = 0, VaultStartedAt = 0;
	bool bNpcTouchDown = false;
	TArray<TSharedPtr<uint32>> HeroOptions;
	TSharedPtr<SComboBox<TSharedPtr<uint32>>> HeroCombo;
	/** The development quality presets (the button under the debug menu), and the pawn they were last applied to. */
	TSharedPtr<FQualityPreset> Quality;
	TArray<TSharedPtr<FString>> LodChoices;   // the Quality tab's model detail list
	TWeakObjectPtr<APawn> QualityPawn;
	uint32 QualityOthers = 0;      // OtherHeroes::Revision at the last refresh
	void RefreshQuality();
	/** Saved settings of the debug menu. */
	bool bExpanded = false;
	int32 Tab = 0;                 // 0 Login, 1 Environment, 2 Hero
	int32 TeleMap = 2;             // map id for the Teleport button (1 LandCity, 2 WaterCity1, 3 Dungeon)
	int32 TeleX = 43;              // server tile
	int32 TeleY = 46;
	float Zoom = 100.f;            // percent: 85..400
	float Yaw = 45.f;              // degrees around the hero
	float Tilt = 50.f;             // degrees looking down: 15..85
	uint8 Gait = 0;                // the player's choice on a map without zones: 0 running, 1 walking (half the speed)
	uint8 ServerGait = 0;          // what the server says the hero moves at: 0 running, 1 walking, 2 swimming (WaterCity zones)
	uint32 Gear = 0;               // what the hero wears, as the server says (see HeroGear.h)
	uint8 Rare = 0;                // which of it is rare
	TWeakObjectPtr<APawn> CameraPawn;
	TWeakObjectPtr<UWorld> PanelWorld;
	TArray<FHeroEntry> Heroes;
	/** Set while the hero's level is loading. */
	FString TravelTo;
	uint8 HeroClass = 0;
	bool bForceTcp = false;
	bool bAutoTried = false;
	/** The next login enters the account's first hero without asking. */
	bool bPickFirst = false;
	/** Raised on every connect and disconnect, so late answers from an old attempt are ignored. */
	uint32 Attempt = 0;

	uint64 SessionKey = 0;
	uint32 HeroId = 0;
	int32 UdpPort = 0;
	FString HeroName;

	FSocket* Udp = nullptr;
	TSharedPtr<FInternetAddr> UdpServer;
	TSharedPtr<IWebSocket> Tcp;
	TArray<uint8> TcpBuffer;

	double StateSince = 0, LastHeard = 0, LastEnter = 0, LastPing = 0, LastMoveSent = 0, IdleSince = 0;
	uint16 Seq = 0;
	bool bMoveUnacked = false;
	TArray<uint8> LastMove;
	FIntPoint SentGoal = FIntPoint::ZeroValue;
	uint8 SentGait = 0;
	TOptional<FIntPoint> PendingPlace;
	/** Health bars, rings and the focused monster, drawn over the game. */
	void KeepOverlayOnScreen();
	TSharedPtr<CombatOverlay::FState> Fight;
	TSharedPtr<SWidget> Overlay;
	TWeakObjectPtr<UWorld> OverlayWorld;
	void SendAttack(uint32 Mob);
	/** Focuses a monster or a hero (server ids, 0 for none); bAttack makes the hero go for the monster. */
	void AttackNext(const APawn& Own);   // the nearest monster (of the quest's kind in auto mode)
	void Focus(uint32 Mob, uint32 Other, bool bAttack);
	void Pad(ActionPad::EAction Action);
	/** The monster a grenade would go to: the focused one, else the nearest in reach. 0 when there is none. */
	uint32 GrenadeTarget(FVector& OutFeet, bool& bOutInRange) const;
	/** The hero's skill (its server id), and when each may be used again, as the server said (SkillCooldown). */
	int32 SkillOfHero() const;
	double SkillReadyAt[5] = { 0, 0, 0, 0, 0 };
	float SkillCooldown[5] = { 0, 0, 0, 0, 0 };
	/** True while the skill button is held: the landing area is shown. */
	bool bAimingGrenade = false;
	TSharedPtr<SWidget> PadWidget;
	/** The focused monster and hero (server ids), 0 for none, and whether the monster is being attacked. */
	uint32 TargetMob = 0, TargetHero = 0;
	bool bAttacking = false;
	/** Attack range in tiles and attack speed (100 is the base), as the server says. */
	int32 AttackReach = 1, AttackSpeed = 100;
	/** True while the hero's weapon is raised because it is attacking. */
	bool bAimRaised = false;
	double LastChase = 0;
};
