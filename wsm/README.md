# WSM: Windows Server Manager

A tray program that runs next to the server, outside Docker. It is controlled from the admin page's **Network** tab.

- **Gateway.** "Expose to my network" opens TCP 8095 and UDP 8096 on this PC's home-network address. It forwards only the game's login, item list, pictures and game traffic to the server on 127.0.0.1. The admin API is never forwarded. A device must be allowed once; the gateway is closed at start and closes by itself after the chosen time.
- **Phones.** Pair and connect over Wi-Fi ADB, install an `.apk` from `package/out`, start the game, and "Play through ADB" (`adb reverse`), which needs no open port: the game keeps the address 127.0.0.1 and uses the TCP fallback.
- **Server.** Start and stop the Docker containers.

## Build (needs the .NET 8 SDK)

```powershell
dotnet publish wsm/Wsm.csproj -c Release -r win-x64 --self-contained false -p:PublishSingleFile=true -o wsm/out
```

Run `wsm/out/WSM.exe` (`server/admin-ui/start.sh` starts it too). It listens on 127.0.0.1:8097 (control, admin page only) and 127.0.0.1:18095 (for `adb reverse`). Allowed devices are kept in `wsm/out/wsm.json`; the Android package name (`Package`, default `com.atlantismashup.game`) can be changed there.

The first time you expose, Windows Firewall asks about WSM: allow **private** networks only.

Without the admin page: `server/start-expose.bat` (optional argument: minutes) and `server/stop-expose.bat`.

## In the game

For the Wi-Fi gateway, type this PC's address in the debug menu, Login tab, "Server address". Leave it empty to use this device (PC play and ADB play).

## Not covered yet

The UDP game traffic is not encrypted, and it carries the session key. Tick "Use TCP (skip UDP)" to have everything encrypted, or use a home network only.

## HTTPS

WSM makes a certificate authority for this PC (`wsm/certs/ca.key`, encrypted for your Windows user, never in git) and signs a new gateway certificate each time you expose. It writes `unreal/AtlantisMashUp/Content/Certificates/cacert.pem` (the engine's authorities plus yours), which the game trusts and packaging ships. After it is first written, restart the editor and rebuild packaged games. The game uses HTTPS and WSS for any server address other than this device.

For a public release, delete that `cacert.pem` and use a domain with a public certificate.
