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
	constexpr int32 MostDrops = 250;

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
	enum ELook { WaterSkin, Shine, Rock, Dust, Spark, Looks };
	struct FLook { FLinearColor Color, Rim; float Core; };       // Core: how solid the middle is
	const FLook LookOf[Looks] = {
		{ FLinearColor(0.25f, 0.72f, 1.f), FLinearColor(0.85f, 0.97f, 1.f), 0.28f },
		{ FLinearColor(0.92f, 0.98f, 1.f), FLinearColor(1.f, 1.f, 1.f), 0.85f },
		{ FLinearColor(0.09f, 0.085f, 0.08f), FLinearColor(0.35f, 0.32f, 0.28f), 1.f },
		{ FLinearColor(0.45f, 0.33f, 0.18f), FLinearColor(0.6f, 0.48f, 0.3f), 0.45f },
		{ FLinearColor(0.15f, 1.f, 0.45f), FLinearColor(0.8f, 1.f, 0.85f), 0.9f },
	};
	TWeakObjectPtr<UInstancedStaticMeshComponent> Sets[Looks];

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
			Look->SetVectorParameterValue(TEXT("Color"), LookOf[i].Color);
			Look->SetVectorParameterValue(TEXT("Rim"), LookOf[i].Rim);
			Look->SetScalarParameterValue(TEXT("Core"), LookOf[i].Core);
			Set->SetMaterial(0, Look);
			if (i == 0) { Actor->SetRootComponent(Set); } else { Set->SetupAttachment(Actor->GetRootComponent()); }
			Set->RegisterComponent();
			Sets[i] = Set;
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
		if (UInstancedStaticMeshComponent* Set = Sets[i].Get())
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
