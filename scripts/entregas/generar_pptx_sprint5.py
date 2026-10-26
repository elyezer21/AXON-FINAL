# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 5, según su consigna: Daily, historias corregidas, MVP y su evolución,
triple restricción como consultora, indicadores de calidad, presupuesto inicial y refinado, y factura.

Uso: py generar_pptx_sprint5.py <carpeta de capturas> <salida.pptx>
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



# Portada ------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 5', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.8, 1.6, 'El MVP refinado', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 7.0, 1.0, 'AXON, la cartilla médica digital que controla el paciente', size=20,
      color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 5.0, 8.0, 0.9, ['Tiphany Díaz · María Ferrer · Justine Hernández', 'Andrés Mendoza · Hernán Solano'],
      size=15, color=RGBColor(0xC9, 0xD6, 0xDD), espacio=3)
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '02-actividad.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Tiempo total: 6 minutos. Presentamos el Sprint 5 como consultores: qué cambió en el producto, cuánto cuesta '
         'y cómo lo medimos. Todo sale de la aplicación corriendo, con datos inventados.')

# Daily Scrum --------------------------------------------------------
s = nueva()
titulo(s, 'Daily Scrum')
for i, (cab, items) in enumerate([
        ('Qué hicimos', ['La Actividad de la paciente: quién entró, qué vio y qué se le negó.',
                         'Pruebas en el navegador (Selenium) para todos los casos de la fase 1.',
                         'Un pipeline en GitLab que corre las 258 pruebas en cada cambio. 18 de 18 puntos.']),
        ('Qué haremos', ['Análisis de seguridad con OWASP ZAP dentro del pipeline.',
                         'Corregir y eliminar registros sin borrar la bitácora.',
                         'La ficha de emergencia que configura la paciente.']),
        ('Qué problemas tuvimos', ['Poner a andar GitLab: primer push, cuenta verificada y protección de la rama.',
                                   'El botón Compartir se veía mal en PC: en el sprint anterior solo lo revisamos en '
                                   'teléfono.',
                                   'Seguimos sin decidir textos provisionales y límites, como el tamaño máximo de un '
                                   'documento.'])]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.6, 3.85, 4.1)
    texto(s, x + 0.35, 1.85, 3.2, 0.6, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.6, 3.2, 3.0, items, size=15, espacio=12)
notas(s, 'Tiphany (Scrum Master), 40 segundos. Hicimos la Actividad, Selenium y el pipeline. Haremos seguridad con ZAP, '
         'corregir registros y la ficha de emergencia. Lo que más nos costó fue dejar GitLab corriendo solo.')

# Historias corregidas ---------------------------------------------------
s = nueva()
titulo(s, 'Historias del MVP: qué corregimos, su riesgo y su métrica')
texto(s, 0.6, 1.2, 12.1, 0.4, [[('Pregunta del cliente: ', {'bold': True}),
                                ('¿quién alimenta un diario personal? Su dueño. En AXON, la dueña de la cartilla es la '
                                 'paciente.', {'italic': True})]],
      size=15, color=PETROLEO)
cuadro(s, 0.6, 1.65, [2.75, 4.35, 2.8, 2.2], [
    ['Historia', 'Qué corregimos después de la Review', 'Riesgo', 'Métrica hoy'],
    ['HU-01 · Solo yo abro mi cartilla', 'El ingreso válido e inválido se prueba en el navegador', 'Adivinar claves',
     'Pasan CP-01 y CP-02'],
    ['HU-13 · Crear mi cuenta', 'Cada dato que falta se nombra, y se prueba en el navegador', 'Cuentas en masa',
     'Pasan CP-17 y CP-18'],
    ['HU-03 · Guardar un registro', 'Guardar con foto o PDF se prueba en el navegador', 'Archivos que no son documentos',
     'Pasa CP-04'],
    ['HU-04 y HU-11 · Cartilla y procedencia', 'Lo que dijo la paciente se distingue de lo que tiene papel',
     'Adivinar la dirección de un documento', 'Pasan CP-05, CP-06 y CP-15'],
    ['HU-02 · El médico entra con su cuenta', 'Tener cuenta no abre nada, ni con un permiso que no canjeó',
     'Idoneidad sin verificar', 'Pasa CP-03; 0 rutas de búsqueda'],
    ['HU-07 · Autorizar por categoría y tiempo', 'Nueva validación: sin propósito se nombra el dato (antes, error 500)',
     'Adivinar el código', 'Pasan CP-08 y CP-16'],
    ['HU-08 · Canjear y consultar', 'Lo no autorizado no viaja en el HTML: se prueba sobre el HTML crudo',
     'Que el dato viaje oculto', 'Pasan CP-09 y CP-10'],
    ['HU-09 · Revocar', 'El corte en vivo (CR-15) ahora se mide: sin recargar', 'Que siga viendo tras revocar',
     'CP-11: menos de 6 s'],
    ['HU-10 · Ver quién entró', 'Historia completada: Actividad con una marca por tipo, sin editar ni borrar',
     'Que se altere el historial', 'CP-12; 5 de 5 eventos'],
], size=11, alto=0.5)
texto(s, 0.6, 6.85, 12.1, 0.35, 'CP: caso de prueba de los criterios de aceptación. Todos corren solos en cada cambio, '
      'en el pipeline.', size=11, color=GRIS)
notas(s, 'María, 45 segundos. Cada historia del MVP quedó con su corrección, el riesgo que cubre y la prueba que la mide '
         'en cada cambio. Todas responden a la pregunta: la cartilla la alimenta su dueña, la paciente, y ella decide '
         'quién la ve.')

# El MVP -------------------------------------------------------------
s = nueva()
titulo(s, 'El MVP responde a la pregunta del cliente')
texto(s, 0.6, 1.45, 12.1, 1.2,
      'El MVP es la cartilla que alimenta y controla su dueña, la paciente: guarda sus papeles con su procedencia, comparte por '
      'categoría y por tiempo, corta el acceso cuando quiere y ve quién entró.', size=20, font=SERIF, color=PETROLEO)
for i, (cab, hus, por_que) in enumerate([
        ('Alimentar', 'HU-13, HU-01, HU-03, HU-04, HU-11', 'Ella crea su cuenta y guarda cada papel, marcado con su procedencia.'),
        ('Compartir', 'HU-07, HU-02, HU-08', 'Solo lo que elige, solo por el tiempo que elige; el médico no busca a nadie.'),
        ('Controlar', 'HU-09, HU-10', 'Corta cuando quiere y ve quién usó lo que alimentó.')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 2.9, 3.85, 2.5)
    texto(s, x + 0.35, 3.1, 3.2, 0.5, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 3.7, 3.2, 0.4, hus, size=13, bold=True, color=GRIS)
    texto(s, x + 0.35, 4.2, 3.2, 1.1, por_que, size=14)
texto(s, 0.6, 5.75, 12.1, 1.0, [
    [('Medible y demostrable: ', {'bold': True}), ('15 de 18 casos de prueba automatizados y el recorrido completo de '
                                                    'la paciente y la doctora en una sola prueba.', {})],
    [('Fuera del MVP: ', {'bold': True}), ('conectarse con hospitales o laboratorios (los papeles los sube ella) y una '
                                           'app nativa (es una web que se adapta al teléfono).', {})]],
    size=14, espacio=6)
notas(s, 'María, 30 segundos. El MVP no intenta ser un expediente: es lo mínimo para que la paciente alimente, '
         'comparta y controle su cartilla. Para el Sprint 6 es funcional y ya está medido por las pruebas.')

# Evolución del MVP ----------------------------------------------------
s = nueva()
titulo(s, 'Evolución del MVP: Sprint 3 → Sprint 5')
for i, (cab, t) in enumerate([
        ('MVP inicial · Sprint 3', 'Cuenta propia, cartilla ordenada con el documento original, y agregar registros '
                                   'con una foto. Compartir era solo diseño.'),
        ('MVP refinado · Sprint 5', 'Lo anterior, más compartir por categoría y tiempo, canje, revocación que corta en '
                                    'vivo, Actividad de la paciente, y 258 pruebas en un pipeline.')]):
    tarjeta(s, 0.6 + i * 6.15, 1.45, 5.95, 1.45, fondo=MENTA if i else BLANCO)
    texto(s, 0.95 + i * 6.15, 1.6, 5.3, 0.4, cab, size=17, bold=True, color=PETROLEO)
    texto(s, 0.95 + i * 6.15, 2.05, 5.3, 0.85, t, size=13)
cuadro(s, 0.6, 3.15, [1.6, 5.3, 5.2], [
    ['Decisión', 'Qué', 'Cómo responde a la pregunta'],
    ['Se agregó', 'Actividad de la paciente; corte en vivo al revocar (CR-15); pruebas Selenium y pipeline',
     'Ella ve quién usó lo que alimentó, y nadie sigue viendo lo que cortó'],
    ['Se eliminó', 'Entrar con huella y cambiar de sesión, que venían en el diseño',
     'No hacen falta para alimentar ni controlar la cartilla'],
    ['Se postergó', 'Corregir y eliminar registros, y la ficha de emergencia (Sprint 6); ampliar un permiso con el '
                    'mismo código',
     'Primero lo que ella usa todos los días; abrir la ficha en una emergencia espera decidir cómo el médico '
     'identifica a la paciente y cómo se le avisa'],
    ['Se priorizó', 'Control de acceso y trazabilidad: todo se valida en el servidor y queda anotado',
     'Es su cartilla: solo ella decide quién la ve'],
], size=12, alto=0.68)
notas(s, 'María, 40 segundos. Del Sprint 3 al 5 el MVP pasó de guardar a controlar: agregamos lo que le da control y '
         'trazabilidad, quitamos lo que no aporta a la pregunta y dejamos emergencia para cuando decidamos cómo se identifica.')

# Triple restricción ----------------------------------------------------
s = nueva()
titulo(s, 'Triple restricción, como consultora')
cuadro(s, 0.6, 1.45, [1.55, 4.0, 3.5, 3.05], [
    ['', 'Situación', 'Decisión', 'Riesgo'],
    ['Alcance', 'Las 10 historias del MVP, hechas. Quedan corregir y eliminar, y la ficha de emergencia',
     'Primero lo que responde a la pregunta; abrir la ficha en emergencia espera dos decisiones',
     'Emergencia es lo más sensible en lo legal'],
    ['Tiempo', 'Velocidad 21, 26, 24 y 18 (promedio 22). Este sprint: 104.5 horas, 5.8 por punto',
     'Comprometer 18 puntos: Selenium y el pipeline eran nuevos', 'El Review sumó 5 puntos (CR-14) y un criterio (CR-15)'],
    ['Recursos', 'PO, SM y tres developers; Java, Spring Boot, PostgreSQL, Selenium y GitLab CI',
     'Sin Docker ni servidor: la app se levanta y se prueba dentro del pipeline',
     'Depender de los runners gratuitos de GitLab; no hay registro de idoneidad para verificar médicos'],
    ['Calidad', '258 pruebas en cada cambio; 15 de 18 casos automatizados',
     'Revisión de acceso antes de cada merge; ZAP en el Sprint 6', 'Falta el análisis dinámico'],
], size=13, alto=1.15)
notas(s, 'Andrés, 45 segundos. Para cada restricción: dónde estamos, qué decidimos y qué riesgo queda. Comprometimos menos '
         'puntos a propósito, porque el pipeline y Selenium eran trabajo nuevo.')

# Indicadores: Sprint 4 contra Sprint 5 -----------------------------------
s = nueva()
titulo(s, 'Indicadores de calidad: Sprint 4 → Sprint 5')
cuadro(s, 0.6, 1.4, [2.05, 2.85, 2.25, 2.55, 2.4], [
    ['Indicador', 'Cómo se mide · herramienta', 'Sprint 4', 'Sprint 5', 'Lectura'],
    ['LOC / ELOC', 'Líneas nuevas y efectivas · git y script', '+2,068 producto, +1,371 prueba', '+370 producto, +1,368 prueba',
     'Sprint de calidad'],
    ['Defectos', 'Revisión de acceso, verificador y uso', '6 hallados, 6 corregidos',
     '2 hallados, 2 corregidos: botón en PC y error 500', 'Ninguno alto abierto'],
    ['Edad de defectos', 'Días hasta cerrarlo · registro', 'Corregidos en 0 a 4 días',
     'Los 2 venían del Sprint 4; cerrados en este', 'Ahora se revisa en PC y teléfono'],
    ['Adecuación funcional', 'Casos automatizados · JUnit y Selenium', '4 de 18', '15 de 18', 'Faltan 3, de la fase 2'],
    ['Seguridad', 'Altos abiertos, datos ajenos en el HTML · revisión y CP-09', '0 altos; revisado a mano',
     '0 altos; probado en cada cambio', 'ZAP en el Sprint 6'],
    ['Usabilidad', 'Pantallas revisadas · Chrome y teléfono', 'Solo a 375 px', 'Teléfono real y PC',
     'Se corrigió el botón en PC'],
    ['Confiabilidad', 'Pruebas en verde · GitLab CI', '216, en local', '258, en cada push', 'Sin regresiones'],
    ['Mantenibilidad', 'Líneas por clase · script de conteo', '45 líneas por clase (45 clases)',
     '45 líneas por clase (47 clases)',
     'Crece sin engordar'],
    ['Rendimiento', 'Corte al revocar · CP-11', 'Menos de 6 s, a mano', 'Menos de 6 s, en cada cambio',
     'Cabe en un pipeline de 5 min'],
], size=12, alto=0.55)
notas(s, 'Hernán (QA), 50 segundos. Los mismos indicadores del Sprint 4, medidos otra vez. Lo que mejoró es que ahora se '
         'miden solos en cada cambio: los casos automatizados pasaron de 4 a 15 y las pruebas corren en el pipeline.')

# Presupuesto ---------------------------------------------------------
s = nueva()
titulo(s, 'Presupuesto: inicial (Sprint 3) y refinado (Sprint 5)')
cuadro(s, 0.6, 1.45, [2.7, 4.2, 5.2], [
    ['', 'Inicial · Sprint 3', 'Refinado · Sprint 5'],
    ['Costo por hora', '₦10 para todos', 'Consultoría por rol: PO ₦120, SM ₦110, developer ₦100'],
    ['Horas facturadas', '339.5 (sprints 0 a 3)', '552.5 (sprints 0 a 5)'],
    ['Costo facturado', '₦3,395', '₦58,425 (media de ₦105.7 por hora)'],
    ['Costo de la fase 1 (sprints 0 a 8)', '≈ ₦9,000 (900 h a ₦10)', '≈ ₦91,400 proyectado, de ₦95,000'],
    ['Reparto del presupuesto', '₦1,000,000 sin repartir', 'Fase 1 ₦95,000 · fase 2 ₦425,000 · fase 3 ₦380,000 · '
                                                          'reserva ₦100,000'],
    ['Consumido', '0.3 %', '5.8 % del total; 61.5 % de la fase 1'],
], size=13, alto=0.55)
cuadro(s, 0.6, 5.55, [3.0, 2.0, 1.5, 2.0], [
    ['Horas por rol (sprints 0 a 5)', 'Horas', 'Tarifa', 'Costo'],
    ['Product Owner · Scrum Master', '108.0 · 101.5', '₦120 · ₦110', '₦12,960 · ₦11,165'],
    ['Developers · Developer (QA)', '208.0 · 135.0', '₦100', '₦20,800 · ₦13,500'],
], size=12, alto=0.38, derecha=(1, 2, 3))
notas(s, 'Justine, 40 segundos. En el Sprint 3 cobrábamos ₦10 la hora y el presupuesto no tenía plan. Ahora cobramos '
         'como consultora, por rol, y el millón está repartido por fases: el MVP académico es la fase 1.')

s = nueva()
titulo(s, 'Costo por historia y del MVP, con el Sprint 6 estimado')
cuadro(s, 0.6, 1.45, [4.6, 0.9, 1.4], [
    ['Historia del MVP', 'Pts', 'Costo'],
    ['HU-01 · HU-02 · HU-13 · HU-04 · HU-11 · HU-09 · HU-10', '5 c/u', '₦2,680 c/u'],
    ['HU-03 · Guardar un registro', '8', '₦4,290'],
    ['HU-07 · Autorizar', '8', '₦4,290'],
    ['HU-08 · Canjear y consultar, con la ampliación', '11', '₦5,900'],
    ['Base técnica: esqueleto, datos, pipeline, Selenium', '27', '₦14,490'],
    ['Total construido (sprints 2 a 5)', '89', '₦47,750'],
], size=12, alto=0.52, derecha=(1, 2))
for i, (num, etq, sub) in enumerate([
        ('₦536.5', 'por punto de historia', '₦47,750 de los sprints 2 a 5 entre 89 puntos'),
        ('₦69,400', 'el MVP a la Review #2', 'lo facturado más el Sprint 6 estimado; la fase 1 entera, ≈ ₦91,400'),
        ('≈ ₦11,000', 'Sprint 6, estimado', 'unas 105 horas a la tarifa media; se factura al cerrarlo')]):
    y = 1.45 + i * 1.32
    tarjeta(s, 7.8, y, 4.95, 1.18)
    texto(s, 8.1, y + 0.12, 4.5, 0.6, [[(num, {'size': 30, 'font': SERIF, 'color': PETROLEO}),
                                        ('  ' + etq, {'size': 15, 'bold': True})]], espacio=0)
    texto(s, 8.1, y + 0.72, 4.5, 0.45, sub, size=12, color=GRIS)
texto(s, 0.6, 5.75, 12.1, 1.2, [
    [('Ajustes por los cambios del Review: ', {'bold': True}),
     ('cobrar a tarifa de consultoría llevó el costo de la fase 1 de ≈ ₦9,000 a ≈ ₦91,400. Selenium y el pipeline (13 puntos) '
      'suman ≈ ₦7,000: el 12 % de lo ejecutado. El registro de cuenta (CR-14) sumó 5 puntos, ≈ ₦2,700.', {})]],
    size=14)
notas(s, 'Justine, 40 segundos. El costo por historia sale de lo que costó cada punto. El Sprint 6 es una estimación, '
         'no una factura: se cobra al cerrarlo. Con él, el MVP para la '
         'segunda revisión cuesta ≈ ₦69,400, y la fase 1 completa queda 3.8 % por debajo de lo presupuestado.')

# Factura ------------------------------------------------------------
s = nueva()
titulo(s, 'Factura del Sprint 5 · N.º 006')
cuadro(s, 0.6, 1.45, [2.3, 2.6, 1.0, 1.4], [
    ['Integrante', 'Rol', 'Horas', 'Importe'],
    ['Tiphany Díaz', 'Scrum Master', '14.0', '₦1,540'],
    ['María Ferrer', 'Product Owner', '16.5', '₦1,980'],
    ['Justine Hernández', 'Developer', '19.5', '₦1,950'],
    ['Andrés Mendoza', 'Developer', '26.0', '₦2,600'],
    ['Hernán Solano', 'Developer (QA)', '28.5', '₦2,850'],
    ['Total', '', '104.5', '₦10,920'],
], size=13, alto=0.5, derecha=(2, 3))
texto(s, 8.3, 1.45, 4.4, 5.6, [
    [('Qué se cobra', {'bold': True, 'color': PETROLEO})],
    'Sprint 5: Actividad, Selenium y pipeline (18 puntos).',
    'Historias corregidas y MVP refinado.',
    'Triple restricción e indicadores de calidad aplicados.',
    'Presupuesto actualizado.',
    'Evidencias: 258 pruebas, pipelines en verde, capturas y el repositorio.',
    [('Valor del sprint: ₦10,920.', {'bold': True})],
    'Saldo del presupuesto: ₦941,575.'], size=14, espacio=7)
texto(s, 0.6, 5.3, 7.3, 1.5, 'Horas estimadas al cierre del sprint a partir del registro de sesiones, a la tarifa de '
      'cada rol (₦1 = $1). No hubo otros gastos: todo lo que usamos es gratis o con licencia de estudiante.',
      size=13, color=GRIS)
notas(s, 'Justine, 15 segundos. La factura 006 cobra ₦10,920 por 104.5 horas, a la tarifa de cada rol.')

# Cierre -------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, 'Gracias', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 5', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))

prs.core_properties.title = 'AXON · Revisión del Sprint 5'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
