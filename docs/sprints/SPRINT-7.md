# Sprint 7

**Nueva fecha objetivo:** 12 de noviembre de 2026 (reprogramada por la PO; fecha original del 2 al 6 de noviembre) · **Objetivo (propuesta original):** *que urgencias pueda abrir la ficha de
emergencia con motivo y aviso a la paciente, y que el análisis de seguridad de cada cambio quede sin avisos medios.*

`/cerrar-sprint` lo lee para armar las secciones del documento de entrega.

---

## Compromiso

Plan reprogramado para el nuevo equipo. P-01 y P-02 fueron aprobadas por la docente (DEC-45 y DEC-46). La PO aprobó P-22 (DEC-47 y CR-16), y PB-21 se desarrolló como ampliación durante el Sprint 7 sin una estimación formal de puntos registrada. No se atribuye retrospectivamente una estimación ni responsables individuales.
La PWA de H10 quedó fuera del alcance (DEC-44): no es requisito y el MVP es web adaptable.

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-18 | Apertura de ficha de emergencia con motivo y aviso interno en Actividad; cédula exacta y protección contra enumeración | 8 | Por asignar | H9 | desarrollado y probado en rama `pb-18-acceso-emergencia`; PR #3 abierto, no integrado en `main` |
| PB-21 | Datos adicionales opcionales de emergencia (DEC-47, CR-16) | Por estimar | Por asignar | H9 | desarrollado y probado en rama `pb-21-datos-emergencia`; PR #2 abierto, no integrado en `main` |

**Puntos originalmente propuestos:** 8 de PB-18; PB-21 continúa sin estimación formal. Estos puntos no se registran como completados hasta cumplir la definición de `hecho` del backlog (integración y verificación en `main`). Velocidad observada: 21, 26, 24, 18 y 15 (promedio 20.8).

## Acciones de la retro anterior

Salen de la Retrospectiva del Sprint 6 (`SPRINT-6.md`).

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Registrar la aprobación docente de P-01 y P-02; revisar criterios de PB-18 | Sin asignar | decisiones aprobadas; funcionalidad desarrollada y probada en PR #3, pendiente de integrar |
| 2 | Estimar PB-21 y acordar alcance de los cuatro datos adicionales aprobados por la PO | Sin asignar | alcance aprobado e implementado en PR #2; estimación formal sigue pendiente, no se inventan puntos |
| 3 | Quitar los estilos en línea y la excepción `style-src 'unsafe-inline'` de la CSP que ZAP marca como medio | Sin asignar | |
| 4 | Darle a la suite de Selenium una base propia, y revisar las esperas de las pruebas de canje | Sin asignar | |
| 5 | Cerrar o descartar los defectos bajos que vienen del Sprint 5 | Sin asignar | |
| 6 | Anotar en cada PR quién lo revisó, al aprobarlo | Sin asignar | |

---

## Evidencia técnica conocida y traslado a Sprint 8

- PB-21: PR #2 (rama `pb-21-datos-emergencia`) implementa datos adicionales opcionales y vista previa de emergencia.
- PB-18: PR #3 (rama `pb-18-acceso-emergencia`, con base en la rama de PB-21) implementa apertura profesional con motivo, controles de intentos y evento en Actividad; incluye automatización Selenium CP-14.
- En el entorno local se reportaron 277 pruebas unitarias/de servicios y 35 pruebas Selenium satisfactorias. Son resultados de ejecuciones previas, no comprobaciones nuevas de la versión integrada en `main`.
- Pendiente para Sprint 8: revisión por otro integrante, integración de los PR #1, #2 y #3, nueva regresión, análisis OWASP ZAP actualizado y corrección de CSP; revisar aislamiento de base Selenium y defectos bajos.
- El escaneo de ZAP de Sprint 6 no valida automáticamente los cambios de Sprint 7. No afirmar 0 riesgos medios ni asignar velocidad definitiva del Sprint 7 hasta contar con evidencia de integración y cierre.

## Registro de sesiones

Una línea por sesión de trabajo, **agregada al final** (así no hay conflictos al fusionar).
La escribe `/cerrar-hito` o `/abrir-pr`; también a mano, con las horas de cada integrante en
`scripts/entregas/horas_sprint7.json`.

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|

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

**Qué hicimos · Qué nos costó · Qué haremos en el Sprint 8** (con responsable por acción).
