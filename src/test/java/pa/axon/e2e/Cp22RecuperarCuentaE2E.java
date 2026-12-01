package pa.axon.e2e;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.security.SecureRandom;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.WebDriver;

/**
 * CP-22 (HU-16, PB-28, DEC-50): una paciente nueva recibe su código de recuperación al registrarse; con su
 * cédula y ese código fija una clave nueva, recibe otro código, entra con la clave nueva y ve el cambio en su
 * Actividad. El código usado ya no sirve. Usa una cédula sintética nueva para no tocar a Ana.
 */
class Cp22RecuperarCuentaE2E extends E2EBase {

    private static final SecureRandom AZAR = new SecureRandom();
    private static final String FORMATO = "[A-HJ-NP-Z2-46-79]{4}-[A-HJ-NP-Z2-46-79]{4}-[A-HJ-NP-Z2-46-79]{4}";

    @Test
    void recuperaLaCuentaConSuCodigoYElCodigoUsadoDejaDeServir() {
        String cedula = "9-" + (100 + AZAR.nextInt(900)) + "-" + (1000 + AZAR.nextInt(9000));
        String clave = "clave-e2e-" + AZAR.nextInt(1_000_000);
        String nueva = "nueva-e2e-" + AZAR.nextInt(1_000_000);

        WebDriver nav = navegador();
        ir(nav, "/registro");
        escribir(nav, "campo-cedula", cedula);
        escribir(nav, "campo-nombre", "Prueba Recuperación");
        escribir(nav, "campo-clave", clave);
        escribir(nav, "campo-clave-confirmar", clave);
        nav.findElement(testid("boton-crear-cuenta")).click();

        String codigo = visible(nav, "codigo-recuperacion").getAttribute("data-codigo");
        assertTrue(codigo.matches(FORMATO), codigo);

        visible(nav, "enlace-recuperar").click();
        assertEquals("/recuperar", ruta(nav));
        escribir(nav, "campo-cedula", cedula);
        escribir(nav, "campo-codigo-recuperacion", codigo.toLowerCase());
        escribir(nav, "campo-clave", nueva);
        escribir(nav, "campo-clave-confirmar", nueva);
        nav.findElement(testid("boton-recuperar")).click();

        visible(nav, "pantalla-recuperada");
        String otro = visible(nav, "codigo-recuperacion").getAttribute("data-codigo");
        assertNotEquals(codigo, otro);

        entrarComoPaciente(nav, cedula, nueva);
        ir(nav, "/actividad");
        assertTrue(nav.getPageSource().contains("Recuperaste el acceso"), "La Actividad no muestra la recuperación");
        nav.findElement(testid("boton-salir")).click();

        // El código usado ya no sirve, y el aviso no dice cuál dato falló.
        ir(nav, "/recuperar");
        escribir(nav, "campo-cedula", cedula);
        escribir(nav, "campo-codigo-recuperacion", codigo);
        escribir(nav, "campo-clave", "otra-clave-123");
        escribir(nav, "campo-clave-confirmar", "otra-clave-123");
        nav.findElement(testid("boton-recuperar")).click();
        assertTrue(visible(nav, "alerta-recuperar").getText().contains("no coinciden"));
    }
}
