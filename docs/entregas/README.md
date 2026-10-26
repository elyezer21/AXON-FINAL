# Entregas

Una carpeta por sprint y, dentro, una por tipo de entregable. Nada de esto se publica en el repo público.

```
sprint-N/
  documento/      el docx del sprint (AXON_Sprint_N_vX.docx)
  prototipo/      el recorrido por la app, en PDF y su docx
  factura/        la factura de ese sprint sola (AXON_Factura_Sprint_N.docx) y el Excel de costos al cierre
  presentacion/   la presentación de la revisión (.pptx; la del Sprint 1 solo existe en el PDF entregado)
  capturas/       las capturas de la app usadas en los documentos
```

Solo se crean las carpetas que el sprint necesita. Los documentos se generan con `scripts/entregas/` y el
procedimiento de cierre está en `/cerrar-sprint`.

Cada factura sale de `scripts/entregas/generar_factura.py`, con el formato de `molde_factura.docx` y su
`factura_sprintN.json`; las horas las lee del Registro de horas del Excel de costos. Las facturas 001 a 003 se
entregaron juntas el 1 de octubre y aquí están separadas, una en la carpeta de cada sprint. La 003 (Sprint 2) se
corrigió el 19 de octubre para sumar el esqueleto, el ingreso y el diseño de la aplicación, que no estaban cobrados.
El 20 de octubre se corrigieron la 004 y la 005: la 005 pasó a tener fecha del 20 (cobra los documentos de cierre, que
son de ese día, y va después de la 004), y las dos notas dicen que las horas son estimadas y que se anotan por sesión
desde el Sprint 5. El Excel del Sprint 4 tiene ahora su fila en Otros costos. Ese día también se corrigió, en las
cinco facturas y en los tres Excel, el reparto de horas entre integrantes: como casi todo se hizo en sesiones
conjuntas, en cada partida participan varios y el dueño de la tarea lleva un poco más; ninguna queda a nombre de una
sola persona. El total de cada partida y los montos no cambiaron. Las horas de cada sprint están en
`scripts/entregas/horas_sprintN.json`, y `anotar_horas.py` reemplaza las filas de un sprint que ya esté en el Excel.

El 20 de octubre también se intercambiaron los roles Scrum: María Ferrer es Product Owner (y sigue como developer de
la interfaz del paciente) y Tiphany Díaz es Scrum Master. Se cambió en los JSON de las cinco facturas, en Parámetros
de los tres Excel y en la tabla de roles de los documentos de los sprints 1 a 4, y se regeneraron las facturas. La
tarifa sigue al rol: María pasa a ₦120 por hora y Tiphany a ₦110, así que cambian los montos (la 005 queda en
₦11,380.00 y el saldo en ₦952,495.00); las horas no cambiaron.

Después se ajustaron las áreas: María queda solo como Product Owner (sus PB hechos siguen a su nombre), Justine
suma calidad a backend, Andrés pasa a seguridad, control de acceso y DevOps, y Hernán a QA (Developer (QA)). Se
cambió en los JSON de las facturas, en Parámetros de los Excel, en la tabla de roles de los documentos de los sprints
y en la factura de la presentación del Sprint 4. Las tarifas siguen iguales (PO ₦120, SM ₦110, Developer ₦100), así
que los montos no cambiaron.

La factura 006 (Sprint 5) es la primera con las horas tomadas del registro de sesiones del sprint (`horas_sprint5.json`), y el Excel `AXON_Costos_Sprints_0-5.xlsx` ya ocupa los seis sprints que tiene la hoja Resumen. La presentación del Sprint 5 sigue su consigna: MVP refinado, triple restricción como consultora, indicadores comparados con el Sprint 4 y presupuesto refinado.

La factura 007 (Sprint 6) es la primera sobre el Excel ampliado a diez sprints: `ampliar_costos.py` abrió las filas de los sprints 6 a 9 en Parámetros y rehízo la hoja Resumen con las mismas fórmulas, y `anotar_horas.py` y `generar_factura.py` ubican los sprints por sus encabezados, así que siguen sirviendo para los Excel anteriores. Las capturas del Sprint 6 usan una paciente sintética propia, Elena Vergara, con su propia nota de alergia marcada «SINTÉTICO».
Desde el Sprint 6 cada sprint cobra también sus gastos varios (electricidad, internet, suscripciones, transporte y alimentación de las sesiones, desgaste de equipos), prorrateados al sprint: van en el JSON de horas como `otros`, en la hoja Otros costos con el desglose en la nota, y en la factura como una sola fila «Gastos varios». `generar_factura.py` los suma al total y al saldo. La suscripción de Claude no se cobra.
