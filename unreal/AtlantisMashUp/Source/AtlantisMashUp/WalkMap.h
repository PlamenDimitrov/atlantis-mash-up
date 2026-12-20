#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "WalkMap.generated.h"

/**
 * The client's copy of the server's walk maps (Content/WalkMaps/<map>.bin, written by build_walkmap.py), so the hero never
 * tries a step the server would refuse. Tiles are client tiles (-128 to 127). A level without a file has no rules.
 * The server's rule is the same (WalkMaps.java) and the server stays the one that decides.
 */
UCLASS()
class UWalkMapLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** The tile cannot be stood on: river, lava, wall, mountain, house, or off the map. */
	UFUNCTION(BlueprintPure, Category = "Walk map", meta = (WorldContext = "Context"))
	static bool IsTileBlocked(const UObject* Context, int32 X, int32 Y);

	/** The cursor is on a monster or another hero: such a tap selects it and must not walk the hero. */
	UFUNCTION(BlueprintPure, Category = "Walk map", meta = (WorldContext = "Context"))
	static bool IsCursorOnTarget(const UObject* Context);

	/** The step to a neighbour tile is refused: the tile is blocked, or a diagonal step would cut a blocked corner. */
	UFUNCTION(BlueprintPure, Category = "Walk map", meta = (WorldContext = "Context"))
	static bool IsStepBlocked(const UObject* Context, int32 FromX, int32 FromY, int32 ToX, int32 ToY);
};
