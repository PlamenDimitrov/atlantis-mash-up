#pragma once

#include "CoreMinimal.h"
#include "Brushes/SlateDynamicImageBrush.h"

class SWidget;
class SInventoryGrid;
class SEquipmentPanel;

/**
 * The player's own screen items: a round portrait with the health and mana bars beside it, an Inventory
 * button on its right, and the inventory window (a 16 x 40 grid, the same as the server's).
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
	};

	FPlayerHud();
	~FPlayerHud();

	static constexpr int32 GridWidth = 16;
	static constexpr int32 GridHeight = 40;

	/** Called when the inventory window opens: the owner asks the server for the items. */
	TFunction<void()> OnOpenInventory;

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

private:
	struct FInfo
	{
		FString Name, Slot, HeroClass;
		int32 Grade = 0;
		int32 Width = 1, Height = 1;
		TSharedPtr<FSlateDynamicImageBrush> Thumb;
		bool bAsked = false;
	};

	void Build();
	void FetchCatalogue();
	void FetchThumb(int32 ItemId);
	void ToggleWindow();
	const FItem* WornIn(const FString& Slot) const;
	const FItem* Find(uint32 InstanceId) const;
	FText Describe() const;
	/** The tapped item (an instance id), shown in the detail panel; 0 = none. */
	uint32 Selected = 0;

	TSharedPtr<SWidget> Root;
	TSharedPtr<SWidget> Window;
	TSharedPtr<SInventoryGrid> Grid;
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
	friend class SEquipmentPanel;
};
