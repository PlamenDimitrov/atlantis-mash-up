#pragma once

#include "CoreMinimal.h"

class APawn;

/**
 * The other heroes near the player, as the server reports them. Each is a second copy of the hero
 * character that nobody controls: it is given the same walk orders and walks them itself.
 */
namespace OtherHeroes
{
	/** One report about one hero, in client tiles. Own is the player's hero, used as the pattern. */
	/** Gait: 0 running, 1 walking (half the speed). */
	void Seen(APawn& Own, uint32 Id, uint16 Seq, uint8 HeroClass, FIntPoint Tile, FIntPoint Goal, uint8 Gait, uint8 Costume);
	/** Puts every hero shown into the costume (0 leather, 1 grade 1). */
	void Dress(uint8 Costume);
	/** Removes the ones the server has stopped mentioning. */
	void Tick();
	void Remove(uint32 Id);
	void Clear();
}
