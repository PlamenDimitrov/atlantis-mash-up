#include "OtherHeroes.h"

#include "HeroGear.h"

#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
	constexpr double ForgetAfter = 3.0; // the server mentions everyone in range at least once a second
	constexpr int32 JumpBeyond = 4;     // tiles off before a hero is moved instead of walked

	struct FOther
	{
		TWeakObjectPtr<ACharacter> Pawn;
		uint16 Seq = 0;
		uint8 HeroClass = 0;
		uint32 Gear = 0;
		uint8 Rare = 0;
		double Heard = 0;
	};
	TMap<uint32, FOther> Others;
	uint32 Changes = 0;

	int32 Read(const APawn& Pawn, const TCHAR* Name)
	{
		const FIntProperty* Property = FindFProperty<FIntProperty>(Pawn.GetClass(), Name);
		return Property ? Property->GetPropertyValue_InContainer(&Pawn) : 0;
	}

	void Write(APawn& Pawn, const TCHAR* Name, int32 Value)
	{
		if (const FIntProperty* Property = FindFProperty<FIntProperty>(Pawn.GetClass(), Name))
		{
			Property->SetPropertyValue_InContainer(&Pawn, Value);
		}
	}

	void Call(APawn& Pawn, const TCHAR* Name, void* Params, int32 Size)
	{
		UFunction* Event = Pawn.FindFunction(FName(Name));
		if (Event && Event->ParmsSize == Size)
		{
			Pawn.ProcessEvent(Event, Params);
		}
	}

	void Place(ACharacter& Pawn, FIntPoint Tile)
	{
		Write(Pawn, TEXT("TileX"), Tile.X);
		Write(Pawn, TEXT("TileY"), Tile.Y);
		Write(Pawn, TEXT("GoalX"), Tile.X);
		Write(Pawn, TEXT("GoalY"), Tile.Y);

		FVector Location(Tile.X * 100.0, Tile.Y * 100.0, Pawn.GetActorLocation().Z);
		FHitResult Hit;
		FCollisionQueryParams Params;
		Params.AddIgnoredActor(&Pawn);
		if (Pawn.GetWorld()->LineTraceSingleByChannel(Hit, Location + FVector(0, 0, 3000), Location - FVector(0, 0, 3000),
			ECC_Visibility, Params))
		{
			Location.Z = Hit.ImpactPoint.Z + Pawn.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
		}
		Pawn.SetActorLocation(Location, false, nullptr, ETeleportType::TeleportPhysics);
	}

	ACharacter* Spawn(const APawn& Own, uint8 HeroClass, FIntPoint Tile, uint32 Gear)
	{
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		const FTransform At(FVector(Tile.X * 100.0, Tile.Y * 100.0, Own.GetActorLocation().Z));
		ACharacter* Pawn = Own.GetWorld()->SpawnActor<ACharacter>(Own.GetClass(), At, Params);
		if (!Pawn)
		{
			return nullptr;
		}
		Pawn->GetCharacterMovement()->DisableMovement(); // tiles move it, not physics
		const TCHAR* Classes[] = { TEXT("SetHeroRifle"), TEXT("SetHeroMage"), TEXT("SetHeroWarrior"), TEXT("SetHeroMedic") };
		if (HeroClass < UE_ARRAY_COUNT(Classes))
		{
			Call(*Pawn, Classes[HeroClass], nullptr, 0);
		}
		UHeroGear::Dress(*Pawn, HeroClass, Gear);
		Place(*Pawn, Tile);
		return Pawn;
	}
}

void OtherHeroes::Seen(APawn& Own, uint32 Id, uint16 Seq, uint8 HeroClass, FIntPoint Tile, FIntPoint Goal, uint8 Gait, uint32 Gear, uint8 Rare)
{
	FOther& Other = Others.FindOrAdd(Id);
	ACharacter* Pawn = Other.Pawn.Get();
	// An older report that arrives late is ignored (16-bit numbers wrap around).
	if (Pawn && static_cast<int16>(Seq - Other.Seq) < 0)
	{
		return;
	}
	Other.Seq = Seq;
	Other.Heard = FPlatformTime::Seconds();
	if (!Pawn || Pawn->GetWorld() != Own.GetWorld())
	{
		Other.HeroClass = HeroClass;
		Other.Gear = Gear;
		Other.Pawn = Pawn = Spawn(Own, HeroClass, Tile, Gear);
		if (!Pawn)
		{
			return;
		}
		Other.Rare = 0;
		++Changes;
	}

	if (Other.Gear != Gear || Other.Rare != Rare)
	{
		Other.Gear = Gear;
		Other.Rare = Rare;
		++Changes;
		UHeroGear::Dress(*Pawn, HeroClass, Gear, Rare);
	}

	// It walks at the speed the other player chose: the hero Blueprint's RunningSpeed, or half of it.
	const FDoubleProperty* Running = FindFProperty<FDoubleProperty>(Pawn->GetClass(), TEXT("RunningSpeed"));
	const FDoubleProperty* Speed = FindFProperty<FDoubleProperty>(Pawn->GetClass(), TEXT("MoveSpeed"));
	if (Running && Speed)
	{
		Speed->SetPropertyValue_InContainer(Pawn, Running->GetPropertyValue_InContainer(Pawn) * (Gait == 1 ? 0.5 : 1.0));
	}
	UHeroGear::SetSwimming(*Pawn, Gait == 2);

	const FBoolProperty* Stepping = FindFProperty<FBoolProperty>(Pawn->GetClass(), TEXT("bStepping"));
	const bool bStepping = Stepping && Stepping->GetPropertyValue_InContainer(Pawn);
	const FIntPoint Here(Read(*Pawn, TEXT("TileX")), Read(*Pawn, TEXT("TileY")));
	const int32 Off = FMath::Max(FMath::Abs(Tile.X - Here.X), FMath::Abs(Tile.Y - Here.Y));
	const bool bServerStopped = Tile == Goal;
	if (!bStepping && (Off > JumpBeyond || (bServerStopped && Off > 1)))
	{
		Place(*Pawn, Tile);
	}
	if (FIntPoint(Read(*Pawn, TEXT("GoalX")), Read(*Pawn, TEXT("GoalY"))) != Goal)
	{
		struct { int32 X; int32 Y; } Order{ Goal.X, Goal.Y };
		Call(*Pawn, TEXT("GridOrder"), &Order, sizeof(Order));
	}
}

void OtherHeroes::Tick()
{
	const double Now = FPlatformTime::Seconds();
	for (auto It = Others.CreateIterator(); It; ++It)
	{
		if (Now - It->Value.Heard > ForgetAfter)
		{
			if (ACharacter* Pawn = It->Value.Pawn.Get())
			{
				Pawn->Destroy();
			}
			It.RemoveCurrent();
			++Changes;
		}
	}
}

void OtherHeroes::Visible(TArray<FView>& Out)
{
	for (const TPair<uint32, FOther>& Pair : Others)
	{
		if (const ACharacter* Pawn = Pair.Value.Pawn.Get())
		{
			const FVector At = Pawn->GetActorLocation();
			Out.Add({ Pair.Key, At, At - FVector(0, 0, Pawn->GetCapsuleComponent()->GetScaledCapsuleHalfHeight()), Pair.Value.HeroClass });
		}
	}
}

void OtherHeroes::Pawns(TArray<APawn*>& Out)
{
	for (const TPair<uint32, FOther>& Pair : Others)
	{
		if (ACharacter* Pawn = Pair.Value.Pawn.Get())
		{
			Out.Add(Pawn);
		}
	}
}

uint32 OtherHeroes::Revision()
{
	return Changes;
}

APawn* OtherHeroes::Find(uint32 Id)
{
	const FOther* Other = Others.Find(Id);
	return Other ? Other->Pawn.Get() : nullptr;
}

bool OtherHeroes::Occupies(const UWorld* World, int32 X, int32 Y)
{
	for (const TPair<uint32, FOther>& Pair : Others)
	{
		const ACharacter* Pawn = Pair.Value.Pawn.Get();
		if (Pawn && Pawn->GetWorld() == World && Read(*Pawn, TEXT("TileX")) == X && Read(*Pawn, TEXT("TileY")) == Y)
		{
			return true;
		}
	}
	return false;
}

void OtherHeroes::Remove(uint32 Id)
{
	FOther Other;
	if (Others.RemoveAndCopyValue(Id, Other) && Other.Pawn.IsValid())
	{
		Other.Pawn->Destroy();
		++Changes;
	}
}

void OtherHeroes::Clear()
{
	for (TPair<uint32, FOther>& Pair : Others)
	{
		if (ACharacter* Pawn = Pair.Value.Pawn.Get())
		{
			Pawn->Destroy();
		}
	}
	Others.Reset();
	++Changes;
}
