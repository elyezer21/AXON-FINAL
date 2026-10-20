# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 2, con capturas de la app al cierre de ese sprint.

Mismo estilo y utilidades que generar_pptx.py (Sprint 3).

Uso: py generar_pptx_sprint2.py <carpeta de capturas> <salida.pptx>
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


def notas(s, t):
    s.notes_slide.notes_text_frame.text = t



def tabla_items(s, filas, y, alto):
    tabla = s.shapes.add_table(len(filas) + 1, 3, Inches(0.6), Inches(y), Inches(12.1), Inches(alto)).table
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


def leyenda(s, x, y, w, t, d):
    texto(s, x, y, w, 0.95, [[(t, {'bold': True, 'size': 15})], [(d, {'size': 13, 'color': GRIS})]], espacio=2)


# 1 ---------------------------------------------------------------- portada
s = nueva(OSCURO)
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 2', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.6, 1.6, 'Cimientos e identidad', size=56, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 6.8, 1.0, 'AXON, la cartilla médica digital que controla el paciente', size=20, color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '01-ingreso.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Presentamos el Sprint 2. Es el sprint en el que el prototipo pasó a ser una aplicación de verdad: con base de '
         'datos, sesión y reglas de acceso. Todo lo que van a ver sale de la aplicación corriendo, con datos inventados.')

# 2 ---------------------------------------------------------------- objetivo
s = nueva()
titulo(s, 'Lo que nos propusimos')
texto(s, 0.6, 1.55, 6.6, 1.9,
      'Que la paciente y el profesional puedan entrar a la aplicación, cada uno solo a lo suyo, sobre una base con datos '
      'reales y control de acceso.', size=22, font=SERIF, color=PETROLEO)
pasos = [('La base de la aplicación', 'Spring Boot, PostgreSQL y el esquema con migraciones.'),
         ('Entrar como paciente', 'Con su cédula y su clave, y ver su cartilla.'),
         ('Entrar como profesional', 'Con su idoneidad y su clave, sin ver a nadie.'),
         ('El diseño en cada pantalla', 'El diseño v4 y la navegación de cinco módulos.')]
for i, (t, d) in enumerate(pasos):
    y = 3.75 + i * 0.82
    circulo(s, 0.6, y, 0.52, str(i + 1))
    texto(s, 1.35, y - 0.02, 5.6, 0.7, [[(t, {'bold': True, 'size': 17})], [(d, {'size': 14, 'color': GRIS})]], espacio=0)
telefono(s, '04-modulo-pendiente.jpg', 8.0, 1.0, h=6.0)
texto(s, 10.95, 2.4, 1.9, 2.6, ['Partimos del prototipo de 20 pantallas.',
                                'Las mismas pantallas, ahora con sesión, base de datos y reglas detrás.'],
      size=13, color=GRIS, espacio=8)
notas(s, 'El punto de partida fue el prototipo de 20 pantallas. Lo primero fue la base, porque sin ella nadie del equipo '
         'podía trabajar en paralelo: el esqueleto, el modelo de datos y el ingreso de los dos roles.')

# 3 ---------------------------------------------------------------- resultado
s = nueva()
titulo(s, 'Lo que quedó funcionando')
for i, (num, etq, sub) in enumerate([('4', 'ítems del backlog', 'integrados en la rama principal'),
                                      ('21', 'puntos de historia', 'nuestra primera velocidad medida'),
                                      ('26', 'pruebas automáticas', 'todas en verde')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.55, 3.8, 1.85)
    texto(s, x + 0.35, 1.75, 3.2, 0.9, num, size=48, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.65, 3.2, 0.7, [[(etq, {'bold': True, 'size': 16})], [(sub, {'size': 13, 'color': GRIS})]], espacio=0)
tabla_items(s, [('PB-01', 'Base de la aplicación, navegación y roles', '3'),
                ('PB-04', 'Modelo de datos y persistencia en PostgreSQL', '8'),
                ('PB-02', 'Ingreso de la paciente', '5'),
                ('PB-03', 'Ingreso del profesional', '5')], 3.8, 2.5)
notas(s, 'Terminamos cuatro ítems y 21 puntos. Los dos de ingreso quedan como hechos, pero les falta su prueba de '
         'Selenium, que llega cuando montemos la suite. Hoy los cubren pruebas de la capa web.')

# 4 ---------------------------------------------------------------- demo paciente
s = nueva()
titulo(s, 'La paciente entra')
telefono(s, '01-ingreso.jpg', 0.6, 1.5, h=4.75)
leyenda(s, 0.6, 6.45, 3.2, 'Cédula y clave', 'Nadie abre su cartilla sin su código.')
telefono(s, '02-registrarme-aviso.jpg', 4.45, 1.5, h=4.75)
leyenda(s, 4.45, 6.45, 3.2, '«Registrarme»', 'Las cuentas vienen cargadas; el botón lo avisa.')
telefono(s, '03-cartilla-diagnosticos.jpg', 8.4, 2.2, w=4.3)
leyenda(s, 8.4, 2.2 + 4.3 * 612 / 750 + 0.25, 4.3, 'Su cartilla', 'Agrupada por tipo; cada registro dice si tiene el papel.')
notas(s, 'La paciente entra con su cédula y su clave y ve su cartilla agrupada por tipo. En esta versión las cuentas '
         'vienen cargadas por el equipo: al probarlo vimos que hacía falta poder crear la cuenta, y lo registramos como '
         'un cambio de requisitos para el siguiente sprint.')

# 5 ---------------------------------------------------------------- demo profesional
s = nueva()
titulo(s, 'El profesional entra, y no ve nada')
telefono(s, '05-pro-ingreso.jpg', 0.6, 1.5, h=4.75)
leyenda(s, 0.6, 6.45, 3.2, 'Idoneidad y clave', 'Su propia puerta, separada de la paciente.')
telefono(s, '06-pro-canjear.jpg', 4.45, 1.5, h=4.75)
leyenda(s, 4.45, 6.45, 3.2, 'Solo un código', 'Sin buscador ni lista de pacientes.')
texto(s, 8.4, 1.75, 4.3, 4.6, [
    [('Tener cuenta no da acceso a nada.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'Lo único que puede hacer el profesional es teclear el código que le dé la paciente.',
    'El canje se conecta en un sprint siguiente; mientras tanto, la pantalla está vacía a propósito.'], size=16, espacio=12)
notas(s, 'Esta es la regla del proyecto: el profesional con cuenta no ve ninguna cartilla. Su pantalla de inicio es solo '
         'el campo del código. No hay forma de buscar o listar pacientes, y eso no es un pendiente: es el diseño.')

# 6 ---------------------------------------------------------------- navegación y diseño
s = nueva()
titulo(s, 'Cinco módulos y el diseño v4')
telefono(s, '04-modulo-pendiente.jpg', 0.6, 1.5, h=5.4)
texto(s, 4.2, 1.7, 8.4, 4.8, [
    [('Cartilla, Permisos, Compartir, Emergencia y Actividad.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'La barra de abajo ya lleva a los cinco módulos. Los que todavía no tienen lógica lo dicen y nombran el hito que los conecta.',
    'El diseño v4 quedó aplicado en todas las pantallas: colores, tipografía e íconos. Lo adoptamos con una decisión registrada, '
    'porque cambiaba la paleta del prototipo.',
    'Los identificadores que usan las pruebas siguen la especificación, no el diseño, para que los casos de prueba no cambien.'],
    size=16, espacio=14)
notas(s, 'La navegación completa está desde ahora, aunque varios módulos todavía no hagan nada. Así cada hito siguiente '
         'solo conecta su pantalla.')

# 7 ---------------------------------------------------------------- calidad y seguridad
s = nueva()
titulo(s, 'Calidad y seguridad')
bloques = [('26', 'pruebas automáticas en verde', 'Las reglas de acceso de cada rol, los intentos fallidos y el sembrado.'),
           ('0 de 18', 'casos de prueba automatizados', 'La suite de Selenium todavía no está montada.'),
           ('2', 'puertas separadas', 'Una para la paciente y otra para el profesional, cada una con su sesión.'),
           ('0', 'hallazgos que bloqueen', 'La revisión de seguridad dejó cuatro anotados para el despliegue.')]
for i, (num, etq, d) in enumerate(bloques):
    x = 0.6 + (i % 2) * 4.15
    y = 1.55 + (i // 2) * 2.7
    tarjeta(s, x, y, 3.9, 2.45)
    texto(s, x + 0.35, y + 0.25, 3.3, 0.85, num, size=40, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 1.1, 3.3, 1.2, [[(etq, {'bold': True, 'size': 16})], [(d, {'size': 13, 'color': GRIS})]], espacio=2)
telefono(s, '07-pro-sin-acceso.jpg', 9.55, 1.75, w=3.15)
texto(s, 9.55, 5.45, 3.2, 1.1, 'Un profesional con sesión que escribe la dirección de la cartilla no la ve.',
      size=13, color=GRIS)
notas(s, 'Antes de integrar revisamos el cambio contra la regla de acceso. No hubo nada que bloqueara; quedaron cuatro '
         'puntos para cuando haya despliegue, como la cookie solo por HTTPS. Los intentos fallidos de ingreso se guardan '
         'en una tabla propia que no se puede editar.')

# 8 ---------------------------------------------------------------- velocidad
s = nueva()
titulo(s, 'Velocidad')
datos = CategoryChartData()
datos.categories = ['Borrador del compromiso', 'Completado']
datos.add_series('Puntos', (73, 21))
graf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(6.8), Inches(5.2), datos).chart
graf.has_legend = False
graf.has_title = True
graf.chart_title.text_frame.text = 'Puntos de historia del Sprint 2'
tp = graf.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(14), False, SANS
tp.runs[0].font.color.rgb = GRIS
serie = graf.series[0]
serie.format.fill.solid()
serie.format.fill.fore_color.rgb = PETROLEO
borrador = serie.points[0].format.fill
borrador.solid()
borrador.fore_color.rgb = BORDE
graf.plots[0].gap_width = 90
graf.plots[0].has_data_labels = True
dl = graf.plots[0].data_labels
dl.font.size, dl.font.name, dl.font.bold = Pt(20), SANS, True
dl.font.color.rgb = TINTA
dl.position = XL_LABEL_POSITION.OUTSIDE_END
va = graf.value_axis
va.visible = False
va.has_major_gridlines = False
va.maximum_scale = 85
ca = graf.category_axis
ca.tick_labels.font.size, ca.tick_labels.font.name = Pt(14), SANS
ca.tick_labels.font.color.rgb = GRIS
ca.format.line.color.rgb = BORDE
texto(s, 8.0, 1.7, 4.7, 4.8, [
    [('Primera velocidad: 21 puntos.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'El borrador comprometía 73 puntos en una semana, sin saber todavía a qué ritmo trabajamos. Terminamos 21: la base '
    'sobre la que se construye lo demás.',
    'Quedan 75 puntos de lo esencial: unos cuatro sprints a este ritmo. El Sprint 3 se compromete a partir de esta cifra.'],
    size=16, espacio=12)
notas(s, 'Nos comprometimos de más. Ahora tenemos una velocidad medida y el próximo compromiso sale de ahí, no de lo que '
         'quisiéramos terminar.')

# 9 ---------------------------------------------------------------- retro
s = nueva()
titulo(s, 'Retrospectiva')
for i, (cab, items, tinte) in enumerate([
        ('Qué funcionó', ['Empezar por la base: sin ella nadie trabaja en paralelo.',
                          'Una puerta para cada rol desde el primer día.',
                          'Anotar cada decisión con lo que descartamos.'], MENTA),
        ('Qué nos costó', ['Comprometimos 73 puntos y terminamos 21.',
                           'Faltaba poder crear la cuenta; lo vimos al probar.',
                           'No registramos las ceremonias ni la retro.'], RGBColor(0xFB, 0xEE, 0xEC))]):
    x = 0.6 + i * 6.15
    tarjeta(s, x, 1.55, 5.95, 4.9, fondo=tinte)
    texto(s, x + 0.45, 1.85, 5.1, 0.6, cab, size=22, font=SERIF, color=TINTA)
    for j, it in enumerate(items):
        y = 2.75 + j * 1.15
        circulo(s, x + 0.45, y + 0.02, 0.42, str(j + 1), fondo=PETROLEO if i == 0 else RGBColor(0xA4, 0x3A, 0x30), size=14)
        texto(s, x + 1.1, y, 4.5, 1.0, it, size=16)
notas(s, 'La retro de este sprint no la dejamos escrita en su momento; esto es lo que reconstruimos y el equipo lo '
         'confirma. Lo principal: empezar por la base fue lo correcto, y comprometer 73 puntos no.')

# 10 --------------------------------------------------------------- sprint 3
s = nueva()
titulo(s, 'Sprint 3: mi cartilla es mía')
texto(s, 0.6, 1.55, 7.6, 1.4,
      'La paciente crea su cuenta, ve su cartilla, abre el papel original de cada registro y agrega registros nuevos con '
      'una foto.', size=19, font=SERIF, color=PETROLEO)
for i, (pb, t, pts) in enumerate([('PB-20', 'Registro de cuenta de la paciente', '5'),
                                  ('PB-07', 'Vista de la cartilla por categoría', '5'),
                                  ('PB-06', 'Visor del documento', '5'),
                                  ('PB-13', 'Archivos de ejemplo sintéticos', '3'),
                                  ('PB-05', 'Carga de registros con foto', '8')]):
    y = 3.0 + i * 0.72
    tarjeta(s, 0.6, y, 7.6, 0.6)
    texto(s, 0.85, y + 0.13, 1.2, 0.4, pb, size=15, bold=True, color=PETROLEO)
    texto(s, 2.05, y + 0.13, 5.0, 0.4, t, size=15)
    texto(s, 7.0, y + 0.13, 1.0, 0.4, pts + ' pts', size=15, color=GRIS, align=PP_ALIGN.RIGHT)
texto(s, 0.6, 6.7, 7.6, 0.5, '26 puntos, cerca de la velocidad que medimos.', size=14, color=GRIS)
telefono(s, '02-registrarme-aviso.jpg', 9.2, 1.5, h=4.85)
texto(s, 9.2, 6.5, 3.6, 0.6, 'Este aviso se reemplaza por el registro real de la cuenta.', size=13, color=GRIS)
notas(s, 'El próximo sprint completa la historia de la paciente. Primero el registro de la cuenta, que entró como cambio '
         'de requisitos, y después la cartilla con sus documentos y la carga con foto.')

# 11 --------------------------------------------------------------- cierre
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, '¿Preguntas?', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 2', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))
notas(s, 'Cerramos con preguntas. Si hay tiempo, mostramos el ingreso en vivo desde un teléfono.')

prs.core_properties.title = 'AXON · Revisión del Sprint 2'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
