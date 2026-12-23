#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Brushes/SlateImageBrush.h"
#include "UObject/StrongObjectPtr.h"

class ACharacter;
class ASceneCapture2D;
class APointLight;
class UWorld;

/**
 * The hero's picture in the inventory window: a hidden copy of the hero (dressed by the same UHeroGear code, always at the full
 * model detail) stands far below the level, lit by its own lights, and a scene capture draws it into a small image.
 * The picture is drawn only when something changes (the window opens, an item changes, the player turns or zooms), never every
 * frame. Nothing here decides anything: it only shows what the server says the hero wears.
 */
class FHeroPreview
{
public:
	~FHeroPreview();

	/** Makes the hidden hero and shows it. Own is the player's hero (its Blueprint class is copied). */
	void Open(UWorld& World, const APawn& Own, uint8 HeroClass, uint32 Gear, uint8 Rare);
	void Close();
	bool IsOpen() const { return Pawn.IsValid(); }

	/** What the hero wears now (the server's numbers, see HeroGear.h). Draws again when the picture is open. */
	void Dress(uint8 HeroClass, uint32 Gear, uint8 Rare);
	/** Turn 0..360 degrees, Tilt -10..60 degrees (camera above), Zoom 0.26 (whole hero with a helm crest) .. 0.98 (head). Draws again. */
	void View(float Turn, float Tilt, float Zoom);

	const FSlateBrush* Brush() const { return &Image; }

	static constexpr int32 Width = 330, Height = 420;

private:
	void Draw();
	void DrawLater(float Seconds);
	void Aim();

	TWeakObjectPtr<UWorld> World;
	TWeakObjectPtr<ACharacter> Pawn;
	TWeakObjectPtr<ASceneCapture2D> Camera;
	TWeakObjectPtr<AActor> Backdrop;
	TArray<TWeakObjectPtr<APointLight>> Lights;
	TStrongObjectPtr<UTextureRenderTarget2D> Target;
	FSlateBrush Image;
	FTimerHandle LaterTimer;
	float Turn = 0.f, Tilt = 4.f, Zoom = 0.26f;
};
