# Sprint 2

**Semana:** del 28 de septiembre al 2 de octubre de 2026, presentado el 1 de octubre. Calendario:
Sprint 0 la semana del 8 de septiembre, sin sprint la del 15 (parciales), Sprint 1 la del 22.
**Objetivo:** confirmar con lo que se presentó. Borrador: *dejar funcionando el esqueleto, la
identidad de paciente y profesional, y la cartilla, con el repositorio y el pipeline en marcha.*

---

## Compromiso

Borrador a partir de la retro del Sprint 1 (3.8.3). **Pendiente de confirmar en la Planning**,
sobre todo PB-05 (ver `DECISIONES.md`, P-13). H0 va primero y lo hace una sola persona: sin él,
nadie puede trabajar en paralelo.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-01 | Base Spring Boot, navegación y roles | 3 | María | H0, H1 | hecho |
| PB-04 | Modelo de datos y persistencia | 8 | Justine | H0, H1 | hecho |
| PB-02 | Autenticación del paciente | 5 | Justine | H1 | hecho (falta Selenium) |
| PB-20 | Registro de cuenta del paciente (CR-14) | 5 | equipo | H1b | no terminado; se hizo en el Sprint 3 |
| PB-03 | Autenticación del profesional | 5 | Hernán | H1 | hecho (falta Selenium) |
| PB-07 | Vista de la cartilla | 5 | María | H2 | no terminado |
| PB-05 | Carga de registro con documento | 8 | María | H7 | no terminado |
| PB-09 | Creación de permiso | 8 | Justine | H3 | no terminado |
| PB-10 | Canje y vista profesional | 8 | Hernán | H4 | no terminado |
| PB-14 | Repositorio y pipeline | 5 | Hernán | H6 | en curso (falta el pipeline) |
| PB-16 | OWASP ZAP en el pipeline | 5 | Hernán | H10 | no terminado |
| PB-15 | Selenium: CP-01, CP-04 y CP-06 | 8 | Andrés | H6 | no terminado |

**Puntos comprometidos:** 73 en el borrador (68 + PB-20, CR-14). Es mucho para una semana sin velocidad conocida;
la Planning debería recortar. Propuesta de 24 puntos y hoja de ruta: `docs/EQUIPO.md` §5.

## Acciones de la retro anterior

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Validar con la docente el enfoque reformulado y la regla de acceso de emergencia | Tiphany | |
| 2 | Planning Poker sobre el backlog, con evidencia | María | |
| 3 | Aplicar la encuesta del Anexo A e incorporar resultados | Tiphany | |
| 4 | Construir la carga de registros y la vista de la cartilla | María y Justine | |
| 5 | Implementar la creación de permisos con alcance y vigencia | Justine | |
| 6 | Construir el canje y la vista profesional autorizada | Hernán | |
| 7 | Automatizar CP-01, CP-04 y CP-06 | Andrés | |
| 8 | Incorporar el arranque del ambiente y OWASP ZAP al pipeline | Hernán | |
| 9 | Medir la velocidad real y recalibrar | María | |

---

## Registro de sesiones

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-09-24 | Equipo (sesión conjunta, cuenta de Hernán) | PB-14 | Repos privado y público, hooks de atribución, export filtrado, flujo agéntico por sprints, guía de herramientas. Se borra el prototipo y se renumeran los CP según el docx (CR-13) | `main` (commit inicial de organización) | hooks probados; `publicar.sh` en simulación |
| 2026-09-28 | Equipo (sesión conjunta, cuenta de Hernán) | PB-01, PB-02, PB-03, PB-04 (H0, H1); PB-13 parcial | Esqueleto Spring Boot, esquema V1/V2, seguridad de dos roles, logins y marco de navegación con el diseño v4, cartilla real, botón de registro fuera de alcance, intentos fallidos en tabla propia. Decisiones DEC-09 a DEC-15 | `pb-01-esqueleto-y-login`, PR #5 (en `main` el 29/09) | `mvn clean test`: 26 en verde; verificador de criterios y guardián de acceso sin bloqueos; probado en navegador; `psql dt` corrido por Hernán |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia |
|---|---|---|---|
| Planning | | | |
| Review | | | |
| Retrospectiva | | | |

## Cierre · completado el 2026-10-19

El cierre no se hizo en su momento; se completó el 19 de octubre, después del Sprint 3, con lo que muestra el repositorio.
La revisión presentó el prototipo de 20 pantallas con el documento del Sprint 1 (versión 3). Documento y presentación:
`docs/entregas/sprint-2/`.

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 4 de 12 del borrador (PB-01, PB-02, PB-03, PB-04) |
| Puntos completados (velocidad) | 21 de 73 del borrador |
| Casos de prueba automatizados que pasan | 0 de 18 (26 pruebas en verde; CP-01 y CP-03 esperan Selenium) |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | sin medir |
| Cambios de requisitos registrados (CR) | CR-13, CR-14 |
| Decisiones tomadas (DEC) | DEC-07 … DEC-16 (16 en total) |

## Retrospectiva

Reconstruida el 2026-10-19; **la confirma el equipo**. Qué funcionó: empezar por la base, una puerta para cada rol
desde el primer día y registrar cada decisión. Qué costó: comprometer 73 puntos y terminar 21, descubrir al probar que
faltaba crear la cuenta (CR-14) y no registrar las ceremonias. Acciones propuestas para el Sprint 3: comprometer según
la velocidad medida, construir primero el registro de cuenta, traer los archivos de ejemplo, registrar las ceremonias y
decidir P-11.
