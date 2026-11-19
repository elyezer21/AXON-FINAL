package pa.axon.domain;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.*;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class EmergencyDetailsServiceTest {
    private final EmergencyDetailsRepository repository = mock(EmergencyDetailsRepository.class);
    private final EmergencyDetailsService service = new EmergencyDetailsService(repository);

    @Test
    void sinDatosNoComparteInformacion() {
        when(repository.findByPatientId(1L)).thenReturn(Optional.empty());
        EmergencyDetailsService.Datos datos = service.datos(1L);
        assertNull(datos.grupo());
        assertFalse(datos.mostrarGrupo());
        assertFalse(datos.mostrarContacto());
    }

    @Test
    void guardaDatosSoloDeLaPacienteIndicada() {
        when(repository.findByPatientId(1L)).thenReturn(Optional.empty());
        service.guardar(1L, new EmergencyDetailsService.Datos("O+", "Persona Ejemplo", "Familiar",
                "+507 6000-0000", true, true));
        org.mockito.ArgumentCaptor<EmergencyDetails> captor =
                org.mockito.ArgumentCaptor.forClass(EmergencyDetails.class);
        verify(repository).save(captor.capture());
        EmergencyDetails entity = captor.getValue();
        assertEquals(1L, entity.getPatientId());
        assertEquals("O+", entity.getBloodGroup());
        assertTrue(entity.isShareBloodGroup());
        assertTrue(entity.isShareContact());
    }

    @Test
    void datoInvalidoNoSeGuarda() {
        assertThrows(IllegalArgumentException.class,
                () -> service.guardar(1L, new EmergencyDetailsService.Datos("ZZ+", null, null, null, true, false)));
        verifyNoInteractions(repository);
    }

    @Test
    void guardarSinCompartirMantieneDatosPrivados() {
        when(repository.findByPatientId(1L)).thenReturn(Optional.empty());
        service.guardar(1L, new EmergencyDetailsService.Datos("A+", "Persona Ejemplo", null,
                "6000-0000", false, false));
        org.mockito.ArgumentCaptor<EmergencyDetails> captor =
                org.mockito.ArgumentCaptor.forClass(EmergencyDetails.class);
        verify(repository).save(captor.capture());
        assertFalse(captor.getValue().isShareBloodGroup());
        assertFalse(captor.getValue().isShareContact());
    }
}
