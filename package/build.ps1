# Packages the game into package\out: a Windows .exe (default) or, with -Platform Android, an .apk.
# Close the Unreal editor first. The server is not part of the package: start server\start-backend.bat to play.
param(
    [ValidateSet('Development', 'Shipping')] [string]$Config = 'Development',
    [string]$Engine = 'D:\Program Files\Unreal data\UE_5.9',
    [ValidateSet('Windows', 'Android')] [string]$Platform = 'Windows',
    [string]$Java = 'C:\Program Files\Java\jdk-21'
)
$ErrorActionPreference = 'Stop'

if (Get-Process UnrealEditor -ErrorAction SilentlyContinue) {
    Write-Host 'The Unreal editor is open. Save, close it and run this again.' -ForegroundColor Yellow
    exit 1
}

$root = Split-Path $PSScriptRoot -Parent
$project = Join-Path $root 'unreal\AtlantisMashUp\AtlantisMashUp.uproject'
$out = Join-Path $PSScriptRoot 'out'
# Named here: the command line does not take the map list on its own. Keep it in step with GameMaps.h.
$maps = '/Game/TopDown/Lvl_TopDown', '/Game/Maps/L_ClientMenu', '/Game/Maps/L_LandCity', '/Game/Maps/L_WaterCity1',
    '/Game/Maps/L_Dungeon', '/Game/Maps/L_WaterCity2'

if ($Platform -eq 'Android') {
    # For this build only; nothing is changed in Windows.
    $sdk = Join-Path $env:LOCALAPPDATA 'Android\Sdk'
    $ndk = Join-Path $sdk 'ndk\27.2.12479018'
    $env:ANDROID_HOME = $sdk
    $env:NDKROOT = $ndk
    $env:NDK_ROOT = $ndk
    $env:JAVA_HOME = $Java
    # -package puts the game's data into the .apk; without it the .apk holds only the program.
    $target = '-platform=Android', '-cookflavor=ASTC', '-package'
    $result = "$out\Android_ASTC"
} else {
    $target = , '-platform=Win64'
    $result = "$out\Windows\AtlantisMashUp.exe"
}

& (Join-Path $Engine 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun `
    "-project=$project" "-map=$($maps -join '+')" @target "-clientconfig=$Config" `
    -build -cook -stage -pak -archive "-archivedirectory=$out" -utf8output
if ($LASTEXITCODE -ne 0) {
    Write-Host "Packaging failed (exit $LASTEXITCODE). The log is above." -ForegroundColor Red
    exit $LASTEXITCODE
}
Write-Host "Done: $result" -ForegroundColor Green
