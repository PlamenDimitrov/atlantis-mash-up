#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "CityNpc.generated.h"

class UBoxComponent;
class UStaticMeshComponent;
class UTextRenderComponent;

/** Placeable city character. The keeper ID identifies the corresponding server interaction point. */
UCLASS(Blueprintable)
class ACityNpc : public AActor
{
	GENERATED_BODY()

public:
	ACityNpc();
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnConstruction(const FTransform& Transform) override;
	static void Populate(UWorld& World, const FString& Level);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "City NPC")
	int32 KeeperId = 0;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "City NPC")
	FText DisplayName;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "City NPC", meta = (MultiLine = true))
	FText Dialogue;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "City NPC")
	TObjectPtr<UStaticMeshComponent> Model;

private:
	UPROPERTY(VisibleAnywhere, Category = "City NPC")
	TObjectPtr<UBoxComponent> HitBox;

	UPROPERTY(VisibleAnywhere, Category = "City NPC")
	TObjectPtr<UTextRenderComponent> Label;
};
