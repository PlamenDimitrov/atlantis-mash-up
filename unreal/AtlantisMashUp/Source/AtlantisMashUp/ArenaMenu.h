#pragma once

#include "CoreMinimal.h"

struct FSlateBrush;
namespace GameProtocol { struct FArenaState; }

/**
 * The events window (a tab for each event; EVENTS in the menu left of the minimap) and Arena EXP: join, leave, the result, and the strip at the top with the
 * wave and the time. The server decides everything and tells it with ArenaState; between two messages the seconds run down here.
 */
namespace ArenaMenu
{
	/** Ask: 0 how it stands, 1 join, 2 leave. */
	void Start(TFunction<void(uint8 Ask)> Ask);
	/** What the server told. Returns a short call for the player when something new begins ("WAVE 3"), else nothing. */
	FString Told(const GameProtocol::FArenaState& State);
	/** Puts the strip on the screen again after a level change; closes the window. */
	void Attach();
	void Stop();
	void Toggle();
	void Close();
	const FSlateBrush* Mark();
	/** Seconds until the start while a lobby of the hero's level is open, else 0. */
	int32 LobbySeconds();
}
