#pragma once

#include "CoreMinimal.h"

class APawn;

/**
 * What a hero's attack looks like until there are attack clips: the hero turns to the target and raises the weapon (the
 * aim pose), its body kicks back (lunges forward for a sword), and a ranged shot draws a quick line to the target.
 */
namespace HeroFx
{
	/** A shot still in the air, for the overlay. */
	struct FShot { FVector From, To; float Age; bool bHeavy, bHostile; };

	/** A grenade: in the air while Age is below 0, then bursting while Age goes from 0 to 1. */
	struct FGrenade { FVector From, To; float Flight, Age; float Radius; };

	/** How long the picked coins take to reach the hero; the server adds the gold at the end of it. */
	constexpr float GoldFlySeconds = 0.4f;

	/** One coin of a drop: where its middle is now. On the floor it is drawn flat. */
	struct FCoin { FVector At; bool bOnFloor; };
	/** A drop: its coins, and the "+N gold" text once it has been picked up (Text 0 to 1, else below 0). */
	struct FGold { TArray<FCoin> Coins; uint32 Amount; FVector Over; float Text; };

	/** Coins burst out of At and land, lie there, and after PickSeconds fly to the hero. */
	void DropGold(APawn& Hero, const FVector& At, uint32 Amount, float PickSeconds);
	void Golds(TArray<FGold>& Out);

	/** An upgrade stone jumps out of At, lies there glowing, and flies to the hero; then the note rises. */
	struct FStone { FVector At; bool bArmor; float Lying; };      // Lying: seconds on the ground, below 0 in the air
	void DropStone(APawn& Hero, const FVector& At, bool bArmor, const FString& Note);
	void Stones(TArray<FStone>& Out);

	/** A short text rising above the hero (experience, a level up). Age goes from 0 to 1. */
	struct FNote { FVector Where; FString Text; FLinearColor Color; float Age; };
	void Note(APawn& Hero, const FString& Text, const FLinearColor& Color, float Higher);
	void Notes(TArray<FNote>& Out);

	/** A skill's picture over an area: 1 riptide swirl, 2 drone ripple, 4 a boss's water splash, 5 the trail of a sword cut
	 * from From towards To (radius below 0: from left to right). Age goes from 0 to 1. */
	struct FArea { int32 Kind; FVector From, To; float Radius, Since, Age; };
	void Area(int32 Kind, const FVector& From, const FVector& To, float Radius);
	void Areas(TArray<FArea>& Out);

	/** Throws from From; it lands on To after Seconds and bursts over Radius cm. */
	void Throw(const FVector& From, const FVector& To, float Seconds, float Radius);
	void Grenades(TArray<FGrenade>& Out);
	/** A heavy shot (the revolver) draws a thicker line. Without bStreak the shot itself is drawn elsewhere (ShotFx). */
	void Shoot(APawn& Hero, const FVector& Target, bool bRanged, bool bHeavy = false, bool bStreak = true);
	/** A monster's shot: the same streak, in its own colour. */
	void Bolt(const FVector& From, const FVector& To);
	/** Raises or lowers the weapon (the hero Blueprint's aim pose). */
	void Aim(APawn& Hero, bool bAim);
	void Tick();
	void Shots(TArray<FShot>& Out);
	void Clear();
}
