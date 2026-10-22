# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 3, con capturas de la app real.

Uso: py generar_pptx.py <carpeta de capturas> <salida.pptx>
"""
import os
import sys

from lxml import etree
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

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


def circulo(s, x, y, d, t, fondo=PETROLEO, color=BLANCO, size=16):
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = fondo
    c.line.fill.background()
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = t
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = SANS, Pt(size), True, color
    return c


def tarjeta(s, x, y, w, h, fondo=BLANCO):
    c = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    c.adjustments[0] = 0.08
    c.fill.solid()
    c.fill.fore_color.rgb = fondo
    c.line.color.rgb = BORDE
    c.line.width = Pt(0.75)
    return c


def columnas_de_telefonos(s, items, y=1.5, h=4.75, x0=0.6, ancho=12.13):
    """items: (archivo, título, texto). Una columna por captura, con su leyenda debajo."""
    col = ancho / len(items)
    for i, (archivo, t, d) in enumerate(items):
        x = x0 + i * col
        pic = telefono(s, archivo, x, y, h=h)
        ancho_pic = Emu(pic.width).inches
        texto(s, x, y + h + 0.2, min(col - 0.3, max(ancho_pic + 0.6, 2.6)), 0.95,
              [[(t, {'bold': True, 'size': 15})], [(d, {'size': 13, 'color': GRIS})]], espacio=2)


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


def notas(s, t):
    s.notes_slide.notes_text_frame.text = t


# 1 ---------------------------------------------------------------- portada
s = nueva(OSCURO)
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 3', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.2, 1.6, 'Mi cartilla es mía', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 6.8, 1.0, 'AXON, la cartilla médica digital que controla el paciente', size=20, color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '11-cartilla-lucia.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Presentamos el Sprint 3. Es el primer sprint en el que la aplicación hace algo útil de principio a fin para '
         'la paciente: guardar sus papeles médicos y volver a encontrarlos. Todo lo que van a ver sale de la aplicación '
         'corriendo, con datos inventados.')

# 1b --------------------------------------------------------------- sprint anterior
s = nueva()
titulo(s, 'Dónde quedó el Sprint 2')
for i, (num, etq, sub) in enumerate([('4 de 12', 'ítems del backlog', 'todos integrados en la rama principal'),
                                      ('21', 'puntos de historia', 'de 73 que comprometimos'),
                                      ('26', 'pruebas automáticas', 'todas en verde')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.55, 3.8, 1.85)
    texto(s, x + 0.35, 1.75, 3.2, 0.9, num, size=48, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.65, 3.2, 0.7, [[(etq, {'bold': True, 'size': 16})], [(sub, {'size': 13, 'color': GRIS})]], espacio=0)
for i, (cab, items) in enumerate([
        ('Qué entregamos', ['El esqueleto de la aplicación y la navegación de los cinco módulos (PB-01).',
                            'El modelo de datos en PostgreSQL (PB-04).',
                            'El ingreso de la paciente y el del profesional, cada uno solo a lo suyo (PB-02 y PB-03).']),
        ('Qué nos dejó para este sprint', ['Comprometer según la velocidad medida: 26 puntos, no 73.',
                                           'Construir primero el registro de cuenta, que faltaba (CR-14).',
                                           'Traer los documentos de ejemplo para la cartilla (PB-13).'])]):
    x = 0.6 + i * 6.15
    tarjeta(s, x, 3.75, 5.95, 3.1)
    texto(s, x + 0.4, 3.95, 5.2, 0.5, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.4, 4.6, 5.2, 2.2, items, size=15, espacio=10)
notas(s, 'Antes de empezar, dónde quedamos. En el Sprint 2 comprometimos 73 puntos y terminamos 21: la base, los datos y '
         'el ingreso de cada rol. Al probar descubrimos que faltaba que la paciente creara su cuenta. De ahí sale este '
         'sprint: un compromiso a la medida de lo que hacemos y el registro de cuenta primero.')

# 1c --------------------------------------------------------------- daily scrum
s = nueva()
titulo(s, 'Daily Scrum')
for i, (cab, items) in enumerate([
        ('Qué hicimos', ['La paciente crea su cuenta (H1b).',
                         'Ve su cartilla ordenada y abre el documento original (H2).',
                         'Agrega registros con foto, galería o PDF (H7).']),
        ('Qué haremos', ['Compartir por categorías y por tiempo (H3).',
                         'El canje y la consulta del profesional (H4).',
                         'Empezar el montaje de Selenium (PB-15).']),
        ('Qué problemas tuvimos', ['Los casos de Selenium se acumulan.',
                                   'Decisiones provisionales que esperan al Product Owner.',
                                   'La regla de la cédula se rehízo y la fecha falló en iPhone.'])]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.6, 3.85, 3.4)
    texto(s, x + 0.35, 1.85, 3.2, 0.6, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.6, 3.2, 2.3, items, size=16, espacio=14)
notas(s, 'En un minuto: hicimos la cuenta, la cartilla con su documento y la carga de registros. Haremos los permisos y '
         'el canje, y empezamos Selenium. Lo que nos frena: las pruebas de navegador se juntan y hay decisiones que el '
         'Product Owner todavía tiene que cerrar.')

# 1d --------------------------------------------------------------- historias de usuario
s = nueva()
titulo(s, 'Historias de usuario del Sprint 3')
cuadro(s, 0.6, 1.5, [1.9, 6.3, 0.9, 0.7, 2.3], [
    ['Historia', 'Enunciado', 'Ítem', 'Pts', 'Estado'],
    ['HU-13 · Crear mi cuenta', 'Como paciente, quiero crear mi propia cuenta con mi cédula y una clave, para empezar '
     'a guardar mi cartilla sin depender de que alguien más me registre.', 'PB-20', '5', 'Hecha (falta Selenium)'],
    ['HU-04 · Ver la cartilla', 'Como paciente, quiero ver mi cartilla organizada, para encontrar rápido lo que me '
     'piden en la consulta.', 'PB-07', '5', 'Hecha (falta Selenium)'],
    ['HU-11 · Procedencia', 'Como profesional de salud, quiero distinguir de dónde viene cada dato, para saber cuánto '
     'peso darle durante la atención.', 'PB-06', '5', 'Hecha (falta Selenium)'],
    ['HU-03 · Guardar un registro', 'Como paciente, quiero guardar un registro con la foto o el archivo del papel, para '
     'conservar información que hoy recibo suelta y termino perdiendo.', 'PB-05', '8', 'Hecha (falta Selenium)'],
    ['RF-16 · Datos sintéticos', 'Usar únicamente datos sintéticos: documentos de ejemplo marcados como tales.',
     'PB-13', '3', 'Hecho'],
], size=12, alto=0.85, derecha=(3,))
texto(s, 0.6, 6.4, 12.1, 0.6, 'PB-13 no es una historia: cumple el requisito RF-16. La prueba de Selenium de las cuatro '
      'historias llega con PB-15.', size=13, color=GRIS)
notas(s, 'Estas son las historias del sprint, con el enunciado tal como está en el backlog. Las cuatro quedaron hechas; '
         'les falta su prueba de navegador, que llega con la suite de Selenium.')

# 2 ---------------------------------------------------------------- objetivo
s = nueva()
titulo(s, 'Lo que nos propusimos')
texto(s, 0.6, 1.55, 6.6, 1.9,
      'Que la paciente pueda crear su cuenta, ver su cartilla organizada, abrir el documento original de cada registro '
      'y agregar registros nuevos con una foto del papel.', size=22, font=SERIF, color=PETROLEO)
pasos = [('Crear la cuenta', 'Con su cédula, su nombre y una clave.'),
         ('Ver la cartilla', 'Ordenada por tipo, lo más reciente primero.'),
         ('Abrir el documento', 'El papel original, dentro del registro.'),
         ('Agregar con una foto', 'Desde la cámara, la galería o un PDF.')]
for i, (t, d) in enumerate(pasos):
    y = 3.75 + i * 0.82
    circulo(s, 0.6, y, 0.52, str(i + 1))
    texto(s, 1.35, y - 0.02, 5.6, 0.7, [[(t, {'bold': True, 'size': 17})], [(d, {'size': 14, 'color': GRIS})]], espacio=0)
telefono(s, '15-agregar-lucia.jpg', 8.0, 1.0, h=6.0)
texto(s, 10.95, 2.4, 1.9, 2.6, ['Una historia completa para mostrar en la revisión.',
                                'Por eso adelantamos la carga de registros y dejamos los permisos para el Sprint 4.'],
      size=13, color=GRIS, espacio=8)
notas(s, 'El objetivo fue una historia completa, no piezas sueltas. Para lograrlo cambiamos el orden: adelantamos la '
         'carga de registros y pasamos la creación de permisos al Sprint 4, junto con el canje, porque un código que '
         'nadie puede canjear todavía no se puede mostrar.')

# 3 ---------------------------------------------------------------- resultado
s = nueva()
titulo(s, 'Entregamos todo lo comprometido')
for i, (num, etq, sub) in enumerate([('5 de 5', 'ítems del backlog', 'todos integrados en la rama principal'),
                                      ('26', 'puntos de historia', 'en el Sprint 2 fueron 21'),
                                      ('130', 'pruebas automáticas', 'todas en verde')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.55, 3.8, 1.85)
    texto(s, x + 0.35, 1.75, 3.2, 0.9, num, size=48, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.65, 3.2, 0.7, [[(etq, {'bold': True, 'size': 16})], [(sub, {'size': 13, 'color': GRIS})]], espacio=0)
filas = [('PB-20', 'Registro de cuenta del paciente', '5'), ('PB-07', 'Vista de la cartilla por categoría', '5'),
         ('PB-06', 'Visor del documento con sus estados', '5'), ('PB-13', 'Datos de prueba sintéticos', '3'),
         ('PB-05', 'Carga de registros con foto, galería o PDF', '8')]
tabla = s.shapes.add_table(len(filas) + 1, 3, Inches(0.6), Inches(3.8), Inches(12.1), Inches(3.0)).table
tabla.columns[0].width, tabla.columns[1].width, tabla.columns[2].width = Inches(1.6), Inches(8.9), Inches(1.6)
for c, t in enumerate(['Ítem', 'Qué es', 'Puntos']):
    tabla.cell(0, c).text = t
for r, fila in enumerate(filas, start=1):
    for c, t in enumerate(fila):
        tabla.cell(r, c).text = t
for r in range(len(filas) + 1):
    for c in range(3):
        cel = tabla.cell(r, c)
        cel.fill.solid()
        cel.fill.fore_color.rgb = MENTA if r == 0 else BLANCO
        cel.margin_left = cel.margin_right = Inches(0.12)
        for p in cel.text_frame.paragraphs:
            p.alignment = PP_ALIGN.RIGHT if c == 2 else PP_ALIGN.LEFT
            for run in p.runs:
                run.font.name, run.font.size, run.font.bold = SANS, Pt(15), r == 0
                run.font.color.rgb = TINTA
tbl_pr = s.shapes[-1]._element.graphic.graphicData.tbl.tblPr
tbl_pr.set('bandRow', '0')
tbl_pr.set('firstRow', '0')
notas(s, 'Comprometimos cinco ítems y 26 puntos, y los cinco entraron. Cuatro quedan como hechos, pero les falta su '
         'prueba de Selenium, que automatizamos todas juntas más adelante. Hoy los cubren pruebas de la capa web y de '
         'servicios.')

# 4 ---------------------------------------------------------------- demo 1
s = nueva()
titulo(s, 'Crear la cuenta')
columnas_de_telefonos(s, [
    ('01-registro.jpg', 'Lo que falta, por su nombre', 'Nunca «campos obligatorios». La revisión la hace el servidor.'),
    ('09-cuenta-creada.jpg', 'Cuenta creada', 'Vuelve al ingreso con un aviso; crear la cuenta no abre sesión.'),
    ('10-cartilla-vacia.jpg', 'Cartilla vacía', 'Una cuenta nueva empieza en cero y no ve nada de nadie más.')])
notas(s, 'La paciente crea su cuenta sola. Si algo falta, el mensaje dice qué. La cédula acepta todos los formatos '
         'panameños, también los de extranjeros. Al terminar vuelve al ingreso: crear la cuenta no deja la sesión abierta.')

# 5 ---------------------------------------------------------------- demo 2
s = nueva()
titulo(s, 'La cartilla y sus documentos')
columnas_de_telefonos(s, [
    ('11-cartilla-lucia.jpg', 'Ordenada por tipo', 'Cada registro dice de cuándo es, dónde se lo dieron y si tiene el papel.'),
    ('12-detalle-foto-lucia.jpg', 'El papel original', 'Se abre dentro del registro; no tiene un enlace que se pueda adivinar.'),
    ('14-sin-documento-lucia.jpg', 'Sin documento', 'Lo que escribió la paciente se marca distinto, y el médico lo verá así.')])
notas(s, 'La cartilla se ordena sola por tipo y fecha. Con documento lleva borde continuo; lo que dijo la paciente, '
         'punteado, para que se distinga incluso impreso. El documento solo se abre con la sesión de su dueña.')

# 6 ---------------------------------------------------------------- demo 3
s = nueva()
titulo(s, 'Agregar un registro')
columnas_de_telefonos(s, [
    ('15-agregar-lucia.jpg', 'Primero el papel', 'Un toque abre la cámara; también acepta galería o PDF.'),
    ('16-faltan-lucia.jpg', 'Lo que falta', 'Si falta un dato no se guarda nada y se dice cuál.'),
    ('17-foto-lucia.jpg', 'Foto tomada', 'La vista previa confirma que el papel salió bien.'),
    ('19-guardado-lucia.jpg', 'Guardado', 'Aparece en su grupo, marcado con documento.')], h=4.6)
notas(s, 'Es lo nuevo de este sprint. La foto se toma con la cámara del teléfono, sin pedir permisos especiales. Probándolo '
         'en un iPhone vimos que hacía falta poder subir una foto de la galería, y lo agregamos antes de cerrar.')

# 7 ---------------------------------------------------------------- escritorio
s = nueva()
titulo(s, 'Y en una computadora')
telefono(s, '20-cartilla-escritorio.jpg', 0.6, 1.5, w=8.6)
texto(s, 9.65, 1.6, 3.1, 4.5, ['Es la misma página, no una versión aparte.',
                               'La navegación pasa a la izquierda y los grupos se acomodan en columnas.',
                               'Pensamos primero en el teléfono, porque es donde la paciente tiene el papel en la mano.'],
      size=16, color=TINTA, espacio=14)
notas(s, 'La aplicación es una web adaptable, no una app que se instala. La misma página se ve bien en el teléfono y en '
         'una computadora.')

# 8 ---------------------------------------------------------------- calidad y seguridad
s = nueva()
titulo(s, 'Calidad y seguridad')
bloques = [('130', 'pruebas automáticas en verde', 'Cubren los criterios de cada historia construida.'),
           ('3 de 18', 'casos de prueba automatizados', 'Los de Selenium llegan juntos con su hito, más adelante.'),
           ('7', 'hallazgos de seguridad atendidos', 'Seis corregidos y uno aceptado por escrito, antes de integrar cada entrega.'),
           ('1', 'iPhone real', 'Probarlo ahí destapó un defecto del campo de fecha, corregido a tiempo.')]
for i, (num, etq, d) in enumerate(bloques):
    x = 0.6 + (i % 2) * 4.15
    y = 1.55 + (i // 2) * 2.7
    tarjeta(s, x, y, 3.9, 2.45)
    texto(s, x + 0.35, y + 0.25, 3.3, 0.85, num, size=40, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 1.1, 3.3, 1.2, [[(etq, {'bold': True, 'size': 16})], [(d, {'size': 13, 'color': GRIS})]], espacio=2)
telefono(s, '24-pro-sin-acceso.jpg', 9.55, 1.75, w=3.15)
texto(s, 9.55, 5.45, 3.2, 1.1, 'Un profesional con sesión que escribe la dirección de una cartilla no la ve.',
      size=13, color=GRIS)
notas(s, 'Antes de integrar cada entrega revisamos sus criterios de aceptación uno por uno y la revisamos contra la '
         'regla de acceso: tener cuenta de profesional no da acceso a nada. Esa revisión encontró siete cosas que las '
         'pruebas no veían; seis se corrigieron y una quedó aceptada como riesgo, por escrito.')

# 9 ---------------------------------------------------------------- velocidad
s = nueva()
titulo(s, 'Velocidad')
datos = CategoryChartData()
datos.categories = ['Sprint 2', 'Sprint 3']
datos.add_series('Puntos completados', (21, 26))
graf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(6.8), Inches(5.2), datos).chart
graf.has_legend = False
graf.has_title = True
graf.chart_title.text_frame.text = 'Puntos de historia completados'
tp = graf.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(14), False, SANS
tp.runs[0].font.color.rgb = GRIS
serie = graf.series[0]
serie.format.fill.solid()
serie.format.fill.fore_color.rgb = PETROLEO
graf.plots[0].gap_width = 90
graf.plots[0].has_data_labels = True
dl = graf.plots[0].data_labels
dl.font.size, dl.font.name, dl.font.bold = Pt(20), SANS, True
dl.font.color.rgb = TINTA
dl.position = XL_LABEL_POSITION.OUTSIDE_END
va = graf.value_axis
va.visible = False
va.has_major_gridlines = False
va.maximum_scale = 30
ca = graf.category_axis
ca.tick_labels.font.size, ca.tick_labels.font.name = Pt(14), SANS
ca.tick_labels.font.color.rgb = GRIS
ca.format.line.color.rgb = BORDE
texto(s, 8.0, 1.7, 4.7, 4.8, [
    [('De 21 a 26 puntos.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'En el Sprint 2 el borrador comprometía 73 puntos y terminamos 21. En este nos comprometimos con 26, lo que '
    'mostramos que podemos hacer, y entró todo.',
    'Quedan 49 puntos de lo esencial del producto: unos dos sprints a este ritmo.'], size=16, espacio=12)
notas(s, 'La lección del Sprint 2 fue comprometernos de más. Esta vez el compromiso salió de la velocidad que ya '
         'teníamos medida y se cumplió completo.')

# 10 --------------------------------------------------------------- retro
s = nueva()
titulo(s, 'Retrospectiva')
for i, (cab, items, tinte) in enumerate([
        ('Qué funcionó', ['Una historia completa para cada revisión.',
                          'Revisar criterios y seguridad antes de integrar.',
                          'Probar en un teléfono real, no solo en la computadora.'], MENTA),
        ('Qué nos costó', ['Los casos de Selenium se acumulan para un solo hito.',
                           'Decisiones provisionales que esperan al Product Owner.',
                           'No anotamos horas ni las fechas de las ceremonias.'], RGBColor(0xFB, 0xEE, 0xEC))]):
    x = 0.6 + i * 6.15
    tarjeta(s, x, 1.55, 5.95, 4.9, fondo=tinte)
    texto(s, x + 0.45, 1.85, 5.1, 0.6, cab, size=22, font=SERIF, color=TINTA)
    for j, it in enumerate(items):
        y = 2.75 + j * 1.15
        circulo(s, x + 0.45, y + 0.02, 0.42, str(j + 1), fondo=PETROLEO if i == 0 else RGBColor(0xA4, 0x3A, 0x30), size=14)
        texto(s, x + 1.1, y, 4.5, 1.0, it, size=16)
notas(s, 'Lo que más nos sirvió fue revisar cada entrega antes de integrarla y probar en un teléfono real. Lo que nos '
         'costó: las pruebas de navegador se nos están juntando, y hay decisiones que el Product Owner tiene que cerrar.')

# 11 --------------------------------------------------------------- sprint 4
s = nueva()
titulo(s, 'Sprint 4: la demo del canje')
texto(s, 0.6, 1.55, 7.6, 1.4,
      'La paciente comparte un código con lo que decide mostrar y por cuánto tiempo; el profesional lo canjea y ve solo '
      'eso, y si ella lo revoca deja de verlo en el momento.', size=19, font=SERIF, color=PETROLEO)
for i, (pb, t, pts) in enumerate([('PB-09', 'Creación de permiso por categorías y tiempo', '8'),
                                  ('PB-11', 'Estados del permiso y revocación', '5'),
                                  ('PB-10', 'Canje y vista del profesional', '8'),
                                  ('PB-19', 'Pedir más alcance (si da el tiempo)', '3')]):
    y = 3.35 + i * 0.78
    tarjeta(s, 0.6, y, 7.6, 0.62)
    texto(s, 0.85, y + 0.14, 1.2, 0.4, pb, size=15, bold=True, color=PETROLEO)
    texto(s, 2.05, y + 0.14, 5.0, 0.4, t, size=15)
    texto(s, 7.0, y + 0.14, 1.0, 0.4, pts + ' pts', size=15, color=GRIS, align=PP_ALIGN.RIGHT)
texto(s, 0.6, 6.55, 7.6, 0.5, '24 puntos, o 21 sin la ampliación.', size=14, color=GRIS)
telefono(s, '23-pro-canjear.jpg', 9.2, 1.5, h=4.85)
texto(s, 9.2, 6.5, 3.6, 0.6, 'La pantalla del profesional ya existe; el canje se conecta ahora.', size=13, color=GRIS)
notas(s, 'El próximo sprint junta la creación de permisos con el canje, para poder mostrar el recorrido completo entre '
         'la paciente y el profesional. Antes hay que decidir cómo se entera la pantalla del profesional de que el '
         'permiso se revocó.')

# 12 --------------------------------------------------------------- factura
s = nueva()
titulo(s, 'Factura del Sprint 3 · N.º 004')
cuadro(s, 0.6, 1.45, [2.3, 2.6, 1.0, 1.4], [
    ['Integrante', 'Rol', 'Horas', 'Importe'],
    ['Tiphany Díaz', 'Scrum Master', '20.5', '₦2,255'],
    ['María Ferrer', 'Product Owner', '27.5', '₦3,300'],
    ['Justine Hernández', 'Developer', '22.5', '₦2,250'],
    ['Andrés Mendoza', 'Developer', '20.5', '₦2,050'],
    ['Hernán Solano', 'Developer (QA)', '25.5', '₦2,550'],
    ['Total', '', '116.5', '₦12,405'],
], size=13, alto=0.5, derecha=(2, 3))
texto(s, 8.3, 1.45, 4.4, 5.5, [
    [('Qué se cobra', {'bold': True, 'color': PETROLEO})],
    'Sprint 3: cuenta, cartilla y carga de registros (26 puntos).',
    'Los cinco ítems comprometidos, integrados en la rama principal.',
    'Evidencias: 130 pruebas en verde, capturas de la app y el repositorio.',
    [('Valor del sprint: ₦12,405.', {'bold': True})]], size=14, espacio=8)
texto(s, 0.6, 5.3, 7.3, 1.5, 'Horas estimadas a partir de las sesiones de trabajo y del repositorio, a la tarifa de cada '
      'rol (₦1 = $1). No hubo otros gastos: todo lo que usamos es gratis o con licencia de estudiante.', size=13, color=GRIS)
notas(s, 'La factura 004 cobra ₦12,405 por 116.5 horas, a la tarifa de cada rol. Las horas son estimadas porque en este '
         'sprint todavía no llevábamos el registro por sesión.')

# 13 --------------------------------------------------------------- cierre
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, '¿Preguntas?', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 3', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))
notas(s, 'Cerramos con preguntas. Si hay tiempo, mostramos la aplicación en vivo desde un teléfono.')

prs.core_properties.title = 'AXON · Revisión del Sprint 3'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
