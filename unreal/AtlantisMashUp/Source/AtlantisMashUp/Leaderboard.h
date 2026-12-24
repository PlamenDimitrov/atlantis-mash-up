#pragma once

#include "CoreMinimal.h"

struct FSlateBrush;

/**
 * The leaderboard (RANKS in the menu left of the minimap): the strongest heroes by Power, all or of one class, and the own
 * place. The server works everything out (GET /game/api/leaderboard).
 */
namespace Leaderboard
{
	/** Who is playing: his row is marked and always shown at the bottom. */
	void SetHero(uint32 Id);
	void Toggle();
	void Close();
	const FSlateBrush* Mark();
}
