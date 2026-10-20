# AXON · repo del equipo

**Cartilla médica digital controlada por el paciente.** Proyecto de Tópicos Especiales I,
Universidad Tecnológica de Panamá, II semestre 2026. Grupo 1SF142.

> Este es el repo **privado** del equipo (`axon-team`). El público (`hernansolano/axon`) se genera
> con `scripts/publicar.sh` y usa `README.publico.md` en lugar de este archivo.

> Tener cuenta profesional no da acceso a nada. Solo hay acceso cuando coinciden: profesional
> autenticado, permiso válido, categoría dentro del alcance y vigencia activa.

**Todos los datos son sintéticos.** No es un expediente clínico ni sustituye uno.

---

## Por dónde empezar

| Si vas a… | Lee |
|---|---|
| Instalar el entorno por primera vez | [`INICIO.md`](INICIO.md) |
| Saber qué te toca y cómo se revisa | [`docs/EQUIPO.md`](docs/EQUIPO.md) |
| Ver en qué quedó el trabajo | [`PROGRESS.md`](PROGRESS.md) y [`PLAN.md`](PLAN.md) |
| Trabajar con un agente de IA (Claude Code, Codex, Cursor…) | [`AGENTS.md`](AGENTS.md); en Claude Code, `/abrir-sesion` |
| Qué herramienta usa cada rol | [`docs/HERRAMIENTAS.md`](docs/HERRAMIENTAS.md) |

Especificación: [`docs/ESPEC.md`](docs/ESPEC.md) · Criterios y casos de prueba:
[`docs/CRITERIOS.md`](docs/CRITERIOS.md) · Diseño: [`docs/UI.md`](docs/UI.md) y
[`docs/pantallas/`](docs/pantallas/) · Backlog: [`docs/BACKLOG.md`](docs/BACKLOG.md) · Decisiones:
[`docs/DECISIONES.md`](docs/DECISIONES.md) · Sprints: [`docs/sprints/`](docs/sprints/)

## Stack

Java 21 · Spring Boot 3 · Thymeleaf · Spring Security · PostgreSQL 17 + Flyway · Maven ·
JUnit 5 + Selenium 4 · OWASP ZAP · GitLab CI

## Cómo correrlo

Requisitos: Java 21, Maven 3.9 y PostgreSQL 17. La instalación paso a paso está en `INICIO.md`.

```bash
psql -U postgres -c "CREATE DATABASE axon;"
psql -U postgres -c "CREATE USER axon WITH PASSWORD 'axon';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE axon TO axon;"
psql -U postgres -d axon -c "GRANT ALL ON SCHEMA public TO axon;"

cp .env.example .env        # y completa los valores
mvn spring-boot:run         # http://localhost:8080
```

Pruebas: `mvn test` (servicios) y `mvn verify -Pe2e` (Selenium, con la app corriendo).

## Cómo se trabaja

Una rama `pb-NN-nombre-corto` por PB, pull request hacia `main` y revisión de otra persona del
equipo. Merge con "Create a merge commit". Detalle en `docs/EQUIPO.md`.

## Equipo

| Integrante | Rol |
|---|---|
| Tiphany Díaz | Scrum Master |
| María Ferrer | Product Owner y developer, interfaz del paciente |
| Justine Hernández | Developer, backend, modelo de datos y permisos |
| Andrés Mendoza | Developer, calidad y automatización de pruebas |
| Hernán Solano | Developer, seguridad, control de acceso, vista profesional y DevOps |

Docente: María Félix Mosquera · Grupo 1SF142.
