#include "Mobs.h"

#include "OtherHeroes.h"

#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"

namespace
{
	struct FKind { const TCHAR* Pascal; const TCHAR* Name; bool bBeast; double Scale; };
	// Server mob ids 1..14 (the mob table of the server).
	const FKind Kinds[] = {
		{ TEXT("RockTroll"), TEXT("Rock Troll"), false, 1.0 },
		{ TEXT("StoneGolem"), TEXT("Stone Golem"), false, 1.0 },
		{ TEXT("MountainOgre"), TEXT("Mountain Ogre"), false, 1.0 },
		{ TEXT("Cyclops"), TEXT("Cyclops"), false, 1.0 },
		{ TEXT("Chimera"), TEXT("Chimera"), true, 1.35 },
		{ TEXT("NemeanHound"), TEXT("Nemean Hound"), true, 1.0 },
		{ TEXT("Minotaur"), TEXT("Minotaur"), false, 1.0 },
		{ TEXT("BullFighter"), TEXT("Bull Fighter"), false, 1.0 },
		{ TEXT("LabyrinthGuard"), TEXT("Labyrinth Guard"), false, 1.0 },
		{ TEXT("Dryad"), TEXT("Dryad"), false, 1.0 },
		{ TEXT("Faun"), TEXT("Faun"), false, 1.0 },
		{ TEXT("Treant"), TEXT("Treant"), false, 1.0 },
		{ TEXT("Cetus"), TEXT("Cetus (Boss)"), true, 2.6 },
		{ TEXT("Chimera"), TEXT("Elder Chimera (Elite)"), true, 2.0 },
	};
	constexpr double ForgetAfter = 3.5;     // the server mentions every monster in view at least once a second
	// cm per second: the server's MOB_TILES_PER_SECOND. Any faster and a monster stops at every tile to wait.
	constexpr double WalkSpeed = 350.0;
	constexpr double BehindSpeed = 1.5 * WalkSpeed; // when more than two tiles are waiting
	// A walk starts this late, so a tile reported up to this much later than usual does not stop it.
	constexpr double StartDelay = 0.12;
	constexpr double TeleportBeyond = 700.0;
	constexpr double CapsuleHalf = 90.0, CapsuleRadius = 60.0;

	enum class EAnim : uint8 { None, Idle, Walk, Attack, Death };

	struct FMob
	{
		TWeakObjectPtr<AActor> Actor;
		TWeakObjectPtr<USkeletalMeshComponent> Mesh;
		uint8 Type = 0;
		FIntPoint Tile = FIntPoint::ZeroValue;
		TArray<FIntPoint> Way;             // tiles the server named and the actor has still to pass, in order
		uint8 Percent = 100;
		uint8 ShownPercent = 100;          // the health bar: behind Percent while a shot is still in the air
		double LandsAt = 0;                // when that shot arrives
		bool bDead = false;
		double Heard = 0, AttackUntil = 0;
		double StartAt = 0, MovedAt = 0;   // when a new walk may begin, and when it last moved
		EAnim Anim = EAnim::None;
	};
	TMap<uint32, FMob> All;

	struct FPop { FString Text; FVector Where; double Born; FColor Color; };
	TArray<FPop> Pops;

	UAnimSequence* Clip(const FKind& Kind, const TCHAR* Humanoid, const TCHAR* Beast)
	{
		const FString Path = Kind.bBeast ? FString::Printf(TEXT("/Game/Characters/Mobs/Beasts/Anims/%s.%s"), Beast, Beast)
			: FString(Humanoid);
		return LoadObject<UAnimSequence>(nullptr, *Path);
	}

	void Play(FMob& Mob, EAnim Anim)
	{
		USkeletalMeshComponent* Mesh = Mob.Mesh.Get();
		if (!Mesh || Mob.Anim == Anim || Mob.Type < 1 || Mob.Type > UE_ARRAY_COUNT(Kinds))
		{
			return;
		}
		const FKind& Kind = Kinds[Mob.Type - 1];
		UAnimSequence* Sequence = nullptr;
		bool bLoop = true;
		float Rate = 1.f;
		switch (Anim)
		{
		case EAnim::Idle: Sequence = Clip(Kind, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle.MM_Idle"), TEXT("AN_Beast_Idle")); break;
		case EAnim::Walk:
			Sequence = Clip(Kind, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd.MF_Unarmed_Walk_Fwd"), TEXT("AN_Beast_Walk"));
			Rate = Kind.bBeast ? 1.2f : 1.7f;
			break;
		case EAnim::Attack: Sequence = Clip(Kind, TEXT("/Game/Characters/Mobs/Anims/AN_Mob_Attack.AN_Mob_Attack"), TEXT("AN_Beast_Attack")); bLoop = false; break;
		case EAnim::Death: Sequence = Clip(Kind, TEXT("/Game/Characters/Mobs/Anims/AN_Mob_Death.AN_Mob_Death"), TEXT("AN_Beast_Death")); bLoop = false; break;
		default: break;
		}
		if (!Sequence)
		{
			return;
		}
		Mob.Anim = Anim;
		Mesh->PlayAnimation(Sequence, bLoop);
		Mesh->SetPlayRate(Rate);
	}

	FVector Ground(UWorld& World, FVector At, const AActor* Ignore)
	{
		FHitResult Hit;
		FCollisionQueryParams Params;
		Params.AddIgnoredActor(Ignore);
		if (World.LineTraceSingleByObjectType(Hit, At + FVector(0, 0, 4000), At - FVector(0, 0, 4000), FCollisionObjectQueryParams(ECC_WorldStatic), Params))
		{
			At.Z = Hit.ImpactPoint.Z;
		}
		return At;
	}

	AActor* Spawn(UWorld& World, const FKind& Kind, FVector At)
	{
		USkeletalMesh* Model = LoadObject<USkeletalMesh>(nullptr,
			*FString::Printf(TEXT("/Game/Characters/Mobs/%s/SKM_%s.SKM_%s"), Kind.Pascal, Kind.Pascal, Kind.Pascal));
		if (!Model)
		{
			return nullptr;
		}
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AActor* Actor = World.SpawnActor<AActor>(AActor::StaticClass(), FTransform(At), Params);
		if (!Actor)
		{
			return nullptr;
		}
		// A capsule is the root: the mesh has no physics asset, so the capsule is what a click hits (visibility only).
		UCapsuleComponent* Capsule = NewObject<UCapsuleComponent>(Actor, TEXT("Hit"));
		Capsule->InitCapsuleSize(CapsuleRadius, CapsuleHalf);
		Capsule->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
		Capsule->SetCollisionResponseToAllChannels(ECR_Ignore);
		Capsule->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
		Capsule->SetCollisionObjectType(ECC_WorldDynamic);
		Actor->SetRootComponent(Capsule);
		Capsule->RegisterComponent();
		USkeletalMeshComponent* Mesh = NewObject<USkeletalMeshComponent>(Actor, TEXT("Body"));
		Mesh->SetSkeletalMesh(Model);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetupAttachment(Capsule);
		Mesh->SetRelativeLocation(FVector(0, 0, -CapsuleHalf));
		Mesh->SetRelativeRotation(FRotator(0, -90, 0));           // the models face +Y, the actor's front is +X
		Mesh->SetAnimationMode(EAnimationMode::AnimationSingleNode);
		Mesh->RegisterComponent();
		Actor->SetActorScale3D(FVector(Kind.Scale));
		return Actor;
	}

	FVector TileWorld(FIntPoint Tile)
	{
		return FVector(Tile.X * 100.0, Tile.Y * 100.0, 0);
	}
}

void Mobs::Seen(APawn& Own, uint32 Id, uint8 Type, FIntPoint Tile, FIntPoint Goal, uint8 Percent, uint8 State)
{
	if (Type < 1 || Type > UE_ARRAY_COUNT(Kinds))
	{
		return;
	}
	UWorld* World = Own.GetWorld();
	FMob& Mob = All.FindOrAdd(Id);
	Mob.Heard = FPlatformTime::Seconds();
	AActor* Actor = Mob.Actor.Get();
	if (!Actor || Actor->GetWorld() != World)
	{
		if (State == 2)
		{
			All.Remove(Id);          // died out of our sight: nothing to show
			return;
		}
		const FVector At = Ground(*World, TileWorld(Tile), nullptr) + FVector(0, 0, CapsuleHalf * Kinds[Type - 1].Scale);
		Actor = Spawn(*World, Kinds[Type - 1], At);
		if (!Actor)
		{
			All.Remove(Id);
			return;
		}
		Mob.Actor = Actor;
		Mob.Mesh = Cast<USkeletalMeshComponent>(Actor->GetRootComponent()->GetChildComponent(0));
		Mob.Anim = EAnim::None;
	}
	Mob.Type = Type;
	if (Mob.bDead && State == 0)
	{
		// back again (a camp fills in a second): stand up where the server says, without sliding there from the corpse
		Mob.bDead = false;
		Mob.Anim = EAnim::None;
		Mob.AttackUntil = 0;
		Mob.LandsAt = 0;
		Actor->SetActorLocation(Ground(*World, TileWorld(Tile), Actor) + FVector(0, 0, CapsuleHalf * Actor->GetActorScale3D().Z));
		Mob.Tile = Tile;
		Mob.Way.Reset();
		Play(Mob, EAnim::Idle);
	}
	if (Mob.Anim == EAnim::None || Mob.Way.Num() > 6)
	{
		Mob.Way.Reset();                   // new, or far behind: go straight to the newest tile
	}
	if (Mob.Way.IsEmpty() ? Tile != Mob.Tile : Tile != Mob.Way.Last())
	{
		if (Mob.Way.IsEmpty())
		{
			Mob.StartAt = Mob.Heard + StartDelay;
		}
		Mob.Way.Add(Tile);
	}
	Mob.Tile = Tile;
	Mob.Percent = Percent;
	if (State == 2 && !Mob.bDead)
	{
		Mob.bDead = true;
		if (Mob.Heard >= Mob.LandsAt) { Play(Mob, EAnim::Death); }      // else when the shot arrives (Tick)
	}
}

void Mobs::Damage(APawn* Own, uint32 OwnId, uint32 Attacker, uint32 Target, uint16 Amount, uint8 Flags, uint8 Percent, float Delay)
{
	const double Now = FPlatformTime::Seconds();
	const FString Text = (Flags & 1) ? TEXT("Miss") : FString::FromInt(Amount);
	if (Flags & 16)
	{
		// a heal: green, over the hero that got it
		if (const AActor* Healed = Target == OwnId ? static_cast<const AActor*>(Own) : static_cast<const AActor*>(OtherHeroes::Find(Target)))
		{
			Pops.Add({ TEXT("+") + Text, Healed->GetActorLocation() + FVector(0, 0, 200), Now, FColor::Green });
		}
		return;
	}
	if (FMob* Hit = (Flags & 2) ? nullptr : All.Find(Target))
	{
		if (AActor* Actor = Hit->Actor.Get())
		{
			Pops.Add({ Text, Actor->GetActorLocation() + FVector(0, 0, 230.0 * Actor->GetActorScale3D().Z), Now + Delay, FColor::White });
			if (!(Flags & 1)) { Hit->LandsAt = Now + Delay; }      // a miss neither holds anything nor shakes it
		}
	}
	else if ((Flags & 2) && Target == OwnId && Own)
	{
		Pops.Add({ Text, Own->GetActorLocation() + FVector(0, 0, 200), Now, FColor::Red });
	}
	if (FMob* Striker = All.Find(Attacker))
	{
		if (!Striker->bDead)
		{
			Striker->Anim = EAnim::Idle;       // so the clip starts again even when it already is the attack
			Play(*Striker, EAnim::Attack);
			Striker->AttackUntil = Now + 0.9;
		}
	}
}

void Mobs::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	for (auto It = All.CreateIterator(); It; ++It)
	{
		FMob& Mob = It->Value;
		AActor* Actor = Mob.Actor.Get();
		if (!Actor || Now - Mob.Heard > ForgetAfter)
		{
			if (Actor) { Actor->Destroy(); }
			It.RemoveCurrent();
			continue;
		}
		UWorld* World = Actor->GetWorld();
		const double Lift = CapsuleHalf * Actor->GetActorScale3D().Z;
		FVector Here = Actor->GetActorLocation();
		if (Now >= Mob.LandsAt)
		{
			Mob.ShownPercent = Mob.Percent;
			if (Mob.bDead) { Play(Mob, EAnim::Death); }
		}
		// a short squash when a hit lands
		if (const double Since = Now - Mob.LandsAt; Mob.LandsAt > 0 && Since >= 0 && Since < 0.35)
		{
			const float Shake = Since < 0.2 ? FMath::Sin(float(Since / 0.2) * UE_PI) : 0.f;
			if (USkeletalMeshComponent* Body = Mob.Mesh.Get())
			{
				Body->SetRelativeScale3D(FVector(1.f + 0.13f * Shake, 1.f + 0.13f * Shake, 1.f - 0.15f * Shake));
			}
		}
		if (!Mob.bDead)
		{
			if (Mob.Way.IsEmpty() && FVector::Dist2D(Here, TileWorld(Mob.Tile)) > 1.0)
			{
				Mob.Way.Add(Mob.Tile);
			}
			if (FVector::Dist2D(Here, TileWorld(Mob.Tile)) > TeleportBeyond)
			{
				Here = Ground(*World, TileWorld(Mob.Tile), Actor) + FVector(0, 0, Lift);
				Mob.Way.Reset();
			}
			else if (Now >= Mob.StartAt)
			{
				// What is left of the frame goes on to the next tile, so a corner does not slow the walk.
				double Left = (Mob.Way.Num() > 2 ? BehindSpeed : WalkSpeed) * DeltaTime;
				FVector Heading = FVector::ZeroVector;
				while (Left > 0 && Mob.Way.Num())
				{
					FVector Flat = TileWorld(Mob.Way[0]) - Here;
					Flat.Z = 0;
					const double Away = Flat.Size();
					const double Step = FMath::Min(Away, Left);
					if (Step > KINDA_SMALL_NUMBER)
					{
						Heading = Flat / Away;
						Here += Heading * Step;
						Mob.MovedAt = Now;
						Left -= Step;
					}
					if (Away - Step <= KINDA_SMALL_NUMBER)
					{
						Mob.Way.RemoveAt(0);
					}
				}
				if (!Heading.IsZero())
				{
					const FRotator Face(0, Heading.Rotation().Yaw, 0);
					Actor->SetActorRotation(FMath::RInterpTo(Actor->GetActorRotation(), Face, DeltaTime, 10.f));
				}
			}
			Here.Z = FMath::FInterpTo(Here.Z, Ground(*World, Here, Actor).Z + Lift, DeltaTime, 12.f);
			Actor->SetActorLocation(Here);
			if (Now >= Mob.AttackUntil)
			{
				// The short grace keeps the walk clip running over a late report.
				Play(Mob, Now - Mob.MovedAt < 0.15 ? EAnim::Walk : EAnim::Idle);
			}
		}
	}
	for (int32 i = Pops.Num() - 1; i >= 0; --i)
	{
		if (Now - Pops[i].Born > 1.2)
		{
			Pops.RemoveAtSwap(i);
		}
	}
}

bool Mobs::LocationOf(uint32 Id, FVector& Out)
{
	const FMob* Mob = All.Find(Id);
	const AActor* Actor = Mob ? Mob->Actor.Get() : nullptr;
	if (!Actor)
	{
		return false;
	}
	Out = Actor->GetActorLocation();
	return true;
}

void Mobs::Visible(TArray<FView>& Out)
{
	for (const TPair<uint32, FMob>& Pair : All)
	{
		const FMob& Mob = Pair.Value;
		const AActor* Actor = Mob.Actor.Get();
		if (Actor && (!Mob.bDead || FPlatformTime::Seconds() < Mob.LandsAt) && Mob.Type >= 1)
		{
			const float Size = Actor->GetActorScale3D().Z;
			Out.Add({ Pair.Key, Actor->GetActorLocation() - FVector(0, 0, CapsuleHalf * Size), 215.f * Size, 75.f * Size,
				Kinds[Mob.Type - 1].Name, Mob.ShownPercent });
		}
	}
}

void Mobs::Numbers(TArray<FNumber>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FPop& Pop : Pops)
	{
		if (Now >= Pop.Born) Out.Add({ Pop.Text, Pop.Where, float(Now - Pop.Born), FLinearColor(Pop.Color) });
	}
}

uint32 Mobs::IdOf(const AActor* Actor)
{
	for (const TPair<uint32, FMob>& Pair : All)
	{
		if (Pair.Value.Actor.Get() == Actor)
		{
			return Pair.Key;
		}
	}
	return 0;
}

bool Mobs::TileOf(uint32 Id, FIntPoint& Tile)
{
	const FMob* Mob = All.Find(Id);
	if (!Mob || Mob->bDead)
	{
		return false;
	}
	Tile = Mob->Tile;
	return true;
}

bool Mobs::TypeOf(uint32 Id, uint8& Type)
{
	const FMob* Mob = All.Find(Id);
	if (!Mob) { return false; }
	Type = Mob->Type;
	return true;
}

void Mobs::Clear()
{
	for (TPair<uint32, FMob>& Pair : All)
	{
		if (AActor* Actor = Pair.Value.Actor.Get())
		{
			Actor->Destroy();
		}
	}
	All.Reset();
	Pops.Reset();
}
