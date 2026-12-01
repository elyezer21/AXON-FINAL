package pa.axon;

import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.not;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import pa.axon.config.SecurityConfig;
import pa.axon.domain.ActivityService;
import pa.axon.domain.CartillaService;
import pa.axon.domain.ConsultaService;
import pa.axon.domain.EmergencyAccessService;
import pa.axon.domain.EmergencyDetailsService;
import pa.axon.domain.PatientRegistrationService;
import pa.axon.domain.PatientRepository;
import pa.axon.domain.PermissionService;
import pa.axon.domain.ProfessionalRepository;
import pa.axon.security.AxonUser;
import pa.axon.security.LoginAttemptService;

/**
 * PB-26 (Sprint 10, CP-20): la guía de uso es pública, explica el uso para paciente y profesional,
 * conserva la CSP estricta, no expone datos de pacientes y se enlaza desde el ingreso y las novedades.
 */
@WebMvcTest
@Import(SecurityConfig.class)
class AyudaWebTest {

    @Autowired
    MockMvc mvc;

    @MockitoBean PatientRepository patients;
    @MockitoBean ProfessionalRepository professionals;
    @MockitoBean pa.axon.domain.AccountRecoveryService recuperacionCuenta;
    @MockitoBean pa.axon.domain.IdoneidadRepository registroIdoneidad;
    @MockitoBean CartillaService cartilla;
    @MockitoBean PermissionService permisos;
    @MockitoBean ConsultaService consultas;
    @MockitoBean LoginAttemptService attempts;
    @MockitoBean ActivityService actividad;
    @MockitoBean EmergencyDetailsService datosEmergencia;
    @MockitoBean EmergencyAccessService accesoEmergencia;
    @MockitoBean PatientRegistrationService registro;

    @Test
    void sinSesionSeVeLaGuiaParaPacienteYProfesional() throws Exception {
        mvc.perform(get("/ayuda"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"pantalla-ayuda\"")))
                .andExpect(content().string(containsString("data-testid=\"ayuda-paciente\"")))
                .andExpect(content().string(containsString("data-testid=\"ayuda-profesional\"")))
                .andExpect(content().string(containsString("data-testid=\"ayuda-preguntas\"")));
    }

    @Test
    void conservaLaCspEstrictaSinEstilosEnLinea() throws Exception {
        mvc.perform(get("/ayuda"))
                .andExpect(header().string("Content-Security-Policy", SecurityConfig.CSP))
                .andExpect(content().string(not(containsString("style=\""))))
                .andExpect(content().string(not(containsString("<style"))));
    }

    @Test
    void elIngresoYLasNovedadesEnlazanLaGuia() throws Exception {
        mvc.perform(get("/")).andExpect(content().string(containsString("data-testid=\"enlace-ayuda\"")));
        mvc.perform(get("/novedades"))
                .andExpect(content().string(containsString("data-testid=\"enlace-a-ayuda\"")))
                .andExpect(content().string(containsString("data-testid=\"novedad-sprint-10\"")));
    }

    @Test
    void unPacienteConSesionLaVeSinSusDatos() throws Exception {
        AxonUser ana = AxonUser.patient(1L, "8-912-2043", "Ana Cedeño", "x");
        mvc.perform(get("/ayuda").with(user(ana)))
                .andExpect(status().isOk())
                .andExpect(content().string(not(containsString("8-912-2043"))));
    }
}