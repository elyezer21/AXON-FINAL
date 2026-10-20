# Sprint 4

**Semana:** del 12 al 16 de octubre de 2026 · **Objetivo (DEC-23):** *la demo del
canje: la paciente comparte un código con el alcance y la vigencia que elige, el profesional lo canjea y
ve solo eso, y al revocarlo deja de verlo de inmediato (H3 y H4).*

`/cerrar-sprint` lee este archivo para armar las secciones del documento de entrega.

---

## Compromiso

Confirmado en la Planning del 12 de octubre: los cuatro PB de DEC-23, con PB-19. El reloj inyectable
quedó decidido al empezar H3 (DEC-28); antes de H4 hay que decidir P-16 (CR-15) y P-10. Si hay que
recortar, PB-19 sale primero (es deseable).

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-09 | Creación de permiso granular y temporal | 8 | Justine | H3 | hecho (falta Selenium) |
| PB-11 | Estados de permiso y revocación | 5 | Hernán | H3 | hecho (falta Selenium) |
| PB-10 | Canje y vista profesional autorizada | 8 | Hernán | H4 | hecho (falta Selenium) |
| PB-19 | Solicitud de ampliación de alcance (deseable) | 3 | _______ | H4 | hecho (falta Selenium) |

**Puntos comprometidos:** 24 (21 sin PB-19). Velocidad observada: 21 (Sprint 2) y 26
(Sprint 3).

## Acciones de la retro anterior

Sugeridas por `/cerrar-sprint` en `SPRINT-3.md`; el equipo las confirma en la Retrospectiva.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Dejar constancia de la revisión en persona de cada PR (quién revisó, en el cuerpo del PR) | Hernán | en parte: los PR #16 y #17 tienen la sección «Revisión», pero el nombre quedó en `_______` |
| 2 | Decidir P-16 antes de empezar H4 | Hernán | hecha (DEC-30, antes de H4) |
| 3 | Cerrar P-07, P-18, P-19 y P-20 con el PO | María | abierta: las cuatro siguen pendientes |
| 4 | Registrar Planning, Review y Retro con fecha y evidencia | María | en parte: las tres tienen fecha y la Planning su duración; falta la evidencia |
| 5 | Empezar el montaje de Selenium (PB-15) | Andrés | abierta: PB-15 sigue pendiente |
| 6 | Probar en un teléfono real cada hito que tenga pantalla | _______ | `_______`: H3 y H4 se probaron en tamaño de teléfono en el navegador; no consta un teléfono real |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-12 | Equipo (sesión conjunta, cuenta de Hernán) | PB-09, PB-11 (H3) | Compartir con categorías, vigencia y propósito, y lo que queda fuera; código del alfabeto de ESPEC con contador; lista de permisos con activo, vencido y revocado por marca y trazo; revocar con efecto inmediato. Crear y revocar quedan en la bitácora. Reloj inyectable (DEC-28) y textos de v4 (DEC-29) | `pb-09-permisos` | `mvn test -Dtest=CodigoGeneratorTest` en verde (CP-16); `mvn test`: 163 en verde. Contra Postgres: alcance `text[]`, 4 filas de bitácora, la base rechaza cambiarla, uno de 15 min sale vencido sin tocar la base. Guardián: APTO |
| 2026-10-14 | Equipo (sesión conjunta, cuenta de Hernán) | PB-10, PB-19 (H4) | Canje sin distinguir mayúsculas ni guion, ligado al profesional, con un mensaje para cada código que no sirve y tope de 10 fallos en 15 minutos; consulta solo con lo autorizado, aviso de que no es un expediente, tiempo restante y documento; se vacía sola al revocar o vencer; lo fuera del alcance se deniega y se puede pedir que lo agreguen. Resuelve P-16 y P-10 (DEC-30 a DEC-34) | `pb-10-canje` | `mvn test`: 216 en verde. Contra Postgres: el HTML de Medicamentos no trae nada de Laboratorios (curl y grep); ajeno, vencido e inválido con mensajes distintos; consulta, denegación y solicitud en la bitácora; revocar vació la consulta abierta sin recargar |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-12 | 1 h 30 min | _______ |
| Review | 2026-10-16 | _______ | _______ |
| Retrospectiva | 2026-10-16 | _______ | _______ |

## Review · 2026-10-16

Mostramos el recorrido completo en la app, con Ana y la Dra. Rivera (datos sintéticos):
1. Ana comparte Diagnósticos y Otros documentos por 2 horas y ve lo que queda fuera.
2. Dicta el código y la doctora lo canjea en minúsculas y sin guion. Antes probamos uno inventado, que da «Ese código no existe».
3. La doctora ve solo esas dos categorías, con el aviso de que no es un expediente y el tiempo restante. Abre un documento.
4. Pide Medicamentos y le sale la pantalla de fuera del alcance. Envía la solicitud y queda anotada.
5. Ana revoca desde Permisos y, sin recargar, la consulta de la doctora se vacía en menos de 6 segundos.

Capturas en `docs/entregas/sprint-4/capturas/` (las toma `scripts/entregas/capturar_sprint4.py`).

**Qué dijo el PO y la docente:** _______. **Cambios al backlog que salieron de la Review:** _______.

## Cierre · lo completa `/cerrar-sprint`

Cerrado el 2026-10-16 con todo el compromiso en `main` (PR #16 y #17, `6cfafde`).

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 4 de 4 (PB-09, PB-11, PB-10 y PB-19). Los cuatro quedan `hecho (falta Selenium)` (DEC-20) |
| Puntos completados (velocidad) | 24 de 24 comprometidos. Sprint 2: 21; Sprint 3: 26; promedio de los tres, 23.7 |
| Casos de prueba automatizados que pasan | 4 de 18 CP (CP-02, CP-15, CP-16 y CP-18, de servicios), dentro de 216 pruebas JUnit en verde sobre `main`. Selenium: 0; CP-08 a CP-11 llegan con H6 |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | Sin medir: ZAP entra con PB-16 (H10) |
| Cambios de requisitos registrados (CR) | Ninguno nuevo. CR-15 quedó cumplido en H4 (DEC-30) |
| Decisiones tomadas (DEC) | DEC-28 … DEC-34 (7). Resueltas P-16 y P-10; pendiente nueva: P-21 |

**Trazabilidad que cambió:** CP-16 pasa a automatizado (`CodigoGeneratorTest`). CP-08, CP-09, CP-10 y CP-11
tienen pruebas MockMvc y de servicios, pero su CP es Selenium (H6). PB-19 queda solo con la solicitud (DEC-33);
ampliar con el mismo código pasa a P-21.

**Evidencias que faltan capturar:** tablero del sprint; Planning Poker; acta o captura de la Review y de la
Retrospectiva; quién revisó los PR #16 y #17; la salida de `mvn test` (216 en verde); la prueba en un teléfono
real. Pipeline, Selenium y reporte de ZAP aún no existen (H6 y H10).

## Retrospectiva · 2026-10-16

*Propuesta de `/cerrar-sprint` a partir del registro de sesiones y de las decisiones. El equipo la confirma
o corrige; las acciones las decide el equipo.*

**Qué hicimos.** Cumplimos el objetivo completo: la demo del canje funciona de punta a punta, incluida la
consulta que se vacía sola al revocar (CR-15). Decidimos P-16 antes de empezar H4 (acción 2) y dejamos por
escrito las cinco decisiones del hito (DEC-30 a DEC-34). El guardián revisó los dos hitos: en H3 corregimos el
bloqueo al revocar y en H4, cuatro hallazgos antes del commit. El filtrado por alcance lo probamos contra
Postgres mirando el HTML, no solo la pantalla.

**Qué nos costó.**
- Selenium sigue sin empezar (acción 5): ahora esperan CP-01, 03, 04, 05, 06, 08, 09, 10, 11 y 17.
- Las pendientes del PO no se cerraron (P-07, P-18, P-19, P-20) y se sumó P-21.
- La revisión en persona se hizo, pero no quedó anotada en los PR (acción 1).
- Al tomar las capturas vimos que en la pantalla 18 el botón «Pedir que agregue …» se sale del recuadro en un
  teléfono de 375 px.
- No probamos en un teléfono real (acción 6).

**Qué haremos en el Sprint 5 (sugerencias).**

| # | Acción | Responsable |
|---|---|---|
| 1 | Anotar en el PR quién lo revisó, antes del merge | Hernán |
| 2 | Empezar PB-15 el primer día, con CP-08 a CP-11 primero | Andrés |
| 3 | Cerrar P-07, P-18, P-19, P-20 y P-21 con el PO | María y Tiphany |
| 4 | Arreglar el botón «Pedir que agregue …» de la pantalla 18 en teléfono | Hernán |
| 5 | Probar en un teléfono real cada hito que tenga pantalla | _______ |
| 6 | Guardar la evidencia de la Review y la Retro el mismo día | María |
