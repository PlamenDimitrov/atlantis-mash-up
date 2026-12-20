#pragma once

#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "MiniMap.generated.h"

class SWidget;
class UTextureRenderTarget2D;

/**
 * Minimap in the top right corner. The level is photographed from above once after it loads (not
 * every frame, so it costs almost nothing on a phone); after that only the hero's arrow and the
 * visible part of the picture move.
 */
UCLASS()
class UMiniMap : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override { return !IsTemplate(); }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMiniMap, STATGROUP_Tickables); }

	/** Where the hero is on the picture (0..1) and which way it faces on screen. False without a hero. */
	bool Locate(FVector2D& OutUv, FVector2D& OutForward, FString& OutLabel) const;

	/** Where a point of the world is on the picture (0..1). False before the picture is taken. */
	bool Place(const FVector& Point, FVector2D& OutUv) const;

	/** Walks the hero to a tile along a route round walls (the same as a tap on the big map). Auto mode uses it. */
	void GoTo(FIntPoint Tile);
	/** True while a route of GoTo (or of a tap on the map) is still being followed. */
	bool IsWalking() const;

private:
	void Photograph(UWorld& World);

	UPROPERTY()
	TObjectPtr<UTextureRenderTarget2D> Picture;

	FSlateBrush Brush;
	TSharedPtr<SWidget> Widget;
	TWeakObjectPtr<UWorld> ShownIn;
	float Age = 0.f;
	int32 Photos = 0;
	float Yaw = 0.f;
};
