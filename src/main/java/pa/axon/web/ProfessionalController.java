package pa.axon.web;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * Pantalla de inicio del profesional: un campo y nada más. No existe, ni debe existir, una ruta
 * que busque o liste pacientes (RS-14). El canje real llega en H4.
 */
@Controller
public class ProfessionalController {

    @GetMapping("/pro/canjear")
    public String canjear() {
        return "pro/canjear";
    }
}
