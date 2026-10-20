---
name: cerrar-sprint
description: Genera el material de cierre de un sprint de AXON para el documento de entrega (backlog, métricas, velocidad, trazabilidad, cambios, retro). Úsala cuando el usuario diga "cerremos el sprint", "prepara la entrega", "Sprint Review" o "retrospectiva".
---

# Cerrar sprint

Produce **tablas listas para pegar** en el docx del sprint, con la misma estructura del documento
del Sprint 1. No inventes datos: lo que no puedas comprobar va como `_______` y se dice.

1. **Fuentes, en este orden:** `docs/sprints/SPRINT-N.md`, `docs/BACKLOG.md`, `docs/CAMBIOS.md`,
   `docs/DECISIONES.md`, `git log --since=<inicio del sprint> --format="%h %an %s"` en `main`, y,
   si existen, los reportes de pruebas (`target/surefire-reports`, `target/failsafe-reports`) y de
   ZAP (`reportes/`). No abras el docx salvo que el usuario lo pida.
   Los commits y PR de ramas `varios-…` (y los PR #1 y #2, de antes del acuerdo) son tareas varias:
   no cuentan como PB, ni en velocidad, ni en trazabilidad (`docs/EQUIPO.md` §11).
2. **Backlog (2.10):** tabla PB con la columna Estado llena. Un PB es `hecho` solo si está en `main`
   y sus CP pasan.
3. **Métricas (3.7):** PB completados, puntos completados (velocidad), casos automatizados que
   pasan, hallazgos altos abiertos en ZAP, CR registrados. Compara con los puntos comprometidos.
4. **Trazabilidad (2.11):** filas que cambiaron este sprint (CP nuevos, PB reasignados).
5. **Cambios (2.12):** los CR del sprint, tal cual están en `CAMBIOS.md`.
6. **Evidencias:** lista de lo que el equipo debe capturar si falta: pipeline en verde, reporte de
   ZAP, ejecución de Selenium, tablero, Planning Poker.
7. **Retro (3.8):** propone "qué hicimos" y "qué nos costó" a partir del registro de sesiones y de
   las decisiones; las acciones del siguiente sprint las decide el equipo, tú solo sugieres.
8. Escribe el resultado en la sección "Cierre" de `SPRINT-N.md`, crea `SPRINT-(N+1).md` desde
   `_PLANTILLA.md`, y actualiza la columna Sprint de `BACKLOG.md`.
9. **Factura del sprint:** un archivo propio, `docs/entregas/sprint-N/factura/AXON_Factura_Sprint_N.docx`,
   con **solo** la factura de ese sprint y el formato de las anteriores (encabezado, partidas por área,
   horas por integrante, saldo del presupuesto, observación, nota y firma). Las horas van primero en el
   Registro de horas del Excel de costos (copia del sprint anterior como `AXON_Costos_Sprints_0-N.xlsx`, en
   la misma carpeta); se genera con `scripts/entregas/generar_factura.py` y un `factura_sprintN.json`, y el
   script toma las horas de ese Excel y el formato de `molde_factura.docx`. Si no
   hay horas anotadas, pídelas; si no las hay, el estimado se dice en la nota.
   Todos los entregables del sprint van en `docs/entregas/sprint-N/`, una subcarpeta por tipo
   (`documento`, `prototipo`, `factura`, `presentacion`, `capturas`; ver `docs/entregas/README.md`).
10. Ofrece correr `bash scripts/publicar.sh "versión Sprint N"` en simulación para actualizar el
   repo público. La publicación real (`--enviar`) solo con el sí explícito del usuario.
