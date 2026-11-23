# PB-24 (Sprint 9): imagen de AXON para abrirla con Docker (ver ABRIR-AXON.md y docker-compose.yml).
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app
COPY pom.xml .
RUN mvn -B -q dependency:go-offline
COPY src ./src
RUN mvn -B -q -DskipTests package

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /app/target/*.jar app.jar
# Perfil dev: datos sinteticos de prueba (DEC-15). No usar con datos reales.
ENV SPRING_PROFILES_ACTIVE=dev
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
