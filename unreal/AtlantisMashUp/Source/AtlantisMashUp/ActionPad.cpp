#include "ActionPad.h"

#include "BossBook.h"
#include "HudArt.h"
#include "MobSpells.h"
#include "SkillMenu.h"
#include "TapShield.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/CoreStyle.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SLeafWidget.h"

namespace
{
	// After game/inspiring images/game menu controls design.webp, in the bottom right corner: the sword, large, for the thumb;
	// above the exp bar; three skills in an arc round it; HERO up right of the sword and MOB down left, at the ends of the way it slides; the learned passives along the bottom.
	// Functions, not constants: Live Coding keeps the old value of a constant.
	FVector2f PadArea() { return FVector2f(858.f, 522.f); }
	FVector2f SwordPlace() { return FVector2f(680.f, 348.f); }
	FVector2f Round(float Degrees, float Away) { return SwordPlace() + FVector2f(FMath::Cos(FMath::DegreesToRadians(Degrees)), -FMath::Sin(FMath::DegreesToRadians(Degrees))) * Away; }
	constexpr int32 SkillPlaces = 3;
	FVector2f SkillPlace(int32 i) { return Round(178.f - 34.f * i, 234.f); }
	FVector2f HeroPlace() { return Round(45.f, 178.f); }
	FVector2f MobPlace() { return Round(225.f, 178.f); }
	constexpr float SwordRadius = 144.f, TargetRadius = 48.f, SkillRadius = 59.f, RowRadius = 33.f, SwipeBeyond = 60.f;
	constexpr int32 RowPlaces = 6;
	FVector2f RowAt(int32 i) { return FVector2f(456.f - 74.f * i, 482.f); }      // from the MOB button leftwards
	constexpr int32 DebuffPlaces = 5;
	FVector2f DebuffAt(int32 i) { return FVector2f(382.f - 74.f * i, 408.f); }   // just above the passives, clear of the skill button

	class SActionPad : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SActionPad) {}
		SLATE_END_ARGS()

		TFunction<void(ActionPad::EAction)> Pressed;
		TFunction<ActionPad::FSkill()> Skill;

		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(PadArea()); }

		virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override
		{
			using HudArt::EPart;
			const HudArt::FPen Pen{ Out, Geometry };
			const FVector2f Sword = SwordPlace() + FVector2f(-Drag, Drag) * 0.6f;       // it slides across its blade: up right to HERO, down left to MOB
			Pen.Picture(Layer, Sword, (bDown ? 0.95f : 1.f) * SwordRadius * 1.1f, EPart::Sword, FLinearColor(1.f, 1.f, 1.f, bDown ? 0.65f : 0.8f));

			const FLinearColor Dim(1.f, 1.f, 1.f, 0.55f);
			const ActionPad::FSkill Now = Skill ? Skill() : ActionPad::FSkill();
			for (int32 Place = 0; Place < SkillPlaces; ++Place)
			{
				const FVector2f At = SkillPlace(Place);
				if (Place > 0 || Now.Id < 0)       // a place for a spell the game does not have yet
				{
					Pen.Picture(Layer, At, SkillRadius, EPart::Button, Dim);
					Pen.Picture(Layer + 1, At, SkillRadius * 0.45f, EPart::Lock, Dim);
					continue;
				}
				const SkillMenu::FBadge Own = SkillMenu::Pressed();
				Pen.Picture(Layer, At, SkillRadius, EPart::Button);
				if (Own.Icon) { Pen.Picture(Layer + 1, At, SkillRadius * 1.22f, Own.Icon); }      // the painted round fills 3/4 of its cell
				Pen.Picture(Layer + 4, At, SkillRadius * (bAiming ? 1.22f : 1.1f), EPart::Skill, bAiming ? FLinearColor(1.f, 0.85f, 0.4f, 1.f) : FLinearColor::White);
				if (Own.Rank > 0) { Pen.Badge(Layer + 5, At + FVector2f(SkillRadius * 0.7f, SkillRadius * 0.7f), Own.Rank, false); }
				if (Now.Left > 0 && Now.Total > 0)
				{
					// the dark part is what is still to wait: it shrinks clockwise from the top
					constexpr int32 Sides = 48;
					const float Part = FMath::Clamp(Now.Left / Now.Total, 0.f, 1.f);
					const FSlateRenderTransform& Turn = Geometry.GetAccumulatedRenderTransform();
					const FColor Shade(0, 0, 0, 185);
					TArray<FSlateVertex> Verts;
					TArray<SlateIndex> Indices;
					Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, At, FVector2f(0.5f, 0.5f), Shade));
					for (int32 i = 0; i <= Sides; ++i)
					{
						const float A = -UE_HALF_PI + UE_TWO_PI * (1.f - Part + Part * i / Sides);
						const FVector2f Rim = At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * SkillRadius;
						Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, Rim, FVector2f(0.5f, 0.5f), Shade));
						if (i > 0) { Indices.Append({ SlateIndex(0), SlateIndex(i), SlateIndex(i + 1) }); }
					}
					FSlateDrawElement::MakeCustomVerts(Out, Layer + 2, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush")),
						Verts, Indices, nullptr, 0, 0);
					const FString Seconds = Now.Left >= 1.f ? FString::Printf(TEXT("%d"), FMath::CeilToInt(Now.Left)) : FString::Printf(TEXT("%.1f"), Now.Left);
					Pen.Text(Layer + 5, At, 0.5f, Seconds, 26);
				}
			}
			TArray<SkillMenu::FBadge> Learned;
			SkillMenu::Passives(Learned, RowPlaces);
			for (int32 i = 0; i < RowPlaces; ++i)
			{
				const bool bHas = Learned.IsValidIndex(i);
				Pen.Picture(Layer, RowAt(i), RowRadius, EPart::Button, bHas ? FLinearColor::White : FLinearColor(1.f, 1.f, 1.f, 0.4f));
				if (!bHas) { continue; }
				if (Learned[i].Icon) { Pen.Picture(Layer + 1, RowAt(i), RowRadius * 1.2f, Learned[i].Icon); }
				Pen.Badge(Layer + 2, RowAt(i) + FVector2f(RowRadius * 0.7f, RowRadius * 0.62f), Learned[i].Rank, false);
			}
			// what monsters' spells left on the hero: the sign, what is still to come of it as a dark part, and the seconds
			TArray<MobSpells::FDebuff> Debuffs;
			MobSpells::Debuffs(Debuffs);
			for (int32 i = 0; i < Debuffs.Num() && i < DebuffPlaces; ++i)
			{
				const float Left = float(Debuffs[i].Until - FPlatformTime::Seconds());
				Pen.Picture(Layer, DebuffAt(i), RowRadius, MobSpells::Icon(Debuffs[i].Effect), FLinearColor(1.f, 1.f, 1.f, Left < 1.f ? 0.55f + 0.45f * FMath::Abs(FMath::Sin(Left * 9.f)) : 1.f));
				Pen.Text(Layer + 2, DebuffAt(i) + FVector2f(0.f, RowRadius * 0.8f), 0.5f, Left >= 1.f ? FString::FromInt(FMath::CeilToInt(Left)) : FString::Printf(TEXT("%.1f"), FMath::Max(Left, 0.f)), 15);
			}
			// whom the sword goes for; the one a swipe has reached grows
			auto Target = [&](const FVector2f& At, EPart Face, const TCHAR* Name, bool bReached)
			{
				static const FSlateRoundedBoxBrush Plate(FLinearColor(0.01f, 0.02f, 0.03f, 0.92f), 11.f, FLinearColor(0.75f, 0.55f, 0.28f, 1.f), 1.5f);
				Pen.Picture(Layer + 4, At, TargetRadius * (bReached ? 1.25f : 1.f), Face);
				Pen.Box(Layer + 5, At + FVector2f(-31.f, 27.f), FVector2f(62.f, 23.f), Plate);
				Pen.Text(Layer + 6, At + FVector2f(0.f, 38.f), 0.5f, Name, 12);
			};
			Target(HeroPlace(), EPart::Hero, TEXT("HERO"), Drag <= -SwipeBeyond);
			Target(MobPlace(), EPart::Mob, TEXT("MOB"), Drag >= SwipeBeyond);
			return Layer + 7;
		}

		BLOCK_MAP_TAPS()

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			const FVector2f P(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
			if (FVector2f::Distance(P, HeroPlace()) <= TargetRadius) { Fire(ActionPad::EAction::NextHero); return FReply::Handled(); }
			if (FVector2f::Distance(P, MobPlace()) <= TargetRadius) { Fire(ActionPad::EAction::NextMob); return FReply::Handled(); }
			if (FVector2f::Distance(P, SwordPlace()) <= SwordRadius)
			{
				bDown = true;
				Start = P;
				Drag = 0;
				return FReply::Handled().CaptureMouse(SharedThis(this));
			}
			const ActionPad::FSkill Now = Skill ? Skill() : ActionPad::FSkill();
			if (Now.Id >= 0 && Now.Left <= 0 && FVector2f::Distance(P, SkillPlace(0)) <= SkillRadius)
			{
				bAiming = true;
				Fire(ActionPad::EAction::AimGrenade);
				return FReply::Handled().CaptureMouse(SharedThis(this));
			}
			for (int32 i = 0; i < SkillPlaces; ++i)    // an empty place still takes the tap: the hero must not walk under it
			{
				if (FVector2f::Distance(P, SkillPlace(i)) <= SkillRadius) { return FReply::Handled(); }
			}
			TArray<MobSpells::FDebuff> Debuffs;
			MobSpells::Debuffs(Debuffs);
			for (int32 i = 0; i < Debuffs.Num() && i < DebuffPlaces; ++i)      // the boss book tells what the spell does
			{
				if (FVector2f::Distance(P, DebuffAt(i)) <= RowRadius) { BossBook::Open(Debuffs[i].Spell); return FReply::Handled(); }
			}
			for (int32 i = 0; i < RowPlaces; ++i)      // a passive has nothing to press: it opens the skill menu
			{
				if (FVector2f::Distance(P, RowAt(i)) <= RowRadius) { SkillMenu::Toggle(); return FReply::Handled(); }
			}
			return FReply::Unhandled();       // the gaps between the buttons are the game's
		}

		virtual FReply OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			if (!bDown)
			{
				return FReply::Unhandled();
			}
			Drag = FMath::Clamp(Swiped(Geometry, Event), -SwipeBeyond, SwipeBeyond);
			return FReply::Handled();
		}

		virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			if (bAiming)
			{
				bAiming = false;
				const FVector2f P(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
				Fire(FVector2f::Distance(P, SkillPlace(0)) <= SkillRadius ? ActionPad::EAction::ThrowGrenade : ActionPad::EAction::DropGrenade);
				return FReply::Handled().ReleaseMouseCapture();
			}
			if (!bDown)
			{
				return FReply::Unhandled();
			}
			const float Moved = Swiped(Geometry, Event);
			bDown = false;
			Drag = 0;
			Fire(Moved <= -SwipeBeyond ? ActionPad::EAction::NextHero : Moved >= SwipeBeyond ? ActionPad::EAction::NextMob : ActionPad::EAction::Attack);
			return FReply::Handled().ReleaseMouseCapture();
		}

		virtual void OnMouseCaptureLost(const FCaptureLostEvent&) override
		{
			bDown = false;
			Drag = 0;
			if (bAiming)
			{
				bAiming = false;
				Fire(ActionPad::EAction::DropGrenade);
			}
		}

	private:
		/** How far the finger went: up or to the upper right (HERO) is below 0, down or to the lower left (MOB) is above it. */
		float Swiped(const FGeometry& Geometry, const FPointerEvent& Event) const
		{
			const FVector2f Way = FVector2f(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition())) - Start;
			const float Along = (Way.Y - Way.X) * UE_INV_SQRT_2;
			return FMath::Abs(Along) > FMath::Abs(Way.Y) ? Along : Way.Y;
		}
		void Fire(ActionPad::EAction Action) const { if (Pressed) { Pressed(Action); } }

		bool bDown = false, bAiming = false;
		FVector2f Start = FVector2f::ZeroVector;      // where the finger went down
		float Drag = 0;
	};
}

TSharedRef<SWidget> ActionPad::Create(TFunction<void(EAction)> Pressed, TFunction<FSkill()> Skill)
{
	TSharedRef<SActionPad> Pad = SNew(SActionPad);
	Pad->Pressed = MoveTemp(Pressed);
	Pad->Skill = MoveTemp(Skill);
	return SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 0.f, 24.f, 58.f))
		.Visibility(EVisibility::SelfHitTestInvisible)
		[ Pad ];
}
