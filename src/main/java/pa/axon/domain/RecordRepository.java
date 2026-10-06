package pa.axon.domain;

import java.util.List;
import java.util.Optional;
import org.springframework.data.repository.Repository;

/** Solo existen consultas por dueño: no hay forma de traer registros de todos (RS-02). */
public interface RecordRepository extends Repository<Record, Long> {

    /** RF-04: más reciente primero. El filtro por paciente es parte de la consulta, no de la vista. */
    List<Record> findByPatientIdOrderByDocumentDateDescIdDesc(Long patientId);

    /** Un registro ajeno y uno que no existe dan lo mismo: vacío. */
    Optional<Record> findByIdAndPatientId(Long id, Long patientId);

    Record save(Record record);
}
