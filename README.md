# AXON · repo del equipo

**Cartilla médica digital controlada por el paciente.** Proyecto de Tópicos Especiales I,
Universidad Tecnológica de Panamá, II semestre 2026. Grupo 1SF142.

> **Repositorio oficial desde el Sprint 9:** `elyezer21/AXON-FINAL` (privado). Versión final **1.1.0**
> (Sprint 10, diciembre de 2026). Para abrirla sin instalar nada, descarga `AXON-Portable.zip` de la
> release `v1.1.0`, descomprímelo y haz doble clic en `INICIAR AXON.bat`.
>
> Historia: el proyecto nació en `hernansolano/axon-team` (Sprints 0 a 6, equipo original con la PO
> María Ferrer), pasó a `mariaafferrerv/AXON` con el nuevo equipo (Sprints 7 y 8) y se cerró aquí con el
> PO Amir Acevedo (Sprints 9 y 10). Documentación final y resumen ejecutivo: `docs/entregas/final/`.

> Tener cuenta profesional no da acceso a nada. Solo hay acceso cuando coinciden: profesional
> autenticado, permiso válido, categoría dentro del alcance y vigencia activa.

**Todos los datos son sintéticos.** No es un expediente clínico ni sustituye uno.

---

> **¿Solo quieres abrir la página?** Lee [`ABRIR-AXON.md`](ABRIR-AXON.md): en Windows es doble clic en
> `ABRIR-AXON.bat`; con Docker, `docker compose up --build`. Abre en http://localhost:8080.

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

### Pruebas locales

Ejecuta `mvn test` para las pruebas unitarias y web. Para la regresión con Selenium, instala
Python 3 y Chrome o Chromium, y ejecuta desde la raíz del repo:

```bash
python3 scripts/selenium-local.py
```

En Windows usa `py -3 scripts/selenium-local.py`. Si los ejecutables de PostgreSQL
17 están fuera del PATH, indica su carpeta con `--pg-bin`. Usa `--visible` para ver el navegador.
El lanzador usa puertos locales asignados para la ejecución, una base nueva con datos sintéticos y
un almacén temporal. Elimina los datos de prueba al terminar. Los informes y los logs se conservan
en `target/`.

Para un entorno de pruebas ya levantado, como el de CI, indica su dirección con
`mvn verify -Pe2e -Daxon.e2e.url=http://localhost:8080`.

## Cómo se trabaja

Una rama `pb-NN-nombre-corto` por PB, pull request hacia `main` y revisión de otra persona del
equipo. Merge con "Create a merge commit". Detalle en `docs/EQUIPO.md`.

## Equipo

| Integrante | Rol |
|---|---|
| Tiphany Díaz | Scrum Master |
| María Ferrer | Product Owner |
| Justine Hernández | Developer, backend, modelo de datos, permisos y calidad |
| Andrés Mendoza | Developer, seguridad, control de acceso y DevOps |
| Hernán Solano | Developer, QA (Selenium y casos de prueba) |

Desde el Sprint 7 el proyecto lo continúa otro equipo de consultoría:

| Integrante | Rol | Sprints |
|---|---|---|
| María Ferrer | Product Owner | 7 y 8 |
| Amir Acevedo | Product Owner | 9 y 10 (DEC-48) |
| Yamar Camarena | Scrum Master | 7 a 10 |
| Gabriel Rivera | Developer Full Stack | 7 a 10 |
| Elyezer Portillo | Developer y QA | 7 a 10 |

Qué cambió en cada sprint se ve dentro de la app, en `/novedades` (PB-22).

Docente: María Félix Mosquera · Grupo 1SF142.
