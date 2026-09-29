package pa.axon.domain;

import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Arma la cartilla del paciente: agrupada por categoría y con la más reciente primero (RF-04).
 * El filtro por paciente ocurre en la consulta, antes de construir el modelo de la vista.
 */
@Service
public class CartillaService {

    private static final DateTimeFormatter MES_ANIO = DateTimeFormatter.ofPattern("MMMM yyyy", Locale.forLanguageTag("es-PA"));

    private final RecordRepository records;
    private final DocumentRepository documents;

    public CartillaService(RecordRepository records, DocumentRepository documents) {
        this.records = records;
        this.documents = documents;
    }

    public record RegistroVista(Long id, String titulo, String detalle, String meta,
                                boolean conDocumento, String tipoDocumento) {
    }

    public record GrupoVista(Category categoria, String conteo, List<RegistroVista> registros) {
    }

    public record CartillaVista(int total, String totalTexto, List<GrupoVista> grupos) {
        public boolean vacia() {
            return total == 0;
        }
    }

    @Transactional(readOnly = true)
    public CartillaVista deLaPaciente(Long patientId) {
        List<Record> mine = records.findByPatientIdOrderByDocumentDateDescIdDesc(patientId);
        Map<Long, Document> byRecord = documents.findByRecordIdIn(mine.stream().map(Record::getId).toList()).stream()
                .collect(Collectors.toMap(Document::getRecordId, Function.identity()));

        Map<Category, List<RegistroVista>> grouped = new EnumMap<>(Category.class);
        for (Record r : mine) {
            Document doc = byRecord.get(r.getId());
            String origin = r.getOriginInstitution() == null || r.getOriginInstitution().isBlank()
                    ? "Sin institución anotada" : r.getOriginInstitution();
            grouped.computeIfAbsent(r.getCategory(), k -> new ArrayList<>()).add(new RegistroVista(
                    r.getId(), r.getTitle(), r.getDetail(),
                    r.getDocumentDate().format(MES_ANIO) + " · " + origin,
                    doc != null, doc == null ? null : (doc.isPdf() ? "PDF" : "imagen")));
        }
        List<GrupoVista> groups = grouped.entrySet().stream()
                .map(e -> new GrupoVista(e.getKey(), count(e.getValue().size(), "registro"), e.getValue()))
                .toList();
        return new CartillaVista(mine.size(), count(mine.size(), "registro"), groups);
    }

    private static String count(int n, String noun) {
        return n == 1 ? "1 " + noun : n + " " + noun + "s";
    }
}
