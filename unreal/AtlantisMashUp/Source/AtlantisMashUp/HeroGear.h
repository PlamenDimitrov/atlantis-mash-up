#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/TimerHandle.h"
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
	/**
	 * Hero class: 0 rifle, 1 mage, 2 warrior, 3 medic. Gear, as the server says: the grade worn in each place, 4 bits each
	 * from the lowest (helm, armor, gloves, pants, boots, weapon, second hand); 0 is the basic leather clothes.
	 * Rare: one bit a place in the same order; that piece glows.
	 */
	static void Dress(APawn& Pawn, uint8 HeroClass, uint32 Gear, uint8 Rare = 0);
	/** A revolver shot: takes it from the holster, points it at the target for a moment and puts it back. */
	static void Draw(APawn& Pawn, const FVector& Target);

	/**
	 * Swimming swaps the hero's animation Blueprint for the shared swimming one (ABP_HeroSwim) and back to the hero's
	 * own when it stops. Called every tick for the player's hero and on every Actor message for the others.
	 */
	static void SetSwimming(APawn& Pawn, bool bSwimming);

	/**
	 * The high detail Rifle gear (/Game/Items/RifleHQ, a test of the final look) instead of the normal one. The High quality
	 * preset asks for it (GearSet=HQ in Config/QualityPresets.ini). Returns whether it changed.
	 */
	static bool SetHighDetail(bool bOn);
	/** Dresses the hero again with what it already wears, after SetHighDetail changed. */
	static void Refit(APawn& Pawn);

private:
	UPROPERTY(Transient)
	TSubclassOf<UAnimInstance> LandAnim;

	void Apply(APawn& Pawn, uint8 HeroClass, uint32 Gear);
	uint8 WornClass = 0, WornRare = 0;   // what it was last dressed with, for Refit
	uint32 WornGear = 0;
	bool bDressed = false;
	/** Puts the thin glow over the worn pieces that are rare (one bit a place, as in Gear). */
	void Glow(uint8 Rare);
	/** Shows or removes the belt holster with the revolver in it. */
	void Belt(APawn& Pawn, bool bWorn);
	void PutBack();

	/**
	 * The second hand, as plain meshes. Rifle: the holster and the revolver, moved from the belt to the hand.
	 * The other heroes: Holster is their shield on the left forearm.
	 */
	UPROPERTY() TObjectPtr<class UStaticMeshComponent> Holster;
	UPROPERTY() TObjectPtr<class UStaticMeshComponent> Revolver;
	FTimerHandle PutBackTimer;

	UPROPERTY(Transient)
	TMap<FName, TObjectPtr<USkeletalMeshComponent>> Slots;
};
