package pa.axon.domain;

import java.util.List;
import org.springframework.data.repository.Repository;

/** Solo existe la consulta por dueño: no hay forma de traer registros de todos (RS-02). */
public interface RecordRepository extends Repository<Record, Long> {

    /** RF-04: más reciente primero. El filtro por paciente es parte de la consulta, no de la vista. */
    List<Record> findByPatientIdOrderByDocumentDateDescIdDesc(Long patientId);

    Record save(Record record);
}
