#pragma once

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Engine/Texture2D.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"

/** The painted pictures of the battle controls: /Game/UI/Hud/T_Hud, made by game/unreal_export/build_hud_art.py. */
namespace HudArt
{
	enum class EPart : uint8 { Sword, Stick, Skill, Hero, Knob, Button, Bag, Stats, Tree, Gear, Auto, Skull, Blade, Shield, Coin, Lock, Mob, Count };

	inline UTexture2D* Load(const TCHAR* Path)
	{
		UTexture2D* Texture = LoadObject<UTexture2D>(nullptr, Path);
		if (Texture) { Texture->AddToRoot(); }      // a small picture, kept while the game runs
		return Texture;
	}

	inline const FSlateBrush* Part(EPart Which)
	{
		// made with new: Live Coding does not run the constructors of a changed static array
		static FSlateBrush* Pieces = nullptr;
		if (!Pieces)
		{
			UTexture2D* Sheet = Load(TEXT("/Game/UI/Hud/T_Hud.T_Hud"));
			if (!Sheet) { return FCoreStyle::Get().GetBrush("NoBrush"); }
			Pieces = new FSlateBrush[int32(EPart::Count)];
			for (int32 i = 0; i < int32(EPart::Count); ++i)
			{
				const float Size = i < 2 ? 512.f : i < 6 || i == int32(EPart::Mob) ? 256.f : 128.f;
				const FVector2f At = i == int32(EPart::Mob) ? FVector2f(768.f, 768.f) : i < 2 ? FVector2f(i * 512.f, 0.f) : i < 6 ? FVector2f((i - 2) * 256.f, 512.f) : FVector2f(((i - 6) % 5) * 128.f, 768.f + ((i - 6) / 5) * 128.f);
				Pieces[i].SetResourceObject(Sheet);
				Pieces[i].ImageSize = FVector2f(Size, Size);
				Pieces[i].SetUVRegion(FBox2f(At / 1024.f, (At + FVector2f(Size, Size)) / 1024.f));
			}
		}
		return &Pieces[int32(Which)];
	}

	/** Draws with the widget's own units: pictures, rounded boxes and texts with a dark edge. */
	struct FPen
	{
		FSlateWindowElementList& Out;
		const FGeometry& Geometry;

		void Picture(int32 Layer, const FVector2f& Centre, float Radius, const FSlateBrush* Brush, const FLinearColor& Tint = FLinearColor::White) const
		{
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Radius * 2, Radius * 2), FSlateLayoutTransform(Centre - FVector2f(Radius, Radius))),
				Brush, ESlateDrawEffect::None, Tint);
		}
		void Picture(int32 Layer, const FVector2f& Centre, float Radius, EPart Which, const FLinearColor& Tint = FLinearColor::White) const { Picture(Layer, Centre, Radius, Part(Which), Tint); }
		void Box(int32 Layer, const FVector2f& At, const FVector2f& Size, const FSlateBrush& Brush) const
		{
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), &Brush, ESlateDrawEffect::None, Brush.TintColor.GetSpecifiedColor());
		}
		/** Align: 0 starts at X, 0.5 centred on it, 1 ends there. Y is the middle of the line. */
		void Text(int32 Layer, const FVector2f& At, float Align, const FString& Value, int32 Size, const FLinearColor& Tint = FLinearColor::White) const;
		/** A small number on a dark round (a rank) or on red (points waiting). */
		void Badge(int32 Layer, const FVector2f& Centre, int32 Number, bool bRed) const
		{
			static const FSlateRoundedBoxBrush Red(FLinearColor(0.72f, 0.03f, 0.03f, 1.f), 13.f, FLinearColor(1.f, 0.45f, 0.4f, 1.f), 1.5f);
			static const FSlateRoundedBoxBrush Dark(FLinearColor(0.01f, 0.03f, 0.05f, 0.95f), 13.f, FLinearColor(0.1f, 0.45f, 0.75f, 1.f), 1.5f);
			const FString Value = FString::FromInt(Number);
			const float Wide = FMath::Max(26.f, 12.f + Value.Len() * 10.f);
			Box(Layer, Centre - FVector2f(Wide / 2, 13.f), FVector2f(Wide, 26.f), bRed ? Red : Dark);
			Text(Layer + 1, Centre, 0.5f, Value, 12);
		}
	};
}

#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/SlateRenderer.h"

inline void HudArt::FPen::Text(int32 Layer, const FVector2f& At, float Align, const FString& Value, int32 Size, const FLinearColor& Tint) const
{
	FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Bold", Size);
	Font.OutlineSettings = FFontOutlineSettings(1, FLinearColor(0.f, 0.01f, 0.02f, 0.9f));
	const FVector2f Wide(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Value, Font));
	FSlateDrawElement::MakeText(Out, Layer, Geometry.ToPaintGeometry(Wide, FSlateLayoutTransform(At - FVector2f(Wide.X * Align, Wide.Y / 2))), Value, Font, ESlateDrawEffect::None, Tint);
}
