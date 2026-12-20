@echo off
rem Starts the development database (Docker) and the Java server on http://127.0.0.1:8095
rem Small on purpose: Gradle only builds the jar and is stopped again (its daemon holds 400+ MB);
rem the server runs as a plain java process limited to 256 MB of heap.
set "JAVA_HOME=C:\Program Files\Java\jdk-25"
cd /d "%~dp0"
docker compose up -d --wait || exit /b 1
cd backend
call .\gradlew.bat bootJar -q || exit /b 1
call .\gradlew.bat --stop >nul
set "JAR="
for %%f in (build\libs\*-SNAPSHOT.jar) do set "JAR=%%f"
"%JAVA_HOME%\bin\java.exe" -Xms64m -Xmx256m -XX:MaxMetaspaceSize=128m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 -jar "%JAR%"
