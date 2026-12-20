@echo off
rem Opens the WSM gateway to your home network. Optional argument: minutes before it closes (default 120).
set "MINUTES=%~1"
if "%MINUTES%"=="" set "MINUTES=120"
if not exist "%~dp0..\wsm\out\WSM.exe" (
    echo WSM is not built yet. See wsm\README.md
    pause
    exit /b 1
)
start "" "%~dp0..\wsm\out\WSM.exe" --quiet
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; try { $api='http://127.0.0.1:8097/api'; $s=$null; foreach($i in 1..20){ try { $s=Invoke-RestMethod $api/status; break } catch { Start-Sleep -Milliseconds 500 } }; if(-not $s){ throw 'WSM does not answer' }; if(-not $s.addresses){ throw 'This PC has no home network address' }; $ip=@($s.addresses)[0]; $body=@{ip=$ip; minutes=[int]$env:MINUTES} | ConvertTo-Json -Compress; $null=Invoke-RestMethod $api/gateway/start -Method Post -Headers @{'X-WSM'='1'} -ContentType 'application/json' -Body $body; $s=Invoke-RestMethod $api/status; Write-Host ('Exposed on ' + $ip + ' until ' + ([datetime]$s.until).ToString('HH:mm')) -ForegroundColor Green; if(-not $s.serverUp){ Write-Host 'The server is not running: start start-backend.bat' -ForegroundColor Yellow } } catch { Write-Host ('Failed: ' + $_.Exception.Message) -ForegroundColor Red; exit 1 }"
pause
