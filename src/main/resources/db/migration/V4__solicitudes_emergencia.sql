-- PB-18 · DEC-45: registro de solicitudes de emergencia, tanto aceptadas como rechazadas.
-- No guarda la cédula consultada: no revela ni facilita enumeración de pacientes.
-- Diferente de la bitácora del paciente, que registra los accesos aceptados.
CREATE TABLE emergencia_solicitud (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    profesional_id  BIGINT NOT NULL REFERENCES profesional(id),
    origen          VARCHAR(45) NOT NULL,
    resultado       VARCHAR(16) NOT NULL CHECK (resultado IN ('ACEPTADA', 'RECHAZADA')),
    creado_en       TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX emergencia_solicitud_profesional_fecha
    ON emergencia_solicitud(profesional_id, creado_en DESC);
CREATE INDEX emergencia_solicitud_origen_fecha
    ON emergencia_solicitud(origen, creado_en DESC);

-- Solo inserción: nadie puede editar o eliminar un intento desde la aplicación.
CREATE TRIGGER emergencia_solicitud_sin_cambios
    BEFORE UPDATE OR DELETE ON emergencia_solicitud
    FOR EACH ROW EXECUTE FUNCTION intento_fallido_solo_insercion();
