FROM eclipse-temurin:25-jdk AS build
WORKDIR /src
COPY . .
# the wrapper script may have Windows line ends
RUN sed -i 's/\r$//' gradlew && sh gradlew bootJar --no-daemon -q && cp build/libs/*-SNAPSHOT.jar /app.jar

FROM eclipse-temurin:25-jre
COPY --from=build /app.jar /app.jar
# Small on purpose. No ExitOnOutOfMemoryError for now: we want to see what it does at its limit.
ENTRYPOINT ["java", "-Xms64m", "-Xmx256m", "-XX:MaxMetaspaceSize=128m", "-XX:+UseSerialGC", "-XX:TieredStopAtLevel=1", "-jar", "/app.jar"]
