#pragma once

#include "CoreMinimal.h"
#include "Amount.h"
#include "Containers/Ticker.h"
#include "Brushes/SlateDynamicImageBrush.h"

class SWidget;
class SInventoryGrid;
class SEquipmentPanel;
class FHeroPreview;

/**
 * The player's own screen items: the health bar in the middle of the bottom edge, a round inventory button
 * above the attack buttons, and the inventory window (a 16 x 40 grid, the same as the server's).
 *
 * It only shows what the server sent (Vitals, InventoryItem) and what the server's public item list says
 * (names, sizes, little pictures). It decides nothing: moving, wearing and giving items stay on the server.
 * Plain class held by UServerLink; not a UObject.
 */
class FPlayerHud : public TSharedFromThis<FPlayerHud>
{
public:
	struct FItem
	{
		uint32 InstanceId = 0;   // this one item's own id in the whole game
		int32 Id = 0, X = 255, Y = 255, Quantity = 1;
		bool bEquipped = false;
		bool bSecondHand = false; // worn in the second hand: the Warrior's second sword
		bool bRare = false;      // half as much again damage and armor, shown in blue
		int32 Plus = 0;          // the upgrade level, shown as +N
		int32 Fails = 0;         // failed upgrades since the last safe level
	};

	FPlayerHud();
	~FPlayerHud();

	static constexpr int32 GridWidth = 7;
	static constexpr int32 GridHeight = 92;

	/** Called when the inventory window opens: the owner asks the server for the items. */
	TFunction<void()> OnOpenInventory;

	/** The player moved an item to a cell, or put one on or took it off. The server decides. */
	TFunction<void(uint32 InstanceId, int32 X, int32 Y)> OnMoveItem;
	/** How: 0 off, 1 on, 2 on in the second hand (only the Warrior's swords go there). */
	TFunction<void(uint32 InstanceId, uint8 How)> OnEquipItem;
	/** 0: take everything off, 1: put the best item of each place on, both at once (test helpers). */
	TFunction<void(uint8 Action)> OnEquipAll;

	/** One attempt to upgrade an item (Plus and Fails as shown), and moving a level to another piece. */
	TFunction<void(uint32 InstanceId, uint8 Plus, uint8 Fails)> OnUpgrade;
	TFunction<void(uint32 FromId, uint32 ToId)> OnMoveUpgrade;
	/** How it ended (the UpgradeResult message). */
	void SetUpgradeResult(uint32 InstanceId, uint8 Result, uint8 Plus, uint8 Fails);

	/** Damage and armor with what is worn, shown in the top left corner. */
	void SetStats(uint32 NewDmgMin, uint32 NewDmg, uint32 NewArmor) { DmgMin = NewDmgMin; Dmg = NewDmg; Armor = NewArmor; }

	void SetGold(uint32 NewGold) { Gold = NewGold; }

	/** The quest being done, in the top left corner; empty for none. */
	void SetQuest(const FText& New) { QuestLine = New; }

	/** Level, experience and attributes, as the server says (the Progress message). */
	struct FProgress { int32 Level = 0; uint32 Exp = 0, ExpNext = 0; int32 Attribute[3] = { 0, 0, 0 }; int32 Points = 0; int32 Chance[3] = { 0, 0, 0 }; };      // Chance: double, true strike, fatal, in hundredths of a percent
	void SetProgress(const FProgress& New) { Progress = New; }
	int32 Level() const { return Progress.Level; }
	const FProgress& GetProgress() const { return Progress; }
	FText ItemName(int32 Id) const;
	/** Gear (a grade above 0, not a potion): what can be recycled. */
	bool IsGear(int32 Id) const { const FInfo* Entry = Info.Find(Id); return Entry && Entry->Grade > 0 && Entry->Slot != TEXT("POTION") && Entry->Slot != TEXT("UPGRADE"); }
	bool IsStone(int32 Id) const { const FInfo* Entry = Info.Find(Id); return Entry && Entry->Slot == TEXT("UPGRADE"); }

	/** The stats window opened; the player spent points (attribute 0 strength, 1 agility, 2 energy). */
	TFunction<void()> OnOpenStats;
	/** Logout from the settings menu: the owner goes to the login page. */
	TFunction<void()> OnLogout;
	TFunction<void(int32 Attribute, int32 Count)> OnAddStat;

	/** Puts the widgets on the screen (once per level: loading a level clears the screen). */
	void Attach();
	void Detach();
	void SetVitals(uint32 Hp, uint32 MaxHp, uint32 Mana, uint32 MaxMana);
	void SetHero(const FString& Name, const FString& HeroClass);
	/** One message of the item list (numbered Index of Count). The list is complete when all of them came. */
	void AddItem(int32 Index, int32 Count, const FItem& Item);
	/** True while the window is open and the list is not complete, so the owner asks again (UDP can lose a message). */
	bool NeedsInventory() const;
	void Hide();
	/** Opens the bag, or closes it when it is open (the B key). */
	void ToggleBag() { ToggleWindow(); }
	/** Opens the stats window, or closes it (the V key). */
	void ToggleStatsKey() { ToggleStats(); }
#if !UE_BUILD_SHIPPING
	/** Developer picture of the bag without Play (Atlantis.BagShot). */
	static void Shot(const TArray<FString>& Args);
#endif

	/** What the hero wears (class, grades worn, rare bits): the picture of the hero in the inventory window shows it. */
	void SetLook(uint8 HeroClass, uint32 Gear, uint8 Rare);

private:
	struct FInfo
	{
		FString Name, Slot, HeroClass;
		int32 Grade = 0, Dmg = 0, Armor = 0;
		int32 Width = 1, Height = 1;
		TSharedPtr<FSlateDynamicImageBrush> Thumb;
		bool bAsked = false;
	};

	/** What one level costs and its chance, from the server (/game/api/upgrades); the first is level 1. */
	struct FStep { int32 Stones = 1, Gold = 0, Chance = 0, SureAfter = 0; };
	TArray<FStep> Steps;
	bool bUpgrade = false;          // the upgrade window is open, for the selected item
	double UpgradeAsked = 0;        // waiting for the answer since then
	FString UpgradeNote;
	FLinearColor UpgradeColor = FLinearColor::White;
	TSharedRef<SWidget> BuildUpgradeWindow();
	void OpenUpgrade(const FString& Note = FString());
	/** The next step of an item, null at its cap. */
	const FStep* NextStep(const FItem& Item) const;
	/** The stone that upgrades an item, and how many are in the bag. */
	int32 StoneOf(int32 ItemId) const;
	int32 StonesFor(int32 ItemId) const;
	/** The piece of the same class and slot with the highest level this item could take over; null for none. */
	const FItem* HigherPiece(const FItem& Item) const;
	FString FullName(const FItem& Item) const;
public:
	FString DamageRange() const { return Amount(DmgMin) + TEXT(" - ") + Amount(Dmg); }
private:

	void Build();
	void FetchCatalogue();
	void FetchThumb(int32 ItemId);
	void FetchSteps();
	void ToggleWindow();
	void ToggleStats();
	TSharedRef<SWidget> BuildStatsWindow();
	FProgress Progress;
	FText QuestLine;
	bool bStats = false;
	bool bSettings = false;
	const FItem* WornIn(const FString& Slot) const;
	const FItem* Find(uint32 InstanceId) const;
	FText Describe() const;
	/** Whether the item would lie inside the grid on free cells with its top left corner there. */
	bool FitsAt(uint32 InstanceId, int32 X, int32 Y) const;
	void MoveTo(uint32 InstanceId, int32 X, int32 Y);
	/** Puts a backpack item on, or takes a worn one off. */
	/** 0 off, 1 on, 2 on in the second hand. */
	void Wear(uint32 InstanceId, uint8 How);
	bool CanWear(uint32 InstanceId) const;
	/** Test helpers of the inventory window: everything off, or the best item of each place on. */
	void UnequipAll();
	void EquipBest();
	/** The hero's picture in the inventory window: opens with the window, closes with it, and is drawn only when something changes. */
	void PreviewOpen();
	void PreviewClose();
	void PreviewView();
	TSharedPtr<FHeroPreview> Preview;
	/** The wheel turns the hero smoothly towards PreviewGoal; the ticker runs only while it still moves. */
	void PreviewSpin(float Degrees);
	FTSTicker::FDelegateHandle SpinHandle;
	float PreviewGoal = 0.f;
	float PreviewTurn = 0.f, PreviewTilt = 4.f, PreviewZoom = 0.26f;
	uint8 LookClass = 0, LookRare = 0;
	uint32 LookGear = 0;
	bool bLook = false;
	/** The items are about to change on the server: ask for them again until the whole list is back. */
	void Refresh();
	/** The item picked up with the Move button: the next tap on the grid puts it there. 0 = none. */
	uint32 Moving = 0;
	uint32 DmgMin = 0, Dmg = 0, Armor = 0, Gold = 0;
	/** The tapped item (an instance id), shown in the detail panel; 0 = none. */
	uint32 Selected = 0;

	TSharedPtr<SWidget> Root;
	TSharedPtr<SWidget> Window;
	TSharedPtr<SInventoryGrid> Grid;
	TSharedPtr<SEquipmentPanel> Doll;
	TWeakObjectPtr<UWorld> AttachedTo;

	uint32 Hp = 0, MaxHp = 0, Mana = 0, MaxMana = 0;
	FString HeroName, ClassName;
	bool bOpen = false;
	bool bCatalogueAsked = false;
	double OpenedAt = 0;

	TMap<int32, FInfo> Info;
	TArray<FItem> Items;
	TArray<bool> Got;

	friend class SInventoryGrid;
	friend class SBagButton;
	friend class SEquipmentPanel;
	friend class SStatBox;
	friend class SStatsButton;
	friend class SSettingsButton;
	friend class SHeroPreviewView;
};
