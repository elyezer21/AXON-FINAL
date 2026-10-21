# -*- coding: utf-8 -*-
"""Presentación de la revisión del Sprint 4, con capturas de la app real.

Uso: py generar_pptx_sprint4.py <carpeta de capturas> <salida.pptx>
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
texto(s, 0.8, 1.7, 7.0, 0.4, 'REVISIÓN DEL SPRINT 4', size=14, bold=True, color=TURQUESA)
texto(s, 0.8, 2.2, 7.6, 1.6, 'La demo del canje', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 3.65, 6.8, 1.0, 'AXON, la cartilla médica digital que controla el paciente', size=20, color=RGBColor(0xC9, 0xD6, 0xDD))
texto(s, 0.8, 6.2, 7.0, 0.6, ['Tópicos Especiales I · Grupo 1SF142', 'Universidad Tecnológica de Panamá'],
      size=13, color=RGBColor(0x9A, 0xAE, 0xB8), espacio=2)
telefono(s, '06-consulta.jpg', 9.35, 0.75, h=6.0)
notas(s, 'Presentamos el Sprint 4. Es el sprint de la regla que sostiene todo el producto: tener cuenta de profesional '
         'no da acceso a nada si la paciente no lo abre. Todo sale de la aplicación corriendo, con datos inventados.')

# Sprint anterior ----------------------------------------------------
s = nueva()
titulo(s, 'Dónde quedó el Sprint 3')
for i, (num, etq, sub) in enumerate([('5 de 5', 'ítems del backlog', 'todos integrados en la rama principal'),
                                      ('26', 'puntos de historia', 'en el Sprint 2 fueron 21'),
                                      ('130', 'pruebas automáticas', 'todas en verde')]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.55, 3.8, 1.85)
    texto(s, x + 0.35, 1.75, 3.2, 0.9, num, size=48, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.65, 3.2, 0.7, [[(etq, {'bold': True, 'size': 16})], [(sub, {'size': 13, 'color': GRIS})]], espacio=0)
for i, (cab, items) in enumerate([
        ('Qué entregamos', ['La paciente crea su cuenta (PB-20).',
                            'Ve su cartilla ordenada y abre el documento original (PB-07 y PB-06).',
                            'Agrega registros con foto, galería o PDF (PB-05).']),
        ('Qué nos dejó para este sprint', ['Compartir y canjear en el mismo sprint, para mostrar el recorrido completo.',
                                           'Decidir P-16: cómo se entera el profesional de una revocación.',
                                           'Empezar Selenium para no acumular más casos de prueba.'])]):
    x = 0.6 + i * 6.15
    tarjeta(s, x, 3.75, 5.95, 3.1)
    texto(s, x + 0.4, 3.95, 5.2, 0.5, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.4, 4.6, 5.2, 2.2, items, size=15, espacio=10)
notas(s, 'Antes de empezar, dónde quedamos. En el Sprint 3 entregamos los cinco ítems: la paciente crea su cuenta, ve '
         'su cartilla, abre el papel original y agrega registros. De ahí sale este sprint: compartir y canjear juntos, '
         'para que el recorrido entre la paciente y el profesional se pueda mostrar completo.')

# Daily Scrum --------------------------------------------------------
s = nueva()
titulo(s, 'Daily Scrum')
for i, (cab, items) in enumerate([
        ('Qué hicimos', ['Compartir con categorías y tiempo, y revocar (H3).',
                         'Canje, consulta autorizada y denegación explicada (H4).',
                         '24 puntos y 216 pruebas en verde.']),
        ('Qué haremos', ['La actividad de la paciente: la bitácora (H5).',
                         'El pipeline en GitLab CI (PB-14).',
                         'Las pruebas de navegador con Selenium (PB-15).']),
        ('Qué problemas tuvimos', ['Selenium sigue sin empezar.',
                                   'Falta decidir cómo llega el código de GitHub a GitLab.',
                                   'Textos y topes que esperan al Product Owner.'])]):
    x = 0.6 + i * 4.1
    tarjeta(s, x, 1.6, 3.85, 3.4)
    texto(s, x + 0.35, 1.85, 3.2, 0.6, cab, size=20, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, 2.6, 3.2, 2.3, items, size=16, espacio=14)
notas(s, 'Propuesta: lo dice Tiphany (Scrum Master), en un minuto. Hicimos los permisos y el canje. Haremos la bitácora, '
         'el pipeline y Selenium. El problema que más nos frena es que Selenium no ha empezado y que el pipeline depende '
         'de conectar GitHub con GitLab.')

# Historias de usuario del sprint ------------------------------------
s = nueva()
titulo(s, 'Historias de usuario del Sprint 4')
cuadro(s, 0.6, 1.5, [1.9, 6.3, 0.9, 0.7, 2.3], [
    ['Historia', 'Enunciado', 'Ítem', 'Pts', 'Estado'],
    ['HU-07 · Autorizar', 'Como paciente, quiero autorizar por categorías y por un tiempo limitado, para no tener que '
     'entregar toda mi cartilla.', 'PB-09', '8', 'Hecha (falta Selenium)'],
    ['HU-09 · Revocar', 'Como paciente, quiero revocar un permiso activo, para cortar un acceso que ya no quiero '
     'mantener.', 'PB-11', '5', 'Hecha (falta Selenium)'],
    ['HU-08 · Canjear y consultar', 'Como profesional de salud, quiero canjear una autorización después de entrar con '
     'mi cuenta, para consultar solo lo que el paciente decidió mostrarme.', 'PB-10', '8', 'Hecha (falta Selenium)'],
    ['RF-15 · Pedir más alcance', 'Permitir al profesional solicitar la ampliación del alcance (criterio 5 de HU-08).',
     'PB-19', '3', 'Hecho (falta Selenium)'],
], size=12, alto=0.85, derecha=(3,))
texto(s, 0.6, 5.6, 12.1, 0.6, 'PB-19 no es una historia propia: cumple el requisito RF-15. La prueba de Selenium de las '
      'cuatro llega con PB-15 en el Sprint 5.', size=13, color=GRIS)
notas(s, 'Propuesta: lo dice María (Product Owner). Estas son las historias del sprint, con el enunciado tal como está en '
         'el backlog: compartir, revocar y canjear, más el pedido de ampliación. Las cuatro quedaron hechas; les falta '
         'su prueba de navegador.')

# Historias corregidas -----------------------------------------------
CAB_HU = ['Historia: rol, necesidad y beneficio', 'Corrección y validación', 'Seguridad y trazabilidad',
          'Éxito medible', 'Aporte a la pregunta']
ANCHOS_HU = [2.6, 2.55, 2.55, 1.75, 2.65]
for parte, filas_hu in enumerate([
    [['HU-01 · Como paciente, quiero que solo yo abra mi cartilla, para que no quede expuesta',
      'El error de ingreso no dice qué dato falló. La cédula acepta todas las variantes panameñas',
      'Sin sesión no llega nada en el HTML. Cambiar el id no abre otra cartilla. Intentos fallidos anotados',
      'CP-01 y CP-02; 0 cartillas ajenas abiertas', 'Quien la alimenta es la única que la abre'],
     ['HU-02 · Como profesional, quiero entrar con mi cuenta, para que cada consulta quede a mi nombre',
      'Se declara que la idoneidad no se verifica contra un registro externo',
      'Sin permiso vigente no ve nada. No existe ruta que busque pacientes', 'CP-03; 0 rutas de búsqueda',
      'El médico no alimenta ni busca: solo entra con su identidad'],
     ['HU-04 · Como paciente, quiero ver mi cartilla ordenada, para encontrar rápido lo que me piden',
      'Por categoría y fecha. Sin institución, se dice. Visor con cargando, error y sin documento',
      'Documento ajeno, inexistente o borrado: la misma respuesta', 'CP-06 y CP-15',
      'Lo que ella alimenta se ve ordenado y con su procedencia'],
     ['HU-13 · Como paciente, quiero crear mi cuenta, para empezar sin que nadie me registre',
      'Historia nueva (CR-14). El error nombra el dato que falta. Clave de 8 o más, distinta de la cédula',
      'Clave con BCrypt. Cédula repetida, mensaje neutro. Crear la cuenta no abre sesión', 'CP-17 y CP-18',
      'Si ella alimenta su cartilla, ella misma se registra']],
    [['HU-07 · Como paciente, quiero autorizar por categorías y por tiempo, para no entregar toda mi cartilla',
      '15 minutos, 2 horas o 24 horas, con propósito. Nada viene marcado. Se muestra lo que queda fuera',
      'Código sin I, O, 0, 1, 5 ni 8. Vence solo. La creación se anota', 'CP-08; CP-16 con 10 000 códigos',
      'Ella decide qué parte se muestra y hasta cuándo'],
     ['HU-08 · Como profesional, quiero canjear un código, para ver solo lo que la paciente decidió',
      'Sirve en minúsculas y sin guion. Un mensaje para inválido, vencido, revocado y ya canjeado',
      'Lo no autorizado no viaja en el HTML. Tope de 10 fallos en 15 min. Canje, consulta y denegación anotados',
      'CP-09 y CP-10; consultas denegadas por alcance', 'El médico ve solo lo que ella eligió'],
     ['HU-09 · Como paciente, quiero revocar un permiso, para cortar un acceso que ya no quiero',
      'Nuevo criterio (CR-15): la consulta abierta se vacía sin recargar',
      'Solo la dueña revoca. El servidor decide el corte. La revocación se anota', 'CP-11; corte en menos de 6 s',
      'Ella puede cortar el acceso cuando quiera'],
     ['HU-10 · Como paciente, quiero ver quién consultó mi información, cuándo y qué recibió',
      'Incluye las denegaciones, las revocaciones y las acciones propias',
      'Solo inserción: la base rechaza cambiar o borrar filas', 'CP-12; 0 update o delete',
      'Ella ve quién usó lo que alimentó']]]):
    s = nueva()
    titulo(s, 'Historias corregidas (%d de 2)' % (parte + 1))
    if parte == 0:
        texto(s, 0.6, 1.2, 12.1, 0.4, [[('Pregunta del cliente: ', {'bold': True}),
                                        ('¿quién alimenta un diario personal? La paciente.', {'italic': True})]],
              size=15, color=PETROLEO)
    cuadro(s, 0.6, 1.7, ANCHOS_HU, [CAB_HU] + filas_hu, size=11, alto=1.2)
    notas(s, 'Propuesta: lo dice María (Product Owner). Cada historia dice quién la usa, qué necesita y para qué; '
             'su criterio quedó medible, con su regla de seguridad, lo que deja anotado y el caso de prueba que la '
             'comprueba. Y cada una responde a la pregunta del cliente: la cartilla la alimenta y la controla la paciente.')

# Matriz de triple restricción ---------------------------------------
s = nueva()
titulo(s, 'Matriz de triple restricción')
for i, (cab, items) in enumerate([
        ('Alcance', ['En el sprint: HU-07, HU-08, HU-09 y la solicitud de ampliación (24 puntos).',
                     'Postergado: ampliar con el mismo código (P-21) y el Selenium de CP-08 a CP-11.',
                     'Por qué: un código que nadie canjea no se puede mostrar, así que H3 y H4 van juntos.']),
        ('Tiempo', ['Capacidad: 5 personas, 2 sesiones conjuntas, 108.5 horas.',
                    'Velocidad: 24 de 24 puntos; antes 21 y 26.',
                    'Ajuste: comprometimos cerca del promedio y dejamos PB-19 como lo primero a recortar.']),
        ('Recursos', ['Roles: Product Owner, Scrum Master y tres developers.',
                      'Herramientas: Java 21, Spring Boot, PostgreSQL 17, JUnit 5, GitHub.',
                      'Limitaciones y dependencias: sin Docker; GitLab CI (P-11); no hay registro de idoneidad (P-04).']),
        ('Calidad', ['Revisión de acceso antes de integrar cada hito.',
                     '216 pruebas en verde; el filtrado se comprobó leyendo el HTML.',
                     'Indicadores en las siguientes diapositivas.'])]):
    x = 0.6 + (i % 2) * 6.15
    y = 1.45 + (i // 2) * 2.85
    tarjeta(s, x, y, 5.95, 2.65)
    texto(s, x + 0.35, y + 0.2, 5.3, 0.5, cab, size=19, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 0.8, 5.3, 1.8, items, size=13, espacio=6)
notas(s, 'Propuesta: lo dice María. El alcance fueron cuatro ítems y 24 puntos, el tiempo dos sesiones conjuntas, los '
         'recursos los cinco del equipo con herramientas gratuitas, y la calidad se cuidó revisando acceso antes de integrar.')

# Indicadores elegidos -----------------------------------------------
s = nueva()
titulo(s, 'Indicadores de calidad que elegimos')
cuadro(s, 0.6, 1.45, [2.6, 1.0, 8.5], [
    ['Indicador', 'Usamos', 'Por qué'],
    ['GQM · LOC / ELOC', 'Sí', 'Tamaño de lo construido, para comparar sprints'],
    ['GQM · Esfuerzo', 'Sí', 'Las horas de cada sprint: de ahí sale la factura'],
    ['GQM · Defectos y su edad', 'Sí', 'Cuánto encontramos y cuánto tardamos en cerrarlo'],
    ['GQM · Productividad', 'Sí', 'Puntos por hora, para comprometer lo que podemos cumplir'],
    ['GQM · Puntos de función', 'No', 'Estimamos en puntos de historia; contar funciones no cambia ninguna decisión'],
    ['ISO 25010 · Seguridad', 'Sí', 'La regla de acceso es el producto: un fallo muestra la cartilla de otra persona'],
    ['ISO 25010 · Adecuación funcional', 'Sí', 'Cada historia tiene criterios de aceptación y casos de prueba'],
    ['ISO 25010 · Confiabilidad', 'Sí', 'Lo que ya funciona no se puede romper al integrar'],
    ['ISO 25010 · Usabilidad', 'Sí', 'La paciente lo usa en el teléfono, en la consulta'],
    ['ISO 25010 · Mantenibilidad', 'Sí', 'Cinco personas tocan el mismo código'],
    ['ISO 25010 · Rendimiento', 'Sí', 'Al revocar, la consulta tiene que vaciarse en segundos'],
    ['ISO 25010 · Compatibilidad', 'En parte', 'Navegadores de teléfono; no interopera con instituciones, por diseño'],
], size=12, alto=0.4)
notas(s, 'Propuesta: lo dice Hernán (QA). Para AXON pesan Seguridad, Adecuación funcional y Confiabilidad, porque '
         'un fallo de acceso deja ver la cartilla de otra persona. Puntos de función no lo usamos porque ya estimamos en '
         'puntos de historia.')

# Aplicación de los indicadores --------------------------------------
CAB_QA = ['Indicador', 'Cómo se mide', 'Herramienta', 'Resultado del Sprint 4', 'Interpretación']
ANCHOS_QA = [1.8, 2.8, 2.4, 2.6, 2.5]
for parte, filas_qa in enumerate([
    [['LOC / ELOC', 'Líneas agregadas en el sprint y líneas efectivas del producto', 'git diff y un script de '
      'conteo; SonarQube, previsto', '+2,068 de producto y +1,371 de pruebas; 3,942 efectivas en total',
      'Por cada línea nueva hubo 0.66 de prueba'],
     ['Esfuerzo', 'Horas por actividad e integrante', 'Registro de horas (Excel)', '108.5 horas',
      '4.5 horas por punto de historia'],
     ['Productividad', 'Puntos completados entre horas', 'Registro de horas y backlog', '0.22 puntos por hora '
      '(Sprint 2: 0.17; Sprint 3: 0.22)', 'Estable: podemos comprometer cerca de 24 puntos'],
     ['Defectos', 'Hallazgos de la revisión de acceso y de las pruebas', 'Revisión del PR contra la regla de '
      'acceso', '6 hallados y 6 corregidos; 5 abiertos de severidad baja', 'Ningún defecto de riesgo alto abierto'],
     ['Edad de defectos', 'Días entre que se detecta y se cierra', 'Registro del sprint', 'Corregidos: 0 días, '
      'uno de 4. Abiertos: de 6 a 13 días', 'Lo de seguridad se cierra antes de integrar'],
     ['Adecuación funcional', 'Criterios cumplidos y casos de prueba automatizados', 'JUnit 5 y MockMvc; '
      'Selenium en el Sprint 5', '4 de 4 ítems; 4 de 18 CP automatizados', 'Funciona; falta la prueba de '
      'navegador']],
    [['Seguridad', 'Hallazgos de riesgo alto y rutas que listan pacientes', 'Revisión de acceso; OWASP ZAP, '
      'previsto', '0 altos abiertos; 0 rutas de búsqueda', 'ZAP medirá lo que la revisión no ve'],
     ['Confiabilidad', 'Pruebas en verde al integrar', 'Maven y JUnit 5', '216 de 216 (eran 130)',
      'Sin regresiones al integrar H3 y H4'],
     ['Usabilidad', 'Pantallas revisadas a 375 px', 'Modo dispositivo de Chrome', '14 de 14 capturas; un '
      'botón desbordado, corregido', 'Falta probar en un teléfono real'],
     ['Mantenibilidad', 'Líneas efectivas por clase', 'Script de conteo; SonarQube, previsto', '45 clases, 45 '
      'líneas efectivas por clase', 'Clases pequeñas, una responsabilidad'],
     ['Rendimiento', 'Tiempo desde que se revoca hasta que la consulta se vacía', 'Cronómetro contra PostgreSQL; '
      'JMeter, previsto', 'Menos de 6 s (pregunta cada 5 s)', 'Cumple sin dejar una conexión abierta'],
     ['Compatibilidad', 'Navegadores donde se probó', 'Chrome; Safari de iPhone', 'Chrome en escritorio y '
      'teléfono; Safari solo en el Sprint 3', 'Falta Safari para H3 y H4']]]):
    s = nueva()
    titulo(s, 'Indicadores aplicados al Sprint 4 (%d de 2)' % (parte + 1))
    cuadro(s, 0.6, 1.45, ANCHOS_QA, [CAB_QA] + filas_qa, size=11, alto=0.88)
    notas(s, 'Propuesta: lo dice Hernán. Lo que dice «previsto» es la herramienta del curso que vamos a usar para medirlo '
             'mejor; el resultado de hoy sale de lo que ya tenemos.')

# Impacto de la triple restricción -----------------------------------
s = nueva()
titulo(s, 'Impacto de la triple restricción en el Sprint 4')
for i, (cab, items) in enumerate([
        ('Historias ajustadas por tiempo', ['PB-19 quedó solo en la solicitud; ampliar con el mismo código pasó a '
                                            'P-21.', 'Las pruebas Selenium de CP-08 a CP-11 pasaron al Sprint 5.']),
        ('Tareas movidas por recursos', ['El pipeline espera a decidir cómo llega el código a GitLab (P-11).',
                                         'Trabajamos en sesiones conjuntas, con una sola cuenta.']),
        ('Decisiones para proteger la calidad', ['Decidimos cómo se entera la consulta del corte antes de construirla '
                                                 '(DEC-30).', 'Revisión de acceso antes de cada merge: 5 hallazgos '
                                                 'corregidos.']),
        ('Riesgos mitigados', ['Adivinar códigos: tope de 10 fallos y alfabeto sin ambigüedades.',
                               'Seguir viendo tras revocar: el servidor corta y la pantalla pregunta cada 5 s.'])]):
    x = 0.6 + (i % 2) * 6.15
    y = 1.45 + (i // 2) * 2.85
    tarjeta(s, x, y, 5.95, 2.65, fondo=RGBColor(0xFB, 0xEE, 0xEC) if i == 3 else BLANCO)
    texto(s, x + 0.35, y + 0.2, 5.3, 0.5, cab, size=19, font=SERIF, color=PETROLEO)
    texto(s, x + 0.35, y + 0.85, 5.3, 1.7, items, size=14, espacio=8)
notas(s, 'Propuesta: lo dice Hernán. Recortamos lo deseable antes que lo esencial, movimos Selenium al Sprint 5 y no '
         'integramos nada sin la revisión de acceso.')

# Evidencias ---------------------------------------------------------
s = nueva()
titulo(s, 'Evidencias')
for i, (archivo, t) in enumerate([('02-compartir-marcado.jpg', 'La paciente elige qué comparte'),
                                  ('06-consulta.jpg', 'El médico ve solo eso'),
                                  ('09-fuera-del-permiso.jpg', 'Lo demás se niega y se anota')]):
    x = 0.6 + i * 2.75
    telefono(s, archivo, x, 1.45, h=4.6)
    texto(s, x, 6.2, 2.5, 0.6, t, size=13, color=GRIS)
texto(s, 9.0, 1.6, 3.7, 5.0, [
    [('216', {'size': 40, 'font': SERIF, 'color': PETROLEO})], 'pruebas automáticas en verde',
    [('< 6 s', {'size': 40, 'font': SERIF, 'color': PETROLEO})], 'hasta que la consulta se vacía al revocar',
    [('0', {'size': 40, 'font': SERIF, 'color': PETROLEO})], 'categorías no autorizadas en el HTML del médico'],
    size=14, espacio=4)
notas(s, 'Propuesta: lo dice Hernán. Todo sale de la aplicación corriendo contra PostgreSQL, con datos inventados.')

# Siguiente sprint ---------------------------------------------------
s = nueva()
titulo(s, 'Sprint 5: lo que haremos')
texto(s, 0.6, 1.55, 7.6, 1.4,
      'La paciente ve en Actividad quién entró a su cartilla, qué vio y qué se le negó, y el pipeline corre las pruebas '
      'de cada cambio, Selenium incluido.', size=19, font=SERIF, color=PETROLEO)
for i, (pb, t, quien, pts) in enumerate([('PB-12', 'Bitácora de actividad (H5)', 'Andrés', '5'),
                                         ('PB-14', 'Pipeline de compilación y pruebas en GitLab CI (H6)', 'Andrés', '5'),
                                         ('PB-15', 'Suite de pruebas con Selenium (H6)', 'Hernán', '8')]):
    y = 3.35 + i * 0.85
    tarjeta(s, 0.6, y, 7.6, 0.68)
    texto(s, 0.85, y + 0.17, 1.2, 0.4, pb, size=15, bold=True, color=PETROLEO)
    texto(s, 2.05, y + 0.17, 4.5, 0.4, t, size=15)
    texto(s, 6.0, y + 0.17, 2.0, 0.4, quien + ' · ' + pts + ' pts', size=15, color=GRIS, align=PP_ALIGN.RIGHT)
texto(s, 0.6, 6.05, 7.6, 0.5, '18 puntos, según la velocidad de 21, 26 y 24.', size=14, color=GRIS)
tarjeta(s, 8.8, 1.55, 3.95, 5.0, fondo=MENTA)
texto(s, 9.15, 1.8, 3.3, 0.5, 'Además', size=20, font=SERIF, color=PETROLEO)
texto(s, 9.15, 2.45, 3.3, 3.9, ['Anotar en cada PR quién lo revisó, antes del merge.',
                                'Cerrar P-07, P-18, P-19, P-20 y P-21 con el Product Owner.',
                                'Probar en un teléfono real cada pantalla nueva.',
                                'Guardar la evidencia de la revisión y la retro el mismo día.'], size=15, espacio=12)
notas(s, 'Propuesta: lo dice Tiphany (Scrum Master). El Sprint 5 cierra la fase 1: la bitácora que la paciente puede '
         'leer, y el pipeline que corre todas las pruebas, Selenium incluido, en cada cambio.')

# Factura ------------------------------------------------------------
s = nueva()
titulo(s, 'Factura del Sprint 4 · N.º 005')
cuadro(s, 0.6, 1.45, [2.3, 2.6, 1.0, 1.4], [
    ['Integrante', 'Rol', 'Horas', 'Importe'],
    ['Tiphany Díaz', 'Scrum Master', '17.0', '₦1,870'],
    ['María Ferrer', 'Product Owner', '18.0', '₦2,160'],
    ['Justine Hernández', 'Developer', '23.5', '₦2,350'],
    ['Andrés Mendoza', 'Developer', '19.0', '₦1,900'],
    ['Hernán Solano', 'Developer (QA)', '31.0', '₦3,100'],
    ['Total', '', '108.5', '₦11,380'],
], size=13, alto=0.5, derecha=(2, 3))
texto(s, 8.3, 1.45, 4.4, 5.5, [
    [('Qué se cobra', {'bold': True, 'color': PETROLEO})],
    'Sprint 4: permisos, canje y consulta autorizada (24 puntos).',
    'Historias corregidas.',
    'Triple restricción e indicadores de calidad aplicados.',
    'Evidencias: 216 pruebas en verde, capturas de la app y el repositorio.',
    [('Valor del sprint: ₦11,380.', {'bold': True})]], size=14, espacio=8)
texto(s, 0.6, 5.3, 7.3, 1.5, 'Horas estimadas al cierre del sprint, a la tarifa de cada rol (₦1 = $1). No hubo otros '
      'gastos: todo lo que usamos es gratis o con licencia de estudiante.', size=13, color=GRIS)
notas(s, 'Propuesta: lo dice Justine. La factura 005 cobra ₦11,380 por 108.5 horas, a la tarifa de cada rol.')

# Cierre -------------------------------------------------------------
s = nueva(OSCURO)
texto(s, 0.8, 2.6, 11.7, 1.4, 'Gracias', size=60, font=SERIF, color=BLANCO)
texto(s, 0.8, 4.0, 11.0, 0.6, 'AXON · Revisión del Sprint 4', size=18, color=RGBColor(0x9A, 0xAE, 0xB8))

prs.core_properties.title = 'AXON · Revisión del Sprint 4'
prs.core_properties.author = 'Equipo AXON'
prs.save(OUT)
print('listo:', OUT, len(prs.slides), 'diapositivas')
