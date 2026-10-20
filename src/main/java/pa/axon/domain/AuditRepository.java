package pa.axon.domain;

import org.springframework.data.repository.Repository;

/** Solo inserción (RS-07): sin delete ni métodos que cambien filas. La lectura llega con H5. */
public interface AuditRepository extends Repository<AuditEntry, Long> {

    AuditEntry save(AuditEntry entry);
}
