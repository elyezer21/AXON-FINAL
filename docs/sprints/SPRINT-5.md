# Sprint 5

**Semana:** del 19 al 23 de octubre de 2026 · **Objetivo (DEC-23, confirmado en la Planning):** *la paciente ve en Actividad quién
entró a su cartilla, qué vio y qué se le negó, y el pipeline corre las pruebas de cada cambio, Selenium incluido
(H5 y H6).*

`/cerrar-sprint` lo lee para armar las secciones del documento de entrega.

---

## Compromiso

Propuesta de DEC-23, confirmada en la Planning del 19 de octubre. PB-12 junta en un servicio las filas de bitácora
que H3 y H4 ya escriben. PB-15 empieza por CP-08 a CP-11.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-12 | Bitácora de actividad | 5 | Andrés | H5 | |
| PB-14 | Repositorio y pipeline de compilación y pruebas | 5 | Hernán | H6 | |
| PB-15 | Suite de pruebas de extremo a extremo con Selenium | 8 | Andrés | H6 | |

**Puntos comprometidos:** 18. Velocidad observada: 21 (Sprint 2), 26 (Sprint 3) y 24 (Sprint 4).

## Planning · 2026-10-19

- **Qué se comprometió:** H5 y H6 (PB-12, PB-14 y PB-15, 18 puntos). Por debajo de la velocidad de los dos sprints
  anteriores a propósito: la suite Selenium y el pipeline eran trabajo nuevo para el equipo y no se sabía cuánto
  costaría GitLab.
- **Orden:** primero H5, que es corta y deja lista la pantalla de Actividad que necesita CP-12; después H6, empezando
  por CP-08 a CP-11 (acción 2 de la retro anterior).
- **Antes del pipeline:** decidir P-11 (cómo llega el código de GitHub a GitLab). Hernán lo decidió el 20 (DEC-36).
- **Fuera del sprint:** H8, H9 y H10 (fase 2); la ampliación del permiso con el mismo código (P-21).

## Acciones de la retro anterior

Sugeridas por `/cerrar-sprint` en `SPRINT-4.md`; el equipo las confirma en la Retrospectiva.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Anotar en el PR quién lo revisó, antes del merge | Hernán | abierta: los PR de H5 y H6 todavía no se abren |
| 2 | Empezar PB-15 el primer día, con CP-08 a CP-11 primero | Andrés | en parte: PB-15 empezó el 20 (segundo día), después de H5, y cubrió todos los CP de fase 1 |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 con el PO | María y Tiphany | abierta: siguen pendientes; en el sprint se cerraron P-09 y P-11 (DEC-35, DEC-36) |
| 4 | Probar en un teléfono real cada hito que tenga pantalla | Equipo | hecha para H5: el equipo probó Actividad en un teléfono |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | María | pendiente: la Review y la Retro son el 23 |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-20 | Equipo | PB-12 / H5 | Actividad de la paciente: bitácora en orden con quién, qué y cuándo, marcas de v4 (DEC-35), sin nada que edite ni borre | `pb-12-bitacora` | PLAN H5 en verde; 227 pruebas; verificador y guardián: APTO; CP-12 Selenium en H6 |
| 2026-10-20 | Equipo | PB-14 y PB-15 / H6 | Suite Selenium de CP-01, 03, 04, 05, 06, 08, 09, 10, 11, 12 y 17 y pipeline de GitLab con espejo desde GitHub (DEC-36) | `pb-15-suite-selenium` | `mvn verify -Pe2e`: 227 + 28 pruebas en verde; pipeline de GitLab #2970181746 en verde (build, test, deploy-test, e2e) |
| 2026-10-20 | Equipo | PB-09 / H3 (arreglo) | Botón «Compartir mi cartilla» del menú en PC (heredaba el estilo del formulario) y 500 de `POST /compartir` sin propósito | `pb-09-arreglos-compartir` | 228 pruebas en verde; revisado a 1440 px y 375 px |
| 2026-10-20 | Equipo | PB-15 / H6 | Fuentes e iconos alojados en la app (DEC-10) y prueba del recorrido de aceptación de la fase 1 de principio a fin | `pb-15-suite-selenium` | recorrido en verde; ningún pedido a terceros en el login |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-19 | 1 h | acta en la sección «Planning» de este archivo |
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
