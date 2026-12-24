#pragma once

#include "Amount.h"
#include "HudArt.h"

/** What the hero just gained, shown where it goes: experience above the numbers of the exp bar, gold at the bag button. */
namespace Gains
{
	enum EKind : uint8 { Exp, Gold };
	struct FOne { uint32 Amount; double Born; float Row; };      // Row: how many newer ones have pushed it up; it glides there
	constexpr double Seconds = 1.5, Together = 0.3;

	inline TArray<FOne>& List(EKind Kind)
	{
		static TArray<FOne>* Lists = new TArray<FOne>[2];      // made with new, as in HudArt.h
		return Lists[Kind];
	}

	/** After: seconds until it shows. Gains that show almost together (one blow, several monsters) become one number. */
	inline void Add(EKind Kind, uint32 Amount, double After = 0.0)
	{
		TArray<FOne>& All = List(Kind);
		const double Now = FPlatformTime::Seconds(), Born = Now + After;
		All.RemoveAll([Now](const FOne& One) { return Now - One.Born > Seconds; });
		for (FOne& One : All)
		{
			if (FMath::Abs(One.Born - Born) < Together) { One.Amount += Amount; return; }
		}
		int32 At = All.Num();
		while (At > 0 && All[At - 1].Born > Born) { --At; }
		All.Insert({ Amount, Born, 0.f }, At);      // the oldest first
	}

	/** Writes them from At upwards, the newest lowest. Returns the age of the newest in seconds, below 0 for none. */
	inline float Paint(const HudArt::FPen& Pen, int32 Layer, const FVector2f& At, float Align, EKind Kind, float Delta)
	{
		const double Now = FPlatformTime::Seconds();
		TArray<FOne>& All = List(Kind);
		All.RemoveAll([Now](const FOne& One) { return Now - One.Born > Seconds; });
		float Newest = -1.f;
		int32 Row = 0;
		for (int32 i = All.Num() - 1; i >= 0; --i)
		{
			FOne& One = All[i];
			const float Age = float(Now - One.Born);
			if (Age < 0.f) { continue; }      // its coins are still on the way
			if (Newest < 0.f) { Newest = Age; }
			One.Row = FMath::FInterpTo(One.Row, float(Row++), Delta, 12.f);
			if (Row > 3) { continue; }
			const float T = Age / float(Seconds), In = FMath::Min(Age / 0.12f, 1.f);
			const FLinearColor Tint = (Kind == Exp ? FLinearColor(0.25f, 0.95f, 0.9f) : FLinearColor(1.f, 0.78f, 0.2f)).CopyWithNewOpacity(In * (1.f - T * T * T));
			Pen.Text(Layer, At - FVector2f(0.f, One.Row * 26.f + 12.f * T - 8.f * (1.f - In)), Align,
				FString::Printf(TEXT("+%s %s"), *::Amount(One.Amount), Kind == Exp ? TEXT("exp") : TEXT("gold")), 16, Tint);
		}
		return Newest;
	}
}
