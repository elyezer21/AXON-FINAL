package pa.axon.web;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/**
 * Formulario de registro (UI.md, 01b). Las reglas son las propuestas de P-15, provisionales: cédula
 * provincia-tomo-asiento sin validar contra el Registro Civil y clave de al menos 8 caracteres. Las
 * reglas entre campos (confirmación, clave distinta de la cédula, tope de BCrypt) están en
 * {@link RegistrationController}.
 */
public class RegistrationForm {

    @NotBlank(message = "Falta tu cédula.")
    @Pattern(regexp = "(?:[1-9]|1[0-3])-\\d{1,4}-\\d{1,6}", message = "La cédula no tiene el formato 8-912-2043.")
    private String cedula;

    @NotBlank(message = "Falta tu nombre.")
    @Size(max = 120, message = "El nombre puede tener hasta 120 caracteres.")
    private String nombre;

    @NotBlank(message = "Falta tu clave.")
    @Size(min = 8, message = "La clave debe tener al menos 8 caracteres.")
    private String clave;

    @NotBlank(message = "Falta repetir tu clave.")
    private String claveConfirmar;

    public String getCedula() {
        return cedula;
    }

    // Cédula y nombre se recortan; la clave no, porque un espacio puede ser parte de ella.
    public void setCedula(String cedula) {
        this.cedula = cedula == null ? null : cedula.trim();
    }

    public String getNombre() {
        return nombre;
    }

    public void setNombre(String nombre) {
        this.nombre = nombre == null ? null : nombre.trim();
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
