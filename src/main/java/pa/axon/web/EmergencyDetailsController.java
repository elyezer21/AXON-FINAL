package pa.axon.web;

import java.util.List;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import pa.axon.domain.EmergencyDetailsService;
import pa.axon.domain.EmergencyDetailsService.Datos;
import pa.axon.security.AxonUser;

/**
 * Configura información adicional de emergencia de la paciente autenticada.
 * La seguridad de /emergencia/** exige rol PACIENTE.
 */
@Controller
public class EmergencyDetailsController {
    private final EmergencyDetailsService servicio;

    public EmergencyDetailsController(EmergencyDetailsService servicio) {
        this.servicio = servicio;
    }

    @GetMapping("/emergencia/datos")
    public String datos(@AuthenticationPrincipal AxonUser user,
                        @RequestParam(name = "guardados", required = false) String guardados,
                        Model model) {
        return mostrar(model, servicio.datos(user.getId()), List.of(), guardados != null);
    }

    @PostMapping("/emergencia/datos")
    public String guardar(@AuthenticationPrincipal AxonUser user,
                          @RequestParam(name = "grupo", required = false) String grupo,
                          @RequestParam(name = "nombre", required = false) String nombre,
                          @RequestParam(name = "relacion", required = false) String relacion,
                          @RequestParam(name = "telefono", required = false) String telefono,
                          @RequestParam(name = "mostrarGrupo", defaultValue = "false") boolean mostrarGrupo,
                          @RequestParam(name = "mostrarContacto", defaultValue = "false") boolean mostrarContacto,
                          Model model) {
        Datos datos = new Datos(grupo, nombre, relacion, telefono, mostrarGrupo, mostrarContacto);
        List<String> errores = servicio.validar(datos);
        if (!errores.isEmpty()) {
            return mostrar(model, datos, errores, false);
        }
        servicio.guardar(user.getId(), datos);
        return "redirect:/emergencia/datos?guardados";
    }

    private String mostrar(Model model, Datos datos, List<String> errores, boolean guardados) {
        model.addAttribute("activo", "emergencia");
        model.addAttribute("datos", datos);
        model.addAttribute("grupos", EmergencyDetailsService.GRUPOS);
        model.addAttribute("relaciones", EmergencyDetailsService.RELACIONES);
        model.addAttribute("errores", errores);
        model.addAttribute("guardados", guardados);
        return "paciente/emergencia-datos";
    }
}
