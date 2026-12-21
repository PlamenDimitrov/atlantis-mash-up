# Login, server access and Android

How a player gets from the start screen into the world, how a device reaches the server, and what is not secured yet. Written 2026-12-20. Network protocol rules are in `architecture/server/communication/`; this file does not replace them.

## Parts

| Part | Where | Job |
|---|---|---|
| Server | `server/backend` (Docker) | Checks passwords, hands out session keys, runs the game. Listens on 127.0.0.1 only: HTTP 8095, UDP 8096 |
| WSM | `wsm/` (C#, Windows tray) | LAN gateway with HTTPS, certificates, phones over ADB, server start/stop. See `wsm/README.md` |
| Admin Network tab | `server/admin-ui/src/app/network.page.ts` | Controls WSM through `127.0.0.1:8097` |
| Game | `Source/AtlantisMashUp`: `ServerLink.cpp`, `ClientMenu.cpp`, `ClientEndpoint.h`, `ServerPicker.h` | Login forms, server address, transports |

## Login flow

1. The game sends `POST /game/api/login` with account and password.
2. The server checks the BCrypt hash (cost 12; an unknown name is checked too, so timing does not reveal it) and answers with a **session key**, the UDP port, the protocol version and the hero list.
3. The game stops if the protocol version differs.
4. The player picks a hero. The game sends `Enter(version, sessionKey, heroId)` over UDP.
5. If UDP does not answer (or "Use TCP" is ticked), it does the same over the WebSocket `/game/ws`.

### Two ways to log in

- **Developer login** (debug menu, Login tab): logs straight in with the last saved account and first hero, so testing needs no clicks.
- **Client login** (button in the same tab): a full login screen, then hero selection, then the world. Settings (gear next to the inventory) has Logout, which returns here. Only this button opens it.

## Which server the game talks to

Both forms have a dropdown and a text box (`ServerPicker.h`). The choice is saved in `GameUserSettings.ini`, `[AtlantisServer] Host`.

- Listed addresses: `[AtlantisServer] +Servers=` in `Config/DefaultGame.ini`. "This device (127.0.0.1)" is always offered.
- Default when nothing is saved: a phone takes the first listed address, a PC takes 127.0.0.1.
- `-AtlantisHost=` on the command line wins over both.
- 127.0.0.1 and localhost use `http`/`ws`. **Every other address uses `https`/`wss`.**
- UDP needs an IP address; a host name goes over TCP.

If the PC gets another LAN address, change `+Servers=` and rebuild, or type it on the phone.

## Ways for a phone to reach the server

| | Wi-Fi gateway | Play through ADB |
|---|---|---|
| Set up | Network tab, Start exposing; allow the phone once | Network tab, Play through ADB (cable or wireless debugging) |
| Server address on the phone | The PC's LAN address | 127.0.0.1 ("This device") |
| Ports open on the PC | 8095 TCP, 8096 UDP on the LAN address | None |
| Transport | HTTPS login, UDP game | TCP only (adb carries no UDP) |

`adb reverse` is lost when the phone is unplugged; turn it on again.

### Gateway rules

- Closed at start, closes by itself after the chosen time.
- A device is refused until allowed. Allowed addresses are kept in `wsm/out/wsm.json`.
- Forwards only `/game/api/login`, `/game/api/items`, item thumbnails and `/game/ws`, plus game UDP. **The admin API is never forwarded.**
- At most 10 login tries a minute for each device.
- The control API listens on 127.0.0.1 only and accepts browser requests only from the admin page.

## HTTPS and certificates

- WSM makes one certificate authority for this PC: `wsm/certs/ca.key`, encrypted for the Windows user. Never in git, never in the game.
- Each time the gateway opens it signs a new server certificate for the LAN address (30 days).
- The game trusts the authority through `Content/Certificates/cacert.pem` (the engine's public authorities plus ours), written by WSM and not in git.
- `Config/DefaultEngine.ini` must say `n.VerifyPeer=True`, or packaging leaves that file out.
- The editor reads it at startup; packaged games need a rebuild after it changes.

## Android build

Needs: Unreal's Android target platform (Epic launcher, engine Options), NDK 27.2.12479018, platform 36, build-tools 36.0.0, CMake 3.22.1, JDK 21. Android Studio is not installed.

```powershell
.\package\build.ps1 -Platform Android
```

Close the editor first. Output: `package/out/Android_ASTC/AtlantisMashUp-arm64.apk`. Package name `com.atlantismashup.game` (cannot change once in a store). Install from the Network tab or with `adb install -r`.

Xiaomi devices refuse PC installs until **Developer options > Install via USB** is on.

## Problems we met

| Symptom | Cause | Fix |
|---|---|---|
| "Failed to open descriptor file ... .uproject" on the phone | APK had no game data | `-package` in `build.ps1` |
| Phone tried 127.0.0.1 and got no answer | The client login screen had no address box | Added it |
| `unable to get local issuer certificate` on the phone | Trust list not packaged | `n.VerifyPeer=True` |
| `INSTALL_FAILED_USER_RESTRICTED` | Xiaomi install restriction | Developer option above |
| Click on a hero did nothing | A separate Enter button went unnoticed | One click enters the world |

## Not secured yet

Do not open the server to the internet in this state.

1. **Admin page and API have no login.** Anything that reaches 127.0.0.1:8095 on this PC can change accounts, heroes and items.
2. **UDP game traffic is not encrypted**, and `Enter` carries the session key. "Use TCP" keeps everything inside TLS.
3. **The developer login saves the password as plain text** in the device's settings file.
4. The certificate is this PC's own. A public release needs a domain with a public certificate, and `cacert.pem` removed.

Proposed order: admin login; HTTPS on a public server; encrypted UDP with a key issued at login; a renewable token instead of the saved password. Keycloak was considered and left for later (worth it for Google sign-in or several admins with different rights).

## Checked and not checked

- Checked: gateway refuses unknown devices, admin paths, plain HTTP and untrusting clients (loopback test); PC game over HTTPS through the gateway; Samsung Galaxy A16 running over ADB, and over Wi-Fi with HTTPS login and UDP game traffic.
- Not checked: auto-off, pairing from the Network tab, frame rate and touch controls, the Windows package since these changes.
