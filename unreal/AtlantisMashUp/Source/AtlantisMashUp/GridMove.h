#pragma once

#include "CoreMinimal.h"
#include "Engine/LatentActionManager.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "GridMove.generated.h"

/**
 * One tile step of the hero Blueprint, at constant speed. MoveComponentTo drops the part of the last frame that runs past
 * its target, so a walk made of steps slows down at every tile (about six times a second). This one hands that rest of the
 * frame to the step that follows it.
 */
UCLASS()
class UGridMoveLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Moves the component to the target in Duration seconds, turning to Rotation on the way; continues when it arrives. */
	UFUNCTION(BlueprintCallable, Category = "Walk", meta = (Latent, LatentInfo = "Info", WorldContext = "Context"))
	static void StepTo(const UObject* Context, USceneComponent* Component, FVector Target, FRotator Rotation, float Duration, FLatentActionInfo Info);
};
