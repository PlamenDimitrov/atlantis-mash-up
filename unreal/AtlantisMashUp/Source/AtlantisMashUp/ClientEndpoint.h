#pragma once

#include "CoreMinimal.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"

namespace ClientEndpoint
{
	/** Addresses offered in the dropdown, from [AtlantisServer] in DefaultGame.ini. */
	inline TArray<FString> Servers()
	{
		TArray<FString> Servers;
		GConfig->GetArray(TEXT("AtlantisServer"), TEXT("Servers"), Servers, GGameIni);
		return Servers;
	}

	/** What the address box shows: the saved choice, or the default. A phone starts on the first listed PC. */
	inline FString Typed()
	{
		FString Saved;
		if (GConfig->GetString(TEXT("AtlantisServer"), TEXT("Host"), Saved, GGameUserSettingsIni))
		{
			return Saved;
		}
#if PLATFORM_ANDROID
		const TArray<FString> Known = Servers();
		if (Known.Num() > 0)
		{
			return Known[0];
		}
#endif
		return TEXT("127.0.0.1");
	}

	/** The server's address: -AtlantisHost=, else the login form's choice. */
	inline FString Host()
	{
		FString Host;
		if (!FParse::Value(FCommandLine::Get(), TEXT("AtlantisHost="), Host))
		{
			Host = Typed();
		}
		Host.TrimStartAndEndInline();
		for (const TCHAR Char : Host)
		{
			if (!FChar::IsAlnum(Char) && Char != TEXT('.') && Char != TEXT('-'))
			{
				return TEXT("127.0.0.1");
			}
		}
		return Host.IsEmpty() ? FString(TEXT("127.0.0.1")) : Host;
	}

	inline void SaveHost(const FString& Host)
	{
		GConfig->SetString(TEXT("AtlantisServer"), TEXT("Host"), *Host.TrimStartAndEnd(), GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}

	inline FString LocalUrl(const TCHAR* Scheme, const TCHAR* Path)
	{
		int32 Port = 8095;
		FParse::Value(FCommandLine::Get(), TEXT("AtlantisPort="), Port);
		// Anything that leaves this device goes over HTTPS or WSS; the server is trusted through Content/Certificates/cacert.pem.
		const FString Server = Host();
		const bool bThisDevice = Server == TEXT("127.0.0.1") || Server == TEXT("localhost");
		return FString::Printf(TEXT("%s%s://%s:%d%s"), Scheme, bThisDevice ? TEXT("") : TEXT("s"), *Server, FMath::Clamp(Port, 1, 65535), Path);
	}
}
