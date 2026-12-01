package pa.axon.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import java.time.Instant;

/**
 * PB-29 · HU-17 · DEC-51 (antes P-04): una fila de la copia local del registro oficial de idoneidad
 * profesional. AXON no inventa idoneidades: solo consulta si el número está vigente.
 */
@Entity
@Table(name = "registro_idoneidad")
public class RegistroIdoneidad {

    public enum Estado { VIGENTE, SUSPENDIDA, VENCIDA }

    @Id
    @Column(name = "numero")
    private String numero;

    @Column(name = "nombre", nullable = false)
    private String nombre;

    @Column(name = "profesion", nullable = false)
    private String profesion;

    @Enumerated(EnumType.STRING)
    @Column(name = "estado", nullable = false)
    private Estado estado;

    @Column(name = "verificado_en", nullable = false)
    private Instant verificadoEn;

    protected RegistroIdoneidad() {
    }

    public RegistroIdoneidad(String numero, String nombre, String profesion, Estado estado, Instant verificadoEn) {
        this.numero = numero;
        this.nombre = nombre;
        this.profesion = profesion;
        this.estado = estado;
        this.verificadoEn = verificadoEn;
    }

    public String getNumero() {
        return numero;
    }

    public String getNombre() {
        return nombre;
    }

    public String getProfesion() {
        return profesion;
    }

    public Estado getEstado() {
        return estado;
    }

    public Instant getVerificadoEn() {
        return verificadoEn;
    }

    public boolean isVigente() {
        return estado == Estado.VIGENTE;
    }
}
