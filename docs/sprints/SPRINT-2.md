# Sprint 2

**Semana:** del 21 al 25 de septiembre de 2026 (confirmar) · **Objetivo:** por definir en la
Planning. Borrador: *dejar funcionando el esqueleto, la identidad de paciente y profesional, y la
cartilla, con el repositorio y el pipeline en marcha.*

---

## Compromiso

Borrador a partir de la retro del Sprint 1 (3.8.3). **Pendiente de confirmar en la Planning**,
sobre todo PB-05 (ver `DECISIONES.md`, P-13). H0 va primero y lo hace una sola persona: sin él,
nadie puede trabajar en paralelo.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-01 | Base Spring Boot, navegación y roles | 3 | María | H0, H1 | |
| PB-04 | Modelo de datos y persistencia | 8 | Justine | H0, H1 | |
| PB-02 | Autenticación del paciente | 5 | Justine | H1 | |
| PB-20 | Registro de cuenta del paciente (CR-14) | 5 | equipo | H1b | en revisión |
| PB-03 | Autenticación del profesional | 5 | Hernán | H1 | |
| PB-07 | Vista de la cartilla | 5 | María | H2 | |
| PB-05 | Carga de registro con documento | 8 | María | H7 | |
| PB-09 | Creación de permiso | 8 | Justine | H3 | |
| PB-10 | Canje y vista profesional | 8 | Hernán | H4 | |
| PB-14 | Repositorio y pipeline | 5 | Hernán | H6 | |
| PB-16 | OWASP ZAP en el pipeline | 5 | Hernán | H10 | |
| PB-15 | Selenium: CP-01, CP-04 y CP-06 | 8 | Andrés | H6 | |

**Puntos comprometidos:** 73 en el borrador (68 + PB-20, CR-14). Es mucho para una semana sin velocidad conocida;
la Planning debería recortar. Propuesta de 24 puntos y hoja de ruta: `docs/EQUIPO.md` §5.

## Acciones de la retro anterior

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Validar con la docente el enfoque reformulado y la regla de acceso de emergencia | Tiphany | |
| 2 | Planning Poker sobre el backlog, con evidencia | María | |
| 3 | Aplicar la encuesta del Anexo A e incorporar resultados | Tiphany | |
| 4 | Construir la carga de registros y la vista de la cartilla | María y Justine | |
| 5 | Implementar la creación de permisos con alcance y vigencia | Justine | |
| 6 | Construir el canje y la vista profesional autorizada | Hernán | |
| 7 | Automatizar CP-01, CP-04 y CP-06 | Andrés | |
| 8 | Incorporar el arranque del ambiente y OWASP ZAP al pipeline | Hernán | |
| 9 | Medir la velocidad real y recalibrar | María | |

---

## Registro de sesiones

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-09-24 | Hernán | PB-14 | Repos privado y público, hooks de atribución, export filtrado, flujo agéntico por sprints, guía de herramientas. Se borra el prototipo y se renumeran los CP según el docx (CR-13) | `main` (commit inicial de organización) | hooks probados; `publicar.sh` en simulación |
| 2026-09-28 | Hernán | PB-01, PB-02, PB-03, PB-04 (H0, H1); PB-13 parcial | Esqueleto Spring Boot, esquema V1/V2, seguridad de dos roles, logins y marco de navegación con el diseño v4, cartilla real, botón de registro fuera de alcance, intentos fallidos en tabla propia. Decisiones DEC-09 a DEC-15 | `pb-01-esqueleto-y-login` (sin PR) | `mvn clean test`: 26 en verde; verificador de criterios y guardián de acceso sin bloqueos; probado en navegador; `psql dt` corrido por Hernán |
| 2026-10-05 | Equipo (sesión conjunta, cuenta de Hernán) | PB-20 (H1b) | Registro de cuenta del paciente: `/registro` con validación en servidor, BCrypt, mensaje neutro ante cédula repetida, sin abrir sesión, 403 al profesional. Reglas provisionales de P-15 (DEC-17). Además se decide la demo en vivo con hotspot (DEC-18) y que la consulta del profesional se vacíe sola al revocar (DEC-19, CR-15, P-16) | `pb-20-registro-paciente` (sin PR) | `mvn clean test`: 42 en verde; verificador de criterios: listo (CP-17 Selenium queda para H6); guardián: APTO con un REVISAR aceptado en DEC-17; probado contra Postgres en el 8081 |

---

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia |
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
| Cambios de requisitos registrados (CR) | CR-13 |
| Decisiones tomadas (DEC) | DEC-01 … DEC-06 |

## Retrospectiva

*(al cierre)*
