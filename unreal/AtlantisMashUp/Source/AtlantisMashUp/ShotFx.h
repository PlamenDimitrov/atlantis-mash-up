#pragma once

#include "CoreMinimal.h"

class APawn;

/**
 * Shots that are little 3D things rather than a line on the screen, one style a weapon. The Rifle hero's water rifle: a
 * see-through bubble flies from the muzzle, splashes where it lands, and small bubbles rise around the one who shot. Its
 * slingshot: a stone in a low arc, then dust and chips. Looks only: the server has already decided the hit. All of it is
 * a few sets of instanced spheres, so a fight costs that many draw calls.
 */
namespace ShotFx
{
	/** Fires at Target and returns the seconds until it lands, for the damage number and the death to wait that long. */
	float Water(APawn& Shooter, const FVector& Muzzle, const FVector& Target, bool bMiss);
	/** A slingshot stone from the pouch, leaving after Release seconds (the draw). Returns the seconds until it lands. */
	float Stone(APawn& Shooter, const FVector& Pouch, const FVector& Target, bool bMiss, float Release);
	/** The Attack Drone's shot: a small bright bolt. Returns the seconds until it lands. */
	float Zap(APawn& Shooter, const FVector& From, const FVector& Target, bool bMiss);
	void Tick();
	void Clear();
}
