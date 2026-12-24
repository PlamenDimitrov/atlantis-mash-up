#pragma once

#include "CoreMinimal.h"

struct FSlateBrush;

/**
 * What monsters cast (MobCast) and what it leaves on the player's hero (Debuff), as the server told it. The client only shows it:
 * the marks on the ground (CombatOverlay), the signs beside the passives (ActionPad); a held or slowed hero also walks that way
 * here, so that it does not run ahead of the server and get pulled back.
 */
namespace MobSpells
{
	/** The numbers of the Debuff message. */
	enum EEffect : uint8 { Strike, Poison, Burn, Bleed, Stun, Root, Slow, Sunder, EffectCount };

	/** A spell on its way. Shape: 1 circle at At, 2 ring round From, 3 line, 4 cone from From towards At. Size in cm; Wide: cm of a line, degrees of a cone. */
	struct FCast { uint32 Mob; int32 Shape; FVector From, At; float Size, Wide; uint8 Effect; double Born, Lands; };
	void Begin(const FCast& Cast);
	/** The marks to draw now. They stay a moment after they landed; a dead monster's go at once. */
	const TArray<FCast>& Casts();
	constexpr double FlashSeconds = 0.25;

	struct FDebuff { uint8 Effect = 0; int32 Spell = 0, Value = 0; double Until = 0; float Total = 0; };
	/** Ms 0: it is over. True when the hero did not have it before. */
	bool SetDebuff(uint8 Effect, int32 Spell, int32 Value, uint32 Ms);
	/** Those still running, the one that ends last first. */
	void Debuffs(TArray<FDebuff>& Out);
	/** Stunned or rooted: the hero cannot walk. */
	bool Held();
	/** The part of its speed a slowed hero has left. */
	float Pace();
	void Clear();

	const FSlateBrush* Icon(uint8 Effect);
	FLinearColor Color(uint8 Effect);
	/** POISONED, STUNNED ... */
	const TCHAR* Name(uint8 Effect);
}
