#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Engine/TimerHandle.h"
#include "HeroGear.generated.h"

class APawn;
class USkeletalMeshComponent;
class UAnimInstance;
class UAnimSequence;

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
	UHeroGear();
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/**
	 * Hero class: 0 rifle, 1 mage, 2 warrior, 3 medic. Gear, as the server says: the grade worn in each place, 4 bits each
	 * from the lowest (helm, armor, gloves, pants, boots, weapon, second hand); 0 is the basic leather clothes.
	 * Rare: one bit a place in the same order; that piece glows.
	 */
	static void Dress(APawn& Pawn, uint8 HeroClass, uint32 Gear, uint8 Rare = 0);
	/** The Rifle hero holding its water rifle (a worn weapon); Muzzle is where its bubble leaves. */
	static bool WaterMuzzle(const APawn& Pawn, const FVector& Target, FVector& Muzzle);
	/**
	 * The Rifle hero with its slingshot (no weapon worn): plays the draw when it stands, and gives where the stone leaves
	 * from and after how long. False with any other weapon.
	 */
	static bool DrawSling(APawn& Pawn, FVector& Pouch, float& Release);
	/** A shot of the Medic's Attack Drone at Target: the drone turns to it and From is where the shot leaves. */
	static bool DroneShot(APawn& Pawn, const FVector& Target, FVector& From);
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

	/**
	 * Animation by weapon. Hands hold each weapon differently, so a weapon can come with its own idle, walk and run
	 * (AN_<Style>_Idle / _Walk / _Run in /Game/Characters/HeroSimple). While one is worn the body plays them by speed in the
	 * single node mode instead of the animation Blueprint, and the Blueprint comes back with any other weapon.
	 * Style now: "Sling" for the Rifle hero's grade 0 weapon, the slingshot. Empty keeps the Blueprint.
	 */
	void SetStyle(APawn& Pawn, const FString& Style);
	void StopStyle(USkeletalMeshComponent* Body);
	UPROPERTY(Transient) TObjectPtr<UAnimSequence> StyleClips[3];
	/** The Medic's Attack Drone, circling her while its stick is in her second hand. */
	UPROPERTY(Transient) TObjectPtr<class UStaticMeshComponent> Drone;
	FVector DroneLooksAt = FVector::ZeroVector;
	double DroneLooksUntil = 0;
	/** Holds the stick and lets the drone fly, or puts both away. */
	void ShowDrone(APawn& Pawn, USkeletalMesh* Body, bool bWorn);
	void FlyDrone();
	UPROPERTY(Transient) TObjectPtr<UAnimSequence> StyleShot;     // played once a shot, when the style has one
	double ShotUntil = 0;
	UPROPERTY(Transient) TSubclassOf<UAnimInstance> StyleBase;
	FString StyleName;
	int32 StyleState = -1;
	bool bSwimmingNow = false;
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
