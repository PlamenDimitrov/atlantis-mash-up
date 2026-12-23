#pragma once

#include "CoreMinimal.h"

namespace GameMaps
{
	struct FDestination
	{
		uint8 Id;
		const TCHAR* Level;
		const TCHAR* Label;
		const TCHAR* Package;
	};

	inline constexpr FDestination All[] = {
		{ 1, TEXT("L_LandCity"), TEXT("Land City"), TEXT("/Game/Maps/L_LandCity") },
		{ 2, TEXT("L_WaterCity1"), TEXT("Water City"), TEXT("/Game/Maps/L_WaterCity1") },
		{ 3, TEXT("L_Dungeon"), TEXT("The Under-Labyrinth"), TEXT("/Game/Maps/L_Dungeon") },
		{ 4, TEXT("L_WaterCity2"), TEXT("Port Mercy"), TEXT("/Game/Maps/L_WaterCity2") },
	};

	inline const FDestination* Find(int32 Id)
	{
		return Id >= 1 && Id <= UE_ARRAY_COUNT(All) ? &All[Id - 1] : nullptr;
	}

	/** Every city of the game for the teleport list, by level. Id 0: its map is not built yet. */
	struct FCity { int32 Id; const TCHAR* Name; int32 First; };
	inline TArray<FCity> Cities()
	{
		return { { 1, TEXT("Land City"), 0 }, { 2, TEXT("Water City"), 0 }, { 3, TEXT("The Under-Labyrinth"), 100 }, { 0, TEXT("Cinder Forum"), 200 },
			{ 0, TEXT("Ravnsfjord"), 300 }, { 0, TEXT("Hinokawa"), 400 }, { 4, TEXT("Port Mercy"), 500 }, { 0, TEXT("Meridian"), 600 } };
	}

	// Told by the server at login. Plain arrays: Live Coding does not construct new containers.
	/** The teleport list of the big map: the level a hero needs for a map id, 0 when it is not on the list. */
	inline int32 TeleportLevel[8] = {};
	inline int32 HeroLevel = 0;
	/** The map of each quest, in the order of UServerLink::Quests. */
	inline uint8 QuestMap[64] = {};

	inline bool MayTeleport(int32 Id) { return Id > 0 && Id < UE_ARRAY_COUNT(TeleportLevel) && TeleportLevel[Id] > 0 && HeroLevel >= TeleportLevel[Id]; }

	inline constexpr const TCHAR* ClientLevel = TEXT("L_ClientMenu");
	inline constexpr const TCHAR* ClientPackage = TEXT("/Game/Maps/L_ClientMenu");
}
