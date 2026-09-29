package pa.axon.domain;

import java.util.Collection;
import java.util.List;
import org.springframework.data.repository.Repository;

public interface DocumentRepository extends Repository<Document, Long> {

    List<Document> findByRecordIdIn(Collection<Long> recordIds);

    Document save(Document document);
}
