# Registro de cambios de requisitos

Continúa la sección 2.12 del documento del Sprint 1, que llega hasta CR-12. Mismo formato, para
pegarlo tal cual en el documento de cada sprint.

**Qué cuenta como cambio:** tocar un requisito (RF, RNF, RS), una historia, un criterio de
aceptación, un caso de prueba o el alcance ya entregado. Una decisión de implementación que no
cambia nada de eso va solo en `DECISIONES.md`.

| ID | Fecha | Cambio | Motivo | Impacto | Sprint |
|---|---|---|---|---|---|
| CR-13 | 2026-09-24 | Se agregan dos casos de prueba de servicios: CP-15, adivinar la dirección de un documento devuelve 404; y CP-16, el generador nunca produce `I`, `O`, `0`, `1`, `5` ni `8` en diez mil códigos | RS-13 y RNF-06 se verificaban solo por inspección; al detallar los hitos se vio que ambos se pueden automatizar | Matriz de trazabilidad: RS-13 → CP-15, RNF-06 → CP-16. Métrica "casos de prueba definidos" pasa de 14 a 16 | 2 |
