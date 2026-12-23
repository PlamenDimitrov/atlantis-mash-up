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
	/** The Medic's beam from one point to another: it stands for a second and fades away. */
	void Beam(APawn& Own, const FVector& From, const FVector& To, float Delay = 0.f);
	/** How a monster's hit looks, by its kind (see Breeds in Mobs.cpp). The first ones strike from near, the others throw something. */
	enum class EStrike : uint8 { None, Dagger, Sword, Axe, Claws, FireBite, RockPound, ClubPound, RootPound, Leaves, Spear, Boulder, LavaBoulder, FireBreath, WaterJet, Bite, Shock, Spines };
	/** A monster strikes: From its middle, Target the middle of the one it hits, Size its scale. Contact: seconds until its clip hits or
	 * lets go. Returns the seconds until it lands. A miss is thrown past the target or cuts the air without the burst. */
	float Strike(APawn& Own, EStrike Style, const FVector& From, const FVector& Target, bool bMiss, float Size, float Contact);
	/** One small bubble that leaves At and floats up, for the water staff. Nothing on the Flat and Low presets. */
	void Bubble(UWorld& World, const FVector& At);
	/** A drop that falls from At and splashes on the floor at height FloorZ, for the water sword. Nothing on Flat and Low. */
	void Drip(UWorld& World, const FVector& At, double FloorZ);
	/** A drop thrown off a swung water sword. Nothing on Flat and Low. */
	void Spray(UWorld& World, const FVector& At, const FVector& Velocity);
	void Tick();
	void Clear();
}
