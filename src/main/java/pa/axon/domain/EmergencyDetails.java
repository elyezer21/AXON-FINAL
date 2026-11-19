package pa.axon.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

/**
 * PB-21: datos no médicos, opcionales y propios de la configuración de emergencia.
 * Los registros clínicos permanecen referenciados por EmergencyItem, sin duplicación.
 * El grupo sanguíneo es autodeclarado y no debe tratarse como verificado.
 */
@Entity
@Table(name = "emergencia_datos")
public class EmergencyDetails {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "paciente_id", nullable = false, unique = true)
    private Long patientId;

    @Column(name = "grupo_sanguineo", length = 3)
    private String bloodGroup;

    @Column(name = "contacto_nombre", length = 120)
    private String contactName;

    @Column(name = "contacto_relacion", length = 60)
    private String contactRelationship;

    @Column(name = "contacto_telefono", length = 30)
    private String contactPhone;

    @Column(name = "mostrar_grupo", nullable = false)
    private boolean shareBloodGroup;

    @Column(name = "mostrar_contacto", nullable = false)
    private boolean shareContact;

    protected EmergencyDetails() {
    }

    public EmergencyDetails(Long patientId) {
        this.patientId = patientId;
    }

    public Long getId() {
        return id;
    }

    public Long getPatientId() {
        return patientId;
    }

    public String getBloodGroup() {
        return bloodGroup;
    }

    public String getContactName() {
        return contactName;
    }

    public String getContactRelationship() {
        return contactRelationship;
    }

    public String getContactPhone() {
        return contactPhone;
    }

    public boolean isShareBloodGroup() {
        return shareBloodGroup;
    }

    public boolean isShareContact() {
        return shareContact;
    }

    public void update(String bloodGroup, String contactName, String contactRelationship,
                       String contactPhone, boolean shareBloodGroup, boolean shareContact) {
        this.bloodGroup = bloodGroup;
        this.contactName = contactName;
        this.contactRelationship = contactRelationship;
        this.contactPhone = contactPhone;
        this.shareBloodGroup = shareBloodGroup && bloodGroup != null && !bloodGroup.isBlank();
        this.shareContact = shareContact && contactName != null && !contactName.isBlank()
                && contactPhone != null && !contactPhone.isBlank();
    }
}
