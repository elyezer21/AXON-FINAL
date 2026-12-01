package pa.axon;

import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.not;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.redirectedUrl;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import pa.axon.config.SecurityConfig;
import pa.axon.domain.ActivityService;
import pa.axon.domain.CartillaService;
import pa.axon.domain.EmergencyDetailsService;
import pa.axon.domain.EmergencyAccessService;
import pa.axon.domain.CartillaService.CartillaVista;
import pa.axon.domain.CartillaService.FichaConfig;
import pa.axon.domain.CartillaService.GrupoVista;
import pa.axon.domain.CartillaService.RegistroVista;
import pa.axon.domain.Category;
import pa.axon.domain.ConsultaService;
import pa.axon.domain.Patient;
import pa.axon.domain.PatientRegistrationService;
import pa.axon.domain.PatientRepository;
import pa.axon.domain.PermissionService;
import pa.axon.domain.Professional;
import pa.axon.domain.ProfessionalRepository;
import pa.axon.security.AccountType;
import pa.axon.security.AxonUser;
import pa.axon.security.LoginAttemptService;

/**
 * H1: las dos puertas y la regla que gobierna todo. Capa web con repositorios simulados: no
 * necesita la base, así que corre en cualquier máquina y en el CI.
 */
@WebMvcTest
@Import(SecurityConfig.class)
class AccessControlTest {

    private static final String CLAVE = "clave-de-prueba";

    @Autowired
    MockMvc mvc;

    @Autowired
    PasswordEncoder encoder;

    @MockitoBean
    PatientRepository patients;

    @MockitoBean
    ProfessionalRepository professionals;
    @MockitoBean pa.axon.domain.AccountRecoveryService recuperacionCuenta;
    @MockitoBean pa.axon.domain.IdoneidadRepository registroIdoneidad;

    @MockitoBean
    CartillaService cartilla;

    @MockitoBean
    PermissionService permisos;

    @MockitoBean
    ConsultaService consultas;

    @MockitoBean
    LoginAttemptService attempts;

    @MockitoBean
    PatientRegistrationService registration;

    @MockitoBean
    ActivityService actividad;

    @MockitoBean
    EmergencyDetailsService datosEmergencia;

    @MockitoBean
    EmergencyAccessService accesoEmergencia;

    AxonUser ana = AxonUser.patient(1L, "8-912-2043", "Ana Cedeño", "x");
    AxonUser rivera = AxonUser.professional(1L, "MED-4471", "Dra. Rivera", "Clínica del Este", "x");

    @BeforeEach
    void datos() {
        String hash = encoder.encode(CLAVE);
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.of(new Patient("8-912-2043", "Ana Cedeño", hash)));
        when(professionals.findByIdoneidad("MED-4471"))
                .thenReturn(Optional.of(new Professional("MED-4471", "Dra. Rivera", "Clínica del Este", hash)));
        when(registroIdoneidad.findById("MED-4471")).thenReturn(Optional.of(new pa.axon.domain.RegistroIdoneidad(
                "MED-4471", "Dra. Rivera", "Medicina general", pa.axon.domain.RegistroIdoneidad.Estado.VIGENTE,
                java.time.Instant.now())));
        // PB-29: Dr. Ortega tiene cuenta y la clave correcta, pero su idoneidad está suspendida.
        when(professionals.findByIdoneidad("MED-3105"))
                .thenReturn(Optional.of(new Professional("MED-3105", "Dr. Ortega", "Policlínica", hash)));
        when(registroIdoneidad.findById("MED-3105")).thenReturn(Optional.of(new pa.axon.domain.RegistroIdoneidad(
                "MED-3105", "Dr. Ortega", "Medicina general", pa.axon.domain.RegistroIdoneidad.Estado.SUSPENDIDA,
                java.time.Instant.now())));

        var dicho = new RegistroVista(1L, "Dolor lumbar recurrente", "", "mayo 2026 · Sin institución anotada", false, null);
        var conDoc = new RegistroVista(2L, "Losartán 50 mg", "", "enero 2026 · Clínica del Este", true, "PDF");
        when(cartilla.ficha(1L)).thenReturn(new FichaConfig(List.of(), ""));
        when(cartilla.deLaPaciente(1L)).thenReturn(new CartillaVista(2, "2 registros", List.of(
                new GrupoVista(Category.DIAGNOSTICOS, "1 registro", List.of(dicho)),
                new GrupoVista(Category.MEDICAMENTOS, "1 registro", List.of(conDoc)))));
    }

    @Test
    void saludResponde200ConLaVersion() throws Exception {
        mvc.perform(get("/salud")).andExpect(status().isOk()).andExpect(content().string("AXON 1.1.0"));
    }

    // CP-23 (PB-29, HU-17): con cuenta y clave correctas, una idoneidad suspendida no entra, y el aviso
    // es el mismo genérico de siempre.
    @Test
    void unaIdoneidadSuspendidaNoEntraAunqueLaClaveSeaCorrecta() throws Exception {
        mvc.perform(post("/pro/login").with(csrf()).param("idoneidad", "MED-3105").param("clave", CLAVE))
                .andExpect(redirectedUrl("/pro?error"));
        verify(attempts).record(eq(AccountType.PROFESIONAL), eq("MED-3105"), any(), eq("DisabledException"));
    }

    @Test
    void unaIdoneidadQueNoEstaEnElRegistroTampocoEntra() throws Exception {
        when(registroIdoneidad.findById("MED-4471")).thenReturn(Optional.empty());
        mvc.perform(post("/pro/login").with(csrf()).param("idoneidad", "MED-4471").param("clave", CLAVE))
                .andExpect(redirectedUrl("/pro?error"));
    }

    // PB-30 (DEC-52): COEP activo en las dos cadenas.
    @Test
    void lasRespuestasLlevanCoepRequireCorp() throws Exception {
        for (String ruta : List.of("/", "/pro", "/novedades")) {
            mvc.perform(get(ruta))
                    .andExpect(header().string("Cross-Origin-Embedder-Policy", "require-corp"));
        }
    }

    // PB-28: la recuperación es pública para quien no tiene sesión y el login la ofrece.
    @Test
    void elLoginOfreceRecuperarLaCuenta() throws Exception {
        mvc.perform(get("/"))
                .andExpect(content().string(containsString("href=\"/recuperar\" data-testid=\"enlace-recuperar\"")));
        mvc.perform(get("/recuperar")).andExpect(status().isOk());
        mvc.perform(get("/recuperar").with(user(rivera))).andExpect(status().isForbidden());
    }

    @Test
    void sinSesionLaCartillaRedirigeAlLoginYNoFiltraContenido() throws Exception {
        mvc.perform(get("/cartilla"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("http://localhost/"));
    }

    @Test
    void unProfesionalAutenticadoNoEntraALaCartilla() throws Exception {
        mvc.perform(get("/cartilla").with(user(rivera)))
                .andExpect(status().isForbidden())
                .andExpect(content().string(not(containsString("Losartán"))));
    }

    @Test
    void unPacienteAutenticadoNoEntraAlCanje() throws Exception {
        mvc.perform(get("/pro/canjear").with(user(ana))).andExpect(status().isForbidden());
    }

    @Test
    void sinSesionElCanjeRedirigeAlLoginProfesional() throws Exception {
        mvc.perform(get("/pro/canjear"))
                .andExpect(status().is3xxRedirection())
                .andExpect(redirectedUrl("http://localhost/pro"));
    }

    @Test
    void noExisteNingunaRutaQueBusqueOListePacientes() throws Exception {
        mvc.perform(get("/pro/pacientes").with(user(rivera))).andExpect(status().isNotFound());
        mvc.perform(get("/pacientes").with(user(ana))).andExpect(status().isForbidden());
    }

    @Test
    void credencialesMalasDanElMismoAvisoSeaCualSeaElDatoFallado() throws Exception {
        mvc.perform(post("/login").with(csrf()).param("cedula", "0-000-0000").param("clave", CLAVE))
                .andExpect(redirectedUrl("/?error"));
        mvc.perform(post("/login").with(csrf()).param("cedula", "8-912-2043").param("clave", "incorrecta"))
                .andExpect(redirectedUrl("/?error"));
    }

    @Test
    void cadaIntentoFallidoQuedaRegistradoConLaPuertaQueSeUso() throws Exception {
        mvc.perform(post("/login").with(csrf()).param("cedula", "8-912-2043").param("clave", "incorrecta"));
        mvc.perform(post("/pro/login").with(csrf()).param("idoneidad", "MED-0000").param("clave", CLAVE));
        verify(attempts).record(eq(AccountType.PACIENTE), eq("8-912-2043"), any(), eq("BadCredentialsException"));
        verify(attempts).record(eq(AccountType.PROFESIONAL), eq("MED-0000"), any(), eq("BadCredentialsException"));
    }

    @Test
    void unLoginCorrectoNoRegistraIntentoFallido() throws Exception {
        mvc.perform(post("/login").with(csrf()).param("cedula", "8-912-2043").param("clave", CLAVE));
        verifyNoInteractions(attempts);
    }

    @Test
    void elLoginProfesionalOfreceRegistrarseYElAvisoDiceQueEstaFueraDelAlcance() throws Exception {
        mvc.perform(get("/pro"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("data-testid=\"boton-registrarse\"")))
                .andExpect(content().string(containsString("data-testid=\"dialogo-fuera-de-alcance\"")))
                .andExpect(content().string(containsString("El registro está fuera del alcance")))
                .andExpect(content().string(containsString("verificación de la idoneidad")));
    }

    @Test
    void elLoginDelPacienteLlevaAlRegistroSinAvisoDeFueraDeAlcance() throws Exception {
        // DEC-16 reemplaza a DEC-12 para la paciente.
        mvc.perform(get("/"))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("href=\"/registro\" data-testid=\"boton-registrarse\"")))
                .andExpect(content().string(not(containsString("dialogo-fuera-de-alcance"))));
    }

    @Test
    void elAvisoDeRegistroNoVaDentroDelFormularioDeLogin() throws Exception {
        // El aviso va fuera del formulario de login y se cierra sin formulario HTTP.
        String html = mvc.perform(get("/pro")).andReturn().getResponse().getContentAsString();
        int cierreDelLogin = html.indexOf("</form>");
        org.junit.jupiter.api.Assertions.assertTrue(cierreDelLogin > 0 && cierreDelLogin < html.indexOf("<dialog"),
                "el <dialog> debe ir después de cerrar el formulario de login del profesional");
    }

    @Test
    void laCspBloqueaEstilosEnLinea() throws Exception {
        for (String ruta : List.of("/", "/pro", "/registro")) {
            mvc.perform(get(ruta))
                    .andExpect(status().isOk())
                    .andExpect(header().string("Content-Security-Policy", containsString("style-src 'self';")))
                    .andExpect(header().string("Content-Security-Policy", not(containsString("unsafe-inline"))));
        }
    }

    @Test
    void elDialogoInformativoNoContieneFormularioSinCsrf() throws Exception {
        mvc.perform(get("/pro"))
                .andExpect(status().isOk())
                .andExpect(content().string(not(containsString("method=\"dialog\""))))
                .andExpect(content().string(containsString("data-cerrar-dialogo")));
    }

    @Test
    void elScriptDelAvisoSeSirveSinSesion() throws Exception {
        mvc.perform(get("/js/axon.js")).andExpect(status().isOk());
    }

    @Test
    void laPantallaDeLoginNoDiceCualDeLosDosDatosFallo() throws Exception {
        mvc.perform(get("/").param("error", ""))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("La cédula o la clave no coinciden. Revisa los dos datos.")));
    }

    @Test
    void laPacienteEntraPorSuPuertaYAterrizaEnSuCartilla() throws Exception {
        mvc.perform(post("/login").with(csrf()).param("cedula", "8-912-2043").param("clave", CLAVE))
                .andExpect(redirectedUrl("/cartilla"));
    }

    @Test
    void laClaveDeUnaPacienteNoAbreLaPuertaDelProfesional() throws Exception {
        mvc.perform(post("/pro/login").with(csrf()).param("idoneidad", "8-912-2043").param("clave", CLAVE))
                .andExpect(redirectedUrl("/pro?error"));
    }

    @Test
    void laProfesionalEntraPorSuPuertaYAterrizaEnElCanje() throws Exception {
        mvc.perform(post("/pro/login").with(csrf()).param("idoneidad", "MED-4471").param("clave", CLAVE))
                .andExpect(redirectedUrl("/pro/canjear"));
    }

    @Test
    void laCartillaSeMuestraAgrupadaYConLaProcedenciaCorrecta() throws Exception {
        mvc.perform(get("/cartilla").with(user(ana)))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("Hola, Ana")))
                .andExpect(content().string(containsString("data-testid=\"grupo-diagnosticos\"")))
                .andExpect(content().string(containsString("data-testid=\"grupo-medicamentos\"")))
                .andExpect(content().string(containsString("data-procedencia=\"autodeclarado\"")))
                .andExpect(content().string(containsString("data-procedencia=\"con-documento\"")));
    }

    @Test
    void laVistaNuncaRecibeElHashDeLaClave() throws Exception {
        mvc.perform(get("/cartilla").with(user(ana)))
                .andExpect(org.springframework.test.web.servlet.result.MockMvcResultMatchers.model()
                        .attribute("usuario", org.hamcrest.Matchers.not(org.hamcrest.Matchers.instanceOf(AxonUser.class))));
    }

    @Test
    void lasDosCadenasMandanLasCabecerasQuePidioZap() throws Exception {
        // PB-16 (DEC-43): CSP sin scripts de terceros ni en línea, Permissions-Policy y aislamiento de origen.
        for (String ruta : List.of("/", "/pro", "/registro")) {
            mvc.perform(get(ruta))
                    .andExpect(header().string("Content-Security-Policy", SecurityConfig.CSP))
                    .andExpect(header().string("Permissions-Policy", SecurityConfig.PERMISSIONS))
                    .andExpect(header().string("Cross-Origin-Opener-Policy", "same-origin"))
                    .andExpect(header().string("Cross-Origin-Resource-Policy", "same-origin"));
        }
    }

    @Test
    void laNavegacionDelPacienteTieneSusCincoDestinos() throws Exception {
        for (String destino : List.of("/cartilla", "/compartir", "/permisos", "/emergencia", "/actividad")) {
            mvc.perform(get(destino).with(user(ana)))
                    .andExpect(status().isOk())
                    .andExpect(content().string(containsString("data-testid=\"nav-cartilla\"")))
                    .andExpect(content().string(containsString("data-testid=\"nav-compartir\"")))
                    .andExpect(content().string(containsString("data-testid=\"nav-permisos\"")))
                    .andExpect(content().string(containsString("data-testid=\"nav-emergencia\"")))
                    .andExpect(content().string(containsString("data-testid=\"nav-actividad\"")));
        }
    }

    @Test
    void lasFuentesSeSirvenSinSesionYNingunaPaginaLasPideAUnTercero() throws Exception {
        // DEC-10: el login también las usa, así que no pueden exigir sesión; y nada sale a Google Fonts.
        mvc.perform(get("/css/fuentes.css")).andExpect(status().isOk());
        mvc.perform(get("/fonts/figtree/_Xms-HUzqDCFdgfMm4S9DQ.woff2")).andExpect(status().isOk());
        for (String pagina : List.of("/", "/pro")) {
            mvc.perform(get(pagina))
                    .andExpect(content().string(containsString("/css/fuentes.css")))
                    .andExpect(content().string(not(containsString("fonts.googleapis.com"))));
        }
    }

    @Test
    void elProfesionalNoTieneBarraDeNavegacion() throws Exception {
        mvc.perform(get("/pro/canjear").with(user(rivera)))
                .andExpect(status().isOk())
                .andExpect(content().string(containsString("Dra. Rivera · MED-4471")))
                .andExpect(content().string(not(containsString("data-testid=\"nav-"))));
    }
}
