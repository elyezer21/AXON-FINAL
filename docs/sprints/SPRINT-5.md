# Sprint 5

**Semana:** del 19 al 23 de octubre de 2026 · **Objetivo (propuesta, DEC-23):** *la paciente ve en Actividad quién
entró a su cartilla, qué vio y qué se le negó, y el pipeline corre las pruebas de cada cambio, Selenium incluido
(H5 y H6).*

`/cerrar-sprint` lo lee para armar las secciones del documento de entrega.

---

## Compromiso

Propuesta de DEC-23; la confirma la Planning. PB-12 junta en un servicio las filas de bitácora que H3 y H4 ya
escriben. PB-15 empieza por CP-08 a CP-11.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-12 | Bitácora de actividad | 5 | Andrés | H5 | |
| PB-14 | Repositorio y pipeline de compilación y pruebas | 5 | Hernán | H6 | |
| PB-15 | Suite de pruebas de extremo a extremo con Selenium | 8 | Andrés | H6 | |

**Puntos comprometidos:** 18, a confirmar en la Planning. Velocidad observada: 21 (Sprint 2), 26 (Sprint 3) y
24 (Sprint 4).

## Acciones de la retro anterior

Sugeridas por `/cerrar-sprint` en `SPRINT-4.md`; el equipo las confirma en la Retrospectiva.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Anotar en el PR quién lo revisó, antes del merge | Hernán | |
| 2 | Empezar PB-15 el primer día, con CP-08 a CP-11 primero | Andrés | |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 con el PO | María y Tiphany | |
| 4 | Probar en un teléfono real cada hito que tenga pantalla | _______ | |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | María | |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-20 | Equipo | PB-12 / H5 | Actividad de la paciente: bitácora en orden con quién, qué y cuándo, marcas de v4 (DEC-35), sin nada que edite ni borre | `pb-12-bitacora` | PLAN H5 en verde; 227 pruebas; verificador y guardián: APTO; CP-12 Selenium en H6 |
| 2026-10-20 | Equipo | PB-14 y PB-15 / H6 | Suite Selenium de CP-01, 03, 04, 05, 06, 08, 09, 10, 11, 12 y 17 y pipeline de GitLab con espejo desde GitHub (DEC-36) | `pb-15-suite-selenium` | `mvn verify -Pe2e`: 227 + 28 pruebas en verde; pipeline de GitLab #2970181746 en verde (build, test, deploy-test, e2e) |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | | | |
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

**Qué hicimos · Qué nos costó · Qué haremos en el Sprint 6** (con responsable por acción).
