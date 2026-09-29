package pa.axon.domain;

import java.util.Optional;
import org.springframework.data.repository.Repository;

/** Sin findAll a propósito: nada puede listar profesionales ni, por extensión, pacientes (RS-14). */
public interface ProfessionalRepository extends Repository<Professional, Long> {

    Optional<Professional> findByIdoneidad(String idoneidad);

    Professional save(Professional professional);

    long count();
}
