#include "HeroGear.h"

#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "GameFramework/Character.h"

namespace
{
	const TCHAR* Folders[] = { TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
	// Slot name, and whether it exists in the naked set.
	struct FSlot { const TCHAR* Name; bool bNaked; };
	const FSlot SlotList[] = { { TEXT("Helm"), false }, { TEXT("Armor"), true }, { TEXT("Gloves"), true },
		{ TEXT("Pants"), true }, { TEXT("Boots"), true }, { TEXT("Weapon"), false } };

	USkeletalMesh* Find(const FString& Folder, const FString& Name)
	{
		return LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Items/%s/%s.%s"), *Folder, *Name, *Name), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
}

void UHeroGear::Dress(APawn& Pawn, uint8 HeroClass, uint8 Costume)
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
	Gear->Apply(Pawn, HeroClass, Costume);
}

void UHeroGear::Apply(APawn& Pawn, uint8 HeroClass, uint8 Costume)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	const FString Folder = Folders[HeroClass];
	USkeletalMesh* Head = Find(Folder, FString::Printf(TEXT("SKM_%s_Head"), *Folder));
	if (!Body || !Head)
	{
		return; // no items for this hero yet: it keeps its single mesh
	}
	if (Body->GetSkeletalMeshAsset() != Head)
	{
		Body->SetSkeletalMeshAsset(Head);
	}

	for (const FSlot& Slot : SlotList)
	{
		USkeletalMesh* Mesh = nullptr;
		if (Costume != 0 || Slot.bNaked)
		{
			Mesh = Find(Folder, FString::Printf(TEXT("SKM_%s_%s_G%d"), *Folder, Slot.Name, Costume != 0 ? 1 : 0));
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
}

void UHeroGear::SetSwimming(APawn& Pawn, bool bSwimming)
{
	ACharacter* Character = Cast<ACharacter>(&Pawn);
	USkeletalMeshComponent* Body = Character ? Character->GetMesh() : nullptr;
	if (!Body)
	{
		return;
	}
	static const TSubclassOf<UAnimInstance> SwimAnim = LoadClass<UAnimInstance>(nullptr, TEXT("/Game/Characters/HeroSimple/ABP_HeroSwim.ABP_HeroSwim_C"));
	UHeroGear* Gear = Pawn.FindComponentByClass<UHeroGear>();
	if (!Gear)
	{
		Gear = NewObject<UHeroGear>(&Pawn, TEXT("HeroGear"));
		Gear->RegisterComponent();
	}
	UClass* Current = Body->GetAnimClass();
	if (bSwimming && SwimAnim && Current != SwimAnim)
	{
		Gear->LandAnim = Current;          // the hero's own animation Blueprint, put back when it leaves the water
		Body->SetAnimInstanceClass(SwimAnim);
	}
	else if (!bSwimming && Current == SwimAnim && Gear->LandAnim)
	{
		Body->SetAnimInstanceClass(Gear->LandAnim);
	}
}
