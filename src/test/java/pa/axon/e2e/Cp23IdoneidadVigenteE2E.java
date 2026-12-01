package pa.axon.e2e;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.openqa.selenium.WebDriver;

/**
 * CP-23 (HU-17, PB-29, DEC-51): el Dr. Ortega (MED-3105) tiene cuenta y la clave del sembrado, pero su idoneidad
 * está SUSPENDIDA en el registro: no entra y ve el aviso genérico. La Dra. Rivera, vigente, sí entra.
 */
class Cp23IdoneidadVigenteE2E extends E2EBase {

    @Test
    void unaIdoneidadSuspendidaNoEntraYUnaVigenteSi() {
        WebDriver ortega = navegador();
        ir(ortega, "/pro");
        escribir(ortega, "campo-idoneidad", "MED-3105");
        escribir(ortega, "campo-clave", CLAVE);
        ortega.findElement(testid("boton-entrar")).click();
        String aviso = visible(ortega, "alerta-credenciales").getText();
        assertTrue(aviso.contains("vigentes en el registro oficial"), aviso);
        assertEquals("/pro", ruta(ortega));

        WebDriver rivera = navegador();
        entrarComoProfesional(rivera, RIVERA_IDONEIDAD);
        assertEquals("/pro/canjear", ruta(rivera));
    }
}
