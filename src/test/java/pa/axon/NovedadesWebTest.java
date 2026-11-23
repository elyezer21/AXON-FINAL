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
 * PB-22 (Sprint 9, CP-19): la página de novedades es pública, cuenta el historial por sprint con el
 * Sprint 9 incluido, conserva la CSP estricta y no expone datos de pacientes.
 */
@WebMvcTest
@Import(SecurityConfig.class)
class NovedadesWebTest {

    @Autowired
    MockMvc mvc;

    @MockitoBean PatientRepository patients;
    @MockitoBean ProfessionalRepository professionals;
    @MockitoBean CartillaService cartilla;
    @MockitoBean PermissionService permisos;
    @MockitoBean ConsultaService consultas;
    @MockitoBean LoginAttemptService attempts;
    @MockitoBean ActivityService actividad;
    @MockitoBean EmergencyDetailsService datosEmergencia;
    @MockitoBean EmergencyAccessService accesoEmergencia;
    @MockitoBean PatientRegistrationService registro;

    @Test
    void sinSesionSeVeLaPaginaConElHistorialDeSprints() throws Exception {
        mvc.perform(get("/novedades"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"pantalla-novedades\"")))
                .andExpect(content().string(containsString("Sprint 9")))
                .andExpect(content().string(containsString("Amir Acevedo")))
                .andExpect(content().string(containsString("data-testid=\"reglas-acceso\"")));
    }

    @Test
    void conservaLaCspEstrictaSinEstilosEnLinea() throws Exception {
        mvc.perform(get("/novedades"))
                .andExpect(header().string("Content-Security-Policy", SecurityConfig.CSP))
                .andExpect(content().string(not(containsString("style=\""))))
                .andExpect(content().string(not(containsString("<style"))));
    }

    @Test
    void elLoginEnlazaLaPaginaDeNovedades() throws Exception {
        mvc.perform(get("/"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"enlace-novedades\"")));
    }

    @Test
    void unPacienteConSesionTambienPuedeVerla() throws Exception {
        AxonUser ana = AxonUser.patient(1L, "8-912-2043", "Ana Cedeño", "x");
        mvc.perform(get("/novedades").with(user(ana)))
                .andExpect(status().isOk())
                .andExpect(content().string(not(containsString("8-912-2043"))));
    }
}
