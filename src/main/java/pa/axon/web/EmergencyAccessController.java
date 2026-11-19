package pa.axon.web;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import pa.axon.domain.EmergencyAccessService;
import pa.axon.domain.EmergencyAccessService.Respuesta;
import pa.axon.security.AxonUser;

/** PB-18: solo POST autenticado; no existe GET adivinable por id de paciente. */
@Controller
public class EmergencyAccessController {

    private final EmergencyAccessService emergencias;

    public EmergencyAccessController(EmergencyAccessService emergencias) {
        this.emergencias = emergencias;
    }

    @PostMapping("/pro/emergencia")
    public String abrir(@AuthenticationPrincipal AxonUser profesional,
                        @RequestParam(name = "cedula", required = false) String cedula,
                        @RequestParam(name = "motivo", required = false) String motivo,
                        @RequestParam(name = "otro", required = false) String otro,
                        @RequestParam(name = "confirmado", defaultValue = "false") boolean confirmado,
                        HttpServletRequest request, HttpServletResponse response, Model model) {
        // El navegador no debe cachear la pantalla con información médica.
        response.setHeader("Cache-Control", "no-store, private");
        response.setHeader("Pragma", "no-cache");

        Respuesta resultado = emergencias.abrir(profesional.getId(), cedula,
                confirmado ? motivo : null, otro, request.getRemoteAddr());
        if (!resultado.autorizada()) {
            model.addAttribute("error", resultado.error());
            // No devolver al HTML una cédula tecleada: ni siquiera la que no existe.
            return "pro/emergencia";
        }

        model.addAttribute("ficha", resultado.ficha());
        return "pro/emergencia-ficha";
    }
}
