package pa.axon.domain;

import java.util.List;
import java.util.Set;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/** PB-21: configuración adicional; no duplica registros de la cartilla. */
@Service
public class EmergencyDetailsService {

    public static final List<String> GRUPOS = List.of("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-");
    public static final List<String> RELACIONES = List.of("Madre", "Padre", "Pareja", "Hermano/a",
            "Hijo/a", "Familiar", "Amistad", "Otro");

    private static final Set<String> GRUPOS_VALIDOS = Set.copyOf(GRUPOS);
    private static final Set<String> RELACIONES_VALIDAS = Set.copyOf(RELACIONES);

    private final EmergencyDetailsRepository repository;

    public EmergencyDetailsService(EmergencyDetailsRepository repository) {
        this.repository = repository;
    }

    public record Datos(String grupo, String nombre, String relacion, String telefono,
                        boolean mostrarGrupo, boolean mostrarContacto) {
    }

    @Transactional(readOnly = true)
    public Datos datos(Long pacienteId) {
        return repository.findByPatientId(pacienteId)
                .map(d -> new Datos(d.getBloodGroup(), d.getContactName(), d.getContactRelationship(),
                        d.getContactPhone(), d.isShareBloodGroup(), d.isShareContact()))
                .orElseGet(() -> new Datos(null, null, null, null, false, false));
    }

    /** Devuelve errores por campo. Ningún cambio se guarda cuando hay un error. */
    public List<String> validar(Datos datos) {
        String grupo = limpiar(datos.grupo());
        String nombre = limpiar(datos.nombre());
        String relacion = limpiar(datos.relacion());
        String telefono = limpiar(datos.telefono());
        java.util.ArrayList<String> errores = new java.util.ArrayList<>();
        if (grupo != null && !GRUPOS_VALIDOS.contains(grupo)) {
            errores.add("Elige un grupo sanguíneo válido.");
        }
        if (nombre != null && nombre.length() > 120) {
            errores.add("El nombre del contacto no puede superar 120 caracteres.");
        }
        if (relacion != null && !RELACIONES_VALIDAS.contains(relacion)) {
            errores.add("Elige una relación válida para el contacto.");
        }
        if (telefono != null && (telefono.length() > 30 || !telefono.matches("[+0-9() .-]{7,30}"))) {
            errores.add("El teléfono debe tener entre 7 y 30 caracteres y usar solo números y símbolos telefónicos.");
        }
        if (datos.mostrarGrupo() && grupo == null) {
            errores.add("Para compartirlo, selecciona primero el grupo sanguíneo.");
        }
        if (datos.mostrarContacto() && (nombre == null || telefono == null)) {
            errores.add("Para compartir el contacto, completa su nombre y teléfono.");
        }
        return List.copyOf(errores);
    }

    @Transactional
    public void guardar(Long pacienteId, Datos datos) {
        List<String> errores = validar(datos);
        if (!errores.isEmpty()) {
            throw new IllegalArgumentException(String.join(" ", errores));
        }
        EmergencyDetails entidad = repository.findByPatientId(pacienteId)
                .orElseGet(() -> new EmergencyDetails(pacienteId));
        entidad.update(limpiar(datos.grupo()), limpiar(datos.nombre()), limpiar(datos.relacion()),
                limpiar(datos.telefono()), datos.mostrarGrupo(), datos.mostrarContacto());
        repository.save(entidad);
    }

    private static String limpiar(String valor) {
        if (valor == null || valor.isBlank()) return null;
        return valor.trim();
    }
}
