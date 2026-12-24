#include "HeroGear.h"

#include "HeroFx.h"
#include "ShotFx.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimInstance.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "TimerManager.h"
#include "Engine/World.h"
#include "ReferenceSkeleton.h"
#include "Animation/AnimInstance.h"
#include "Materials/MaterialInterface.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Character.h"

namespace
{
	const TCHAR* Folders[] = { TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
	// Slot name, and whether it exists in the naked set.
	struct FSlot { const TCHAR* Name; bool bNaked; };
	const FSlot SlotList[] = { { TEXT("Helm"), false }, { TEXT("Armor"), true }, { TEXT("Gloves"), true },
		{ TEXT("Pants"), true }, { TEXT("Boots"), true }, { TEXT("Weapon"), true }, { TEXT("Offhand"), false } };

	bool bHighDetail = false;

	USkeletalMesh* Find(const FString& Folder, const FString& Name, bool bAllowHigh = true)
	{
		if (bHighDetail && bAllowHigh && (Folder == TEXT("Rifle") || Folder == TEXT("Medic") || Folder == TEXT("Warrior") || Folder == TEXT("Mage")))
		{
			if (USkeletalMesh* Better = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%sHQ/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
			{
				return Better;
			}
		}
		USkeletalMesh* Normal = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%s/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
		// grades 2 and up have only the painted model: the lower presets show that one too
		return Normal || !bAllowHigh ? Normal
			: LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%sHQ/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	/** The second hand's own model for a grade from 2 up (<Path>_G<grade>), on every preset; null: use the grade 1 model. */
	UStaticMesh* SecondOfGrade(const FString& Path, uint32 Worn)
	{
		const uint32 Grade = (Worn >> 24) & 15;
		return Grade < 2 ? nullptr : LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s_G%u.%s_G%u"),
			*Path, Grade, *FPaths::GetCleanFilename(Path), Grade), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
}

void UHeroGear::Dress(APawn& Pawn, uint8 HeroClass, uint32 Worn, uint8 Rare)
{
	if (HeroClass >= UE_ARRAY_COUNT(Folders))
	{
		return;
	}
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	if (!Gear)
	{
		Gear = NewObject<UHeroGear>(&Pawn, TEXT("HeroGear"));
		Gear->RegisterComponent();
	}
	Gear->WornClass = HeroClass;
	Gear->WornGear = Worn;
	Gear->WornRare = Rare;
	Gear->bDressed = true;
	if (ACharacter* Character = Cast<ACharacter>(&Pawn))
	{
		// All heroes share one skeleton, so a height is a scale from the feet; the worn pieces follow. The Mage's models are
		// 171.3 cm to the top of the head and she is 164 cm. A new head for her must keep that 171.3.
		Character->GetMesh()->SetRelativeScale3D(FVector(HeroClass == 1 ? 164.0 / 171.3 : 1.0));
	}
	Gear->Apply(Pawn, HeroClass, Worn);
	Gear->Glow(Rare);
}

bool UHeroGear::SetHighDetail(bool bOn)
{
	const bool bChanged = bHighDetail != bOn;
	bHighDetail = bOn;
	return bChanged;
}

void UHeroGear::Refit(APawn& Pawn)
{
	const UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	if (Gear && Gear->bDressed)
	{
		Dress(Pawn, Gear->WornClass, Gear->WornGear, Gear->WornRare);
	}
}

void UHeroGear::Glow(uint8 Rare)
{
	// Built by game/unreal_export/build_rare_glow.py. An overlay costs one more draw a piece, so it is only drawn near.
	// Water ripples for every grade, unless the grade has a glow of its own: M_RareGlow_G<grade>.
	auto Load = [](const FString& Name)
	{
		return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Items/%s.%s"), *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	};
	UMaterialInterface* Ripples = Rare ? Load(TEXT("M_RareGlow")) : nullptr;
	TMap<uint32, UMaterialInterface*> OfGrade;
	auto Set = [&](UMeshComponent* Piece, int32 Place)       // the place's bit in Rare, its 4 bits of grade in WornGear
	{
		if (Piece)
		{
			UMaterialInterface* Shine = nullptr;
			if (Rare >> Place & 1)
			{
				const uint32 Grade = WornGear >> (4 * Place) & 15;
				if (!OfGrade.Contains(Grade)) { OfGrade.Add(Grade, Load(FString::Printf(TEXT("M_RareGlow_G%u"), Grade))); }
				Shine = OfGrade[Grade] ? OfGrade[Grade] : Ripples;
			}
			Piece->SetOverlayMaterial(Shine);
			Piece->SetOverlayMaterialMaxDrawDistance(4000.f);
		}
	};
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(SlotList); ++Index)
	{
		if (TObjectPtr<USkeletalMeshComponent>* Piece = Slots.Find(SlotList[Index].Name)) { Set(*Piece, Index); }
	}
	// the second hand is a plain mesh: the shield, or the rifle's holster and revolver
	Set(Holster, 6);
	if (TObjectPtr<USkeletalMeshComponent>* Second = Slots.Find(TEXT("Weapon2"))) { Set(*Second, 6); }
	Set(Revolver, 6);
}

namespace
{
	TWeakObjectPtr<const APawn> PacedHero;
	float PacedRate = 1.f;
}

void HeroPace::Set(const APawn* Own, int32 AttackSpeed)
{
	PacedHero = Own;
	PacedRate = FMath::Clamp(AttackSpeed / 100.f, 1.f, 4.f);      // the clips are short enough for a slow hero
}

float HeroPace::Of(const APawn& Pawn) { return PacedHero.Get() == &Pawn ? PacedRate : 1.f; }

bool UHeroGear::DrawSling(APawn& Pawn, FVector& Pouch, float& Release)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Gear || !Body || Gear->StyleName != TEXT("Sling"))
	{
		return false;
	}
	Pouch = Body->GetBoneLocation(TEXT("hand_r"));
	Release = 0.f;
	if (Gear->StyleShot && !Gear->bSwimmingNow && Pawn.GetVelocity().Size2D() < 5.0)
	{
		Body->PlayAnimation(Gear->StyleShot, false);
		const float Pace = HeroPace::Of(Pawn);
		Body->SetPlayRate(Pace);
		Gear->ShotUntil = FPlatformTime::Seconds() + 0.45 / Pace;
		Gear->StyleState = -1;       // back to idle, walk or run afterwards
		Release = 0.16f / Pace;             // the clip lets go here
	}
	return true;
}

bool UHeroGear::WaterMuzzle(const APawn& Pawn, const FVector& Target, FVector& Muzzle)
{
	const UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	if (!Gear || !Gear->bDressed || Gear->WornClass != 0 || ((Gear->WornGear >> 20) & 15) == 0 || !Character || !Character->GetMesh())
	{
		return false;
	}
	// the left hand holds the barrel; the muzzle is a little ahead of it
	const FVector Way = (Target - Pawn.GetActorLocation()).GetSafeNormal2D();
	Muzzle = Character->GetMesh()->GetBoneLocation(TEXT("hand_l")) + Way * 40.0 + FVector(0, 0, 8);
	return true;
}

float UHeroGear::CastSpell(APawn& Pawn)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || !Gear || Gear->StyleName != TEXT("Medic") || !Gear->StyleShot || Gear->bSwimmingNow
		|| Pawn.GetVelocity().Size2D() >= 5.0)
	{
		return 0.f;
	}
	Body->PlayAnimation(Gear->StyleShot, false);
	const float Pace = HeroPace::Of(Pawn);
	Body->SetPlayRate(Pace);
	Gear->ShotUntil = FPlatformTime::Seconds() + 0.8 / Pace;
	Gear->StyleState = -1;       // back to idle, walk or run afterwards
	return 0.3f / Pace;          // the relic is out in front by then
}

void UHeroGear::SpellClip(APawn& Pawn, int32 Skill)
{
	// not static: Live Coding keeps the old values of a static, and a new clip would never be found
	const TCHAR* const Names[] = { TEXT("Grenade"), TEXT("Nova"), TEXT("Ripple"), TEXT("Slash"), TEXT("Backslash") };   // 3 and 4: the Warrior's cuts
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Gear || !Body || Skill < 0 || Skill >= UE_ARRAY_COUNT(Names) || !Names[Skill] || Gear->bSwimmingNow || Pawn.GetVelocity().Size2D() >= 5.0)
	{
		return;
	}
	UAnimSequence* Clip = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/Characters/HeroSimple/AN_Spell_%s.AN_Spell_%s"), Names[Skill], Names[Skill]),
		nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Clip)
	{
		return;
	}
	if (Gear->StyleName.IsEmpty() && !Gear->SpellBase)
	{
		Gear->SpellBase = Body->GetAnimClass();
		if (!Gear->SpellBase) { return; }
	}
	Body->PlayAnimation(Clip, false);
	const float Pace = HeroPace::Of(Pawn);
	Body->SetPlayRate(Pace);
	Gear->ShotUntil = FPlatformTime::Seconds() + Clip->GetPlayLength() / Pace;
	Gear->StyleState = -1;
	Gear->SetComponentTickEnabled(true);
}

bool UHeroGear::Swordsman(const APawn& Pawn)
{
	const UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	return Gear && Gear->bDressed && Gear->WornClass == 2;
}

float UHeroGear::Slash(APawn& Pawn, const FVector& Target)
{
	static TMap<TWeakObjectPtr<const APawn>, bool> Back;      // which cut comes next
	bool& bBack = Back.FindOrAdd(&Pawn);
	SpellClip(Pawn, bBack ? 4 : 3);
	const FVector Middle = Pawn.GetActorLocation() + FVector(0, 0, 20);
	HeroFx::Area(5, Middle, FVector(Target.X, Target.Y, Middle.Z), bBack ? -165.f : 165.f);   // below 0: the cut goes the other way
	bBack = !bBack;
	return 0.18f / HeroPace::Of(Pawn);
}

void UHeroGear::EndSpell(USkeletalMeshComponent* Body)
{
	if (!SpellBase)
	{
		return;
	}
	if (Body)
	{
		Body->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		Body->SetAnimInstanceClass(SpellBase);
	}
	SpellBase = nullptr;
	ShotUntil = 0;
}

bool UHeroGear::NeedsTick() const
{
	return !StyleName.IsEmpty() || (Drone && Drone->IsVisible()) || SpellBase || bInAir;
}

bool UHeroGear::ThrowWeapon(APawn& Pawn, const FVector& To, float Seconds, bool& bFirst)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	const TObjectPtr<USkeletalMeshComponent>* Worn = Gear ? Gear->Slots.Find(TEXT("Weapon")) : nullptr;
	USkeletalMesh* Mesh = Worn && *Worn ? (*Worn)->GetSkeletalMeshAsset() : nullptr;
	bFirst = !Gear || !Gear->bInAir;
	if (!Mesh || !Character || !Character->GetMesh())
	{
		return false;
	}
	if (!Gear->Flying)
	{
		Gear->Flying = NewObject<USkeletalMeshComponent>(&Pawn);
		Gear->Flying->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Gear->Flying->SetGenerateOverlapEvents(false);
		Gear->Flying->SetCanEverAffectNavigation(false);
		Gear->Flying->RegisterComponent();
	}
	constexpr double WindUp = 0.18;           // the arm swings before it lets go
	const double Wait = bFirst ? FMath::Min(WindUp, Seconds * 0.6) : 0.0;
	if (bFirst)
	{
		Gear->Flying->SetSkeletalMeshAsset(Mesh);
		Gear->Flying->SetForcedLOD((*Worn)->GetForcedLOD());
		Gear->Flying->SetVisibility(false);
		Gear->FlyingAt = Character->GetMesh()->GetBoneLocation(TEXT("hand_r"));
	}
	Gear->LegFrom = Gear->FlyingAt;
	Gear->LegTo = To;
	Gear->LegBorn = FPlatformTime::Seconds() + Wait;
	Gear->LegSeconds = FMath::Max(0.05, Seconds - Wait);
	Gear->bInAir = true;
	Gear->SetComponentTickEnabled(true);
	return true;
}

void UHeroGear::FlyWeapon()
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!bInAir || !Flying || !Character || !Character->GetMesh())
	{
		return;
	}
	const FVector Hand = Character->GetMesh()->GetBoneLocation(TEXT("hand_r"));
	const double Now = FPlatformTime::Seconds();
	if (Now < LegBorn)
	{
		LegFrom = FlyingAt = Hand;            // still in the hand
		return;
	}
	constexpr double Linger = 0.12;           // the next leg's message may come a little late
	const bool bDone = Now > LegBorn + LegSeconds + Linger;
	const double Part = FMath::Clamp((Now - LegBorn) / LegSeconds, 0.0, 1.0);
	Flying->SetVisibility(!bDone);            // the worn weapon never leaves the hand: this copy is gone after its last hit
	if (bDone)
	{
		bInAir = false;
		return;
	}
	FlyingAt = FMath::Lerp(LegFrom, LegTo, Part) + FVector(0, 0, FMath::Sin(Part * UE_PI) * 35.0);
	// The mesh is modelled in the hand of the rest pose: lay it flat from grip to tip and spin it about its middle.
	const USkeletalMesh* Mesh = Flying->GetSkeletalMeshAsset();
	if (!Mesh) { return; }
	const FReferenceSkeleton& Bones = Mesh->GetRefSkeleton();
	FTransform Grip = FTransform::Identity;
	for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_r")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
	{
		Grip *= Bones.GetRefBonePose()[Bone];
	}
	const FVector Middle = Mesh->GetImportedBounds().Origin;
	const FQuat Flat = FQuat::FindBetweenVectors(Middle - Grip.GetLocation(), FVector::ForwardVector);
	const FQuat Turn = FQuat(FVector::UpVector, FMath::Fmod(Now * 22.0, double(UE_TWO_PI))) * Flat;
	Flying->SetWorldLocationAndRotation(FlyingAt - Turn.RotateVector(Middle), Turn);
}

bool UHeroGear::BeamMuzzle(const APawn& Pawn, const FVector& Target, FVector& From)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	if (!Gear || !Gear->bDressed || Gear->WornClass != 3 || ((Gear->WornGear >> 20) & 15) == 0 || !Character || !Character->GetMesh())
	{
		return false;
	}
	const FVector Way = (Target - Pawn.GetActorLocation()).GetSafeNormal2D();
	From = Character->GetMesh()->GetBoneLocation(TEXT("hand_r")) + Way * 30.0 + FVector(0, 0, 28);
	// standing, she casts: the beam leaves the relic where the clip pushes it forward
	if (Gear->StyleName == TEXT("Medic") && Gear->StyleShot && !Gear->bSwimmingNow && Pawn.GetVelocity().Size2D() < 5.0)
	{
		From = Pawn.GetActorLocation() + Way * 76.0 + FVector::CrossProduct(FVector::UpVector, Way) * 14.0 + FVector(0, 0, 46);
	}
	return true;
}

void UHeroGear::Apply(APawn& Pawn, uint8 HeroClass, uint32 Worn)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	const FString Folder = Folders[HeroClass];
	USkeletalMesh* Head = Find(Folder, FString::Printf(TEXT("SKM_%s_Head"), *Folder));
	if (!Body || !Head)
	{
		return; // no items for this hero yet: it keeps its single mesh
	}
	// The head place is an item like the others: SKM_<Hero>_Head_G<grade> is a complete head (G0 the bare leather head, G1 and up
	// face, beard and helm in one model). It is the hero's own mesh, nothing is drawn under it, and a grade with a complete head
	// has no separate helm piece. A grade without that asset keeps the old way: SKM_<Hero>_Head (the bare head) with the helm
	// piece over it.
	bool bWholeHead = false;
	const uint32 HelmGrade = Worn & 15;
	if (USkeletalMesh* Whole = Find(Folder, FString::Printf(TEXT("SKM_%s_Head_G%u"), *Folder, HelmGrade)))
	{
		Head = Whole;
		bWholeHead = HelmGrade != 0;
	}
	if (Body->GetSkeletalMeshAsset() != Head)
	{
		Body->SetSkeletalMeshAsset(Head);
	}

	// The Warrior's high detail vest ends where its own gloves and pants begin: with others there are gaps at elbow and waist,
	// so his bare leather is then the normal one.
	const bool bHighLeather = HeroClass != 2 || ((Worn >> 4) & 15) != 0 || ((Worn >> 8) & 0xFF) == 0;
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(SlotList); ++Index)
	{
		const FSlot& Slot = SlotList[Index];
		const uint32 Grade = (Worn >> (4 * Index)) & 15;
		USkeletalMesh* Mesh = nullptr;
		// the helm place is looked up at grade 0 too: a hero with a headpiece for bare leather (the Medic in high detail) wears it
		if ((Grade != 0 || Slot.bNaked || Index == 0) && !(bWholeHead && Index == 0))
		{
			Mesh = Find(Folder, FString::Printf(TEXT("SKM_%s_%s_G%u"), *Folder, Slot.Name, Grade), bHighLeather || Grade != 0);
		}
		TObjectPtr<USkeletalMeshComponent>& Piece = Slots.FindOrAdd(Slot.Name);
		if (!Piece)
		{
			Piece = NewObject<USkeletalMeshComponent>(&Pawn);
			Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Piece->SetGenerateOverlapEvents(false);
			Piece->SetCanEverAffectNavigation(false);
			Piece->RegisterComponent();
			// with the scale: the body is scaled to the hero's height, and a piece that kept its own size would not fit the head
			Piece->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetIncludingScale);
		}
		Piece->SetSkeletalMeshAsset(Mesh);
		Piece->SetVisibility(Mesh != nullptr);
		Piece->SetLeaderPoseComponent(Body);
	}
	const bool bTwoSwords = HeroClass == 2 && ((Worn >> 28) & 1) != 0;
	SecondSword(Pawn, Head, bTwoSwords ? Find(Folder, FString::Printf(TEXT("SKM_%s_Weapon_G%u"), *Folder, (Worn >> 24) & 15)) : nullptr);
	const TObjectPtr<USkeletalMeshComponent>* Held = Slots.Find(TEXT("Weapon"));
	const USkeletalMesh* Staff = HeroClass == 1 && Held && *Held ? (*Held)->GetSkeletalMeshAsset() : nullptr;
	StaffBubbles(Staff && Staff->GetPathName().StartsWith(TEXT("/Game/Items/MageHQ/SKM_Mage_Weapon_G1")));
	const USkeletalMesh* Blade = HeroClass == 2 && Held && *Held ? (*Held)->GetSkeletalMeshAsset() : nullptr;
	SwordWater(Blade && Blade->GetPathName().StartsWith(TEXT("/Game/Items/WarriorHQ/SKM_Warrior_Weapon_G1")));
	const bool bSecondHand = ((Worn >> 24) & 15) != 0;
	if (HeroClass != 3 && Drone) { Drone->SetVisibility(false); }   // the same body changes hero: only the Medic has a drone
	Belt(Pawn, HeroClass == 0 && bSecondHand);
	// the animation follows the weapon: the Rifle hero with no weapon worn holds the slingshot, the Medic casts with her relic
	const bool bWeapon = ((Worn >> 20) & 15) != 0;
	SetStyle(Pawn, HeroClass == 0 && !bWeapon ? FString(TEXT("Sling"))
		: HeroClass == 3 && bWeapon ? FString(TEXT("Medic"))
		// the HQ rifles (the water rifle and the later grades) are shorter than the old gun: their own clips put the front hand on the barrel
		: HeroClass == 0 && ((Worn >> 20) & 15) >= 1 && bHighDetail ? FString(TEXT("WaterGun")) : FString());
	if (HeroClass == 0)
	{
		return;
	}

	if (HeroClass == 3)
	{
		ShowDrone(Pawn, Head, bSecondHand);      // the Medic carries no shield: she steers a drone
		return;
	}

	// the other heroes' second hand is a shield, fixed to the left forearm
	if (!bSecondHand || bTwoSwords)
	{
		if (Holster) { Holster->SetVisibility(false); }
		return;
	}
	const FReferenceSkeleton& Bones = Head->GetRefSkeleton();
	auto AtRest = [&Bones](FName Name)
	{
		FTransform Result = FTransform::Identity;
		for (int32 Bone = Bones.FindBoneIndex(Name); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
		{
			Result *= Bones.GetRefBonePose()[Bone];
		}
		return Result;
	};
	UStaticMesh* Shield = SecondOfGrade(FString::Printf(TEXT("/Game/Items/%sHQ/SM_%s_Shield"), *Folder, *Folder), Worn);
	if (!Shield && bHighDetail) Shield = LoadObject<UStaticMesh>(nullptr,
		*FString::Printf(TEXT("/Game/Items/%sHQ/SM_%s_Shield.SM_%s_Shield"), *Folder, *Folder, *Folder), nullptr, LOAD_NoWarn | LOAD_Quiet);
	if (!Shield)
	{
		Shield = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%s/SM_%s_Shield.SM_%s_Shield"), *Folder, *Folder, *Folder));
	}
	if (!Shield)
	{
		return;
	}
	if (!Holster)
	{
		Holster = NewObject<UStaticMeshComponent>(&Pawn);
		Holster->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Holster->SetGenerateOverlapEvents(false);
		Holster->SetCanEverAffectNavigation(false);
		Holster->RegisterComponent();
	}
	Holster->SetStaticMesh(Shield);
	Holster->SetVisibility(true);
	// Worked out on the resting skeleton, so it does not depend on the pose of the moment: halfway along the forearm,
	// a little outwards, its face (+X) away from the body and its top towards the elbow.
	const FTransform Elbow = AtRest(TEXT("lowerarm_l"));
	const FVector ElbowAt = Elbow.GetLocation(), HandAt = AtRest(TEXT("hand_l")).GetLocation();
	const float Outwards = ElbowAt.X >= 0.f ? 1.f : -1.f;
	const FTransform OnArm(FRotationMatrix::MakeFromXZ(FVector(Outwards, 0.f, 0.f), ElbowAt - HandAt).Rotator(),
		FMath::Lerp(ElbowAt, HandAt, 0.6f) + FVector(Outwards * 8.f, 0.f, 0.f));
	Holster->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform, TEXT("lowerarm_l"));
	Holster->SetRelativeTransform(OnArm.GetRelativeTransform(Elbow));
}

void UHeroGear::SecondSword(APawn& Pawn, USkeletalMesh* Head, USkeletalMesh* Sword)
{
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	const TObjectPtr<USkeletalMeshComponent>* Known = Slots.Find(TEXT("Weapon2"));
	USkeletalMeshComponent* Piece = Known ? Known->Get() : nullptr;
	if (!Sword || !Body || !Head)
	{
		if (Piece) { Piece->SetVisibility(false); }
		return;
	}
	if (!Piece)
	{
		Piece = NewObject<USkeletalMeshComponent>(&Pawn);
		Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Piece->SetGenerateOverlapEvents(false);
		Piece->SetCanEverAffectNavigation(false);
		Piece->RegisterComponent();
		Slots.Add(TEXT("Weapon2"), Piece);
	}
	Piece->SetSkeletalMeshAsset(Sword);
	Piece->SetVisibility(true);
	// The sword is modelled in the right hand. It keeps its resting pose, is mirrored to the left side of the resting body and
	// hangs on the left hand from there, so one model serves both hands.
	const FReferenceSkeleton& Bones = Head->GetRefSkeleton();
	FTransform Hand = FTransform::Identity;
	for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_l")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
	{
		Hand *= Bones.GetRefBonePose()[Bone];
	}
	const FTransform Back = Hand.Inverse();
	Piece->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform, TEXT("hand_l"));
	Piece->SetRelativeTransform(FTransform(Back.GetRotation(), Back.GetTranslation(), FVector(-1, 1, 1)));
}

void UHeroGear::SwordWater(bool bWorn)
{
	static TMap<TWeakObjectPtr<UHeroGear>, FTimerHandle> Timers;
	for (auto It = Timers.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	if (!bWorn)
	{
		FTimerHandle Old;
		if (Timers.RemoveAndCopyValue(this, Old)) { World->GetTimerManager().ClearTimer(Old); }
		return;
	}
	constexpr float Beat = 0.05f;
	// where each tip was a beat ago, seen from the hero, so running alone is not a swing
	World->GetTimerManager().SetTimer(Timers.FindOrAdd(this), FTimerDelegate::CreateWeakLambda(this,
		[this, Before = TStaticArray<FVector, 2>(InPlace, FVector::ZeroVector), Heard = 0.0]() mutable
	{
		const ACharacter* Character = Cast<ACharacter>(GetOwner());
		const USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
		if (!Body || !Body->GetSkeletalMeshAsset() || !Body->WasRecentlyRendered(0.4f) || Character->GetActorLocation().Z < -20000.0)
		{
			return;
		}
		// the blade on the resting model (blender/warrior/weapon-water): from the guard to the tip
		const FVector Guard(-78.4, 57.3, 120.1), Tip(-106.8, 138.8, 133.4);
		const FReferenceSkeleton& Bones = Body->GetSkeletalMeshAsset()->GetRefSkeleton();
		FTransform Hand = FTransform::Identity;
		for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_r")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
		{
			Hand *= Bones.GetRefBonePose()[Bone];
		}
		const FTransform Right = Body->GetSocketTransform(TEXT("hand_r"));
		const TObjectPtr<USkeletalMeshComponent>* Second = Slots.Find(TEXT("Weapon2"));
		const USkeletalMeshComponent* Left = Second && *Second && (*Second)->IsVisible() ? Second->Get() : nullptr;
		const double Now = FPlatformTime::Seconds();
		const double Since = Now - Heard;
		Heard = Now;
		const double Floor = Character->GetActorLocation().Z - Character->GetSimpleCollisionHalfHeight();
		for (int32 Side = 0; Side < (Left ? 2 : 1); ++Side)
		{
			auto Place = [&](const FVector& Rest)
			{
				return Side == 0 ? Right.TransformPosition(Hand.InverseTransformPosition(Rest)) : Left->GetComponentTransform().TransformPosition(Rest);
			};
			const FVector Low = Place(Guard), High = Place(Tip), Seen = High - Character->GetActorLocation();
			const FVector Speed = Since < 0.2 ? (Seen - Before[Side]) / FMath::Max(Since, 0.01) : FVector::ZeroVector;
			Before[Side] = Seen;
			if (Speed.Size() > 600.0)
			{
				// a cut: water flies off the outer half of the blade, the way it moves
				for (int32 i = 0; i < 3; ++i)
				{
					const double Along = FMath::FRandRange(0.4, 1.0);
					ShotFx::Spray(*GetWorld(), FMath::Lerp(Low, High, Along) + FMath::VRand() * 5.0,
						(Speed * (0.35 * Along)).GetClampedToMaxSize(520.0) + FMath::VRand() * 90.0 + FVector(0, 0, 60));
				}
			}
			else if (FMath::FRand() < 0.3f)
			{
				ShotFx::Drip(*GetWorld(), FMath::Lerp(Low, High, FMath::FRandRange(0.1, 1.0)), Floor);      // about six drops a second
			}
		}
	}), Beat, true);
}

void UHeroGear::StaffBubbles(bool bWorn)
{
	static TMap<TWeakObjectPtr<UHeroGear>, FTimerHandle> Timers;
	for (auto It = Timers.CreateIterator(); It; ++It) { if (!It.Key().IsValid()) { It.RemoveCurrent(); } }
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	if (!bWorn)
	{
		FTimerHandle Old;
		if (Timers.RemoveAndCopyValue(this, Old)) { World->GetTimerManager().ClearTimer(Old); }
		return;
	}
	World->GetTimerManager().SetTimer(Timers.FindOrAdd(this), FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		const ACharacter* Character = Cast<ACharacter>(GetOwner());
		const USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
		// not for a hero nobody sees, nor for the bag's picture copy far below the level
		if (!Body || !Body->GetSkeletalMeshAsset() || !Body->WasRecentlyRendered(0.4f) || Character->GetActorLocation().Z < -20000.0)
		{
			return;
		}
		// the neck of the glass ball on the resting model, carried by the hand
		const FReferenceSkeleton& Bones = Body->GetSkeletalMeshAsset()->GetRefSkeleton();
		FTransform Hand = FTransform::Identity;
		for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_r")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
		{
			Hand *= Bones.GetRefBonePose()[Bone];
		}
		const FVector Top = Hand.InverseTransformPosition(FVector(-19.0, 53.0, 145.0));
		ShotFx::Bubble(*GetWorld(), Body->GetSocketTransform(TEXT("hand_r")).TransformPosition(Top) + FMath::VRand() * 7.0);
	}), 0.22f, true);
}

void UHeroGear::ShowDrone(APawn& Pawn, USkeletalMesh* Head, bool bWorn)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || !Head)
	{
		return;
	}
	if (bWorn)
	{
		auto Make = [&Pawn](const TCHAR* Path)
		{
			UStaticMeshComponent* Piece = NewObject<UStaticMeshComponent>(&Pawn);
			Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Piece->SetGenerateOverlapEvents(false);
			Piece->SetCanEverAffectNavigation(false);
			Piece->SetMobility(EComponentMobility::Movable);
			Piece->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Path));
			Piece->RegisterComponent();
			return Piece;
		};
		// Holster may be another hero's shield or belt from before: it becomes the stick
		const TCHAR* Stick = TEXT("/Game/Items/Medic/SM_Medic_DroneStick.SM_Medic_DroneStick");
		if (Holster) { Holster->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Stick)); }
		else { Holster = Make(Stick); }
		if (!Drone)
		{
			Drone = Make(TEXT("/Game/Props/MedicDrone/SM_MedicDrone_HQ.SM_MedicDrone_HQ"));
			Drone->SetUsingAbsoluteLocation(true);
			Drone->SetUsingAbsoluteRotation(true);
			Drone->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform);
		}
		// the stick stands in the left fist: the grip point is the gloves' one, mirrored, on the resting skeleton
		const FReferenceSkeleton& Bones = Head->GetRefSkeleton();
		FTransform Hand = FTransform::Identity;
		for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_l")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
		{
			Hand *= Bones.GetRefBonePose()[Bone];
		}
		const float Outwards = Hand.GetLocation().X >= 0.f ? 1.f : -1.f;
		// the fingers of her fists close round a slanted line (up and forward): the stick lies along it, button on top
		const FVector Along(0.f, 0.825f, 0.522f);
		const FVector Grip = Hand.GetLocation() + FVector(Outwards * 1.9f, 3.8f, -6.f) + Along * 0.8f;
		const FTransform InFist(FRotationMatrix::MakeFromZX(Along, FVector(Outwards, 0.f, 0.f)).Rotator(), Grip);
		Holster->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform, TEXT("hand_l"));
		Holster->SetRelativeTransform(InFist.GetRelativeTransform(Hand));
	}
	if (Holster) { Holster->SetVisibility(bWorn); }
	if (Drone)
	{
		if (bWorn)
		{
			UStaticMesh* Model = SecondOfGrade(TEXT("/Game/Props/MedicDrone/SM_MedicDrone_HQ"), WornGear);
			Drone->SetStaticMesh(Model ? Model : LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Props/MedicDrone/SM_MedicDrone_HQ.SM_MedicDrone_HQ")));
		}
		Drone->SetVisibility(bWorn);
		if (bWorn) { FlyDrone(); }
	}
	SetComponentTickEnabled(bWorn || NeedsTick());
}

void UHeroGear::FlyDrone()
{
	const AActor* Owner = GetOwner();
	if (!Owner || !Drone || !Drone->IsVisible())
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	const double Round = Now * 1.3;
	const FVector At = Owner->GetActorLocation()
		+ FVector(FMath::Cos(Round) * 60.0, FMath::Sin(Round) * 60.0, 135.0 + FMath::Sin(Now * 3.1) * 5.0);
	// it looks where it flies, and at what it shoots for a moment
	const FVector Way = Now < DroneLooksUntil ? DroneLooksAt - At : FVector(-FMath::Sin(Round), FMath::Cos(Round), 0.0);
	Drone->SetWorldLocationAndRotation(At, FRotator(Now < DroneLooksUntil ? Way.Rotation().Pitch : 0.f, Way.Rotation().Yaw - 90.f, 0.f));
}

bool UHeroGear::DroneShot(APawn& Pawn, const FVector& Target, FVector& From)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	if (!Gear || !Gear->Drone || !Gear->Drone->IsVisible())
	{
		return false;
	}
	Gear->DroneLooksAt = Target;
	Gear->DroneLooksUntil = FPlatformTime::Seconds() + 0.7;
	Gear->FlyDrone();
	From = Gear->Drone->GetComponentLocation() + (Target - Gear->Drone->GetComponentLocation()).GetSafeNormal() * 30.0;
	return true;
}

void UHeroGear::Belt(APawn& Pawn, bool bWorn)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body)
	{
		return;
	}
	auto Piece = [this, &Pawn, bWorn](TObjectPtr<UStaticMeshComponent>& Component, const TCHAR* Name)
	{
		if (!Component && bWorn)
		{
			Component = NewObject<UStaticMeshComponent>(&Pawn);
			Component->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Component->SetGenerateOverlapEvents(false);
			Component->SetCanEverAffectNavigation(false);
			Component->RegisterComponent();
		}
		if (Component && bWorn)
		{
			UStaticMesh* Mesh = SecondOfGrade(FString::Printf(TEXT("/Game/Items/RifleHQ/%s"), Name), WornGear);
			if (!Mesh && bHighDetail)
			{
				Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/RifleHQ/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
			}
			if (!Mesh)
			{
				Mesh = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/Rifle/%s.%s"), Name, Name));
			}
			Component->SetStaticMesh(Mesh);
		}
		if (Component)
		{
			Component->SetVisibility(bWorn);
		}
	};
	Piece(Holster, TEXT("SM_Rifle_Holster"));
	Piece(Revolver, TEXT("SM_Rifle_Revolver"));
	if (bWorn)
	{
		Pawn.GetWorldTimerManager().ClearTimer(PutBackTimer);
		PutBack();
	}
}

/** Both meshes hang from the left hip, barrel down, and follow the pelvis from there. */
void UHeroGear::PutBack()
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || !Holster || !Revolver)
	{
		return;
	}
	const FRotator Facing(0.f, Character->GetActorRotation().Yaw, 0.f);
	const FVector At = Body->GetSocketLocation(TEXT("pelvis")) + Facing.RotateVector(FVector(3, -23, 4));
	const FTransform Hip(FRotator(-78.f, Facing.Yaw, 0.f), At);
	for (UStaticMeshComponent* Component : { Holster.Get(), Revolver.Get() })
	{
		Component->SetWorldTransform(Hip);
		Component->AttachToComponent(Body, FAttachmentTransformRules::KeepWorldTransform, TEXT("pelvis"));
	}
}

void UHeroGear::Draw(APawn& Pawn, const FVector& Target)
{
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	const ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Gear || !Body || !Gear->Revolver || !Gear->Revolver->IsVisible())
	{
		return;
	}
	const FRotator Facing(0.f, Pawn.GetActorRotation().Yaw, 0.f);
	// held a little out to the left of the hand, so the rifle does not hide it
	const FVector At = Body->GetSocketLocation(TEXT("hand_l")) + Facing.RotateVector(FVector(8, -16, 6));
	Gear->Revolver->SetWorldTransform(FTransform((Target + FVector(0, 0, 40) - At).Rotation(), At));
	Gear->Revolver->AttachToComponent(Body, FAttachmentTransformRules::KeepWorldTransform, TEXT("hand_l"));
	Pawn.GetWorldTimerManager().SetTimer(Gear->PutBackTimer, FTimerDelegate::CreateUObject(Gear, &UHeroGear::PutBack), 0.8f, false);
}

void UHeroGear::SetSwimming(APawn& Pawn, bool bSwimming)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body)
	{
		return;
	}
	// Level travel can collect the Blueprint when no hero is using it.
	static TWeakObjectPtr<UClass> SwimClass;
	UClass* SwimAnim = SwimClass.Get();
	if (!SwimAnim && bSwimming)
	{
		SwimAnim = LoadClass<UAnimInstance>(nullptr, TEXT("/Game/Characters/HeroSimple/ABP_HeroSwim.ABP_HeroSwim_C"));
		SwimClass = SwimAnim;
	}
	if (!SwimAnim) { return; }
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	if (!Gear)
	{
		Gear = NewObject<UHeroGear>(&Pawn, TEXT("HeroGear"));
		Gear->RegisterComponent();
	}
	Gear->bSwimmingNow = bSwimming;
	if (bSwimming) { Gear->EndSpell(Body); }
	if (bSwimming && !Gear->StyleName.IsEmpty())
	{
		Gear->StopStyle(Body);             // the swimming Blueprint takes over
	}
	UClass* Current = Body->GetAnimClass();
	if (bSwimming && Current != SwimAnim)
	{
		Gear->LandAnim = Current;          // the hero's own animation Blueprint, put back when it leaves the water
		Body->SetAnimInstanceClass(SwimAnim);
	}
	else if (!bSwimming && Current == SwimAnim && Gear->LandAnim)
	{
		Body->SetAnimInstanceClass(Gear->LandAnim);
		if (Gear->bDressed) { Gear->Refit(Pawn); }   // the weapon's own animation comes back
	}
}

UHeroGear::UHeroGear()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UHeroGear::SetStyle(APawn& Pawn, const FString& Style)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || bSwimmingNow)
	{
		return;
	}
	if (Style == StyleName)
	{
		return;
	}
	EndSpell(Body);
	if (Style.IsEmpty())
	{
		StopStyle(Body);
		return;
	}
	static const TCHAR* Names[3] = { TEXT("Idle"), TEXT("Walk"), TEXT("Run") };
	UAnimSequence* Loaded[3] = {};
	for (int32 Index = 0; Index < 3; ++Index)
	{
		const FString Path = FString::Printf(TEXT("/Game/Characters/HeroSimple/AN_%s_%s.AN_%s_%s"), *Style, Names[Index], *Style, Names[Index]);
		Loaded[Index] = LoadObject<UAnimSequence>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet);
		if (!Loaded[Index])
		{
			StopStyle(Body);           // the weapon has no animation set yet: keep the Blueprint
			return;
		}
	}
	if (StyleName.IsEmpty())
	{
		StyleBase = Body->GetAnimClass();
	}
	for (int32 Index = 0; Index < 3; ++Index) { StyleClips[Index] = Loaded[Index]; }
	StyleName = Style;
	StyleState = -1;
	ShotUntil = 0;
	StyleShot = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/Characters/HeroSimple/AN_%s_Shoot.AN_%s_Shoot"), *Style, *Style));
	Body->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	SetComponentTickEnabled(true);
}

void UHeroGear::StopStyle(USkeletalMeshComponent* Body)
{
	if (StyleName.IsEmpty())
	{
		return;
	}
	StyleName.Empty();
	SetComponentTickEnabled(NeedsTick());       // the drone and a thrown weapon fly on the same tick
	if (Body && StyleBase)
	{
		Body->SetAnimationMode(EAnimationMode::AnimationBlueprint);
		Body->SetAnimInstanceClass(StyleBase);
	}
}

void UHeroGear::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	FlyDrone();
	FlyWeapon();
	if (SpellBase && (!Character || Character->GetVelocity().Size2D() >= 5.f || FPlatformTime::Seconds() >= ShotUntil))
	{
		EndSpell(Body);              // walking off cuts the clip short
	}
	if (!NeedsTick()) { SetComponentTickEnabled(false); }
	if (!Body || StyleName.IsEmpty())
	{
		return;
	}
	// Idle, walking and running by speed, like the animation Blueprints (walking below 370 units a second)
	const float Speed = Character->GetVelocity().Size2D();
	if (Speed < 5.f && FPlatformTime::Seconds() < ShotUntil)
	{
		return;                      // the draw is playing; walking off cuts it short
	}
	// A new click while running stops the hero for a moment. That is not standing still: the run goes on, so the clip
	// does not start over. Only a stop that lasts counts.
	static TMap<TWeakObjectPtr<const UHeroGear>, double> MovedAt;
	const double Now = FPlatformTime::Seconds();
	if (Speed >= 5.f)
	{
		MovedAt.Add(this, Now);
	}
	else if (const double* Moved = MovedAt.Find(this); Moved && StyleState > 0 && Now - *Moved < 0.2)
	{
		return;
	}
	const int32 State = Speed < 5.f ? 0 : (Speed < 370.f ? 1 : 2);
	if (State != StyleState && StyleClips[State])
	{
		StyleState = State;
		Body->PlayAnimation(StyleClips[State], true);
	}
}
