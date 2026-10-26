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
| PB-16 | Etapa de análisis dinámico con OWASP ZAP | 5 | Andrés | H10 | |
| PB-08 | Corrección y eliminación de registros | 5 | Justine | H8 | |
| PB-17 | Ficha de emergencia configurable | 5 | Justine | H9 | |
| PB-18 | Apertura de ficha de emergencia con motivo y notificación | 8 | Andrés | H9 | fuera: pasa al Sprint 7 |

**Puntos comprometidos:** 15. Velocidad observada: 21, 26, 24 y 18 (promedio 22). Costo estimado del
sprint: unas 105 horas, ≈ ₦11,000.

## Acciones de la retro anterior

Salen de la Retrospectiva del Sprint 5 (`SPRINT-5.md`).

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Revisar cada pantalla nueva en PC y en teléfono antes de cerrar el hito | Hernán (QA) | |
| 2 | Anotar en cada PR quién lo revisó | Hernán | |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 antes de empezar H8 | María (PO) y Tiphany (SM) | hecho en la Planning (DEC-37 a DEC-41) |
| 4 | Darle a la suite de Selenium una base propia o limpiar sus datos al terminar | Hernán (QA) | |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | Tiphany (SM) | |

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

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-26 | 1 h | acta en «Compromiso» de este archivo; decisiones DEC-37 a DEC-41 |
| Review | | | |
| Retrospectiva | | | |

## Cierre · lo completa `/cerrar-sprint`

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | |
| Puntos completados (velocidad) | |
| Casos de prueba automatizados que pasan | |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | |
| Cambios de requisitos registrados (CR) | |
| Decisiones tomadas (DEC) | |

## Retrospectiva

**Qué hicimos · Qué nos costó · Qué haremos en el Sprint 7** (con responsable por acción).
