# AXON

**Cartilla médica digital controlada por el paciente.**

La persona reúne los documentos clínicos que ya recibe en papel (recetas, resultados, carné de
vacunas), los organiza por categoría y decide a qué profesional se los muestra, qué categorías y por
cuánto tiempo. Cada acceso queda en una bitácora que el paciente puede revisar.

> Tener cuenta profesional no da acceso a nada. Solo hay acceso cuando coinciden: profesional
> autenticado, permiso válido, categoría dentro del alcance y vigencia activa.

Proyecto académico de Tópicos Especiales I, Universidad Tecnológica de Panamá, II semestre 2026.
**Todos los datos son sintéticos.** No es un expediente clínico ni sustituye uno.

---

## Qué hace

- **Paciente:** entra con su cédula, ve su cartilla agrupada por categoría con la procedencia de
  cada registro (autodeclarado o con documento), comparte categorías concretas por un tiempo
  limitado con un código de seis caracteres, revoca permisos y revisa quién consultó qué.
- **Profesional:** entra con su número de idoneidad. Sin un código vigente no ve ninguna cartilla:
  no hay buscador de pacientes. Con el código ve solo lo autorizado, y si pide otra categoría
  recibe la denegación explicada.

## Estado

En desarrollo, por sprints semanales. La especificación está en [`docs/ESPEC.md`](docs/ESPEC.md),
los criterios de aceptación en [`docs/CRITERIOS.md`](docs/CRITERIOS.md) y el diseño de pantallas en
[`docs/UI.md`](docs/UI.md) y [`docs/pantallas/`](docs/pantallas/).

## Stack

Java 21 · Spring Boot 3 · Thymeleaf · Spring Security · PostgreSQL + Flyway · Maven ·
JUnit 5 + Selenium 4 · OWASP ZAP · GitLab CI

Renderizado en el servidor y sesión con cookie. El control de acceso se hace en el servidor, antes
de construir la vista: ocultar algo en la plantilla no cuenta como control.

## Cómo correrlo

Requisitos: Java 21, Maven 3.9 y PostgreSQL 17.

```bash
psql -U postgres -c "CREATE DATABASE axon;"
psql -U postgres -c "CREATE USER axon WITH PASSWORD 'axon';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE axon TO axon;"
psql -U postgres -d axon -c "GRANT ALL ON SCHEMA public TO axon;"

cp .env.example .env        # y completa los valores
mvn spring-boot:run         # http://localhost:8080
```

Pruebas: `mvn test` (servicios) y `mvn verify -Pe2e` (Selenium, con la app corriendo).

## Equipo

| Integrante | Rol |
|---|---|
| Tiphany Díaz | Product Owner |
| María Ferrer | Scrum Master y developer, interfaz del paciente |
| Justine Hernández | Developer, backend, modelo de datos y permisos |
| Andrés Mendoza | Developer, calidad y automatización de pruebas |
| Hernán Solano | Developer, seguridad, control de acceso, vista profesional y DevOps |

Docente: María Félix Mosquera · Grupo 1SF142.
