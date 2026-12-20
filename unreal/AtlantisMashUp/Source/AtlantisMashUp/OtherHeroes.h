#pragma once

#include "CoreMinimal.h"

class APawn;

/**
 * The other heroes near the player, as the server reports them. Each is a second copy of the hero
 * character that nobody controls: it is given the same walk orders and walks them itself.
 */
namespace OtherHeroes
{
	/** One report about a hero: it appears, walks towards its goal, and wears what the server says. */
	void Seen(APawn& Own, uint32 Id, uint16 Seq, uint8 HeroClass, FIntPoint Tile, FIntPoint Goal, uint8 Gait, uint32 Gear, uint8 Rare);
	/** Removes the ones the server has stopped mentioning. */
	void Tick();
	/** A shown hero, for picking and focusing: where its feet are and its class (0 rifle, 1 mage, 2 warrior, 3 medic). */
	struct FView { uint32 Id; FVector Location; FVector Feet; uint8 HeroClass; };
	void Visible(TArray<FView>& Out);
	/** The shown heroes' pawns, and a number that changes when one appears, leaves or changes clothes. */
	void Pawns(TArray<APawn*>& Out);
	uint32 Revision();
	/** The shown hero with this id, or null. */
	APawn* Find(uint32 Id);
	/** Whether another hero stands on the tile (two heroes never share one; monsters do not count). */
	bool Occupies(const UWorld* World, int32 X, int32 Y);
	void Remove(uint32 Id);
	void Clear();
}
