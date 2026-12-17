@echo off
rem Starts the development database (Docker) and the Java server on http://127.0.0.1:8095
set "JAVA_HOME=C:\Program Files\Java\jdk-25"
cd /d "%~dp0"
docker compose up -d --wait || exit /b 1
cd backend
call .\gradlew.bat bootRun
