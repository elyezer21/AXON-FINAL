# Sprint 10 · Review final y cierre del proyecto (Semestral)

**Semana:** del 30 de noviembre al 4 de diciembre de 2026 · **Objetivo:** cerrar AXON como producto, sin nada
pendiente: Definición de Hecho completa, lo que era «fase posterior» hecho, guía de uso dentro de la app, análisis
de seguridad final y versión 1.1.0 que cualquiera abre con doble clic.

**Equipo:** Amir Acevedo (PO), Yamar Camarena (SM), Gabriel Rivera (Full Stack), Elyezer Portillo (Dev y QA).

---

## Compromiso

| PB | Ítem | Pts | Responsable | Hito | Estado |
|---|---|---|---|---|---|
| PB-25 | Revisión cruzada de PB-18, PB-21, PB-22, PB-26 y PB-28 a PB-30, y ZAP final en `main` | 3 | Gabriel + Elyezer | H12 | hecho ([lista](SPRINT-10-REVISION-CRUZADA.md)) |
| PB-26 | Guía de uso en la app (`/ayuda`, HU-15, CP-20), documentación final y resumen ejecutivo | 3 | Elyezer + Yamar | H12 | hecho |
| PB-27 | Versión final: ZIP portable publicado como release y demo ejecutiva | 2 | Gabriel + Amir | H12 | hecho (releases `v1.0.0` y `v1.1.0`) |
| PB-28 | Recuperación de cuenta con código de recuperación (HU-16, CP-22, DEC-50) | 3 | Elyezer + Gabriel | H12 | hecho |
| PB-29 | Idoneidad vigente al entrar como profesional (HU-17, CP-23, DEC-51) | 3 | Gabriel + Elyezer | H12 | hecho |
| PB-30 | COEP activo y PDF aparte (CP-24, DEC-52, DEC-53) | 1 | Elyezer | H12 | hecho |

**Peso del sprint:** 15 puntos. Velocidad del equipo nuevo: S8 7 · S9 7 · S10 15. El salto se debe a que el PO pidió
cerrar en este sprint lo que estaba como fase posterior (DEC-50 y DEC-51).

## Qué cambió del Sprint 7 al 10

- **Agregamos:** datos opcionales de emergencia (S7), apertura de urgencias con aviso (S7–S8), novedades y guía de uso
  (S9–S10), recuperación de cuenta e idoneidad vigente (S10), arranque con doble clic, Docker y ZIP portable (S9–S10).
- **Mejoramos:** CSP estricta, aviso CSRF y COEP; ZAP de 2 alertas medias (S6) a 0 altas, 0 medias y 0 bajas; pruebas de
  279 a 307 unitarias y web y de 35 a 38 Selenium; rendimiento medido (p95 < 50 ms); Lighthouse 100 en las cuatro categorías; PDF que se abre aparte.
- **Cambiamos:** integramos a `main` lo que estaba en ramas sueltas (PB-18 y PB-21); cerramos todas las decisiones
  pendientes (DEC-50 a DEC-55); registramos horas reales por rol en cada sprint.

## Verificación final (30 nov 2026, laptop del equipo, Windows)

| Verificación | Resultado |
|---|---|
| Pruebas JUnit y MockMvc | **307 / 307**, 0 fallos |
| Selenium E2E aislado (`scripts/selenium-local.py`) | **38 / 38**, 0 fallos, con base PostgreSQL temporal (incluye CP-21, CP-22 y CP-23) |
| OWASP ZAP baseline (Docker, `ci/zap/reglas.conf`) | **0 altas · 0 medias · 0 bajas · 3 informativas**; 65 reglas pasan (la de aislamiento Spectre/COEP, ahora en verde) |
| Rendimiento (`scripts/medir-rendimiento.ps1`, re-medido con v1.1.0) | p95 de 29.8 a 45.1 ms en 6 pantallas (meta < 500 ms) |
| App local (VS Code, `iniciar-axon.ps1`) | versión 1.1.0, migración V5 aplicada, registro de idoneidad y código de Ana sembrados |

### Evidencias de QA adicionales (1 dic 2026)

| Prueba | Resultado | Evidencia |
|---|---|---|
| Selenium visible (`--visible`, `AXON_E2E_EVIDENCIAS=1`) | 307 JUnit + **38 / 38** Selenium, 0 fallos; 50 capturas automáticas | `target/failsafe-reports/evidencias` |
| Cobertura JaCoCo 0.8.12 (`mvn test`) | líneas **93.6 %**, ramas 80.7 %, métodos 92.7 %, clases 100 % | `docs/evidencias/sprint10/cobertura/` |
| Lighthouse 12, escritorio (login, novedades, recuperar) | antes 67–69 rendimiento y 82–83 SEO; después **100 · 100 · 100 · 100** en las tres | `docs/evidencias/sprint10/lighthouse-antes/` y `lighthouse-despues/` |
| GitHub Actions (commit f55ccd3, se disparan en cada push a `main`) | «AXON · Regresión completa» 4 min 17 s y «AXON · Seguridad (OWASP ZAP)» 2 min 47 s, ambos **éxito** | pestaña Actions de AXON-FINAL |

Cambios por Lighthouse: fuente de íconos reducida de 3 MB a 62 KB (solo los 47 íconos que usa AXON), compresión gzip,
`meta description` y `robots.txt` que excluye las rutas privadas.

## Presupuesto del sprint

Horas planificadas por rol: PO 34, SM 31, Full Stack 50, Dev y QA 50 (165 h; `scripts/entregas/horas_sprint10.json`).
Nómina ₦112,200 + costos operativos 10 % ₦11,220 = costo ₦123,420; + ganancia ₦36,580 (≈ 30 % sobre el costo) =
**₦160,000**, monto entero a pedido de la docente. Los costos operativos suben del 8 % al 10 % por la entrega final (ensayos, impresión, pruebas en
varios navegadores, respaldo y release). Total del proyecto (S0–S10): **₦510,638**, dentro del tope de ₦1,000,000
(reserva ₦489,362).

| Sprint | Horas | Costos (₦) | Factura (₦) | Base |
|---|---:|---:|---:|---|
| S0 | 55 | 5,815 | 5,815 | Factura real del equipo anterior (₦100–120/h) |
| S1 | 45.5 | 4,860 | 4,860 | Factura real |
| S2 | 122.5 | 13,045 | 13,045 | Factura real |
| S3 | 116.5 | 12,405 | 12,405 | Factura real |
| S4 | 108.5 | 11,380 | 11,380 | Factura real |
| S5 | 104.5 | 10,920 | 10,920 | Factura real |
| S6 | 74.5 | 7,903 | 7,903 | Factura real (₦7,785 mano de obra + ₦118 gastos) |
| S7 | 96 | 66,000 | 92,664 | Registro de la docente |
| S8 | 96 | 66,000 | 92,664 | Registro de la docente |
| S9 | 104 | 76,140 | 98,982 | Registro de la docente |
| S10 | 165 | 123,420 | 160,000 | Nómina + 10 % + ganancia, monto entero |
| **Total** | **1,088** | **397,888** | **510,638** | Ganancia neta ₦112,750 |

## Ceremonias

| Ceremonia | Fecha | Evidencia |
|---|---|---|
| Planning | 30 nov 2026 | este archivo |
| Review final (Semestral) | 4 dic 2026 | presentación del Sprint 10 |
| Retrospectiva | 4 dic 2026 | presentación del Sprint 10 |

## Recomendaciones para producción (no son pendientes del MVP)

- HTTPS y prueba en Safari/iOS del COEP (DEC-52).
- Prueba de carga con usuarios concurrentes (la medición actual es de un usuario).
- Carga del registro de idoneidad desde la fuente oficial de la institución (DEC-51).
