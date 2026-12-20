#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"

class APlayerController;
class SWidget;

/**
 * The fight drawn over the game: the hero's health bar, a small name over a health bar on every monster, a green ring on the
 * one under the cursor (thicker on the focused one), the focused monster's name and health near the top, and damage numbers.
 */
namespace CombatOverlay
{
	/** What the server link fills in; the widget reads it every frame. */
	struct FState
	{
		TWeakObjectPtr<APlayerController> Controller;
		uint32 Hover = 0, Target = 0;           // monster ids, 0 for none
		uint32 HoverHero = 0, TargetHero = 0;   // other heroes, 0 for none
		uint32 HeroHp = 0, HeroMaxHp = 0;
		/** Where a skill held on its button would land; radius 0: none held. */
		FVector AimAt = FVector::ZeroVector;
		float AimRadius = 0;
		bool bAimInRange = false;
	};

	TSharedRef<SWidget> Create(const TSharedRef<FState>& State);
}
