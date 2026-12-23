#pragma once

#include "StoneArt.h"

/** How each kind of damage looks: architecture/game-mechanics/damage-types/README.md. */
namespace DamageArt
{
	/** The Damage message's kind (DamageKind.java); Taken: a hit on the player's own side, always red; Miss: grey. */
	enum EKind : uint8 { Normal, Double, Fatal, Poison, Pure, TrueStrike, Taken, Heal, Miss };

	struct FLook { const TCHAR* Color; int32 Size, Edge; float Punch; const TCHAR* EdgeColor; };

	inline FLook Look(uint8 Kind)
	{
		switch (Kind)
		{
		case Double: return { TEXT("38F2FF"), 28, 2, 0.6f, TEXT("063A4A") };
		case Fatal: return { TEXT("FF3B30"), 36, 3, 1.1f, TEXT("FFB703") };
		case Poison: return { TEXT("7CFF3B"), 15, 1, 0.f, TEXT("10300A") };
		case Pure: return { TEXT("E056FD"), 27, 2, 0.6f, TEXT("2E0A3A") };
		case TrueStrike: return { TEXT("F4F8FF"), 28, 2, 0.6f, TEXT("2A4C78") };
		case Taken: return { TEXT("FF2020"), 22, 1, 0.3f, TEXT("200000") };
		case Heal: return { TEXT("30FF50"), 22, 1, 0.3f, TEXT("03200A") };
		case Miss: return { TEXT("D8DCE2"), 15, 1, 0.f, TEXT("14161A") };
		default: return { TEXT("FFE066"), 22, 0, 0.3f, TEXT("000000") };
		}
	}

	/** At: its middle. Age from 0 to 1: it bursts in large (by its Punch) and fades at the end. */
	inline void Paint(const HudArt::FPen& Pen, int32 Layer, const FVector2f& At, const FString& Value, uint8 Kind, float Age)
	{
		const FLook How = Look(Kind);
		const float Burst = FMath::Max(1.f - Age / 0.14f, 0.f), Fade = FMath::Clamp((1.f - Age) / 0.3f, 0.f, 1.f);
		const FString Text = Kind == Pure ? TEXT("\u2039") + Value + TEXT("\u203A") : Value;
		// even sizes only, so that few letter pictures are made
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(Kind == Normal ? "Bold" : "Black", 2 * FMath::RoundToInt(How.Size * (1.f + How.Punch * Burst) / 2));
		if (How.Edge) { Font.OutlineSettings = FFontOutlineSettings(How.Edge, FLinearColor(FColor::FromHex(How.EdgeColor)).CopyWithNewOpacity(Fade)); }
		FLinearColor Color = FMath::Lerp(FLinearColor(FColor::FromHex(How.Color)), FLinearColor::White, Burst);
		Color.A = Fade;
		const FVector2f Size(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, Font));
		const FVector2f Corner = At - Size / 2;
		auto Write = [&](const FVector2f& Where, const FLinearColor& Tint, int32 L)
		{
			FSlateDrawElement::MakeText(Pen.Out, L, Pen.Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(Where)), Text, Font, ESlateDrawEffect::NoPixelSnapping, Tint);
		};
		if (Kind == Normal) { Write(Corner + FVector2f(1.5f, 1.5f), FLinearColor(0, 0, 0, 0.75f * Fade), Layer); }      // no border: only a soft shadow
		if (Kind == Fatal)
		{
			const FLinearColor Gold = FLinearColor(FColor::FromHex(TEXT("FFB703"))).CopyWithNewOpacity(Fade);
			const float Flash = 13.f + 24.f * Burst;
			Pen.Picture(Layer, Corner + FVector2f(-6.f, Size.Y * 0.28f), Flash, StoneArt::Part(StoneArt::Star), Gold);
			Pen.Picture(Layer, Corner + FVector2f(Size.X + 6.f, Size.Y * 0.68f), Flash * 0.8f, StoneArt::Part(StoneArt::Star), Gold);
		}
		if (Kind == Poison)      // a drop: a round with a point
		{
			const FVector2f Drop = Corner + FVector2f(-8.f, Size.Y * 0.55f);
			static const FSlateRoundedBoxBrush Round(FLinearColor::White, 4.f);
			Pen.Picture(Layer + 1, Drop, 4.f, &Round, Color);
			TArray<FVector2f> Tip = { Drop + FVector2f(-2.6f, -2.f), Drop + FVector2f(0.f, -8.f), Drop + FVector2f(2.6f, -2.f) };
			FSlateDrawElement::MakeLines(Pen.Out, Layer + 1, Pen.Geometry.ToPaintGeometry(), Tip, ESlateDrawEffect::None, Color, true, 2.f);
		}
		Write(Corner, Color, Layer + 1);
	}
}
