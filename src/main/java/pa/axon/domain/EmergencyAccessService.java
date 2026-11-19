package pa.axon.domain;

import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.Set;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pa.axon.domain.CartillaService.LineaUrgencias;
import pa.axon.domain.EmergencyDetailsService.Datos;

/**
 * PB-18 / HU-12: una apertura autorizada de urgencias, nunca una búsqueda de pacientes.
 * Cada POST queda registrado. El mismo commit de BD guarda la auditoría del paciente.
 */
@Service
public class EmergencyAccessService {

    private static final int MAX_PROFESIONAL = 10;
    private static final int MAX_ORIGEN = 30;
    private static final Duration VENTANA = Duration.ofMinutes(15);
    private static final Set<String> MOTIVOS = Set.of("Paciente inconsciente",
            "Paciente no puede comunicarse", "Emergencia con riesgo vital", "Otro");
    private static final String RESPUESTA_NEUTRA =
            "No fue posible abrir una ficha con los datos proporcionados.";
    private static final String RESPUESTA_LIMITE =
            "Demasiados intentos de emergencia. Intenta nuevamente más tarde.";

    private final PatientRepository patients;
    private final CartillaService cartilla;
    private final EmergencyDetailsService details;
    private final AuditRepository audit;
    private final JdbcTemplate jdbc;
    private final Clock clock;

    public EmergencyAccessService(PatientRepository patients, CartillaService cartilla,
                                  EmergencyDetailsService details, AuditRepository audit,
                                  JdbcTemplate jdbc, Clock clock) {
        this.patients = patients;
        this.cartilla = cartilla;
        this.details = details;
        this.audit = audit;
        this.jdbc = jdbc;
        this.clock = clock;
    }

    /** Solo contiene datos elegidos para urgencias; nunca documentos ni resto de la cartilla. */
    public record Ficha(String paciente, String motivo, List<LineaUrgencias> registros,
                        String grupoSanguineo, String contactoNombre,
                        String contactoRelacion, String contactoTelefono) {
    }

    public record Respuesta(Ficha ficha, String error) {
        public boolean autorizada() {
            return ficha != null;
        }
    }

    /**
     * Con bloqueo transaccional por profesional y origen para evitar ráfagas paralelas.
     * No se guarda la cédula de un intento fallido ni se distingue inexistente de ficha vacía.
     * Si falla el guardado de intentos o bitácora, la transacción falla cerrada.
     */
    @Transactional
    public Respuesta abrir(Long profesionalId, String cedulaIngresada, String motivoIngresado,
                            String otroIngresado, String origenIngresado) {
        String origen = origenIngresado == null ? "" : origenIngresado.strip();
        if (origen.length() > 45) origen = origen.substring(0, 45);

        // Dos candados: una misma cuenta o dirección no puede hacer consultas concurrentes
        // para eludir los recuentos persistentes. Colisiones solo retrasan otras solicitudes.
        int origenClave = origen.hashCode();
        int profesionalClave = Long.hashCode(profesionalId);
        jdbc.queryForList("select pg_advisory_xact_lock(8192, ?)", origenClave);
        jdbc.queryForList("select pg_advisory_xact_lock(8193, ?)", profesionalClave);

        Timestamp desde = Timestamp.from(clock.instant().minus(VENTANA));
        Long porProfesional = jdbc.queryForObject(
                "select count(*) from emergencia_solicitud where profesional_id = ? and creado_en > ?",
                Long.class, profesionalId, desde);
        Long porOrigen = jdbc.queryForObject(
                "select count(*) from emergencia_solicitud where origen = ? and creado_en > ?",
                Long.class, origen, desde);
        if (porProfesional == null || porOrigen == null
                || porProfesional >= MAX_PROFESIONAL || porOrigen >= MAX_ORIGEN) {
            registrar(profesionalId, origen, false);
            return new Respuesta(null, RESPUESTA_LIMITE);
        }

        String cedula = Cedula.normalizar(cedulaIngresada);
        String motivo = motivoIngresado == null ? "" : motivoIngresado.strip();
        String detalle = otroIngresado == null ? "" : otroIngresado.strip().replaceAll("\\p{Cntrl}", " ");
        boolean identificacionValida = cedula != null && cedula.length() <= 20
                && cedula.matches(Cedula.PATTERN);
        boolean motivoValido = MOTIVOS.contains(motivo) && (!"Otro".equals(motivo)
                || (!detalle.isBlank() && detalle.length() <= 160));
        if (!identificacionValida || !motivoValido) {
            registrar(profesionalId, origen, false);
            return new Respuesta(null, RESPUESTA_NEUTRA);
        }

        Patient paciente = patients.findByCedula(cedula).orElse(null);
        if (paciente == null) {
            registrar(profesionalId, origen, false);
            return new Respuesta(null, RESPUESTA_NEUTRA);
        }

        Long pacienteId = paciente.getId();
        List<LineaUrgencias> registros = cartilla.fichaParaUrgencias(pacienteId);
        Datos adicionales = details.datos(pacienteId);
        String grupo = adicionales != null && adicionales.mostrarGrupo() ? adicionales.grupo() : null;
        String nombre = adicionales != null && adicionales.mostrarContacto() ? adicionales.nombre() : null;
        String relacion = nombre == null ? null : adicionales.relacion();
        String telefono = nombre == null ? null : adicionales.telefono();

        // Una ficha sin nada expresamente autorizado no confirma que existe la paciente.
        if (registros.isEmpty() && grupo == null && nombre == null) {
            registrar(profesionalId, origen, false);
            return new Respuesta(null, RESPUESTA_NEUTRA);
        }

        String motivoCompleto = "Otro".equals(motivo) ? "Otro: " + detalle : motivo;
        // El acceso se registra y notifica en Actividad antes de entregar la ficha.
        // Nunca se incluye en la auditoría información clínica ni el teléfono.
        registrar(profesionalId, origen, true);
        audit.save(new AuditEntry(pacienteId, AuditEntry.Type.EMERGENCIA, profesionalId,
                null, null, motivoCompleto, clock.instant()));
        return new Respuesta(new Ficha(paciente.getNombre(), motivoCompleto, List.copyOf(registros),
                grupo, nombre, relacion, telefono), null);
    }

    private void registrar(Long profesionalId, String origen, boolean aceptada) {
        jdbc.update("insert into emergencia_solicitud(profesional_id, origen, resultado) values (?, ?, ?)",
                profesionalId, origen, aceptada ? "ACEPTADA" : "RECHAZADA");
    }
}
