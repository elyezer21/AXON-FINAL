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
| PB-20 | Registro de cuenta del paciente (CR-14) | 5 | equipo | H1b | hecho (falta Selenium) |
| PB-07 | Vista de la cartilla | 5 | María | H2 | |
| PB-06 | Visor de documento | 5 | María | H2 | |
| PB-13 | Datos sintéticos de prueba (archivos de ejemplo) | 3 | Andrés | H1, H2 | |
| PB-05 | Carga de registro con documento | 8 | María | H7 | |

**Puntos:** 26, de los que 15 ya están hechos (H2 entró a `main` por el PR #9). Si H7 cierra antes del viernes,
se adelanta PB-09 (H3), sin comprometerlo. Pasan al Sprint 4: PB-09, PB-11, PB-10 y PB-19. Al Sprint 5:
PB-12, PB-14 y PB-15. PB-16 queda para la fase 2.

**Puntos del borrador:** 55, contando los 5 de PB-20. Es más de lo que entró en el Sprint 2 (21
puntos hechos). La Planning debería recortar con esa velocidad a la vista.

## Acciones de la retro anterior

La retro del Sprint 2 no quedó registrada. Se completa con `/cerrar-sprint` sobre `SPRINT-2.md`.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| | | | |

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
| Cambios de requisitos registrados (CR) | CR-15 |
| Decisiones tomadas (DEC) | DEC-17 … DEC-22 |

## Retrospectiva

*(al cierre)*
