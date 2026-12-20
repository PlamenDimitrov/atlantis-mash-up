#include "WalkMap.h"

#include "Mobs.h"
#include "CityNpc.h"
#include "OtherHeroes.h"

#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	constexpr uint8 Safe = 1, Blocked = 4;

	/** The map of the level the object is in, read once. Null when the level has none. */
	const TArray<uint8>* Tiles(const UObject* Context)
	{
		const UWorld* World = Context ? Context->GetWorld() : nullptr;
		if (!World)
		{
			return nullptr;
		}
		FString Level = World->GetMapName();
		Level.RemoveFromStart(World->StreamingLevelsPrefix);     // Play in the editor adds a prefix
		Level.RemoveFromStart(TEXT("L_"));
		static TMap<FString, TArray<uint8>> Loaded;
		static TWeakObjectPtr<const UWorld> LoadedFor;
		if (LoadedFor.Get() != World)
		{
			Loaded.Reset();                    // read again in a new level: the file may have been rebuilt
			LoadedFor = World;
		}
		TArray<uint8>* Map = Loaded.Find(Level);
		if (!Map)
		{
			Map = &Loaded.Add(Level);
			const FString File = FPaths::ProjectContentDir() / TEXT("WalkMaps") / (Level + TEXT(".bin"));
			if (!FFileHelper::LoadFileToArray(*Map, *File, FILEREAD_Silent) || Map->Num() != 256 * 256)
			{
				Map->Reset();
			}
		}
		return Map->Num() ? Map : nullptr;
	}

	bool IsBlocked(const TArray<uint8>& Map, int32 X, int32 Y)
	{
		const int32 SX = X + 128, SY = Y + 128;                  // server tile = client tile + 128
		return SX < 0 || SY < 0 || SX > 255 || SY > 255 || (Map[SY * 256 + SX] & Blocked) != 0;
	}
}

bool UWalkMapLibrary::IsTileBlocked(const UObject* Context, int32 X, int32 Y)
{
	const TArray<uint8>* Map = Tiles(Context);
	return Map && IsBlocked(*Map, X, Y);
}

bool UWalkMapLibrary::IsStepBlocked(const UObject* Context, int32 FromX, int32 FromY, int32 ToX, int32 ToY)
{
	// the player's own hero does not step onto another hero (the server's rule; copies just follow the server)
	const UWorld* World = Context ? Context->GetWorld() : nullptr;
	const APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
	const TArray<uint8>* Map = Tiles(Context);
	const bool bTown = Map && !IsBlocked(*Map, ToX, ToY) && ((*Map)[(ToY + 128) * 256 + ToX + 128] & Safe) != 0;
	if (Player && Player->GetPawn() == Context && !bTown && OtherHeroes::Occupies(World, ToX, ToY))     // in town heroes stand together
	{
		return true;
	}
	if (!Map)
	{
		return false;
	}
	return IsBlocked(*Map, ToX, ToY) || (FromX != ToX && FromY != ToY && (IsBlocked(*Map, ToX, FromY) || IsBlocked(*Map, FromX, ToY)));
}

bool UWalkMapLibrary::IsCursorOnTarget(const UObject* Context)
{
	const UWorld* World = Context ? Context->GetWorld() : nullptr;
	APlayerController* Player = World ? World->GetFirstPlayerController() : nullptr;
	if (!Player)
	{
		return false;
	}
	FHitResult Under;
	if (Player->GetHitResultUnderCursor(ECC_Camera, false, Under)
		&& (Mobs::IdOf(Under.GetActor()) != 0 || Cast<ACityNpc>(Under.GetActor())))
	{
		return true;
	}
	FVector From, Way;
	if (Player->DeprojectMousePositionToWorld(From, Way))
	{
		TArray<OtherHeroes::FView> Shown;
		OtherHeroes::Visible(Shown);
		for (const OtherHeroes::FView& Other : Shown)
		{
			if (FMath::PointDistToLine(Other.Location, Way, From) < 80.0)
			{
				return true;
			}
		}
	}
	return false;
}
