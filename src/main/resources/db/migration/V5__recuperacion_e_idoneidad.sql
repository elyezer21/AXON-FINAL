-- Sprint 10 · cierre de pendientes de fase posterior.

-- PB-28 (P-03 → DEC-50): recuperación de cuenta con un código de un solo uso. Solo se guarda su hash
-- BCrypt; el código se muestra una vez, al crear la cuenta o al generar uno nuevo.
ALTER TABLE paciente ADD COLUMN hash_recuperacion VARCHAR(100);

-- PB-29 (P-04 → DEC-51): copia local del registro oficial de idoneidad. Un profesional solo entra si
-- su número está VIGENTE. En producción la carga la institución; en dev la siembra DevDataSeeder.
CREATE TABLE registro_idoneidad (
    numero        VARCHAR(20)  PRIMARY KEY,
    nombre        VARCHAR(120) NOT NULL,
    profesion     VARCHAR(60)  NOT NULL,
    estado        VARCHAR(10)  NOT NULL CHECK (estado IN ('VIGENTE', 'SUSPENDIDA', 'VENCIDA')),
    verificado_en TIMESTAMPTZ  NOT NULL DEFAULT now()
);

-- La bitácora anota la recuperación de la cuenta como acción propia de la paciente.
ALTER TABLE bitacora DROP CONSTRAINT bitacora_tipo_evento_check;
ALTER TABLE bitacora ADD CONSTRAINT bitacora_tipo_evento_check CHECK (tipo_evento IN (
    'PERMISO_CREADO', 'PERMISO_CANJEADO', 'CONSULTA', 'CONSULTA_DENEGADA',
    'PERMISO_REVOCADO', 'EMERGENCIA', 'REGISTRO_ELIMINADO', 'SOLICITUD_AMPLIACION',
    'CLAVE_RECUPERADA'));
