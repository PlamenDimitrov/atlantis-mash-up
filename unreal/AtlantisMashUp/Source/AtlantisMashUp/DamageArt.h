#pragma once

#include "StoneArt.h"

/** How each kind of damage looks: architecture/game-mechanics/damage-types/README.md. */
namespace DamageArt
{
	/** The Damage message's kind (DamageKind.java); Taken: a hit on the player's own side, always red; Miss: grey. */
	enum EKind : uint8 { Normal, Double, Fatal, Poison, Pure, TrueStrike, Taken, Heal, Miss };

	struct FLook { const TCHAR* Color; int32 Size, Edge; const TCHAR* EdgeColor; };

	inline FLook Look(uint8 Kind)
	{
		switch (Kind)
		{
		case Double: return { TEXT("38F2FF"), 28, 2, TEXT("063A4A") };
		case Fatal: return { TEXT("FF3B30"), 36, 3, TEXT("FFB703") };
		case Poison: return { TEXT("7CFF3B"), 15, 1, TEXT("10300A") };
		case Pure: return { TEXT("E056FD"), 27, 2, TEXT("2E0A3A") };
		case TrueStrike: return { TEXT("F4F8FF"), 28, 2, TEXT("2A4C78") };
		case Taken: return { TEXT("FF2020"), 22, 1, TEXT("200000") };
		case Heal: return { TEXT("30FF50"), 22, 1, TEXT("03200A") };
		case Miss: return { TEXT("D8DCE2"), 15, 1, TEXT("14161A") };
		default: return { TEXT("FFE066"), 22, 0, TEXT("000000") };
		}
	}

	/** At: where it starts, its middle. Age in seconds: it floats up, grows a quarter and fades, all in 0.95 s; a fatal one lands with a punch. */
	inline void Paint(const HudArt::FPen& Pen, int32 Layer, FVector2f At, const FString& Value, uint8 Kind, float Age)
	{
		const FLook How = Look(Kind);
		const float T = FMath::Clamp(Age / 0.95f, 0.f, 1.f), Eased = 1.f - (1.f - T) * (1.f - T);
		const float Burst = FMath::Max(1.f - Age / 0.14f, 0.f), Fade = 1.f - T * T;
		At.Y -= 87.f * Eased;
		const FString Text = Kind == Pure ? TEXT("\u2039") + Value + TEXT("\u203A") : Value;
		// the letters are made once, at the full size, and shown smaller: no new letter pictures while it grows
		constexpr float Grown = 1.25f;
		const float Scale = (1.f + (Grown - 1.f) * Eased) / Grown * (1.f + (Kind == Fatal ? 0.6f * Burst : 0.f));
		FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle(Kind == Normal ? "Bold" : "Black", FMath::RoundToInt(How.Size * Grown));
		if (How.Edge) { Font.OutlineSettings = FFontOutlineSettings(How.Edge, FLinearColor(FColor::FromHex(How.EdgeColor)).CopyWithNewOpacity(Fade)); }
		FLinearColor Color(FColor::FromHex(How.Color));
		Color.A = Fade;
		const FVector2f Full(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, Font)), Size = Full * Scale;
		const FVector2f Corner = At - Size / 2;      // of what is seen
		auto Write = [&](const FVector2f& Where, const FLinearColor& Tint, int32 L)
		{
			FSlateDrawElement::MakeText(Pen.Out, L, Pen.Geometry.ToPaintGeometry(Full, FSlateLayoutTransform(Where), FSlateRenderTransform(Scale), FVector2f::ZeroVector), Text, Font, ESlateDrawEffect::NoPixelSnapping, Tint);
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
