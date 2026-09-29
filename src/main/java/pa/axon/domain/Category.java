package pa.axon.domain;

/**
 * Las cinco categorías de la cartilla (ESPEC §2). El icono viene del diseño v4.
 */
public enum Category {
    DIAGNOSTICOS("Diagnósticos y antecedentes", "stethoscope", "diagnosticos"),
    MEDICAMENTOS("Medicamentos y alergias", "medication", "medicamentos"),
    LABORATORIOS("Laboratorios y estudios", "biotech", "laboratorios"),
    VACUNAS("Vacunas", "vaccines", "vacunas"),
    OTROS("Otros documentos", "folder", "otros");

    private final String label;
    private final String icon;
    private final String slug;

    Category(String label, String icon, String slug) {
        this.label = label;
        this.icon = icon;
        this.slug = slug;
    }

    public String getLabel() {
        return label;
    }

    public String getIcon() {
        return icon;
    }

    /** Nombre en minúsculas para los data-testid (grupo-medicamentos) y las clases de tono. */
    public String getSlug() {
        return slug;
    }
}
