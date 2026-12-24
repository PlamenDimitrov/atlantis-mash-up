#pragma once

#include "CoreMinimal.h"

struct FSlateBrush;

/**
 * The full-screen book of the monsters (BOSSES in the menu left of the minimap): tabs for bosses, elites and mobs, the maps at the
 * left, the monsters of the map with their pictures, and at the right the chosen one with its numbers and spells.
 * Everything is told by the server (GET /game/api/monsters); pictures: build_boss_book_art.py.
 */
namespace BossBook
{
	/** Opens it on the hero's map, or on the monster that has this spell. */
	void Open(int32 Spell = 0);
	void Toggle();
	void Close();
	bool IsOpen();
	/** The mark of the maps: 0 mob, 1 elite, 2 boss. Null when the picture is missing. */
	const FSlateBrush* Mark(int32 Tier);
}
