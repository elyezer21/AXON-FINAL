# Entregas

Una carpeta por sprint y, dentro, una por tipo de entregable. Nada de esto se publica en el repo público.

```
sprint-N/
  documento/      el docx del sprint (AXON_Sprint_N_vX.docx)
  prototipo/      el recorrido por la app, en PDF y su docx
  factura/        la factura de ese sprint sola (AXON_Factura_Sprint_N.docx) y el Excel de costos al cierre
  presentacion/   la presentación de la revisión (.pptx)
  capturas/       las capturas de la app usadas en los documentos
```

Solo se crean las carpetas que el sprint necesita. Los documentos se generan con `scripts/entregas/` y el
procedimiento de cierre está en `/cerrar-sprint`.

Cada factura sale de `scripts/entregas/generar_factura.py`, con el formato de `molde_factura.docx` y su
`factura_sprintN.json`; las horas las lee del Registro de horas del Excel de costos. Las facturas 001 a 003 se
entregaron juntas el 1 de octubre y aquí están separadas, una en la carpeta de cada sprint. La 003 (Sprint 2) se
corrigió el 19 de octubre para sumar el esqueleto, el ingreso y el diseño de la aplicación, que no estaban cobrados.
