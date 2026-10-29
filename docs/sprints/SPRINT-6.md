# Sprint 6

**Semana:** del 26 al 30 de octubre de 2026 · **Objetivo:** *el MVP funcional para la Review #2, con su
seguridad medida por OWASP ZAP en el pipeline y la trazabilidad completa: corregir o eliminar un registro no borra la
bitácora.*

`/cerrar-sprint` lo lee para armar las secciones del documento de entrega.

---

## Compromiso

Confirmado en la Planning del 26 de octubre. P-01 y P-02 (identificación y notificación en emergencia) siguen sin
decidir, así que PB-18 no entra y pasa al Sprint 7. En la misma Planning se cerraron P-07, P-18, P-19, P-20 y P-21
(DEC-37 a DEC-41), que H8 necesitaba.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-16 | Etapa de análisis dinámico con OWASP ZAP | 5 | Andrés | H10 | en revisión (PR #29) |
| PB-08 | Corrección y eliminación de registros | 5 | Justine | H8 | en revisión (PR #30) |
| PB-17 | Ficha de emergencia configurable | 5 | Justine | H9 | en revisión (PR #31) |
| PB-18 | Apertura de ficha de emergencia con motivo y notificación | 8 | Andrés | H9 | fuera: pasa al Sprint 7 |

**Puntos comprometidos:** 15. Velocidad observada: 21, 26, 24 y 18 (promedio 22). Costo estimado del
sprint: unas 105 horas, ≈ ₦11,000.

## Acciones de la retro anterior

Salen de la Retrospectiva del Sprint 5 (`SPRINT-5.md`).

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Revisar cada pantalla nueva en PC y en teléfono antes de cerrar el hito | Hernán (QA) | hecho: corregir, confirmar eliminación y la ficha se revisaron a 375 px y en PC |
| 2 | Anotar en cada PR quién lo revisó | Hernán | en parte: los PR #27 a #32 se revisaron en persona y se fusionaron, pero no dicen quién revisó; sigue en el Sprint 7 |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 antes de empezar H8 | María (PO) y Tiphany (SM) | hecho en la Planning (DEC-37 a DEC-41) |
| 4 | Darle a la suite de Selenium una base propia o limpiar sus datos al terminar | Hernán (QA) | en parte: CP-07 trabaja con registros que crea y borra, y CP-13 deja la ficha vacía; las demás pruebas siguen dejando datos |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | Tiphany (SM) | pendiente: la Review es el 30 de octubre |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano. Desde el Sprint 5, con las horas de cada integrante en
`scripts/entregas/horas_sprint6.json`.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-26 | Equipo (sesión conjunta) | Planning | Confirma el compromiso de 15 puntos (PB-16, PB-08, PB-17), deja PB-18 para el Sprint 7 y cierra P-07, P-18 a P-21 (DEC-37 a DEC-41) | `varios-planning-sprint-6` | no aplica |
| 2026-10-26 | Equipo (sesión conjunta) | PB-16 / H10 | Etapa `security` con OWASP ZAP baseline en GitLab y cabeceras CSP, Permissions-Policy, COOP y CORP (DEC-43) | `pb-16-zap` | pipeline #2991639392 en verde: 0 altos; 230 pruebas |
| 2026-10-26 | Equipo (sesión conjunta) | PB-08 / H8 | Corregir y eliminar registros con confirmación, adjuntar el papel a un registro sin documento (DEC-40) y fecha futura rechazada (DEC-39); Selenium de CP-07 | `pb-08-corregir-eliminar` | 248 pruebas y CP-07 (3) en verde contra Postgres; guardián APTO |
| 2026-10-26 | Equipo (sesión conjunta) | PB-17 / H9 | Ficha de emergencia configurable línea por línea con su resumen; ficha vacía sin datos (CP-13, DEC-42, P-22) | `pb-17-ficha-emergencia` | 260 pruebas y Selenium completo (33) en verde con la CSP |
| 2026-10-26 | Equipo (sesión conjunta) | Cierre | Entregables del Sprint 6: documento, presentación de la Review (12 diapositivas), factura 007 y Excel de costos ampliado a diez sprints; capturas con una paciente sintética propia | `varios-cierre-sprint-6` | pipeline #2991692202 en verde: 293 pruebas y ZAP sin altos |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-26 | 1 h | acta en «Compromiso» de este archivo; decisiones DEC-37 a DEC-41 |
| Review | 2026-10-30 (planificada) | 1 h | propuesta abajo, en «Review»; se confirma ese día |
| Retrospectiva | 2026-10-30 (planificada) | 45 min | propuesta abajo, en «Retrospectiva»; se confirma ese día |

## Cierre · lo completa `/cerrar-sprint`

Al 26 de octubre. Los tres PB están hechos y verificados, pero cuentan como `hecho` (y como velocidad) cuando sus PR
entren a `main` con la revisión de otra persona del equipo. Orden de merge: #28, #29, #30 y #31.

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 3 de 3, en revisión (PR #29, #30 y #31) |
| Puntos completados (velocidad) | 15 de 15 al fusionar los PR (promedio de los sprints 2 a 6: 20.8) |
| Casos de prueba automatizados que pasan | 260 unitarias y de servicios, y 33 de Selenium contra Postgres (antes 258 en total); CP nuevos automatizados: CP-07 y CP-13 |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | 0 en todos los pipelines que corrieron ZAP; el último (#2991692202): 2 medios (un falso positivo y `style-src unsafe-inline`), 1 bajo |
| Cambios de requisitos registrados (CR) | 0 |
| Decisiones tomadas (DEC) | 8: DEC-37 a DEC-44 (cinco cierran P-07 y P-18 a P-21; DEC-44 deja la PWA fuera); se abre P-22 |

## Review

Propuesta para el 30 de octubre, con lo que se hizo en el sprint.

**Qué se muestra:**
1. Corregir un registro y adjuntarle el papel a uno que no lo tenía: su etiqueta pasa a «con documento».
2. Eliminar con confirmación: el registro sale de la cartilla y de la consulta abierta del médico, y Actividad suma la
   entrada sin perder ninguna.
3. La ficha de emergencia: marcar línea por línea, el resumen de lo único que se verá, y la ficha vacía.
4. El pipeline con la etapa de seguridad: el reporte de ZAP con 0 hallazgos altos.

**Para la PO:** decidir P-22 (grupo sanguíneo y contacto en la ficha) y, con la docente, P-01 y P-02, que bloquean
PB-18. **Cambios al backlog:** PB-18 pasa al Sprint 7. La PWA de H10 queda fuera del alcance (DEC-44): no es
requisito y el MVP es web adaptable.

## Retrospectiva

Propuesta para el 30 de octubre; el equipo la confirma o la ajusta.

**Qué hicimos**
- Los tres PB comprometidos en el primer día del sprint, cada uno con su verificación, su revisión de acceso y su PR.
- La Planning cerró cinco pendientes que venían de sprints anteriores (acción 3 de la retro del Sprint 5).
- El pipeline ahora mide la seguridad con ZAP en cada cambio, y la app manda las cabeceras que faltaban.

**Qué nos costó**
- La etapa de ZAP necesitó cuatro intentos en GitLab: el JRE que pide la app, el Python de la imagen, la base por su
  alias y los permisos para guardar el reporte. Pensábamos que los runners eran Kubernetes y son Docker.
- Los PR van en cadena (cada uno sale del anterior) para no chocar en los registros: hay que fusionarlos en orden.
- La suite de Selenium falló una vez en el canje con la máquina cargada; repetida, pasó.
- La ficha de v4 trae datos que el modelo no tiene (P-22).

**Qué haremos en el Sprint 7**

| # | Acción | Responsable |
|---|---|---|
| 1 | Llevar P-01 y P-02 a la docente antes de la Planning, para que PB-18 pueda entrar | María (PO) |
| 2 | Decidir P-22: si la ficha suma grupo sanguíneo y contacto, y cómo | María (PO) y Justine |
| 3 | Quitar los estilos en línea y la excepción `style-src 'unsafe-inline'` de la CSP que ZAP marca como medio | Andrés |
| 4 | Darle a la suite de Selenium una base propia (sigue de la acción 4), y revisar las esperas de las pruebas de canje | Hernán (QA) |
| 5 | Cerrar o descartar los defectos bajos que vienen del Sprint 5 | Tiphany (SM) |
| 6 | Anotar en cada PR quién lo revisó, al aprobarlo (sigue de la acción 2) | Hernán (QA) |
