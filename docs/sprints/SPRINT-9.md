# Sprint 9 · Transición completa de consultoría

**Semana:** del 23 al 29 de noviembre de 2026 · **Objetivo:** que el nuevo Product Owner (Amir Acevedo)
retome AXON sin perder calidad: cerrar lo pendiente del Sprint 8, medir el rendimiento y dejar el
producto explicado dentro de la propia aplicación.

**Equipo:** Amir Acevedo (Product Owner, nuevo), Yamar Camarena (Scrum Master), Gabriel Rivera
(Developer Full Stack), Elyezer Portillo (Developer y QA). María Ferrer deja el rol de PO al cierre del
Sprint 8 (DEC-48).

---

## Visión del nuevo Product Owner

Amir Acevedo no pidió funciones nuevas: decidió **continuar la línea de AXON** y priorizar lo que ya
estaba propuesto en los Sprints 7 y 8 para llegar al Sprint 10 con un producto cerrado, medido y
documentado (DEC-48). Prioridades, en orden:

1. Cerrar PB-18 y PB-21 según la Definición de Hecho: revisión cruzada y estimación de PB-21.
2. Medir el rendimiento de las pantallas principales (RNF sin evidencia hasta el Sprint 8).
3. Hacer visible para el cliente qué es AXON, cómo protege los datos y qué cambió en cada sprint.
4. Registrar las horas reales de cada sprint (acción de la retro del Sprint 8).
5. Preparar el cierre del Sprint 10.

## Compromiso

| PB | Ítem | Pts | Responsable | Hito | Estado al cierre |
|---|---|---|---|---|---|
| PB-21 | Estimación formal y revisión cruzada de los datos opcionales de emergencia | 5 | Gabriel + Elyezer | H9 | en revisión |
| PB-22 | Página pública "Acerca de AXON y novedades" (`/novedades`), CP-19 | 3 | Gabriel | H11 | hecho en rama `pb-22-sprint9-cierre` |
| PB-23 | Medición de rendimiento de pantallas principales (`scripts/medir-rendimiento.ps1`) | 2 | Elyezer | H11 | hecho en rama `pb-22-sprint9-cierre` |
| — | Registro de horas S7, S8 y S9 (`scripts/entregas/horas_sprint7/8/9.json`) | — | Yamar | — | hecho |

**Puntos comprometidos:** 10 (PB-21 5, PB-22 3, PB-23 2).

## Acciones de la retro anterior

| # | Acción | Responsable | Estado |
|---|---|---|---|
| 1 | Registrar las horas de cada integrante al final de cada daily | Yamar Camarena | hecho: archivos de horas S7–S9 |
| 2 | Estimar PB-21 en el refinamiento | Product Owner + equipo | hecho: 5 puntos (DEC-49) |

---

## Registro de sesiones

| Fecha | Quién | PB / Hito | Qué se hizo | Rama o PR | Verificación |
|---|---|---|---|---|---|
| 2026-11-23 | Equipo | Entorno | JDK 21, Maven 3.9.11 y PostgreSQL 17 portables en Windows; base `axon` local | — | `mvn test`: 279/279 en `main` |
| 2026-11-23 | Gabriel + Elyezer | PB-22 | Página `/novedades` pública, enlace desde el ingreso, estilos sin CSS en línea | `pb-22-sprint9-cierre` | CP-19: 4/4 (`NovedadesWebTest`) |
| 2026-11-23 | Elyezer | PB-23 | Script de rendimiento contra la app local con la paciente sintética | `pb-22-sprint9-cierre` | p95 < 40 ms en las 6 pantallas |

## Métricas de rendimiento (PB-23)

Medido el 23 nov 2026 en la laptop del equipo (Windows, perfil `dev`, PostgreSQL local), 50 pedidos por
pantalla con sesión de la paciente sintética. Meta (DEC-49): p95 < 500 ms.

| Pantalla | Mediana (ms) | p95 (ms) | Máx. (ms) | Cumple |
|---|---|---|---|---|
| Novedades | 17,1 | 20,4 | 32,4 | sí |
| Cartilla | 31,1 | 33,9 | 34,6 | sí |
| Compartir | 29,8 | 36,6 | 72,4 | sí |
| Permisos | 21,1 | 24,3 | 26,6 | sí |
| Actividad | 22,7 | 26,3 | 27,0 | sí |
| Emergencia | 31,6 | 35,8 | 40,4 | sí |

Es una medición local de un solo usuario, no una prueba de carga: sirve como línea base para comparar.

## Ceremonias

| Ceremonia | Fecha | Duración | Evidencia |
|---|---|---|---|
| Planning con el nuevo PO | 2026-11-23 | por confirmar | este archivo |
| Review | 2026-11-29 | por confirmar | presentación del Sprint 9 |
| Retrospectiva | 2026-11-29 | por confirmar | presentación del Sprint 9 |

## Cierre

| Métrica | Valor |
|---|---|
| PB completados / comprometidos | 2 hechos + 1 en revisión / 3 |
| Puntos completados (velocidad) | 5 de 10 (PB-21 queda en revisión cruzada) |
| Pruebas automatizadas | 283 JUnit/MockMvc (279 + 4 de CP-19); 35/35 Selenium re-ejecutadas el 23 nov sobre `main` |
| Hallazgos altos abiertos en OWASP ZAP | 0 (baseline del 23 nov: 0 altas, 0 medias, 1 baja) |
| Cambios de requisitos (CR) | 0 |
| Decisiones (DEC) | DEC-48, DEC-49 |

## Riesgos y deuda técnica para el Sprint 10

- COEP: aviso bajo residual hasta probar Safari/iOS con HTTPS.
- Visor PDF de Firefox con el visor integrado desactivado: limitación documentada.
- Selenium local en Windows requiere Python 3 y Chrome; el pipeline lo corre en CI.
- Fase posterior (fuera de alcance): recuperación de cuenta (P-03) y verificación de idoneidad (P-04).
