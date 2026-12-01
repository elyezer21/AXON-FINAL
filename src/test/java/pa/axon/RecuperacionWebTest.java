package pa.axon;

import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.not;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.flash;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.Optional;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import pa.axon.config.SecurityConfig;
import pa.axon.domain.AccountRecoveryService;
import pa.axon.domain.ActivityService;
import pa.axon.domain.CartillaService;
import pa.axon.domain.ConsultaService;
import pa.axon.domain.EmergencyAccessService;
import pa.axon.domain.EmergencyDetailsService;
import pa.axon.domain.IdoneidadRepository;
import pa.axon.domain.PatientRegistrationService;
import pa.axon.domain.PatientRepository;
import pa.axon.domain.PermissionService;
import pa.axon.domain.ProfessionalRepository;
import pa.axon.security.AxonUser;
import pa.axon.security.LoginAttemptService;

/**
 * CP-22 (PB-28, HU-16, DEC-50): recuperación de cuenta con el código de recuperación. La pantalla nombra lo
 * que falta, da el mismo aviso si la cédula o el código no coinciden, y al cambiar la clave muestra el código
 * nuevo una sola vez. Al registrarse, el código llega al login como atributo flash.
 */
@WebMvcTest
@Import(SecurityConfig.class)
class RecuperacionWebTest {

    private static final String NUEVO = "NUEV-OCOD-IGO2";

    @Autowired
    MockMvc mvc;

    @MockitoBean PatientRepository patients;
    @MockitoBean ProfessionalRepository professionals;
    @MockitoBean AccountRecoveryService recuperacion;
    @MockitoBean IdoneidadRepository registroIdoneidad;
    @MockitoBean CartillaService cartilla;
    @MockitoBean PermissionService permisos;
    @MockitoBean ConsultaService consultas;
    @MockitoBean LoginAttemptService attempts;
    @MockitoBean ActivityService actividad;
    @MockitoBean EmergencyDetailsService datosEmergencia;
    @MockitoBean EmergencyAccessService accesoEmergencia;
    @MockitoBean PatientRegistrationService registro;

    AxonUser ana = AxonUser.patient(1L, "8-912-2043", "Ana Cedeño", "x");

    @Test
    void laPantallaPideCedulaCodigoYClaveNueva() throws Exception {
        mvc.perform(get("/recuperar"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"campo-codigo-recuperacion\"")))
                .andExpect(content().string(containsString("data-testid=\"boton-recuperar\"")));
    }

    @Test
    void loQueFaltaSeNombraUnoPorUnoYNoSeIntentaRecuperar() throws Exception {
        mvc.perform(post("/recuperar").with(csrf()))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("Falta tu cédula.")))
                .andExpect(content().string(containsString("Falta tu código de recuperación.")))
                .andExpect(content().string(containsString("Falta tu clave nueva.")));
        verify(recuperacion, never()).recuperar(any(), any(), any(), any());
    }

    @Test
    void siNoCoincideElAvisoEsGenericoYNoDiceSiLaCedulaExiste() throws Exception {
        when(recuperacion.recuperar(anyString(), anyString(), anyString(), any())).thenReturn(Optional.empty());
        mvc.perform(post("/recuperar").with(csrf()).param("cedula", "8-912-2043").param("codigo", "AAAA-BBBB-CCCC")
                        .param("clave", "clave-nueva-1").param("claveConfirmar", "clave-nueva-1"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("La cédula o el código de recuperación no coinciden.")))
                .andExpect(content().string(not(containsString("data-testid=\"codigo-recuperacion\""))));
    }

    @Test
    void siCoincideCambiaLaClaveYMuestraElCodigoNuevoUnaSolaVez() throws Exception {
        when(recuperacion.recuperar(eq("8-912-2043"), eq("AXON-RECU-2026"), eq("clave-nueva-1"), any()))
                .thenReturn(Optional.of(NUEVO));
        mvc.perform(post("/recuperar").with(csrf()).param("cedula", "8-912-2043").param("codigo", "AXON-RECU-2026")
                        .param("clave", "clave-nueva-1").param("claveConfirmar", "clave-nueva-1"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"pantalla-recuperada\"")))
                .andExpect(content().string(containsString(NUEVO)))
                .andExpect(content().string(not(containsString("clave-nueva-1"))));
    }

    @Test
    void laClaveNuevaNoPuedeSerLaCedulaNiDistintaDeSuConfirmacion() throws Exception {
        mvc.perform(post("/recuperar").with(csrf()).param("cedula", "8-912-2043").param("codigo", "AXON-RECU-2026")
                        .param("clave", "8-912-2043").param("claveConfirmar", "8-912-2043"))
                .andExpect(content().string(containsString("La clave no puede ser tu cédula.")));
        mvc.perform(post("/recuperar").with(csrf()).param("cedula", "8-912-2043").param("codigo", "AXON-RECU-2026")
                        .param("clave", "clave-nueva-1").param("claveConfirmar", "clave-nueva-2"))
                .andExpect(content().string(containsString("Las dos claves no coinciden.")));
        verify(recuperacion, never()).recuperar(any(), any(), any(), any());
    }

    @Test
    void alRegistrarseElCodigoDeRecuperacionLlegaAlLogin() throws Exception {
        when(registro.registrar(anyString(), anyString(), anyString())).thenReturn(PatientRegistrationService.Resultado.CREADA);
        when(recuperacion.emitirCodigo("9-123-4567")).thenReturn(Optional.of(NUEVO));
        mvc.perform(post("/registro").with(csrf()).param("cedula", "9-123-4567").param("nombre", "Prueba")
                        .param("clave", "clave-segura-1").param("claveConfirmar", "clave-segura-1"))
                .andExpect(redirectedUrl("/?registrada"))
                .andExpect(flash().attribute("codigoRecuperacion", NUEVO));
    }

    @Test
    void desdeSuSesionLaPacienteGeneraUnCodigoNuevo() throws Exception {
        mvc.perform(get("/cuenta/recuperacion").with(user(ana)))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"boton-nuevo-codigo-recuperacion\"")));
        when(recuperacion.emitirCodigo("8-912-2043")).thenReturn(Optional.of(NUEVO));
        mvc.perform(post("/cuenta/recuperacion").with(user(ana)).with(csrf()))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString(NUEVO)));
    }

    @Test
    void sinSesionLaPaginaDeLaCuentaNoSeAbre() throws Exception {
        mvc.perform(get("/cuenta/recuperacion")).andExpect(status().is3xxRedirection());
    }
}
