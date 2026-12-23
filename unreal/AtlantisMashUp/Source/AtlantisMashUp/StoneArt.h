#pragma once

#include "HudArt.h"

/** An upgrade stone lying on the ground: /Game/Items/Stones/T_StoneDrops, made by game/unreal_export/cut_upgrade_stones.py. */
namespace StoneArt
{
	enum EPart { Weapon, Armor, Beam, Star };

	inline const FSlateBrush* Part(int32 Which)
	{
		static FSlateBrush* Pieces = nullptr;
		if (!Pieces)
		{
			UTexture2D* Sheet = HudArt::Load(TEXT("/Game/Items/Stones/T_StoneDrops.T_StoneDrops"));
			if (!Sheet) { return FCoreStyle::Get().GetBrush("NoBrush"); }
			Pieces = new FSlateBrush[4];
			for (int32 i = 0; i < 4; ++i)
			{
				Pieces[i].SetResourceObject(Sheet);
				Pieces[i].ImageSize = FVector2f(256.f, 256.f);
				Pieces[i].SetUVRegion(FBox2f(FVector2f(i * 0.25f, 0.f), FVector2f((i + 1) * 0.25f, 1.f)));
			}
		}
		return &Pieces[Which];
	}

	/** At: its middle on the screen. Size: its width. Lying: seconds on the ground, below 0 while it is in the air. */
	inline void Paint(const HudArt::FPen& Pen, int32 Layer, const FVector2f& At, float Size, bool bArmor, float Lying)
	{
		const FLinearColor Glow = bArmor ? FLinearColor(0.12f, 1.f, 0.3f) : FLinearColor(1.f, 0.1f, 0.08f);
		const FLinearColor Light = bArmor ? FLinearColor(0.6f, 1.f, 0.7f) : FLinearColor(1.f, 0.65f, 0.6f);
		const float Half = Size / 2;
		if (Lying >= 0)
		{
			const float In = FMath::Min(Lying / 0.25f, 1.f), Pulse = 0.85f + 0.15f * FMath::Sin(Lying * 5.f);
			// the ring of the picture lies 80 of its 256 points below the middle
			const float Beam = Half * 1.45f;
			Pen.Picture(Layer, At - FVector2f(0.f, Beam * 0.55f), Beam, Part(StoneArt::Beam), Glow.CopyWithNewOpacity(In * Pulse));
			Pen.Picture(Layer + 2, At, Half, Part(bArmor ? Armor : Weapon));
			const FVector2f Spots[] = { { -0.62f, -0.35f }, { 0.60f, -0.62f }, { -0.30f, -0.95f }, { 0.45f, 0.18f }, { -0.80f, 0.10f }, { 0.85f, -0.20f } };
			for (int32 i = 0; i < UE_ARRAY_COUNT(Spots); ++i)
			{
				const float Turn = FMath::Frac(Lying * 0.7f + i * 0.37f);      // each one appears, rises a little and goes out
				const float Bright = FMath::Sin(Turn * UE_PI) * In;
				Pen.Picture(Layer + 3, At + Spots[i] * Size - FVector2f(0.f, Turn * Size * 0.15f), Size * (0.07f + 0.09f * Bright), Part(Star), Light.CopyWithNewOpacity(Bright));
			}
			const FString Name = bArmor ? TEXT("Armor Stone") : TEXT("Weapon Stone");
			const FVector2f Label = At - FVector2f(0.f, Size * 0.95f);
			static const FSlateRoundedBoxBrush Dark(FLinearColor(0.02f, 0.02f, 0.03f, 0.85f), 5.f, FLinearColor(0.35f, 0.3f, 0.22f, 1.f), 1.f);
			const float Wide = Name.Len() * 8.f + 44.f;
			Pen.Box(Layer + 4, Label - FVector2f(Wide / 2, 12.f), FVector2f(Wide, 24.f), Dark);
			Pen.Text(Layer + 5, Label, 0.5f, Name, 10);
			for (const float Side : { -1.f, 1.f })
			{
				Pen.Picture(Layer + 5, Label + FVector2f(Side * (Wide / 2 - 12.f), 0.f), 9.f, Part(Star), FLinearColor(1.f, 0.72f, 0.15f));
			}
			return;
		}
		Pen.Picture(Layer, At, Half * 1.1f, Part(Star), Glow);
		Pen.Picture(Layer + 2, At, Half, Part(bArmor ? Armor : Weapon));
	}
}
