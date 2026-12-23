#pragma once

#include "CoreMinimal.h"

class SWidget;

/**
 * The attack buttons in the bottom right corner. The sword: tap to attack (focusing the nearest monster first when none is),
 * swipe up right for the next hero, down left for the next monster. The HERO and MOB buttons at the ends of that way do the same.
 */
namespace ActionPad
{
	/** A skill is aimed while its button is held, cast when let go on it, dropped when let go elsewhere. */
	enum class EAction : uint8 { Attack, NextHero, NextMob, AimGrenade, ThrowGrenade, DropGrenade };

	/** The hero's skill as the button shows it: Id -1 is none. */
	struct FSkill
	{
		int32 Id = -1;
		float Left = 0, Total = 0;     // cooldown in seconds: what remains, and the whole of it
	};

	/** Skill is asked while painting: the cooldown is worked out from the clock there, nothing ticks for it. */
	TSharedRef<SWidget> Create(TFunction<void(EAction)> Pressed, TFunction<FSkill()> Skill);
}
