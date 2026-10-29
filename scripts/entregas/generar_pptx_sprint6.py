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


# Las diapositivas hablan para cualquier público. Los códigos del proyecto (PB, HU, CP, DEC, P-NN) no aparecen en
# pantalla: si hacen falta para responder preguntas, están explicados en las notas del orador.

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
         'Elena Vergara, y cerramos con números: calidad, seguridad y costo. MVP: producto mínimo viable, lo mínimo que '
         'ya resuelve el problema de la paciente.')

# Daily Scrum --------------------------------------------------------
s = nueva()
titulo(s, 'Daily Scrum')
for i, (cab, items) in enumerate([
        ('Qué hicimos', ['La paciente corrige o elimina un registro sin borrar quién lo vio.',
                         'Arma su ficha de emergencia eligiendo qué se verá.',
                         'Cada cambio pasa por un análisis de seguridad automático. Todo lo comprometido, hecho.']),
        ('Qué haremos', ['Que un médico pueda abrir la ficha en una urgencia, y que la paciente reciba un aviso.',
                         'Decidir si la ficha suma grupo sanguíneo y contacto.',
                         'Cerrar el aviso medio de seguridad que quedó abierto.']),
        ('Qué problemas tuvimos', ['Poner a andar el análisis de seguridad en el servidor de pruebas costó cuatro intentos.',
                                   'El diseño de la ficha mostraba datos que la aplicación todavía no guarda.',
                                   'Una prueba automática falló una vez por lentitud del equipo.'])]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.6, 3.85, 3.9)
    texto(s, x + 0.35, 1.85, 3.2, 0.6, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.6, 3.2, 2.8, items, size=15, espacio=12)
texto(s, 0.6, 5.85, 12.1, 0.8, [[('Planificación del 26 de octubre: ', {'bold': True}),
                                 ('antes de programar, cerramos cinco dudas sobre textos y reglas que venían de sprints '
                                  'anteriores. Abrir la ficha en una urgencia quedó para el Sprint 7.', {})]],
      size=14, color=GRIS)
notas(s, 'Tiphany (Scrum Master), 35 segundos. Lo que hicimos, lo que haremos y lo que nos costó. Destaco la '
         'planificación: cerrar las cinco dudas pendientes antes de empezar evitó que corregir y eliminar se frenara. '
         'Si preguntan: las cinco dudas son las decisiones DEC-37 a DEC-41; abrir la ficha en una urgencia es el ítem '
         'PB-18, que espera que la profesora defina cómo se identifica a la paciente y cómo se le avisa (preguntas P-01 y '
         'P-02). Los datos que la app no guarda, grupo sanguíneo y contacto, están anotados como P-22.')

# Historias del sprint -------------------------------------------------
s = nueva()
titulo(s, 'Lo que entregamos en este sprint')
cuadro(s, 0.6, 1.45, [2.9, 3.7, 2.8, 2.7], [
    ['Qué', 'Regla', 'Qué riesgo evita', 'Cómo lo comprobamos'],
    ['Corregir o eliminar un registro', 'Se corrige el tipo, la fecha y el lugar; eliminar pide confirmación',
     'Que se borre el rastro de quién vio un dato', 'Una prueba automática: el historial suma y no pierde'],
    ['Elegir qué verá urgencias', 'Línea por línea, con un resumen de lo único que se verá',
     'Que la ficha muestre de más', 'Una prueba automática: vacía, no muestra nada'],
    ['Seguridad revisada en cada cambio', 'Un análisis automático recorre la app; un riesgo alto detiene el cambio',
     'Descubrir un problema al final', '0 riesgos altos'],
], size=13, alto=0.85)
for i, (num, etq, sub) in enumerate([
        ('15 / 15', 'puntos', 'todo lo comprometido, hecho'),
        ('17 / 18', 'pruebas de aceptación', 'automatizadas; falta la de abrir la ficha'),
        ('100 %', 'de lo esencial', 'el núcleo del producto quedó completo')]):
    cifra(s, 0.6 + i * 4.1, 5.1, 3.85, num, etq, sub)
notas(s, 'María (Product Owner), 35 segundos. Dos funciones para la paciente y una de seguridad. Con ellas queda '
         'completo el núcleo del producto: lo que falta depende de definiciones con la profesora. Referencias: corregir y '
         'eliminar es la historia HU-05 (ítem PB-08); la ficha, HU-06 (PB-17); el análisis de seguridad, PB-16. Las '
         'pruebas de aceptación son los casos CP-07 y CP-13; la que falta, CP-14. El núcleo suma 96 puntos.')

# Demostración: corregir y eliminar -----------------------------------
s = nueva()
titulo(s, 'Corregir y eliminar, sin perder el historial')
for i, (archivo, cab, sub) in enumerate([
        ('01-registro-sin-documento.jpg', 'Sin papel', 'Elena anotó su alergia sin el documento.'),
        ('02-corregir-con-papel.jpg', 'Corregir y adjuntar', 'Fotografía la nota; el registro queda «con documento».'),
        ('04-confirmar-eliminar.jpg', 'Eliminar pide confirmación', 'Avisa qué pasa con lo compartido y con el historial.'),
        ('05-actividad-eliminacion.jpg', 'El historial queda', 'La eliminación arriba; la consulta de la doctora sigue.')]):
    x = 0.75 + i * 3.1
    telefono(s, archivo, x, 1.35, h=4.55)
    texto(s, x - 0.1, 6.05, 2.5, 0.35, cab, size=14, bold=True, color=PETROLEO)
    texto(s, x - 0.1, 6.42, 2.5, 0.7, sub, size=11, color=GRIS, espacio=0)
notas(s, 'Justine, 45 segundos. Elena anotó su alergia sin el papel. Desde el registro lo fotografía y pasa a «con '
         'documento». Luego elimina una constancia que no necesita: la app pide confirmación y avisa que el historial no se '
         'borra. Arriba queda la eliminación y debajo sigue la consulta de la Dra. Rivera. Si la doctora tenía la consulta '
         'abierta, al recargar ya no ve lo eliminado.')

# Demostración: la ficha ------------------------------------------------
s = nueva()
titulo(s, 'La ficha de emergencia: lo único que verá urgencias')
pic = s.shapes.add_picture(os.path.join(CAPS, '07-ficha-emergencia-pc.jpg'), Inches(0.6), Inches(1.4), width=Inches(8.3))
pic.line.color.rgb = BORDE
pic.line.width = Pt(1)
sombra(pic)
texto(s, 9.3, 1.45, 3.5, 5.4, [
    [('Ella decide, línea por línea.', {'bold': True, 'color': PETROLEO, 'size': 17})],
    'Cada registro de su cartilla puede ir o no en la ficha.',
    'El resumen dice qué se verá «y nada más»: ni documentos, ni el historial, ni el resto de la cartilla.',
    'Sin nada marcado, la ficha no muestra ningún dato, y una prueba automática lo comprueba.',
    [('Lo que sigue: ', {'bold': True}), ('que un médico pueda abrirla en una urgencia, y que la paciente reciba un '
                                          'aviso.', {})]],
    size=14, espacio=10)
notas(s, 'María, 30 segundos. Elena marcó su hipertensión, el Losartán y la alergia. El hemograma y la vacuna quedan '
         'fuera. Lo que todavía no está es la apertura por un médico en una urgencia (PB-18), que espera dos definiciones de '
         'la profesora: cómo se identifica a la paciente y cómo se le avisa (P-01 y P-02).')

# Seguridad -----------------------------------------------------------
s = nueva()
titulo(s, 'Seguridad revisada en cada cambio')
cuadro(s, 0.6, 1.45, [1.5, 1.5, 1.7, 3.0], [
    ['Riesgo', 'Primer análisis', 'Después del ajuste', 'Qué queda'],
    ['Alto', '0', '0', '—'],
    ['Medio', '2', '2', 'Una falsa alarma y un ajuste de diseño'],
    ['Bajo', '4', '1', 'Un ajuste opcional'],
    ['Informativo', '3', '3', 'Sin riesgo'],
], size=13, alto=0.5, derecha=(1, 2))
texto(s, 0.6, 4.25, 7.7, 2.7, [
    [('Cómo funciona: ', {'bold': True}), ('cada vez que subimos un cambio, el servidor de pruebas levanta la aplicación '
                                           'y una herramienta de seguridad la recorre como lo haría un atacante, sin '
                                           'dañarla. Si encuentra un riesgo alto, el cambio no pasa.', {})],
    [('Qué corregimos: ', {'bold': True}), ('ahora la aplicación le indica al navegador qué puede cargar y ejecutar, '
                                            'lo que cierra la puerta a ataques comunes.', {})],
    [('Qué sigue: ', {'bold': True}), ('ajustar cómo el diseño aplica sus estilos, para cerrar el aviso medio que sí es '
                                       'real.', {})]],
    size=14, espacio=10)
pic = s.shapes.add_picture(os.path.join(CAPS, '09-reporte-zap-resumen.jpg'), Inches(8.55), Inches(1.45), width=Inches(4.2))
pic.line.color.rgb = BORDE
pic.line.width = Pt(1)
sombra(pic)
texto(s, 8.55, 3.75, 4.2, 0.4, 'Resumen del reporte del último análisis', size=11, color=GRIS)
notas(s, 'Andrés (seguridad y DevOps), 45 segundos. La herramienta es OWASP ZAP, en modo baseline, dentro del pipeline '
         'de GitLab (la cadena automática que compila, prueba y levanta la app en cada cambio). El primer análisis no '
         'encontró nada alto pero sí cabeceras de seguridad que faltaban; las agregamos ese día (CSP, Permissions-Policy, '
         'COOP y CORP) y el segundo análisis lo confirmó. De los dos avisos medios, uno es una falsa alarma (un formulario '
         'que solo cierra un diálogo) y el otro es real: la CSP todavía permite estilos escritos dentro de las pantallas. '
         'El bajo es la cabecera COEP, opcional. Lo cerramos en el Sprint 7.')

# Calidad -------------------------------------------------------------
s = nueva()
titulo(s, 'Calidad: Sprint 5 → Sprint 6')
cuadro(s, 0.6, 1.4, [2.9, 2.3, 2.8, 4.1], [
    ['Indicador', 'Sprint 5', 'Sprint 6', 'Qué significa'],
    ['Pruebas automáticas en cada cambio', '258', '293', 'Las funciones nuevas se prueban como las usaría la paciente'],
    ['Pruebas de aceptación automatizadas', '15 de 18', '17 de 18', 'Solo falta la de la función que no entró'],
    ['Riesgos altos de seguridad', 'Sin medir', '0', 'Ahora se mide en cada cambio'],
    ['Defectos', '2 hallados, 2 corregidos', '9 hallados, 5 corregidos', 'El análisis de seguridad encontró seis; uno era falsa alarma'],
    ['Integraciones exitosas', '10 de 12', '7 de 10', 'Las 3 fallidas fueron al configurar, no del producto'],
    ['Pantallas revisadas en teléfono y PC', '1', '3 de 3', 'Ninguna pantalla nueva sin revisar en los dos'],
    ['Tiempo de cada verificación', '5 min 15 s', '5 min 19 s', 'La seguridad se revisa en paralelo'],
], size=13, alto=0.56)
notas(s, 'Hernán (QA), 40 segundos. Sumamos 35 pruebas y dos pruebas de aceptación. La verificación automática de cada '
         'cambio (el pipeline) tiene un paso más y tarda solo 4 segundos más, porque la seguridad corre al mismo tiempo '
         'que las pruebas en el navegador (Selenium). Las pruebas de aceptación son los 18 casos de prueba (CP) del '
         'proyecto. De los nueve defectos, cinco se corrigieron el mismo día y uno era una falsa alarma del análisis de '
         'seguridad. Quedan tres abiertos: el aviso medio de seguridad, el ajuste opcional y una prueba que falló una vez '
         'por tiempo. Del Sprint 5 siguen abiertos cinco defectos bajos.')

# Triple restricción ----------------------------------------------------
s = nueva()
titulo(s, 'Triple restricción al cierre del Sprint 6')
cuadro(s, 0.6, 1.45, [1.55, 4.6, 5.95], [
    ['', 'Dónde estamos', 'Qué decidimos y qué riesgo queda'],
    ['Alcance', 'Lo esencial del producto, completo. De lo opcional, la mitad',
     'Abrir la ficha en una urgencia espera dos definiciones; si no llegan, la ficha se entrega lista para configurar'],
    ['Tiempo', 'Velocidad de 21, 26, 24, 18 y 15 puntos; unas 5 horas por punto',
     'Comprometimos menos cuando el trabajo era nuevo; desde el Sprint 3 entregamos todo lo comprometido'],
    ['Recursos', 'Los mismos cinco roles; la herramienta de seguridad es gratuita',
     'Depende de servicios externos gratuitos que se descargan en cada análisis'],
    ['Calidad', '293 pruebas automáticas, 17 de 18 de aceptación y 0 riesgos altos',
     'Queda un aviso medio de seguridad, para el Sprint 7'],
], size=13, alto=0.9)
notas(s, 'Andrés, 30 segundos. Alcance: lo esencial está completo (96 puntos de núcleo) y lo opcional va en 8 de 16 '
         'puntos; lo que falta no es técnico. Tiempo: bajamos el compromiso donde el trabajo era nuevo y lo cumplimos. '
         'Calidad: medida en cada cambio.')

# Presupuesto ---------------------------------------------------------
s = nueva()
titulo(s, 'Presupuesto al cierre del Sprint 6')
cuadro(s, 0.6, 1.45, [2.9, 2.1, 2.1], [
    ['', 'Sprint 5', 'Sprint 6'],
    ['Horas acumuladas', '552.5', '627.0'],
    ['Mano de obra acumulada', '₦58,425', '₦66,210'],
    ['Gastos varios', '—', '₦118'],
    ['Costo total acumulado', '₦58,425', '₦66,328'],
    ['Proyección del MVP académico', '≈ ₦91,400', '≈ ₦84,500'],
    ['Saldo del presupuesto', '₦941,575', '₦933,672'],
], size=13, alto=0.52, derecha=(1, 2))
for i, (num, etq, sub) in enumerate([
        ('₦7,903', 'el Sprint 6', '₦7,785 de horas y ₦118 de gastos varios'),
        ('69.8 %', 'del MVP académico', '₦66,328 de ₦95,000; 6.6 % del millón'),
        ('11 %', 'por debajo', 'el MVP académico cerraría en ≈ ₦84,500')]):
    cifra(s, 8.25, 1.45 + i * 1.35, 4.5, num, etq, sub)
texto(s, 0.6, 5.35, 7.4, 1.6, [
    [('Desvío: ', {'bold': True}), ('estimábamos ≈ ₦11,000 contando con abrir la ficha en una urgencia; sin ella, el '
                                    'sprint costó 28 % menos.', {})],
    [('Gastos varios: ', {'bold': True}), ('desde este sprint cobramos también lo que gasta el proyecto fuera de las '
                                           'horas.', {})]], size=14, espacio=8)
notas(s, 'Justine, 35 segundos. El sprint costó ₦7,903: ₦7,785 de horas y ₦118 de gastos varios (electricidad, '
         'internet, suscripciones, transporte de la sesión conjunta y desgaste de equipos, prorrateados al sprint). '
         'Llevamos el 69.8 % de la fase 1 del presupuesto, que es el MVP académico, y al ritmo actual la cerramos 11 % por '
         'debajo. El desvío se explica porque la apertura de la ficha (PB-18) no entró.')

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
    ['Gastos varios', '', '', '₦118'],
    ['Total', '', '74.5', '₦7,903'],
], size=13, alto=0.47, derecha=(2, 3))
texto(s, 8.3, 1.45, 4.4, 5.6, [
    [('Qué se cobra', {'bold': True, 'color': PETROLEO})],
    'Corregir y eliminar registros.',
    'La ficha de emergencia.',
    'El análisis de seguridad en cada cambio y sus ajustes.',
    'Pruebas, revisiones, la revisión del sprint, la retrospectiva y los documentos.',
    'Gastos varios del proyecto.',
    [('Valor del sprint: ₦7,903.', {'bold': True})],
    'Saldo del presupuesto: ₦933,672.'], size=14, espacio=7)
texto(s, 0.6, 5.55, 7.3, 1.3, 'Horas al cierre del sprint según el registro de sesiones, a la tarifa de cada rol '
      '(₦1 = $1), más los gastos varios del proyecto prorrateados al sprint.', size=13, color=GRIS)
notas(s, 'Justine, 15 segundos. La factura 007 cobra ₦7,903: 74.5 horas a la tarifa de cada rol y ₦118 de gastos varios.')

# Sprint 7 -------------------------------------------------------------
s = nueva()
titulo(s, 'Lo que viene en el Sprint 7')
for i, (cab, t) in enumerate([
        ('Abrir la ficha en una urgencia', 'Un médico la abre con un motivo, y la paciente recibe un aviso de que '
                                           'alguien la vio.'),
        ('Completar la ficha', 'Decidir si suma grupo sanguíneo y contacto de emergencia, que el diseño muestra y la '
                               'aplicación todavía no guarda.'),
        ('Seguridad sin pendientes', 'Cerrar el aviso medio que quedó, para que el análisis de cada cambio quede '
                                     'limpio.'),
        ('Pruebas más estables', 'Darle a las pruebas automáticas su propia base de datos, separada de la de '
                                 'desarrollo.')]):
    x = 0.6 + (i % 2) * 6.15
    y = 1.5 + (i // 2) * 2.45
    tarjeta(s, x, y, 5.95, 2.15)
    texto(s, x + 0.35, y + 0.25, 5.3, 0.5, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 0.9, 5.3, 1.1, t, size=15)
notas(s, 'Tiphany, 25 segundos. Esto es lo que planificaremos el 2 de noviembre. Abrir la ficha en una urgencia es el '
         'ítem PB-18 (8 puntos); para empezarlo necesitamos que la profesora defina cómo se identifica a la paciente y '
         'cómo se le avisa (P-01 y P-02), y lo llevamos antes de la planificación. Las otras tres son acciones de nuestra '
         'retrospectiva: completar la ficha es la pregunta P-22, que decide la Product Owner.')

# Cierre -------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, 'Gracias', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 6', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))

prs.core_properties.title = 'AXON · Revisión del Sprint 6'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
