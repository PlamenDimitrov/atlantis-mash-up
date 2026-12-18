#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "HeroGear.generated.h"

class APawn;
class USkeletalMeshComponent;
class UAnimInstance;

/**
 * What a hero wears. The body is the hero's head (always there); every other region is its own skeletal mesh
 * on the same skeleton, following the body's animation (a leader pose): helm, armor, gloves, pants, boots
 * and the right-hand weapon. Each region has a naked version (grade 0) and the grade 1 gear.
 *
 * Items are found by name: /Game/Items/<Hero>/SKM_<Hero>_<Slot>_G<grade>, the head as SKM_<Hero>_Head.
 * They are built by game/unreal_export/build_gear.py and imported by import_gear.py.
 *
 * A hero without these assets keeps the single mesh its Blueprint gave it.
 */
UCLASS()
class UHeroGear : public UActorComponent
{
	GENERATED_BODY()

public:
	/** Hero class: 0 rifle, 1 mage, 2 warrior, 3 medic. Costume: 0 basic leather (grade 0), 1 grade 1. */
	static void Dress(APawn& Pawn, uint8 HeroClass, uint8 Costume);

	/**
	 * Swimming swaps the hero's animation Blueprint for the shared swimming one (ABP_HeroSwim) and back to the hero's
	 * own when it stops. Called every tick for the player's hero and on every Actor message for the others.
	 */
	static void SetSwimming(APawn& Pawn, bool bSwimming);

private:
	UPROPERTY(Transient)
	TSubclassOf<UAnimInstance> LandAnim;

	void Apply(APawn& Pawn, uint8 HeroClass, uint8 Costume);

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<USkeletalMeshComponent>> Slots;
};
