# Registro de cambios de requisitos

Continúa la sección 2.12 del documento del Sprint 1, que llega hasta CR-12. Mismo formato, para
pegarlo tal cual en el documento de cada sprint.

**Qué cuenta como cambio:** tocar un requisito (RF, RNF, RS), una historia, un criterio de
aceptación, un caso de prueba o el alcance ya entregado. Una decisión de implementación que no
cambia nada de eso va solo en `DECISIONES.md`.

| ID | Fecha | Cambio | Motivo | Impacto | Sprint |
|---|---|---|---|---|---|
| CR-13 | 2026-09-24 | Se agregan dos casos de prueba de servicios: CP-15, adivinar la dirección de un documento devuelve 404; y CP-16, el generador nunca produce `I`, `O`, `0`, `1`, `5` ni `8` en diez mil códigos | RS-13 y RNF-06 se verificaban solo por inspección; al detallar los hitos se vio que ambos se pueden automatizar | Matriz de trazabilidad: RS-13 → CP-15, RNF-06 → CP-16. Métrica "casos de prueba definidos" pasa de 14 a 16 | 2 |
| CR-14 | 2026-09-29 | Se agrega el registro de cuenta del paciente: HU-13, RF-17, PB-20 (5 pts, provisional), hito H1b, CP-17 y CP-18. El profesional sigue sin registro | El Sprint 1 lo dejó fuera y las cuentas eran sembradas; sin él nadie puede probar la app con un usuario propio (DEC-16) | Matriz: RF-17 → HU-13 → CP-17, CP-18. HU pasa de 12 a 13, CP de 16 a 18, núcleo de 91 a 96 puntos, compromiso del Sprint 2 de 68 a 73. Toca ESPEC (RF-17, rutas, pantallas), CRITERIOS, PLAN (H1b), BACKLOG y UI. El docx del Sprint 1 no se reescribe; `/cerrar-sprint` lo refleja | 2 |
| CR-15 | 2026-10-05 | La vista de consulta del profesional se actualiza sola cuando el permiso se revoca o vence: deja de mostrar la cartilla sin que recargue | Demo en vivo con varios dispositivos (DEC-18, DEC-19); antes el profesional tenía que recargar | HU-09 suma el criterio 6 y CP-11 verifica además la vista abierta. Toca PLAN (H4 y paso 8 del recorrido). Mecanismo y texto en P-16. PB-10 puede subir de puntos en el Planning Poker | 3 |
| CR-16 | 2026-11-10 | Ampliación de HU-06 (ficha de emergencia): grupo sanguíneo/Rh, nombre de contacto, relación y teléfono, opcionales y configurables por la paciente | P-22 resuelta por la PO (DEC-47); el diseño incluye información que no existe en el modelo | Requiere almacenamiento separado de registros médicos, controles de privacidad, interfaz y pruebas; nuevo PB-21 por estimar. No cambia PB-18 (HU-12). | 7 (propuesto) |
| CR-17 | 2026-11-23 | Se agregan HU-14 (conocer AXON y sus cambios, `/novedades`) y HU-15 (guía de uso, `/ayuda`), RF-18 y RF-19, CP-19 y CP-20, y los PB-22 a PB-27 del cierre | El nuevo PO (DEC-48) pidió explicar el producto dentro de la app y dejarlo listo para que el cliente y cualquier equipo lo usen sin ayuda | Matriz: RF-18 → HU-14 → CP-19; RF-19 → HU-15 → CP-20. HU pasa de 13 a 15 y CP de 18 a 20. Toca ESPEC (RF y rutas), CRITERIOS, BACKLOG y SPRINT-9/10 | 9 y 10 |
