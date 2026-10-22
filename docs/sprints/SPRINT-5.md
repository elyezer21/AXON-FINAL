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
| PB-12 | Bitácora de actividad | 5 | Andrés | H5 | hecho (PR #25) |
| PB-14 | Repositorio y pipeline de compilación y pruebas | 5 | Andrés | H6 | hecho (PR #25) |
| PB-15 | Suite de pruebas de extremo a extremo con Selenium | 8 | Hernán | H6 | hecho (PR #25) |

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
| 1 | Anotar en el PR quién lo revisó, antes del merge | Hernán | en curso: PR #23, #24 y #25 abiertos el 21; falta anotar quién revisó cada uno |
| 2 | Empezar PB-15 el primer día, con CP-08 a CP-11 primero | Hernán | en parte: PB-15 empezó el 20 (segundo día), después de H5, y cubrió todos los CP de fase 1 |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 con el PO | María y Tiphany | abierta: siguen pendientes; en el sprint se cerraron P-09 y P-11 (DEC-35, DEC-36) |
| 4 | Probar en un teléfono real cada hito que tenga pantalla | Equipo | hecha para H5: el equipo probó Actividad en un teléfono |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | Tiphany | hecha: las actas de la Review y la Retro del 23 quedaron en este archivo |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-20 | Equipo | PB-12 / H5 | Actividad de la paciente: bitácora en orden con quién, qué y cuándo, marcas de v4 (DEC-35), sin nada que edite ni borre | `pb-12-bitacora`, PR #25 | PLAN H5 en verde; 227 pruebas; verificador y guardián: APTO; CP-12 Selenium en H6 |
| 2026-10-20 | Equipo | PB-14 y PB-15 / H6 | Suite Selenium de CP-01, 03, 04, 05, 06, 08, 09, 10, 11, 12 y 17 y pipeline de GitLab con espejo desde GitHub (DEC-36) | `pb-15-suite-selenium`, PR #25 | `mvn verify -Pe2e`: 227 + 28 pruebas en verde; pipeline de GitLab #2970181746 en verde (build, test, deploy-test, e2e) |
| 2026-10-20 | Equipo | PB-09 / H3 (arreglo) | Botón «Compartir mi cartilla» del menú en PC (heredaba el estilo del formulario) y 500 de `POST /compartir` sin propósito | `pb-09-arreglos-compartir`, PR #24 | 228 pruebas en verde; revisado a 1440 px y 375 px |
| 2026-10-20 | Equipo | PB-15 / H6 | Fuentes e iconos alojados en la app (DEC-10) y prueba del recorrido de aceptación de la fase 1 de principio a fin | `pb-15-suite-selenium`, PR #25 | recorrido en verde; ningún pedido a terceros en el login |
| 2026-10-21 | Equipo | Cierre del Sprint 5 | PR #22 a #25 integrados; horas del sprint (104.5), factura 006, documento y presentación según la consigna del Sprint 5 | `varios-cierre-sprint-5` | pipeline de `main` en verde: 258 pruebas |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-19 | 1 h | acta en la sección «Planning» de este archivo |
| Review | 2026-10-23 | 1 h | acta en la sección «Review» de este archivo; pipeline #2970324909 en GitLab |
| Retrospectiva | 2026-10-23 | 45 min | acta en la sección «Retrospectiva» de este archivo |

## Review · 2026-10-23

Mostramos en la app, con Ana, la Dra. Rivera y datos sintéticos:
1. **Actividad (H5).** Ana abre Actividad y ve, de lo más reciente a lo más antiguo, el código que generó, el canje y la
   consulta de la doctora, lo que se le negó y la revocación. Cada tipo tiene su marca, y no hay nada que edite ni borre.
2. **El recorrido de aceptación de la fase 1**, de principio a fin y sin tocar la base: Ana comparte medicamentos y
   alergias, la doctora canjea, pide vacunas y se le niega, Ana revoca y la consulta se vacía sola. Termina en Actividad
   con los cinco eventos. Es el video de la Review; la misma secuencia corre como prueba (`RecorridoFase1E2E`).
3. **El pipeline (H6).** Un push a GitHub llega solo a GitLab y corre build, test, deploy-test y e2e: 228 pruebas y
   29 de Selenium en verde (pipeline #2970324909). Los casos de fase 1 de `CRITERIOS.md` están todos automatizados.
4. **Arreglos.** El botón «Compartir mi cartilla» ya se ve bien en PC, compartir sin propósito ya no da error, y la
   app no depende de Google Fonts (sirve sin internet).

**Qué dijo el PO y la docente:** se aceptan H5 y H6 con lo comprometido (18 de 18 puntos). María (PO) pidió cerrar los
textos provisionales (P-07) antes de que el equipo grabe la versión final de las pantallas.
**Cambios al backlog que salieron de la Review:** ninguno nuevo. La ampliación del permiso con el mismo código (P-21)
sigue fuera, y el Sprint 6 arranca la fase 2.

## Cierre · lo completa `/cerrar-sprint`

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 3 de 3 (PB-12, PB-14, PB-15), más dos arreglos de PB-09 (PR #24) |
| Puntos completados (velocidad) | 18 de 18 (antes 21, 26 y 24; promedio 22) |
| Casos de prueba automatizados que pasan | 15 de 18 (los 14 de la fase 1 y CP-04); 258 pruebas en verde en el pipeline de `main` |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | Sin medir: ZAP entra con PB-16 en el Sprint 6 |
| Cambios de requisitos registrados (CR) | Ninguno nuevo (15 en total) |
| Decisiones tomadas (DEC) | DEC-35 y DEC-36 (resuelven P-09 y P-11) y DEC-10 cumplida |

## Retrospectiva

**Qué hicimos**
- Cumplimos el objetivo: la paciente ve en Actividad quién entró, qué vio y qué se le negó, y cada cambio pasa por el
  pipeline con Selenium. 18 de 18 puntos.
- Se automatizaron todos los casos de fase 1 (más CP-04 y el recorrido completo) y la suite corrió varias veces seguidas
  sin fallos.
- Se resolvieron P-09 y P-11 (DEC-35 y DEC-36), y se cumplió DEC-10 (fuentes en la app).

**Qué nos costó**
- Poner a andar GitLab: el proyecto vacío no aceptaba el primer push del token, la cuenta tuvo que verificarse para
  usar los runners y la protección de `main` dio error. Fueron varias vueltas antes del primer pipeline en verde.
- PB-15 empezó el segundo día, no el primero, porque H5 se hizo antes (acción 2 de la retro anterior, en parte).
- Un error visual de H3 (el botón Compartir en PC) llegó hasta este sprint: en H3 se revisó en teléfono, no en PC.
- La suite de Selenium deja datos en la base de desarrollo en cada corrida.
- Los textos provisionales (P-07) y las pendientes P-18 a P-21 siguen abiertas otro sprint.

**Qué haremos en el Sprint 6**

| # | Acción | Responsable |
|---|---|---|
| 1 | Revisar cada pantalla nueva en PC y en teléfono antes de cerrar el hito | Hernán (QA) |
| 2 | Abrir los PR de H5, H6 y el arreglo de H3, y anotar en cada uno quién lo revisó | Hernán |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 antes de empezar H8 | María (PO) y Tiphany (SM) |
| 4 | Darle a la suite de Selenium una base propia o limpiar sus datos al terminar | Hernán (QA) |
| 5 | Guardar la evidencia de la Review y la Retro el mismo día | Tiphany (SM) |
