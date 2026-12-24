#include "MobSpells.h"

#include "HudArt.h"
#include "Mobs.h"

namespace
{
	TArray<MobSpells::FCast> CastMarks;
	MobSpells::FDebuff HeroDebuffs[MobSpells::EffectCount];
}

void MobSpells::Begin(const FCast& Cast)
{
	CastMarks.RemoveAll([&Cast](const FCast& Old) { return Old.Mob == Cast.Mob; });
	CastMarks.Add(Cast);
}

const TArray<MobSpells::FCast>& MobSpells::Casts()
{
	const double Now = FPlatformTime::Seconds();
	CastMarks.RemoveAll([Now](const FCast& One)
	{
		FIntPoint Tile;
		return Now > One.Lands + FlashSeconds || (Now < One.Lands && !Mobs::TileOf(One.Mob, Tile));
	});
	return CastMarks;
}

bool MobSpells::SetDebuff(uint8 Effect, int32 Spell, int32 Value, uint32 Ms)
{
	if (Effect == Strike || Effect >= EffectCount) { return false; }
	const double Now = FPlatformTime::Seconds();
	const bool bNew = Ms > 0 && HeroDebuffs[Effect].Until <= Now;
	HeroDebuffs[Effect] = { Effect, Spell, Value, Ms ? Now + Ms / 1000.0 : 0.0, Ms / 1000.f };
	return bNew;
}

void MobSpells::Debuffs(TArray<FDebuff>& Out)
{
	const double Now = FPlatformTime::Seconds();
	for (const FDebuff& One : HeroDebuffs) { if (One.Until > Now) { Out.Add(One); } }
	Out.StableSort([](const FDebuff& A, const FDebuff& B) { return A.Until > B.Until; });
}

bool MobSpells::Held()
{
	const double Now = FPlatformTime::Seconds();
	return HeroDebuffs[Stun].Until > Now || HeroDebuffs[Root].Until > Now;
}

float MobSpells::Pace()
{
	return HeroDebuffs[Slow].Until > FPlatformTime::Seconds() ? 1.f - HeroDebuffs[Slow].Value / 100.f : 1.f;
}

void MobSpells::Clear()
{
	CastMarks.Reset();
	for (FDebuff& One : HeroDebuffs) { One = FDebuff(); }
}

const FSlateBrush* MobSpells::Icon(uint8 Effect)
{
	static FSlateBrush* Cells = nullptr;      // 8 signs side by side, made by build_boss_book_art.py
	if (!Cells)
	{
		UTexture2D* Sheet = HudArt::Load(TEXT("/Game/UI/Monsters/T_Effects.T_Effects"));
		if (!Sheet) { return FCoreStyle::Get().GetBrush("NoBrush"); }
		Cells = new FSlateBrush[EffectCount];
		for (int32 i = 0; i < EffectCount; ++i)
		{
			Cells[i].SetResourceObject(Sheet);
			Cells[i].ImageSize = FVector2f(128.f, 128.f);
			Cells[i].SetUVRegion(FBox2f(FVector2f(i / 8.f, 0.f), FVector2f((i + 1) / 8.f, 1.f)));
		}
	}
	return &Cells[FMath::Min<int32>(Effect, EffectCount - 1)];
}

FLinearColor MobSpells::Color(uint8 Effect)
{
	static const FColor Colors[] = { FColor(255, 150, 70), FColor(70, 205, 80), FColor(255, 130, 30), FColor(225, 60, 80), FColor(250, 215, 80), FColor(175, 120, 235), FColor(90, 190, 255), FColor(190, 165, 135) };
	return FLinearColor::FromSRGBColor(Colors[FMath::Min<int32>(Effect, EffectCount - 1)]);
}

const TCHAR* MobSpells::Name(uint8 Effect)
{
	static const TCHAR* const Names[] = { TEXT("NO EFFECT"), TEXT("POISONED"), TEXT("BURNING"), TEXT("BLEEDING"), TEXT("STUNNED"), TEXT("HELD"), TEXT("SLOWED"), TEXT("ARMOR BROKEN") };
	return Names[FMath::Min<int32>(Effect, EffectCount - 1)];
}
