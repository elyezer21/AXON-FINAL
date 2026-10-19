# Sprint 3

**Semana:** del 5 al 9 de octubre de 2026 · **Objetivo (DEC-23):** *mi cartilla es mía: la paciente
crea su cuenta, ve su cartilla, abre el documento original y agrega registros nuevos con una foto
(H1b, H2 y H7).*

`/cerrar-sprint` lee este archivo para armar las secciones del documento de entrega.

---

## Compromiso

Acordado el 2026-10-06 (DEC-23, resuelve P-13); la Planning lo confirma. Una historia completa para
la Review: H3 pasa al Sprint 4, junto con H4, porque un código que nadie canjea no se puede demostrar.
PB-13 es necesario para que los documentos sembrados de Ana carguen en la demo.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-20 | Registro de cuenta del paciente (CR-14) | 5 | equipo | H1b | hecho (falta Selenium): PR #6 y #10 |
| PB-07 | Vista de la cartilla | 5 | María | H2 | hecho (falta Selenium): PR #9 |
| PB-06 | Visor de documento | 5 | María | H2 | hecho (falta Selenium): PR #9 |
| PB-13 | Datos sintéticos de prueba (archivos de ejemplo) | 3 | Andrés | H1, H2 | hecho: PR #12 |
| PB-05 | Carga de registro con documento | 8 | María | H7 | hecho (falta Selenium): PR #13 |

**Puntos:** 26, de los que 15 ya están hechos (H2 entró a `main` por el PR #9). Si H7 cierra antes del viernes,
se adelanta PB-09 (H3), sin comprometerlo. Pasan al Sprint 4: PB-09, PB-11, PB-10 y PB-19. Al Sprint 5:
PB-12, PB-14 y PB-15. PB-16 queda para la fase 2.

**Puntos del borrador:** 55, contando los 5 de PB-20. Es más de lo que entró en el Sprint 2 (21
puntos hechos). La Planning debería recortar con esa velocidad a la vista.

## Acciones de la retro anterior

La retro del Sprint 2 no quedó registrada. A falta de ella, se lleva el estado de las acciones de la retro del
Sprint 1 (3.8.3), con lo que muestra el repositorio al 2026-10-07; lo que no consta en él va como `_______`.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Validar con la docente el enfoque reformulado y la regla de acceso de emergencia | Tiphany | _______ |
| 2 | Planning Poker sobre el backlog, con evidencia | María | _______ (los puntos siguen preliminares en `BACKLOG.md`) |
| 3 | Aplicar la encuesta del Anexo A e incorporar resultados | Tiphany | _______ |
| 4 | Construir la carga de registros y la vista de la cartilla | María y Justine | hecho en el Sprint 3 (PB-07, PB-06, PB-05) |
| 5 | Implementar la creación de permisos con alcance y vigencia | Justine | pasa al Sprint 4 (PB-09, DEC-23) |
| 6 | Construir el canje y la vista profesional autorizada | Hernán | pasa al Sprint 4 (PB-10, DEC-23) |
| 7 | Automatizar CP-01, CP-04 y CP-06 | Andrés | pendiente: Selenium en H6 (DEC-20); CP-02, CP-15 y CP-18 ya son automáticos (servicios) |
| 8 | Incorporar el arranque del ambiente y OWASP ZAP al pipeline | Hernán | pendiente (H6 y H10; P-11 sin decidir) |
| 9 | Medir la velocidad real y recalibrar | María | medida: 21 puntos en el Sprint 2 y 26 en el Sprint 3; falta recalibrar en el Planning Poker |

---

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-10-05 | Equipo (sesión conjunta, cuenta de Hernán) | PB-20 (H1b) | Registro de cuenta del paciente: `/registro` con validación en servidor, BCrypt, mensaje neutro ante cédula repetida, sin abrir sesión, 403 al profesional. Reglas provisionales de P-15 (DEC-17). Además se decide la demo en vivo con hotspot (DEC-18) y que la consulta del profesional se vacíe sola al revocar (DEC-19, CR-15, P-16) | `pb-20-registro-paciente`, PR #6 (en `main` el 05/10) | `mvn clean test`: 42 en verde, también sobre `main`; verificador de criterios: listo (CP-17 Selenium queda para H6); guardián: APTO con un REVISAR aceptado en DEC-17; probado contra Postgres en el 8081 |
| 2026-10-06 | Equipo (sesión conjunta, cuenta de Hernán) | PB-07, PB-06 (H2) | Cartilla con detalle `/cartilla/{id}`, `/documento/{uuid}` solo para la dueña (ajeno, inexistente o borrado: 404; solo PDF e imágenes, con sandbox) y visor con cargando, error con reintento y sin documento. El sembrado copia `semilla/` al almacén; los archivos siguen pendientes de PB-13. DEC-21, DEC-22; P-17 nueva y P-08 provisional para María | `pb-07-cartilla`, PR #9 (en `main` el 06/10) | `mvn test`: 62 en verde; verificación de `PLAN.md` contra Postgres (7 registros en 5 grupos, 404 ajeno y adivinado, error al borrar el archivo); verificador: listo (CP-05 y CP-06 Selenium en H6); guardián: APTO, IMPORTANTE de tipos MIME y MENOR de consulta por dueña corregidos |
| 2026-10-06 | Equipo (sesión conjunta, cuenta de Hernán) | PB-20 (arreglo) | La cédula del registro y del login acepta todas las variantes panameñas (`E`, `N`, `PE`, provincias 1 a 13 con `AV` o `PI`) y se normaliza a mayúsculas, así que `pe-8-1234` y `PE-8-1234` son la misma cuenta. DEC-24 resuelve la parte de cédula de P-15 | `pb-20-formato-cedula` | `mvn test`: 90 en verde (24 de `CedulaTest`); guardián: APTO, su MENOR (intentos fallidos con la cédula normalizada) corregido; contra Postgres se registraron `pe-8-4321`, `1PI-12-345` y `E-8-123456`, entraron en minúsculas y `14-1-1` se rechazó |
| 2026-10-07 | Equipo (sesión conjunta, cuenta de Hernán) | PB-13 (H1, H2) | Archivos de ejemplo de ESPEC §8 en `semilla/` (3 JPG y 2 PDF con marca «SINTÉTICO», generados por `scripts/GenerarSemilla.java`). El sembrado de `dev` queda como mecanismo definitivo en lugar de Flyway y repone los archivos que falten en una base ya sembrada (DEC-25) | `pb-13-datos-sinteticos` | `mvn clean test`: 96 en verde, 98 tras corregir lo del guardián; en la app, 7 registros en 5 grupos, los 5 documentos idénticos a `semilla/`, 404 adivinado y ajeno, error al borrar el archivo y reposición al reiniciar; verificador: listo; guardián: APTO, REVISAR de path traversal en `sample()` corregido |
| 2026-10-07 | Equipo (sesión conjunta, cuenta de Hernán) | PB-05 (H7) | Agregar un registro en `/cartilla/nuevo` con el diseño v4: foto con `capture="environment"` u «otro archivo» (galería, archivos o PDF, DEC-27), lo que falta listado por su nombre y en orden, y botón «Guardar con/sin documento». Tipo por contenido (JPG, PNG, WebP o PDF), uno por registro, hasta 10 MB, guardado por UUID (DEC-26). P-18, P-19 y P-20 nuevas; textos de H7 en P-07 | `pb-05-agregar-registro` | `mvn clean test`: 122 en verde, 130 tras corregir lo del guardián; contra Postgres, foto, PDF e imagen de galería «con documento» y abiertas en el visor, sin documento «autodeclarado», HTML disfrazado rechazado, aviso de 10 MB; en un iPhone real, cámara, galería y campo de fecha (corregido); verificador: listo (CP-04 y CP-05 Selenium en H6); guardián: APTO, sus dos REVISAR (borrado del archivo con commit dudoso, caracteres de control y rango de fecha) corregidos |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia (captura, acta, enlace) |
|---|---|---|---|
| Planning | 2026-10-06 (compromiso por DEC-23) | _______ | _______ |
| Review | _______ | _______ | _______ |
| Retrospectiva | _______ | _______ | _______ |

## Cierre · lo completa `/cerrar-sprint`

Cerrado el 2026-10-07 con todo el compromiso en `main` (`141d12e`).

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 5 de 5 (PB-20, PB-07, PB-06, PB-13 y PB-05). Cuatro quedan `hecho (falta Selenium)` (DEC-20) |
| Puntos completados (velocidad) | 26 de 26 comprometidos. En el Sprint 2 fueron 21. Los 5 de PB-20 siguen provisionales |
| Casos de prueba automatizados que pasan | 3 de 18 CP (CP-02, CP-15 y CP-18, de servicios), dentro de 130 pruebas JUnit en verde sobre `main`. Selenium: 0, llega con H6 |
| Hallazgos de riesgo alto abiertos en OWASP ZAP | Sin medir: ZAP entra con PB-16 (H10) |
| Cambios de requisitos registrados (CR) | CR-15 |
| Decisiones tomadas (DEC) | DEC-17 … DEC-27 (11). Pendientes nuevas: P-16 … P-20 |

**Evidencias que faltan capturar:** tablero del sprint; Planning Poker; fecha y acta de Review y
Retrospectiva; pantallas de la app real (registro, cartilla, detalle con foto y con PDF, sin documento,
agregar con la lista de lo que falta, en teléfono); los PR #6, #9, #10, #12 y #13 en GitHub; la salida de
`mvn test` (130 en verde). Pipeline, Selenium y reporte de ZAP aún no existen (H6 y H10).

## Retrospectiva

*Propuesta de `/cerrar-sprint` a partir del registro de sesiones y de las decisiones. El equipo la confirma
o corrige; las acciones las decide el equipo.*

**Qué hicimos.** El objetivo se cumplió completo: la paciente crea su cuenta, ve su cartilla agrupada,
abre el documento original dentro del registro y agrega registros nuevos con foto, imagen de la galería o
PDF. Cada hito cerró con su verificación, el verificador de criterios y el guardián de acceso: sus
hallazgos se corrigieron antes del merge (seis) o se aceptaron con una decisión (uno, DEC-17). Se probó contra Postgres y en un iPhone
real. Se reordenó la hoja de ruta para mostrar una historia completa por Review (DEC-23). El equipo
trabajó en sesiones conjuntas con la cuenta de Hernán y revisó cada PR en persona; por eso GitHub los
muestra sin aprobación registrada.

**Qué nos costó.**
- Se acumulan CP de Selenium sin automatizar (CP-01, 03, 04, 05, 06, 17) y decisiones provisionales que
  esperan al PO y a María (P-07, P-15, P-18, P-19, P-20).
- La regla de la cédula se rehízo (DEC-17 → DEC-24) y un defecto del campo de fecha en iPhone solo
  apareció al probar en el teléfono.
- La retro del Sprint 2 y las ceremonias no quedaron registradas.

**Qué haremos en el Sprint 4 (sugerencias).**

| # | Acción | Responsable |
|---|---|---|
| 1 | Dejar constancia de la revisión en persona de cada PR (quién revisó, en el cuerpo del PR) | Hernán |
| 2 | Decidir P-16 (cómo se entera la vista del profesional de la revocación) antes de empezar H4 | Hernán |
| 3 | Cerrar P-07, P-18, P-19 y P-20 con el PO | María |
| 4 | Registrar Planning, Review y Retro con fecha y evidencia | María |
| 5 | Empezar el montaje de Selenium (PB-15) para no acumular más CP | Andrés |
| 6 | Probar en un teléfono real cada hito que tenga pantalla | _______ |
