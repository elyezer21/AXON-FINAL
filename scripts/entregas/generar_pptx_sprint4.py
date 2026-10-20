# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 4, con capturas de la app real.

Uso: py generar_pptx_sprint4.py <carpeta de capturas> <salida.pptx>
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


# 1 ---------------------------------------------------------------- portada
s = nueva(OSCURO)
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 4', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.6, 1.6, 'La demo del canje', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 6.8, 1.0, 'AXON, la cartilla médica digital que controla el paciente', size=20, color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '06-consulta.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Presentamos el Sprint 4. Es el sprint de la regla que sostiene todo el producto: tener cuenta de profesional '
         'no da acceso a nada si la paciente no lo abre. Todo sale de la aplicación corriendo, con datos inventados.')

# 2 ---------------------------------------------------------------- objetivo
s = nueva()
titulo(s, 'Lo que nos propusimos')
texto(s, 0.6, 1.55, 6.6, 1.9,
      'Que la paciente comparta un código con lo que decide mostrar y por cuánto tiempo, que el profesional vea solo '
      'eso y que deje de verlo en cuanto ella lo revoque.', size=22, font=SERIF, color=PETROLEO)
pasos = [('Compartir', 'Elige categorías, tiempo y propósito.'),
         ('Dictar el código', 'Seis caracteres que no se confunden.'),
         ('Ver solo eso', 'El profesional canjea y ve lo autorizado.'),
         ('Revocar', 'La consulta abierta se vacía sola.')]
for i, (t, d) in enumerate(pasos):
    y = 3.75 + i * 0.82
    circulo(s, 0.6, y, 0.52, str(i + 1))
    texto(s, 1.35, y - 0.02, 5.6, 0.7, [[(t, {'bold': True, 'size': 17})], [(d, {'size': 14, 'color': GRIS})]], espacio=0)
telefono(s, '03-codigo.jpg', 8.0, 1.0, h=6.0)
texto(s, 10.95, 2.4, 1.9, 2.6, ['Hicimos juntos los permisos y el canje.',
                                'Un código que nadie puede canjear no se puede mostrar.'],
      size=13, color=GRIS, espacio=8)
notas(s, 'Juntamos los dos hitos en un sprint para poder mostrar el recorrido completo entre la paciente y la doctora.')

# 3 ---------------------------------------------------------------- resultado
s = nueva()
titulo(s, 'Entregamos todo lo comprometido')
for i, (num, etq, sub) in enumerate([('4 de 4', 'ítems del backlog', 'todos integrados en la rama principal'),
                                      ('24', 'puntos de historia', 'en los sprints 2 y 3 fueron 21 y 26'),
                                      ('216', 'pruebas automáticas', 'todas en verde; eran 130')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.55, 3.8, 1.85)
    texto(s, x + 0.35, 1.75, 3.2, 0.9, num, size=48, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.65, 3.2, 0.7, [[(etq, {'bold': True, 'size': 16})], [(sub, {'size': 13, 'color': GRIS})]], espacio=0)
filas = [('PB-09', 'Crear un permiso por categorías y tiempo', '8'), ('PB-11', 'Estados del permiso y revocación', '5'),
         ('PB-10', 'Canje y vista del profesional', '8'), ('PB-19', 'Pedir que agregue una categoría', '3')]
tabla = s.shapes.add_table(len(filas) + 1, 3, Inches(0.6), Inches(3.8), Inches(12.1), Inches(2.5)).table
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
notas(s, 'Comprometimos cuatro ítems y 24 puntos, y entraron los cuatro, también el deseable. Les falta su prueba de '
         'Selenium, que automatizamos todas juntas en el Sprint 5.')

# 4 ---------------------------------------------------------------- demo 1
s = nueva()
titulo(s, 'La paciente comparte')
columnas_de_telefonos(s, [
    ('02-compartir-marcado.jpg', 'Ella elige', 'Nada viene marcado. El resumen dice qué queda fuera.'),
    ('03-codigo.jpg', 'Dicta este código', 'Sin I, O, 0, 1, 5 ni 8. Vence solo.'),
    ('11-permisos.jpg', 'Sus permisos', 'Activo, vencido o revocado, y quién lo canjeó.')])
notas(s, 'Ana comparte Diagnósticos y Otros documentos por dos horas. El médico no sabe que lo demás existe. En Permisos '
         've cada código con su estado y quién lo usó.')

# 5 ---------------------------------------------------------------- demo 2
s = nueva()
titulo(s, 'La doctora canjea')
columnas_de_telefonos(s, [
    ('04-canje-invalido.jpg', 'Un código que no existe', 'Se dice por qué. Hay tope de intentos.'),
    ('05-canje.jpg', 'Como lo teclee', 'Minúsculas y sin guion también sirven.'),
    ('06-consulta.jpg', 'Solo lo autorizado', 'Con el tiempo que queda y el aviso de que no es un expediente.'),
    ('08-consulta-documento.jpg', 'El documento', 'Se abre dentro de la consulta; el permiso se revisa otra vez.')], h=4.6)
notas(s, 'La doctora solo tiene un campo para el código: no hay buscador ni lista de pacientes. Lo que no está en el '
         'permiso no llega ni al HTML: lo comprobamos leyendo lo que manda el servidor.')

# 6 ---------------------------------------------------------------- demo 3
s = nueva()
titulo(s, 'Lo que no está en el permiso')
telefono(s, '10-solicitud-enviada.jpg', 0.9, 1.5, h=5.4)
texto(s, 4.4, 1.7, 8.2, 4.8, [
    [('Se niega, se explica y se anota.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'Si la doctora pide Medicamentos, la aplicación no se lo muestra y le dice por qué: no es una falla, es el sistema '
    'haciendo su trabajo.',
    'El intento queda en la actividad de la paciente. Lo mismo pasa con un código vencido, revocado o de otro profesional.',
    'Desde ahí puede pedirle a la paciente que lo agregue. Ella decide desde su teléfono.'], size=17, espacio=14)
notas(s, 'Esta es la parte de la regla que más nos importa mostrar: tener cuenta no da acceso. Y todo intento queda '
         'registrado para la paciente.')

# 7 ---------------------------------------------------------------- demo 4
s = nueva()
titulo(s, 'La paciente revoca')
columnas_de_telefonos(s, [
    ('12-revocado.jpg', 'Revocar ahora', 'Un toque. Lo ya visto sigue anotado.'),
    ('13-consulta-cortada.jpg', 'Sin recargar', 'En menos de 6 segundos la consulta abierta se vacía.'),
    ('14-consulta-recargada.jpg', 'Si vuelve a entrar', 'Solo puede canjear otro código.')])
notas(s, 'Este fue el cambio CR-15: que la doctora deje de ver la cartilla sin tener que recargar. La consulta pregunta '
         'su estado cada cinco segundos.')

# 8 ---------------------------------------------------------------- calidad y seguridad
s = nueva()
titulo(s, 'Calidad y seguridad')
bloques = [('216', 'pruebas automáticas en verde', 'Cubren el alcance, los estados, el canje y la denegación.'),
           ('4 de 18', 'casos de prueba automatizados', 'CP-16 se sumó; los de Selenium llegan en el Sprint 5.'),
           ('5', 'hallazgos de seguridad corregidos', 'Antes de integrar, en la revisión contra la regla de acceso.'),
           ('10', 'canjes fallidos y se bloquea', 'En 15 minutos, por profesional: el código no se adivina probando.')]
for i, (num, etq, d) in enumerate(bloques):
    x = 0.6 + (i % 2) * 4.15
    y = 1.55 + (i // 2) * 2.7
    tarjeta(s, x, y, 3.9, 2.45)
    texto(s, x + 0.35, y + 0.25, 3.3, 0.85, num, size=40, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 1.1, 3.3, 1.2, [[(etq, {'bold': True, 'size': 16})], [(d, {'size': 13, 'color': GRIS})]], espacio=2)
telefono(s, '04-canje-invalido.jpg', 9.55, 1.5, h=5.0)
notas(s, 'Cada hito pasó por su revisión de criterios y por la revisión contra la regla de acceso. Encontró cinco cosas '
         'que las pruebas no veían y las corregimos antes de integrar.')

# 9 ---------------------------------------------------------------- velocidad
s = nueva()
titulo(s, 'Velocidad')
datos = CategoryChartData()
datos.categories = ['Sprint 2', 'Sprint 3', 'Sprint 4']
datos.add_series('Puntos completados', (21, 26, 24))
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
    [('Estables, alrededor de 24.', {'bold': True, 'size': 20, 'color': PETROLEO, 'font': SERIF})],
    'Nos comprometimos con 24 puntos y entraron todos, como en el Sprint 3.',
    'Quedan 28 puntos de lo esencial del producto: algo más de un sprint a este ritmo.'], size=16, espacio=12)
notas(s, 'Por segundo sprint seguido el compromiso salió de la velocidad medida y se cumplió completo.')

# 10 --------------------------------------------------------------- retro
s = nueva()
titulo(s, 'Retrospectiva')
for i, (cab, items, tinte) in enumerate([
        ('Qué funcionó', ['Decidir antes de construir el canje.',
                          'Revisar seguridad antes de integrar.',
                          'Comprobar el filtrado leyendo lo que manda el servidor.'], MENTA),
        ('Qué nos costó', ['Selenium sigue sin empezar.',
                           'Decisiones que esperan al Product Owner.',
                           'No probamos en un teléfono real.'], RGBColor(0xFB, 0xEE, 0xEC))]):
    x = 0.6 + i * 6.15
    tarjeta(s, x, 1.55, 5.95, 4.9, fondo=tinte)
    texto(s, x + 0.45, 1.85, 5.1, 0.6, cab, size=22, font=SERIF, color=TINTA)
    for j, it in enumerate(items):
        y = 2.75 + j * 1.15
        circulo(s, x + 0.45, y + 0.02, 0.42, str(j + 1), fondo=PETROLEO if i == 0 else RGBColor(0xA4, 0x3A, 0x30), size=14)
        texto(s, x + 1.1, y, 4.5, 1.0, it, size=16)
notas(s, 'Lo que más nos sirvió fue decidir con las alternativas a la vista antes de escribir código. Lo que nos costó: '
         'las pruebas de navegador ya son diez casos pendientes, y por eso son lo primero del Sprint 5.')

# 11 --------------------------------------------------------------- sprint 5
s = nueva()
titulo(s, 'Sprint 5: la actividad y las pruebas')
texto(s, 0.6, 1.55, 7.6, 1.4,
      'La paciente ve quién entró a su cartilla, qué vio y qué se le negó. Y cada cambio pasa por el pipeline, con las '
      'pruebas de navegador.', size=19, font=SERIF, color=PETROLEO)
for i, (pb, t, pts) in enumerate([('PB-12', 'Bitácora de actividad', '5'),
                                  ('PB-14', 'Pipeline de compilación y pruebas', '5'),
                                  ('PB-15', 'Pruebas de extremo a extremo con Selenium', '8')]):
    y = 3.35 + i * 0.78
    tarjeta(s, 0.6, y, 7.6, 0.62)
    texto(s, 0.85, y + 0.14, 1.2, 0.4, pb, size=15, bold=True, color=PETROLEO)
    texto(s, 2.05, y + 0.14, 5.0, 0.4, t, size=15)
    texto(s, 7.0, y + 0.14, 1.0, 0.4, pts + ' pts', size=15, color=GRIS, align=PP_ALIGN.RIGHT)
texto(s, 0.6, 5.85, 7.6, 0.5, '18 puntos, a confirmar en la planificación.', size=14, color=GRIS)
telefono(s, '12-revocado.jpg', 9.2, 1.5, h=4.85)
texto(s, 9.2, 6.5, 3.6, 0.6, 'Cada canje, consulta y revocación ya se anota; falta la pantalla.', size=13, color=GRIS)
notas(s, 'Proponemos menos puntos porque montar Selenium y el pipeline tiene más incertidumbre que construir pantallas.')

# 12 --------------------------------------------------------------- cierre
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, '¿Preguntas?', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 4', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))
notas(s, 'Cerramos con preguntas. Si hay tiempo, repetimos el canje en vivo con dos teléfonos.')

prs.core_properties.title = 'AXON · Revisión del Sprint 4'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
