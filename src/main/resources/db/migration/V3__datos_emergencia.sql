-- PB-21 / CR-16: datos opcionales específicos de la ficha de emergencia.
-- No se copian diagnósticos ni registros médicos: continúan en emergencia_item.
-- La visibilidad empieza en falso; solo una elección explícita podrá habilitarla.
CREATE TABLE emergencia_datos (
    id                    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    paciente_id           BIGINT NOT NULL UNIQUE REFERENCES paciente (id) ON DELETE CASCADE,
    grupo_sanguineo       VARCHAR(3) CHECK (grupo_sanguineo IN ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')),
    contacto_nombre       VARCHAR(120),
    contacto_relacion     VARCHAR(60),
    contacto_telefono     VARCHAR(30),
    mostrar_grupo         BOOLEAN NOT NULL DEFAULT FALSE,
    mostrar_contacto      BOOLEAN NOT NULL DEFAULT FALSE,
    actualizado_en        TIMESTAMPTZ NOT NULL DEFAULT now()
);
