#include "SkillMenu.h"

#include "ClientEndpoint.h"
#include "TapShield.h"

#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Styling/CoreStyle.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"

namespace SkillMenuPrivate
{
	// Everything is laid out in the picture's own pixels and scaled to the screen at once.
	const FVector2f Design(1344.f, 756.f);
	constexpr int32 Spots = 8, Branches = 3;
	const FVector2f SpotAt[Spots + 1] = { {0, 0}, {362, 255}, {567, 255}, {259, 381}, {464, 381}, {362, 507}, {669, 381}, {567, 507}, {464, 633} };
	constexpr float NodeSize = 96.f;

	const FLinearColor Gold = FLinearColor::FromSRGBColor(FColor(226, 184, 118));
	const FLinearColor Aqua = FLinearColor::FromSRGBColor(FColor(110, 226, 236));
	const FLinearColor Pale = FLinearColor::FromSRGBColor(FColor(206, 220, 222));
	const FLinearColor Grey = FLinearColor::FromSRGBColor(FColor(134, 152, 158));
	const FLinearColor Dull = FLinearColor::FromSRGBColor(FColor(78, 92, 98));
	const FLinearColor Dark = FLinearColor::FromSRGBColor(FColor(6, 22, 32));
	const FLinearColor Brass = FLinearColor::FromSRGBColor(FColor(150, 110, 66));
	const FLinearColor Red = FLinearColor::FromSRGBColor(FColor(255, 140, 110));

	/** The cells of T_SkillIcons, in the order build_skill_menu_art.py paints them. */
	const TCHAR* const Cells[] = { TEXT("rifle_grenade"), TEXT("mage_riptide_nova"), TEXT("medic_drone_ripple"), TEXT("warrior_weapon_bounce"),
		TEXT("damage"), TEXT("armor"), TEXT("health"), TEXT("speed"), TEXT("hit"), TEXT("skill"), TEXT("cooldown"), TEXT("radius"),
		TEXT("kill_heal"), TEXT("crit"), TEXT("gold"), TEXT("guard"), TEXT("heal"), TEXT("summon"),
		TEXT("node"), TEXT("node_star"), TEXT("node_lock"), TEXT("plus"), TEXT("diamond_on"), TEXT("diamond_off"), TEXT("point") };

	struct FPlace
	{
		int32 Id = -1, Branch = 0, Spot = 0, ParentA = 0, ParentB = 0, BranchPoints = 0, Cell = 0;
		FString Name, HeroClass, BranchName, About;
		bool bActive = false, bStarting = false;
		TArray<FString> Ranks;
	};

	struct FState
	{
		TArray<FPlace> Places;                  // of every class: the list never changes while the game runs
		bool bAsked = false;
		int32 HeroClass = -1, Level = 0, Points = 0;
		uint32 Learned[Branches] = { 0, 0, 0 };
		int32 Tab = 0, Chosen = 1;
		double WaitingSince = 0, ResetTapped = 0, NoteUntil = 0;
		FString Note;
		TFunction<void(SkillMenu::EAsk, uint8)> Ask;
		TSharedPtr<SWidget> Screen;
		TWeakObjectPtr<UGameViewportClient> On;
		TStrongObjectPtr<UTexture2D> FrameTexture, IconTexture;
		FSlateBrush Frame;
		TArray<FSlateBrush> Icons;
	};
	FState& Data() { static FState State; return State; }

	const FPlace* PlaceAt(int32 Tab, int32 Spot)
	{
		static const TCHAR* const Classes[] = { TEXT("RIFLE"), TEXT("MAGE"), TEXT("WARRIOR"), TEXT("MEDIC") };
		const FState& D = Data();
		return D.HeroClass < 0 || D.HeroClass > 3 ? nullptr : D.Places.FindByPredicate([&](const FPlace& P)
			{ return P.Branch == Tab + 1 && P.Spot == Spot && P.HeroClass == Classes[D.HeroClass]; });
	}
	int32 Rank(int32 Tab, int32 Spot) { return Spot < 1 ? 0 : (Data().Learned[Tab] >> (4 * (Spot - 1))) & 15; }

	/** Points spent in a branch: the free first rank of the class's own skill does not count. */
	int32 Spent(int32 Tab)
	{
		int32 Sum = 0;
		for (int32 Spot = 1; Spot <= Spots; ++Spot)
		{
			const FPlace* Place = PlaceAt(Tab, Spot);
			Sum += FMath::Max(0, Rank(Tab, Spot) - (Place && Place->bStarting ? 1 : 0));
		}
		return Sum;
	}
	bool Unlocked(int32 Tab, const FPlace& P)
	{
		return Rank(Tab, P.Spot) > 0 || ((P.ParentA == 0 || Rank(Tab, P.ParentA) > 0 || Rank(Tab, P.ParentB) > 0) && Spent(Tab) >= P.BranchPoints);
	}
	bool CanRaise(int32 Tab, const FPlace& P) { return Data().Points > 0 && Unlocked(Tab, P) && Rank(Tab, P.Spot) < P.Ranks.Num(); }

	void Note(const FString& Text) { Data().Note = Text; Data().NoteUntil = FPlatformTime::Seconds() + 3.0; }

	void FetchPlaces()
	{
		FState& D = Data();
		if (D.bAsked) { return; }
		D.bAsked = true;
		TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
		Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/skills")));
		Request->SetVerb(TEXT("GET"));
		Request->OnProcessRequestComplete().BindLambda([](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
		{
			TArray<TSharedPtr<FJsonValue>> List;
			if (!bOk || !Response.IsValid() || Response->GetResponseCode() != 200
				|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Response->GetContentAsString()), List))
			{
				Data().bAsked = false;     // asked again when the menu is opened
				Note(TEXT("Could not read the skills from the server"));
				return;
			}
			TArray<FPlace> Places;
			for (const TSharedPtr<FJsonValue>& Value : List)
			{
				const TSharedPtr<FJsonObject> Object = Value->AsObject();
				if (!Object) { continue; }
				FPlace& P = Places.AddDefaulted_GetRef();
				Object->TryGetNumberField(TEXT("id"), P.Id);
				Object->TryGetNumberField(TEXT("branch"), P.Branch);
				Object->TryGetNumberField(TEXT("spot"), P.Spot);
				Object->TryGetNumberField(TEXT("parentA"), P.ParentA);
				Object->TryGetNumberField(TEXT("parentB"), P.ParentB);
				Object->TryGetNumberField(TEXT("branchPoints"), P.BranchPoints);
				Object->TryGetStringField(TEXT("name"), P.Name);
				Object->TryGetStringField(TEXT("heroClass"), P.HeroClass);
				Object->TryGetStringField(TEXT("branchName"), P.BranchName);
				Object->TryGetStringField(TEXT("about"), P.About);
				Object->TryGetBoolField(TEXT("active"), P.bActive);
				Object->TryGetBoolField(TEXT("starting"), P.bStarting);
				Object->TryGetStringArrayField(TEXT("ranks"), P.Ranks);
				FString Icon;
				Object->TryGetStringField(TEXT("icon"), Icon);
				for (int32 i = 0; i < UE_ARRAY_COUNT(Cells); ++i) { if (Icon == Cells[i]) { P.Cell = i; } }
			}
			Data().Places = MoveTemp(Places);
		});
		Request->ProcessRequest();
	}

	void LoadPictures()
	{
		FState& D = Data();
		if (D.FrameTexture && D.IconTexture) { return; }
		D.FrameTexture.Reset(LoadObject<UTexture2D>(nullptr, TEXT("/Game/UI/SkillMenu/T_SkillMenu.T_SkillMenu")));
		D.IconTexture.Reset(LoadObject<UTexture2D>(nullptr, TEXT("/Game/UI/SkillMenu/T_SkillIcons.T_SkillIcons")));
		D.Frame = FSlateBrush();
		D.Frame.SetResourceObject(D.FrameTexture.Get());
		D.Frame.ImageSize = FVector2f(Design);
		D.Icons.Reset();
		for (int32 i = 0; i < UE_ARRAY_COUNT(Cells); ++i)     // 8 x 4 cells
		{
			FSlateBrush& Icon = D.Icons.AddDefaulted_GetRef();
			Icon.SetResourceObject(D.IconTexture.Get());
			Icon.ImageSize = FVector2f(128.f, 128.f);
			const FVector2f From((i % 8) / 8.f, (i / 8) / 4.f);
			Icon.SetUVRegion(FBox2f(From, From + FVector2f(1 / 8.f, 1 / 4.f)));
		}
	}

	/** The whole menu, painted by hand: a few textures, lines and texts, no widget tree behind it. */
	class SSkillMenu : public SLeafWidget
	{
	public:
		BLOCK_MAP_TAPS()
		SLATE_BEGIN_ARGS(SSkillMenu) {}
		SLATE_END_ARGS()

		void Construct(const FArguments&) { SetCanTick(true); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Design); }

		virtual void Tick(const FGeometry&, const double, const float) override
		{
			// An answer can be lost on the way (UDP): ask how things stand, never repeat the spending itself.
			FState& D = Data();
			const double Now = FPlatformTime::Seconds();
			if (D.WaitingSince > 0 && Now - D.WaitingSince > 1.5)
			{
				D.WaitingSince = Now;
				if (D.Ask) { D.Ask(SkillMenu::EAsk::State, 0); }
			}
		}

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out,
			int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FState& D = Data();
			const FSlateLayoutTransform Fit = Fitted(Geometry);
			const FPen Pen{ Out, Geometry, Fit };
			const double Now = FPlatformTime::Seconds();
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, Dark);
			if (D.FrameTexture) { Pen.Box(Layer + 1, FVector2f::ZeroVector, Design, &D.Frame, FLinearColor::White); }

			Pen.Text(Layer + 2, {672, 41}, TEXT("ATLANTIX"), 27, Gold);
			Pen.Text(Layer + 2, {672, 84}, FString::Printf(TEXT("LEVEL %d  •  %d SKILL POINT%s"), D.Level, D.Points, D.Points == 1 ? TEXT("") : TEXT("S")), 13, Gold);
			const FString Available = FString::Printf(TEXT("SKILL POINTS AVAILABLE: %d"), D.Points);
			Pen.Text(Layer + 2, {662, 738}, Available, 13, Gold);
			Pen.Icon(Layer + 2, {672 + Pen.Width(Available, 13) / 2 + 8, 738}, 24, TEXT("point"));

			for (int32 i = 0; i < Branches; ++i)
			{
				const FPlace* First = PlaceAt(i, 1);
				const bool bOn = i == D.Tab;
				const FVector2f At(372.f + 201.f * i, 126.f), Size(198.f, 42.f);
				Pen.Plate(Layer + 2, At, Size, bOn ? FLinearColor::FromSRGBColor(FColor(20, 104, 126)) : FLinearColor::FromSRGBColor(FColor(14, 42, 58)), Brass);
				if (bOn) { Pen.Frame(Layer + 4, At + FVector2f(5, 5), Size - FVector2f(10, 10), Aqua, 2.f); }
				if (First) { Pen.Text(Layer + 5, At + Size / 2, First->BranchName, 14, bOn ? FLinearColor::White : Gold); }
			}
			const bool bSure = Now - D.ResetTapped < 3.0;
			const bool bAnything = Spent(0) + Spent(1) + Spent(2) > 0;
			Pen.Plate(Layer + 2, {1136, 128}, {134, 38}, bSure ? FLinearColor::FromSRGBColor(FColor(120, 44, 30)) : FLinearColor::FromSRGBColor(FColor(14, 42, 58)), Brass);
			Pen.Text(Layer + 5, {1203, 147}, bSure ? TEXT("PAY 500 GOLD?") : TEXT("RESET (500G)"), 11.5f, bAnything ? Gold : Dull);

			if (!PlaceAt(D.Tab, 1))
			{
				Pen.Text(Layer + 5, {464, 440}, TEXT("Reading the skills..."), 15, Pale);
			}
			else
			{
				PaintLinks(Pen, Layer + 2);
				for (int32 Spot = 1; Spot <= Spots; ++Spot) { PaintPlace(Pen, Layer + 5, Spot); }
				PaintChosen(Pen, Layer + 2);
			}
			for (int32 i = 0; i < Branches; ++i)     // the pressed skill, in the first slot at the bottom right
			{
				if (const FPlace* First = PlaceAt(i, 1); First && First->bActive) { Pen.Icon(Layer + 3, {1187, 732.5f}, 38, Cells[First->Cell]); }
			}
			if (Now < D.NoteUntil) { Pen.Text(Layer + 5, {464, 196}, D.Note, 14, Red); }
			return Layer + 12;
		}

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			FState& D = Data();
			const FVector2f At = TransformPoint(Inverse(Fitted(Geometry)), FVector2f(Geometry.AbsoluteToLocal(Event.GetScreenSpacePosition())));
			auto In = [&At](float X, float Y, float W, float H) { return At.X >= X && At.X <= X + W && At.Y >= Y && At.Y <= Y + H; };
			const double Now = FPlatformTime::Seconds();
			if (In(1276, 20, 68, 64)) { SkillMenu::Close(); return FReply::Handled(); }
			for (int32 i = 0; i < Branches; ++i)
			{
				if (In(372.f + 201.f * i, 120, 198, 54)) { D.Tab = i; D.Chosen = 1; }
			}
			for (int32 Spot = 1; Spot <= Spots; ++Spot)
			{
				if (FVector2f::Distance(At, SpotAt[Spot]) < 52.f) { D.Chosen = Spot; }
			}
			if (In(1130, 120, 146, 54) && D.WaitingSince == 0)
			{
				if (Spent(0) + Spent(1) + Spent(2) == 0) { Note(TEXT("No points are spent yet")); }
				else if (Now - D.ResetTapped < 3.0) { D.ResetTapped = 0; Send(SkillMenu::EAsk::Reset, 0); }
				else { D.ResetTapped = Now; }     // the second tap within three seconds pays
			}
			if (const FPlace* Place = PlaceAt(D.Tab, D.Chosen); Place && In(958, 592, 262, 54) && D.WaitingSince == 0 && CanRaise(D.Tab, *Place))
			{
				Send(SkillMenu::EAsk::Upgrade, static_cast<uint8>(Place->Id));
			}
			return FReply::Handled();
		}
		virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }

	private:
		static FSlateLayoutTransform Fitted(const FGeometry& Geometry)
		{
			const FVector2f Size(Geometry.GetLocalSize());
			const float Scale = FMath::Max(0.01f, FMath::Min(Size.X / Design.X, Size.Y / Design.Y));
			return FSlateLayoutTransform(Scale, (Size - Design * Scale) / 2.f);
		}

		static void Send(SkillMenu::EAsk What, uint8 Skill)
		{
			FState& D = Data();
			if (D.Ask) { D.WaitingSince = FPlatformTime::Seconds(); D.Ask(What, Skill); }
		}

		/** Draws in the picture's pixels. */
		struct FPen
		{
			FSlateWindowElementList& Out;
			const FGeometry& Geometry;
			FSlateLayoutTransform Fit;

			FPaintGeometry At(const FVector2f& Size, const FVector2f& Pos) const { return Geometry.ToPaintGeometry(Size, Concatenate(FSlateLayoutTransform(Pos), Fit)); }
			void Box(int32 L, const FVector2f& Pos, const FVector2f& Size, const FSlateBrush* Brush, const FLinearColor& Tint) const
			{
				FSlateDrawElement::MakeBox(Out, L, At(Size, Pos), Brush, ESlateDrawEffect::None, Tint);
			}
			void Fill(int32 L, const FVector2f& Pos, const FVector2f& Size, const FLinearColor& Tint) const { Box(L, Pos, Size, FCoreStyle::Get().GetBrush("WhiteBrush"), Tint); }
			void Line(int32 L, const TArray<FVector2f>& Points, const FLinearColor& Tint, float Thick) const
			{
				FSlateDrawElement::MakeLines(Out, L, At(Design, FVector2f::ZeroVector), Points, ESlateDrawEffect::None, Tint, true, Thick * Fit.GetScale());
			}
			void Frame(int32 L, const FVector2f& Pos, const FVector2f& Size, const FLinearColor& Tint, float Thick) const
			{
				Line(L, { Pos, {Pos.X + Size.X, Pos.Y}, Pos + Size, {Pos.X, Pos.Y + Size.Y}, Pos }, Tint, Thick);
			}
			void Plate(int32 L, const FVector2f& Pos, const FVector2f& Size, const FLinearColor& Inside, const FLinearColor& Edge) const
			{
				Fill(L, Pos, Size, Inside);
				Frame(L + 1, Pos, Size, Edge, 3.f);
			}
			void Icon(int32 L, const FVector2f& Centre, float Size, const FString& Name, const FLinearColor& Tint = FLinearColor::White) const
			{
				const FState& D = Data();
				for (int32 i = 0; i < D.Icons.Num(); ++i)
				{
					if (D.IconTexture && Name == Cells[i]) { Box(L, Centre - FVector2f(Size, Size) / 2.f, FVector2f(Size, Size), &D.Icons[i], Tint); return; }
				}
			}
			static FSlateFontInfo Font(float Size, bool bBold) { return FCoreStyle::GetDefaultFontStyle(bBold ? "Bold" : "Regular", Size); }
			static FVector2f Measure(const FString& Words, float Size, bool bBold)
			{
				return FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(Words, Font(Size, bBold)));
			}
			static float Width(const FString& Words, float Size, bool bBold = true) { return Measure(Words, Size, bBold).X; }
			void Text(int32 L, const FVector2f& Centre, const FString& Words, float Size, const FLinearColor& Tint, bool bBold = true) const
			{
				const FVector2f Wide = Measure(Words, Size, bBold);
				FSlateDrawElement::MakeText(Out, L, At(Wide, Centre - Wide / 2.f), Words, Font(Size, bBold), ESlateDrawEffect::None, Tint);
			}
			/** Words from the left, broken at the width; what holds a number is blue. Returns where the next line goes. */
			float Paragraph(int32 L, FVector2f From, float Wide, const FString& Words, float Size, const FLinearColor& Tint) const
			{
				const float Space = Width(TEXT(" "), Size, false), High = Measure(TEXT("Ag"), Size, false).Y + 3.f;
				TArray<FString> Lines, Parts;
				Words.ParseIntoArrayLines(Lines);
				for (const FString& One : Lines)
				{
					float X = 0;
					One.ParseIntoArray(Parts, TEXT(" "));
					for (const FString& Word : Parts)
					{
						const float Long = Width(Word, Size, false);
						if (X > 0 && X + Long > Wide) { X = 0; From.Y += High; }
						const bool bNumber = Word.GetCharArray().ContainsByPredicate([](TCHAR C) { return FChar::IsDigit(C); });
						FSlateDrawElement::MakeText(Out, L, At({Long, High}, {From.X + X, From.Y}), Word, Font(Size, false), ESlateDrawEffect::None, bNumber ? Aqua : Tint);
						X += Long + Space;
					}
					From.Y += High;
				}
				return From.Y;
			}
		};

		static void PaintLinks(const FPen& Pen, int32 L)
		{
			const int32 Tab = Data().Tab;
			auto Has = [Tab](int32 Spot) { return Rank(Tab, Spot) > 0; };
			auto Link = [&](const TArray<FVector2f>& Points, bool bOn)
			{
				if (bOn) { Pen.Line(L, Points, Aqua.CopyWithNewOpacity(0.22f), 11.f); }
				Pen.Line(L + 1, Points, bOn ? Aqua : Dull, bOn ? 4.f : 2.5f);
			};
			auto Joint = [&](const FVector2f& At, bool bOn) { Pen.Icon(L + 2, At, bOn ? 36.f : 30.f, bOn ? TEXT("diamond_on") : TEXT("diamond_off")); };
			// the dark ones first, so a lit one always lies on top
			for (const bool bLit : { false, true })
			{
				auto Way = [&](const TArray<FVector2f>& Points, bool bOn) { if (bOn == bLit) { Link(Points, bOn); } };
				Way({ {362, 255}, {271, 255}, {259, 267}, {259, 381} }, Has(1));                 // 1 - 3
				Way({ {362, 255}, {464, 255} }, Has(1));                                        // 1 - joint - 2, 4
				Way({ {464, 255}, {567, 255} }, Has(1) || Has(2));
				Way({ {464, 255}, {464, 381} }, Has(1) || Has(2));
				Way({ {567, 255}, {657, 255}, {669, 267}, {669, 381} }, Has(2));                 // 2 - 6
				Way({ {259, 381}, {362, 381} }, Has(3));                                        // 3, 4 - joint - 5
				Way({ {464, 381}, {362, 381} }, Has(4));
				Way({ {362, 381}, {362, 507} }, Has(3) || Has(4));
				Way({ {464, 381}, {567, 381} }, Has(4));                                        // 4, 6 - joint - 7
				Way({ {669, 381}, {567, 381} }, Has(6));
				Way({ {567, 381}, {567, 507} }, Has(4) || Has(6));
				Way({ {362, 507}, {452, 507}, {464, 519}, {464, 633} }, Has(5));                 // 5 - 8
			}
			Joint({464, 255}, Has(1) || Has(2));
			Joint({362, 381}, Has(3) || Has(4));
			Joint({567, 381}, Has(4) || Has(6));
		}

		static void RankPill(const FPen& Pen, int32 L, const FVector2f& Centre, const FString& Words)
		{
			static const FSlateRoundedBoxBrush Pill(FLinearColor::White, 10.f, FVector2f(42.f, 20.f));
			Pen.Box(L, Centre - FVector2f(21, 10), {42, 20}, &Pill, Brass);
			Pen.Box(L + 1, Centre - FVector2f(19.5f, 8.5f), {39, 17}, &Pill, Dark);
			Pen.Text(L + 2, Centre, Words, 11, FLinearColor::White);
		}

		static void PaintPlace(const FPen& Pen, int32 L, int32 Spot)
		{
			const FState& D = Data();
			const FPlace* P = PlaceAt(D.Tab, Spot);
			if (!P) { return; }
			const FVector2f At = SpotAt[Spot];
			const bool bOpen = Unlocked(D.Tab, *P), bChosen = Spot == D.Chosen;
			if (bOpen)
			{
				Pen.Icon(L, At, NodeSize, Cells[P->Cell], Rank(D.Tab, Spot) > 0 ? FLinearColor::White : FLinearColor(0.42f, 0.42f, 0.42f, 1.f));
				Pen.Icon(L + 1, At, bChosen ? NodeSize * 1.12f : NodeSize, bChosen ? TEXT("node_star") : TEXT("node"));
				RankPill(Pen, L + 2, At + FVector2f(0, 33), FString::Printf(TEXT("%d/%d"), Rank(D.Tab, Spot), P->Ranks.Num()));
			}
			else
			{
				if (bChosen) { Pen.Icon(L, At, NodeSize * 1.12f, TEXT("node_star")); }
				Pen.Icon(L + 1, At, NodeSize, TEXT("node_lock"));
			}
			if (CanRaise(D.Tab, *P)) { Pen.Icon(L + 3, At + FVector2f(31, -29), 30, TEXT("plus")); }
			Pen.Text(L + 2, At + FVector2f(0, 56), P->Name, 13, bOpen ? Pale : Grey, false);
		}

		/** The panel on the right: what the chosen place does now, what the next rank does, and the button. */
		static void PaintChosen(const FPen& Pen, int32 L)
		{
			const FState& D = Data();
			const FPlace* P = PlaceAt(D.Tab, D.Chosen);
			if (!P) { return; }
			const int32 Have = Rank(D.Tab, P->Spot), Most = P->Ranks.Num();
			Pen.Text(L, {1090, 239}, TEXT("SKILL SELECTED:"), 11.5f, Gold);
			Pen.Icon(L, {977, 312}, 88, Cells[P->Cell]);
			Pen.Icon(L + 1, {977, 312}, 88, TEXT("node"));
			RankPill(Pen, L + 2, {977, 345}, FString::Printf(TEXT("%d/%d"), Have, Most));
			// the name gets smaller when it is long
			float Size = 17.f;
			const FString Title = P->Name.ToUpper();
			while (Size > 10.f && FPen::Width(Title, Size) > 224.f) { Size -= 0.5f; }
			const FVector2f Wide = FPen::Measure(Title, Size, true);
			Pen.Text(L, {1030 + Wide.X / 2, 292}, Title, Size, Gold);
			Pen.Paragraph(L, {1030, 309}, 230, P->bActive ? TEXT("Active  •  skill button") : TEXT("Passive  •  always on"), 12, Grey);

			float Y = Pen.Paragraph(L, {938, 386}, 304, P->About, 13, Pale) + 9.f;
			auto Part = [&](const FString& Head, const FString& Body)
			{
				Pen.Text(L, {938 + FPen::Width(Head, 13) / 2, Y + 10}, Head, 13, Gold);
				Y = Pen.Paragraph(L, {938, Y + 21}, 304, Body, 13, Pale) + 7.f;
			};
			if (Have > 0 && Have <= Most) { Part(TEXT("Now:"), P->Ranks[Have - 1]); }
			if (Have < Most) { Part(FString::Printf(TEXT("%s (%d/%d):"), Have ? TEXT("Next rank") : TEXT("First rank"), Have + 1, Most), P->Ranks[Have]); }

			const bool bOpen = Unlocked(D.Tab, *P), bCan = CanRaise(D.Tab, *P);
			if (!bOpen)
			{
				FString Needs;
				const FPlace *A = PlaceAt(D.Tab, P->ParentA), *B = PlaceAt(D.Tab, P->ParentB);
				if (A && Rank(D.Tab, P->ParentA) == 0 && (!B || Rank(D.Tab, P->ParentB) == 0)) { Needs = TEXT("Needs ") + A->Name + (B ? TEXT(" or ") + B->Name : FString()); }
				if (Spent(D.Tab) < P->BranchPoints)
				{
					Needs += (Needs.IsEmpty() ? TEXT("") : TEXT("\n")) + FString::Printf(TEXT("Needs %d points in this tree (%d now)"), P->BranchPoints, Spent(D.Tab));
				}
				Pen.Paragraph(L, {938, Y}, 304, Needs, 12, Red);
			}
			const TArray<FVector2f> Shape = { {960, 619}, {976, 594}, {1203, 594}, {1219, 619}, {1203, 644}, {976, 644}, {960, 619} };
			const FLinearColor Inside = FLinearColor::FromSRGBColor(bCan ? FColor(38, 116, 56) : FColor(36, 50, 56));
			for (float Row = 596; Row < 643; Row += 2.f)     // a six-sided plate has no brush: thin rows, a little lighter on top
			{
				const float In = FMath::Abs(Row - 619.f) * 16.f / 25.f, Shade = 1.25f - (Row - 596.f) / 94.f;
				Pen.Fill(L, {961 + In, Row}, {257 - 2 * In, 2.6f}, (Inside * Shade).CopyWithNewOpacity(1.f));
			}
			Pen.Line(L + 1, Shape, bCan ? Gold : Brass, 3.f);
			const TCHAR* Label = D.WaitingSince > 0 ? TEXT("...") : Have >= Most ? TEXT("HIGHEST RANK") : !bOpen ? TEXT("LOCKED") : bCan ? TEXT("UPGRADE  •  1 PT") : TEXT("NO POINTS LEFT");
			Pen.Text(L + 2, {1089.5f, 619}, Label, 15, bCan ? FLinearColor::White : Grey);
		}
	};
}

using namespace SkillMenuPrivate;

void SkillMenu::Start(int32 HeroClass, TFunction<void(EAsk, uint8)> Ask)
{
	FState& D = Data();
	Close();
	if (D.HeroClass != HeroClass) { D.Tab = 0; D.Chosen = 1; }
	D.HeroClass = HeroClass;
	D.Ask = MoveTemp(Ask);
	FetchPlaces();       // the battle buttons show the learned skills
	LoadPictures();
}

void SkillMenu::Stop()
{
	FState& D = Data();
	Close();
	D.HeroClass = -1;
	D.Ask = nullptr;
	D.Points = 0;
	FMemory::Memzero(D.Learned);
	D.FrameTexture.Reset();
	D.IconTexture.Reset();
}

void SkillMenu::SetState(int32 Level, int32 Points, const uint32 (&Learned)[3], uint8 Result)
{
	FState& D = Data();
	D.Level = Level;
	D.Points = Points;
	for (int32 i = 0; i < Branches; ++i) { D.Learned[i] = Learned[i]; }
	D.WaitingSince = 0;
	static const TCHAR* const Notes[] = { TEXT(""), TEXT("No skill point left"), TEXT("This skill is still locked"), TEXT("This is the highest rank"),
		TEXT("A reset costs 500 gold"), TEXT("No points are spent yet"), TEXT("That did not work, please try again") };
	if (Result > 0 && Result < UE_ARRAY_COUNT(Notes)) { Note(Notes[Result]); }
}

void SkillMenu::Toggle()
{
	FState& D = Data();
	if (IsOpen()) { Close(); return; }
	if (D.HeroClass < 0 || !GEngine || !GEngine->GameViewport) { return; }
	LoadPictures();
	FetchPlaces();
	D.NoteUntil = D.ResetTapped = 0;
	D.WaitingSince = FPlatformTime::Seconds();
	if (D.Ask) { D.Ask(EAsk::State, 0); }
	D.Screen = SNew(SSkillMenu);
	D.On = GEngine->GameViewport;
	D.On->AddViewportWidgetContent(D.Screen.ToSharedRef(), 15);     // over the buttons and windows, under the login screen
}

void SkillMenu::Close()
{
	FState& D = Data();
	if (D.Screen && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Screen.ToSharedRef()); }
	D.Screen.Reset();
	D.WaitingSince = 0;
}

bool SkillMenu::IsOpen() { return Data().Screen.IsValid(); }

int32 SkillMenu::Points() { return Data().Points; }

static SkillMenu::FBadge BadgeOf(const FPlace& P, int32 Rank)
{
	const FState& D = Data();
	return { D.IconTexture && D.Icons.IsValidIndex(P.Cell) ? &D.Icons[P.Cell] : nullptr, Rank };
}

SkillMenu::FBadge SkillMenu::Pressed()
{
	for (int32 Tab = 0; Tab < Branches; ++Tab)
	{
		for (int32 Spot = 1; Spot <= Spots; ++Spot)
		{
			const FPlace* P = PlaceAt(Tab, Spot);
			if (P && P->bActive && P->bStarting) { return BadgeOf(*P, FMath::Max(1, Rank(Tab, Spot))); }
		}
	}
	return FBadge();
}

void SkillMenu::Passives(TArray<FBadge>& Out, int32 Most)
{
	TArray<TPair<int32, FBadge>> Found;
	for (int32 Tab = 0; Tab < Branches; ++Tab)
	{
		for (int32 Spot = 1; Spot <= Spots; ++Spot)
		{
			const FPlace* P = PlaceAt(Tab, Spot);
			const int32 Has = P && !P->bActive ? Rank(Tab, Spot) : 0;
			if (Has > 0) { Found.Add({ Has + (P->bStarting ? 100 : 0), BadgeOf(*P, Has) }); }
		}
	}
	Found.StableSort([](const TPair<int32, FBadge>& A, const TPair<int32, FBadge>& B) { return A.Key > B.Key; });
	for (int32 i = 0; i < Found.Num() && i < Most; ++i) { Out.Add(Found[i].Value); }
}

#if !UE_BUILD_SHIPPING
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Widgets/SWindow.h"

/**
 * Atlantis.SkillMenuShot <class 0-3> <tab 0-2> <spot 1-8> <file.png>: draws the menu with made-up ranks in a window of its own
 * and saves the picture, to check the look without Play or a login. The first call only reads the skills from the server.
 */
static FAutoConsoleCommand SkillMenuShot(TEXT("Atlantis.SkillMenuShot"), TEXT("Saves a picture of the skill menu: class tab spot file"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
{
	FState& D = Data();
	if (Args.Num() < 4 || D.HeroClass >= 0) { return; }     // never while a hero is in the world
	FetchPlaces();
	LoadPictures();
	D.HeroClass = FMath::Clamp(FCString::Atoi(*Args[0]), 0, 3);
	D.Tab = FMath::Clamp(FCString::Atoi(*Args[1]), 0, 2);
	D.Chosen = FMath::Clamp(FCString::Atoi(*Args[2]), 1, 8);
	const uint32 Made[3] = { 0x2315u, 0x1u, 0x1u };
	SkillMenu::SetState(16, 4, Made, 0);
	TSharedRef<SWindow> Window = SNew(SWindow).ClientSize(FVector2D(Design)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize) [ SNew(SSkillMenu) ];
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
	SkillMenu::Stop();
}));
#endif
