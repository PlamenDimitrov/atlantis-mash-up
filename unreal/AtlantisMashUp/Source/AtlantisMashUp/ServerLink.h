#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "ServerLink.generated.h"

class FSocket;
class FInternetAddr;
class IWebSocket;
class SWidget;
class SEditableTextBox;
class SVerticalBox;

/**
 * Debug connection to the game server on this PC: the login panel, UDP with TCP fallback, and
 * keeping the hero in step with the server. Not part of a shipping build.
 *
 * It belongs to the game instance, not to a level, so the connection stays open while the hero's
 * level is loaded.
 *
 * It does not move the hero itself. It watches the hero's tile and goal (BP_TopDownCharacter),
 * sends them when they change, and puts the hero back when the server disagrees.
 */
UCLASS()
class UServerLink : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual bool IsTickable() const override { return !IsTemplate(); }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UServerLink, STATGROUP_Tickables); }

private:
	enum class EState : uint8 { Offline, LoggingIn, Choosing, TryingUdp, TryingTcp, Online };

	struct FHeroEntry
	{
		uint32 Id = 0;
		int32 Slot = 0, Level = 1, MapId = 1;
		FString Name, Class;
	};

	void BuildPanel();
	void KeepPanelOnScreen();
	void RebuildHeroList();
	/** Wanted 0 only lists the characters; otherwise that character enters the world. */
	void Login(uint32 Wanted);
	void ChooseHero(uint32 Id);
	void Disconnect(const FString& Why);
	/** Forgets the saved account and goes back to the top map. */
	void Logout();
	/** Once per Play: logs in with the saved account and enters its first hero. */
	void AutoLogin();
	void OnLogin(const FString& Body, int32 Code, uint32 Wanted);
	void StartUdp();
	void StartTcp();
	void CloseTransports();
	void SendEnter();
	void Send(const TArray<uint8>& Message);
	void Receive(const uint8* Data, int32 Length);
	void SendMove(int32 FromX, int32 FromY, int32 GoalX, int32 GoalY);
	void Follow(double Now);
	void PlaceHero(int32 TileX, int32 TileY);
	void SetStatus(const FString& Text) { Status = Text; }

	UWorld* World() const;
	FString LevelName() const;
	APawn* Hero() const;
	bool ReadTile(const TCHAR* Name, int32& Out) const;
	void WriteTile(const TCHAR* Name, int32 Value) const;
	bool IsStepping() const;

	EState State = EState::Offline;
	FString Status = TEXT("Not connected");
	TSharedPtr<SWidget> Panel;
	TSharedPtr<SEditableTextBox> UsernameBox, PasswordBox;
	TSharedPtr<SVerticalBox> HeroList;
	TWeakObjectPtr<UWorld> PanelWorld;
	TArray<FHeroEntry> Heroes;
	/** Set while the hero's level is loading. */
	FString TravelTo;
	uint8 HeroClass = 0;
	bool bForceTcp = false;
	bool bAutoTried = false;
	/** The next login enters the account's first hero without asking. */
	bool bPickFirst = false;
	/** Raised on every connect and disconnect, so late answers from an old attempt are ignored. */
	uint32 Attempt = 0;

	uint64 SessionKey = 0;
	uint32 HeroId = 0;
	int32 UdpPort = 0;
	FString HeroName;

	FSocket* Udp = nullptr;
	TSharedPtr<FInternetAddr> UdpServer;
	TSharedPtr<IWebSocket> Tcp;
	TArray<uint8> TcpBuffer;

	double StateSince = 0, LastHeard = 0, LastEnter = 0, LastPing = 0, LastMoveSent = 0, IdleSince = 0;
	uint16 Seq = 0;
	bool bMoveUnacked = false;
	TArray<uint8> LastMove;
	FIntPoint SentGoal = FIntPoint::ZeroValue;
	TOptional<FIntPoint> PendingPlace;
};
