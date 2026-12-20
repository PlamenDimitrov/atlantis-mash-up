@echo off
rem Closes the WSM gateway: other devices can no longer reach the server.
powershell -NoProfile -Command "try { $null=Invoke-RestMethod http://127.0.0.1:8097/api/gateway/stop -Method Post -Headers @{'X-WSM'='1'} -ContentType 'application/json' -Body '{}'; Write-Host 'Exposing stopped' -ForegroundColor Green } catch { if(Get-Process WSM -ErrorAction SilentlyContinue){ Write-Host ('Failed: ' + $_.Exception.Message) -ForegroundColor Red } else { Write-Host 'WSM is not running, so nothing is exposed' -ForegroundColor Green } }"
pause
