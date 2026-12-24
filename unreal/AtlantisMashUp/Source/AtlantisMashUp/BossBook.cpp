#include "BossBook.h"

#include "Amount.h"
#include "ClientEndpoint.h"
#include "GameMaps.h"
#include "HudArt.h"
#include "MobSpells.h"
#include "MobSpots.h"
#include "TapShield.h"

#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"

namespace BossBookPrivate
{
	// laid out in these units and scaled to the screen at once
	const FVector2f Design(1344.f, 756.f);
	const FLinearColor Aqua = FLinearColor::FromSRGBColor(FColor(110, 226, 236));
	const FLinearColor Pale = FLinearColor::FromSRGBColor(FColor(214, 226, 228));
	const FLinearColor Grey = FLinearColor::FromSRGBColor(FColor(140, 158, 164));

	struct FSpell
	{
		int32 Id = 0, Shape = 1, Size = 0, Width = 0, WarnMs = 0, CooldownMs = 0, Damage = 0, Effect = 0, EffectMs = 0, EffectValue = 0, BelowHp = 100;
		FString Name, About;
	};
	struct FMonster
	{
		int32 Id = 0, Map = 0, Tier = 0, Level = 0, Health = 0, Armor = 0, MagicArmor = 0, DmgMin = 0, DmgMax = 0, Range = 0, Count = 0, Respawn = 0;
		FString Name;
		TArray<FSpell> Spells;
	};
	struct FPicture { TStrongObjectPtr<UTexture2D> Texture; FSlateBrush Brush; };

	struct FState
	{
		TArray<FMonster> Monsters;              // by level
		bool bFailed = false;
		int32 Tier = 2, Map = 1, Chosen = 0, Spell = 0, Wanted = 0;      // Chosen: a monster id. Spell: its place. Wanted: a spell to open on
		TMap<int32, TSharedPtr<FPicture>> Pictures;      // of the page that is shown
		TSharedPtr<SWidget> Screen;
		TWeakObjectPtr<UGameViewportClient> On;
	};
	FState& Data() { static FState State; return State; }

	void Page(TArray<const FMonster*>& Out)
	{
		const FState& D = Data();
		for (const FMonster& One : D.Monsters) { if (One.Map == D.Map && One.Tier == D.Tier) { Out.Add(&One); } }
	}

	/** After the tab or the map changed: the first monster is chosen, and only this page's pictures stay loaded. */
	void Turn()
	{
		FState& D = Data();
		if (D.Wanted)
		{
			for (const FMonster& One : D.Monsters)
			{
				for (int32 i = 0; i < One.Spells.Num(); ++i)
				{
					if (One.Spells[i].Id == D.Wanted) { D.Tier = One.Tier; D.Map = One.Map; D.Chosen = One.Id; D.Spell = i; }
				}
			}
			if (D.Monsters.Num()) { D.Wanted = 0; }
		}
		TArray<const FMonster*> Shown;
		Page(Shown);
		if (!Shown.ContainsByPredicate([&D](const FMonster* One) { return One->Id == D.Chosen; }))
		{
			D.Chosen = Shown.Num() ? Shown[0]->Id : 0;
			D.Spell = 0;
		}
		TMap<int32, TSharedPtr<FPicture>> Keep;
		for (const FMonster* One : Shown)
		{
			TSharedPtr<FPicture> Picture = D.Pictures.FindRef(One->Id);
			if (!Picture)
			{
				Picture = MakeShared<FPicture>();
				Picture->Texture.Reset(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/Monsters/T_Monster_%d.T_Monster_%d"), One->Id, One->Id)));
				Picture->Brush.SetResourceObject(Picture->Texture.Get());
				Picture->Brush.ImageSize = FVector2f(512.f, 512.f);
			}
			Keep.Add(One->Id, Picture);
		}
		D.Pictures = MoveTemp(Keep);
	}

	void Fetch()
	{
		FState& D = Data();
		// asked each time the book opens: the server may have changed since
		D.bFailed = false;
		TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
		Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/monsters")));
		Request->SetVerb(TEXT("GET"));
		Request->OnProcessRequestComplete().BindLambda([](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
		{
			FState& D = Data();
			TArray<TSharedPtr<FJsonValue>> List;
			if (!bOk || !Response.IsValid() || Response->GetResponseCode() != 200
				|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Response->GetContentAsString()), List))
			{
				D.bFailed = true;
				return;
			}
			D.Monsters.Reset();
			for (const TSharedPtr<FJsonValue>& Value : List)
			{
				const TSharedPtr<FJsonObject> O = Value->AsObject();
				if (!O) { continue; }
				FMonster& M = D.Monsters.AddDefaulted_GetRef();
				O->TryGetStringField(TEXT("name"), M.Name);
				O->TryGetNumberField(TEXT("id"), M.Id); O->TryGetNumberField(TEXT("mapId"), M.Map); O->TryGetNumberField(TEXT("tier"), M.Tier);
				O->TryGetNumberField(TEXT("level"), M.Level); O->TryGetNumberField(TEXT("health"), M.Health);
				O->TryGetNumberField(TEXT("armor"), M.Armor); O->TryGetNumberField(TEXT("magicArmor"), M.MagicArmor);
				O->TryGetNumberField(TEXT("dmgMin"), M.DmgMin); O->TryGetNumberField(TEXT("dmgMax"), M.DmgMax); O->TryGetNumberField(TEXT("range"), M.Range);
				O->TryGetNumberField(TEXT("count"), M.Count); O->TryGetNumberField(TEXT("respawnSeconds"), M.Respawn);
				const TArray<TSharedPtr<FJsonValue>>* Spells = nullptr;
				if (!O->TryGetArrayField(TEXT("spells"), Spells)) { continue; }
				for (const TSharedPtr<FJsonValue>& Each : *Spells)
				{
					const TSharedPtr<FJsonObject> P = Each->AsObject();
					if (!P) { continue; }
					FSpell& S = M.Spells.AddDefaulted_GetRef();
					P->TryGetStringField(TEXT("name"), S.Name); P->TryGetStringField(TEXT("about"), S.About);
					P->TryGetNumberField(TEXT("id"), S.Id); P->TryGetNumberField(TEXT("shape"), S.Shape); P->TryGetNumberField(TEXT("size"), S.Size);
					P->TryGetNumberField(TEXT("width"), S.Width); P->TryGetNumberField(TEXT("warnMs"), S.WarnMs); P->TryGetNumberField(TEXT("cooldownMs"), S.CooldownMs);
					P->TryGetNumberField(TEXT("damage"), S.Damage); P->TryGetNumberField(TEXT("effect"), S.Effect); P->TryGetNumberField(TEXT("effectMs"), S.EffectMs);
					P->TryGetNumberField(TEXT("effectValue"), S.EffectValue); P->TryGetNumberField(TEXT("belowHp"), S.BelowHp);
				}
			}
			if (D.Screen) { Turn(); }
		});
		Request->ProcessRequest();
	}

	/** 0.8 s, 10 s */
	FString Seconds(int32 Ms) { return Ms % 1000 ? FString::Printf(TEXT("%.1f s"), Ms / 1000.f) : FString::Printf(TEXT("%d s"), Ms / 1000); }

	FString EffectText(const FMonster& M, const FSpell& S)
	{
		const FString For = Seconds(S.EffectMs);
		const FString Tick = Amount(FMath::Max(1, FMath::RoundToInt((M.DmgMin + M.DmgMax) / 200.f * S.EffectValue)));
		switch (S.Effect)
		{
		case MobSpells::Poison: return FString::Printf(TEXT("Poison: about %s damage every second for %s."), *Tick, *For);
		case MobSpells::Burn: return FString::Printf(TEXT("Fire: about %s damage every second for %s."), *Tick, *For);
		case MobSpells::Bleed: return FString::Printf(TEXT("Open wound: about %s damage every second for %s."), *Tick, *For);
		case MobSpells::Stun: return FString::Printf(TEXT("Stun for %s: no walking, no attacks, no skills. Then nothing can stun or hold you for 5 s."), *For);
		case MobSpells::Root: return FString::Printf(TEXT("Held in place for %s: no walking, but you can still fight. Then nothing can stun or hold you for 5 s."), *For);
		case MobSpells::Slow: return FString::Printf(TEXT("You walk %d%% slower for %s."), S.EffectValue, *For);
		case MobSpells::Sunder: return FString::Printf(TEXT("Your armor is %d%% lower for %s."), S.EffectValue, *For);
		default: return TEXT("No effect after the hit, but it hits hard.");
		}
	}

	class SBossBook : public SLeafWidget
	{
	public:
		BLOCK_MAP_TAPS()
		SLATE_BEGIN_ARGS(SBossBook) {}
		SLATE_END_ARGS()

		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Design); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FState& D = Data();
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.8f));
			const FGeometry Inside = Fitted(Geometry);
			const HudArt::FPen Pen{ Out, Inside };
			const int32 L = Layer + 1;

			for (int32 i = 0; i < 3; ++i)      // BOSS first
			{
				static const TCHAR* const Names[] = { TEXT("MOBS"), TEXT("ELITE"), TEXT("BOSS") };
				const int32 Tier = 2 - i;
				const FVector2f At = TabAt(i);
				Plate(Pen, L, At, TabSize(), D.Tier == Tier);
				if (const FSlateBrush* Sign = BossBook::Mark(Tier)) { Pen.Picture(L + 1, At + FVector2f(38.f, 29.f), 20.f, Sign); }
				Pen.Text(L + 1, At + FVector2f(70.f, 29.f), 0.f, Names[Tier], 18, D.Tier == Tier ? FLinearColor::White : Grey);
			}
			// the X, as on the big map
			static const FSlateRoundedBoxBrush CloseDisc(FLinearColor(0.04f, 0.06f, 0.08f, 0.9f), 36.f, FLinearColor(0.75f, 0.8f, 0.85f, 1.f), 3.f);
			Pen.Box(L, CloseAt() - FVector2f(36.f, 36.f), FVector2f(72.f, 72.f), CloseDisc);
			for (const float Side : { 1.f, -1.f })
			{
				FSlateDrawElement::MakeLines(Out, L + 1, Inside.ToPaintGeometry(), TArray<FVector2f>{ CloseAt() - FVector2f(14.f, 14.f * Side), CloseAt() + FVector2f(14.f, 14.f * Side) },
					ESlateDrawEffect::None, FLinearColor::White, true, 6.f * Inside.Scale);
			}

			const TArray<GameMaps::FCity> Cities = GameMaps::Cities();
			for (int32 i = 0; i < Cities.Num(); ++i)
			{
				const FVector2f At = MapAt(i);
				const bool bOpen = Cities[i].Id > 0, bOn = bOpen && Cities[i].Id == D.Map;
				Plate(Pen, L, At, MapSize(), bOn);
				Pen.Text(L + 1, At + FVector2f(16.f, 25.f), 0.f, Cities[i].Name, 14, bOn ? FLinearColor::White : bOpen ? Pale : Grey * 0.7f);
				int32 From = MAX_int32, To = 0;
				for (const FMonster& One : D.Monsters) { if (bOpen && One.Map == Cities[i].Id) { From = FMath::Min(From, One.Level); To = FMath::Max(To, One.Level); } }
				Pen.Text(L + 1, At + FVector2f(16.f, 49.f), 0.f, To ? FString::Printf(TEXT("LVL %d-%d"), From, To) : FString(TEXT("Not open yet")), 11, To ? Aqua : Grey * 0.7f);
			}

			TArray<const FMonster*> Shown;
			Page(Shown);
			if (!Shown.Num())
			{
				Pen.Text(L + 1, FVector2f(800.f, 400.f), 0.5f, D.bFailed ? TEXT("Could not read the monsters from the server") : D.Monsters.Num() ? TEXT("No monsters live here yet") : TEXT("Reading the monsters..."), 16, Pale);
				return L + 6;
			}
			for (int32 i = 0; i < Shown.Num(); ++i)
			{
				const FMonster& One = *Shown[i];
				const FVector2f At = CardAt(i);
				const bool bOn = One.Id == D.Chosen;
				Plate(Pen, L, At, CardSize(), bOn);
				Picture(Pen, L + 1, At + FVector2f(CardSize().X / 2, 62.f), 54.f, One.Id);
				Fit(Pen, L + 2, At + FVector2f(CardSize().X / 2, 131.f), 0.5f, One.Name, 11, CardSize().X - 8.f, bOn ? FLinearColor::White : Pale);
				Pen.Text(L + 2, At + FVector2f(CardSize().X / 2, 150.f), 0.5f, FString::Printf(TEXT("LVL %d"), One.Level), 10, Aqua);
			}
			if (const FMonster* const* Chosen = Shown.FindByPredicate([&D](const FMonster* One) { return One->Id == D.Chosen; })) { PaintChosen(Pen, L, **Chosen); }
			return L + 6;
		}

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			FState& D = Data();
			const FVector2f P(Fitted(Geometry).AbsoluteToLocal(Event.GetScreenSpacePosition()));
			auto In = [&P](const FVector2f& At, const FVector2f& Size) { return P.X >= At.X && P.X <= At.X + Size.X && P.Y >= At.Y && P.Y <= At.Y + Size.Y; };
			if (FVector2f::Distance(P, CloseAt()) <= 46.f) { BossBook::Close(); return FReply::Handled(); }
			for (int32 i = 0; i < 3; ++i) { if (In(TabAt(i), TabSize())) { D.Tier = 2 - i; Turn(); return FReply::Handled(); } }
			const TArray<GameMaps::FCity> Cities = GameMaps::Cities();
			for (int32 i = 0; i < Cities.Num(); ++i)
			{
				if (Cities[i].Id > 0 && In(MapAt(i), MapSize())) { D.Map = Cities[i].Id; Turn(); return FReply::Handled(); }
			}
			TArray<const FMonster*> Shown;
			Page(Shown);
			for (int32 i = 0; i < Shown.Num(); ++i)
			{
				if (In(CardAt(i), CardSize())) { D.Chosen = Shown[i]->Id; D.Spell = 0; return FReply::Handled(); }
				for (int32 S = 0; Shown[i]->Id == D.Chosen && S < Shown[i]->Spells.Num(); ++S) { if (In(SpellAt(S), SpellSize())) { D.Spell = S; } }
			}
			return FReply::Handled();
		}
		virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }

	private:
		static FVector2f TabAt(int32 i) { return FVector2f(396.f + 190.f * i, 18.f); }
		static FVector2f TabSize() { return FVector2f(180.f, 58.f); }
		static FVector2f CloseAt() { return FVector2f(1290.f, 54.f); }
		static FVector2f MapAt(int32 i) { return FVector2f(20.f, 100.f + 79.f * i); }
		static FVector2f MapSize() { return FVector2f(232.f, 71.f); }
		static FVector2f CardAt(int32 i) { return FVector2f(272.f + 134.f * (i % 4), 100.f + 172.f * (i / 4)); }
		static FVector2f CardSize() { return FVector2f(126.f, 164.f); }
		static FVector2f SpellAt(int32 i) { return FVector2f(826.f + 168.f * i, 372.f); }
		static FVector2f SpellSize() { return FVector2f(160.f, 92.f); }

		static FGeometry Fitted(const FGeometry& Geometry)
		{
			const FVector2f Size(Geometry.GetLocalSize());
			const float Scale = FMath::Max(0.01f, FMath::Min(Size.X / Design.X, Size.Y / Design.Y));
			return Geometry.MakeChild(Design, FSlateLayoutTransform(Scale, (Size - Design * Scale) / 2.f));
		}

		static void Plate(const HudArt::FPen& Pen, int32 L, const FVector2f& At, const FVector2f& Size, bool bOn)
		{
			static const FSlateRoundedBoxBrush Off(FLinearColor(0.02f, 0.05f, 0.07f, 0.85f), 9.f, FLinearColor(0.12f, 0.2f, 0.24f, 1.f), 1.5f);
			static const FSlateRoundedBoxBrush Chosen(FLinearColor(0.02f, 0.16f, 0.2f, 0.95f), 9.f, FLinearColor(0.15f, 0.75f, 0.85f, 1.f), 2.5f);
			Pen.Box(L, At, Size, bOn ? Chosen : Off);
		}

		static void Picture(const HudArt::FPen& Pen, int32 L, const FVector2f& Centre, float Radius, int32 Id)
		{
			const TSharedPtr<FPicture> One = Data().Pictures.FindRef(Id);
			if (One && One->Texture) { Pen.Picture(L, Centre, Radius, &One->Brush); }
		}

		static float Width(const FString& Text, int32 Size)
		{
			return FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Text, FCoreStyle::GetDefaultFontStyle("Bold", Size)).X;
		}
		/** A smaller font when the text is too long. */
		static void Fit(const HudArt::FPen& Pen, int32 L, const FVector2f& At, float Align, const FString& Text, int32 Size, float Wide, const FLinearColor& Tint)
		{
			while (Size > 7 && Width(Text, Size) > Wide) { --Size; }
			Pen.Text(L, At, Align, Text, Size, Tint);
		}
		/** Lines broken at the width. Returns the middle of the line after them. */
		static float Paragraph(const HudArt::FPen& Pen, int32 L, FVector2f At, float Wide, const FString& Text, int32 Size, const FLinearColor& Tint)
		{
			TArray<FString> Words;
			Text.ParseIntoArray(Words, TEXT(" "));
			FString Line;
			for (const FString& Word : Words)
			{
				const FString Longer = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
				if (!Line.IsEmpty() && Width(Longer, Size) > Wide) { Pen.Text(L, At, 0.f, Line, Size, Tint); At.Y += Size * 1.9f; Line = Word; }
				else { Line = Longer; }
			}
			Pen.Text(L, At, 0.f, Line, Size, Tint);
			return At.Y + Size * 1.9f;
		}

		static void PaintChosen(const HudArt::FPen& Pen, int32 L, const FMonster& M)
		{
			const FState& D = Data();
			Plate(Pen, L, FVector2f(816.f, 100.f), FVector2f(508.f, 636.f), false);
			Picture(Pen, L + 1, FVector2f(944.f, 232.f), 122.f, M.Id);
			Fit(Pen, L + 2, FVector2f(1078.f, 130.f), 0.f, M.Name, 18, 236.f, FLinearColor::White);
			float Y = 164.f;
			auto Row = [&](const TCHAR* Name, const FString& Value)
			{
				Pen.Text(L + 2, FVector2f(1078.f, Y), 0.f, Name, 12, Grey);
				Fit(Pen, L + 2, FVector2f(1312.f, Y), 1.f, Value, 13, 150.f, Pale);
				Y += 28.f;
			};
			Row(TEXT("Level"), Amount(M.Level));
			Row(TEXT("Health"), Amount(M.Health));
			Row(TEXT("Damage"), Amount(M.DmgMin) + TEXT(" - ") + Amount(M.DmgMax));
			Row(TEXT("Armor"), Amount(M.Armor));
			Row(TEXT("Magic armor"), Amount(M.MagicArmor));
			Row(TEXT("Reach"), FString::Printf(TEXT("%d %s"), M.Range, M.Range == 1 ? TEXT("tile") : TEXT("tiles")));
			Row(TEXT("Comes back"), M.Respawn >= 60 ? FString::Printf(TEXT("%d min"), FMath::RoundToInt(M.Respawn / 60.f)) : FString::Printf(TEXT("%d s"), M.Respawn));

			if (!M.Spells.Num()) { return; }        // a normal mob
			for (int32 i = 0; i < M.Spells.Num(); ++i)
			{
				const FVector2f At = SpellAt(i);
				Plate(Pen, L + 1, At, SpellSize(), i == D.Spell);
				Pen.Picture(L + 2, At + FVector2f(SpellSize().X / 2, 36.f), 27.f, MobSpells::Icon(uint8(M.Spells[i].Effect)));
				Fit(Pen, L + 2, At + FVector2f(SpellSize().X / 2, 77.f), 0.5f, M.Spells[i].Name, 12, SpellSize().X - 10.f, i == D.Spell ? FLinearColor::White : Pale);
			}
			const FSpell& S = M.Spells[FMath::Clamp(D.Spell, 0, M.Spells.Num() - 1)];
			constexpr float X = 836.f, Wide = 468.f;
			Pen.Text(L + 2, FVector2f(X, 492.f), 0.f, S.Name.ToUpper(), 16, FLinearColor::White);
			Y = Paragraph(Pen, L + 2, FVector2f(X, 522.f), Wide, S.About, 12, Pale) + 4.f;
			Y = Paragraph(Pen, L + 2, FVector2f(X, Y), Wide, FString::Printf(TEXT("Damage: %s - %s, less your armor"), *Amount(FMath::RoundToInt(M.DmgMin * S.Damage / 100.f)),
				*Amount(FMath::RoundToInt(M.DmgMax * S.Damage / 100.f))), 12, Pale) + 4.f;
			Y = Paragraph(Pen, L + 2, FVector2f(X, Y), Wide, EffectText(M, S), 12, MobSpells::Color(uint8(S.Effect))) + 4.f;
			static const TCHAR* const Shapes[] = { TEXT("Circle"), TEXT("Ring"), TEXT("Line"), TEXT("Arc") };
			FString Facts = FString::Printf(TEXT("%s of %.1f tiles, about every %s, %s to step out of it."), Shapes[FMath::Clamp(S.Shape, 1, 4) - 1], S.Size / 10.f, *Seconds(S.CooldownMs), *Seconds(S.WarnMs));
			if (S.BelowHp < 100) { Facts += FString::Printf(TEXT(" Only below %d%% health."), S.BelowHp); }
			Paragraph(Pen, L + 2, FVector2f(X, Y), Wide, Facts, 12, Grey);
		}
	};
}

void BossBook::Open(int32 Spell)
{
	BossBookPrivate::FState& D = BossBookPrivate::Data();
	if (!GEngine || !GEngine->GameViewport) { return; }
	Close();
	BossBookPrivate::Fetch();
	D.Wanted = Spell;
	if (MobSpots::CurrentMap < GameMaps::Arena.Id && GameMaps::Find(MobSpots::CurrentMap)) { D.Map = MobSpots::CurrentMap; }
	BossBookPrivate::Turn();
	D.Screen = SNew(BossBookPrivate::SBossBook);
	D.On = GEngine->GameViewport;
	D.On->AddViewportWidgetContent(D.Screen.ToSharedRef(), 31);      // over the maps too: the button beside the settings stays reachable
}

void BossBook::Toggle() { if (IsOpen()) { Close(); } else { Open(); } }

void BossBook::Close()
{
	BossBookPrivate::FState& D = BossBookPrivate::Data();
	if (D.Screen && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Screen.ToSharedRef()); }
	D.Screen.Reset();
	D.Pictures.Reset();
}

bool BossBook::IsOpen() { return BossBookPrivate::Data().Screen.IsValid(); }

const FSlateBrush* BossBook::Mark(int32 Tier)
{
	static const TCHAR* Names[] = { TEXT("Mob"), TEXT("Elite"), TEXT("Boss") };
	static TStrongObjectPtr<UTexture2D> Textures[3];
	static FSlateBrush Brushes[3];
	Tier = FMath::Clamp(Tier, 0, 2);
	if (!Textures[Tier].IsValid())
	{
		Textures[Tier].Reset(LoadObject<UTexture2D>(nullptr, *FString::Printf(TEXT("/Game/UI/MapMarks/T_Mark_%s.T_Mark_%s"), Names[Tier], Names[Tier])));
		if (!Textures[Tier].IsValid()) { return nullptr; }
		Brushes[Tier].SetResourceObject(Textures[Tier].Get());
		Brushes[Tier].DrawAs = ESlateBrushDrawType::Image;
		Brushes[Tier].ImageSize = FVector2f(128.f, 128.f);
	}
	return &Brushes[Tier];
}

#if !UE_BUILD_SHIPPING
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Widgets/SWindow.h"

/** Atlantis.BossBookShot <tier 0-2> <map id> <spell place> <file.png>: a picture of the book without Play. The first call only reads the monsters. */
static FAutoConsoleCommand BossBookShot(TEXT("Atlantis.BossBookShot"), TEXT("Saves a picture of the boss book: tier map spell file"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
{
	BossBookPrivate::FState& D = BossBookPrivate::Data();
	if (Args.Num() < 4 || BossBook::IsOpen()) { return; }
	BossBookPrivate::Fetch();
	D.Tier = FMath::Clamp(FCString::Atoi(*Args[0]), 0, 2);
	D.Map = FCString::Atoi(*Args[1]);
	BossBookPrivate::Turn();
	D.Spell = FCString::Atoi(*Args[2]);
	const TSharedRef<SWindow> Window = SNew(SWindow).ClientSize(FVector2D(1440, 810)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize) [ SNew(BossBookPrivate::SBossBook) ];
	FSlateApplication::Get().AddWindow(Window);
	FSlateApplication::Get().ForceRedrawWindow(Window);
	TArray<FColor> Pixels;
	FIntVector Size;
	if (FSlateApplication::Get().TakeScreenshot(Window, Pixels, Size))
	{
		for (FColor& Pixel : Pixels) { Pixel.A = 255; }
		TArray64<uint8> Png;
		FImageUtils::PNGCompressImageArray(Size.X, Size.Y, TArrayView64<const FColor>(Pixels.GetData(), Pixels.Num()), Png);
		FFileHelper::SaveArrayToFile(Png, *Args[3]);
	}
	Window->RequestDestroyWindow();
	D.Pictures.Reset();
}));
#endif
