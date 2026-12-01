# Product Backlog

Fuente: sección 2.10 del documento del Sprint 1 (`docs/entregas/sprint-1/documento/AXON_Sprint_1_v3.docx`).
Aquí se lleva el **estado vivo**; el docx se actualiza al cierre de cada sprint con `/cerrar-sprint`.

**Estados:** `pendiente` · `en curso` · `en revisión` (PR abierto) · `hecho` (en `main`, con su
verificación en verde) · `hecho (falta Selenium)` (en `main` y verificado, con sus CP de servicios en
verde; su CP Selenium llega con H6, DEC-20) · `recortado`. Fuera de esa excepción, un PB solo pasa a
`hecho` cuando todos sus CP pasan.

Las columnas **Hito** y **CP** conectan este backlog con `PLAN.md` y `docs/CRITERIOS.md`.

## Núcleo · 96 puntos

| ID | Ítem | Relación | Pts | Responsable | Hito | CP | Sprint | Estado |
|---|---|---|---|---|---|---|---|---|
| PB-01 | Base Spring Boot, navegación de cinco módulos y roles | RF-01, RF-02 | 3 | María | H0, H1 | — | 2 | hecho |
| PB-02 | Autenticación del paciente | HU-01 | 5 | Justine | H1 | CP-01, CP-02 | 2 | hecho |
| PB-03 | Autenticación del profesional | HU-02 | 5 | Hernán | H1 | CP-03 | 2 | hecho |
| PB-04 | Modelo de datos y persistencia en PostgreSQL | RF-03, RF-07, RF-11 | 8 | Justine | H0, H1 | — | 2 | hecho |
| PB-05 | Carga de registro con documento, imagen o PDF | HU-03 | 8 | María | H7 | CP-04, CP-05 | 3 | hecho |
| PB-06 | Visor de documento con estados de carga, error y ausencia | HU-11, RNF-08 | 5 | María | H2 | CP-05, CP-15 | 3 | hecho |
| PB-07 | Vista de la cartilla agrupada por categoría | HU-04 | 5 | María | H2 | CP-06 | 3 | hecho |
| PB-08 | Corrección y eliminación de registros | HU-05 | 5 | Justine | H8 | CP-07 | 6 | hecho (CP-07 en Selenium `Cp07CorregirEliminarE2E`, verde en la regresión del Sprint 10) |
| PB-09 | Creación de permiso granular y temporal | HU-07 | 8 | Justine | H3 | CP-08, CP-16 | 4 | hecho |
| PB-10 | Canje y vista profesional autorizada | HU-08, HU-11 | 8 | Hernán | H4 | CP-09, CP-10 | 4 | hecho |
| PB-11 | Estados de permiso y revocación | HU-09 | 5 | Hernán | H3 | CP-11 | 4 | hecho |
| PB-12 | Bitácora de actividad | HU-10 | 5 | Andrés | H5 | CP-12 | 5 | hecho |
| PB-13 | Datos sintéticos de prueba de todas las categorías | RF-16 | 3 | Andrés | H1 | revisión del conjunto | 3 | hecho |
| PB-14 | Repositorio y pipeline de compilación y pruebas | RNF-10 | 5 | Andrés | H6 | — | 5 | hecho |
| PB-15 | Suite de pruebas de extremo a extremo con Selenium | Técnico | 8 | Hernán | H6 | CP-01…CP-12 | 5 | hecho |
| PB-16 | Etapa de análisis dinámico con OWASP ZAP | Técnico | 5 | Andrés | H10 | ZAP baseline | 6 | hecho; Sprint 8 verificó 0 alertas altas, 0 medias y 1 baja (COEP) |
| PB-20 | Registro de cuenta del paciente (CR-14) | HU-13, RF-17 | 5 (provisional) | equipo (sesión conjunta) | H1b | CP-17, CP-18 | 3 | hecho |

## Deseable · 16 puntos

| ID | Ítem | Relación | Pts | Orden de recorte | Hito | CP | Estado |
|---|---|---|---|---|---|---|---|
| PB-17 | Ficha de emergencia configurable | HU-06 | 5 | se recorta segundo | H9 | CP-13 | hecho (Sprint 6, en `main`) |
| PB-18 | Apertura de ficha de emergencia con motivo y notificación | HU-12 | 8 | se recorta primero | H9 | CP-14 | hecho: en `main` (PR #3), CP-14 aprobado y revisión cruzada completada en el Sprint 10 |
| PB-19 | Solicitud de ampliación de alcance desde la vista profesional | RF-15 | 3 | se recorta tercero | H4 | CP-10 | hecho |


## Ampliación aprobada para evaluar en Sprint 7

| ID | Ítem | Relación | Pts | Responsable | Hito | CP | Sprint | Estado |
|---|---|---|---|---|---|---|---|---|
| PB-21 | Campos opcionales de emergencia: grupo sanguíneo/Rh, contacto, relación y teléfono; sin duplicar registros de cartilla | HU-06, CR-16, DEC-47 | 5 (DEC-49) | Gabriel + Elyezer | H9 (ampliación) | CP-21 | 7 (desarrollo), 8 (integración) | hecho: en `main` (PR #2), CP-21 en Selenium aprobado y revisión cruzada completada en el Sprint 10 |

**Control de alcance.** Los 8 puntos corresponden a PB-18. La PO aprobó la ampliación PB-21. En el Sprint 9 se estimó en 5 puntos con responsables Gabriel y Elyezer (DEC-49).

**Estado del Sprint 8 al 19 de noviembre de 2026.** Los PR #1, #2 y #3 se integraron a `main`; PR #5 integró seguridad y PR #7 el ejecutor aislado de Selenium. La regresión de Sprint 8 pasó 279 pruebas unitarias y web y 35 Selenium, también en Windows CI. Para cerrar PB-18 y PB-21 según la Definición de Hecho, queda por confirmar la revisión cruzada. Véase el [registro del Sprint 8](sprints/SPRINT-8.md).

### Sprint 9 · nuevo Product Owner (Amir Acevedo, DEC-48)

| ID | Ítem | Relación | Pts | Responsable | Hito | CP | Sprint | Estado |
|---|---|---|---|---|---|---|---|---|
| PB-22 | Página pública "Acerca de AXON y novedades" (`/novedades`) con reglas de acceso e historial por sprint | HU-14 (como cliente quiero ver qué es AXON y qué cambió, sin crear cuenta), DEC-48 | 3 | Gabriel | H11 | CP-19 | 9 | hecho en `main` (rama `pb-22-sprint9-cierre`) |
| PB-23 | Medición de rendimiento de pantallas principales (p95 < 500 ms) | RNF de rendimiento, DEC-49 | 2 | Elyezer | H11 | `scripts/medir-rendimiento.ps1` | 9 | hecho: p95 < 40 ms (`docs/sprints/SPRINT-9.md`) |
| PB-24 | Abrir AXON sin instalación manual: `ABRIR-AXON.bat` (Windows, herramientas portables) y `docker compose` | RNF-10, DEC-48 | 2 | Elyezer | H11 | prueba en clon limpio y en Docker | 9 | hecho en `main` |

**Peso del Sprint 9:** 7 puntos (PB-22 3, PB-23 2, PB-24 2). PB-21 ya se contó en el Sprint 8.

### Sprint 10 · cierre

| ID | Ítem | Relación | Pts | Responsable | Hito | CP | Sprint | Estado |
|---|---|---|---|---|---|---|---|---|
| PB-25 | Revisión cruzada de PB-18, PB-21 y PB-22 y ZAP final en `main` | Definición de Hecho | 3 | Gabriel + Elyezer | H12 | ZAP baseline | 10 | hecho: ZAP final 0 altas, 0 medias y 0 bajas; revisión cruzada completada (`sprints/SPRINT-10-REVISION-CRUZADA.md`) |
| PB-26 | Guía de uso en la app (`/ayuda`), documentación final y resumen ejecutivo | HU-15, RF-19 | 3 | Elyezer + Yamar | H12 | CP-20 | 10 | hecho |
| PB-27 | Release final v1.0 (ZIP portable) y demo ejecutiva | PB-24 | 2 | Gabriel + Amir | H12 | prueba en clon limpio | 10 | hecho (release v1.0.0 y v1.1.0) |

| PB-28 | Recuperación de la cuenta con código de recuperación de un solo uso (antes P-03, fase posterior) | HU-16, RF-20, DEC-50 | 3 | Elyezer + Gabriel | H12 | CP-22 | 10 | hecho |
| PB-29 | Verificación de idoneidad vigente al entrar como profesional (antes P-04, fase posterior) | HU-17, RF-21, DEC-51 | 3 | Gabriel + Elyezer | H12 | CP-23 | 10 | hecho |
| PB-30 | COEP activo y enlace para abrir el PDF aparte (antes riesgos bajos residuales) | RNF seguridad, DEC-52, DEC-53 | 1 | Elyezer | H12 | ZAP baseline, CP-24 | 10 | hecho |

**Peso del Sprint 10:** 15 puntos (PB-25 3, PB-26 3, PB-27 2, PB-28 3, PB-29 3, PB-30 1). El nuevo PO (Amir Acevedo) pidió
cerrar todo lo pendiente antes de la Review final: PB-28 a PB-30 entran por esa decisión (DEC-50 a DEC-53).

**Estado al cierre del Sprint 10 (30 de noviembre de 2026).** Todos los PB del backlog están `hecho`. No queda ningún
ítem pendiente, en revisión ni de fase posterior. Véase el [registro del Sprint 10](sprints/SPRINT-10.md).

**Estado del Sprint 9 al 23 de noviembre de 2026.** PB-21 estimado en 5 puntos (DEC-49). PB-22, PB-23 y PB-24 están en
`main` con 283 pruebas JUnit/MockMvc en verde. Véase el [registro del Sprint 9](sprints/SPRINT-9.md).

## Notas

- La columna **Sprint** dice en qué sprint se hizo cada PB, o a cuál está planificado (borrador de DEC-23,
  actualizado al cierre del Sprint 4). El Sprint 2 había comprometido además PB-05, PB-07, PB-09, PB-10, PB-14,
  PB-15 y PB-16, que no se hicieron entonces (`docs/sprints/SPRINT-2.md`). PB-19 (deseable) se hizo en el Sprint 4. El Sprint 5 hizo PB-12, PB-14 y PB-15 (H5 y H6, PR #25) y corrigió dos defectos de PB-09 (PR #24). El Sprint 6 compromete PB-08, PB-16 y PB-17 (15 puntos, Planning del 26 de octubre); PB-18 pasa al Sprint 7 porque P-01 y P-02 siguen sin decidir.
- PB-14 está `hecho`, en `main` por el PR #25: el repositorio existe desde el 2026-09-24 y el pipeline (H6) corre en `gitlab.com/grupo-axon/axon` con el espejo de DEC-36; el de `main` después del merge quedó en verde con 258 pruebas.
- PB-15 (H6) automatiza en Selenium CP-01, 03, 04, 05, 06, 08, 09, 10, 11, 12 y 17 (`src/test/java/pa/axon/e2e/`); CP-02, 15, 16 y 18 siguen en las pruebas de servicios. Entraron a `main` con el PR #25 (2026-10-21), y con eso los PB que esperaban su Selenium pasaron a `hecho`.
- Estimaciones preliminares; se recalibran con Planning Poker en el Sprint 2 (acción 2 de la retro).
- PB-13 está `hecho`, en `main` por el PR #12 (2026-10-07): los archivos de ejemplo con marca "SINTÉTICO" en
  `semilla/`, y el sembrado de `dev` queda como mecanismo definitivo en lugar de una migración de Flyway (DEC-25).
- PB-05 (H7) se hizo en el Sprint 3 (2026-10-07) y está en `main` por el PR #13. Queda `hecho (falta Selenium)`:
  CP-04 y CP-05 son Selenium (H6); hoy los cubren pruebas MockMvc y de servicios.
- PB-20 entra por CR-14 / DEC-16 (2026-09-29): el Sprint 1 no incluía registrarse. Puntos provisionales
  hasta el Planning Poker; reglas del formulario en P-15. El registro del profesional sigue fuera (DEC-12).
- Lo que le falta a cada `hecho (falta Selenium)` (DEC-20): PB-02, CP-01 (Selenium, H6); su CP-02 quedó con
  H2 (pruebas de servicios, en `main` por el PR #9); PB-03, CP-03 (Selenium, H6); PB-20, la parte de navegador de
  CP-17 (H6). Hoy los cubren pruebas MockMvc. PB-01 y PB-04 no tienen CP propio y quedan `hecho`.
- PB-20 se agregó al Sprint 2 el 2026-09-29 (CR-14), pero se hizo en el Sprint 3 (2026-10-05).
- PB-06 y PB-07 (H2) se hicieron en el Sprint 3 (2026-10-06) y están en `main` por el PR #9. Quedan
  `hecho (falta Selenium)`: CP-05 y CP-06 son Selenium (H6); CP-15 y CP-02 ya pasan como pruebas de servicios.
- PB-09 y PB-11 (H3) y PB-10 y PB-19 (H4) se hicieron en el Sprint 4 y están en `main` por los PR #16 y #17.
  Quedan `hecho (falta Selenium)`: CP-08, CP-09, CP-10 y CP-11 son Selenium (H6); CP-16 ya pasa como prueba de
  servicios. PB-19 deja solo la solicitud de ampliación (DEC-33); ampliar con el mismo código queda en P-21.
