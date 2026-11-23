package pa.axon.web;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

/**
 * PB-22 (Sprint 9): página pública "Acerca de AXON y novedades". Cuenta qué es AXON, las reglas de acceso y
 * qué cambió en cada sprint, para que el cliente y cada nuevo Product Owner lo vean en la propia aplicación
 * (DEC-48). No muestra datos de pacientes: es texto fijo más la versión de la app.
 */
@Controller
public class NovedadesController {

    private final String version;

    public NovedadesController(@Value("${axon.version}") String version) {
        this.version = version;
    }

    @GetMapping("/novedades")
    public String novedades(Model model) {
        model.addAttribute("version", version);
        return "novedades";
    }

    /** PB-26 (Sprint 10): guía de uso para paciente y profesional, también pública y sin datos. */
    @GetMapping("/ayuda")
    public String ayuda(Model model) {
        model.addAttribute("version", version);
        return "ayuda";
    }
}
