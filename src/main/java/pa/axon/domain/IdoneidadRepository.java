package pa.axon.domain;

import java.util.Optional;
import org.springframework.data.repository.Repository;

/** PB-29: solo búsqueda por número, sin listados (RS-14). */
public interface IdoneidadRepository extends Repository<RegistroIdoneidad, String> {

    Optional<RegistroIdoneidad> findById(String numero);

    RegistroIdoneidad save(RegistroIdoneidad registro);

    long count();
}
