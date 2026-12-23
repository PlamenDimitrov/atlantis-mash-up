#include "ShotFx.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"

namespace
{
	constexpr double Speed = 1500.0;                 // cm per second
	constexpr double LeastFlight = 0.16, MostFlight = 0.36;     // slow enough to be seen flying
	constexpr int32 MostDrops = 600;

	/** One sphere: it moves from From with Velocity under Gravity, or flies to To when bFlies. Sizes are diameters in cm. */
	struct FBall
	{
		FVector From, To, Velocity;
		double Born, Life;
		float Size, EndSize, Gravity;
		bool bFlies;
		int32 Look;                  // which set it is drawn with
	};
	TArray<FBall> Balls;

	TWeakObjectPtr<AActor> Holder;
	enum ELook { WaterSkin, Shine, Rock, Dust, Spark, Leaf, Flame, Magma, Shade, Brass, Looks };
	struct FLook { FLinearColor Color, Rim; float Core; };       // Core: how solid the middle is
	const FLook Paints[Looks] = {
		{ FLinearColor(0.25f, 0.72f, 1.f), FLinearColor(0.85f, 0.97f, 1.f), 0.28f },
		{ FLinearColor(0.92f, 0.98f, 1.f), FLinearColor(1.f, 1.f, 1.f), 0.85f },
		{ FLinearColor(0.09f, 0.085f, 0.08f), FLinearColor(0.35f, 0.32f, 0.28f), 1.f },
		{ FLinearColor(0.45f, 0.33f, 0.18f), FLinearColor(0.6f, 0.48f, 0.3f), 0.45f },
		{ FLinearColor(0.15f, 1.f, 0.45f), FLinearColor(0.8f, 1.f, 0.85f), 0.9f },
		{ FLinearColor(0.12f, 0.5f, 0.05f), FLinearColor(0.55f, 0.95f, 0.25f), 0.95f },
		{ FLinearColor(1.f, 0.28f, 0.03f), FLinearColor(1.f, 0.8f, 0.25f), 0.8f },
		{ FLinearColor(0.45f, 0.04f, 0.01f), FLinearColor(1.f, 0.4f, 0.08f), 1.f },
		{ FLinearColor(0.3f, 0.04f, 0.55f), FLinearColor(0.85f, 0.35f, 1.f), 0.8f },
		{ FLinearColor(0.9f, 0.6f, 0.2f), FLinearColor(1.f, 0.92f, 0.65f), 0.9f },
	};
	TWeakObjectPtr<UInstancedStaticMeshComponent> Layers[Looks];

	bool Ready(UWorld& World)
	{
		if (Holder.IsValid() && Holder->GetWorld() == &World)
		{
			return true;
		}
		Balls.Reset();
		UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
		UMaterialInterface* Material = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Effects/M_WaterShot.M_WaterShot"));
		AActor* Actor = Sphere && Material ? World.SpawnActor<AActor>() : nullptr;
		if (!Actor)
		{
			return false;
		}
		Holder = Actor;
		for (int32 i = 0; i < Looks; ++i)
		{
			UInstancedStaticMeshComponent* Set = NewObject<UInstancedStaticMeshComponent>(Actor);
			Set->SetMobility(EComponentMobility::Movable);
			Set->SetStaticMesh(Sphere);
			Set->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Set->SetCastShadow(false);
			Set->SetCanEverAffectNavigation(false);
			UMaterialInstanceDynamic* Look = UMaterialInstanceDynamic::Create(Material, Set);
			Look->SetVectorParameterValue(TEXT("Color"), Paints[i].Color);
			Look->SetVectorParameterValue(TEXT("Rim"), Paints[i].Rim);
			Look->SetScalarParameterValue(TEXT("Core"), Paints[i].Core);
			Set->SetMaterial(0, Look);
			if (i == 0) { Actor->SetRootComponent(Set); } else { Set->SetupAttachment(Actor->GetRootComponent()); }
			Set->RegisterComponent();
			Layers[i] = Set;
		}
		return true;
	}

	void Add(const FBall& Ball)
	{
		if (Balls.Num() < MostDrops) { Balls.Add(Ball); }
	}

	/** A bit of water thrown from At. */
	void Fling(const FVector& At, const FVector& Velocity, double Born, double Life, float Size, float Gravity, int32 Look)
	{
		Add({ At, At, Velocity, Born, Life, Size, Size * 0.3f, Gravity, false, Look });
	}

	/** The Flat and Low presets (lowest material quality) keep the bubble and the splash and drop the decoration. */
	bool Plain()
	{
		static IConsoleVariable* Quality = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MaterialQualityLevel"));
		return Quality && Quality->GetInt() == 0;
	}
}

float ShotFx::Water(APawn& Shooter, const FVector& Muzzle, const FVector& Target, bool bMiss)
{
	UWorld* World = Shooter.GetWorld();
	if (!World || !Ready(*World))
	{
		return 0.f;
	}
	const double Now = FPlatformTime::Seconds();
	const FVector Way = (Target - Muzzle).GetSafeNormal2D();
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way);
	// a miss goes past the target and down to the ground
	const FVector To = bMiss ? Target + Way * 120.0 + Side * FMath::FRandRange(-90.f, 90.f) - FVector(0, 0, 80)
		: Target - Way * 40.0 + FVector(0, 0, 30);
	const double Flight = FMath::Clamp(FVector::Dist(Muzzle, To) / Speed, LeastFlight, MostFlight);
	const bool bPlain = Plain();

	Add({ Muzzle, To, FVector::ZeroVector, Now, Flight, 46.f, 54.f, 0.f, true, WaterSkin });
	Add({ Muzzle + FVector(0, 0, 8), To + FVector(0, 0, 8), FVector::ZeroVector, Now, Flight, 15.f, 15.f, 0.f, true, Shine });
	if (!bPlain)
	{
		// a tail of two smaller bubbles a moment behind
		Add({ Muzzle, To, FVector::ZeroVector, Now + 0.035, Flight, 28.f, 20.f, 0.f, true, WaterSkin });
		Add({ Muzzle, To, FVector::ZeroVector, Now + 0.065, Flight, 18.f, 12.f, 0.f, true, WaterSkin });
	}

	// the splash, born when the bubble arrives: the skin bursting, drops falling and a ring spreading
	const double Lands = Now + Flight;
	Add({ To, To, FVector::ZeroVector, Lands, 0.22, 60.f, 190.f, 0.f, false, WaterSkin });
	Add({ To, To, FVector::ZeroVector, Lands, 0.09, 90.f, 30.f, 0.f, false, Shine });      // the flash of the hit
	const int32 Thrown = bPlain ? 8 : 18;
	for (int32 i = 0; i < Thrown; ++i)
	{
		const float Angle = i * UE_TWO_PI / Thrown + FMath::FRandRange(-0.25f, 0.25f);
		const FVector Out(FMath::Cos(Angle), FMath::Sin(Angle), 0);
		Fling(To, Out * FMath::FRandRange(220.f, 450.f) + FVector(0, 0, FMath::FRandRange(150.f, 430.f)), Lands,
			FMath::FRandRange(0.28, 0.45), FMath::FRandRange(12.f, 22.f), 1300.f, i % 4 == 0 ? Shine : WaterSkin);
		if (!bPlain && i % 2 == 0)
		{
			Fling(FVector(To.X, To.Y, Target.Z - 70), Out * 260.f, Lands, 0.3, 13.f, 0.f, Shine);
		}
	}

	// small bubbles rising around the shooter
	const int32 Rising = bPlain ? 0 : 8;
	for (int32 i = 0; i < Rising; ++i)
	{
		const float Angle = i * UE_TWO_PI / Rising + FMath::FRandRange(-0.4f, 0.4f);
		const float Away = FMath::FRandRange(40.f, 75.f);
		const FVector At = Shooter.GetActorLocation() + FVector(FMath::Cos(Angle) * Away, FMath::Sin(Angle) * Away, FMath::FRandRange(-70.f, 10.f));
		const float Size = FMath::FRandRange(6.f, 14.f);
		Add({ At, At, FVector(0, 0, FMath::FRandRange(90.f, 170.f)), Now + FMath::FRandRange(0.0, 0.25),
			FMath::FRandRange(0.6, 1.0), Size * 0.6f, Size, 0.f, false, WaterSkin });
	}
	return float(Flight);
}

float ShotFx::Stone(APawn& Shooter, const FVector& Pouch, const FVector& Target, bool bMiss, float Release)
{
	UWorld* World = Shooter.GetWorld();
	if (!World || !Ready(*World))
	{
		return 0.f;
	}
	const double Leaves = FPlatformTime::Seconds() + Release;
	const FVector Way = (Target - Pouch).GetSafeNormal2D();
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way);
	// a miss drops past the target
	const FVector To = bMiss ? Target + Way * 130.0 + Side * FMath::FRandRange(-80.f, 80.f) - FVector(0, 0, 85) : Target - Way * 40.0 + FVector(0, 0, 30);
	const double Flight = FMath::Clamp(FVector::Dist(Pouch, To) / Speed, LeastFlight, MostFlight);

	Add({ Pouch, To, FVector::ZeroVector, Leaves, Flight, 27.f, 27.f, 0.f, true, Rock });
	for (int32 i = 1; i <= 3; ++i)
	{
		// a short trail, so the eye can follow it
		Add({ Pouch, To, FVector::ZeroVector, Leaves + i * 0.025, Flight, 18.f - i * 4.f, 12.f - i * 3.f, 0.f, true, Dust });
	}

	// where it strikes: a puff of dust and chips of stone
	const bool bPlain = Plain();
	const double Lands = Leaves + Flight;
	Add({ To, To, FVector::ZeroVector, Lands, 0.28, 45.f, 140.f, 0.f, false, Dust });
	Add({ To, To, FVector::ZeroVector, Lands, 0.09, 65.f, 20.f, 0.f, false, Shine });
	const int32 Chips = bPlain ? 4 : 10;
	for (int32 i = 0; i < Chips; ++i)
	{
		const float Angle = i * UE_TWO_PI / Chips + FMath::FRandRange(-0.4f, 0.4f);
		const FVector Out(FMath::Cos(Angle), FMath::Sin(Angle), 0);
		Fling(To, Out * FMath::FRandRange(120.f, 260.f) + FVector(0, 0, FMath::FRandRange(80.f, 260.f)), Lands,
			FMath::FRandRange(0.22, 0.35), FMath::FRandRange(8.f, 13.f), 1400.f, Rock);
		if (!bPlain && i % 2 == 0)
		{
			Fling(To, Out * 110.f + FVector(0, 0, 60), Lands, 0.3, 24.f, 0.f, Dust);
		}
	}
	return float(Release + Flight);
}

float ShotFx::Zap(APawn& Shooter, const FVector& From, const FVector& Target, bool bMiss)
{
	UWorld* World = Shooter.GetWorld();
	if (!World || !Ready(*World))
	{
		return 0.f;
	}
	const double Now = FPlatformTime::Seconds();
	const FVector Way = (Target - From).GetSafeNormal2D();
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way);
	const FVector To = bMiss ? Target + Way * 110.0 + Side * FMath::FRandRange(-80.f, 80.f) - FVector(0, 0, 85)
		: Target - Way * 40.0 + FVector(0, 0, 30);
	const double Flight = FMath::Clamp(FVector::Dist(From, To) / Speed, LeastFlight, MostFlight);
	Add({ From, From, FVector::ZeroVector, Now, 0.08, 45.f, 10.f, 0.f, false, Spark });       // the drone's muzzle flash
	for (int32 i = 0; i < 5; ++i)
	{
		Add({ From, To, FVector::ZeroVector, Now + i * 0.014, Flight, 18.f - i * 3.f, 16.f - i * 3.f, 0.f, true, i == 0 ? Shine : Spark });
	}
	const double Lands = Now + Flight;
	Add({ To, To, FVector::ZeroVector, Lands, 0.14, 35.f, 100.f, 0.f, false, Spark });
	const int32 Sparks = Plain() ? 4 : 9;
	for (int32 i = 0; i < Sparks; ++i)
	{
		const float Angle = i * UE_TWO_PI / Sparks + FMath::FRandRange(-0.4f, 0.4f);
		const FVector Out(FMath::Cos(Angle), FMath::Sin(Angle), 0);
		Fling(To, Out * FMath::FRandRange(180.f, 340.f) + FVector(0, 0, FMath::FRandRange(40.f, 260.f)), Lands,
			FMath::FRandRange(0.16, 0.28), FMath::FRandRange(6.f, 10.f), 900.f, Spark);
	}
	return float(Flight);
}

namespace
{
	/** Balls thrown out in a circle, upwards by Rise. */
	void Burst(const FVector& At, double Born, int32 Count, float Out, float Rise, float Size, double Life, float Gravity, int32 Look)
	{
		for (int32 i = 0; i < Count; ++i)
		{
			const float Angle = i * UE_TWO_PI / Count + FMath::FRandRange(-0.35f, 0.35f);
			Fling(At, FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0) * Out * FMath::FRandRange(0.6f, 1.1f) + FVector(0, 0, Rise * FMath::FRandRange(0.5f, 1.1f)),
				Born, Life * FMath::FRandRange(0.75f, 1.1f), Size * FMath::FRandRange(0.7f, 1.2f), Gravity, Look);
		}
	}

	/** The bright trail of a blade: from high on one side to low on the other, thick in the middle, seen a moment after it passes. */
	void Cut(const FVector& Centre, const FVector& Side, float Radius, float Thick, double Born, int32 Look, float Drop = 0.8f)
	{
		const int32 Steps = FMath::Clamp(int32(Radius * (Plain() ? 0.2f : 0.45f)), 9, 36);      // close enough to read as one stroke
		for (int32 i = 0; i < Steps; ++i)
		{
			const float Part = float(i) / (Steps - 1), Angle = FMath::DegreesToRadians(150.f - 190.f * Part);
			const FVector At = Centre + Side * FMath::Cos(Angle) * Radius + FVector(0, 0, FMath::Sin(Angle) * Radius * Drop);
			Add({ At, At, FVector::ZeroVector, Born + Part * 0.09, 0.17, Thick * (0.35f + 0.65f * FMath::Sin(Part * UE_PI)), 2.f, 0.f, false, Look });
		}
	}
}

float ShotFx::Strike(APawn& Own, EStrike Style, const FVector& From, const FVector& Target, bool bMiss, float Size, float Contact)
{
	UWorld* World = Own.GetWorld();
	if (Style == EStrike::None || !World || !Ready(*World))
	{
		return 0.f;
	}
	const bool bPlain = Plain();
	const int32 Few = bPlain ? 2 : 1;                 // the counts below are divided by it
	const double Hits = FPlatformTime::Seconds() + Contact;
	const FVector Way = (Target - From).GetSafeNormal2D();
	const FVector Side = FVector::CrossProduct(FVector::UpVector, Way);
	const FVector Body = Target - Way * 35.0 + FVector(0, 0, 15);
	const FVector Floor = Target - Way * 30.0 - FVector(0, 0, 82);

	auto Slam = [&](float Reach, int32 Chip, int32 Chips)
	{
		// a ring of dust along the ground and pieces jumping up
		for (int32 i = 0; i < 14 / Few; ++i)
		{
			const float Angle = i * UE_TWO_PI * Few / 14;
			Add({ Floor, Floor, FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0.12f) * Reach * 3.f, Hits, 0.34, 20.f, 44.f, 0.f, false, Dust });
		}
		Burst(Floor, Hits, Chips / Few, Reach * 1.6f, 380.f, 15.f, 0.45, 1300.f, Chip);
	};
	auto Fly = [&](float Wide, int32 Core, int32 Tail, int32 Trail) -> double
	{
		const FVector Leaves = From + Way * 45.0 * Size + FVector(0, 0, 35.0 * Size);
		const FVector To = bMiss ? Target + Way * 120.0 + Side * FMath::FRandRange(-85.f, 85.f) - FVector(0, 0, 80) : Body;
		const double Flight = FMath::Clamp(FVector::Dist(Leaves, To) / 1200.0, 0.18, 0.45);
		Add({ Leaves, To, FVector::ZeroVector, Hits, Flight, Wide, Wide, 0.f, true, Core });
		for (int32 i = 1; i <= Trail / Few; ++i)
		{
			Add({ Leaves, To, FVector::ZeroVector, Hits + i * 0.02 * Few, Flight, Wide * (1.f - 0.8f * i * Few / (Trail + 1)), Wide * 0.2f, 0.f, true, Tail });
		}
		return Hits + Flight;
	};
	const FVector Struck = bMiss ? Target + Way * 120.0 - FVector(0, 0, 80) : Body;

	double Lands = Hits;
	switch (Style)
	{
	case EStrike::Dagger:
		Cut(Body, Side, 42.f, 13.f, Hits - 0.05, Shine);
		if (!bMiss) { Burst(Body, Hits, 6 / Few, 160.f, 150.f, 9.f, 0.35, 700.f, Leaf); }
		break;
	case EStrike::Sword:
		Cut(Body, Side, 62.f, 17.f, Hits - 0.05, Brass);
		Cut(Body, Side, 54.f, 9.f, Hits - 0.04, Shine);
		if (!bMiss) { Burst(Body, Hits, 8 / Few, 260.f, 200.f, 7.f, 0.25, 900.f, Brass); }
		break;
	case EStrike::Axe:
		Cut(Body, Side, 80.f, 26.f, Hits - 0.05, Shine, 1.f);
		if (!bMiss) { Burst(Body, Hits, 7 / Few, 240.f, 220.f, 9.f, 0.28, 900.f, Magma); Slam(70.f, Rock, 4); }
		break;
	case EStrike::Claws:      // over the hero rather than before him: this one is so big that its head would hide them
		for (int32 i = -1; i <= 1; ++i) { Cut(Target + Way * 20.0 + FVector(0, 0, 60 + i * 26.0) + Side * i * 8.0, Side, 60.f, 14.f, Hits - 0.05 + 0.02 * (i + 1), i ? Shade : Flame, 0.55f); }
		if (!bMiss) { Burst(Body, Hits, 10 / Few, 240.f, 260.f, 12.f, 0.4, 500.f, Shade); }
		break;
	case EStrike::FireBite:
		if (!bMiss) { Add({ Body, Body, FVector::ZeroVector, Hits, 0.16, 28.f, 66.f, 0.f, false, Flame }); }
		// two rows of teeth closing
		for (int32 i = -2; i <= 2; ++i)
		{
			const FVector Tooth = Body + Side * i * 13.0;
			Add({ Tooth + FVector(0, 0, 45), Tooth + FVector(0, 0, 6), FVector::ZeroVector, Hits - 0.1, 0.12, 13.f, 9.f, 0.f, true, Shine });
			Add({ Tooth - FVector(0, 0, 45), Tooth - FVector(0, 0, 6), FVector::ZeroVector, Hits - 0.1, 0.12, 13.f, 9.f, 0.f, true, Shine });
		}
		Burst(Body, Hits, 10 / Few, 90.f, 190.f, 12.f, 0.55, -80.f, Flame);          // embers going up
		break;
	case EStrike::RockPound: Slam(85.f, Rock, 12); break;
	case EStrike::ClubPound:
		Slam(100.f, Rock, 7);
		if (!bMiss) { Add({ Body, Body, FVector::ZeroVector, Hits, 0.08, 46.f, 12.f, 0.f, false, Shine }); Burst(Body, Hits, 8 / Few, 300.f, 120.f, 10.f, 0.2, 300.f, Shine); }
		break;
	case EStrike::RootPound:
		Slam(85.f, Leaf, 12);
		for (int32 i = 0; i < 5; ++i)        // roots shooting out of the ground
		{
			const float Angle = i * UE_TWO_PI / 5;
			const FVector Root = Floor + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0) * 38.0;
			for (int32 k = 0; k < 4; ++k) { Add({ Root, Root + FVector(0, 0, 22.0 * k), FVector::ZeroVector, Hits + 0.02 * k, 0.32, 20.f - 4.f * k, 5.f, 0.f, true, Dust }); }
		}
		break;
	case EStrike::Leaves:
		Lands = Fly(24.f, Spark, Leaf, 6);
		Burst(Struck, Lands, 12 / Few, 190.f, 170.f, 13.f, 0.5, 420.f, Leaf);
		break;
	case EStrike::Spear:
	{
		// a row of balls close together reads as a thrown shaft
		Lands = Fly(11.f, Shine, Brass, 0);
		const FVector Leaves = From + Way * 45.0 * Size + FVector(0, 0, 35.0 * Size);
		const FVector To = Struck;
		for (int32 i = 1; i <= 9; ++i) { Add({ Leaves - Way * 9.0 * i, To - Way * 9.0 * i, FVector::ZeroVector, Hits, Lands - Hits, 9.f, 9.f, 0.f, true, i < 3 ? Shine : Brass }); }
		Burst(Struck, Lands, 7 / Few, 200.f, 160.f, 7.f, 0.25, 900.f, Brass);
		break;
	}
	case EStrike::Boulder:
		Lands = Fly(44.f, Rock, Dust, 3);
		Add({ Struck, Struck, FVector::ZeroVector, Lands, 0.3, 50.f, 135.f, 0.f, false, Dust });
		Burst(Struck, Lands, 12 / Few, 250.f, 300.f, 16.f, 0.45, 1300.f, Rock);
		break;
	case EStrike::LavaBoulder:
		Lands = Fly(40.f, Magma, Flame, 6);
		Add({ Struck, Struck, FVector::ZeroVector, Lands, 0.2, 50.f, 150.f, 0.f, false, Flame });
		Burst(Struck, Lands, 12 / Few, 260.f, 320.f, 14.f, 0.5, 1100.f, Magma);
		break;
	case EStrike::FireBreath:
	{
		// a cone of flame that widens towards the target
		const FVector Mouth = From + Way * 60.0 * Size + FVector(0, 0, 25.0 * Size);
		const double Flight = FMath::Clamp(FVector::Dist(Mouth, Struck) / 1100.0, 0.18, 0.45);
		for (int32 i = 0; i < 24 / Few; ++i)
		{
			const FVector To = Struck + Side * FMath::FRandRange(-45.f, 45.f) + FVector(0, 0, FMath::FRandRange(-35.f, 35.f));
			Add({ Mouth, To, FVector::ZeroVector, Hits + 0.011 * Few * i, Flight, 12.f, FMath::FRandRange(34.f, 56.f), 0.f, true, i % 3 == 2 ? Magma : Flame });
		}
		Lands = Hits + Flight;
		Burst(Struck, Lands + 0.1, 8 / Few, 90.f, 200.f, 12.f, 0.5, -60.f, Flame);
		break;
	}
	case EStrike::Bite:
		// two rows of teeth closing, then a puff of bubbles
		for (int32 i = -2; i <= 2; ++i)
		{
			const FVector Tooth = Body + Side * i * 14.0;
			Add({ Tooth + FVector(0, 0, 50), Tooth + FVector(0, 0, 6), FVector::ZeroVector, Hits - 0.1, 0.13, 15.f, 10.f, 0.f, true, Shine });
			Add({ Tooth - FVector(0, 0, 50), Tooth - FVector(0, 0, 6), FVector::ZeroVector, Hits - 0.1, 0.13, 15.f, 10.f, 0.f, true, Shine });
		}
		if (!bMiss) { Burst(Body, Hits, 10 / Few, 130.f, 170.f, 15.f, 0.6, -120.f, WaterSkin); }
		break;
	case EStrike::Shock:
		Lands = Fly(26.f, Shine, Spark, 7);
		if (!bMiss) { Add({ Struck, Struck, FVector::ZeroVector, Lands, 0.18, 40.f, 130.f, 0.f, false, Spark }); }
		Burst(Struck, Lands, 14 / Few, 320.f, 240.f, 10.f, 0.3, 500.f, Spark);
		break;
	case EStrike::Spines:
		// a fan of three thin spines
		for (int32 k = -1; k <= 1; ++k)
		{
			const FVector Leaves = From + Way * 40.0 * Size + FVector(0, 0, 25.0 * Size) + Side * k * 22.0, To = Struck + Side * k * 16.0;
			const double Flight = FMath::Clamp(FVector::Dist(Leaves, To) / 1300.0, 0.16, 0.42);
			for (int32 i = 0; i < 6; ++i) { Add({ Leaves - Way * 8.0 * i, To - Way * 8.0 * i, FVector::ZeroVector, Hits, Flight, 9.f - i, 9.f - i, 0.f, true, i < 3 ? Shine : Spark }); }
			Lands = Hits + Flight;
		}
		Burst(Struck, Lands, 9 / Few, 170.f, 150.f, 8.f, 0.3, 500.f, Leaf);
		break;
	case EStrike::WaterJet:
		// the jet and its pool are drawn by the overlay; these are the drops of the splash
		Burst(Floor, Hits, 20 / Few, 420.f, 620.f, 26.f, 0.7, 1300.f, WaterSkin);
		Burst(Floor, Hits, 10 / Few, 260.f, 760.f, 14.f, 0.75, 1300.f, Shine);
		break;
	default: break;
	}
	return float(Lands - Hits + Contact);
}

void ShotFx::Beam(APawn& Own, const FVector& From, const FVector& To, float Delay)
{
	UWorld* World = Own.GetWorld();
	if (!World || !Ready(*World))
	{
		return;
	}
	const double Now = FPlatformTime::Seconds() + Delay;
	// a row of overlapping balls reads as a line; they thin out over the second
	const int32 Steps = FMath::Clamp(int32(FVector::Dist(From, To) / (Plain() ? 30.0 : 16.0)), 4, 45);
	for (int32 i = 0; i <= Steps; ++i)
	{
		const FVector At = FMath::Lerp(From, To, double(i) / Steps);
		Add({ At, At, FVector::ZeroVector, Now, 1.0, 26.f, 3.f, 0.f, false, Spark });
		if (i % 2 == 0)
		{
			Add({ At, At, FVector::ZeroVector, Now, 0.55, 14.f, 2.f, 0.f, false, Shine });
		}
	}
	Add({ From, From, FVector::ZeroVector, Now, 0.3, 55.f, 10.f, 0.f, false, Spark });
	Add({ To, To, FVector::ZeroVector, Now, 0.35, 40.f, 100.f, 0.f, false, Spark });
}

void ShotFx::Bubble(UWorld& World, const FVector& At)
{
	// decoration never takes the room of a fight's shots
	if (Plain() || Balls.Num() > MostDrops / 2 || !Ready(World))
	{
		return;
	}
	const float Size = FMath::FRandRange(5.f, 11.f);
	Add({ At, At, FVector(FMath::FRandRange(-14.f, 14.f), FMath::FRandRange(-14.f, 14.f), FMath::FRandRange(45.f, 80.f)),
		FPlatformTime::Seconds(), FMath::FRandRange(0.7, 1.2), Size * 0.6f, Size, 0.f, false, WaterSkin });
}

void ShotFx::Drip(UWorld& World, const FVector& At, double FloorZ)
{
	const double Height = At.Z - FloorZ;
	if (Plain() || Height < 5.0 || Height > 400.0 || Balls.Num() > MostDrops / 2 || !Ready(World))
	{
		return;
	}
	constexpr float Gravity = 900.f;
	const double Now = FPlatformTime::Seconds(), Fall = FMath::Sqrt(2.0 * Height / Gravity);
	const float Size = FMath::FRandRange(6.f, 10.f);
	Add({ At, At, FVector::ZeroVector, Now, Fall, Size, Size * 0.8f, Gravity, false, FMath::RandBool() ? WaterSkin : Shine });
	// three little drops jump up where it lands
	const FVector Floor(At.X, At.Y, FloorZ + 2.0);
	const float Turn = FMath::FRandRange(0.f, UE_TWO_PI);
	for (int32 i = 0; i < 3; ++i)
	{
		const float Angle = Turn + i * UE_TWO_PI / 3.f;
		Fling(Floor, FVector(FMath::Cos(Angle) * 55.f, FMath::Sin(Angle) * 55.f, 110.f), Now + Fall, 0.22, 5.f, Gravity, Shine);
	}
}

void ShotFx::Spray(UWorld& World, const FVector& At, const FVector& Velocity)
{
	if (Plain() || Balls.Num() > MostDrops / 2 || !Ready(World))
	{
		return;
	}
	Fling(At, Velocity, FPlatformTime::Seconds(), FMath::FRandRange(0.3, 0.5), FMath::FRandRange(8.f, 16.f), 1100.f, FMath::RandRange(0, 3) == 0 ? Shine : WaterSkin);
}

void ShotFx::Tick()
{
	if (!Holder.IsValid())
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	Balls.RemoveAllSwap([Now](const FBall& Ball) { return Now - Ball.Born > Ball.Life; });
	TArray<FTransform> Shown[Looks];
	for (const FBall& Ball : Balls)
	{
		const double Since = Now - Ball.Born;
		if (Since < 0)
		{
			continue;                 // not born yet
		}
		const float Part = float(Since / Ball.Life);
		const float Size = FMath::Lerp(Ball.Size, Ball.EndSize, Part) / 100.f;      // the engine sphere is 100 cm
		FVector At, Scale(Size);
		if (Ball.bFlies)
		{
			At = FMath::Lerp(Ball.From, Ball.To, Part);
			At.Z += FMath::Sin(Part * UE_PI) * 18.0;
			// a balloon full of water wobbles, a stone does not
			const float Wobble = Ball.Look != WaterSkin ? 0.f : 0.16f * FMath::Sin(float(Since) * 55.f);
			Scale *= FVector(1.f + Wobble, 1.f - Wobble, 1.f + Wobble * 0.5f);
		}
		else
		{
			At = Ball.From + Ball.Velocity * Since - FVector(0, 0, 0.5 * Ball.Gravity * Since * Since);
		}
		Shown[Ball.Look].Emplace(FQuat::Identity, At, Scale);
	}
	for (int32 i = 0; i < Looks; ++i)
	{
		if (UInstancedStaticMeshComponent* Set = Layers[i].Get())
		{
			Set->ClearInstances();
			if (Shown[i].Num()) { Set->AddInstances(Shown[i], false, true); }
		}
	}
}

void ShotFx::Clear()
{
	Balls.Reset();
	if (AActor* Actor = Holder.Get()) { Actor->Destroy(); }
	Holder.Reset();
}

#if !UE_BUILD_SHIPPING
#include "Engine/Engine.h"

/** Atlantis.Strike <style 1-14> <x> <y> <z> <seconds before or after it lands> <size>: a hit effect standing still in the open level, to take a
 * picture of it without Play. The struck one stands 110 cm along Y, or 330 for the kinds that throw. Several calls add up; without arguments they are taken away. */
static FAutoConsoleCommandWithWorldAndArgs StrikeShot(TEXT("Atlantis.Strike"), TEXT("Shows a monster's hit effect standing still"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
{
	if (!World || World->IsGameWorld()) { return; }
	if (Args.Num() < 6) { ShotFx::Clear(); return; }
	APawn* Own = World->SpawnActor<APawn>();
	if (!Own) { return; }
	const TArray<FBall> Kept = Holder.IsValid() ? Balls : TArray<FBall>();
	Balls.Reset();
	const FVector From(FCString::Atod(*Args[1]), FCString::Atod(*Args[2]), FCString::Atod(*Args[3]));
	const float Lands = ShotFx::Strike(*Own, ShotFx::EStrike(FCString::Atoi(*Args[0])), From, FVector(From.X, From.Y + (FCString::Atoi(*Args[0]) < 9 ? 110 : 330), From.Z + 90.0 * (1.0 - FCString::Atof(*Args[5]))), false, FCString::Atof(*Args[5]), 0.41f);
	Own->Destroy();
	const double Now = FPlatformTime::Seconds(), Age = Lands + FCString::Atof(*Args[4]);
	Balls.RemoveAllSwap([&](const FBall& Ball) { return Now + Age < Ball.Born || Now + Age > Ball.Born + Ball.Life; });
	for (FBall& Ball : Balls)
	{
		const double Since = Now + Age - Ball.Born;      // where it is then, and it stays there
		const float Part = float(Since / Ball.Life);
		FVector At = Ball.bFlies ? FMath::Lerp(Ball.From, Ball.To, double(Part)) : Ball.From + Ball.Velocity * Since - FVector(0, 0, 0.5 * Ball.Gravity * Since * Since);
		if (Ball.bFlies) { At.Z += FMath::Sin(Part * UE_PI) * 18.0; }
		const float Size = FMath::Lerp(Ball.Size, Ball.EndSize, Part);
		Ball = { At, At, FVector::ZeroVector, Now - 1, 1e6, Size, Size, 0.f, false, Ball.Look };
	}
	Balls.Append(Kept);
	ShotFx::Tick();
}));
#endif
