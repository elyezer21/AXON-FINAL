import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.Charset;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import javax.imageio.IIOImage;
import javax.imageio.ImageIO;
import javax.imageio.ImageWriteParam;
import javax.imageio.ImageWriter;
import javax.imageio.stream.ImageOutputStream;

/**
 * Genera los archivos de ejemplo de docs/ESPEC.md §8 en src/main/resources/semilla/ (PB-13, DEC-15).
 * Todo es inventado (RF-16, RS-15) y cada archivo lleva la marca visible "SINTÉTICO".
 *
 * Uso, desde la raíz del repo: java scripts/GenerarSemilla.java
 */
public class GenerarSemilla {

    private static final Path DESTINO = Path.of("src/main/resources/semilla");
    private static final String PIE = "Documento de ejemplo generado por el equipo AXON. No es un documento real.";

    public static void main(String[] args) throws IOException {
        Files.createDirectories(DESTINO);

        imagen("carne-perinatal.jpg", "Policlínica Villa Esperanza", "Carné perinatal · control prenatal", List.of(
                "Paciente: Ana Cedeño", "Cédula: 8-912-2043", "Fecha: 14 de agosto de 2026", "",
                "Semana de gestación: 24", "Presión arterial: 110/70 mmHg", "Peso: 64 kg",
                "Altura uterina: 24 cm", "Frecuencia cardíaca fetal: 142 lpm", "",
                "Impresión: embarazo sin complicaciones.", "Próximo control: semana 28."));

        imagen("nota-alergia.jpg", "Centro de Salud de Chilibre", "Nota de atención · alergia", List.of(
                "Paciente: Ana Cedeño", "Cédula: 8-912-2043", "Fecha: 20 de marzo de 2024", "",
                "Motivo: urticaria en todo el cuerpo tras la", "primera dosis de penicilina.", "",
                "Diagnóstico: alergia a la penicilina.", "Indicación: evitar penicilinas.",
                "Informar esta alergia en toda consulta."));

        imagen("carne-vacunas.jpg", "Policlínica Villa Esperanza", "Carné de vacunación", List.of(
                "Paciente: Ana Cedeño", "Cédula: 8-912-2043", "", "Vacuna: influenza, dosis anual",
                "Fecha de aplicación: 3 de septiembre de 2026", "Lote: SIN-0000 (ficticio)",
                "Vía: intramuscular, deltoides izquierdo", "", "Próxima dosis: septiembre de 2027."));

        pdf("receta-losartan.pdf", "Clínica del Este", "Receta médica", List.of(
                "Paciente: Ana Cedeño · Cédula: 8-912-2043", "Fecha: 12 de enero de 2026", "",
                "Losartán 50 mg, tabletas", "Tomar 1 tableta diaria, en la mañana.", "Cantidad: 30 tabletas.", "",
                "Dra. Rivera · Idoneidad MED-4471"));

        pdf("hemograma.pdf", "Laboratorio Santa Ana", "Hemograma completo", List.of(
                "Paciente: Ana Cedeño · Cédula: 8-912-2043", "Fecha de toma: 9 de diciembre de 2025", "",
                "Hemoglobina        12,8 g/dL         (12,0 – 16,0)",
                "Hematocrito        38 %              (36 – 46)",
                "Leucocitos         6,9 x10³/µL       (4,5 – 11,0)",
                "Plaquetas          245 x10³/µL       (150 – 400)", "",
                "Resultado: todo dentro de rango.", "Validó: Dr. Solís · Idoneidad MED-2210"));
    }

    private static void imagen(String nombre, String institucion, String titulo, List<String> lineas)
            throws IOException {
        int ancho = 900;
        int alto = 1200;
        BufferedImage img = new BufferedImage(ancho, alto, BufferedImage.TYPE_INT_RGB);
        Graphics2D g = img.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);

        g.setColor(new Color(0xE9E4D8));
        g.fillRect(0, 0, ancho, alto);
        g.setColor(new Color(0xFBF9F4));
        g.fillRect(50, 50, ancho - 100, alto - 100);
        g.setColor(new Color(0x9A9384));
        g.setStroke(new BasicStroke(2));
        g.drawRect(50, 50, ancho - 100, alto - 100);

        g.setColor(new Color(0xB3261E));
        g.fillRect(50, 50, ancho - 100, 56);
        g.setColor(Color.WHITE);
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 26));
        g.drawString("DOCUMENTO SINTÉTICO · NO ES REAL", 90, 88);

        g.setColor(new Color(0x1F2A2E));
        g.setFont(new Font(Font.SERIF, Font.BOLD, 38));
        g.drawString(institucion, 90, 180);
        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 28));
        g.drawString(titulo, 90, 228);
        g.drawLine(90, 252, ancho - 90, 252);

        g.setFont(new Font(Font.SANS_SERIF, Font.PLAIN, 28));
        int y = 320;
        for (String linea : lineas) {
            g.drawString(linea, 90, y);
            y += 48;
        }

        AffineTransform antes = g.getTransform();
        g.rotate(Math.toRadians(-35), ancho / 2.0, alto / 2.0);
        g.setColor(new Color(179, 38, 30, 70));
        g.setFont(new Font(Font.SANS_SERIF, Font.BOLD, 150));
        int w = g.getFontMetrics().stringWidth("SINTÉTICO");
        g.drawString("SINTÉTICO", (ancho - w) / 2, alto / 2 + 50);
        g.setTransform(antes);

        g.setColor(new Color(0x5A5F61));
        g.setFont(new Font(Font.SANS_SERIF, Font.ITALIC, 20));
        g.drawString(PIE, 90, alto - 90);
        g.dispose();

        ImageWriter writer = ImageIO.getImageWritersByFormatName("jpg").next();
        ImageWriteParam param = writer.getDefaultWriteParam();
        param.setCompressionMode(ImageWriteParam.MODE_EXPLICIT);
        param.setCompressionQuality(0.85f);
        ByteArrayOutputStream bytes = new ByteArrayOutputStream();
        try (ImageOutputStream out = ImageIO.createImageOutputStream(bytes)) {
            writer.setOutput(out);
            writer.write(null, new IIOImage(img, null, null), param);
        }
        writer.dispose();
        Files.write(DESTINO.resolve(nombre), bytes.toByteArray());
        System.out.println(nombre + " · " + bytes.size() + " bytes");
    }

    /** Un PDF de una página, escrito a mano: Helvetica con WinAnsiEncoding para las tildes. */
    private static void pdf(String nombre, String institucion, String titulo, List<String> lineas)
            throws IOException {
        StringBuilder c = new StringBuilder();
        // Marca de agua diagonal, debajo del texto.
        c.append("q 0.96 0.80 0.78 rg BT /F2 110 Tf 0.819 0.574 -0.574 0.819 105 230 Tm (")
                .append(escapar("SINTÉTICO")).append(") Tj ET Q\n");
        // Banda superior.
        c.append("q 0.70 0.15 0.12 rg 40 770 515 34 re f Q\n");
        c.append("BT 1 1 1 rg /F2 14 Tf 56 782 Td (").append(escapar("DOCUMENTO SINTÉTICO · NO ES REAL"))
                .append(") Tj ET\n");
        c.append("BT 0.12 0.16 0.18 rg /F2 20 Tf 56 730 Td (").append(escapar(institucion)).append(") Tj ET\n");
        c.append("BT 0.12 0.16 0.18 rg /F1 14 Tf 56 706 Td (").append(escapar(titulo)).append(") Tj ET\n");
        c.append("q 0.12 0.16 0.18 RG 0.8 w 56 692 m 539 692 l S Q\n");
        c.append("BT 0.12 0.16 0.18 rg /F3 12 Tf 56 660 Td 18 TL\n");
        for (String linea : lineas) {
            c.append("(").append(escapar(linea)).append(") Tj T*\n");
        }
        c.append("ET\n");
        c.append("BT 0.35 0.37 0.38 rg /F1 9 Tf 56 60 Td (").append(escapar(PIE)).append(") Tj ET\n");
        byte[] contenido = c.toString().getBytes(Charset.forName("windows-1252"));

        List<String> objetos = new ArrayList<>();
        objetos.add("<< /Type /Catalog /Pages 2 0 R >>");
        objetos.add("<< /Type /Pages /Kids [3 0 R] /Count 1 >>");
        objetos.add("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R"
                + " /Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> >>");
        objetos.add(null); // contenido, se escribe aparte por ser binario
        objetos.add(fuente("Helvetica"));
        objetos.add(fuente("Helvetica-Bold"));
        objetos.add(fuente("Courier"));

        ByteArrayOutputStream out = new ByteArrayOutputStream();
        escribir(out, "%PDF-1.4\n%âãÏÓ\n");
        long[] offsets = new long[objetos.size()];
        for (int i = 0; i < objetos.size(); i++) {
            offsets[i] = out.size();
            escribir(out, (i + 1) + " 0 obj\n");
            if (objetos.get(i) == null) {
                escribir(out, "<< /Length " + contenido.length + " >>\nstream\n");
                out.write(contenido);
                escribir(out, "\nendstream");
            } else {
                escribir(out, objetos.get(i));
            }
            escribir(out, "\nendobj\n");
        }
        long xref = out.size();
        escribir(out, "xref\n0 " + (objetos.size() + 1) + "\n0000000000 65535 f \n");
        for (long offset : offsets) {
            escribir(out, String.format("%010d 00000 n \n", offset));
        }
        escribir(out, "trailer\n<< /Size " + (objetos.size() + 1) + " /Root 1 0 R >>\nstartxref\n"
                + xref + "\n%%EOF\n");
        Files.write(DESTINO.resolve(nombre), out.toByteArray());
        System.out.println(nombre + " · " + out.size() + " bytes");
    }

    private static String fuente(String base) {
        return "<< /Type /Font /Subtype /Type1 /BaseFont /" + base + " /Encoding /WinAnsiEncoding >>";
    }

    private static String escapar(String texto) {
        return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)");
    }

    private static void escribir(ByteArrayOutputStream out, String texto) {
        out.writeBytes(texto.getBytes(Charset.forName("ISO-8859-1")));
    }
}
