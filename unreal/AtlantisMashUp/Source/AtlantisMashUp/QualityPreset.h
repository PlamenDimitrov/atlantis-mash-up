#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Templates/SharedPointer.h"

class APawn;

/**
 * Development-only quality presets (architecture/optimizations/graphics): Flat, Low, Medium, High. Client-only: screen settings and
 * hero model detail, never gameplay or anything sent to the server. What each preset sets is in
 * Config/QualityPresets.ini, read again on every preset change. In a crowd the other heroes go lighter.
 *
 * The owner calls Refresh when the pawn or what it wears may have changed. Nothing is applied unless the preset or one
 * of the hero's visible meshes is different from last time. Not used in a Shipping build.
 */
class FQualityPreset : public TSharedFromThis<FQualityPreset>
{
public:
	/** Puts the console variables back to what they were before the first preset (they would outlive Play in the editor). */
	~FQualityPreset();

	void Cycle(APawn* Hero, const TArray<APawn*>& Others);
	void Refresh(APawn* Hero, const TArray<APawn*>& Others);

	/**
	 * The hero model detail now drawn: the preset's own, or the one picked by hand (0 full, 1 about half, 2 lightest). A
	 * hand pick holds until the next preset is chosen, which puts the preset's own back.
	 */
	int32 Lod() const { return ShownLod; }
	void SetLod(int32 Lod, APawn* Hero, const TArray<APawn*>& Others);

	const FString& Title() const { return TitleText; }
	const FString& Readout() const { return ReadoutText; }

private:
	/** Reads the preset's section of the file and sets its console variables. */
	void ApplySettings();
	/** Reads back what each visible mesh is drawn with, a moment after the change. */
	void ReadLater(APawn& Hero);

	int32 Preset = INDEX_NONE;         // 0 Flat (the first ever start), 1 Low, 2 Medium, 3 High; the choice is remembered
	int32 AppliedSettings = INDEX_NONE;
	FString Signature;                 // preset and visible meshes, as last applied
	int32 HeroLod = 0, CrowdFrom = 0, CrowdLod = 0;
	int32 ForcedLod = INDEX_NONE;      // picked by hand, or none
	bool bGearChanged = false;         // the preset switched the Rifle gear set; the heroes are dressed again
	int32 ShownLod = 0;                // what is asked of every hero now
	int32 OtherCount = 0, OtherLod = 0;
	TArray<TWeakObjectPtr<APawn>> Shown;   // the other heroes, as last applied
	FString Problem;                   // shown in the readout: a missing file or an unknown variable
	TMap<FString, FString> Before;
	FString TitleText = TEXT("Quality: Flat"), ReadoutText;
	FTSTicker::FDelegateHandle Reading;
};
