#pragma once

#include "HudArt.h"

/** The painted experience bar and its carved golden numbers: /Game/UI/Hud/T_ExpBar, made by game/unreal_export/build_exp_bar.py. */
namespace ExpArt
{
	enum EPiece { Medallion, Trough, Filling, Glyph, Glow = Glyph + 16, Count = Glow + 16 };
	/** The numbers in the order of the picture. */
	inline const TCHAR* Signs() { return TEXT("0123456789,/%XP."); }

	/** From and Size in the 1024 x 512 picture. */
	inline FBox2f Region(float X, float Y, float Wide, float High) { return FBox2f(FVector2f(X / 1024.f, Y / 512.f), FVector2f((X + Wide) / 1024.f, (Y + High) / 512.f)); }

	inline FSlateBrush* Piece(int32 Which)
	{
		static FSlateBrush* Pieces = nullptr;      // made with new, as in HudArt.h
		if (!Pieces)
		{
			UTexture2D* Sheet = HudArt::Load(TEXT("/Game/UI/Hud/T_ExpBar.T_ExpBar"));
			if (!Sheet) { return nullptr; }
			Pieces = new FSlateBrush[Count];
			for (int32 i = 0; i < Count; ++i) { Pieces[i].SetResourceObject(Sheet); }
			Pieces[Medallion].SetUVRegion(Region(0, 0, 256, 256));
			Pieces[Trough].SetUVRegion(Region(0, 256, 1024, 64));
			for (int32 i = 0; i < 16; ++i)
			{
				Pieces[Glyph + i].SetUVRegion(Region(i * 64.f, 352, 64, 80));
				Pieces[Glow + i].SetUVRegion(Region(i * 64.f, 432, 64, 80));
			}
		}
		return &Pieces[Which];
	}

	/** Writes with the carved numbers. High: of a number; Round: the light (or shadow) round them. Align as FPen::Text. */
	inline void Write(const HudArt::FPen& Pen, int32 Layer, const FVector2f& At, float Align, const FString& Value, float High, const FLinearColor& Round)
	{
		static constexpr float Advance[] = { 37, 30, 37, 36, 40, 37, 35, 37, 36, 35, 14, 32, 42, 45, 36, 11 };      // printed by the script
		const float Scale = High / 58.f;      // a number is 58 of the 80 high cell
		auto Find = [](TCHAR C) { const TCHAR* Place = C ? FCString::Strchr(Signs(), C) : nullptr; return Place ? int32(Place - Signs()) : -1; };
		auto Step = [&](TCHAR C) { const int32 i = Find(C); return (i < 0 ? 18.f : Advance[i] + 1.f) * Scale; };
		float X = At.X;
		{
			float Whole = 0;
			for (const TCHAR C : Value) { Whole += Step(C); }
			X -= Whole * Align;
		}
		const FVector2f Cell(64.f * Scale, 80.f * Scale);
		for (const TCHAR C : Value)
		{
			const float Wide = Step(C);
			if (const int32 i = Find(C); i >= 0)
			{
				const FVector2f Corner(X + (Wide - Cell.X) / 2, At.Y - 39.f * Scale);
				const FPaintGeometry Place = Pen.Geometry.ToPaintGeometry(Cell, FSlateLayoutTransform(Corner));
				FSlateDrawElement::MakeBox(Pen.Out, Layer, Place, Piece(Glow + i), ESlateDrawEffect::None, Round);
				FSlateDrawElement::MakeBox(Pen.Out, Layer + 1, Place, Piece(Glyph + i));
			}
			X += Wide;
		}
	}
}
