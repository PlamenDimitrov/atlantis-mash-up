#pragma once

// Auto mode, quest label and quest info are members of UServerLink (see ServerLink.h), written in ServerAuto.cpp.
#include "CoreMinimal.h"
#include "ActionPad.h"

class APlayerController;

/**
 * Auto attack: the AUTO button beside the bag, or Z, to farm a spot. The spot is where the hero stood when it was switched on, or
 * where the player walked him since. He goes to the nearest monster within Range tiles of the spot, (changing to a clearly closer one on the way), attacks it, casts every spell
 * that is ready, and comes back when nothing is left. Quest auto (UServerLink::SetAuto) is something else: neither switches the
 * other, and while the quest one runs this one waits. The server decides each hit and lets a hero do one thing at a time.
 */
namespace AutoFight
{
	/** At zoom 85, the furthest, one sees 7 tiles ahead and to the sides and 12 in the corners. Functions: Live Coding keeps old constants. */
	inline int32 Least() { return 1; }
	inline int32 Most() { return 10; }
	bool IsOn();
	void Toggle();
	/** In tiles, kept on this device (settings menu). */
	int32 Range();
	void SetRange(int32 Tiles);
	/** A monster it may pick: near enough to the spot, and not one that just could not be reached or hurt. */
	bool Takes(uint32 Mob, const FVector& Feet);
	/** The monster auto picked last by itself: only that one is given up for a closer one, never one the player tapped. */
	uint32& Chosen();
}

/** The joystick or WASD is moving the hero. */
bool WalkedByHand(const APlayerController& Controller);
