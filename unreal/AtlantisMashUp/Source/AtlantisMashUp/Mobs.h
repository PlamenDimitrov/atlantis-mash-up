#pragma once

#include "CoreMinimal.h"

class AActor;
class APawn;

/**
 * The monsters near the player, as the server reports them. The client runs no monster AI: each monster is a plain
 * actor that follows the tile the server last said, plays idle, walk, attack or death, and is drawn with its name and health.
 * Ids are the server's (they start at 2^31). Models and clips: /Game/Characters/Mobs (see architecture/game-mechanics/mobs).
 */
namespace Mobs
{
	/** A hero's minion (the Medic's Skeleton Archer): the server gives them ids from here up. Never a target. */
	inline bool IsFriend(uint32 Id) { return Id >= 0xC0000000u; }
	/** One report. Own is the player's hero (only for its world). State: 0 alive, 2 dead. Percent: health 0 to 100. */
	void Seen(APawn& Own, uint32 Id, uint8 Type, FIntPoint Tile, FIntPoint Goal, uint8 Percent, uint8 State);
	/** A hit or a miss. Flags: 1 miss, 2 the target is a hero. Own is the player's hero, OwnId its id. A shot still in
	 * the air lands after Delay seconds: the number, the health bar and a death wait for it. */
	void Damage(APawn* Own, uint32 OwnId, uint32 Attacker, uint32 Target, uint32 Amount, uint8 Flags, uint8 Percent, uint8 Kind, float Delay = 0);
	/** Draws the hit of a monster (not a minion) on Target, a point in the middle of the one it strikes. Returns the seconds until it lands. */
	float Strike(APawn& Own, uint32 Attacker, const FVector& Target, bool bMiss);
	/** A monster begins a spell: it turns to At and strikes when the spell lands. */
	void Cast(uint32 Id, const FVector& At, float Seconds);
	void Tick(float DeltaTime);
	/** Where the monster with this id stands now; false when it is not shown. */
	bool LocationOf(uint32 Id, FVector& Out);
	/** A living monster as the overlay draws it: Height is where its bar goes, above Feet. */
	struct FView { uint32 Id; FVector Feet; float Height; float Radius; const TCHAR* Name; uint8 Percent; };
	void Visible(TArray<FView>& Out);
	/** A damage number or a miss that is still rising. */
	struct FNumber { FString Text; FVector Where; float Age; uint8 Kind; };      // DamageArt::EKind
	void Numbers(TArray<FNumber>& Out);
	/** The server id of the monster this actor is, or 0. */
	uint32 IdOf(const AActor* Actor);
	/** Where the monster stands (client tile). False when unknown or dead. */
	bool TileOf(uint32 Id, FIntPoint& Tile);
	/** The server's kind (mob id 1..) of a shown monster. False when unknown. */
	bool TypeOf(uint32 Id, uint8& Type);
	void Clear();
}
