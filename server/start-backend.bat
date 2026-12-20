@echo off
rem Builds and starts the database and the Java server in Docker on http://127.0.0.1:8095
rem They keep running after this window closes. Log: docker logs -f atlantis_backend
rem Stop: docker compose stop   (run in this folder)
cd /d "%~dp0"
docker compose up -d --build --wait || exit /b 1
echo Server is up.
