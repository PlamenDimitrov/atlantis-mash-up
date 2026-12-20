#pragma once

#include "CoreMinimal.h"

class SWidget;

/**
 * The attack buttons in the bottom right corner. The sword: tap to attack (focusing the nearest monster first when none is),
 * swipe up for the next hero, swipe down for the next monster. The two small buttons under it do the same as the swipes.
 */
namespace ActionPad
{
	/** A skill is aimed while its button is held, cast when let go on it, dropped when let go elsewhere. */
	enum class EAction : uint8 { Attack, NextHero, NextMob, AimGrenade, ThrowGrenade, DropGrenade };

	/** The hero's skill as the button shows it: Id -1 is none, 3 (splash) goes by itself and is not pressed. */
	struct FSkill
	{
		int32 Id = -1;
		float Left = 0, Total = 0;     // cooldown in seconds: what remains, and the whole of it
	};

	/** Skill is asked while painting: the cooldown is worked out from the clock there, nothing ticks for it. */
	TSharedRef<SWidget> Create(TFunction<void(EAction)> Pressed, TFunction<FSkill()> Skill);
}
