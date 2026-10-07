package pa.axon.domain;

import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

/**
 * Arma la cartilla del paciente: agrupada por categoría y con la más reciente primero (RF-04), el
 * detalle de cada registro y sus documentos. El filtro por paciente ocurre en la consulta, antes de
 * construir el modelo de la vista. Lo ajeno y lo inexistente devuelven lo mismo, vacío, para que
 * nadie pueda confirmar que un registro o un documento existe (RS-02, RS-13).
 */
@Service
public class CartillaService {

    private static final DateTimeFormatter MES_ANIO = DateTimeFormatter.ofPattern("MMMM yyyy", Locale.forLanguageTag("es-PA"));

    private final RecordRepository records;
    private final DocumentRepository documents;
    private final DocumentStorage storage;

    public CartillaService(RecordRepository records, DocumentRepository documents, DocumentStorage storage) {
        this.records = records;
        this.documents = documents;
        this.storage = storage;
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

    /** {@code documentoId} es el UUID de ruta_almacen; nulo si el registro no tiene documento. */
    public record DetalleVista(Long id, Category categoria, String titulo, String detalle, String fecha,
                               String institucion, UUID documentoId, String tipoDocumento) {
        public boolean conDocumento() {
            return documentoId != null;
        }

        public boolean esPdf() {
            return "PDF".equals(tipoDocumento);
        }

        public String procedencia() {
            return conDocumento() ? "Con documento · " + tipoDocumento : "Lo dijo la paciente, sin documento";
        }
    }

    public record ArchivoVista(String tipoMime, byte[] contenido) {
    }

    @Transactional(readOnly = true)
    public CartillaVista deLaPaciente(Long patientId) {
        List<Record> mine = records.findByPatientIdOrderByDocumentDateDescIdDesc(patientId);
        Map<Long, Document> byRecord = documents.findByRecordIdIn(mine.stream().map(Record::getId).toList()).stream()
                .collect(Collectors.toMap(Document::getRecordId, Function.identity()));

        Map<Category, List<RegistroVista>> grouped = new EnumMap<>(Category.class);
        for (Record r : mine) {
            Document doc = byRecord.get(r.getId());
            grouped.computeIfAbsent(r.getCategory(), k -> new ArrayList<>()).add(new RegistroVista(
                    r.getId(), r.getTitle(), r.getDetail(),
                    r.getDocumentDate().format(MES_ANIO) + " · " + origin(r),
                    doc != null, type(doc)));
        }
        List<GrupoVista> groups = grouped.entrySet().stream()
                .map(e -> new GrupoVista(e.getKey(), count(e.getValue().size(), "registro"), e.getValue()))
                .toList();
        return new CartillaVista(mine.size(), count(mine.size(), "registro"), groups);
    }

    /** Vacío si el registro no existe o no es de esta paciente: el controlador responde 404 en los dos casos. */
    @Transactional(readOnly = true)
    public Optional<DetalleVista> detalle(Long patientId, Long recordId) {
        return records.findByIdAndPatientId(recordId, patientId).map(r -> {
            Document doc = documents.findByRecordId(r.getId()).orElse(null);
            String fecha = r.getDocumentDate().format(MES_ANIO);
            return new DetalleVista(r.getId(), r.getCategory(), r.getTitle(), r.getDetail(),
                    Character.toUpperCase(fecha.charAt(0)) + fecha.substring(1), origin(r),
                    doc == null ? null : doc.getStoragePath(), type(doc));
        });
    }

    /**
     * El archivo solo sale si el documento es de un registro de esta paciente y sigue en el disco.
     * Inexistente, ajeno o borrado del disco: vacío, y el controlador responde 404 igual.
     * El acceso del profesional con permiso vigente llega con H4 (REVISION.md, R-08).
     */
    @Transactional(readOnly = true)
    public Optional<ArchivoVista> documento(Long patientId, UUID documentId) {
        return documents.findOwned(documentId, patientId)
                .flatMap(doc -> storage.read(doc.getStoragePath())
                        .map(bytes -> new ArchivoVista(doc.getMimeType(), bytes)));
    }

    private static String origin(Record r) {
        return r.getOriginInstitution() == null || r.getOriginInstitution().isBlank()
                ? "Sin institución anotada" : r.getOriginInstitution();
    }

    /** La procedencia se deriva de que exista el documento; no se guarda (ESPEC §2). */
    private static String type(Document doc) {
        return doc == null ? null : (doc.isPdf() ? "PDF" : "imagen");
    }

    private static String count(int n, String noun) {
        return n == 1 ? "1 " + noun : n + " " + noun + "s";
    }
}
