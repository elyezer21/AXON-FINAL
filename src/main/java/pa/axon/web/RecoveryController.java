package pa.axon.web;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import pa.axon.domain.AccountRecoveryService;
import pa.axon.domain.Cedula;
import pa.axon.security.AxonUser;

/**
 * PB-28 · HU-16 · DEC-50: «¿Olvidaste tu clave?». Sin correo: la paciente usa el código de recuperación que
 * recibió al crear su cuenta. Desde su sesión puede generar uno nuevo en /cuenta/recuperacion. El mensaje de
 * error es el mismo si la cédula no existe, si el código no coincide o si la cédula está bloqueada (RS-14).
 */
@Controller
public class RecoveryController {

    private static final List<String> CAMPOS = List.of("cedula", "codigo", "clave", "claveConfirmar");
    private static final int MAX_BYTES_CLAVE = 72;

    private final AccountRecoveryService recuperacion;

    public RecoveryController(AccountRecoveryService recuperacion) {
        this.recuperacion = recuperacion;
    }

    @GetMapping("/recuperar")
    public String formulario(@AuthenticationPrincipal AxonUser user, Model model) {
        if (esPaciente(user)) {
            return "redirect:/cartilla";
        }
        model.addAttribute("form", new RecoveryForm());
        return "paciente/recuperar";
    }

    @PostMapping("/recuperar")
    public String recuperar(@AuthenticationPrincipal AxonUser user,
                            @Valid @ModelAttribute("form") RecoveryForm form, BindingResult result,
                            HttpServletRequest request, Model model) {
        if (esPaciente(user)) {
            return "redirect:/cartilla";
        }
        validarClave(form, result);
        List<String> errores = errores(result);
        if (!errores.isEmpty()) {
            model.addAttribute("errores", errores);
            return "paciente/recuperar";
        }
        Optional<String> nuevo = recuperacion.recuperar(form.getCedula(), form.getCodigo(), form.getClave(),
                request.getRemoteAddr());
        if (nuevo.isEmpty()) {
            model.addAttribute("noCoincide", true);
            return "paciente/recuperar";
        }
        model.addAttribute("codigoRecuperacion", nuevo.get());
        return "paciente/recuperar-listo";
    }

    /** Desde la sesión: explica el código y permite generar uno nuevo (el anterior deja de servir). */
    @GetMapping("/cuenta/recuperacion")
    public String cuenta() {
        return "paciente/cuenta-recuperacion";
    }

    @PostMapping("/cuenta/recuperacion")
    public String nuevoCodigo(@AuthenticationPrincipal AxonUser user, Model model) {
        recuperacion.emitirCodigo(user.getIdentifier())
                .ifPresent(codigo -> model.addAttribute("codigoRecuperacion", codigo));
        return "paciente/cuenta-recuperacion";
    }

    private static boolean esPaciente(AxonUser user) {
        return user != null && AxonUser.PACIENTE.equals(user.getRole());
    }

    private static void validarClave(RecoveryForm form, BindingResult result) {
        String clave = form.getClave();
        if (!result.hasFieldErrors("clave")) {
            if (clave.getBytes(StandardCharsets.UTF_8).length > MAX_BYTES_CLAVE) {
                result.rejectValue("clave", "Max", "La clave es demasiado larga.");
            } else if (Cedula.normalizar(clave).equals(form.getCedula())) {
                result.rejectValue("clave", "Cedula", "La clave no puede ser tu cédula.");
            }
        }
        if (!result.hasFieldErrors("clave") && !result.hasFieldErrors("claveConfirmar")
                && !clave.equals(form.getClaveConfirmar())) {
            result.rejectValue("claveConfirmar", "Igual", "Las dos claves no coinciden.");
        }
    }

    private static List<String> errores(BindingResult result) {
        List<String> mensajes = new ArrayList<>();
        for (String campo : CAMPOS) {
            List<FieldError> delCampo = result.getFieldErrors(campo);
            delCampo.stream()
                    .filter(e -> "NotBlank".equals(e.getCode()))
                    .findFirst()
                    .or(() -> delCampo.stream().findFirst())
                    .ifPresent(e -> mensajes.add(e.getDefaultMessage()));
        }
        return mensajes;
    }
}
