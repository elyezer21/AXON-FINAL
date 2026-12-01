package pa.axon.domain;

import java.security.SecureRandom;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Locale;
import java.util.Optional;
import java.util.random.RandomGenerator;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import pa.axon.security.AccountType;
import pa.axon.security.LoginAttemptService;

/**
 * PB-28 · HU-16 · DEC-50 (antes P-03): recuperación de la cuenta de la paciente sin correo ni SMS.
 * Al crear la cuenta recibe un código de recuperación de un solo uso (12 caracteres del alfabeto de
 * ESPEC §4). Con su cédula y ese código fija una clave nueva; el código usado deja de servir y se le
 * entrega otro. Solo se guarda el hash BCrypt. Cinco fallos en 15 minutos bloquean la cédula
 * (RS-01), y la respuesta nunca dice si la cédula existe (RS-14).
 */
@Service
public class AccountRecoveryService {

    public static final int MAX_FALLOS = 5;
    public static final Duration VENTANA = Duration.ofMinutes(15);
    static final String MOTIVO = "RECUPERACION";

    private final PatientRepository patients;
    private final AuditRepository audit;
    private final LoginAttemptService attempts;
    private final PasswordEncoder encoder;
    private final Clock clock;
    private final RandomGenerator random;
    /** Para comparar aunque la cédula no exista: el tiempo de respuesta no la delata. */
    private final String hashSenuelo;

    public AccountRecoveryService(PatientRepository patients, AuditRepository audit, LoginAttemptService attempts,
                                  PasswordEncoder encoder, Clock clock) {
        this.patients = patients;
        this.audit = audit;
        this.attempts = attempts;
        this.encoder = encoder;
        this.clock = clock;
        this.random = new SecureRandom();
        this.hashSenuelo = encoder.encode("AXON-SENUELO-0000");
    }

    /** «ABCD-EFGH-JKLM»: tres grupos de cuatro, sin I, O, 0, 1, 5 ni 8. */
    String nuevoCodigo() {
        StringBuilder code = new StringBuilder(14);
        for (int i = 0; i < 12; i++) {
            if (i == 4 || i == 8) {
                code.append('-');
            }
            code.append(CodigoGenerator.ALFABETO.charAt(random.nextInt(CodigoGenerator.ALFABETO.length())));
        }
        return code.toString();
    }

    /** Lo que escribe la persona: sin espacios, en mayúsculas y con los guiones en su lugar. */
    public static String normalizar(String codigo) {
        if (codigo == null) {
            return "";
        }
        String limpio = codigo.replaceAll("[^A-Za-z0-9]", "").toUpperCase(Locale.ROOT);
        if (limpio.length() != 12) {
            return limpio;
        }
        return limpio.substring(0, 4) + "-" + limpio.substring(4, 8) + "-" + limpio.substring(8);
    }

    /** Emite un código nuevo para esa cédula (al registrarse o desde la sesión) y lo devuelve una sola vez. */
    @Transactional
    public Optional<String> emitirCodigo(String cedula) {
        return patients.findByCedula(cedula).map(this::emitir);
    }

    private String emitir(Patient patient) {
        String codigo = nuevoCodigo();
        patient.cambiarRecuperacion(encoder.encode(codigo));
        patients.save(patient);
        return codigo;
    }

    /**
     * Cambia la clave si la cédula y el código coinciden. Devuelve el código nuevo, o vacío si no se
     * pudo (datos que no coinciden, cuenta sin código o cédula bloqueada): la vista dice lo mismo en
     * los tres casos.
     */
    @Transactional
    public Optional<String> recuperar(String cedula, String codigo, String nuevaClave, String origen) {
        Instant ahora = clock.instant();
        if (attempts.recentFailures(AccountType.PACIENTE, cedula, MOTIVO, ahora.minus(VENTANA)) >= MAX_FALLOS) {
            attempts.record(AccountType.PACIENTE, cedula, origen, MOTIVO + "_BLOQUEADA");
            return Optional.empty();
        }
        Optional<Patient> paciente = patients.findByCedula(cedula);
        String hash = paciente.map(Patient::getHashRecuperacion).orElse(null);
        boolean coincide = encoder.matches(normalizar(codigo), hash != null ? hash : hashSenuelo) && hash != null;
        if (!coincide) {
            attempts.record(AccountType.PACIENTE, cedula, origen, MOTIVO + "_FALLIDA");
            return Optional.empty();
        }
        Patient p = paciente.get();
        p.cambiarClave(encoder.encode(nuevaClave));
        String nuevo = emitir(p);
        audit.save(new AuditEntry(p.getId(), AuditEntry.Type.CLAVE_RECUPERADA, null, null, null,
                "Recuperaste el acceso con tu código de recuperación y fijaste una clave nueva", ahora));
        return Optional.of(nuevo);
    }
}
