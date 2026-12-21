#include "CombatOverlay.h"

#include "HeroFx.h"
#include "Mobs.h"
#include "OtherHeroes.h"

#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "Components/CapsuleComponent.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Widgets/SLeafWidget.h"

namespace
{
	const FLinearColor Back(0.f, 0.f, 0.f, 0.65f), MobRed(0.85f, 0.12f, 0.08f, 1.f), HeroGreen(0.15f, 0.75f, 0.2f, 1.f);
	const FLinearColor Ring(0.1f, 1.f, 0.25f, 1.f);

	class SCombatOverlay : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SCombatOverlay) {}
		SLATE_END_ARGS()

		TSharedPtr<CombatOverlay::FState> State;

		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D::ZeroVector; }

		virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& Geometry, const FSlateRect& Culling, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override
		{
			const APlayerController* Controller = State ? State->Controller.Get() : nullptr;
			if (!Controller)
			{
				return Layer;
			}
			const float Scale = FMath::Max(Geometry.Scale, 0.01f);
			auto Screen = [Controller, Scale](const FVector& World, FVector2f& At)
			{
				FVector2D Pixel;
				if (!Controller->ProjectWorldLocationToScreen(World, Pixel, true))
				{
					return false;
				}
				At = FVector2f(Pixel) / Scale;
				return true;
			};
			const FSlateBrush* White = FCoreStyle::Get().GetBrush("WhiteBrush");
			auto Box = [&](FVector2f At, FVector2f Size, const FLinearColor& Color, int32 L)
			{
				FSlateDrawElement::MakeBox(Out, L, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), White, ESlateDrawEffect::NoPixelSnapping, Color);
			};
			auto Bar = [&](FVector2f Middle, float Width, float Height, float Part, const FLinearColor& Fill, int32 L)
			{
				const FVector2f At = Middle - FVector2f(Width / 2, Height / 2);
				Box(At - FVector2f(1, 1), FVector2f(Width + 2, Height + 2), Back, L);
				Box(At, FVector2f(Width * FMath::Clamp(Part, 0.f, 1.f), Height), Fill, L + 1);
			};
			const TSharedRef<FSlateFontMeasure> Measure = FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
			auto Text = [&](FVector2f Middle, const FString& String, const FSlateFontInfo& Font, const FLinearColor& Color, int32 L)
			{
				const FVector2f Size(Measure->Measure(String, Font));
				const FVector2f At = Middle - Size / 2;
				FSlateDrawElement::MakeText(Out, L, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At + FVector2f(1, 1))), String, Font,
					ESlateDrawEffect::NoPixelSnapping, FLinearColor(0, 0, 0, 0.9f));
				FSlateDrawElement::MakeText(Out, L + 1, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At)), String, Font, ESlateDrawEffect::NoPixelSnapping, Color);
			};
			const FSlateFontInfo Tiny = FCoreStyle::GetDefaultFontStyle("Regular", 8);
			const FSlateFontInfo Number = FCoreStyle::GetDefaultFontStyle("Bold", 14);
			const FSlateFontInfo Title = FCoreStyle::GetDefaultFontStyle("Bold", 16);
			const FSlateFontInfo Value = FCoreStyle::GetDefaultFontStyle("Regular", 10);

			auto Circle = [&](const FVector& Feet, float Radius, float Thickness)
			{
				TArray<FVector2f> Points;
				for (int32 i = 0; i <= 32; ++i)
				{
					const float A = i * UE_TWO_PI / 32;
					FVector2f At;
					if (Screen(Feet + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Radius + FVector(0, 0, 4), At)) { Points.Add(At); }
				}
				if (Points.Num() > 2)
				{
					FSlateDrawElement::MakeLines(Out, Layer, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::NoPixelSnapping, Ring, true, Thickness);
				}
			};
			// other heroes: the same rings; the focused one is named near the top (the client only knows its class)
			TArray<OtherHeroes::FView> Heroes;
			OtherHeroes::Visible(Heroes);
			for (const OtherHeroes::FView& Other : Heroes)
			{
				const bool bFocused = Other.Id == State->TargetHero;
				if (bFocused || Other.Id == State->HoverHero)
				{
					Circle(Other.Feet, 75.f, bFocused ? 6.f : 2.f);
				}
				if (bFocused)
				{
					const TCHAR* Names[] = { TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
					const FVector2f Middle(float(Geometry.GetLocalSize().X) / 2, float(Geometry.GetLocalSize().Y) * 0.2f);
					Box(Middle - FVector2f(150, 20), FVector2f(300, 40), Back, Layer + 4);
					Text(Middle, FString::Printf(TEXT("%s hero"), Names[FMath::Min<int32>(Other.HeroClass, 3)]), Title, FLinearColor(0.7f, 0.9f, 1.f), Layer + 5);
				}
			}

			TArray<Mobs::FView> Seen;
			Mobs::Visible(Seen);
			const Mobs::FView* Target = nullptr;
			for (const Mobs::FView& Mob : Seen)
			{
				// the ring lies on the ground round the monster: thin for the one under the cursor, thick for the focused one
				const bool bTarget = Mob.Id == State->Target;
				if (bTarget) { Target = &Mob; }
				if (bTarget || Mob.Id == State->Hover)
				{
					Circle(Mob.Feet, Mob.Radius, bTarget ? 6.f : 2.f);
				}
				FVector2f Head;
				if (Screen(Mob.Feet + FVector(0, 0, Mob.Height), Head))
				{
					Bar(Head, 56.f, 6.f, Mob.Percent / 100.f, MobRed, Layer + 1);
					Text(Head - FVector2f(0, 11), Mob.Name, Tiny, FLinearColor(1.f, 0.9f, 0.7f), Layer + 3);
				}
			}

			if (const ACharacter* Hero = Cast<ACharacter>(Controller->GetPawn()); Hero && State->HeroMaxHp > 0)
			{
				FVector2f Head;
				if (Screen(Hero->GetActorLocation() + FVector(0, 0, Hero->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 35.f), Head))
				{
					Bar(Head, 70.f, 8.f, float(State->HeroHp) / State->HeroMaxHp, HeroGreen, Layer + 1);
				}
			}

			if (Target)
			{
				const FVector2f Middle(float(Geometry.GetLocalSize().X) / 2, float(Geometry.GetLocalSize().Y) * 0.2f);
				Box(Middle - FVector2f(150, 28), FVector2f(300, 58), Back, Layer + 4);
				Text(Middle - FVector2f(0, 12), Target->Name, Title, FLinearColor(1.f, 0.9f, 0.7f), Layer + 5);
				Bar(Middle + FVector2f(0, 14), 270.f, 14.f, Target->Percent / 100.f, MobRed, Layer + 6);
				Text(Middle + FVector2f(0, 14), FString::Printf(TEXT("%d%%"), Target->Percent), Value, FLinearColor::White, Layer + 8);
			}

			// a filled circle on the ground, its colour fading from the middle to the rim
			auto Disc = [&](const FVector& At, float Radius, const FLinearColor& Middle, const FLinearColor& Rim, int32 L)
			{
				constexpr int32 Sides = 40;
				const FSlateRenderTransform& Turn = Geometry.GetAccumulatedRenderTransform();
				TArray<FSlateVertex> Verts;
				TArray<SlateIndex> Indices;
				FVector2f Point;
				if (!Screen(At + FVector(0, 0, 4), Point)) { return; }
				Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, Point, FVector2f(0.5f, 0.5f), Middle.ToFColor(true)));
				for (int32 i = 0; i <= Sides; ++i)
				{
					const float A = i * UE_TWO_PI / Sides;
					if (!Screen(At + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Radius + FVector(0, 0, 4), Point)) { return; }
					Verts.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Turn, Point, FVector2f(0.5f, 0.5f), Rim.ToFColor(true)));
					if (i > 0) { Indices.Append({ SlateIndex(0), SlateIndex(i), SlateIndex(i + 1) }); }
				}
				FSlateDrawElement::MakeCustomVerts(Out, L, FSlateApplication::Get().GetRenderer()->GetResourceHandle(*White), Verts, Indices, nullptr, 0, 0);
			};

			// where the held skill would land: orange when it can be thrown, grey when the target is too far
			if (State->AimRadius > 0)
			{
				const bool bCan = State->bAimInRange;
				Disc(State->AimAt, State->AimRadius, bCan ? FLinearColor(1.f, 0.45f, 0.05f, 0.12f) : FLinearColor(0.5f, 0.5f, 0.5f, 0.08f),
					bCan ? FLinearColor(1.f, 0.2f, 0.02f, 0.55f) : FLinearColor(0.6f, 0.6f, 0.6f, 0.4f), Layer);
			}

			// gold: coins with a dark rim and a light middle, flat on the floor or turning in the air
			TArray<HeroFx::FGold> Golds;
			HeroFx::Golds(Golds);
			const FLinearColor CoinEdge(0.45f, 0.25f, 0.02f, 1.f), CoinRim(0.95f, 0.62f, 0.05f, 1.f), CoinShine(1.f, 0.92f, 0.4f, 1.f);
			for (const HeroFx::FGold& One : Golds)
			{
				for (const HeroFx::FCoin& Coin : One.Coins)
				{
					if (Coin.bOnFloor)
					{
						Disc(Coin.At - FVector(0, 0, 3), 15.f, CoinEdge, CoinEdge, Layer);
						Disc(Coin.At, 12.f, CoinShine, CoinRim, Layer + 1);
						continue;
					}
					FVector2f At;
					if (Screen(Coin.At, At))
					{
						const float Wide = 3.f + 9.f * FMath::Abs(FMath::Sin(float(Coin.At.Z) * 0.09f));
						Box(At - FVector2f(Wide / 2 + 1, 7), FVector2f(Wide + 2, 14), CoinEdge, Layer + 6);
						Box(At - FVector2f(Wide / 2, 6), FVector2f(Wide, 12), CoinShine, Layer + 7);
					}
				}
				FVector2f Over;
				if (One.Text >= 0 && Screen(One.Over + FVector(0, 0, One.Text * 70.f), Over))
				{
					Text(Over, FString::Printf(TEXT("+%u gold"), One.Amount), Number, FLinearColor(1.f, 0.85f, 0.2f, 1.f - One.Text * One.Text), Layer + 9);
				}
			}

			TArray<HeroFx::FNote> Notes;
			HeroFx::Notes(Notes);
			for (const HeroFx::FNote& Note : Notes)
			{
				FVector2f At;
				if (Screen(Note.Where, At))
				{
					Text(At, Note.Text, Number, Note.Color.CopyWithNewOpacity(1.f - Note.Age * Note.Age), Layer + 9);
				}
			}

			// the other skills, drawn flat on the ground
			auto Arc = [&](const FVector& Middle, float From, float To, float RadiusFrom, float RadiusTo, float Up, const FLinearColor& Color, float Thickness, int32 L)
			{
				TArray<FVector2f> Points;
				for (int32 i = 0; i <= 24; ++i)
				{
					const float A = FMath::Lerp(From, To, i / 24.f), R = FMath::Lerp(RadiusFrom, RadiusTo, i / 24.f);
					FVector2f At;
					if (Screen(Middle + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, Up), At)) { Points.Add(At); }
				}
				if (Points.Num() > 2)
				{
					FSlateDrawElement::MakeLines(Out, L, Geometry.ToPaintGeometry(), Points, ESlateDrawEffect::NoPixelSnapping, Color, true, Thickness);
				}
			};
			TArray<HeroFx::FArea> Areas;
			HeroFx::Areas(Areas);
			for (const HeroFx::FArea& One : Areas)
			{
				const float Fade = 1.f - FMath::Square(One.Age);
				const float Grow = FMath::Min(One.Since / 0.35f, 1.f);
				const float R = One.Radius * Grow;
				if (One.Kind == 1)
				{
					// riptide: a pool of water with arms of foam winding round, and drops carried along
					Disc(One.To, R, FLinearColor(0.02f, 0.2f, 0.55f, 0.5f * Fade), FLinearColor(0.1f, 0.65f, 0.95f, 0.3f * Fade), Layer);
					const float Spin = One.Since * 5.f;
					for (int32 Arm = 0; Arm < 4; ++Arm)
					{
						const float A = Spin + Arm * UE_HALF_PI;
						Arc(One.To, A, A + 3.4f, R * 0.08f, R, 6.f, FLinearColor(0.55f, 0.9f, 1.f, 0.95f * Fade), 5.f, Layer + 1);
						Arc(One.To, A + 0.5f, A + 3.2f, R * 0.05f, R * 0.8f, 14.f, FLinearColor(0.85f, 0.98f, 1.f, 0.6f * Fade), 2.f, Layer + 2);
					}
					for (int32 i = 0; i < 18; ++i)
					{
						const float A = Spin * 1.4f + i * 2.4f, Away = R * (0.25f + 0.75f * ((i % 6) / 6.f));
						FVector2f At;
						if (Screen(One.To + FVector(FMath::Cos(A) * Away, FMath::Sin(A) * Away, 15.f + 40.f * FMath::Abs(FMath::Sin(One.Since * 6.f + i))), At))
						{
							Box(At - FVector2f(2.5f, 2.5f), FVector2f(5, 5), FLinearColor(0.75f, 0.95f, 1.f, Fade), Layer + 3);
						}
					}
				}
				else if (One.Kind == 2)
				{
					// drone ripple: soft light on the ground with rings running outwards one after another
					Disc(One.To, R, FLinearColor(0.75f, 1.f, 0.65f, 0.35f * Fade), FLinearColor(0.3f, 1.f, 0.6f, 0.08f * Fade), Layer);
					for (int32 Ripple = 0; Ripple < 3; ++Ripple)
					{
						const float Part = (One.Since - Ripple * 0.22f) / 0.8f;
						if (Part > 0 && Part < 1)
						{
							Arc(One.To, 0, UE_TWO_PI, One.Radius * Part, One.Radius * Part, 8.f, FLinearColor(0.75f, 1.f, 0.7f, 1.f - Part), 7.f * (1.f - Part) + 1.f, Layer + 1);
						}
					}
					FVector2f Drone;
					if (Screen(One.From + FVector(0, 0, 130), Drone))
					{
						Box(Drone - FVector2f(5, 5), FVector2f(10, 10), FLinearColor(0.85f, 1.f, 0.8f, Fade), Layer + 3);
					}
				}
				else if (One.Kind == 4 && One.Since < 0.25f)
				{
					// a boss's jet of water on its way: streaks spreading from its mouth to where they will splash
					const float Part = One.Since / 0.25f;
					const FVector Mouth = One.From + FVector(0, 0, 160), Side = FVector::CrossProduct(One.To - One.From, FVector::UpVector).GetSafeNormal();
					for (int32 i = -3; i <= 3; ++i)
					{
						const FVector End = One.To + Side * (i * One.Radius / 4.f);
						FVector2f A, B;
						if (Screen(FMath::Lerp(Mouth, End, FMath::Max(Part - 0.4f, 0.f)), A) && Screen(FMath::Lerp(Mouth, End, FMath::Min(Part + 0.2f, 1.f)), B))
						{
							FSlateDrawElement::MakeLines(Out, Layer + 3, Geometry.ToPaintGeometry(), TArray<FVector2f>{ A, B },
								ESlateDrawEffect::NoPixelSnapping, (i & 1) ? FLinearColor(0.85f, 0.97f, 1.f, 0.9f) : FLinearColor(0.1f, 0.55f, 0.95f, 0.9f), true, i == 0 ? 11.f : 6.f);
						}
					}
				}
				else if (One.Since < 0.25f)
				{
					// the weapon spinning from the warrior to where it strikes
					const float Part = One.Since / 0.25f;
					const FVector Here = FMath::Lerp(One.From, One.To, Part) + FVector(0, 0, FMath::Sin(Part * UE_PI) * 90.f + 40.f * (1.f - Part));
					FVector2f At;
					if (Screen(Here, At))
					{
						const float A = One.Since * 40.f;
						const FVector2f Along(FMath::Cos(A), FMath::Sin(A)), Across(-Along.Y, Along.X);
						FSlateDrawElement::MakeLines(Out, Layer + 4, Geometry.ToPaintGeometry(), TArray<FVector2f>{ At - Along * 18.f, At + Along * 18.f },
							ESlateDrawEffect::NoPixelSnapping, FLinearColor(0.45f, 0.28f, 0.12f), true, 5.f);
						FSlateDrawElement::MakeLines(Out, Layer + 5, Geometry.ToPaintGeometry(), TArray<FVector2f>{ At + Along * 8.f, At + Along * 16.f + Across * 13.f, At + Along * 20.f },
							ESlateDrawEffect::NoPixelSnapping, FLinearColor(0.85f, 0.9f, 0.95f), true, 5.f);
					}
				}
				else
				{
					// and the splash where it lands
					const float Part = FMath::Clamp((One.Since - 0.25f) / 0.5f, 0.f, 1.f), Left = 1.f - Part, Out1 = One.Radius * (0.4f + 0.6f * (1.f - Left * Left));
					Disc(One.To, Out1, FLinearColor(0.9f, 0.97f, 1.f, 0.75f * Left), FLinearColor(0.15f, 0.55f, 0.95f, 0.45f * Left), Layer);
					Arc(One.To, 0, UE_TWO_PI, Out1, Out1, 6.f, FLinearColor(0.85f, 0.95f, 1.f, Left), 1.f + 6.f * Left, Layer + 1);
					for (int32 i = 0; i < 16; ++i)
					{
						const float A = i * UE_TWO_PI / 16;
						FVector2f At;
						if (Screen(One.To + FVector(FMath::Cos(A) * Out1, FMath::Sin(A) * Out1, FMath::Sin(Part * UE_PI) * (60.f + 35.f * (i % 3))), At))
						{
							Box(At - FVector2f(3, 3), FVector2f(6, 6), FLinearColor(0.8f, 0.93f, 1.f, Left), Layer + 3);
						}
					}
				}
			}

			TArray<HeroFx::FGrenade> Grenades;
			HeroFx::Grenades(Grenades);
			for (const HeroFx::FGrenade& One : Grenades)
			{
				if (One.Age < 0)
				{
					// in the air: the landing area stays marked while the grenade arcs towards it
					Disc(One.To, One.Radius, FLinearColor(1.f, 0.45f, 0.05f, 0.12f), FLinearColor(1.f, 0.2f, 0.02f, 0.55f), Layer);
					const FVector Now = FMath::Lerp(One.From, One.To, One.Flight) + FVector(0, 0, FMath::Sin(One.Flight * UE_PI) * 250.f);
					FVector2f At;
					if (Screen(Now, At))
					{
						Box(At - FVector2f(7, 7), FVector2f(14, 14), FLinearColor(0.05f, 0.06f, 0.04f), Layer + 4);
						Box(At - FVector2f(4, 4), FVector2f(8, 8), FLinearColor(0.75f, 0.08f, 0.05f), Layer + 5);
					}
					continue;
				}
				// the burst: a fireball that swells and fades, a shock ring running out, and sparks thrown up
				const float Age = FMath::Clamp(One.Age, 0.f, 1.f), Left = 1.f - Age, Grow = 1.f - Left * Left * Left;
				Disc(One.To, One.Radius * (0.35f + 0.75f * Grow), FLinearColor(1.f, 0.9f, 0.45f, 0.95f * Left), FLinearColor(1.f, 0.25f, 0.f, 0.7f * Left), Layer + 3);
				Disc(One.To + FVector(0, 0, 80), One.Radius * 0.45f * (0.5f + Grow), FLinearColor(1.f, 1.f, 0.85f, Left * Left), FLinearColor(1.f, 0.5f, 0.f, 0.f), Layer + 4);
				TArray<FVector2f> Shock;
				for (int32 i = 0; i <= 40; ++i)
				{
					const float A = i * UE_TWO_PI / 40;
					FVector2f At;
					if (Screen(One.To + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (One.Radius * (0.4f + 1.f * Grow)), At)) { Shock.Add(At); }
				}
				if (Shock.Num() > 2)
				{
					FSlateDrawElement::MakeLines(Out, Layer + 5, Geometry.ToPaintGeometry(), Shock, ESlateDrawEffect::NoPixelSnapping,
						FLinearColor(1.f, 0.75f, 0.3f, Left), true, 1.f + 6.f * Left);
				}
				for (int32 i = 0; i < 14; ++i)
				{
					const float A = i * UE_TWO_PI / 14 + (i % 3) * 0.2f;
					const float Out1 = One.Radius * (0.5f + 0.14f * (i % 5)) * Grow;
					const float Up = FMath::Sin(Age * UE_PI) * (90.f + 40.f * (i % 4));
					FVector2f At;
					if (Screen(One.To + FVector(FMath::Cos(A) * Out1, FMath::Sin(A) * Out1, Up), At))
					{
						const float Size = 2.f + 6.f * Left;
						Box(At - FVector2f(Size / 2, Size / 2), FVector2f(Size, Size), FLinearColor(1.f, 0.6f + 0.1f * (i % 3), 0.15f, Left), Layer + 6);
					}
				}
			}

			TArray<HeroFx::FShot> Shots;
			HeroFx::Shots(Shots);
			for (const HeroFx::FShot& Shot : Shots)
			{
				// a short bright streak that runs from the muzzle to the target
				FVector2f From, To;
				if (Screen(FMath::Lerp(Shot.From, Shot.To, FMath::Clamp(Shot.Age - 0.35f, 0.f, 1.f)), From)
					&& Screen(FMath::Lerp(Shot.From, Shot.To, FMath::Clamp(Shot.Age + 0.25f, 0.f, 1.f)), To))
				{
					FSlateDrawElement::MakeLines(Out, Layer + 3, Geometry.ToPaintGeometry(), TArray<FVector2f>{ From, To },
						ESlateDrawEffect::NoPixelSnapping,
						Shot.bHostile ? FLinearColor(0.75f, 0.15f, 1.f, 1.f) : Shot.bHeavy ? FLinearColor(1.f, 0.45f, 0.1f, 1.f) : FLinearColor(1.f, 0.85f, 0.35f, 1.f), true, Shot.bHeavy ? 9.f : Shot.bHostile ? 6.f : 4.f);
				}
			}

			TArray<Mobs::FNumber> Numbers;
			Mobs::Numbers(Numbers);
			for (const Mobs::FNumber& Hit : Numbers)
			{
				// damage numbers: they burst in large, shoot up and slow down, lean a little to one side and fade out
				FVector2f At;
				const float Left = 1.f - Hit.Age;
				if (!Screen(Hit.Where + FVector(0, 0, 20.f + 150.f * (1.f - Left * Left * Left)), At))
				{
					continue;
				}
				const uint32 Lean = HashCombine(GetTypeHash(FMath::RoundToInt(Hit.Where.X + Hit.Where.Y)), GetTypeHash(Hit.Text));
				At.X += (int32(Lean % 81) - 40) * FMath::Min(Hit.Age * 3.f, 1.f);
				const bool bMissed = Hit.Text == TEXT("Miss");
				const float Burst = FMath::Max(1.f - Hit.Age / 0.14f, 0.f);
				FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Black", bMissed ? 16 : 2 * FMath::RoundToInt(12.f + 9.f * Burst));
				const float Fade = FMath::Clamp(Left / 0.3f, 0.f, 1.f);
				Font.OutlineSettings = FFontOutlineSettings(3, FLinearColor(0.08f, 0.02f, 0.f, Fade));
				// white from the server side means a hero's hit on a monster: shown gold
				FLinearColor Color = bMissed ? FLinearColor(0.7f, 0.72f, 0.75f) : Hit.Color.Equals(FLinearColor::White) ? FLinearColor(1.f, 0.72f, 0.06f) : Hit.Color;
				Color = FMath::Lerp(Color, FLinearColor::White, Burst);
				Color.A = Fade;
				const FVector2f Size(Measure->Measure(Hit.Text, Font));
				FSlateDrawElement::MakeText(Out, Layer + 9, Geometry.ToPaintGeometry(Size, FSlateLayoutTransform(At - Size / 2)), Hit.Text, Font,
					ESlateDrawEffect::NoPixelSnapping, Color);
			}
			return Layer + 10;
		}
	};
}

TSharedRef<SWidget> CombatOverlay::Create(const TSharedRef<FState>& State)
{
	TSharedRef<SCombatOverlay> Widget = SNew(SCombatOverlay);
	Widget->State = State;
	Widget->SetVisibility(EVisibility::HitTestInvisible);       // never takes a tap or a click
	return Widget;
}
