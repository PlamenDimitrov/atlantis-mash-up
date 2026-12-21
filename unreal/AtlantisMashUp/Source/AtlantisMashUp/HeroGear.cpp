#include "HeroGear.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimInstance.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "TimerManager.h"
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

	USkeletalMesh* Find(const FString& Folder, const FString& Name)
	{
		if (bHighDetail && (Folder == TEXT("Rifle") || Folder == TEXT("Medic")))
		{
			if (USkeletalMesh* Better = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%sHQ/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet))
			{
				return Better;
			}
		}
		return LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%s/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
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
	UMaterialInterface* Shine = Rare ? LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Items/M_RareGlow.M_RareGlow"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
	auto Set = [Shine](UMeshComponent* Piece, bool bRare)
	{
		if (Piece)
		{
			Piece->SetOverlayMaterial(bRare ? Shine : nullptr);
			Piece->SetOverlayMaterialMaxDrawDistance(4000.f);
		}
	};
	for (int32 Index = 0; Index < UE_ARRAY_COUNT(SlotList); ++Index)
	{
		if (TObjectPtr<USkeletalMeshComponent>* Piece = Slots.Find(SlotList[Index].Name)) { Set(*Piece, (Rare >> Index & 1) != 0); }
	}
	// the second hand is a plain mesh: the shield, or the rifle's holster and revolver
	Set(Holster, (Rare >> 6 & 1) != 0);
	Set(Revolver, (Rare >> 6 & 1) != 0);
}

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
		Gear->ShotUntil = FPlatformTime::Seconds() + 0.45;
		Gear->StyleState = -1;       // back to idle, walk or run afterwards
		Release = 0.16f;             // the clip lets go here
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

	for (int32 Index = 0; Index < UE_ARRAY_COUNT(SlotList); ++Index)
	{
		const FSlot& Slot = SlotList[Index];
		const uint32 Grade = (Worn >> (4 * Index)) & 15;
		USkeletalMesh* Mesh = nullptr;
		// the helm place is looked up at grade 0 too: a hero with a headpiece for bare leather (the Medic in high detail) wears it
		if ((Grade != 0 || Slot.bNaked || Index == 0) && !(bWholeHead && Index == 0))
		{
			Mesh = Find(Folder, FString::Printf(TEXT("SKM_%s_%s_G%u"), *Folder, Slot.Name, Grade));
		}
		TObjectPtr<USkeletalMeshComponent>& Piece = Slots.FindOrAdd(Slot.Name);
		if (!Piece)
		{
			Piece = NewObject<USkeletalMeshComponent>(&Pawn);
			Piece->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Piece->SetGenerateOverlapEvents(false);
			Piece->SetCanEverAffectNavigation(false);
			Piece->RegisterComponent();
			Piece->AttachToComponent(Body, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		}
		Piece->SetSkeletalMeshAsset(Mesh);
		Piece->SetVisibility(Mesh != nullptr);
		Piece->SetLeaderPoseComponent(Body);
	}
	const bool bSecondHand = ((Worn >> 24) & 15) != 0;
	Belt(Pawn, HeroClass == 0 && bSecondHand);
	// the animation follows the weapon: the Rifle hero with no weapon worn holds the slingshot
	SetStyle(Pawn, HeroClass == 0 && ((Worn >> 20) & 15) == 0 ? FString(TEXT("Sling")) : FString());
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
	if (!bSecondHand)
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
	UStaticMesh* Shield = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%s/SM_%s_Shield.SM_%s_Shield"), *Folder, *Folder, *Folder));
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

void UHeroGear::ShowDrone(APawn& Pawn, USkeletalMesh* Head, bool bWorn)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body || !Head)
	{
		return;
	}
	if (bWorn && (!Holster || !Drone))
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
		Holster = Make(TEXT("/Game/Items/Medic/SM_Medic_DroneStick.SM_Medic_DroneStick"));
		Drone = Make(TEXT("/Game/Props/MedicDrone/SM_MedicDrone.SM_MedicDrone"));
		Drone->SetUsingAbsoluteLocation(true);
		Drone->SetUsingAbsoluteRotation(true);
		Drone->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform);
		// the stick stands in the left fist: the grip point is the gloves' one, mirrored, on the resting skeleton
		const FReferenceSkeleton& Bones = Head->GetRefSkeleton();
		FTransform Hand = FTransform::Identity;
		for (int32 Bone = Bones.FindBoneIndex(TEXT("hand_l")); Bone != INDEX_NONE; Bone = Bones.GetParentIndex(Bone))
		{
			Hand *= Bones.GetRefBonePose()[Bone];
		}
		const float Outwards = Hand.GetLocation().X >= 0.f ? 1.f : -1.f;
		const FVector Grip = Hand.GetLocation() + FVector(Outwards * 2.f, 4.f, -6.f);
		const FTransform InFist(FRotator(0.f, 0.f, 0.f), Grip);
		Holster->AttachToComponent(Body, FAttachmentTransformRules::KeepRelativeTransform, TEXT("hand_l"));
		Holster->SetRelativeTransform(InFist.GetRelativeTransform(Hand));
	}
	if (Holster) { Holster->SetVisibility(bWorn); }
	if (Drone)
	{
		Drone->SetVisibility(bWorn);
		if (bWorn) { FlyDrone(); }
	}
	SetComponentTickEnabled(bWorn || !StyleName.IsEmpty());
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
		+ FVector(FMath::Cos(Round) * 95.0, FMath::Sin(Round) * 95.0, 90.0 + FMath::Sin(Now * 3.1) * 9.0);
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
	auto Piece = [&Pawn, bWorn](TObjectPtr<UStaticMeshComponent>& Component, const TCHAR* Name)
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
			UStaticMesh* Mesh = bHighDetail ? LoadObject<UStaticMesh>(nullptr,
				*FString::Printf(TEXT("/Game/Items/RifleHQ/%s.%s"), Name, Name), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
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
	SetComponentTickEnabled(false);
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
	const int32 State = Speed < 5.f ? 0 : (Speed < 370.f ? 1 : 2);
	if (State != StyleState && StyleClips[State])
	{
		StyleState = State;
		Body->PlayAnimation(StyleClips[State], true);
	}
}
