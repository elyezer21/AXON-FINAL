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
| PB-09 | Creación de permiso granular y temporal | 8 | Justine | H3 | |
| PB-11 | Estados de permiso y revocación | 5 | Hernán | H3 | |
| PB-10 | Canje y vista profesional autorizada | 8 | Hernán | H4 | |
| PB-19 | Solicitud de ampliación de alcance (deseable) | 3 | _______ | H4 | |

**Puntos comprometidos:** 24 (21 sin PB-19). Velocidad observada: 21 (Sprint 2) y 26
(Sprint 3).

## Acciones de la retro anterior

Sugeridas por `/cerrar-sprint` en `SPRINT-3.md`; el equipo las confirma en la Retrospectiva.

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Dejar constancia de la revisión en persona de cada PR (quién revisó, en el cuerpo del PR) | Hernán | |
| 2 | Decidir P-16 antes de empezar H4 | Hernán | hecha (DEC-30, antes de H4) |
| 3 | Cerrar P-07, P-18, P-19 y P-20 con el PO | María | |
| 4 | Registrar Planning, Review y Retro con fecha y evidencia | María | |
| 5 | Empezar el montaje de Selenium (PB-15) | Andrés | |
| 6 | Probar en un teléfono real cada hito que tenga pantalla | _______ | |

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

**Qué hicimos · Qué nos costó · Qué haremos en el Sprint 5** (con responsable por acción).
