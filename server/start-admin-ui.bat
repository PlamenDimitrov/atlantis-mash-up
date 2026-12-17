@echo off
rem Starts the admin page on http://127.0.0.1:4215 (start-backend.bat must be running)
rem Uses Node 24 for this window only; the Node version of other projects does not change.
set "NODE24=%LOCALAPPDATA%\nvm\v24.22.3"
if not exist "%NODE24%\node.exe" (
  echo Node 24 is missing. Run: nvm install 24.22.3
  exit /b 1
)
set "PATH=%NODE24%;%PATH%"
set "NG_CLI_ANALYTICS=false"
cd /d "%~dp0admin-ui"
if not exist node_modules call npm ci
call npm start
