#include "HeroFx.h"

#include "ShotFx.h"

#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"

namespace
{
	constexpr double KickSeconds = 0.18, ShotSeconds = 0.12, AimSeconds = 2.0;

	struct FKick
	{
		FVector Home = FVector::ZeroVector;     // where the mesh sits on the capsule
		double Started = -10, AimUntil = 0;
		float Push = 0;                         // forward, cm: negative is a recoil
	};
	TMap<TWeakObjectPtr<ACharacter>, FKick> Kicks;
	struct FLine { FVector From, To; double Born; bool bHeavy, bHostile; };
	TArray<FLine> Lines;
	constexpr double BurstSeconds = 0.55;
	struct FThrown { FVector From, To; double Born, Seconds; float Radius; };
	TArray<FThrown> Thrown;

	constexpr double LandSeconds = 0.45, TextSeconds = 0.8, CoinDelay = 0.03;
	struct FDrop
	{
		TWeakObjectPtr<APawn> Hero;
		FVector From;
		TArray<FVector> Spots;      // where each coin comes to rest, on the floor
		uint32 Amount;
		double Born, Pick;
	};
	TArray<FDrop> Drops;

	constexpr double NoteSeconds = 1.4;
	struct FRising { TWeakObjectPtr<APawn> Hero; FString Text; FLinearColor Color; float Higher; double Born; };
	TArray<FRising> Rising;

	struct FSpread { int32 Kind; FVector From, To; float Radius; double Born; };
	TArray<FSpread> Spreads;
	double AreaSeconds(int32 Kind) { return Kind == 1 ? 2.0 : Kind == 2 ? 1.4 : 0.75; }

	double DropEnd(const FDrop& Drop) { return Drop.Pick + Drop.Spots.Num() * CoinDelay + HeroFx::GoldFlySeconds + TextSeconds; }
}

void HeroFx::Aim(APawn& Hero, bool bAim)
{
	const FBoolProperty* Aiming = FindFProperty<FBoolProperty>(Hero.GetClass(), TEXT("bIsAiming"));
	UFunction* Toggle = Hero.FindFunction(FName(TEXT("ToggleAim")));
	if (Aiming && Toggle && Toggle->ParmsSize == 0 && Aiming->GetPropertyValue_InContainer(&Hero) != bAim)
	{
		Hero.ProcessEvent(Toggle, nullptr);
	}
}

void HeroFx::Shoot(APawn& Hero, const FVector& Target, bool bRanged, bool bHeavy, bool bStreak)
{
	ACharacter* Character = Cast<ACharacter>(&Hero);
	if (!Character || !Character->GetMesh())
	{
		return;
	}
	const FVector Way = (Target - Hero.GetActorLocation()).GetSafeNormal2D();
	if (!Way.IsNearlyZero())
	{
		Hero.SetActorRotation(Way.Rotation());
	}
	const bool bNew = !Kicks.Contains(Character);
	FKick& Kick = Kicks.FindOrAdd(Character);
	if (bNew)
	{
		Kick.Home = Character->GetMesh()->GetRelativeLocation();
	}
	const double Now = FPlatformTime::Seconds();
	Kick.Started = Now;
	Kick.AimUntil = Now + AimSeconds;
	Kick.Push = bRanged ? -14.f : 35.f;
	Aim(Hero, true);
	if (bRanged && bStreak)
	{
		Lines.Add({ Hero.GetActorLocation() + Way * 70.0 + FVector(0, 0, 30), Target + FVector(0, 0, 40), Now, bHeavy, false });
	}
}

void HeroFx::Bolt(const FVector& From, const FVector& To)
{
	Lines.Add({ From + FVector(0, 0, 60), To + FVector(0, 0, 40), FPlatformTime::Seconds(), false, true });
}

void HeroFx::Tick()
{
	const double Now = FPlatformTime::Seconds();
	for (auto It = Kicks.CreateIterator(); It; ++It)
	{
		ACharacter* Character = It->Key.Get();
		FKick& Kick = It->Value;
		if (!Character)
		{
			It.RemoveCurrent();
			continue;
		}
		const double Part = (Now - Kick.Started) / KickSeconds;
		const float Push = Part < 1.0 ? Kick.Push * FMath::Sin(Part * UE_PI) : 0.f;
		// the mesh's parent is the capsule, so +X is the way the hero faces
		Character->GetMesh()->SetRelativeLocation(Kick.Home + FVector(Push, 0, 0));
		if (Now > Kick.AimUntil)
		{
			Aim(*Character, false);
			Character->GetMesh()->SetRelativeLocation(Kick.Home);
			It.RemoveCurrent();
		}
	}
	ShotFx::Tick();
	Lines.RemoveAllSwap([Now](const FLine& Line) { return Now - Line.Born > ShotSeconds; });
	Spreads.RemoveAllSwap([Now](const FSpread& One) { return Now - One.Born > AreaSeconds(One.Kind); });
	Rising.RemoveAllSwap([Now](const FRising& One) { return !One.Hero.IsValid() || Now - One.Born > NoteSeconds; });
	Thrown.RemoveAllSwap([Now](const FThrown& One) { return Now - One.Born > One.Seconds + BurstSeconds; });
	Drops.RemoveAllSwap([Now](const FDrop& Drop) { return !Drop.Hero.IsValid() || Now - Drop.Born > DropEnd(Drop); });
}

void HeroFx::Shots(TArray<FShot>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FLine& Line : Lines)
	{
		Out.Add({ Line.From, Line.To, float((Now - Line.Born) / ShotSeconds), Line.bHeavy, Line.bHostile });
	}
}

void HeroFx::Clear()
{
	ShotFx::Clear();
	Kicks.Reset();
	Lines.Reset();
	Thrown.Reset();
	Drops.Reset();
	Rising.Reset();
	Spreads.Reset();
}

void HeroFx::Throw(const FVector& From, const FVector& To, float Seconds, float Radius)
{
	Thrown.Add({ From, To, FPlatformTime::Seconds(), FMath::Max(Seconds, 0.05f), Radius });
}

void HeroFx::Grenades(TArray<FGrenade>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FThrown& One : Thrown)
	{
		const double Since = Now - One.Born;
		const bool bFlying = Since < One.Seconds;
		Out.Add({ One.From, One.To, float(FMath::Min(Since / One.Seconds, 1.0)),
			bFlying ? -1.f : float((Since - One.Seconds) / BurstSeconds), One.Radius });
	}
}

void HeroFx::DropGold(APawn& Hero, const FVector& At, uint32 Amount, float PickSeconds)
{
	FDrop Drop;
	Drop.Hero = &Hero;
	Drop.From = At + FVector(0, 0, 70);
	Drop.Amount = Amount;
	Drop.Born = FPlatformTime::Seconds();
	Drop.Pick = PickSeconds;
	// more gold, more coins, within what stays readable
	const int32 Coins = FMath::Clamp<int32>(2 + Amount / 8, 1, 10);
	for (int32 i = 0; i < Coins; ++i)
	{
		const float Angle = i * UE_TWO_PI / Coins + FMath::FRandRange(-0.3f, 0.3f);
		const float Away = FMath::FRandRange(18.f, 55.f);
		Drop.Spots.Add(At + FVector(FMath::Cos(Angle) * Away, FMath::Sin(Angle) * Away, 3));
	}
	Drops.Add(MoveTemp(Drop));
}

void HeroFx::Golds(TArray<FGold>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FDrop& Drop : Drops)
	{
		const APawn* Hero = Drop.Hero.Get();
		if (!Hero)
		{
			continue;
		}
		const double Since = Now - Drop.Born;
		const FVector Chest = Hero->GetActorLocation() + FVector(0, 0, 20);
		FGold Gold;
		Gold.Amount = Drop.Amount;
		for (int32 i = 0; i < Drop.Spots.Num(); ++i)
		{
			const FVector Spot = Drop.Spots[i];
			const double Flying = Since - Drop.Pick - i * CoinDelay;
			if (Since < LandSeconds)
			{
				// out of the monster in an arc, then one small bounce
				const float Part = float(Since / LandSeconds);
				const float Move = FMath::Min(Part / 0.75f, 1.f);
				const float Up = Part < 0.75f ? FMath::Sin(Move * UE_PI) * 90.f : FMath::Sin((Part - 0.75f) / 0.25f * UE_PI) * 18.f;
				FVector Here = FMath::Lerp(Drop.From, Spot, Move);
				Here.Z += Up;
				Gold.Coins.Add({ Here, false });
			}
			else if (Flying <= 0)
			{
				Gold.Coins.Add({ Spot, true });
			}
			else if (Flying < GoldFlySeconds)
			{
				// lifts off and speeds up towards the hero, wherever the hero is by now
				const float Part = float(Flying / GoldFlySeconds);
				FVector Here = FMath::Lerp(Spot, Chest, Part * Part);
				Here.Z += FMath::Sin(Part * UE_PI) * 80.f;
				Gold.Coins.Add({ Here, false });
			}
		}
		const double Picked = Since - Drop.Pick - GoldFlySeconds;
		Gold.Text = Picked < 0 || Picked > TextSeconds ? -1.f : float(Picked / TextSeconds);
		Gold.Over = Chest + FVector(0, 0, 110);
		Out.Add(MoveTemp(Gold));
	}
}

void HeroFx::Note(APawn& Hero, const FString& Text, const FLinearColor& Color, float Higher)
{
	Rising.Add({ &Hero, Text, Color, Higher, FPlatformTime::Seconds() });
}

void HeroFx::Notes(TArray<FNote>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FRising& One : Rising)
	{
		if (const APawn* Hero = One.Hero.Get())
		{
			const float Age = float((Now - One.Born) / NoteSeconds);
			Out.Add({ Hero->GetActorLocation() + FVector(0, 0, 170 + One.Higher + Age * 70.f), One.Text, One.Color, Age });
		}
	}
}

void HeroFx::Area(int32 Kind, const FVector& From, const FVector& To, float Radius)
{
	Spreads.Add({ Kind, From, To, Radius, FPlatformTime::Seconds() });
}

void HeroFx::Areas(TArray<FArea>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FSpread& One : Spreads)
	{
		const float Since = float(Now - One.Born);
		Out.Add({ One.Kind, One.From, One.To, One.Radius, Since, FMath::Min(Since / float(AreaSeconds(One.Kind)), 1.f) });
	}
}
