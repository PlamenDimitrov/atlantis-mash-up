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
		{ 2, TEXT("L_WaterCity1"), TEXT("Water City I"), TEXT("/Game/Maps/L_WaterCity1") },
		{ 3, TEXT("L_Dungeon"), TEXT("Dungeon"), TEXT("/Game/Maps/L_Dungeon") },
		{ 4, TEXT("L_WaterCity2"), TEXT("Water City II"), TEXT("/Game/Maps/L_WaterCity2") },
	};

	inline const FDestination* Find(int32 Id)
	{
		return Id >= 1 && Id <= UE_ARRAY_COUNT(All) ? &All[Id - 1] : nullptr;
	}

	inline constexpr const TCHAR* ClientLevel = TEXT("L_ClientMenu");
	inline constexpr const TCHAR* ClientPackage = TEXT("/Game/Maps/L_ClientMenu");
}
