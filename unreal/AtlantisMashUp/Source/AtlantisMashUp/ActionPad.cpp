#include "ActionPad.h"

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
	// The layout of Mobile Legends, in the bottom right corner: the sword in the corner, three skills in an arc
	// round it, the two target buttons beside it and a row of small ones along the bottom. Skills and the row are empty
	// places for now.
	const FVector2f PadSize(430.f, 332.f);
	const FVector2f SwordAt(338.f, 232.f), HeroAt(382.f, 122.f), MobAt(244.f, 298.f);
	const FVector2f SkillAt[] = { { 202.f, 214.f }, { 236.f, 140.f }, { 308.f, 96.f } };
	const FVector2f SmallAt[] = { { 162.f, 302.f }, { 100.f, 302.f }, { 38.f, 302.f } };
	constexpr float SwordRadius = 70.f, SmallRadius = 29.f, SkillRadius = 41.f, RowRadius = 26.f, SwipeBeyond = 34.f;

	class SActionPad : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SActionPad) {}
		SLATE_END_ARGS()

		TFunction<void(ActionPad::EAction)> Pressed;
		TFunction<ActionPad::FSkill()> Skill;

		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(PadSize); }

		virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override
		{
			// near-black discs with bright rims, so the icons stand out on light ground (sand) as well as on dark water
			const FLinearColor Dark(0.008f, 0.012f, 0.022f, 0.94f), Gold(1.f, 0.66f, 0.18f, 1.f), Blue(0.1f, 0.6f, 1.f, 1.f);
			static const FSlateRoundedBoxBrush Big(Dark, SwordRadius, Gold, 6.f);
			static const FSlateRoundedBoxBrush Small(Dark, SmallRadius, Gold, 3.5f);
			static const FSlateRoundedBoxBrush Lit(FLinearColor(0.06f, 0.16f, 0.24f, 0.97f), SwordRadius, FLinearColor(1.f, 0.92f, 0.55f, 1.f), 6.f);

			static const FSlateRoundedBoxBrush Place(Dark, SkillRadius, Blue, 4.f);
			static const FSlateRoundedBoxBrush Row(FLinearColor(0.008f, 0.012f, 0.022f, 0.8f), RowRadius, FLinearColor(0.1f, 0.6f, 1.f, 0.8f), 2.5f);

			auto Circle = [&](FVector2f Centre, float Radius, const FSlateBrush& Brush)
			{
				FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(FVector2f(Radius * 2, Radius * 2), FSlateLayoutTransform(Centre - FVector2f(Radius, Radius))), &Brush,
					ESlateDrawEffect::None, Brush.TintColor.GetSpecifiedColor());
			};
			const FLinearColor Ink(1.f, 0.97f, 0.9f, 1.f);
			auto Line = [&](std::initializer_list<FVector2f> Points, FVector2f Centre, float Thickness)
			{
				TArray<FVector2f> Moved;
				for (const FVector2f& P : Points) { Moved.Add(Centre + P); }
				FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Moved, ESlateDrawEffect::None, Ink, true, Thickness);
			};

			const FVector2f Sword = SwordAt + FVector2f(0.f, Drag);       // the sword follows the finger a little
			Circle(Sword, SwordRadius, bDown ? Lit : Big);
			Line({ {-30, 30}, {24, -24}, {34, -34}, {30, -18}, {-24, 36} }, Sword, 4.f);          // blade with its point
			Line({ {-36, 8}, {-8, 36} }, Sword, 7.f);                                             // cross guard
			Line({ {-28, 28}, {-38, 38} }, Sword, 9.f);                                           // grip
			Line({ {-8, -48}, {0, -55}, {8, -48} }, SwordAt, 2.5f);                               // swipe hints
			Line({ {-8, 48}, {0, 55}, {8, 48} }, SwordAt, 2.5f);

			for (const FVector2f& At : SkillAt) { Circle(At, SkillRadius, Place); }               // empty places
			const ActionPad::FSkill Now = Skill ? Skill() : ActionPad::FSkill();
			if (Now.Id >= 0)
			{
				const FVector2f At = SkillAt[0];
				if (bAiming) { Circle(At, SkillRadius, Lit); }
				if (Now.Id == 0)
				{
					Line({ {-13, 6}, {-9, -6}, {0, -10}, {9, -6}, {13, 6}, {9, 17}, {0, 21}, {-9, 17}, {-13, 6} }, At, 4.f);   // the grenade
					Line({ {-4, -10}, {-4, -17}, {6, -17}, {6, -10} }, At, 3.f);                                         // its cap
					Line({ {6, -17}, {15, -12}, {17, -3} }, At, 2.5f);                                                   // the lever
					Line({ {0, 0}, {-4, 7}, {0, 11}, {4, 7}, {0, 0} }, At, 3.f);                                         // a drop
				}
				else if (Now.Id == 1)
				{
					for (int32 Arm = 0; Arm < 3; ++Arm)      // a whirl of water
					{
						TArray<FVector2f> Points;
						for (int32 i = 0; i <= 10; ++i)
						{
							const float A = Arm * UE_TWO_PI / 3 + i * 0.28f, R = 4.f + i * 2.1f;
							Points.Add(At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R);
						}
						FSlateDrawElement::MakeLines(Out, Layer + 1, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::None, Ink, true, 4.f);
					}
				}
				else if (Now.Id == 2)
				{
					Line({ {-4, -10}, {4, -10}, {4, -4}, {10, -4}, {10, 4}, {4, 4}, {4, 10}, {-4, 10}, {-4, 4}, {-10, 4}, {-10, -4}, {-4, -4}, {-4, -10} }, At, 3.f);   // a cross
					Line({ {-22, -8}, {-25, 0}, {-22, 8} }, At, 3.f);      // waves going out
					Line({ {22, -8}, {25, 0}, {22, 8} }, At, 3.f);
				}
				else
				{
					Line({ {-4, 20}, {4, -14} }, At, 5.f);                                    // an axe
					Line({ {4, -14}, {18, -18}, {20, -2}, {2, -4} }, At, 4.f);
					Line({ {-22, 12}, {-14, 20} }, At, 3.f);                                  // and its splash
					Line({ {14, 14}, {22, 20} }, At, 3.f);
				}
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
					FSlateDrawElement::MakeText(Out, Layer + 3, Geometry.ToPaintGeometry(FVector2f(50, 30), FSlateLayoutTransform(At - FVector2f(Seconds.Len() * 8.f, 14.f))),
						Seconds, FCoreStyle::GetDefaultFontStyle("Bold", 20), ESlateDrawEffect::None, FLinearColor::White);
				}
			}
			for (const FVector2f& At : SmallAt) { Circle(At, RowRadius, Row); }

			Circle(HeroAt, SmallRadius, Small);                                                   // a person
			Line({ {-6, -10}, {-2, -17}, {6, -15}, {8, -7}, {2, -1}, {-6, -3}, {-6, -10} }, HeroAt, 2.5f);
			Line({ {-17, 18}, {-13, 6}, {0, 2}, {13, 6}, {17, 18} }, HeroAt, 2.5f);
			Circle(MobAt, SmallRadius, Small);                                                    // a skull
			Line({ {-9, 8}, {-16, -2}, {-12, -14}, {0, -19}, {12, -14}, {16, -2}, {9, 8}, {8, 17}, {-8, 17}, {-9, 8} }, MobAt, 2.5f);
			Line({ {-8, -4}, {-4, -4} }, MobAt, 5.f);
			Line({ {4, -4}, {8, -4} }, MobAt, 5.f);
			Line({ {0, 10}, {0, 17} }, MobAt, 2.f);
			return Layer + 4;
		}

		BLOCK_MAP_TAPS()

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			const FVector2f P(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
			if (FVector2f::Distance(P, SwordAt) <= SwordRadius)
			{
				bDown = true;
				StartY = P.Y;
				Drag = 0;
				return FReply::Handled().CaptureMouse(SharedThis(this));
			}
			if (FVector2f::Distance(P, HeroAt) <= SmallRadius) { Fire(ActionPad::EAction::NextHero); return FReply::Handled(); }
			if (FVector2f::Distance(P, MobAt) <= SmallRadius) { Fire(ActionPad::EAction::NextMob); return FReply::Handled(); }
			const ActionPad::FSkill Now = Skill ? Skill() : ActionPad::FSkill();
			if (Now.Id >= 0 && Now.Id != 3 && Now.Left <= 0 && FVector2f::Distance(P, SkillAt[0]) <= SkillRadius)
			{
				bAiming = true;
				Fire(ActionPad::EAction::AimGrenade);
				return FReply::Handled().CaptureMouse(SharedThis(this));
			}
			for (const FVector2f& At : SkillAt)    // an empty place still takes the tap: the hero must not walk under it
			{
				if (FVector2f::Distance(P, At) <= SkillRadius) { return FReply::Handled(); }
			}
			for (const FVector2f& At : SmallAt)
			{
				if (FVector2f::Distance(P, At) <= RowRadius) { return FReply::Handled(); }
			}
			return FReply::Unhandled();       // the gaps between the buttons are the game's
		}

		virtual FReply OnMouseMove(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			if (!bDown)
			{
				return FReply::Unhandled();
			}
			Drag = FMath::Clamp(float(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()).Y) - StartY, -SwipeBeyond, SwipeBeyond);
			return FReply::Handled();
		}

		virtual FReply OnMouseButtonUp(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			if (bAiming)
			{
				bAiming = false;
				const FVector2f P(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()));
				Fire(FVector2f::Distance(P, SkillAt[0]) <= SkillRadius ? ActionPad::EAction::ThrowGrenade : ActionPad::EAction::DropGrenade);
				return FReply::Handled().ReleaseMouseCapture();
			}
			if (!bDown)
			{
				return FReply::Unhandled();
			}
			const float Moved = float(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition()).Y) - StartY;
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
		void Fire(ActionPad::EAction Action) const { if (Pressed) { Pressed(Action); } }

		bool bDown = false, bAiming = false;
		float StartY = 0, Drag = 0;
	};
}

TSharedRef<SWidget> ActionPad::Create(TFunction<void(EAction)> Pressed, TFunction<FSkill()> Skill)
{
	TSharedRef<SActionPad> Pad = SNew(SActionPad);
	Pad->Pressed = MoveTemp(Pressed);
	Pad->Skill = MoveTemp(Skill);
	return SNew(SBox).HAlign(HAlign_Right).VAlign(VAlign_Bottom).Padding(FMargin(0.f, 0.f, 24.f, 24.f))
		.Visibility(EVisibility::SelfHitTestInvisible)
		[ Pad ];
}
