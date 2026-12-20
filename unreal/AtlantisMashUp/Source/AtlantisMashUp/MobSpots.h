#pragma once

#include "CoreMinimal.h"

/** Where monsters live, as the server told it: the maps draw a mark on each. */
namespace MobSpots
{
	struct FSpot
	{
		int32 MapId = 0;
		FIntPoint Tile; // the client's tile (server tile - 128)
		int32 Tier = 0; // 0 mob, 1 elite, 2 boss
		int32 MinLevel = 1, MaxLevel = 1;
	};

	/** The spots of the map the hero is on. */
	inline int32 CurrentMap = 0;
	inline TArray<FSpot> All;

	inline void Add(const FSpot& Spot)
	{
		All.RemoveAll([&Spot](const FSpot& Old) { return Old.MapId == Spot.MapId && Old.Tile == Spot.Tile; });
		All.Add(Spot);
	}
}
