package pa.axon.web;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import pa.axon.domain.Cedula;

/** PB-28 (HU-16): cédula, código de recuperación y la clave nueva dos veces. Mismas reglas de clave que el registro. */
public class RecoveryForm {

    @NotBlank(message = "Falta tu cédula.")
    @Pattern(regexp = Cedula.PATTERN, message = "La cédula no tiene el formato 8-912-2043.")
    private String cedula;

    @NotBlank(message = "Falta tu código de recuperación.")
    @Size(max = 20, message = "El código de recuperación tiene 12 caracteres.")
    private String codigo;

    @NotBlank(message = "Falta tu clave nueva.")
    @Size(min = 8, message = "La clave debe tener al menos 8 caracteres.")
    private String clave;

    @NotBlank(message = "Falta repetir tu clave nueva.")
    private String claveConfirmar;

    public String getCedula() {
        return cedula;
    }

    public void setCedula(String cedula) {
        this.cedula = Cedula.normalizar(cedula);
    }

    public String getCodigo() {
        return codigo;
    }

    public void setCodigo(String codigo) {
        this.codigo = codigo == null ? null : codigo.trim();
    }

    public String getClave() {
        return clave;
    }

    public void setClave(String clave) {
        this.clave = clave;
    }

    public String getClaveConfirmar() {
        return claveConfirmar;
    }

    public void setClaveConfirmar(String claveConfirmar) {
        this.claveConfirmar = claveConfirmar;
    }
}
