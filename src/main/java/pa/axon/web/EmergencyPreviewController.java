package pa.axon.web;

import java.util.List;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import pa.axon.domain.CartillaService;
import pa.axon.domain.CartillaService.LineaUrgencias;
import pa.axon.domain.EmergencyDetailsService;
import pa.axon.domain.EmergencyDetailsService.Datos;
import pa.axon.security.AxonUser;

/**
 * Vista previa para el titular (PB-21). No es una apertura profesional:
 * no crea eventos de emergencia ni habilita acceso a la cartilla de otra paciente.
 * Nunca entrega al modelo los datos adicionales que no se hayan autorizado.
 */
@Controller
public class EmergencyPreviewController {

    private final CartillaService cartilla;
    private final EmergencyDetailsService detalles;

    public EmergencyPreviewController(CartillaService cartilla, EmergencyDetailsService detalles) {
        this.cartilla = cartilla;
        this.detalles = detalles;
    }

    public record ContactoVisible(String nombre, String relacion, String telefono) {
    }

    @GetMapping("/emergencia/vista")
    public String vista(@AuthenticationPrincipal AxonUser paciente,
                        @RequestParam(name = "guardada", required = false) String guardada,
                        Model model) {
        Long pacienteId = paciente.getId(); // Siempre sale de la sesión, nunca de la URL.
        List<LineaUrgencias> registros = cartilla.fichaParaUrgencias(pacienteId);
        Datos datos = detalles.datos(pacienteId);

        String grupoVisible = datos != null && datos.mostrarGrupo() ? datos.grupo() : null;
        ContactoVisible contactoVisible = null;
        if (datos != null && datos.mostrarContacto()
                && datos.nombre() != null && datos.telefono() != null) {
            contactoVisible = new ContactoVisible(datos.nombre(), datos.relacion(), datos.telefono());
        }

        model.addAttribute("activo", "emergencia");
        model.addAttribute("nombrePaciente", paciente.getNombre());
        model.addAttribute("registros", registros);
        model.addAttribute("grupoVisible", grupoVisible);
        model.addAttribute("contactoVisible", contactoVisible);
        model.addAttribute("vacia", registros.isEmpty() && grupoVisible == null && contactoVisible == null);
        model.addAttribute("guardada", guardada != null);
        return "paciente/emergencia-vista";
    }
}
