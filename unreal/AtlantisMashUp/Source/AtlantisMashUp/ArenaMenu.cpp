#include "ArenaMenu.h"

#include "Amount.h"
#include "GameProtocol.h"
#include "HudArt.h"
#include "TapShield.h"

#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SLeafWidget.h"

namespace ArenaMenuPrivate
{
	const FVector2f Design(1344.f, 756.f);
	const FLinearColor Aqua = FLinearColor::FromSRGBColor(FColor(110, 226, 236));
	const FLinearColor Pale = FLinearColor::FromSRGBColor(FColor(214, 226, 228));
	const FLinearColor Grey = FLinearColor::FromSRGBColor(FColor(140, 158, 164));
	constexpr uint8 Lobby = 1, Waves = 2, Bosses = 3, Over = 4;

	struct FState
	{
		GameProtocol::FArenaState Now;
		double Until = 0;
		TFunction<void(uint8)> Ask;
		TSharedPtr<SWidget> Screen, Strip;
		TWeakObjectPtr<UGameViewportClient> On;
	};
	FState& Data() { static FState* State = new FState(); return *State; }

	int32 Seconds() { return FMath::Max(0, FMath::CeilToInt(Data().Until - FPlatformTime::Seconds())); }
	FString Clock(int32 S) { return FString::Printf(TEXT("%d:%02d"), S / 60, S % 60); }
	FString Levels(int32 Tier) { return FString::Printf(TEXT("%d - %d"), Tier * 50, Tier == 14 ? 750 : Tier * 50 + 49); }

	FGeometry Fitted(const FGeometry& Geometry)
	{
		const FVector2f Size(Geometry.GetLocalSize());
		const float Scale = FMath::Max(0.01f, FMath::Min(Size.X / Design.X, Size.Y / Design.Y));
		return Geometry.MakeChild(Design, FSlateLayoutTransform(Scale, (Size - Design * Scale) / 2.f));
	}

	/** At the top in the middle. Lets every tap through. */
	class SArenaStrip : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SArenaStrip) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) { SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Design); }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const FState& D = Data();
			const GameProtocol::FArenaState& A = D.Now;
			if (!A.Joined || A.Phase == 0 || A.Phase == Over || D.Screen) { return Layer; }
			FGeometry Inside = Fitted(Geometry);
			const HudArt::FPen Pen{ Out, Inside };
			static const FSlateRoundedBoxBrush Back(FLinearColor(0.01f, 0.03f, 0.06f, 0.8f), 12.f, FLinearColor(0.15f, 0.55f, 0.8f, 0.9f), 1.5f);
			constexpr float X = 672.f, Wide = 292.f;
			Pen.Box(Layer, FVector2f(X - Wide / 2, 8.f), FVector2f(Wide, 62.f), Back);
			const int32 S = Seconds();
			const FString Name = A.Phase == Lobby ? FString(TEXT("ARENA OPENS")) : A.Phase == Waves ? FString::Printf(TEXT("WAVE %d / %d"), A.Wave, A.Waves)
				: A.Bosses ? FString::Printf(TEXT("%s: %d LEFT"), A.Players > 1 ? TEXT("BOSSES") : TEXT("BOSS"), A.Bosses) : FString(TEXT("BOSS"));
			Pen.Text(Layer + 1, FVector2f(X - Wide / 2 + 16.f, 26.f), 0.f, Name, 15, FLinearColor::White);
			Pen.Text(Layer + 1, FVector2f(X + Wide / 2 - 16.f, 26.f), 1.f, Clock(S), 17, S <= 10 ? FLinearColor(1.f, 0.55f, 0.35f) : Aqua);
			const FString Rest = A.Phase == Lobby ? FString::Printf(TEXT("%d of 3 heroes, level %s"), A.Players, *Levels(A.Tier))
				: FString::Printf(TEXT("%s kills   EXP x%d   +%d levels"), *Amount(A.Kills), A.Times, A.Levels);
			Pen.Text(Layer + 1, FVector2f(X, 52.f), 0.5f, Rest, 11, Pale);
			return Layer + 3;
		}
	};

	/** The page that is open. A new event gets its number here, a tab in Tabs(), its picture in Picture() and a page in SEventsWindow. */
	enum EPage { ArenaPage, TowerPage, PageCount };
	int32& Page() { static int32 Which = 0; return Which; }

	/** The pictures of the pages: game/ui/events, imported by import_event_pictures.py. */
	const FSlateBrush* Picture(int32 Which)
	{
		static FSlateBrush* Brushes[PageCount] = {};
		if (!Brushes[Which])
		{
			UTexture2D* Texture = HudArt::Load(Which == ArenaPage ? TEXT("/Game/UI/Events/T_Event_Arena.T_Event_Arena") : TEXT("/Game/UI/Events/T_Event_Tower.T_Event_Tower"));
			if (!Texture) { return nullptr; }
			Brushes[Which] = new FSlateBrush();
			Brushes[Which]->SetResourceObject(Texture);
			Brushes[Which]->ImageSize = FVector2f(1560.f, 420.f);
		}
		return Brushes[Which];
	}

	/** The events: a tab for each at the left, its page at the right with a picture, what happens when, and the way in. */
	class SEventsWindow : public SLeafWidget
	{
	public:
		BLOCK_MAP_TAPS()
		SLATE_BEGIN_ARGS(SEventsWindow) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&) {}
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(Design); }

		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geometry, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			FSlateDrawElement::MakeBox(Out, Layer, Geometry.ToPaintGeometry(), FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.6f));
			const FGeometry Inside = Fitted(Geometry);
			const HudArt::FPen Pen{ Out, Inside };
			const int32 L = Layer + 1;
			Pen.Box(L, At, Size, Look().Panel);
			Pen.Text(L + 1, FVector2f(At.X + 24.f, At.Y + 40.f), 0.f, TEXT("EVENTS"), 25, FLinearColor::White);
			for (int32 i = 0; i < PageCount; ++i)
			{
				const FVector2f Spot = TabAt(i);
				const bool bOn = i == Page();
				Pen.Box(L + 1, Spot, TabSize, bOn ? Look().Taken : Look().Card);
				if (i == ArenaPage) { if (const FSlateBrush* Sign = ArenaMenu::Mark()) { Pen.Picture(L + 2, Spot + FVector2f(38.f, 40.f), 25.f, Sign); } }
				else { Pen.Picture(L + 2, Spot + FVector2f(38.f, 40.f), 23.f, HudArt::EPart::Shield); }
				Pen.Text(L + 2, Spot + FVector2f(74.f, 29.f), 0.f, i == ArenaPage ? TEXT("Arena EXP") : TEXT("Tower Defence"), 14, bOn ? FLinearColor::White : Pale);
				Pen.Text(L + 2, Spot + FVector2f(74.f, 54.f), 0.f, Status(i), 11, i == ArenaPage ? Aqua : Grey);
			}
			// the red X, as on the big map
			Pen.Box(L + 1, CloseAt, CloseSize, Look().Red);
			const FVector2f Mid = CloseAt + CloseSize / 2.f;
			for (const float Side : { 1.f, -1.f })
			{
				FSlateDrawElement::MakeLines(Out, L + 2, Inside.ToPaintGeometry(), TArray<FVector2f>{ Mid - FVector2f(13.f, 13.f * Side), Mid + FVector2f(13.f, 13.f * Side) },
					ESlateDrawEffect::None, FLinearColor::White, true, 7.f * Inside.Scale);
			}
			// the picture with the name on it
			if (const FSlateBrush* Shown = Picture(Page()))
			{
				FSlateDrawElement::MakeBox(Out, L + 1, Inside.ToPaintGeometry(PictureSize, FSlateLayoutTransform(FVector2f(Left, PictureY))), Shown, ESlateDrawEffect::None, FLinearColor::White);
			}
			FSlateDrawElement::MakeBox(Out, L + 2, Inside.ToPaintGeometry(FVector2f(PictureSize.X, 62.f), FSlateLayoutTransform(FVector2f(Left, PictureY + PictureSize.Y - 62.f))),
				FCoreStyle::Get().GetBrush("WhiteBrush"), ESlateDrawEffect::None, FLinearColor(0.f, 0.01f, 0.03f, 0.72f));
			const float NameY = PictureY + PictureSize.Y - 31.f;
			Pen.Text(L + 3, FVector2f(Left + 20.f, NameY), 0.f, Page() == ArenaPage ? TEXT("ARENA OF ZEUS") : TEXT("TOWER DEFENCE WARS"), 24, FLinearColor::White);
			Pen.Text(L + 3, FVector2f(Left + PictureSize.X - 20.f, NameY), 1.f, Status(Page()), 15, Page() == ArenaPage ? Aqua : Pale);
			if (Page() == ArenaPage) { PaintArena(Pen, L + 1); } else { PaintTower(Pen, L + 1); }
			return L + 7;
		}

		virtual FReply OnMouseButtonDown(const FGeometry& Geometry, const FPointerEvent& Event) override
		{
			FState& D = Data();
			const FVector2f P(Fitted(Geometry).AbsoluteToLocal(Event.GetScreenSpacePosition()));
			auto In = [&P](const FVector2f& Corner, const FVector2f& Wide) { return P.X >= Corner.X && P.Y >= Corner.Y && P.X <= Corner.X + Wide.X && P.Y <= Corner.Y + Wide.Y; };
			if (!In(At, Size) || In(CloseAt - FVector2f(8.f, 8.f), CloseSize + FVector2f(16.f, 16.f))) { ArenaMenu::Close(); return FReply::Handled(); }
			for (int32 i = 0; i < PageCount; ++i) { if (In(TabAt(i), TabSize)) { Page() = i; return FReply::Handled(); } }
			if (Page() == ArenaPage && D.Ask && !(D.Now.Joined && D.Now.Phase == Over) && In(EnterAt, ButtonSize))
			{
				D.Ask(D.Now.Joined ? 2 : 1);
				if (D.Now.Joined) { ArenaMenu::Close(); }
			}
			return FReply::Handled();
		}
		virtual FReply OnMouseButtonUp(const FGeometry&, const FPointerEvent&) override { return FReply::Handled(); }

	private:
		struct FLook
		{
			FSlateRoundedBoxBrush Panel{ FLinearColor(0.012f, 0.035f, 0.06f, 0.97f), 16.f, FLinearColor(0.15f, 0.55f, 0.8f, 1.f), 2.f };
			FSlateRoundedBoxBrush Card{ FLinearColor(0.02f, 0.06f, 0.09f, 1.f), 10.f, FLinearColor(0.12f, 0.25f, 0.33f, 1.f), 1.5f };
			FSlateRoundedBoxBrush Taken{ FLinearColor(0.02f, 0.16f, 0.2f, 1.f), 10.f, FLinearColor(0.15f, 0.75f, 0.85f, 1.f), 2.f };
			FSlateRoundedBoxBrush Press{ FLinearColor(0.02f, 0.34f, 0.48f, 1.f), 12.f, FLinearColor(0.4f, 0.9f, 1.f, 1.f), 2.f };
			FSlateRoundedBoxBrush Red{ FLinearColor(0.52f, 0.018f, 0.018f, 1.f), 14.f, FLinearColor(1.f, 0.42f, 0.36f, 1.f), 2.5f };
		};
		static const FLook& Look() { static FLook* It = nullptr; if (!It) { It = new FLook; } return *It; }      // with new: for Live Coding
		static FVector2f TabAt(int32 i) { return FVector2f(At.X + 20.f, At.Y + 80.f + 92.f * i); }

		static FString Status(int32 Which)
		{
			const GameProtocol::FArenaState& A = Data().Now;
			if (Which != ArenaPage) { return TEXT("Coming soon"); }
			return A.Phase == Lobby ? TEXT("Starts in ") + Clock(Seconds()) : A.Joined && A.Phase == Over ? FString(TEXT("Finished")) : A.Joined ? FString(TEXT("You are in it")) : FString(TEXT("Open all day"));
		}

		/** One line of "what happens when": the time, what, and a few words more. */
		static void Step(const HudArt::FPen& Pen, int32 L, float Y, float Wide, const TCHAR* When, const TCHAR* What, const TCHAR* More, bool bNow)
		{
			Pen.Box(L, FVector2f(Left, Y), FVector2f(Wide, 68.f), bNow ? Look().Taken : Look().Card);
			Pen.Text(L + 1, FVector2f(Left + 16.f, Y + 34.f), 0.f, When, 14, Aqua);
			Pen.Text(L + 1, FVector2f(Left + 142.f, Y + 22.f), 0.f, What, 16, FLinearColor::White);
			Pen.Text(L + 1, FVector2f(Left + 142.f, Y + 48.f), 0.f, More, 12, Pale);
		}

		static void PaintArena(const HudArt::FPen& Pen, int32 L)
		{
			const GameProtocol::FArenaState& A = Data().Now;
			const float Top = PictureY + PictureSize.Y + 26.f;
			if (A.Joined && A.Phase == Over)
			{
				const FString Rows[][2] = { { TEXT("Kills of the group"), Amount(A.Kills) }, { TEXT("Your experience"), Amount(int64(A.Exp)) }, { TEXT("Levels gained"), FString::Printf(TEXT("+%d"), A.Levels) } };
				float Y = Top + 28.f;
				for (const FString (&Row)[2] : Rows)
				{
					Pen.Box(L, FVector2f(Left, Y), FVector2f(PageWide, 60.f), Look().Card);
					Pen.Text(L + 1, FVector2f(Left + 24.f, Y + 30.f), 0.f, Row[0], 16, Pale);
					Pen.Text(L + 1, FVector2f(Left + PageWide - 24.f, Y + 30.f), 1.f, Row[1], 21, FLinearColor::White);
					Y += 74.f;
				}
				Pen.Text(L, FVector2f(Left + PageWide / 2, Y + 26.f), 0.5f, FString::Printf(TEXT("Back to where you came from in %d s"), Seconds()), 16, Aqua);
				return;
			}
			Pen.Text(L, FVector2f(Left, Top), 0.f, TEXT("WHAT HAPPENS WHEN"), 13, Grey);
			const bool bFight = A.Joined && A.Phase == Waves;
			constexpr float Wide = 500.f;
			const float From = Top + 20.f;
			Step(Pen, L, From, Wide, TEXT("0:00"), TEXT("The lobby opens"), TEXT("Up to 3 heroes have 1:30 to join."), A.Phase == Lobby);
			Step(Pen, L, From + 74.f, Wide, TEXT("Wave 1 - 2"), TEXT("Monsters of your level"), TEXT("Ten waves, one minute each, ever stronger."), bFight && A.Wave < 3);
			Step(Pen, L, From + 148.f, Wide, TEXT("Wave 3 - 10"), TEXT("Elites join them"), TEXT("Killed? You are back at once and fight on."), bFight && A.Wave >= 3);
			Step(Pen, L, From + 222.f, Wide, TEXT("Minute 10"), TEXT("A boss for every hero"), TEXT("Two minutes to beat them."), A.Joined && A.Phase == Bosses);
			Step(Pen, L, From + 296.f, Wide, TEXT("The end"), TEXT("Your result"), TEXT("Then you are back where you were before."), false);

			static const TCHAR* const Names[] = { TEXT("Rifle"), TEXT("Mage"), TEXT("Warrior"), TEXT("Medic") };
			const uint8 Faces[] = { A.First, A.Second, A.Third };
			const float X = EnterAt.X;
			Pen.Text(L, FVector2f(X, Top), 0.f, TEXT("HEROES OF LEVEL ") + Levels(A.Tier), 13, Grey);
			for (int32 i = 0; i < 3; ++i)
			{
				const float Y = From + 74.f * i;
				const bool bIn = Faces[i] < 4;
				Pen.Box(L, FVector2f(X, Y), FVector2f(ButtonSize.X, 68.f), bIn ? Look().Taken : Look().Card);
				Pen.Text(L + 1, FVector2f(X + 18.f, Y + 34.f), 0.f, bIn ? Names[Faces[i]] : TEXT("Free"), 16, bIn ? FLinearColor::White : Grey);
				Pen.Text(L + 1, FVector2f(X + ButtonSize.X - 18.f, Y + 34.f), 1.f, FString::Printf(TEXT("%d %s: EXP x%d, shared"), i + 1, i ? TEXT("heroes") : TEXT("hero"), 15 + i), 12, A.Players == i + 1 ? Aqua : Grey);
			}
			const FString State = A.Phase == Lobby ? TEXT("Starts in ") + Clock(Seconds()) : A.Joined ? FString::Printf(TEXT("Running, %s left"), *Clock(Seconds())) : FString(TEXT("Nobody is waiting: you open it"));
			Pen.Text(L, FVector2f(X + ButtonSize.X / 2, EnterAt.Y - 30.f), 0.5f, State, 14, Aqua);
			Pen.Box(L, EnterAt, ButtonSize, Look().Press);
			Pen.Text(L + 1, EnterAt + ButtonSize / 2.f, 0.5f, A.Joined ? (A.Phase == Lobby ? TEXT("LEAVE THE LOBBY") : TEXT("LEAVE THE ARENA")) : A.Phase == Lobby ? TEXT("JOIN") : TEXT("ENTER"), 19, FLinearColor::White);
		}

		static void PaintTower(const HudArt::FPen& Pen, int32 L)
		{
			const float Top = PictureY + PictureSize.Y + 26.f;
			Pen.Text(L, FVector2f(Left, Top), 0.f, TEXT("THE PLAN"), 13, Grey);
			Step(Pen, L, Top + 20.f, PageWide, TEXT("The idea"), TEXT("A city is attacked: hold its gate together"), TEXT("Waves of monsters come along the roads. Heroes hold the roads."), false);
			Step(Pen, L, Top + 94.f, PageWide, TEXT("The end"), TEXT("The city stands, or the gate falls"), TEXT("Rules, times and rewards are not decided yet."), false);
			Pen.Text(L, FVector2f(Left + PageWide / 2, Top + 214.f), 0.5f, TEXT("This event is not open yet"), 16, Pale);
		}

		static inline const FVector2f At{ 82.f, 40.f }, Size{ 1180.f, 676.f }, TabSize{ 226.f, 80.f };
		static constexpr float Left = 352.f, PictureY = 62.f, PageWide = 886.f;
		static inline const FVector2f PictureSize{ 780.f, 210.f }, CloseAt{ 1148.f, 62.f }, CloseSize{ 90.f, 64.f }, EnterAt{ 872.f, 620.f }, ButtonSize{ 366.f, 62.f };
	};
}

void ArenaMenu::Start(TFunction<void(uint8)> Ask) { ArenaMenuPrivate::Data().Ask = MoveTemp(Ask); }

FString ArenaMenu::Told(const GameProtocol::FArenaState& State)
{
	using namespace ArenaMenuPrivate;
	FState& D = Data();
	const GameProtocol::FArenaState Before = D.Now;
	D.Now = State;
	D.Until = FPlatformTime::Seconds() + State.Seconds;
	const bool bNew = State.Phase != Before.Phase;
	if (State.Joined && bNew && State.Phase == Over) { Close(); Page() = ArenaPage; Toggle(); }      // the result
	else if (bNew && Before.Phase == Over) { Close(); }
	if (!State.Joined || (!bNew && State.Wave == Before.Wave)) { return FString(); }
	return State.Phase == Waves ? FString::Printf(TEXT("WAVE %d"), State.Wave) : State.Phase == Bosses && bNew ? FString(TEXT("THE BOSS IS HERE!")) : FString();
}

void ArenaMenu::Attach()
{
	using namespace ArenaMenuPrivate;
	FState& D = Data();
	Close();
	if (!GEngine || !GEngine->GameViewport) { return; }
	if (D.Strip && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Strip.ToSharedRef()); }
	D.On = GEngine->GameViewport;
	D.Strip = SNew(SArenaStrip);
	D.On->AddViewportWidgetContent(D.Strip.ToSharedRef(), 8);
}

void ArenaMenu::Stop()
{
	using namespace ArenaMenuPrivate;
	FState& D = Data();
	Close();
	if (D.Strip && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Strip.ToSharedRef()); }
	D.Strip.Reset();
	D.Now = GameProtocol::FArenaState();
	D.Ask = nullptr;
}

void ArenaMenu::Toggle()
{
	using namespace ArenaMenuPrivate;
	FState& D = Data();
	if (D.Screen) { Close(); return; }
	if (!GEngine || !GEngine->GameViewport) { return; }
	if (D.Ask && D.Now.Phase == 0) { D.Ask(0); }
	D.On = GEngine->GameViewport;
	D.Screen = SNew(SEventsWindow);
	D.On->AddViewportWidgetContent(D.Screen.ToSharedRef(), 31);
}

void ArenaMenu::Close()
{
	ArenaMenuPrivate::FState& D = ArenaMenuPrivate::Data();
	if (D.Screen && D.On.IsValid()) { D.On->RemoveViewportWidgetContent(D.Screen.ToSharedRef()); }
	D.Screen.Reset();
}

int32 ArenaMenu::LobbySeconds() { return ArenaMenuPrivate::Data().Now.Phase == ArenaMenuPrivate::Lobby ? ArenaMenuPrivate::Seconds() : 0; }

const FSlateBrush* ArenaMenu::Mark()
{
	static FSlateBrush* Brush = nullptr;
	if (!Brush)
	{
		UTexture2D* Picture = HudArt::Load(TEXT("/Game/UI/MapMarks/T_Mark_Arena.T_Mark_Arena"));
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
#include "Widgets/SOverlay.h"
#include "Widgets/SWindow.h"

/** Atlantis.ArenaShot <phase> <0 strip, 1 the arena page, 2 the tower page> <file.png>: a picture of the window and the strip without Play. */
static FAutoConsoleCommand ArenaShot(TEXT("Atlantis.ArenaShot"), TEXT("Saves a picture of the arena window: phase window file"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
{
	using namespace ArenaMenuPrivate;
	FState& D = Data();
	if (Args.Num() < 3 || D.Ask) { return; }      // never while playing
	const uint8 Phase = uint8(FCString::Atoi(*Args[0]));
	D.Now = GameProtocol::FArenaState();
	D.Now.Phase = Phase; D.Now.Tier = 5; D.Now.Joined = Phase > 1; D.Now.Wave = 7; D.Now.Waves = 10; D.Now.Times = 16; D.Now.Players = Phase ? 2 : 0;
	D.Now.First = Phase ? 1 : 255; D.Now.Second = Phase ? 3 : 255; D.Now.Third = 255; D.Now.Kills = 1240; D.Now.Bosses = 2; D.Now.Levels = 12; D.Now.Exp = 48250000000ull;
	D.Until = FPlatformTime::Seconds() + 74;
	const int32 Which = FCString::Atoi(*Args[1]);
	const bool bWindow = Which > 0;
	Page() = Which == 2 ? TowerPage : ArenaPage;
	const TSharedRef<SOverlay> Both = SNew(SOverlay);
	if (bWindow) { Both->AddSlot() [ SNew(SEventsWindow) ]; } else { Both->AddSlot() [ SNew(SArenaStrip) ]; }
	const TSharedRef<SWindow> Window = SNew(SWindow).ClientSize(FVector2D(1344, 756)).AutoCenter(EAutoCenter::PrimaryWorkArea)
		.ActivationPolicy(EWindowActivationPolicy::Never).CreateTitleBar(false).SizingRule(ESizingRule::FixedSize) [ Both ];
	FSlateApplication::Get().AddWindow(Window);
	FSlateApplication::Get().ForceRedrawWindow(Window);
	TArray<FColor> Pixels;
	FIntVector Size;
	if (FSlateApplication::Get().TakeScreenshot(Window, Pixels, Size))
	{
		for (FColor& Pixel : Pixels) { Pixel.A = 255; }
		TArray64<uint8> Png;
		FImageUtils::PNGCompressImageArray(Size.X, Size.Y, TArrayView64<const FColor>(Pixels.GetData(), Pixels.Num()), Png);
		FFileHelper::SaveArrayToFile(Png, *Args[2]);
	}
	Window->RequestDestroyWindow();
	Page() = ArenaPage;
	D.Now = GameProtocol::FArenaState();
}));
#endif
