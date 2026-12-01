package pa.axon.e2e;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;
import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.Select;

/**
 * CP-21 (HU-06, PB-21, CR-16, DEC-47): los datos opcionales de emergencia (grupo sanguíneo y contacto) solo
 * llegan a urgencias si la paciente marca mostrarlos. Primero los muestra y urgencias los ve; luego oculta el
 * grupo y urgencias ya no lo ve. Al final deja los datos de Ana como estaban: sin datos opcionales.
 */
class Cp21DatosEmergenciaE2E extends E2EBase {

    @Test
    void urgenciasSoloVeLosDatosOpcionalesQueLaPacienteDecideMostrar() {
        WebDriver ana = navegador();
        entrarComoPaciente(ana, ANA_CEDULA, CLAVE);
        boolean marcoUnRegistro = asegurarFicha(ana);
        try {
            guardarDatos(ana, "O+", true, "Luis Cedeño", true);
            String ficha = abrirUrgencias();
            assertTrue(ficha.contains("O+"), "Urgencias no vio el grupo que Ana decidió mostrar");
            assertTrue(ficha.contains("Luis Cedeño"), "Urgencias no vio el contacto que Ana decidió mostrar");

            guardarDatos(ana, "O+", false, "Luis Cedeño", true);
            ficha = abrirUrgencias();
            assertFalse(ficha.contains("O+"), "Urgencias vio un grupo que Ana ocultó");
            assertTrue(ficha.contains("Luis Cedeño"));
        } finally {
            guardarDatos(ana, "", false, "", false);
            if (marcoUnRegistro) {
                ir(ana, "/emergencia");
                for (WebElement linea : ana.findElements(testidQueEmpieza("ficha-registro-"))) {
                    if (linea.findElement(By.cssSelector("input[name='registro']")).isSelected()) {
                        linea.click();
                    }
                }
                visible(ana, "boton-guardar-ficha").click();
            }
        }
    }

    /** Si la ficha de Ana está vacía, marca un registro para que urgencias tenga qué abrir. */
    private static boolean asegurarFicha(WebDriver ana) {
        ir(ana, "/emergencia");
        List<WebElement> lineas = ana.findElements(testidQueEmpieza("ficha-registro-"));
        boolean alguna = lineas.stream()
                .anyMatch(l -> l.findElement(By.cssSelector("input[name='registro']")).isSelected());
        if (alguna) {
            return false;
        }
        lineas.get(0).click();
        visible(ana, "boton-guardar-ficha").click();
        visible(ana, "aviso-ficha-guardada");
        return true;
    }

    private static void guardarDatos(WebDriver ana, String grupo, boolean mostrarGrupo, String contacto,
                                     boolean mostrarContacto) {
        ir(ana, "/emergencia/datos");
        Select select = new Select(visible(ana, "grupo-sanguineo"));
        if (grupo.isEmpty()) {
            select.selectByIndex(0);
        } else {
            select.selectByValue(grupo);
        }
        marcar(ana, "mostrarGrupo", mostrarGrupo);
        escribir(ana, "contacto-emergencia-nombre", contacto);
        Select relacion = new Select(visible(ana, "contacto-emergencia-relacion"));
        if (contacto.isEmpty()) {
            relacion.selectByIndex(0);
            escribir(ana, "contacto-emergencia-telefono", "");
        } else {
            relacion.selectByIndex(1);
            escribir(ana, "contacto-emergencia-telefono", "6000-0000");
        }
        marcar(ana, "mostrarContacto", mostrarContacto);
        visible(ana, "guardar-datos-emergencia").click();
        // Al guardar, AXON lleva a la vista previa de la ficha con el aviso (PB-21).
        visible(ana, "vista-emergencia-guardada");
    }

    private static void marcar(WebDriver driver, String nombre, boolean valor) {
        WebElement casilla = driver.findElement(By.cssSelector("input[name='" + nombre + "']"));
        if (casilla.isSelected() != valor) {
            casilla.click();
        }
    }

    /** El Dr. Solís abre la ficha de urgencias de Ana y devuelve su texto. */
    private String abrirUrgencias() {
        WebDriver solis = navegador();
        entrarComoProfesional(solis, SOLIS_IDONEIDAD);
        ir(solis, "/pro/emergencia");
        escribir(solis, "emergencia-cedula", ANA_CEDULA);
        new Select(visible(solis, "emergencia-motivo")).selectByVisibleText("Paciente inconsciente");
        visible(solis, "emergencia-confirmar").click();
        visible(solis, "emergencia-abrir").click();
        return visible(solis, "ficha-emergencia-profesional").getText();
    }
}
