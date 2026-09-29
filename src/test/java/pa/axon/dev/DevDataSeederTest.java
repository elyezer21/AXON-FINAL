package pa.axon.dev;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

class DevDataSeederTest {

    @Test
    void siembraSoloEnUnaBaseDeEstaMaquina() {
        assertTrue(DevDataSeeder.isLocal("jdbc:postgresql://localhost:5432/axon"));
        assertTrue(DevDataSeeder.isLocal("jdbc:postgresql://127.0.0.1/axon"));
        assertTrue(DevDataSeeder.isLocal("jdbc:postgresql://[::1]:5432/axon"));
    }

    @Test
    void noSiembraContraUnaBaseRemotaNiContraUnNombreEngañoso() {
        assertFalse(DevDataSeeder.isLocal("jdbc:postgresql://db.ejemplo.com:5432/axon"));
        assertFalse(DevDataSeeder.isLocal("jdbc:postgresql://localhost.ejemplo.com/axon"));
        assertFalse(DevDataSeeder.isLocal("jdbc:postgresql://10.0.0.5:5432/axon"));
    }
}
