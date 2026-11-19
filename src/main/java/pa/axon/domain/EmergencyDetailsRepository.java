package pa.axon.domain;

import java.util.Optional;
import org.springframework.data.repository.Repository;

/** Acceso limitado a los datos de emergencia de una paciente concreta. */
public interface EmergencyDetailsRepository extends Repository<EmergencyDetails, Long> {

    Optional<EmergencyDetails> findByPatientId(Long patientId);

    EmergencyDetails save(EmergencyDetails details);
}
