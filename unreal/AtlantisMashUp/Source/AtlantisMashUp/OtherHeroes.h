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
	void Seen(APawn& Own, uint32 Id, uint16 Seq, uint8 HeroClass, FIntPoint Tile, FIntPoint Goal);
	/** Removes the ones the server has stopped mentioning. */
	void Tick();
	void Remove(uint32 Id);
	void Clear();
}
