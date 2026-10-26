# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 6, la segunda revisión del MVP: Daily, historias del sprint, la demostración
de corregir y eliminar y de la ficha de emergencia, OWASP ZAP en el pipeline, calidad comparada con el Sprint 5, triple
restricción, presupuesto, factura 007 y el Sprint 7. Seis minutos, con notas de quién habla.

Uso: py generar_pptx_sprint6.py <carpeta de capturas> <salida.pptx>
"""
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

CAPS, OUT = sys.argv[1:3]

# Colores de la app (diseño v4)
OSCURO = RGBColor(0x0E, 0x1B, 0x25)
PETROLEO = RGBColor(0x0A, 0x6E, 0x8A)
TURQUESA = RGBColor(0x5C, 0xE1, 0xE6)
FONDO = RGBColor(0xF3, 0xF7, 0xF9)
TINTA = RGBColor(0x1C, 0x2A, 0x33)
GRIS = RGBColor(0x5B, 0x6B, 0x75)
BORDE = RGBColor(0xD5, 0xDF, 0xE4)
MENTA = RGBColor(0xE2, 0xF2, 0xEF)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
SERIF, SANS = 'Cambria', 'Calibri'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANCA = prs.slide_layouts[6]


def nueva(fondo=FONDO):
    s = prs.slides.add_slide(BLANCA)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = fondo
    return s


def texto(s, x, y, w, h, partes, size=16, color=TINTA, font=SANS, bold=False, italic=False,
          align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, espacio=6, nombre=None):
    """partes: str, o lista de párrafos; cada párrafo es str o lista de (texto, {opciones})."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if nombre:
        tb.name = nombre
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafos = partes if isinstance(partes, list) else [partes]
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(espacio)
        corridas = par if isinstance(par, list) else [(par, {})]
        for t, op in corridas:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = op.get('font', font)
            f.size = Pt(op.get('size', size))
            f.bold = op.get('bold', bold)
            f.italic = op.get('italic', italic)
            f.color.rgb = op.get('color', color)
    return tb


def titulo(s, t, color=TINTA):
    return texto(s, 0.6, 0.45, 12.1, 0.8, t, size=34, font=SERIF, color=color, nombre='Título')


def sombra(shape):
    spPr = shape._element.spPr
    efecto = etree.SubElement(spPr, qn('a:effectLst'))
    sh = etree.SubElement(efecto, qn('a:outerShdw'), blurRad='190500', dist='38100', dir='5400000', algn='t', rotWithShape='0')
    clr = etree.SubElement(sh, qn('a:srgbClr'), val='0E1B25')
    etree.SubElement(clr, qn('a:alpha'), val='18000')


def telefono(s, archivo, x, y, h=None, w=None, nombre=None):
    """La captura con esquinas redondeadas, borde fino y sombra suave: el recurso de toda la presentación."""
    kw = {'height': Inches(h)} if h else {'width': Inches(w)}
    pic = s.shapes.add_picture(os.path.join(CAPS, archivo), Inches(x), Inches(y), **kw)
    pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    geom = pic._element.spPr.find(qn('a:prstGeom'))
    av = geom.find(qn('a:avLst'))
    if av is None:
        av = etree.SubElement(geom, qn('a:avLst'))
    etree.SubElement(av, qn('a:gd'), name='adj', fmla='val 5500')
    pic.line.color.rgb = BORDE
    pic.line.width = Pt(1)
    sombra(pic)
    if nombre:
        pic.name = nombre
    return pic


def tarjeta(s, x, y, w, h, fondo=BLANCO):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    c.adjustments[0] = 0.08
    c.fill.solid()
    c.fill.fore_color.rgb = fondo
    c.line.color.rgb = BORDE
    c.line.width = Pt(0.75)
    return c


def notas(s, t):
    s.notes_slide.notes_text_frame.text = t


def cuadro(s, x, y, anchos, filas, size=12, alto=0.4, derecha=()):
    """Tabla sobria: encabezado menta en negrita, filas blancas. derecha: columnas alineadas a la derecha."""
    t = s.shapes.add_table(len(filas), len(anchos), Inches(x), Inches(y), Inches(sum(anchos)),
                           Inches(alto * len(filas))).table
    for c, a in enumerate(anchos):
        t.columns[c].width = Inches(a)
    for r, fila in enumerate(filas):
        t.rows[r].height = Inches(min(alto, 0.45) if r == 0 else alto)
        for c, valor in enumerate(fila):
            cel = t.cell(r, c)
            cel.text = valor
            cel.fill.solid()
            cel.fill.fore_color.rgb = MENTA if r == 0 else BLANCO
            cel.margin_left = cel.margin_right = Inches(0.08)
            cel.margin_top = cel.margin_bottom = Inches(0.04)
            for p in cel.text_frame.paragraphs:
                p.alignment = PP_ALIGN.RIGHT if c in derecha else PP_ALIGN.LEFT
                for run in p.runs:
                    run.font.name, run.font.size, run.font.bold = SANS, Pt(size), r == 0
                    run.font.color.rgb = TINTA
    tbl_pr = s.shapes[-1]._element.graphic.graphicData.tbl.tblPr
    tbl_pr.set('bandRow', '0')
    tbl_pr.set('firstRow', '0')
    return t




def cifra(s, x, y, w, numero, etiqueta, sub):
    """Una tarjeta con un número grande, su etiqueta y una línea que lo explica."""
    tarjeta(s, x, y, w, 1.2)
    texto(s, x + 0.3, y + 0.12, w - 0.5, 0.6, [[(numero, {'size': 30, 'font': SERIF, 'color': PETROLEO}),
                                               ('  ' + etiqueta, {'size': 14, 'bold': True})]], espacio=0)
    texto(s, x + 0.3, y + 0.74, w - 0.5, 0.45, sub, size=12, color=GRIS)


# Portada ------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 6', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.8, 1.6, 'El MVP completo', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 7.4, 1.0, 'Corregir, eliminar sin perder el historial, y lo único que verá urgencias', size=20,
      color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 5.0, 8.0, 0.9, ['Tiphany Díaz · María Ferrer · Justine Hernández', 'Andrés Mendoza · Hernán Solano'],
      size=15, color=RGBColor(0xC9, 0xD6, 0xDD), espacio=3)
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '06-ficha-emergencia.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Tiphany abre, 10 segundos. Tiempo total: 6 minutos. Mostramos la aplicación real con una paciente inventada, '
         'Elena Vergara, y cerramos con números: calidad, seguridad y costo.')

# Daily Scrum --------------------------------------------------------
s = nueva()
titulo(s, 'Daily Scrum')
for i, (cab, items) in enumerate([
        ('Qué hicimos', ['Corregir y eliminar un registro sin borrar quién lo vio (H8).',
                         'La ficha de emergencia, elegida línea por línea (H9).',
                         'OWASP ZAP en cada cambio, con 0 hallazgos altos (H10). 15 de 15 puntos.']),
        ('Qué haremos', ['Llevar a la docente cómo un médico identifica a una paciente inconsciente (P-01, P-02).',
                         'Abrir la ficha con motivo y aviso a la paciente (PB-18).',
                         'AXON instalable en el teléfono.']),
        ('Qué problemas tuvimos', ['La etapa de ZAP necesitó cuatro intentos hasta entender el runner de GitLab.',
                                   'El diseño de la ficha pedía datos que el modelo no tiene (P-22).',
                                   'Una prueba de Selenium falló una vez por tiempo.'])]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.6, 3.85, 3.9)
    texto(s, x + 0.35, 1.85, 3.2, 0.6, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.6, 3.2, 2.8, items, size=15, espacio=12)
texto(s, 0.6, 5.85, 12.1, 0.8, [[('Planificación del 26 de octubre: ', {'bold': True}),
                                 ('cerramos cinco preguntas que venían desde el Sprint 3 antes de tocar el código '
                                  '(DEC-37 a DEC-41). PB-18 quedó fuera hasta que se decidan P-01 y P-02.', {})]],
      size=14, color=GRIS)
notas(s, 'Tiphany (Scrum Master), 35 segundos. Lo que hicimos, lo que haremos y lo que nos costó. Destaco la '
         'planificación: cerrar las cinco preguntas pendientes antes de empezar evitó que corregir y eliminar se frenara.')

# Historias del sprint -------------------------------------------------
s = nueva()
titulo(s, 'Historias del sprint')
cuadro(s, 0.6, 1.45, [3.0, 3.6, 2.9, 2.6], [
    ['Historia', 'Regla de negocio', 'Riesgo que cubre', 'Cómo se mide'],
    ['HU-05 · Corregir o eliminar un registro mío', 'Se corrige categoría, fecha y lugar; eliminar pide confirmación',
     'Borrar el rastro de quién vio un dato', 'CP-07: la Actividad suma y no pierde'],
    ['HU-06 · Elegir qué verá urgencias', 'Línea por línea, con el resumen de lo único que se verá',
     'Que la ficha muestre de más', 'CP-13: vacía, no expone nada'],
    ['PB-16 · Seguridad medida en cada cambio', 'OWASP ZAP contra la aplicación levantada; falla por riesgo alto',
     'Descubrir un problema al final', '0 altos en cada pipeline'],
], size=13, alto=0.85)
for i, (num, etq, sub) in enumerate([
        ('15 / 15', 'puntos', 'tres ítems comprometidos, tres hechos'),
        ('17 / 18', 'casos automatizados', 'falta CP-14, que llega con PB-18'),
        ('96 / 96', 'puntos de núcleo', 'el núcleo del backlog quedó completo')]):
    cifra(s, 0.6 + i * 4.1, 5.1, 3.85, num, etq, sub)
notas(s, 'María (Product Owner), 35 segundos. Dos historias de la paciente y una técnica. Con ellas se completa el núcleo '
         'del backlog: lo que falta depende de decisiones con la docente.')

# Demostración H8 ------------------------------------------------------
s = nueva()
titulo(s, 'Corregir y eliminar, sin perder el historial')
for i, (archivo, cab, sub) in enumerate([
        ('01-registro-sin-documento.jpg', 'Sin papel', 'Elena anotó su alergia sin el documento.'),
        ('02-corregir-con-papel.jpg', 'Corregir y adjuntar', 'Fotografía la nota; el registro pasa a «con documento».'),
        ('04-confirmar-eliminar.jpg', 'Eliminar pide confirmación', 'Dice qué pasa con los permisos y con la Actividad.'),
        ('05-actividad-eliminacion.jpg', 'El historial queda', 'La eliminación arriba; la consulta de la doctora sigue.')]):
    x = 0.75 + i * 3.1
    telefono(s, archivo, x, 1.35, h=4.55)
    texto(s, x - 0.1, 6.05, 2.5, 0.35, cab, size=14, bold=True, color=PETROLEO)
    texto(s, x - 0.1, 6.42, 2.5, 0.7, sub, size=11, color=GRIS, espacio=0)
notas(s, 'Justine, 45 segundos. Elena anotó su alergia sin el papel. Desde el registro lo fotografía y pasa a «con '
         'documento». Luego elimina una constancia que no necesita: la app pide confirmación y avisa que la Actividad no se '
         'borra. Arriba queda la eliminación y debajo sigue la consulta de la Dra. Rivera. Si la doctora tenía la consulta '
         'abierta, al recargar ya no ve lo eliminado.')

# Demostración H9 ------------------------------------------------------
s = nueva()
titulo(s, 'La ficha de emergencia: lo único que verá urgencias')
pic = s.shapes.add_picture(os.path.join(CAPS, '07-ficha-emergencia-pc.jpg'), Inches(0.6), Inches(1.4), width=Inches(8.3))
pic.line.color.rgb = BORDE
pic.line.width = Pt(1)
sombra(pic)
texto(s, 9.3, 1.45, 3.5, 5.4, [
    [('Ella decide, línea por línea.', {'bold': True, 'color': PETROLEO, 'size': 17})],
    'Cada registro de su cartilla puede ir o no en la ficha.',
    'El resumen dice qué se verá «y nada más»: ni documentos, ni la bitácora, ni el resto de la cartilla.',
    'Sin nada marcado, la ficha no expone ningún dato, y lo prueba CP-13.',
    [('Pendiente: ', {'bold': True}), ('quién la abre y cómo se avisa a la paciente (PB-18, P-01, P-02).', {})]],
    size=14, espacio=10)
notas(s, 'María, 30 segundos. Elena marcó su hipertensión, el Losartán y la alergia. El hemograma y la vacuna quedan '
         'fuera. Lo que no está es quién abre la ficha en una urgencia: eso depende de dos decisiones con la docente.')

# Seguridad: ZAP ---------------------------------------------------------
s = nueva()
titulo(s, 'Seguridad medida en cada cambio: OWASP ZAP')
cuadro(s, 0.6, 1.45, [1.5, 1.5, 1.7, 3.0], [
    ['Riesgo', 'Primer análisis', 'Con las cabeceras', 'Qué queda'],
    ['Alto', '0', '0', '—'],
    ['Medio', '2', '2', 'Un falso positivo y los estilos en línea'],
    ['Bajo', '4', '1', 'Una cabecera opcional'],
    ['Informativo', '3', '3', 'Sin riesgo'],
], size=13, alto=0.5, derecha=(1, 2))
texto(s, 0.6, 4.25, 7.7, 2.7, [
    [('Cómo funciona: ', {'bold': True}), ('el pipeline levanta la aplicación y ZAP la recorre sin atacarla. Si '
                                           'aparece un riesgo alto, el cambio no pasa.', {})],
    [('Qué corregimos: ', {'bold': True}), ('la aplicación ahora le dice al navegador qué puede cargar y ejecutar (CSP, '
                                            'Permissions-Policy, COOP y CORP).', {})],
    [('Qué sigue: ', {'bold': True}), ('mover los estilos en línea a la hoja de estilos para cerrar el aviso medio real.', {})]],
    size=14, espacio=10)
pic = s.shapes.add_picture(os.path.join(CAPS, '09-reporte-zap-resumen.jpg'), Inches(8.55), Inches(1.45), width=Inches(4.2))
pic.line.color.rgb = BORDE
pic.line.width = Pt(1)
sombra(pic)
notas(s, 'Andrés (seguridad y DevOps), 45 segundos. El primer análisis no encontró nada alto pero sí cabeceras que '
         'faltaban; las agregamos ese día y el segundo lo confirmó. De los dos medios, uno es un falso positivo y el otro es '
         'real: los estilos en línea del diseño. Lo cerramos en el Sprint 7.')

# Calidad: Sprint 5 contra Sprint 6 ------------------------------------
s = nueva()
titulo(s, 'Calidad: Sprint 5 → Sprint 6')
cuadro(s, 0.6, 1.4, [2.2, 3.0, 3.0, 3.9], [
    ['Indicador', 'Sprint 5', 'Sprint 6', 'Lectura'],
    ['Pruebas en cada cambio', '258 (29 en el navegador)', '293 (33 en el navegador)', 'CP-07 y CP-13 también de punta a punta'],
    ['Casos automatizados', '15 de 18', '17 de 18', 'Solo falta el de la historia que no entró'],
    ['Riesgo alto en ZAP', 'Sin análisis', '0, en cada pipeline', 'La seguridad dejó de revisarse al final'],
    ['Defectos', '6 hallados, 6 corregidos', '9 hallados: 6 corregidos, 3 abiertos', 'ZAP encontró seis'],
    ['Pipelines en verde', '10 de 12', '7 de 10', 'Los 3 rojos: configurar ZAP, no el producto'],
    ['Pantallas en teléfono y PC', 'Actividad', '3 de 3, a 375 y 1440 px', 'Acción de la retro cumplida'],
    ['Duración del pipeline', '5 min 15 s', '5 min 19 s', 'ZAP corre en paralelo a Selenium'],
], size=13, alto=0.56)
notas(s, 'Hernán (QA), 40 segundos. Sumamos 35 pruebas y dos casos automatizados. El pipeline tiene una etapa más y '
         'tarda solo 4 segundos más, porque ZAP corre al mismo tiempo que Selenium. Los tres pipelines en rojo fueron mientras '
         'configurábamos ZAP, ninguno por el producto.')

# Triple restricción ----------------------------------------------------
s = nueva()
titulo(s, 'Triple restricción al cierre del Sprint 6')
cuadro(s, 0.6, 1.45, [1.55, 4.6, 5.95], [
    ['', 'Dónde estamos', 'Qué decidimos y qué riesgo queda'],
    ['Alcance', 'Núcleo completo (96 puntos). Deseables: 8 de 16 hechos',
     'PB-18 espera P-01 y P-02; si no se deciden, la ficha se entrega configurable sin quien la abra'],
    ['Tiempo', 'Velocidad 21, 26, 24, 18 y 15; 5.1 horas por punto',
     'Comprometimos menos donde el trabajo era nuevo; desde el Sprint 3 completamos todo lo comprometido'],
    ['Recursos', 'Los mismos cinco roles; ZAP dentro del pipeline, sin compras',
     'Depende de la imagen de ZAP y de una descarga en cada análisis'],
    ['Calidad', '293 pruebas, 17 de 18 casos y 0 altos en ZAP',
     'Queda un aviso medio real (estilos en línea) para el Sprint 7'],
], size=13, alto=0.9)
notas(s, 'Andrés, 30 segundos. Alcance: el núcleo está completo y lo que falta no es técnico. Tiempo: bajamos el '
         'compromiso donde el trabajo era nuevo y lo cumplimos. Calidad: medida en cada cambio.')

# Presupuesto ---------------------------------------------------------
s = nueva()
titulo(s, 'Presupuesto al cierre del Sprint 6')
cuadro(s, 0.6, 1.45, [2.9, 2.1, 2.1], [
    ['', 'Sprint 5', 'Sprint 6'],
    ['Horas acumuladas', '552.5', '627.0'],
    ['Costo acumulado', '₦58,425', '₦66,210'],
    ['Costo por punto', '₦536.5', '₦534.0'],
    ['Proyección de la fase 1', '≈ ₦91,400', '≈ ₦84,000'],
    ['Saldo del presupuesto', '₦941,575', '₦933,790'],
], size=13, alto=0.55, derecha=(1, 2))
for i, (num, etq, sub) in enumerate([
        ('₦7,785', 'el Sprint 6', '74.5 horas; estimábamos ≈ ₦11,000 con PB-18'),
        ('69.7 %', 'de la fase 1', '₦66,210 de ₦95,000; 6.6 % del millón'),
        ('11.6 %', 'por debajo', 'la fase 1 cerraría en ≈ ₦84,000 con dos sprints más')]):
    cifra(s, 8.25, 1.45 + i * 1.35, 4.5, num, etq, sub)
texto(s, 0.6, 5.2, 7.4, 1.6, [
    [('Desvío: ', {'bold': True}), ('sin PB-18 el sprint costó un 29 % menos de lo estimado. Ese margen cubre PB-18 y la '
                                    'aplicación instalable en el Sprint 7.', {})]], size=14)
notas(s, 'Justine, 35 segundos. El sprint costó ₦7,785. Llevamos el 69.7 % de la fase 1 y, al ritmo actual, la cerramos '
         '11.6 % por debajo de lo presupuestado. El desvío se explica porque PB-18 no entró.')

# Factura ------------------------------------------------------------
s = nueva()
titulo(s, 'Factura del Sprint 6 · N.º 007')
cuadro(s, 0.6, 1.45, [2.3, 2.6, 1.0, 1.4], [
    ['Integrante', 'Rol', 'Horas', 'Importe'],
    ['Tiphany Díaz', 'Scrum Master', '10.5', '₦1,155'],
    ['María Ferrer', 'Product Owner', '11.5', '₦1,380'],
    ['Justine Hernández', 'Developer', '18.0', '₦1,800'],
    ['Andrés Mendoza', 'Developer', '17.0', '₦1,700'],
    ['Hernán Solano', 'Developer (QA)', '17.5', '₦1,750'],
    ['Total', '', '74.5', '₦7,785'],
], size=13, alto=0.5, derecha=(2, 3))
texto(s, 8.3, 1.45, 4.4, 5.6, [
    [('Qué se cobra', {'bold': True, 'color': PETROLEO})],
    'Corregir y eliminar registros (PB-08).',
    'Ficha de emergencia configurable (PB-17).',
    'Análisis OWASP ZAP en el pipeline y cabeceras de seguridad (PB-16).',
    'Pruebas, revisiones de acceso, revisión, retrospectiva y documentos.',
    [('Valor del sprint: ₦7,785.', {'bold': True})],
    'Saldo del presupuesto: ₦933,790.'], size=14, espacio=7)
texto(s, 0.6, 5.3, 7.3, 1.5, 'Horas al cierre del sprint según el registro de sesiones, a la tarifa de cada rol '
      '(₦1 = $1). No hubo otros gastos: todo lo que usamos es gratis o con licencia de estudiante.', size=13, color=GRIS)
notas(s, 'Justine, 15 segundos. La factura 007 cobra ₦7,785 por 74.5 horas, a la tarifa de cada rol.')

# Sprint 7 -------------------------------------------------------------
s = nueva()
titulo(s, 'Sprint 7: lo que falta y de qué depende')
cuadro(s, 0.6, 1.45, [2.3, 5.2, 1.3, 3.3], [
    ['Ítem', 'Qué', 'Pts', 'Depende de'],
    ['PB-18', 'Abrir la ficha en urgencias con motivo y aviso a la paciente', '8', 'P-01 y P-02, con la docente'],
    ['Nuevo (H10)', 'Instalar AXON en el teléfono como aplicación web', 'Por estimar', 'La Planning'],
    ['Acción de la retro', 'Quitar los estilos en línea que ZAP marca', '—', 'Andrés'],
    ['Acción de la retro', 'Base de datos propia para la suite de Selenium', '—', 'Hernán'],
], size=13, alto=0.62)
texto(s, 0.6, 4.75, 12.1, 1.6, [
    [('Para la docente: ', {'bold': True}), ('¿cómo identifica un médico a una paciente inconsciente sin poder buscarla, '
                                             'y cómo le avisamos a ella que abrieron su ficha?', {'italic': True})],
    [('Para la Product Owner: ', {'bold': True}), ('¿la ficha suma grupo sanguíneo y contacto de emergencia (P-22)?', {})]],
    size=15, espacio=10, color=PETROLEO)
notas(s, 'Tiphany, 25 segundos. Lo que queda depende de dos preguntas que traemos hoy: cómo se identifica a la paciente '
         'en una urgencia y cómo se le avisa. Con eso, PB-18 entra al Sprint 7.')

# Cierre -------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, 'Gracias', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 6', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))

prs.core_properties.title = 'AXON · Revisión del Sprint 6'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
