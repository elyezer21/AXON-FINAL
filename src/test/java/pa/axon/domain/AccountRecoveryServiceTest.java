package pa.axon.domain;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneId;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import pa.axon.security.AccountType;
import pa.axon.security.LoginAttemptService;

/** CP-22 (PB-28, DEC-50): reglas de la recuperación de cuenta, a nivel de servicio. */
class AccountRecoveryServiceTest {

    private final PasswordEncoder encoder = new BCryptPasswordEncoder(4);
    private final PatientRepository patients = mock(PatientRepository.class);
    private final AuditRepository audit = mock(AuditRepository.class);
    private final LoginAttemptService attempts = mock(LoginAttemptService.class);
    private final Clock clock = Clock.fixed(Instant.parse("2026-11-30T15:00:00Z"), ZoneId.of("America/Panama"));
    private AccountRecoveryService service;
    private Patient ana;

    @BeforeEach
    void preparar() {
        service = new AccountRecoveryService(patients, audit, attempts, encoder, clock);
        ana = new Patient("8-912-2043", "Ana Cedeño", encoder.encode("clave-vieja"));
        ana.cambiarRecuperacion(encoder.encode("AXON-RECU-2026"));
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.of(ana));
        when(patients.save(any())).thenAnswer(i -> i.getArgument(0));
    }

    @Test
    void elCodigoTieneDoceCaracteresDelAlfabetoEnTresGrupos() {
        String codigo = service.nuevoCodigo();
        assertTrue(codigo.matches("[A-HJ-NP-Z2-46-79]{4}-[A-HJ-NP-Z2-46-79]{4}-[A-HJ-NP-Z2-46-79]{4}"), codigo);
    }

    @Test
    void normalizaEspaciosMinusculasYGuiones() {
        assertEquals("AXON-RECU-2026", AccountRecoveryService.normalizar(" axon recu 2026 "));
        assertEquals("AXON-RECU-2026", AccountRecoveryService.normalizar("AXONRECU2026"));
    }

    @Test
    void conCedulaYCodigoCorrectosCambiaLaClaveDaOtroCodigoYLoAnotaEnLaBitacora() {
        Optional<String> nuevo = service.recuperar("8-912-2043", "axon-recu-2026", "clave-nueva-1", "127.0.0.1");

        assertTrue(nuevo.isPresent());
        assertTrue(encoder.matches("clave-nueva-1", ana.getHashClave()));
        assertTrue(encoder.matches(nuevo.get(), ana.getHashRecuperacion()));
        assertTrue(!encoder.matches("AXON-RECU-2026", ana.getHashRecuperacion()), "el código usado deja de servir");
        ArgumentCaptor<AuditEntry> fila = ArgumentCaptor.forClass(AuditEntry.class);
        verify(audit).save(fila.capture());
        assertEquals(AuditEntry.Type.CLAVE_RECUPERADA, fila.getValue().getType());
    }

    @Test
    void conCodigoEquivocadoNoCambiaNadaYAnotaElIntento() {
        String hashAntes = ana.getHashClave();
        assertTrue(service.recuperar("8-912-2043", "AAAA-BBBB-CCCC", "clave-nueva-1", "127.0.0.1").isEmpty());
        assertEquals(hashAntes, ana.getHashClave());
        verify(attempts).record(AccountType.PACIENTE, "8-912-2043", "127.0.0.1", "RECUPERACION_FALLIDA");
        verify(audit, never()).save(any());
    }

    @Test
    void unaCedulaQueNoExisteDaLaMismaRespuesta() {
        assertTrue(service.recuperar("9-999-9999", "AXON-RECU-2026", "clave-nueva-1", "127.0.0.1").isEmpty());
        verify(attempts).record(AccountType.PACIENTE, "9-999-9999", "127.0.0.1", "RECUPERACION_FALLIDA");
    }

    @Test
    void cincoFallosEnQuinceMinutosBloqueanAunqueElCodigoSeaCorrecto() {
        when(attempts.recentFailures(eq(AccountType.PACIENTE), eq("8-912-2043"), eq("RECUPERACION"), any()))
                .thenReturn(5L);
        String hashAntes = ana.getHashClave();
        assertTrue(service.recuperar("8-912-2043", "AXON-RECU-2026", "clave-nueva-1", "127.0.0.1").isEmpty());
        assertEquals(hashAntes, ana.getHashClave());
        verify(attempts).record(AccountType.PACIENTE, "8-912-2043", "127.0.0.1", "RECUPERACION_BLOQUEADA");
    }

    @Test
    void emitirCodigoReemplazaElAnterior() {
        String antes = ana.getHashRecuperacion();
        String codigo = service.emitirCodigo("8-912-2043").orElseThrow();
        assertNotEquals(antes, ana.getHashRecuperacion());
        assertTrue(encoder.matches(codigo, ana.getHashRecuperacion()));
        assertTrue(service.emitirCodigo("0-000-0000").isEmpty());
        verify(attempts, never()).record(any(), anyString(), any(), any());
    }
}
