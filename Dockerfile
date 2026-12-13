FROM maven:3.9.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY backend/pom.xml ./pom.xml
RUN mvn -B dependency:go-offline
COPY backend/src ./src
RUN mvn -B -DskipTests package

FROM eclipse-temurin:17-jre-jammy
WORKDIR /app
RUN groupadd --system shortener && useradd --system --gid shortener shortener
COPY --from=build /build/target/url-shortener-backend-0.0.1-SNAPSHOT.jar /app/app.jar
USER shortener
ENV SPRING_PROFILES_ACTIVE=prod
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=60 -XX:+UseSerialGC -Djava.awt.headless=true"
EXPOSE 10000
CMD ["java", "-jar", "/app/app.jar"]
