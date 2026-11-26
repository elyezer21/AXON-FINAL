# Sprint 10 · Review final y cierre del proyecto (Semestral)

**Semana:** del 30 de noviembre al 4 de diciembre de 2026 (trabajo técnico adelantado el 23 de noviembre) ·
**Objetivo:** cerrar AXON como producto: Definición de Hecho completa, guía de uso dentro de la app, análisis de
seguridad final y versión 1.0 que cualquiera abre con doble clic.

**Equipo:** Amir Acevedo (PO), Yamar Camarena (SM), Gabriel Rivera (Full Stack), Elyezer Portillo (Dev y QA).

---

## Compromiso

| PB | Ítem | Pts | Responsable | Hito | Estado |
|---|---|---|---|---|---|
| PB-25 | Revisión cruzada de PB-18, PB-21, PB-22 y PB-26, y ZAP final en `main` | 3 | Gabriel + Elyezer | H12 | ZAP hecho; revisión lista para aprobar ([lista](SPRINT-10-REVISION-CRUZADA.md)) |
| PB-26 | Guía de uso en la app (`/ayuda`, HU-15, CP-20), documentación final y resumen ejecutivo | 3 | Elyezer + Yamar | H12 | hecho |
| PB-27 | Versión 1.0.0: ZIP portable publicado como release y demo ejecutiva | 2 | Gabriel + Amir | H12 | hecho (release `v1.0.0`) |

**Peso del sprint:** 8 puntos. Velocidad del equipo nuevo: S8 7 · S9 7 · S10 8.

## Verificación final (23 nov 2026, laptop del equipo, Windows)

| Verificación | Resultado |
|---|---|
| Pruebas JUnit y MockMvc | **287 / 287**, 0 fallos (279 heredadas + CP-19 + CP-20) |
| Selenium E2E aislado (`scripts/selenium-local.py`) | **35 / 35**, 0 fallos, con base PostgreSQL temporal |
| OWASP ZAP baseline sobre `main` (Docker, `ci/zap/reglas.conf`) | **0 altas · 0 medias · 1 baja (COEP) · 3 informativas**; 64 reglas pasan |
| Rendimiento (`scripts/medir-rendimiento.ps1`) | p95 < 40 ms en 6 pantallas (meta < 500 ms) |
| ZIP portable en carpeta limpia | abre, siembra datos y permite entrar a paciente y profesional |

## Presupuesto del sprint

Horas por rol: PO 26, SM 22, Full Stack 34, Dev y QA 34 (116 h). Nómina ₦79,100 + operativos 8 % ₦6,328 +
ganancia ₦25,572 = **₦111,000** (la factura del S10 se cierra a miles a pedido de la docente; la
ganancia absorbe el redondeo y queda cerca del 30 %). Sprint 9: **₦98,982** (ya facturado). Total del proyecto (S0–S10):
**₦468,552**, dentro del tope de ₦1,000,000 (reserva ₦531,448).

| Sprint | Factura (₦) | Base |
|---|---:|---|
| S0 | 5,815 | Factura real del equipo anterior (₦100–120/h) |
| S1 | 4,860 | Factura real |
| S2 | 13,045 | Factura real |
| S3 | 12,405 | Factura real |
| S4 | 11,380 | Factura real |
| S5 | 10,920 | Factura real |
| S6 | 7,903 | Factura real (₦7,785 mano de obra + ₦118 gastos) |
| S7 | 92,664 | Nómina por rol + 8 % + 30 % |
| S8 | 99,578 | Facturado |
| S9 | 98,982 | Facturado |
| S10 | 111,000 | Cerrada a miles |
| **Total** | **468,552** | |

## Ceremonias

| Ceremonia | Fecha | Evidencia |
|---|---|---|
| Planning | por confirmar | este archivo |
| Review final (Semestral) | 4 dic 2026 | presentación del Sprint 10 |
| Retrospectiva | por confirmar | presentación del Sprint 10 |

## Riesgos que quedan para producción

- COEP: aviso bajo; activarlo cuando se pruebe Safari/iOS con HTTPS.
- Prueba de carga con usuarios concurrentes (la medición actual es de un usuario).
- Fase posterior: recuperación de cuenta (P-03) y verificación de idoneidad contra registro oficial (P-04).
