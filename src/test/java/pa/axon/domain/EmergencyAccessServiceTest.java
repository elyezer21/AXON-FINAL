package pa.axon.domain;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.util.ReflectionTestUtils;
import pa.axon.domain.CartillaService.LineaUrgencias;
import pa.axon.domain.EmergencyDetailsService.Datos;

/** Pruebas unitarias de las reglas de acceso; la transacción real se verifica en la integración. */
class EmergencyAccessServiceTest {

    private final PatientRepository patients = mock(PatientRepository.class);
    private final CartillaService cartilla = mock(CartillaService.class);
    private final EmergencyDetailsService details = mock(EmergencyDetailsService.class);
    private final AuditRepository audit = mock(AuditRepository.class);
    private final JdbcTemplate jdbc = mock(JdbcTemplate.class);
    private final Clock clock = Clock.fixed(Instant.parse("2026-11-10T20:00:00Z"), ZoneOffset.UTC);
    private final EmergencyAccessService service =
            new EmergencyAccessService(patients, cartilla, details, audit, jdbc, clock);

    @BeforeEach
    void permitirSolicitudesDePrueba() {
        when(jdbc.queryForObject(startsWith("select count(*) from emergencia_solicitud where profesional_id"),
                eq(Long.class), any(), any())).thenReturn(0L);
        when(jdbc.queryForObject(startsWith("select count(*) from emergencia_solicitud where origen"),
                eq(Long.class), any(), any())).thenReturn(0L);
    }

    private Patient paciente() {
        Patient ana = new Patient("8-912-2043", "Ana Cedeño", "hash");
        ReflectionTestUtils.setField(ana, "id", 1L);
        return ana;
    }

    @Test
    void cedulaInvalidaNoConsultaPacientesNiExponeDatos() {
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "nombre arbitrario", "Paciente inconsciente", "", "127.0.0.1");
        assertFalse(resultado.autorizada());
        verify(patients, never()).findByCedula(anyString());
        verify(audit, never()).save(any());
        verify(jdbc).update(startsWith("insert into emergencia_solicitud"), eq(5L),
                eq("127.0.0.1"), eq("RECHAZADA"));
    }

    @Test
    void limiteDeIntentosBloqueaAntesDeBuscarPaciente() {
        when(jdbc.queryForObject(startsWith("select count(*) from emergencia_solicitud where profesional_id"),
                eq(Long.class), any(), any())).thenReturn(10L);
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "8-912-2043", "Paciente inconsciente", "", "127.0.0.1");
        assertFalse(resultado.autorizada());
        assertTrue(resultado.error().contains("Demasiados intentos"));
        verify(patients, never()).findByCedula(anyString());
    }

    @Test
    void cedulaInexistenteRecibeMensajeNeutro() {
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.empty());
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "8-912-2043", "Paciente inconsciente", "", "127.0.0.1");
        assertFalse(resultado.autorizada());
        assertEquals("No fue posible abrir una ficha con los datos proporcionados.", resultado.error());
        verify(audit, never()).save(any());
    }

    @Test
    void fichaVaciaNoConfirmaExistenciaNiSeAuditaComoAceptada() {
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.of(paciente()));
        when(cartilla.fichaParaUrgencias(1L)).thenReturn(List.of());
        when(details.datos(1L)).thenReturn(new Datos(null, null, null, null, false, false));
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "8-912-2043", "Paciente inconsciente", "", "127.0.0.1");
        assertFalse(resultado.autorizada());
        assertEquals("No fue posible abrir una ficha con los datos proporcionados.", resultado.error());
        verify(audit, never()).save(any());
    }

    @Test
    void motivoOtroExigeExplicacion() {
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "8-912-2043", "Otro", "", "127.0.0.1");
        assertFalse(resultado.autorizada());
        verify(patients, never()).findByCedula(anyString());
    }

    @Test
    void accesoAceptadoNoEntregaGrupoNoAutorizadoYSiNotificaEnBitacora() {
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.of(paciente()));
        when(cartilla.fichaParaUrgencias(1L)).thenReturn(List.of(
                new LineaUrgencias("medicamentos y alergias", "Penicilina, alergia", "Marzo 2024")));
        when(details.datos(1L)).thenReturn(new Datos("AB-", "Contacto Autorizado",
                "Familiar", "6000-0000", false, true));
        EmergencyAccessService.Respuesta resultado =
                service.abrir(5L, "8-912-2043", "Paciente inconsciente", "", "127.0.0.1");
        assertTrue(resultado.autorizada());
        assertNull(resultado.ficha().grupoSanguineo());
        assertEquals("Contacto Autorizado", resultado.ficha().contactoNombre());
        assertEquals("Penicilina, alergia", resultado.ficha().registros().get(0).dato());
        ArgumentCaptor<AuditEntry> captor = ArgumentCaptor.forClass(AuditEntry.class);
        verify(audit).save(captor.capture());
        assertEquals(AuditEntry.Type.EMERGENCIA, captor.getValue().getType());
        assertEquals(1L, captor.getValue().getPatientId());
        assertEquals(5L, captor.getValue().getProfessionalId());
        verify(jdbc).update(startsWith("insert into emergencia_solicitud"), eq(5L),
                eq("127.0.0.1"), eq("ACEPTADA"));
    }

    @Test
    void falloDeBitacoraImpideEntregarFicha() {
        when(patients.findByCedula("8-912-2043")).thenReturn(Optional.of(paciente()));
        when(cartilla.fichaParaUrgencias(1L)).thenReturn(List.of(
                new LineaUrgencias("medicamentos", "Tratamiento de prueba", "Marzo 2024")));
        when(details.datos(1L)).thenReturn(new Datos(null, null, null, null, false, false));
        when(audit.save(any())).thenThrow(new IllegalStateException("Bitácora no disponible"));
        assertThrows(IllegalStateException.class,
                () -> service.abrir(5L, "8-912-2043", "Paciente inconsciente", "", "127.0.0.1"));
    }
}
