package pa.axon.web;

import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.server.ResponseStatusException;
import pa.axon.domain.CartillaService;
import pa.axon.security.AxonUser;

/**
 * Pantallas del paciente. Solo la cartilla y su detalle leen datos por ahora; las demás son el
 * marco de navegación y se conectan en H3 a H5 (ver PLAN.md).
 */
@Controller
public class PatientController {

    private final CartillaService cartilla;

    public PatientController(CartillaService cartilla) {
        this.cartilla = cartilla;
    }

    @GetMapping("/cartilla")
    public String cartilla(@AuthenticationPrincipal AxonUser user, Model model) {
        model.addAttribute("activo", "cartilla");
        // El id sale de la sesión, nunca de un parámetro de la solicitud (RS-02).
        model.addAttribute("cartilla", cartilla.deLaPaciente(user.getId()));
        return "paciente/cartilla";
    }

    /**
     * 404 y no 403 cuando el registro es de otra paciente: un 403 confirmaría que existe (CP-02).
     * Un id que no es número no entra aquí y también termina en 404.
     */
    @GetMapping("/cartilla/{id:\\d{1,18}}")
    public String detalle(@AuthenticationPrincipal AxonUser user, @PathVariable Long id, Model model) {
        model.addAttribute("activo", "cartilla");
        model.addAttribute("registro", cartilla.detalle(user.getId(), id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND)));
        return "paciente/detalle";
    }

    @GetMapping("/compartir")
    public String compartir(Model model) {
        return pendiente(model, "compartir", "Compartir", "¿Qué le vas a mostrar?",
                "Marca solo lo que haga falta para esta consulta.", "H3");
    }

    @GetMapping("/permisos")
    public String permisos(Model model) {
        return pendiente(model, "permisos", "Permisos", "Quién puede ver tu cartilla",
                "Cada código que generaste y su estado ahora mismo.", "H3");
    }

    @GetMapping("/emergencia")
    public String emergencia(Model model) {
        return pendiente(model, "emergencia", "Emergencia", "Ficha de emergencia",
                "Si llegas a una urgencia y no puedes hablar, esto es lo único que un médico podrá ver, "
                        + "sin código de por medio. Lo eliges tú, línea por línea.", "H9");
    }

    @GetMapping("/actividad")
    public String actividad(Model model) {
        return pendiente(model, "actividad", "Actividad", "Quién vio qué, y cuándo",
                "No se puede editar ni borrar.", "H5");
    }

    private static String pendiente(Model model, String activo, String etiqueta, String titulo,
                                    String subtitulo, String hito) {
        model.addAttribute("activo", activo);
        model.addAttribute("etiqueta", etiqueta);
        model.addAttribute("titulo", titulo);
        model.addAttribute("subtitulo", subtitulo);
        model.addAttribute("hito", hito);
        return "paciente/pendiente";
    }
}
