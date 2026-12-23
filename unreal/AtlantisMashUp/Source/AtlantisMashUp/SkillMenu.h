#pragma once

#include "CoreMinimal.h"

struct FSlateBrush;

/**
 * The full-screen skill menu (C, or the round button above the bag), after game/inspiring images/skill menu example.jpeg.
 * It shows the tree of the hero's class (GET /game/api/skills, asked once) and what the server says is learned (HeroSkills).
 * It decides nothing: a tap on UPGRADE or RESET only asks; the server checks the points, the places before it and the gold.
 */
namespace SkillMenu
{
	enum class EAsk : uint8 { State, Upgrade, Reset };

	/** Entering the world with a hero of this class (0 rifle, 1 mage, 2 warrior, 3 medic). Ask goes to the server. */
	void Start(int32 HeroClass, TFunction<void(EAsk What, uint8 Skill)> Ask);
	/** Leaving the world: closes the menu and forgets the hero. */
	void Stop();
	/** The server's answer: ranks are 4 bits a place, from place 1 up, one number a branch. Result: 0 fine, see messages.json. */
	void SetState(int32 Level, int32 Points, const uint32 (&Branches)[3], uint8 Result);
	void Toggle();
	void Close();
	bool IsOpen();
	/** Points waiting to be spent, for the number on the round button. */
	int32 Points();

	/** A learned skill as a round button shows it; no icon: none. */
	struct FBadge { const FSlateBrush* Icon = nullptr; int32 Rank = 0; };
	/** The skill this class presses. */
	FBadge Pressed();
	/** The learned skills that are always on, at most Most: the class's own first, then the highest ranks. */
	void Passives(TArray<FBadge>& Out, int32 Most);
}
