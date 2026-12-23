#include "QualityPreset.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/Pawn.h"
#include "HeroGear.h"
#include "HAL/IConsoleManager.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Paths.h"

namespace
{
	const TCHAR* Names[] = { TEXT("Flat"), TEXT("Low"), TEXT("Medium"), TEXT("High") };

	// the choice stays in the player's own settings file (Saved/Config/.../GameUserSettings.ini)
	const TCHAR* SavedSection = TEXT("Atlantis.Quality");

	int32 SavedPreset()
	{
		FString Saved;
		GConfig->GetString(SavedSection, TEXT("Preset"), Saved, GGameUserSettingsIni);
		for (int32 I = 0; I < UE_ARRAY_COUNT(Names); ++I)
		{
			if (Saved == Names[I])
			{
				return I;
			}
		}
		return 0;
	}

	TArray<USkeletalMeshComponent*> VisibleMeshes(const APawn& Hero)
	{
		TArray<USkeletalMeshComponent*> Meshes;
		Hero.GetComponents(Meshes);
		Meshes.RemoveAll([](const USkeletalMeshComponent* Mesh) { return !Mesh->IsVisible() || !Mesh->GetSkeletalMeshAsset(); });
		return Meshes;
	}

	/** Asks for this LOD on every visible mesh; a mesh without it gets its lightest. Returns what it asked, for comparing. */
	void Force(const APawn& Pawn, int32 Lod)
	{
		for (USkeletalMeshComponent* Mesh : VisibleMeshes(Pawn))
		{
			// forced LOD counts from 1
			Mesh->SetForcedLOD(FMath::Min(Lod, Mesh->GetSkeletalMeshAsset()->GetLODNum() - 1) + 1);
		}
		// carried pieces (holster, revolver, shield, drone) are plain meshes and take the same model
		TArray<UStaticMeshComponent*> Pieces;
		Pawn.GetComponents(Pieces);
		for (UStaticMeshComponent* Piece : Pieces)
		{
			if (const UStaticMesh* Mesh = Piece->GetStaticMesh())
			{
				Piece->SetForcedLodModel(FMath::Min(Lod, Mesh->GetNumLODs() - 1) + 1);
			}
		}
	}

	FString Describe(const APawn& Pawn)
	{
		FString Text = FString::Printf(TEXT(" %u"), Pawn.GetUniqueID());
		for (const USkeletalMeshComponent* Mesh : VisibleMeshes(Pawn))
		{
			Text += FString::Printf(TEXT(" %u:%u"), Mesh->GetUniqueID(), Mesh->GetSkeletalMeshAsset()->GetUniqueID());
		}
		return Text;
	}
}

FQualityPreset::~FQualityPreset()
{
	FTSTicker::GetCoreTicker().RemoveTicker(Reading);
	for (const TPair<FString, FString>& Old : Before)
	{
		if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(*Old.Key))
		{
			Variable->Set(*Old.Value, ECVF_SetByCode);
		}
	}
}

void FQualityPreset::ApplySettings()
{
	AppliedSettings = Preset;
	ForcedLod = INDEX_NONE;            // a new preset puts its own model detail back
	Problem.Reset();
	HeroLod = CrowdFrom = CrowdLod = 0;
	bool bHighGear = false;
	FConfigFile File;
	File.Read(FPaths::ProjectConfigDir() / TEXT("QualityPresets.ini"));
	const FConfigSection* Section = File.FindSection(Names[Preset]);
	if (!Section)
	{
		Problem = TEXT("no section in Config/QualityPresets.ini");
	}
	TSet<FString> Listed;
	if (Section)
	{
		for (const auto& Line : *Section)
		{
			const FString Name = Line.Key.ToString(), Value = Line.Value.GetValue();
			if (Name == TEXT("HeroLod")) { HeroLod = FMath::Max(FCString::Atoi(*Value), 0); }
			else if (Name == TEXT("CrowdFrom")) { CrowdFrom = FCString::Atoi(*Value); }
			else if (Name == TEXT("CrowdLod")) { CrowdLod = FMath::Max(FCString::Atoi(*Value), 0); }
			else if (Name == TEXT("GearSet")) { bHighGear = Value.Equals(TEXT("HQ"), ESearchCase::IgnoreCase); }
			else if (IConsoleVariable* Variable = IConsoleManager::Get().FindConsoleVariable(*Name))
			{
				if (!Before.Contains(Name))
				{
					Before.Add(Name, Variable->GetString());
				}
				Variable->Set(*Value, ECVF_SetByCode);
				Listed.Add(Name);
			}
			else
			{
				Problem = FString::Printf(TEXT("unknown setting %s"), *Name);
			}
		}
	}
	// what an earlier preset changed and this one does not list goes back
	for (const TPair<FString, FString>& Old : Before)
	{
		IConsoleVariable* Variable = Listed.Contains(Old.Key) ? nullptr : IConsoleManager::Get().FindConsoleVariable(*Old.Key);
		if (Variable)
		{
			Variable->Set(*Old.Value, ECVF_SetByCode);
		}
	}
	bGearChanged = UHeroGear::SetHighDetail(bHighGear);
}

void FQualityPreset::Cycle(APawn* Hero, const TArray<APawn*>& Others)
{
	Preset = ((Preset == INDEX_NONE ? SavedPreset() : Preset) + 1) % UE_ARRAY_COUNT(Names);
	GConfig->SetString(SavedSection, TEXT("Preset"), Names[Preset], GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
	Refresh(Hero, Others);
}

void FQualityPreset::SetLod(int32 Lod, APawn* Hero, const TArray<APawn*>& Others)
{
	ForcedLod = FMath::Clamp(Lod, 0, 2);
	Signature.Reset();
	Refresh(Hero, Others);
}

void FQualityPreset::Refresh(APawn* Hero, const TArray<APawn*>& Others)
{
	if (Preset == INDEX_NONE)
	{
		Preset = SavedPreset();
	}
	TitleText = FString::Printf(TEXT("Quality: %s"), Names[Preset]);
	if (AppliedSettings != Preset)
	{
		ApplySettings();
		Signature.Reset();
		if (bGearChanged)
		{
			bGearChanged = false;
			for (APawn* Other : Others)
			{
				if (Other) { UHeroGear::Refit(*Other); }
			}
			if (Hero) { UHeroGear::Refit(*Hero); }
		}
	}
	if (!Hero)
	{
		Signature.Reset();
		ReadoutText = FString::Printf(TEXT("%s \u00B7 no hero"), Names[Preset]);
		return;
	}
	OtherCount = Others.Num();
	// it is a placeholder for transparent implementation: CrowdFrom is 100 in the file, so it does not switch yet
	ShownLod = ForcedLod != INDEX_NONE ? ForcedLod : HeroLod;
	OtherLod = ForcedLod != INDEX_NONE ? ForcedLod : CrowdFrom > 0 && OtherCount >= CrowdFrom ? CrowdLod : HeroLod;
	FString Now = FString::Printf(TEXT("%d %d %d %d"), Preset, OtherCount, OtherLod, ShownLod) + Describe(*Hero);
	for (const APawn* Other : Others)
	{
		Now += Describe(*Other);
	}
	if (Now == Signature)
	{
		return;
	}
	Signature = Now;
	Force(*Hero, ShownLod);
	Shown.Reset();
	for (APawn* Other : Others)
	{
		Force(*Other, OtherLod);
		Shown.Add(Other);
	}
	ReadLater(*Hero);
}

void FQualityPreset::ReadLater(APawn& Hero)
{
	FTSTicker::GetCoreTicker().RemoveTicker(Reading);
	Reading = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateSPLambda(this, [this, Weak = TWeakObjectPtr<APawn>(&Hero)](float)
	{
		if (const APawn* Pawn = Weak.Get())
		{
			ReadoutText = FString::Printf(TEXT("%s \u00B7 requested LOD%d%s"), Names[Preset], ShownLod, ForcedLod != INDEX_NONE ? TEXT(" (forced)") : TEXT(""));
			for (const USkeletalMeshComponent* Mesh : VisibleMeshes(*Pawn))
			{
				const FString Asset = Mesh->GetSkeletalMeshAsset()->GetName();
				TArray<FString> Parts;
				Asset.ParseIntoArray(Parts, TEXT("_"));
				const FString Label = Asset.StartsWith(TEXT("SKM_")) && Parts.Num() > 2 ? Parts[2] : Asset;
				ReadoutText += FString::Printf(TEXT("\n%s: LOD%d (%d available)"), *Label, Mesh->GetPredictedLODLevel(),
					Mesh->GetSkeletalMeshAsset()->GetLODNum());
			}
			// the others in one line: the lightest and heaviest LOD among all their parts
			int32 Low = MAX_int32, High = -1;
			for (const TWeakObjectPtr<APawn>& Other : Shown)
			{
				if (Other.IsValid())
				{
					for (const USkeletalMeshComponent* Mesh : VisibleMeshes(*Other))
					{
						Low = FMath::Min(Low, Mesh->GetPredictedLODLevel());
						High = FMath::Max(High, Mesh->GetPredictedLODLevel());
					}
				}
			}
			ReadoutText += FString::Printf(TEXT("\nOthers: %d, requested LOD%d%s"), OtherCount, OtherLod,
				CrowdFrom > 0 && OtherCount >= CrowdFrom ? TEXT(" (crowd)") : TEXT(""));
			if (High >= 0)
			{
				ReadoutText += Low == High ? FString::Printf(TEXT(", drawn LOD%d"), Low) : FString::Printf(TEXT(", drawn LOD%d-%d"), Low, High);
			}
			if (!Problem.IsEmpty())
			{
				ReadoutText += TEXT("\n") + Problem;
			}
		}
		return false;     // once
	}), 0.25f);
}
