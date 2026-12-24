#include "Leaderboard.h"

#include "Amount.h"
#include "ClientEndpoint.h"
#include "HudArt.h"
#include "TapShield.h"

#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Widgets/SLeafWidget.h"

namespace LeaderboardPrivate
{
	// laid out in these units and scaled to the screen at once, like the events window
	const FVector2f Design(1344.f, 756.f);
	const FLinearColor Aqua = FLinearColor::FromSRGBColor(FColor(110, 226, 236));
	const FLinearColor Pale = FLinearColor::FromSRGBColor(FColor(214, 226, 228));
	const FLinearColor Grey = FLinearColor::FromSRGBColor(FColor(140, 158, 164));
	constexpr int32 Podium = 3, PerPage = 6;

	struct FRow
	{
		int32 Place = 0, ClassPlace = 0, Class = 0, Level = 0;
		int64 Id = 0, Power = 0;
		FString Name;
	};
	struct FState
	{
		TArray<FRow> Rows;
		FRow You;                       // Place 0: not known
		uint32 Hero = 0;
		int32 Class = -1, Page = 0;     // Class -1: all
		bool bAsking = false, bFailed = false, bRead = false;
		TSharedPtr<SWidget> Screen;
		TWeakObjectPtr<UGameViewportClient> On;
	};
	FState& Data() { static FState* State = new FState(); return *State; }

	FRow Read(const TSharedPtr<FJsonObject>& O)
	{
		FRow R;
		O->TryGetNumberField(TEXT("place"), R.Place); O->TryGetNumberField(TEXT("classPlace"), R.ClassPlace); O->TryGetNumberField(TEXT("id"), R.Id);
		O->TryGetStringField(TEXT("name"), R.Name); O->TryGetNumberField(TEXT("heroClass"), R.Class); O->TryGetNumberField(TEXT("level"), R.Level);
		O->TryGetNumberField(TEXT("power"), R.Power);
		R.Class = FMath::Clamp(R.Class, 0, 3);
		return R;
	}

	void Fetch()
	{
		FState& D = Data();
		if (D.bAsking) { return; }
		D.bAsking = true;
		TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
		Request->SetURL(ClientEndpoint::LocalUrl(TEXT("http"), TEXT("/game/api/leaderboard")) + FString::Printf(TEXT("?hero=%u"), D.Hero));
		Request->SetVerb(TEXT("GET"));
		Request->SetTimeout(10.f);
		Request->OnProcessRequestComplete().BindLambda([](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
		{
			FState& D = Data();
			D.bAsking = false;
			TSharedPtr<FJsonObject> Board;
			const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
			D.bFailed = !bOk || !Response.IsValid() || Response->GetResponseCode() != 200
				|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Response->GetContentAsString()), Board) || !Board
				|| !Board->TryGetArrayField(TEXT("heroes"), List);
			if (D.bFailed) { return; }
			D.bRead = true;
			D.Rows.Reset();
			for (const TSharedPtr<FJsonValue>& Value : *List) { if (const TSharedPtr<FJsonObject> O = Value->AsObject()) { D.Rows.Add(Read(O)); } }
			const TSharedPtr<FJsonObject>* You = nullptr;
			D.You = Board->TryGetObjectField(TEXT("you"), You) ? Read(*You) : FRow();
		});
		Request->ProcessRequest();
	}

	/** The rows of the chosen tab, best first. */
	void Shown(TArray<const FRow*>& Out)
	{
		const FState& D = Data();
		for (const FRow& One : D.Rows) { if (D.Class < 0 ? One.Place <= 50 : One.Class == D.Class && One.ClassPlace <= 50) { Out.Add(&One); } }
	}
	int32 Place(const FRow& One) { return Data().Class < 0 ? One.Place : One.ClassPlace; }
	int32 Pages(int32 Rows) { return FMath::Max(1, FMath::DivideAndRoundUp(Rows - Podium, PerPage)); }

	const FSlateBrush* Face(int32 Class)
	{
		static FSlateBrush* Faces = nullptr;
		if (!Faces)
		{
			UTexture2D* Sheet = HudArt::Load(TEXT("/Game/UI/Hud/T_Faces.T_Faces"));
			if (!Sheet) { return FCoreStyle::Get().GetBrush("NoBrush"); }
			Faces = new FSlateBrush[4];
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector2f At((i % 2) * 0.5f, (i / 2) * 0.5f);
				Faces[i].SetResourceObject(Sheet);
				Faces[i].ImageSize = FVector2f(256.f, 256.f);
				Faces[i].SetUVRegion(FBox2f(At, At + FVector2f(0.5f, 0.5f)));
			}
		}
		return &Faces[FMath::Clamp(Class, 0, 3)];
	}

	FGeometry Fitted(const FGeometry& Geometry)
	{
		const FVector2f Size(Geometry.GetLocalSize());
		const float Scale = FMath::Max(0.01f, FMath::Min(Size.X / Design.X, Size.Y / Design.Y));
		return Geometry.MakeChild(Design, FSlateLayoutTransform(Scale, (Size - Design * Scale) / 2.f));
	}

	class SLeaderboard : public SLeafWidget
	{
	public:
		BLOCK_MAP_TAPS()
		SLATE_BEGIN_ARGS(SLeaderboard) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Design); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FState& D = Data();
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.6f));
			const FGeometry Inside = Fitted(Geometry);
			const HudArt::FPen Pen{ Out, Inside };
			const int32 L = Layer + 1;
			auto Line = [&](const FVector2f& From, const FVector2f& To, const FLinearColor& Tint, float Thick)
			{
				FSlateDrawElement::MakeLines(Out, L + 3, Inside.ToPaintGeometry(), TArray<FVector2f>{ From, To }, ESlateDrawEffect::None, Tint, true, Thick * Inside.Scale);
			};
			Pen.Box(L, PanelAt(), PanelSize(), Look().Panel);
			Pen.Text(L + 1, FVector2f(106.f, 80.f), 0.f, TEXT("LEADERBOARD"), 21, FLinearColor::White);

			static const TCHAR* const Names[] = { TEXT("All heroes"), TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
			for (int32 i = 0; i < 5; ++i)
			{
				const FVector2f At = TabAt(i);
				const bool bOn = D.Class == i - 1;
				Pen.Box(L + 1, At, TabSize(), bOn ? Look().Taken : Look().Card);
				const FVector2f Icon = At + FVector2f(40.f, TabSize().Y / 2);
				if (i) { Pen.Picture(L + 2, Icon, 27.f, Face(i - 1)); }
				else if (const FSlateBrush* Sign = Leaderboard::Mark()) { Pen.Picture(L + 2, Icon, 25.f, Sign); }
				Pen.Text(L + 2, At + FVector2f(80.f, TabSize().Y / 2), 0.f, Names[i], 15, bOn ? FLinearColor::White : Pale);
			}
			Pen.Text(L + 1, FVector2f(106.f, 608.f), 0.f, TEXT("POWER"), 13, Aqua);
			Pen.Text(L + 1, FVector2f(106.f, 632.f), 0.f, TEXT("70% damage per second"), 11, Grey);
			Pen.Text(L + 1, FVector2f(106.f, 652.f), 0.f, TEXT("30% attack"), 11, Grey);
			Pen.Text(L + 1, FVector2f(106.f, 672.f), 0.f, TEXT("Skills do not count yet"), 11, Grey);

			// the red X, as on the big map
			Pen.Box(L + 1, CloseAt(), CloseSize(), Look().Red);
			const FVector2f Mid = CloseAt() + CloseSize() / 2.f;
			for (const float Side : { 1.f, -1.f }) { Line(Mid - FVector2f(13.f, 13.f * Side), Mid + FVector2f(13.f, 13.f * Side), FLinearColor::White, 7.f); }

			TArray<const FRow*> Rows;
			Shown(Rows);
			if (!Rows.Num())
			{
				Pen.Text(L + 1, FVector2f(795.f, 380.f), 0.5f, D.bRead ? TEXT("No hero here yet") : D.bFailed ? TEXT("Could not read the leaderboard from the server") : TEXT("Reading the leaderboard..."), 16, Pale);
				return L + 7;
			}
			// the best three: the first in the middle and higher
			for (int32 i = 0; i < FMath::Min(Podium, Rows.Num()); ++i)
			{
				const FRow& One = *Rows[i];
				const bool bFirst = i == 0, bOwn = One.Id == D.Hero;
				constexpr float Wide = 250.f;
				const float X = Left + (i == 0 ? 265.f : i == 1 ? 0.f : 530.f), Y = bFirst ? 62.f : 84.f, Bottom = 284.f;
				Pen.Box(L + 1, FVector2f(X, Y), FVector2f(Wide, Bottom - Y), bOwn || bFirst ? Look().Taken : Look().Card);
				const float C = X + Wide / 2, Radius = bFirst ? 55.f : 46.f;
				Pen.Picture(L + 2, FVector2f(C, Y + 12.f + Radius), Radius, Face(One.Class));
				Pen.Box(L + 3, FVector2f(X + 12.f, Y + 12.f), FVector2f(44.f, 44.f), Look().Medal[i]);
				Pen.Text(L + 4, FVector2f(X + 34.f, Y + 34.f), 0.5f, FString::FromInt(i + 1), 20, FLinearColor::White);
				Pen.Text(L + 2, FVector2f(C, Bottom - 74.f), 0.5f, One.Name, bFirst ? 17 : 15, bOwn ? Aqua : FLinearColor::White);
				Pen.Text(L + 2, FVector2f(C, Bottom - 50.f), 0.5f, FString::Printf(TEXT("Level %d"), One.Level), 11, Pale);
				Pen.Text(L + 2, FVector2f(C, Bottom - 22.f), 0.5f, Amount(One.Power), bFirst ? 21 : 18, Aqua);
			}
			const int32 Last = Pages(Rows.Num());
			const int32 First = Podium + FMath::Clamp(D.Page, 0, Last - 1) * PerPage;
			for (int32 i = 0; i < PerPage && First + i < Rows.Num(); ++i) { Entry(Pen, L + 1, 298.f + 54.f * i, *Rows[First + i], Rows[First + i]->Id == D.Hero, false); }
			if (Rows.Num() <= Podium) { Pen.Text(L + 1, FVector2f(795.f, 450.f), 0.5f, TEXT("More heroes appear here as they join"), 13, Grey); }
			if (Last > 1)
			{
				for (int32 i = 0; i < 2; ++i)      // up, down
				{
					const bool bCan = i ? D.Page < Last - 1 : D.Page > 0;
					const FVector2f At = ArrowAt(i), C = At + ArrowSize() / 2.f;
					const float Side = i ? 1.f : -1.f;
					Pen.Box(L + 1, At, ArrowSize(), bCan ? Look().Press : Look().Card);
					Line(C + FVector2f(-14.f, -7.f * Side), C + FVector2f(0.f, 7.f * Side), bCan ? FLinearColor::White : Grey, 5.f);
					Line(C + FVector2f(0.f, 7.f * Side), C + FVector2f(14.f, -7.f * Side), bCan ? FLinearColor::White : Grey, 5.f);
				}
			}
			if (D.You.Place) { Entry(Pen, L + 1, 634.f, D.You, true, true); }
			return L + 7;
		}

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			FState& D = Data();
			const FVector2f P(Fitted(Geometry).AbsoluteToLocal(Event.GetScreenSpacePosition()));
			auto In = [&P](const FVector2f& Corner, const FVector2f& Wide) { return P.X >= Corner.X && P.Y >= Corner.Y && P.X <= Corner.X + Wide.X && P.Y <= Corner.Y + Wide.Y; };
			if (!In(PanelAt(), PanelSize()) || In(CloseAt() - FVector2f(8.f, 8.f), CloseSize() + FVector2f(16.f, 16.f))) { Leaderboard::Close(); return FReply::Handled(); }
			for (int32 i = 0; i < 5; ++i) { if (In(TabAt(i), TabSize())) { D.Class = i - 1; D.Page = 0; return FReply::Handled(); } }
			for (int32 i = 0; i < 2; ++i) { if (In(ArrowAt(i), ArrowSize())) { Turn(i ? 1 : -1); } }
			return FReply::Handled();
		}
		virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }
		virtual FReply OnMouseWheel(const FGeometry&, const FPointerEvent& Event) override { Turn(Event.GetWheelDelta() < 0.f ? 1 : -1); return FReply::Handled(); }

	private:
		struct FLook
		{
			FSlateRoundedBoxBrush Panel{ FLinearColor(0.012f, 0.035f, 0.06f, 0.97f), 16.f, FLinearColor(0.15f, 0.55f, 0.8f, 1.f), 2.f };
			FSlateRoundedBoxBrush Card{ FLinearColor(0.02f, 0.06f, 0.09f, 1.f), 10.f, FLinearColor(0.12f, 0.25f, 0.33f, 1.f), 1.5f };
			FSlateRoundedBoxBrush Taken{ FLinearColor(0.02f, 0.16f, 0.2f, 1.f), 10.f, FLinearColor(0.15f, 0.75f, 0.85f, 1.f), 2.f };
			FSlateRoundedBoxBrush Press{ FLinearColor(0.02f, 0.34f, 0.48f, 1.f), 12.f, FLinearColor(0.4f, 0.9f, 1.f, 1.f), 2.f };
			FSlateRoundedBoxBrush Red{ FLinearColor(0.52f, 0.018f, 0.018f, 1.f), 14.f, FLinearColor(1.f, 0.42f, 0.36f, 1.f), 2.5f };
			FSlateRoundedBoxBrush Medal[3] = {
				{ FLinearColor(0.02f, 0.4f, 0.55f, 1.f), 22.f, FLinearColor(0.5f, 0.95f, 1.f, 1.f), 2.5f },
				{ FLinearColor(0.2f, 0.25f, 0.3f, 1.f), 22.f, FLinearColor(0.7f, 0.78f, 0.84f, 1.f), 2.5f },
				{ FLinearColor(0.16f, 0.075f, 0.035f, 1.f), 22.f, FLinearColor(0.6f, 0.32f, 0.18f, 1.f), 2.5f } };
		};
		static const FLook& Look() { static FLook* It = nullptr; if (!It) { It = new FLook; } return *It; }

		static constexpr float Left = 352.f;
		static FVector2f PanelAt() { return FVector2f(82.f, 40.f); }
		static FVector2f PanelSize() { return FVector2f(1180.f, 676.f); }
		static FVector2f TabAt(int32 i) { return FVector2f(102.f, 120.f + 92.f * i); }
		static FVector2f TabSize() { return FVector2f(226.f, 80.f); }
		static FVector2f CloseAt() { return FVector2f(1148.f, 62.f); }
		static FVector2f CloseSize() { return FVector2f(90.f, 64.f); }
		static FVector2f ArrowAt(int32 i) { return FVector2f(1148.f, 146.f + 72.f * i); }
		static FVector2f ArrowSize() { return FVector2f(90.f, 64.f); }

		static void Turn(int32 By)
		{
			TArray<const FRow*> Rows;
			Shown(Rows);
			Data().Page = FMath::Clamp(Data().Page + By, 0, Pages(Rows.Num()) - 1);
		}

		/** One line. bPinned: the own hero at the bottom, with his place among all when another class is shown. */
		static void Entry(const HudArt::FPen& Pen, int32 L, float Y, const FRow& One, bool bOwn, bool bPinned)
		{
			const float High = bPinned ? 62.f : 48.f, C = Y + High / 2;
			Pen.Box(L, FVector2f(Left, Y), FVector2f(886.f, High), bOwn ? Look().Taken : Look().Card);
			const int32 Class = Data().Class;
			Pen.Text(L + 1, FVector2f(Left + 40.f, C), 0.5f, FString::Printf(TEXT("%d"), Class < 0 || Class == One.Class ? Place(One) : One.Place), 17, bOwn ? Aqua : Pale);
			Pen.Picture(L + 1, FVector2f(Left + 104.f, C), High / 2 - 4.f, Face(One.Class));
			Pen.Text(L + 1, FVector2f(Left + 146.f, C), 0.f, One.Name, 15, FLinearColor::White);
			if (bPinned) { Pen.Text(L + 1, FVector2f(Left + 420.f, C), 0.f, Class < 0 || Class == One.Class ? TEXT("YOU") : TEXT("YOU, among all heroes"), 12, Aqua); }
			Pen.Text(L + 1, FVector2f(Left + 640.f, C), 0.f, FString::Printf(TEXT("Level %d"), One.Level), 12, Grey);
			Pen.Text(L + 1, FVector2f(Left + 862.f, C), 1.f, Amount(One.Power), 17, Aqua);
		}
	};
}

void Leaderboard::SetHero(uint32 Id) { LeaderboardPrivate::Data().Hero = Id; }

void Leaderboard::Toggle()
{
	using namespace LeaderboardPrivate;
	FState& D = Data();
	if (D.Screen) { Close(); return; }
	if (!GEngine || !GEngine->GameViewport) { return; }
	Fetch();
	D.Class = -1;
	D.Page = 0;
	D.On = GEngine->GameViewport;
	D.Screen = SNew(SLeaderboard);
	D.On->AddViewportWidgetContent(D.Screen.ToSharedRef(), 31);
}

void Leaderboard::Close()
{
	LeaderboardPrivate::FState& D = LeaderboardPrivate::Data();
	if (D.Screen && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Screen.ToSharedRef()); }
	D.Screen.Reset();
}

const FSlateBrush* Leaderboard::Mark()
{
	static FSlateBrush* Brush = nullptr;
	if (!Brush)
	{
		UTexture2D* Picture = HudArt::Load(TEXT("/Game/UI/MapMarks/T_Mark_Rank.T_Mark_Rank"));
		if (!Picture) { return nullptr; }
		Brush = new FSlateBrush();
		Brush->SetResourceObject(Picture);
		Brush->ImageSize = FVector2f(256.f, 256.f);
	}
	return Brush;
}

#if !UE_BUILD_SHIPPING
#include "HAL/IConsoleManager.h"
#include "ImageUtils.h"
#include "Misc/FileHelper.h"
#include "Widgets/SWindow.h"

/** Atlantis.RanksShot <hero id> <class -1 to 3> <0 server, else that many made-up heroes> <file.png>: a picture without Play. With 0 the first call only reads the server. */
static FAutoConsoleCommand RanksShot(TEXT("Atlantis.RanksShot"), TEXT("Saves a picture of the leaderboard: hero class made-up file"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
{
	using namespace LeaderboardPrivate;
	FState& D = Data();
	if (Args.Num() < 4 || D.Screen) { return; }
	D.Hero = FCString::Atoi(*Args[0]);
	D.Class = FCString::Atoi(*Args[1]);
	D.Page = 0;
	const int32 MadeUp = FCString::Atoi(*Args[2]);
	const TArray<FRow> Kept = D.Rows;
	const FRow KeptYou = D.You;
	if (!MadeUp) { Fetch(); }
	else
	{
		D.Rows.Reset();
		int32 Places[4] = {};
		for (int32 i = 0; i < MadeUp; ++i)
		{
			FRow& R = D.Rows.AddDefaulted_GetRef();
			R.Place = i + 1; R.Class = (i * 7 + 2) % 4; R.ClassPlace = ++Places[R.Class]; R.Id = 1000 + i; R.Level = 750 - i * 9; R.Power = 48250 - i * 731;
			R.Name = FString::Printf(TEXT("Hero%d"), i + 1);
			if (R.Id == D.Hero) { D.You = R; }
		}
	}
	const TSharedRef<SWindow> Window = SNew(SWindow).ClientSize(FVector2D(1344, 756)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize) [ SNew(SLeaderboard) ];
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
	if (MadeUp) { D.Rows = Kept; D.You = KeptYou; }
}));
#endif
