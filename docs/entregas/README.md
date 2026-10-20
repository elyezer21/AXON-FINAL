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

Hasta el Sprint 2 las facturas iban juntas: `sprint-2/factura/AXON_Facturas_Sprints_0-2.docx` tiene las de los
sprints 0, 1 y 2. Desde el Sprint 3 va una factura por sprint.
