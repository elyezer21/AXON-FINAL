package pa.axon.e2e;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.net.http.HttpResponse;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.Select;

/**
 * CP-14 (HU-12, PB-18): el profesional debe declarar una urgencia, ver exclusivamente
 * la ficha configurada y dejar un aviso trazable en Actividad. Usa datos sintéticos.
 *
 * Atención: esta prueba crea un evento de auditoría, que por diseño no se puede borrar.
 * Captura y restaura las selecciones de registros de Ana para no destruir su configuración.
 */
class Cp14AccesoEmergenciaE2E extends E2EBase {

    @Test
    void profesionalVeSoloFichaYLaPacienteVeElAviso() {
        WebDriver ana = navegador();
        entrarComoPaciente(ana, ANA_CEDULA, CLAVE);
        ir(ana, "/emergencia");

        List<WebElement> lineas = ana.findElements(testidQueEmpieza("ficha-registro-"));
        assertFalse(lineas.isEmpty(), "La paciente sintética debe tener registros");
        List<String> marcadasAntes = new ArrayList<>();
        for (WebElement linea : lineas) {
            if (linea.findElement(By.cssSelector("input[name='registro']")).isSelected()) {
                marcadasAntes.add(linea.getAttribute("data-testid"));
            }
        }

        // Garantiza una ficha visible aunque CP-13 u otra prueba la hayan dejado vacía.
        // No modifica el grupo sanguíneo ni los contactos.
        String tituloElegido = null;
        boolean modificada = marcadasAntes.isEmpty();
        if (modificada) {
            WebElement linea = lineas.get(0);
            tituloElegido = linea.findElement(By.className("ficha-dato")).getText();
            linea.click();
            visible(ana, "boton-guardar-ficha").click();
            visible(ana, "aviso-ficha-guardada");
        } else {
            for (WebElement linea : lineas) {
                if (linea.getAttribute("data-testid").equals(marcadasAntes.get(0))) {
                    tituloElegido = linea.findElement(By.className("ficha-dato")).getText();
                    break;
                }
            }
        }

        try {
            WebDriver rivera = navegador();
            entrarComoProfesional(rivera, RIVERA_IDONEIDAD);
            ir(rivera, "/pro/emergencia");
            escribir(rivera, "emergencia-cedula", ANA_CEDULA);
            new Select(visible(rivera, "emergencia-motivo")).selectByVisibleText("Paciente inconsciente");
            visible(rivera, "emergencia-confirmar").click();
            visible(rivera, "emergencia-abrir").click();

            assertEquals("/pro/emergencia", ruta(rivera));
            String ficha = visible(rivera, "ficha-emergencia-profesional").getText();
            assertTrue(ficha.contains("Ana Cedeño"));
            assertTrue(ficha.contains("Paciente inconsciente"));
            assertTrue(ficha.contains(tituloElegido), "No apareció el registro autorizado");
            visible(rivera, "emergencia-auditada");

            // El HTML completo tampoco debe ofrecer los registros que Ana dejó sin marcar.
            HttpResponse<String> crudo = crudo(rivera, "/pro/emergencia");
            // GET solo ofrece el formulario, nunca la ficha sensible.
            assertEquals(200, crudo.statusCode());
            assertFalse(crudo.body().contains(tituloElegido));

            ir(ana, "/actividad");
            List<WebElement> avisos = ana.findElements(testidQueEmpieza("evento-")).stream()
                    .filter(e -> "emergencia".equals(e.getAttribute("data-marca")))
                    .toList();
            assertTrue(avisos.stream().anyMatch(e ->
                    e.getText().contains("Dra. Rivera")
                            && e.getText().contains("Paciente inconsciente")
                            && e.getText().contains("Abrió tu ficha de emergencia")),
                    "No apareció el evento de emergencia con profesional y motivo en Actividad");
        } finally {
            if (modificada) {
                ir(ana, "/emergencia");
                // Solo desmarca la línea introducida por esta prueba; conserva los demás datos.
                for (WebElement linea : ana.findElements(testidQueEmpieza("ficha-registro-"))) {
                    if (linea.findElement(By.cssSelector("input[name='registro']")).isSelected()) {
                        linea.click();
                    }
                }
                visible(ana, "boton-guardar-ficha").click();
            }
        }
    }

    @Test
    void usuarioSinSesionNoAbreLaPantallaDeUrgencias() {
        WebDriver anonimo = navegador();
        ir(anonimo, "/pro/emergencia");
        espera(anonimo, 10).until(d -> ruta(d).equals("/pro"));
        sinElemento(anonimo, "formulario-emergencia-inicial");
    }
}
