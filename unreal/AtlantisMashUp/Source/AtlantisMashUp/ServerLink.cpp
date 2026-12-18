#include "ServerLink.h"

#include "GameProtocol.h"

#include "Brushes/SlateRoundedBoxBrush.h"
#include "Common/UdpSocketBuilder.h"
#include "Components/CapsuleComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HttpModule.h"
#include "Kismet/GameplayStatics.h"
#include "OtherHeroes.h"
#include "IWebSocket.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Misc/ConfigCacheIni.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SocketSubsystem.h"
#include "Sockets.h"
#include "Styling/CoreStyle.h"
#include "UObject/UnrealType.h"
#include "WebSocketsModule.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Input/SCheckBox.h"
#include "Widgets/Input/SEditableTextBox.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Images/SImage.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/Text/STextBlock.h"

namespace
{
	const TCHAR* ConfigSection = TEXT("AtlantisDebugLogin");
	const TCHAR* LoginUrl = TEXT("http://127.0.0.1:8095/game/api/login");
	const TCHAR* TcpUrl = TEXT("ws://127.0.0.1:8095/game/ws");
	const TCHAR* TopMap = TEXT("Lvl_TopDown");                    // where the game starts and logout returns to
	const TCHAR* TopMapPath = TEXT("/Game/TopDown/Lvl_TopDown");
	constexpr int32 TileOffset = 128; // server tile = client tile + 128
	constexpr double UdpPatience = 2.0;
	constexpr double LostAfter = 5.0;

	/** Level of each map id in the database (1 LandCity, 2 UnderwaterCity, 3 Dungeon). */
	const TCHAR* MapNames[] = { TEXT("LandCity"), TEXT("UnderwaterCity"), TEXT("Dungeon") };
	const FLinearColor OnlineGreen(0.1f, 0.85f, 0.25f);
	const FLinearColor OfflineGrey(0.25f, 0.25f, 0.28f);

	FString MapName(int32 Id)
	{
		return Id >= 1 && Id <= UE_ARRAY_COUNT(MapNames) ? MapNames[Id - 1] : TEXT("?");
	}

	const FSlateBrush* Circle()
	{
		static const FSlateRoundedBoxBrush Brush(FLinearColor::White, 6.f, FVector2f(12.f, 12.f));
		return &Brush;
	}
}

bool UServerLink::ShouldCreateSubsystem(UObject* Outer) const
{
#if UE_BUILD_SHIPPING
	return false;
#else
	return Super::ShouldCreateSubsystem(Outer);
#endif
}

void UServerLink::Deinitialize()
{
	Disconnect(TEXT("Not connected"));
	if (Panel && GEngine && GEngine->GameViewport)
	{
		GEngine->GameViewport->RemoveViewportWidgetContent(Panel.ToSharedRef());
	}
	Panel.Reset();
	Super::Deinitialize();
}

void UServerLink::KeepPanelOnScreen()
{
	// Loading a level clears the screen, so the panel is put back once per level.
	UWorld* Current = World();
	if (!Current || Current == PanelWorld.Get() || !GEngine || !GEngine->GameViewport)
	{
		return;
	}
	if (!Panel)
	{
		BuildPanel();
	}
	GEngine->GameViewport->RemoveViewportWidgetContent(Panel.ToSharedRef());
	GEngine->GameViewport->AddViewportWidgetContent(Panel.ToSharedRef(), 10);
	PanelWorld = Current;
}

void UServerLink::BuildPanel()
{
	FString Username, Password;
	GConfig->GetString(ConfigSection, TEXT("Username"), Username, GGameUserSettingsIni);
	GConfig->GetString(ConfigSection, TEXT("Password"), Password, GGameUserSettingsIni);

	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 10);

	SAssignNew(Panel, SBox)
	.HAlign(HAlign_Left)
	.VAlign(VAlign_Top)
	.Padding(FMargin(20.f, 200.f, 0.f, 0.f))
	[
		SNew(SBox).WidthOverride(230.f)
		[
			SNew(SBorder)
			.BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
			.BorderBackgroundColor(FLinearColor(0.02f, 0.03f, 0.04f, 0.85f))
			.Padding(8.f)
			[
				SNew(SVerticalBox)
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 4)
				[
					SNew(SHorizontalBox)
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 6, 0)
					[
						SNew(SImage).Image(Circle())
						.ColorAndOpacity_Lambda([Self]() { return FSlateColor(Self.IsValid() && Self->State == EState::Online ? OnlineGreen : OfflineGrey); })
					]
					+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
					[
						SNew(STextBlock).Font(Font).ColorAndOpacity(FLinearColor::White)
						.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->State == EState::Online ? TEXT("Online") : TEXT("Offline")); })
					]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
				[ SAssignNew(UsernameBox, SEditableTextBox).HintText(FText::FromString(TEXT("Username"))).Text(FText::FromString(Username)).Font(Font) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
				[ SAssignNew(PasswordBox, SEditableTextBox).HintText(FText::FromString(TEXT("Password"))).Text(FText::FromString(Password)).IsPassword(true).Font(Font) ]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 2)
				[
					SNew(SCheckBox)
					.OnCheckStateChanged_Lambda([Self](ECheckBoxState Box) { if (Self.IsValid()) { Self->bForceTcp = Box == ECheckBoxState::Checked; } })
					[ SNew(STextBlock).Text(FText::FromString(TEXT("Use TCP (skip UDP)"))).Font(Font).ColorAndOpacity(FLinearColor::White) ]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 4)
				[
					SNew(SButton)
					.IsFocusable(false)
					.HAlign(HAlign_Center)
					.OnClicked_Lambda([Self]()
					{
						if (Self.IsValid())
						{
							if (Self->State == EState::Offline) { Self->Login(0); }
							else { Self->Disconnect(TEXT("Disconnected")); }
						}
						return FReply::Handled();
					})
					[
						SNew(STextBlock).Font(Font)
						.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() && Self->State != EState::Offline ? TEXT("Disconnect") : TEXT("Connect")); })
					]
				]
				+ SVerticalBox::Slot().AutoHeight().Padding(0, 0, 0, 4)
				[
					SNew(SButton)
					.IsFocusable(false)
					.HAlign(HAlign_Center)
					.OnClicked_Lambda([Self]() { if (Self.IsValid()) { Self->Logout(); } return FReply::Handled(); })
					[ SNew(STextBlock).Font(Font).Text(FText::FromString(TEXT("Logout (forget account)"))) ]
				]
				+ SVerticalBox::Slot().AutoHeight()
				[ SAssignNew(HeroList, SVerticalBox) ]
				+ SVerticalBox::Slot().AutoHeight()
				[
					SNew(STextBlock).Font(Font).AutoWrapText(true).ColorAndOpacity(FLinearColor(0.6f, 0.9f, 1.f))
					.Text_Lambda([Self]() { return FText::FromString(Self.IsValid() ? Self->Status : FString()); })
				]
			]
		]
	];
	RebuildHeroList();
}

void UServerLink::RebuildHeroList()
{
	if (!HeroList)
	{
		return;
	}
	HeroList->ClearChildren();
	TWeakObjectPtr<UServerLink> Self(this);
	const FSlateFontInfo Font = FCoreStyle::GetDefaultFontStyle("Regular", 10);
	for (const FHeroEntry& Entry : Heroes)
	{
		const uint32 Id = Entry.Id;
		const FString Text = FString::Printf(TEXT("%s  -  %s, level %d\n%s"), *Entry.Name, *Entry.Class, Entry.Level, *MapName(Entry.MapId));
		HeroList->AddSlot().AutoHeight().Padding(0, 2)
		[
			SNew(SButton)
			.IsFocusable(false)
			.OnClicked_Lambda([Self, Id]() { if (Self.IsValid()) { Self->ChooseHero(Id); } return FReply::Handled(); })
			[
				SNew(SHorizontalBox)
				+ SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center).Padding(0, 0, 6, 0)
				[
					SNew(SImage).Image(Circle())
					.ColorAndOpacity_Lambda([Self, Id]() { return FSlateColor(Self.IsValid() && Self->State == EState::Online && Self->HeroId == Id ? OnlineGreen : OfflineGrey); })
				]
				+ SHorizontalBox::Slot().FillWidth(1.f)
				[ SNew(STextBlock).Font(Font).Text(FText::FromString(Text)) ]
			]
		];
	}
}

void UServerLink::ChooseHero(uint32 Id)
{
	const bool bPlaying = State == EState::Online || State == EState::TryingUdp || State == EState::TryingTcp;
	if (State == EState::LoggingIn || (bPlaying && HeroId == Id))
	{
		return;
	}
	if (State == EState::Online)
	{
		GameProtocol::FLeave Leave;
		Send(Leave.Write()); // the old character leaves before the next one enters
	}
	CloseTransports();
	OtherHeroes::Clear();
	PendingPlace.Reset();
	TravelTo.Reset();
	Login(Id); // every entry uses a fresh session key
}

void UServerLink::Login(uint32 Wanted)
{
	const FString Username = UsernameBox->GetText().ToString().TrimStartAndEnd();
	const FString Password = PasswordBox->GetText().ToString();
	// Kept in Saved/Config on this PC (plain text, never in git). Debug accounts only.
	GConfig->SetString(ConfigSection, TEXT("Username"), *Username, GGameUserSettingsIni);
	GConfig->SetString(ConfigSection, TEXT("Password"), *Password, GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);

	TSharedRef<FJsonObject> Json = MakeShared<FJsonObject>();
	Json->SetStringField(TEXT("username"), Username);
	Json->SetStringField(TEXT("password"), Password);
	FString Body;
	FJsonSerializer::Serialize(Json, TJsonWriterFactory<>::Create(&Body));

	State = EState::LoggingIn;
	SetStatus(TEXT("Logging in..."));
	const uint32 This = ++Attempt;
	TWeakObjectPtr<UServerLink> Self(this);
	TSharedRef<IHttpRequest> Request = FHttpModule::Get().CreateRequest();
	Request->SetURL(LoginUrl);
	Request->SetVerb(TEXT("POST"));
	Request->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
	Request->SetContentAsString(Body);
	Request->SetTimeout(10.f);
	Request->OnProcessRequestComplete().BindLambda([Self, This, Wanted](FHttpRequestPtr, FHttpResponsePtr Response, bool bOk)
	{
		if (Self.IsValid() && Self->Attempt == This)
		{
			Self->OnLogin(Response.IsValid() ? Response->GetContentAsString() : FString(), bOk && Response.IsValid() ? Response->GetResponseCode() : 0, Wanted);
		}
	});
	Request->ProcessRequest();
}

void UServerLink::OnLogin(const FString& Body, int32 Code, uint32 Wanted)
{
	if (Code != 200)
	{
		Disconnect(Code == 401 ? TEXT("Wrong username or password")
			: Code == 0 ? TEXT("Server does not answer. Run server/start-backend.bat")
			: *FString::Printf(TEXT("Login failed (%d)"), Code));
		return;
	}
	TSharedPtr<FJsonObject> Json;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Body), Json) || !Json)
	{
		Disconnect(TEXT("Unreadable login answer"));
		return;
	}
	SessionKey = FCString::Strtoui64(*Json->GetStringField(TEXT("sessionKey")), nullptr, 10);
	UdpPort = Json->GetIntegerField(TEXT("udpPort"));
	HeroId = 0;
	Heroes.Reset();
	for (const TSharedPtr<FJsonValue>& Value : Json->GetArrayField(TEXT("heroes")))
	{
		const TSharedPtr<FJsonObject> Data = Value->AsObject();
		FHeroEntry& Entry = Heroes.AddDefaulted_GetRef();
		Entry.Id = static_cast<uint32>(Data->GetIntegerField(TEXT("id")));
		Entry.Slot = Data->GetIntegerField(TEXT("slot"));
		Entry.Level = Data->GetIntegerField(TEXT("level"));
		Entry.MapId = Data->GetIntegerField(TEXT("mapId"));
		Entry.Name = Data->GetStringField(TEXT("name"));
		Entry.Class = Data->GetStringField(TEXT("heroClass")).ToLower();
		if (Entry.Id == Wanted)
		{
			HeroId = Entry.Id;
			HeroName = Entry.Name;
		}
	}
	RebuildHeroList();
	if (HeroId == 0 && bPickFirst && Heroes.Num())
	{
		HeroId = Heroes[0].Id;
		HeroName = Heroes[0].Name;
	}
	bPickFirst = false;
	if (HeroId == 0)
	{
		State = EState::Choosing;
		SetStatus(Heroes.Num() ? TEXT("Choose a character") : TEXT("No characters yet. Add one in the admin page"));
		return;
	}
	if (bForceTcp) { StartTcp(); }
	else { StartUdp(); }
}

void UServerLink::StartUdp()
{
	ISocketSubsystem* Sockets = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM);
	UdpServer = Sockets->CreateInternetAddr();
	bool bValid = false;
	UdpServer->SetIp(TEXT("127.0.0.1"), bValid);
	UdpServer->SetPort(UdpPort);
	Udp = FUdpSocketBuilder(TEXT("AtlantisUdp")).AsNonBlocking().Build();
	if (!Udp)
	{
		StartTcp();
		return;
	}
	State = EState::TryingUdp;
	StateSince = FPlatformTime::Seconds();
	SetStatus(TEXT("Connecting over UDP..."));
	SendEnter();
}

void UServerLink::StartTcp()
{
	CloseTransports();
	State = EState::TryingTcp;
	StateSince = FPlatformTime::Seconds();
	SetStatus(TEXT("Connecting over TCP..."));

	FModuleManager::LoadModuleChecked<FWebSocketsModule>(TEXT("WebSockets"));
	Tcp = FWebSocketsModule::Get().CreateWebSocket(TcpUrl);
	const uint32 This = Attempt;
	TWeakObjectPtr<UServerLink> Self(this);
	Tcp->OnConnected().AddLambda([Self, This]() { if (Self.IsValid() && Self->Attempt == This) { Self->SendEnter(); } });
	Tcp->OnConnectionError().AddLambda([Self, This](const FString&)
	{
		if (Self.IsValid() && Self->Attempt == This) { Self->Disconnect(TEXT("Could not connect over UDP or TCP")); }
	});
	Tcp->OnRawMessage().AddLambda([Self, This](const void* Data, SIZE_T Size, SIZE_T BytesRemaining)
	{
		if (!Self.IsValid() || Self->Attempt != This) { return; }
		Self->TcpBuffer.Append(static_cast<const uint8*>(Data), static_cast<int32>(Size));
		if (BytesRemaining == 0)
		{
			const TArray<uint8> Message = MoveTemp(Self->TcpBuffer);
			Self->TcpBuffer.Reset();
			Self->Receive(Message.GetData(), Message.Num());
		}
	});
	Tcp->Connect();
}

void UServerLink::CloseTransports()
{
	if (Udp)
	{
		Udp->Close();
		ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->DestroySocket(Udp);
		Udp = nullptr;
	}
	if (Tcp)
	{
		Tcp->OnConnected().Clear();
		Tcp->OnConnectionError().Clear();
		Tcp->OnRawMessage().Clear();
		Tcp->Close();
		Tcp.Reset();
	}
	TcpBuffer.Reset();
}

void UServerLink::Disconnect(const FString& Why)
{
	if (State == EState::Online)
	{
		GameProtocol::FLeave Leave;
		Send(Leave.Write());
	}
	++Attempt;
	bPickFirst = false;
	CloseTransports();
	OtherHeroes::Clear();
	State = EState::Offline;
	PendingPlace.Reset();
	TravelTo.Reset();
	Heroes.Reset();
	RebuildHeroList();
	SetStatus(Why);
}

void UServerLink::AutoLogin()
{
	bAutoTried = true;
	// Only with an account saved by an earlier Connect. With the server down the status says so and the
	// game stays on the map it started on.
	if (!UsernameBox || !PasswordBox || UsernameBox->GetText().IsEmpty() || PasswordBox->GetText().IsEmpty())
	{
		return;
	}
	bPickFirst = true;
	Login(0);
}

void UServerLink::Logout()
{
	Disconnect(TEXT("Logged out"));
	bAutoTried = true;
	GConfig->RemoveKey(ConfigSection, TEXT("Username"), GGameUserSettingsIni);
	GConfig->RemoveKey(ConfigSection, TEXT("Password"), GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
	if (UsernameBox) { UsernameBox->SetText(FText::GetEmpty()); }
	if (PasswordBox) { PasswordBox->SetText(FText::GetEmpty()); }
	if (World() && LevelName() != TopMap)
	{
		UGameplayStatics::OpenLevel(World(), FName(TopMapPath));
	}
}

void UServerLink::SendEnter()
{
	GameProtocol::FEnter Enter;
	Enter.Version = GameProtocol::Version;
	Enter.SessionKey = SessionKey;
	Enter.HeroId = HeroId;
	LastEnter = FPlatformTime::Seconds();
	Send(Enter.Write());
}

void UServerLink::Send(const TArray<uint8>& Message)
{
	if (Udp)
	{
		TArray<uint8> Packet;
		GameProtocol::Put<uint64>(Packet, SessionKey);
		Packet.Append(Message);
		int32 Sent = 0;
		Udp->SendTo(Packet.GetData(), Packet.Num(), Sent, *UdpServer);
	}
	else if (Tcp && Tcp->IsConnected())
	{
		Tcp->Send(Message.GetData(), Message.Num(), true);
	}
}

void UServerLink::Receive(const uint8* Data, int32 Length)
{
	if (Length < 1 || State == EState::Offline)
	{
		return;
	}
	const double Now = FPlatformTime::Seconds();
	GameProtocol::FWelcome Welcome;
	GameProtocol::FState Server;
	GameProtocol::FRejected Rejected;
	GameProtocol::FActor Actor;
	if (Welcome.Read(Data, Length))
	{
		OtherHeroes::Remove(Welcome.HeroId); // it is the player now
		LastHeard = Now;
		State = EState::Online;
		HeroClass = Welcome.HeroClass;
		const FIntPoint Tile(Welcome.X - TileOffset, Welcome.Y - TileOffset);
		PendingPlace = Tile;
		SentGoal = Tile;
		bMoveUnacked = false;
		SetStatus(FString::Printf(TEXT("%s in %s, over %s"), *HeroName, *MapName(Welcome.MapId), Udp ? TEXT("UDP") : TEXT("TCP")));
		const FString Level = TEXT("L_") + MapName(Welcome.MapId);
		if (TravelTo.IsEmpty() && LevelName() != Level)
		{
			TravelTo = Level;
			UGameplayStatics::OpenLevel(World(), FName(*Level));
		}
	}
	else if (Server.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		if (bMoveUnacked && Server.AckSeq == Seq) { bMoveUnacked = false; }

		int32 X = 0, Y = 0;
		if (!PendingPlace && !bMoveUnacked && ReadTile(TEXT("TileX"), X) && ReadTile(TEXT("TileY"), Y))
		{
			const FIntPoint Truth(Server.X - TileOffset, Server.Y - TileOffset);
			const int32 Off = FMath::Max(FMath::Abs(Truth.X - X), FMath::Abs(Truth.Y - Y));
			const bool bServerStopped = Server.X == Server.GoalX && Server.Y == Server.GoalY;
			if (Off > 4 || (Off > 1 && bServerStopped && !IsStepping() && Now - IdleSince > 0.5))
			{
				UE_LOG(LogTemp, Warning, TEXT("ServerLink: put back from %d,%d to %d,%d (server goal %d,%d, off %d)"),
					X, Y, Truth.X, Truth.Y, Server.GoalX - TileOffset, Server.GoalY - TileOffset, Off);
				PendingPlace = Truth; // the server is right
				// Forget the old order, so once placed the hero tells the server to stop there too.
				// Without this the server walks on and pulls the hero after it again and again.
				SentGoal = FIntPoint(MAX_int32, MAX_int32);
			}
		}
	}
	else if (Actor.Read(Data, Length) && State == EState::Online)
	{
		LastHeard = Now;
		// Not while the hero's level is still loading: they would be put into the old one.
		APawn* Own = Hero();
		if (Own && TravelTo.IsEmpty() && !PendingPlace && Actor.HeroId != HeroId)
		{
			OtherHeroes::Seen(*Own, Actor.HeroId, Actor.Seq, Actor.HeroClass,
				FIntPoint(Actor.X - TileOffset, Actor.Y - TileOffset),
				FIntPoint(Actor.GoalX - TileOffset, Actor.GoalY - TileOffset));
		}
	}
	else if (Rejected.Read(Data, Length))
	{
		Disconnect(Rejected.Reason == GameProtocol::WrongVersion ? TEXT("Please update: message version differs")
			: Rejected.Reason == GameProtocol::LoggedInElsewhere ? TEXT("This account logged in somewhere else")
			: Rejected.Reason == GameProtocol::RemovedByAdmin ? TEXT("Removed by the admin")
			: TEXT("The server refused the session. Connect again"));
	}
}

void UServerLink::Tick(float DeltaTime)
{
	const double Now = FPlatformTime::Seconds();
	KeepPanelOnScreen();
	if (!bAutoTried && Panel && PanelWorld.IsValid() && State == EState::Offline)
	{
		AutoLogin();
	}
	OtherHeroes::Tick();
	if (!TravelTo.IsEmpty())
	{
		LastHeard = Now; // loading a level can stall the game; that is not a lost connection
		const APawn* Pawn = Hero();
		if (LevelName() == TravelTo && Pawn && Pawn->HasActorBegunPlay())
		{
			TravelTo.Reset();
			IdleSince = Now;
		}
	}

	if (Udp)
	{
		uint8 Buffer[128];
		int32 Read = 0;
		TSharedRef<FInternetAddr> From = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->CreateInternetAddr();
		// Receive() may close the socket (rejected), so it is checked every round.
		while (Udp && Udp->RecvFrom(Buffer, sizeof(Buffer), Read, *From) && Read > 0)
		{
			Receive(Buffer, Read);
		}
	}

	switch (State)
	{
	case EState::TryingUdp:
		if (Now - StateSince > UdpPatience) { StartTcp(); }
		else if (Now - LastEnter > 0.5) { SendEnter(); }
		break;
	case EState::TryingTcp:
		if (Now - StateSince > 6.0) { Disconnect(TEXT("Could not connect over UDP or TCP")); }
		break;
	case EState::Online:
		if (Now - LastHeard > LostAfter)
		{
			// Same session: the server keeps the hero for a while.
			if (Udp) { StartTcp(); }
			else { Disconnect(TEXT("Connection lost")); }
			break;
		}
		if (Now - LastPing > 1.0)
		{
			LastPing = Now;
			GameProtocol::FPing Ping;
			Send(Ping.Write());
		}
		if (Udp && bMoveUnacked && Now - LastMoveSent > 0.2)
		{
			LastMoveSent = Now;
			Send(LastMove);
		}
		if (TravelTo.IsEmpty()) { Follow(Now); }
		break;
	default:
		break;
	}
}

void UServerLink::Follow(double Now)
{
	int32 X, Y, GoalX, GoalY;
	if (!ReadTile(TEXT("TileX"), X) || !ReadTile(TEXT("TileY"), Y) || !ReadTile(TEXT("GoalX"), GoalX) || !ReadTile(TEXT("GoalY"), GoalY))
	{
		SetStatus(TEXT("Online, but the hero has no TileX/GoalX variables"));
		return;
	}
	// The map has tiles -128..127 (server 0..255). A hero outside it cannot be described to the server: it is
	// put on the nearest tile inside, once it stands still. (The server's tile is the truth, never the client's.)
	const FIntPoint Inside(FMath::Clamp(X, -TileOffset, 255 - TileOffset), FMath::Clamp(Y, -TileOffset, 255 - TileOffset));
	if (!PendingPlace && FIntPoint(X, Y) != Inside)
	{
		UE_LOG(LogTemp, Warning, TEXT("ServerLink: hero at %d,%d is outside the map, put on %d,%d"), X, Y, Inside.X, Inside.Y);
		PendingPlace = Inside;
		SentGoal = FIntPoint(MAX_int32, MAX_int32);
	}

	// A goal outside would be squeezed to the edge on the wire, so the two sides would disagree about
	// where the hero is going. Never aim past the edge.
	const int32 ClampedX = FMath::Clamp(GoalX, -TileOffset, 255 - TileOffset);
	const int32 ClampedY = FMath::Clamp(GoalY, -TileOffset, 255 - TileOffset);
	if (ClampedX != GoalX || ClampedY != GoalY)
	{
		GoalX = ClampedX;
		GoalY = ClampedY;
		WriteTile(TEXT("GoalX"), GoalX);
		WriteTile(TEXT("GoalY"), GoalY);
	}

	const bool bStepping = IsStepping();
	if (bStepping) { IdleSince = Now; }

	if (PendingPlace)
	{
		// Never in the middle of a step: ask the hero to stop at the next tile first.
		if (bStepping)
		{
			// Stop at the tile it is walking TO. TileX/TileY is the tile it is leaving: ordering that one
			// sends the hero back at the end of the step, and again and again (the "move loop").
			int32 NextX = X, NextY = Y;
			ReadTile(TEXT("NextX"), NextX);
			ReadTile(TEXT("NextY"), NextY);
			WriteTile(TEXT("GoalX"), NextX);
			WriteTile(TEXT("GoalY"), NextY);
		}
		else
		{
			const TCHAR* Classes[] = { TEXT("SetHeroRifle"), TEXT("SetHeroMage"), TEXT("SetHeroWarrior"), TEXT("SetHeroMedic") };
			APawn* Pawn = Hero();
			UFunction* Event = Pawn && HeroClass < UE_ARRAY_COUNT(Classes) ? Pawn->FindFunction(FName(Classes[HeroClass])) : nullptr;
			if (Event && Event->NumParms == 0) { Pawn->ProcessEvent(Event, nullptr); }
			PlaceHero(PendingPlace->X, PendingPlace->Y);
			PendingPlace.Reset();
		}
		return;
	}

	// At most 10 orders a second, whatever the hero's state does: a flickering goal must never flood the server.
	if (Now - LastMoveSent < 0.1)
	{
		return;
	}
	if (FIntPoint(GoalX, GoalY) != SentGoal)
	{
		SendMove(X, Y, GoalX, GoalY); // a new order
	}
	else if (!bStepping && Now - IdleSince > 0.3 && FIntPoint(X, Y) != SentGoal)
	{
		SendMove(X, Y, X, Y); // stopped short, for example at a wall
	}
}

void UServerLink::SendMove(int32 FromX, int32 FromY, int32 GoalX, int32 GoalY)
{
	auto Wire = [](int32 Tile) { return static_cast<uint8>(FMath::Clamp(Tile + TileOffset, 0, 255)); };
	GameProtocol::FMove Move;
	Move.Seq = ++Seq;
	Move.FromX = Wire(FromX);
	Move.FromY = Wire(FromY);
	Move.GoalX = Wire(GoalX);
	Move.GoalY = Wire(GoalY);
	UE_LOG(LogTemp, Log, TEXT("ServerLink: move %d,%d -> %d,%d"), FromX, FromY, GoalX, GoalY);
	LastMove = Move.Write();
	LastMoveSent = FPlatformTime::Seconds();
	bMoveUnacked = true;
	SentGoal = FIntPoint(GoalX, GoalY);
	Send(LastMove);
}

void UServerLink::PlaceHero(int32 TileX, int32 TileY)
{
	APawn* Pawn = Hero();
	if (!Pawn) { return; }
	WriteTile(TEXT("TileX"), TileX);
	WriteTile(TEXT("TileY"), TileY);
	WriteTile(TEXT("GoalX"), TileX);
	WriteTile(TEXT("GoalY"), TileY);

	// Height is never sent: each side reads it from its own ground.
	FVector Location(TileX * 100.0, TileY * 100.0, Pawn->GetActorLocation().Z);
	const ACharacter* Character = Cast<ACharacter>(Pawn);
	const float HalfHeight = Character ? Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() : 0.f;
	FHitResult Hit;
	FCollisionQueryParams Params;
	Params.AddIgnoredActor(Pawn);
	if (World()->LineTraceSingleByChannel(Hit, Location + FVector(0, 0, 3000), Location - FVector(0, 0, 3000), ECC_Visibility, Params))
	{
		Location.Z = Hit.ImpactPoint.Z + HalfHeight;
	}
	Pawn->SetActorLocation(Location, false, nullptr, ETeleportType::TeleportPhysics);
}

UWorld* UServerLink::World() const
{
	return GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
}

FString UServerLink::LevelName() const
{
	return World() ? UGameplayStatics::GetCurrentLevelName(World(), true) : FString();
}

APawn* UServerLink::Hero() const
{
	const APlayerController* Controller = World() ? World()->GetFirstPlayerController() : nullptr;
	return Controller ? Controller->GetPawn() : nullptr;
}

bool UServerLink::ReadTile(const TCHAR* Name, int32& Out) const
{
	const APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (!Property) { return false; }
	const void* Address = Property->ContainerPtrToValuePtr<void>(Pawn);
	Out = Property->IsInteger() ? static_cast<int32>(Property->GetSignedIntPropertyValue(Address))
		: FMath::RoundToInt32(Property->GetFloatingPointPropertyValue(Address));
	return true;
}

void UServerLink::WriteTile(const TCHAR* Name, int32 Value) const
{
	APawn* Pawn = Hero();
	const FNumericProperty* Property = Pawn ? FindFProperty<FNumericProperty>(Pawn->GetClass(), Name) : nullptr;
	if (!Property) { return; }
	void* Address = Property->ContainerPtrToValuePtr<void>(Pawn);
	if (Property->IsInteger()) { Property->SetIntPropertyValue(Address, static_cast<int64>(Value)); }
	else { Property->SetFloatingPointPropertyValue(Address, static_cast<double>(Value)); }
}

bool UServerLink::IsStepping() const
{
	const APawn* Pawn = Hero();
	const FBoolProperty* Property = Pawn ? FindFProperty<FBoolProperty>(Pawn->GetClass(), TEXT("bStepping")) : nullptr;
	return Property && Property->GetPropertyValue_InContainer(Pawn);
}
