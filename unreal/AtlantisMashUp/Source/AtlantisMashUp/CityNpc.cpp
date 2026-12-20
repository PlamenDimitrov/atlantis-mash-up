#include "CityNpc.h"

#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"

namespace
{
	struct FPlacement
	{
		int32 Keeper, X, Y;
		const TCHAR* Level;
		const TCHAR* Name;
		const TCHAR* Dialogue;
		const TCHAR* Model;
	};

	const FPlacement Placements[] = {
		{ 1, 210, 48, TEXT("L_LandCity"), TEXT("Vault Keeper"), TEXT("Your vault follows this character between city keepers."),
			TEXT("/Game/Characters/NPC/SM_VaultKeeper.SM_VaultKeeper") },
		{ 2, 46, 47, TEXT("L_WaterCity1"), TEXT("Vault Keeper"), TEXT("Your vault follows this character between city keepers."),
			TEXT("/Game/Characters/NPC/SM_VaultKeeper.SM_VaultKeeper") },
		{ 0, 205, 46, TEXT("L_LandCity"), TEXT("Commander Kaelen"),
			TEXT("Welcome to Atlantis. Train outside the city to earn experience. The vault keeper can hold spare gear, and the destinations below your minimap will take you to another region."),
			TEXT("/Game/Characters/NPC/SM_CommanderKaelen.SM_CommanderKaelen") },
	};
}

ACityNpc::ACityNpc()
{
	PrimaryActorTick.bCanEverTick = true;
	HitBox = CreateDefaultSubobject<UBoxComponent>(TEXT("Interaction"));
	SetRootComponent(HitBox);
	HitBox->SetBoxExtent(FVector(78, 70, 114));
	HitBox->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	HitBox->SetCollisionResponseToAllChannels(ECR_Ignore);
	HitBox->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
	HitBox->SetGenerateOverlapEvents(false);
	HitBox->SetCanEverAffectNavigation(false);

	Model = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Model"));
	Model->SetupAttachment(HitBox);
	Model->SetRelativeLocation(FVector(0, 0, -114));
	Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Name"));
	Label->SetupAttachment(HitBox);
	Label->SetRelativeLocation(FVector(0, 0, 155));
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetVerticalAlignment(EVRTA_TextCenter);
	Label->SetTextRenderColor(FColor(245, 220, 159));
	Label->SetWorldSize(27);
}

void ACityNpc::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Label->SetText(DisplayName);
}

void ACityNpc::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
	if (Controller && Controller->PlayerCameraManager)
	{
		const FVector Camera = Controller->PlayerCameraManager->GetCameraLocation();
		Label->SetWorldRotation((Camera - Label->GetComponentLocation()).Rotation());
	}
}

void ACityNpc::Populate(UWorld& World, const FString& Level)
{
	for (const FPlacement& Place : Placements)
	{
		if (Level != Place.Level) { continue; }
		bool bPlaced = false;
		for (TActorIterator<ACityNpc> Npc(&World); Npc; ++Npc)
		{
			if (Npc->KeeperId == Place.Keeper)
			{
				bPlaced = true;
				break;
			}
		}
		if (bPlaced) { continue; }

		const FVector Tile((Place.X - 128) * 100.0, (Place.Y - 128) * 100.0, 0);
		FHitResult Floor;
		FCollisionQueryParams Query;
		Query.bTraceComplex = true;
		if (const APlayerController* Player = World.GetFirstPlayerController()) { Query.AddIgnoredActor(Player->GetPawn()); }
		if (!World.LineTraceSingleByChannel(Floor, Tile + FVector(0, 0, 8000), Tile - FVector(0, 0, 8000), ECC_Visibility, Query))
		{
			continue;
		}
		const FTransform Transform(FRotator(0, 135, 0), Floor.ImpactPoint + FVector(0, 0, 114));
		ACityNpc* Npc = World.SpawnActorDeferred<ACityNpc>(StaticClass(), Transform);
		if (!Npc) { continue; }
		Npc->KeeperId = Place.Keeper;
		Npc->DisplayName = FText::FromString(Place.Name);
		Npc->Dialogue = FText::FromString(Place.Dialogue);
		Npc->Model->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, Place.Model));
		Npc->FinishSpawning(Transform);
	}
}
