# -*- coding: utf-8 -*-
"""Genera el documento de entrega del Sprint 6 a partir del docx del Sprint 1, con la estructura de los anteriores y lo
que dejó este sprint: corregir y eliminar, la ficha de emergencia, OWASP ZAP en el pipeline, el MVP de la segunda
revisión, triple restricción, indicadores comparados con el Sprint 5 y presupuesto.

Uso: py generar_sprint6.py <sprint1.docx> <salida.docx> <carpeta de capturas>
"""
import copy
import os
import sys
from xml.sax.saxutils import escape

import docx
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Emu
from docx.text.paragraph import Paragraph

SRC, OUT, CAPS = sys.argv[1:4]
d = docx.Document(SRC)
body = d.element.body
W = nsdecls('w')


# ---------------------------------------------------------------- utilidades

def texto(el):
    return ''.join(t.text or '' for t in el.iter(qn('w:t')))


def parrafo(prefijo):
    for el in body.iterchildren():
        if el.tag == qn('w:p') and texto(el).startswith(prefijo):
            return el
    raise KeyError(prefijo)


T = [el for el in body.iterchildren() if el.tag == qn('w:tbl')]  # T[0] es la tabla 1


def fijar_texto(p, nuevo):
    """Deja en el párrafo una sola corrida, con el formato de la primera, y el texto nuevo."""
    rs = p.findall(qn('w:r'))
    primera = next(r for r in rs if r.find(qn('w:t')) is not None)
    for hijo in list(p):
        if hijo.tag in (qn('w:r'), qn('w:proofErr'), qn('w:hyperlink')) and hijo is not primera:
            p.remove(hijo)
    for hijo in list(primera):
        if hijo.tag not in (qn('w:rPr'), qn('w:t')):
            primera.remove(hijo)
    t = primera.find(qn('w:t'))
    t.text = nuevo
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def celdas(tr):
    return tr.findall(qn('w:tc'))


def filas(tbl):
    return tbl.findall(qn('w:tr'))


def fijar_celda(tc, partes):
    """Reemplaza el contenido de la celda por uno o varios párrafos, con el formato del primero."""
    partes = partes if isinstance(partes, list) else [partes]
    ps = tc.findall(qn('w:p'))
    molde = copy.deepcopy(ps[0])
    for p in ps:
        tc.remove(p)
    for parte in partes:
        p = copy.deepcopy(molde)
        fijar_texto(p, parte)
        tc.append(p)


def fijar_fila(tr, valores):
    for tc, v in zip(celdas(tr), valores):
        if v is not None:
            fijar_celda(tc, v)


def clonar_fila(tbl, fuente, valores, antes_de=None):
    tr = copy.deepcopy(filas(tbl)[fuente])
    fijar_fila(tr, valores)
    if antes_de is None:
        tbl.append(tr)
    else:
        filas(tbl)[antes_de].addprevious(tr)
    return tr


def rpr(bold=False, sz=22, color='000000', italic=False):
    return ('<w:rPr><w:rFonts w:ascii="Arial" w:eastAsia="Arial" w:hAnsi="Arial" w:cs="Arial"/>'
            + ('<w:b/>' if bold else '') + ('<w:i/>' if italic else '')
            + '<w:color w:val="' + color + '"/><w:sz w:val="' + str(sz) + '"/><w:lang w:val="es-PA"/></w:rPr>')


def corrida(t, **k):
    return '<w:r>' + rpr(**k) + '<w:t xml:space="preserve">' + escape(t) + '</w:t></w:r>'


def corridas(spec, **k):
    if isinstance(spec, str):
        return corrida(spec, **k)
    return ''.join(corrida(t, **dict(k, bold=b)) for t, b in spec)


def par(spec, antes=None, despues=120, jc='both', **k):
    sp = '<w:spacing ' + ('w:before="' + str(antes) + '" ' if antes is not None else '') + 'w:after="' + str(despues) + '"/>'
    return parse_xml('<w:p ' + W + '><w:pPr>' + sp + '<w:jc w:val="' + jc + '"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>'
                     + corridas(spec, **k) + '</w:p>')


def H1(t):
    return par(t, antes=240, despues=80, bold=True)


def H2(t):
    return par(t, antes=160, despues=80, bold=True)


def P(spec):
    return par(spec)


def vacio():
    return parse_xml('<w:p ' + W + '><w:pPr><w:spacing w:after="0"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr></w:p>')


TBLPR = ('<w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="9360" w:type="dxa"/><w:jc w:val="center"/>'
         '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" '
         'w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>')


def tabla(encabezado, cuerpo, anchos, total=None):
    assert sum(anchos) == 9360, anchos

    def celda(valor, ancho, enc=False, negrita=False):
        partes = valor if isinstance(valor, list) else [valor]
        sp = '<w:spacing w:before="40" w:after="40"/>' if enc else '<w:spacing w:before="20" w:after="20"/>'
        ps = ''.join('<w:p><w:pPr>' + sp + '<w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>'
                     + corrida(x, bold=enc or negrita, sz=20) + '</w:p>' for x in partes)
        shd = '<w:shd w:val="clear" w:color="auto" w:fill="DAE9F7"/>' if enc else ''
        return '<w:tc><w:tcPr><w:tcW w:w="' + str(ancho) + '" w:type="dxa"/>' + shd + '</w:tcPr>' + ps + '</w:tc>'

    def fila(vals, enc=False, negrita=False):
        return ('<w:tr><w:trPr>' + ('<w:tblHeader/>' if enc else '') + '<w:jc w:val="center"/></w:trPr>'
                + ''.join(celda(v, a, enc, negrita) for v, a in zip(vals, anchos)) + '</w:tr>')

    grid = ''.join('<w:gridCol w:w="' + str(a) + '"/>' for a in anchos)
    xml = ('<w:tbl ' + W + '>' + TBLPR + '<w:tblGrid>' + grid + '</w:tblGrid>' + fila(encabezado, enc=True)
           + ''.join(fila(f) for f in cuerpo) + (fila(total, negrita=True) if total else '') + '</w:tbl>')
    return parse_xml(xml)


def recuadro(t):
    xml = ('<w:tbl ' + W + '>' + TBLPR + '<w:tblGrid><w:gridCol w:w="9360"/></w:tblGrid><w:tr><w:trPr><w:jc w:val="center"/></w:trPr>'
           '<w:tc><w:tcPr><w:tcW w:w="9360" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/></w:tcPr>'
           '<w:p><w:pPr><w:spacing w:after="240"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corridas(t) + '</w:p></w:tc></w:tr></w:tbl>')
    return parse_xml(xml)


def tabla_capturas(a, b):
    """Dos capturas de teléfono con su leyenda, como las tablas del prototipo del Sprint 1."""
    def leyenda(codigo, titulo, desc):
        return ('<w:tc><w:tcPr><w:tcW w:w="1872" w:type="dxa"/></w:tcPr>'
                '<w:p><w:pPr><w:spacing w:before="80" w:after="20"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(codigo, sz=17, color='6A6A6A') + '</w:p>'
                '<w:p><w:pPr><w:spacing w:after="80"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(titulo, bold=True, sz=20) + '</w:p>'
                '<w:p><w:pPr><w:spacing w:after="80"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(desc, sz=18, color='333333') + '</w:p></w:tc>')
    imagen = '<w:tc><w:tcPr><w:tcW w:w="2808" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:spacing w:before="80" w:after="80"/></w:pPr></w:p></w:tc>'
    xml = ('<w:tbl ' + W + '><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           '<w:tblGrid><w:gridCol w:w="2808"/><w:gridCol w:w="1872"/><w:gridCol w:w="2808"/><w:gridCol w:w="1872"/></w:tblGrid>'
           '<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>' + imagen + leyenda(*a[1:]) + imagen + leyenda(*b[1:]) + '</w:tr></w:tbl>')
    tbl = parse_xml(xml)
    tcs = tbl.findall('.//' + qn('w:tc'))
    for tc, item in ((tcs[0], a), (tcs[2], b)):
        p = Paragraph(tc.find(qn('w:p')), d._body)
        p.add_run().add_picture(os.path.join(CAPS, item[0]), width=Emu(1371600))
    return tbl


def fijar_anchos(tbl, anchos):
    assert sum(anchos) == 9360, anchos
    grid = tbl.find(qn('w:tblGrid'))
    for gc, a in zip(grid.findall(qn('w:gridCol')), anchos):
        gc.set(qn('w:w'), str(a))
    for tr in filas(tbl):
        for tc, a in zip(celdas(tr), anchos):
            tc.find(qn('w:tcPr')).find(qn('w:tcW')).set(qn('w:w'), str(a))


def insertar_despues(ref, elementos):
    for el in elementos:
        ref.addnext(el)
        ref = el
    return ref


def imagen_ancha(nombre, ancho_emu, leyenda):
    """Una captura a lo ancho de la página, centrada, con una línea de leyenda debajo."""
    p = parse_xml('<w:p ' + W + '><w:pPr><w:keepNext/><w:spacing w:before="120" w:after="40"/><w:jc w:val="center"/></w:pPr></w:p>')
    Paragraph(p, d._body).add_run().add_picture(os.path.join(CAPS, nombre), width=Emu(ancho_emu))
    return [p, par(leyenda, despues=160, jc='center', sz=18, color='555555')]


# ---------------------------------------------------------------- Portada: erratas del docx del Sprint 1

for p in body.iterchildren(qn('w:p')):
    ts = list(p.iter(qn('w:t')))
    if texto(p).startswith('Justinie '):
        ts[0].text, ts[1].text = 'Justin', 'e '
    elif texto(p) == 'María Felix Mosquera':
        ts[1].text = 'Félix'


# ---------------------------------------------------------------- 1. Información del equipo

fijar_fila(filas(T[0])[3], [None, 'Sprint 6'])
fijar_fila(filas(T[0])[4], [None, 'Semana del 26 al 30 de octubre de 2026'])
fijar_texto(parrafo('El equipo pasó de seis a cinco'),
            'Somos cinco: María Ferrer como Product Owner, Tiphany Díaz como Scrum Master, y Justine Hernández, Andrés '
            'Mendoza y Hernán Solano como developers, responsables del backend y la calidad, de la seguridad y el DevOps, '
            'y del QA. En el Sprint 6 construimos en una sesión conjunta larga el primer día y dedicamos el resto de la '
            'semana a revisar, integrar y preparar la segunda revisión.')

# ---------------------------------------------------------------- 2. Bases del proyecto

fijar_texto(parrafo('Esta sección reemplaza las bases'),
            'Las bases se reformularon en el Sprint 1 y se mantienen. Solo cambian con un cambio de requisitos '
            'registrado: hay tres (CR-13 a CR-15, sección 2.12), de los sprints 2 y 3, y esta versión ya los incorpora. '
            'El Sprint 6 no cambió ningún requisito; las decisiones que tomó interpretan lo que la especificación no '
            'definía y están en la sección 3.3.3.')
fijar_fila(filas(T[2])[1], ['Registro de cuenta e inicio de sesión del paciente (CR-14)', None])
fijar_fila(filas(T[5])[4], [None, None, 'Instrumento en el Anexo A. Aplicación: _______'])
clonar_fila(T[6], 16, ['RF-17', 'Permitir al paciente crear su cuenta con cédula, nombre y clave, sin abrir sesión al crearla',
                       'N-01 (CR-14)', 'HU-13'])
fijar_fila(filas(T[8])[1], [None, None, 'HU-01, HU-02, HU-13'])
hu09 = filas(T[9])[9]
crit = celdas(hu09)[2]
nuevo = copy.deepcopy(crit.findall(qn('w:p'))[-1])
fijar_texto(nuevo, '6. Si el profesional tiene la consulta abierta, deja de ver la cartilla sin recargar la página (CR-15).')
crit.append(nuevo)
clonar_fila(T[9], 12, ['HU-13',
                       'Como paciente, quiero crear mi propia cuenta con mi cédula y una clave, para empezar a guardar mi cartilla sin depender de que alguien más me registre.',
                       ['1. El formulario pide cédula, nombre y clave con confirmación, y un dato faltante o inválido se nombra en el mensaje.',
                        '2. La validación se hace en el servidor; el navegador solo la anticipa.',
                        '3. La clave se guarda con BCrypt y no aparece en la respuesta ni en el registro de la aplicación.',
                        '4. Si la cédula ya tiene cuenta, el mensaje es neutro y no confirma que existe.',
                        '5. Al terminar, la paciente llega al ingreso con un aviso de cuenta creada; crear la cuenta no abre sesión.',
                        '6. La cuenta nueva entra por la misma puerta que las demás y su cartilla empieza vacía.',
                        '7. Un profesional autenticado no puede usar el registro para crear una cuenta de paciente.',
                        '8. No existe registro de profesionales: queda fuera del alcance.']])

# 2.10 Backlog al cierre del Sprint 6
estados = {
    'PB-01': 'Hecho (S2)', 'PB-02': 'Hecho (S2)', 'PB-03': 'Hecho (S2)', 'PB-04': 'Hecho (S2)', 'PB-05': 'Hecho (S3)',
    'PB-06': 'Hecho (S3)', 'PB-07': 'Hecho (S3)', 'PB-08': 'Hecho (S6)', 'PB-09': 'Hecho (S4)', 'PB-10': 'Hecho (S4)',
    'PB-11': 'Hecho (S4)', 'PB-12': 'Hecho (S5)', 'PB-13': 'Hecho (S3)', 'PB-14': 'Hecho (S5)', 'PB-15': 'Hecho (S5)',
    'PB-16': 'Hecho (S6)',
}
responsables = {'PB-08': 'Justine', 'PB-14': 'Andrés', 'PB-15': 'Hernán', 'PB-16': 'Andrés'}
backlog = T[10]
for tr in filas(backlog)[1:]:
    pb = texto(celdas(tr)[0])
    if pb in estados:
        fijar_celda(celdas(tr)[5], estados[pb])
    if pb in responsables:
        fijar_celda(celdas(tr)[4], responsables[pb])
clonar_fila(backlog, 16, ['PB-20', 'Registro de cuenta del paciente (CR-14)', 'HU-13, RF-17', '5', 'Equipo',
                          'Hecho (S3)'], antes_de=len(filas(backlog)) - 1)
fijar_celda(celdas(filas(backlog)[-1])[3], '96')
fijar_anchos(backlog, [850, 3350, 1250, 600, 1410, 1900])
deseables = T[11]
fijar_celda(celdas(filas(deseables)[0])[4], 'Estado (orden de recorte)')
for tr in filas(deseables)[1:]:
    pb = texto(celdas(tr)[0])
    nuevo_e = {'PB-17': 'Hecho (S6)', 'PB-18': 'Planificado (S7); se recorta primero',
               'PB-19': 'Hecho (S4)'}.get(pb)
    if nuevo_e:
        fijar_celda(celdas(tr)[4], nuevo_e)
fijar_texto(parrafo('El backlog suma 107 puntos'),
            'El backlog suma 112 puntos: 96 de núcleo, ya completos, y 16 deseables, de los que quedan 8. El cambio CR-14 '
            'había agregado PB-20, el registro de cuenta, con 5 puntos. Con el Sprint 6 terminó el núcleo: corregir y '
            'eliminar (PB-08) y el análisis de OWASP ZAP (PB-16). De los deseables se hizo la ficha de emergencia (PB-17); '
            'su apertura por un médico (PB-18) espera dos decisiones con la docente.')
fijar_texto(parrafo('Las estimaciones son preliminares'),
            'La columna de estado refleja el cierre del Sprint 6; entre paréntesis, el sprint en que se hizo o al que está '
            'planificado. Todos los ítems de núcleo están en la rama principal con su verificación y sus casos de prueba en '
            'verde. Para el Sprint 7 queda PB-18, el único ítem del backlog sin hacer.')

# 2.11 Trazabilidad
traz = T[12]
for tr in filas(traz)[1:]:
    rf = texto(celdas(tr)[1])
    nuevo_v = {'RF-07': 'CP-08 y CP-16', 'RF-10': 'CP-11, ampliado por CR-15', 'RF-13': 'CP-05 y CP-15'}.get(rf)
    if nuevo_v:
        fijar_celda(celdas(tr)[4], nuevo_v)
clonar_fila(traz, 16, ['N-01 (CR-14)', 'RF-17', 'HU-13', 'PB-20', 'CP-17 y CP-18'])
fijar_texto(parrafo('Permite responder en un momento'),
            'Permite responder en un momento de dónde salió cada requisito y cómo se demuestra que se cumple. En este '
            'sprint la matriz no cambió de forma; cambió de estado: RF-05 (corregir y eliminar) y RF-06 (configurar la '
            'ficha) ya se demuestran con CP-07 y CP-13, y solo RF-14, la apertura de emergencia, espera su prueba (CP-14).')

# 2.12 Cambios
fijar_texto(parrafo('El proyecto modificó su base de requisitos'),
            'Cada cambio a un requisito, una historia, un criterio o un caso de prueba se registra con su motivo y su '
            'impacto. CR-01 a CR-12 son del Sprint 1; CR-13 y CR-14, del Sprint 2; CR-15, del Sprint 3. Desde entonces no '
            'hubo cambios: en el Sprint 6 lo que la especificación no definía se resolvió con decisiones registradas, no '
            'con cambios de requisitos.')
cambios = T[13]
clonar_fila(cambios, 12, ['CR-13', 'Se agregan dos casos de prueba de servicios: CP-15, adivinar la dirección de un documento devuelve 404, y CP-16, el generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos',
                          'RS-13 y RNF-06 se verificaban solo por inspección; al detallar los hitos se vio que ambos se pueden automatizar',
                          'Matriz: RS-13 con CP-15 y RNF-06 con CP-16. Los casos definidos pasan de 14 a 16'])
clonar_fila(cambios, 12, ['CR-14', 'Se agrega el registro de cuenta del paciente: HU-13, RF-17, PB-20, el hito H1b y los casos CP-17 y CP-18. El profesional sigue sin registro',
                          'El Sprint 1 lo dejó fuera y las cuentas eran sembradas; sin él nadie puede probar la aplicación con un usuario propio (DEC-16)',
                          'Matriz: RF-17, HU-13, CP-17 y CP-18. Las historias pasan de 12 a 13, los casos de 16 a 18 y el núcleo de 91 a 96 puntos'])
clonar_fila(cambios, 12, ['CR-15', 'La vista de consulta del profesional se actualiza sola cuando el permiso se revoca o vence: deja de mostrar la cartilla sin que recargue',
                          'Demostración en vivo con varios dispositivos (DEC-18, DEC-19); antes el profesional tenía que recargar',
                          'HU-09 suma el criterio 6 y CP-11 verifica además la vista abierta. Mecanismo en DEC-30'])

# 2.13 Glosario
glos = T[14]
for termino, definicion in [
        ('Incremento', 'Lo que un sprint deja funcionando e integrado en la rama principal, demostrable en la revisión'),
        ('Definición de Hecho', 'Condiciones que un ítem del backlog cumple antes de considerarse terminado (sección 3.3.2)'),
        ('Velocidad', 'Puntos de historia completados en un sprint; se usa para proyectar los siguientes'),
        ('Pull request', 'Solicitud para integrar una rama a la rama principal, revisada por otra persona antes de aceptarla'),
        ('Pipeline', 'Secuencia automática que compila, prueba, levanta y analiza la aplicación en cada cambio'),
        ('Análisis dinámico', 'Prueba de seguridad que observa la aplicación en ejecución, como lo haría un atacante, sin leer el código'),
        ('Cabeceras de seguridad', 'Instrucciones que el servidor manda al navegador para limitar qué puede cargar y ejecutar una página')]:
    clonar_fila(glos, 13, [termino, definicion])

# ---------------------------------------------------------------- 3. Sprint 6 (reemplaza la sección del Sprint 1)

inicio = parrafo('3. Sprint 1')
fin = parrafo('4. Herramientas')
quitar, el = [], inicio
while el is not fin:
    quitar.append(el)
    el = el.getnext()
ancla = inicio.getprevious()
for el in quitar:
    body.remove(el)

s6 = []
titulo3 = H1('3. Sprint 6')
titulo3.find(qn('w:pPr')).insert(0, parse_xml('<w:pageBreakBefore ' + W + '/>'))
s6 += [titulo3, H2('3.1 Objetivo del sprint'),
       P([('Objetivo: ', True), ('llegar a la segunda revisión con el MVP completo: que la paciente pueda corregir o '
                                'eliminar lo que cargó sin borrar el historial de quién lo vio, que pueda preparar su ficha '
                                'de emergencia, y que la seguridad de cada cambio quede medida por OWASP ZAP en el pipeline.', False)]),
       P('Con este sprint el núcleo del backlog queda completo. Lo que falta del proyecto es la apertura de la ficha por un '
         'médico, que depende de decisiones fuera del equipo.')]

s6 += [H2('3.2 Planificación y compromiso'),
       P('La planificación del 26 de octubre empezó por lo que venía arrastrándose: cinco preguntas abiertas desde el '
         'Sprint 3 sobre textos, tope del documento, fechas futuras, cómo se adjunta un papel a un registro guardado y '
         'cómo se amplía un permiso. Corregir y eliminar dependía de varias, así que la Product Owner las cerró antes de '
         'empezar (DEC-37 a DEC-41).'),
       P('La apertura de emergencia (PB-18) quedó fuera: necesita definir cómo un médico identifica a una paciente '
         'inconsciente sin buscarla y cómo se le avisa, y esas dos decisiones (P-01 y P-02) son de la docente. '
         'Comprometimos 15 puntos, por debajo de la velocidad promedio, sabiendo que la etapa de ZAP era trabajo nuevo.'),
       tabla(['ID', 'Ítem', 'Est.', 'Responsable', 'Estado al cierre'],
             [['PB-16', 'Etapa de análisis dinámico con OWASP ZAP', '5', 'Andrés', 'Hecho'],
              ['PB-08', 'Corrección y eliminación de registros', '5', 'Justine', 'Hecho'],
              ['PB-17', 'Ficha de emergencia configurable', '5', 'Justine', 'Hecho'],
              ['PB-18', 'Apertura de ficha de emergencia con motivo y notificación', '8', 'Andrés', 'Pasa al Sprint 7']],
             [900, 3960, 700, 1500, 2300], total=['', 'Total comprometido y completado', '15', '', '3 de 3']),
       vacio()]

s6 += [H2('3.3 Incremento entregado'),
       P('Los tres ítems quedaron integrados en la rama principal, cada uno con su verificación, su revisión de acceso y '
         'su pull request revisado en persona:'),
       tabla(['Hito', 'Qué se puede hacer', 'Ítem', 'PR'],
             [['H8', 'La paciente corrige la categoría, la fecha o el lugar de un registro. Si lo había escrito sin el '
                     'papel, desde ahí lo fotografía y el registro pasa a «con documento». Eliminar pide confirmación, '
                     'quita el registro de la cartilla y de cualquier permiso vigente, y deja la eliminación anotada en '
                     'Actividad sin tocar lo anterior.', 'PB-08', '#30'],
              ['H9', 'La paciente arma su ficha de emergencia marcando, uno por uno, los registros que verá urgencias. '
                     'Mientras marca, un resumen dice exactamente qué se verá y qué no; sin nada marcado, que no se verá '
                     'ningún dato.', 'PB-17', '#31'],
              ['H10', 'Cada cambio pasa por OWASP ZAP contra la aplicación levantada en el pipeline, y el reporte queda '
                      'guardado. La aplicación ahora manda las cabeceras de seguridad que el primer análisis pidió.',
               'PB-16', '#29']],
             [900, 6060, 1300, 1100]),
       vacio(),
       H2('3.3.1 La aplicación'),
       P('Capturas de la aplicación real con una paciente sintética creada para la demostración, Elena Vergara. Antes de '
         'corregir, Elena compartió sus diagnósticos y medicamentos con la Dra. Rivera, que los revisó: por eso su '
         'Actividad ya tiene historia cuando elimina un registro.'),
       tabla_capturas(('01-registro-sin-documento.jpg', 'HU-05 · DEC-40', 'Un registro sin papel',
                       'Elena anotó su alergia sin el documento. «Fotografiar el papel» la lleva a corregirlo.'),
                      ('02-corregir-con-papel.jpg', 'HU-05', 'Corregir y adjuntar',
                       'Se corrigen categoría, fecha y lugar; el título no. Aquí adjunta la nota del centro de salud.')),
       vacio(),
       tabla_capturas(('04-confirmar-eliminar.jpg', 'HU-05', 'Eliminar pide confirmación',
                       'El aviso dice qué pasa con los permisos y que la Actividad no se borra. Solo «Sí, eliminar» borra.'),
                      ('05-actividad-eliminacion.jpg', 'HU-05 · HU-10', 'El historial queda',
                       'La eliminación es la entrada más reciente; la consulta de la Dra. Rivera sigue debajo.')),
       vacio(),
       tabla_capturas(('06-ficha-emergencia.jpg', 'HU-06', 'La ficha, línea por línea',
                       'Hipertensión, Losartán y la alergia: lo único que verá urgencias. Hemograma y vacuna quedan fuera.'),
                      ('03-registro-con-documento.jpg', 'HU-05 · HU-11', 'Con documento',
                       'Después de corregir, la alergia muestra su nota y el médico la verá como documentada.')),
       vacio()]
s6 += imagen_ancha('07-ficha-emergencia-pc.jpg', 5577840,
                   'La ficha en una computadora: el resumen al lado dice lo que se verá «y nada más».')
s6 += [H2('3.3.2 Definición de Hecho'),
       P('No cambió. Este sprint la pusimos a prueba con dos ítems que tocan datos sensibles, y la condición 5 (revisión '
         'de seguridad apta) y la 3 (cada caso con su prueba) se cumplieron antes de abrir cada pull request, no después.'),
       tabla(['#', 'Condición'],
             [['1', 'La verificación del hito, definida en el plan, pasa.'],
              ['2', 'Todos los criterios de aceptación de sus historias pasan.'],
              ['3', 'Cada caso de prueba del ítem tiene su prueba automática, y pasa.'],
              ['4', 'Los textos de la interfaz salen tal cual de la especificación, y todo lo interactivo lleva un identificador de prueba.'],
              ['5', 'Si toca control de acceso, la revisión de seguridad da apto y el responsable de seguridad lo aprueba.'],
              ['6', 'No hay secretos ni datos reales en el repositorio.'],
              ['7', 'Otra persona lo revisó y ya está en la rama principal.'],
              ['8', 'El backlog, el avance y el registro del sprint están actualizados.']],
             [600, 8760]),
       vacio(),
       H2('3.3.3 Decisiones del sprint'),
       P('Ocho decisiones nuevas. Las cinco primeras cierran preguntas que llevaban hasta tres sprints abiertas; las dos '
         'siguientes salieron del trabajo del sprint, y la última ajusta el alcance. Queda una pregunta nueva para la '
         'Product Owner (P-22).'),
       tabla(['ID', 'Decisión', 'Por qué'],
             [['DEC-37', 'Los textos que la aplicación redactó en H1 a H7 quedan como definitivos', 'Funcionan y están probados; revisarlos uno por uno frenaba el sprint (cierra P-07)'],
              ['DEC-38', 'El tope de 10 MB por documento queda definitivo', 'Alcanzó para las fotos y PDF de teléfono probados (cierra P-18)'],
              ['DEC-39', 'La fecha de un registro no puede ser futura', 'La cartilla registra lo que ya pasó, no es una agenda (cierra P-20)'],
              ['DEC-40', '«Fotografiar el papel» adjunta el documento al corregir', 'Sin esto la pantalla del registro sin documento tenía un botón muerto (cierra P-19)'],
              ['DEC-41', 'Para ampliar un permiso se genera un código nuevo', 'Cambiar el alcance de un código vigente cambiaría lo que el médico ve sin un canje nuevo (cierra P-21)'],
              ['DEC-42', 'Cada línea de la ficha de emergencia es un registro de la cartilla', 'Así lo define el modelo; grupo sanguíneo y contacto del diseño no tienen dónde guardarse (abre P-22)'],
              ['DEC-43', 'La etapa de ZAP falla solo por riesgo alto, y la aplicación suma las cabeceras que pidió', 'Los avisos medios incluyen un falso positivo; fallar por ellos detendría todo el pipeline'],
              ['DEC-44', 'La aplicación instalable en el teléfono (PWA) queda fuera del alcance', 'No es un requisito, el MVP es web adaptable y sin HTTPS no se podría demostrar']],
             [1000, 4180, 4180]),
       vacio()]

# 3.4 MVP -------------------------------------------------------------------
s6 += [H2('3.4 El MVP de la segunda revisión'),
       P('En la primera revisión el MVP respondía a la pregunta del cliente en lo cotidiano: la paciente alimenta su '
         'cartilla y decide quién la ve. Esta versión le agrega lo que una persona espera de cualquier registro propio, '
         'poder corregirlo o quitarlo, y lo que más importa cuando no puede hablar: qué verá un médico de urgencias.'),
       H2('3.4.1 Historias que se suman'),
       tabla(['Historia', 'Criterio y regla de negocio', 'Validación', 'Métrica (QA)', 'Riesgo y cómo se cubre'],
             [['HU-05 · Como paciente, quiero corregir o eliminar un registro mío, para que mi cartilla diga lo correcto',
               'Se corrigen categoría, fecha y lugar; el título no. Eliminar pide confirmación y no borra la Actividad',
               'Solo registros propios: uno ajeno responde igual que uno inexistente (404). Fecha futura, rechazada',
               'CP-07: la Actividad suma una entrada y no pierde ninguna; el registro sale de la consulta abierta del médico',
               'Borrar el rastro de quién vio un dato: la bitácora no referencia al registro y la base no permite borrarla'],
              ['HU-06 · Como paciente, quiero elegir qué verá urgencias, para que en una emergencia sepan lo esencial y nada más',
               'Línea por línea, con un resumen de lo único que se verá; sin nada marcado, no se ve ningún dato',
               'Se guardan solo los registros de la paciente; un identificador ajeno se descarta sin avisar',
               'CP-13: una ficha vacía no expone nada y ni siquiera lee la cartilla',
               'Que la ficha muestre de más: lo que verá urgencias sale de la selección, sin documentos ni identificadores']],
             [2200, 2000, 1800, 1560, 1800]),
       vacio(),
       H2('3.4.2 Estado del MVP'),
       tabla(['Decisión', 'Qué', 'Por qué'],
             [['En el MVP', 'Cuenta, cartilla con su procedencia, agregar, corregir y eliminar, compartir por categoría y tiempo, canje, revocación, Actividad y ficha de emergencia configurable', 'Cubre lo que la paciente hace con su cartilla y lo que un médico autorizado puede ver'],
              ['Se agregó en el Sprint 6', 'HU-05 y HU-06, el análisis de seguridad en el pipeline y las cabeceras', 'Eran los dos huecos que la primera revisión dejó a la vista, y la evidencia de seguridad que faltaba'],
              ['Se postergó', 'La apertura de la ficha por un médico (HU-12)', 'Depende de P-01 y P-02, que son decisiones de la docente'],
              ['Se descartó', 'Ampliar un permiso con el mismo código', 'Generar uno nuevo es más claro para la paciente y no cambia lo que el médico ya ve (DEC-41)']],
             [1900, 4060, 3400]),
       vacio()]

# 3.5 Triple restricción -------------------------------------------------
s6 += [H2('3.5 Triple restricción'),
       tabla(['Restricción', 'Situación al cierre del Sprint 6'],
             [['Alcance', ['Núcleo completo: los 17 ítems de núcleo están hechos (96 puntos).',
                           'Deseables: 8 de 16 puntos hechos (PB-17 y PB-19); queda PB-18.',
                           'Riesgo de alcance: si P-01 y P-02 no se deciden, la ficha se entrega configurable pero sin quien la abra.']],
              ['Tiempo', ['Velocidad: 21, 26, 24, 18 y 15 puntos en los sprints 2 a 6 (promedio 20.8).',
                          'Horas del Sprint 6: 74.5, frente a unas 105 estimadas; el estimado contaba con PB-18.',
                          'Rendimiento: 5.1 horas por punto en los sprints 2 a 6 (526.5 horas entre 104 puntos), estable desde el Sprint 5.']],
              ['Recursos', ['Los mismos cinco roles; Andrés llevó la etapa de seguridad y Justine las dos historias.',
                            'Se sumó OWASP ZAP como imagen dentro del pipeline, sin costo; desde este sprint se cobran los gastos varios (₦118).',
                            'Dependencia nueva: la imagen de ZAP y la descarga del entorno Java en cada análisis.']],
              ['Calidad', ['293 pruebas en cada cambio: 260 de servicios y de la capa web, y 33 en el navegador.',
                           '17 de 18 casos de prueba automatizados; falta CP-14, que llega con PB-18.',
                           'OWASP ZAP: 0 hallazgos de riesgo alto en cada pipeline del sprint que llegó a ejecutarlo.']]],
             [1600, 7760]),
       vacio(),
       H2('3.5.1 Indicadores de calidad'),
       P('Los mismos indicadores del sprint anterior, para comparar. La columna del Sprint 5 repite lo que informamos '
         'entonces.'),
       tabla(['Indicador', 'Cómo se mide', 'Sprint 5', 'Sprint 6', 'Lectura'],
             [['LOC / ELOC', 'Líneas agregadas y líneas efectivas de Java', '+370 producto, +1,368 pruebas', '+728 producto, +755 pruebas; 2,404 efectivas de producto', 'Sprint de funcionalidad: una línea de prueba por cada línea nueva'],
              ['Número de defectos', 'Hallazgos de revisión, verificador, ZAP y uso', '2 hallados y 2 corregidos; 5 abiertos de severidad baja', '9 hallados: 5 corregidos el mismo día, 1 falso positivo de ZAP descartado y 3 abiertos (el medio de los estilos en línea, el bajo de COEP y una prueba intermitente)', 'ZAP aportó seis de los nueve'],
              ['Edad de defectos', 'Días entre detección y cierre', 'Los 2 venían del Sprint 4 y se cerraron en el 5; abiertos de 9 a 16 días', 'Corregidos el mismo día; los 5 bajos del Sprint 5 siguen abiertos (16 a 23 días)', 'Hay que darles un sprint'],
              ['Adecuación funcional', 'Ítems con criterios y casos automatizados', '3 de 3; 15 de 18 casos', '3 de 3; 17 de 18 casos', 'Solo falta el caso de la fase que no entró'],
              ['Seguridad', 'Riesgo alto en ZAP, rutas que listan pacientes, datos ajenos en el HTML', 'Sin análisis dinámico', '0 altos; 0 rutas; 0 categorías ajenas', 'Medido en cada cambio'],
              ['Usabilidad', 'Pantallas nuevas revisadas en teléfono y en PC', 'Actividad en teléfono real', '3 de 3 a 375 y 1440 px', 'La acción de la retro se cumplió'],
              ['Confiabilidad', 'Pipelines en verde', '10 de 12', '7 de 10; los 3 en rojo fueron de configuración de ZAP', 'Ninguno por código del producto'],
              ['Mantenibilidad', 'Líneas efectivas por clase', '47 clases, 45 líneas', '50 clases, 48 líneas', 'Crece sin concentrarse'],
              ['Eficiencia', 'Duración del pipeline', '5 min 15 s, sin seguridad', '5 min 19 s, con seguridad', 'ZAP corre en paralelo a Selenium']],
             [1600, 1800, 1650, 2310, 2000]),
       vacio()]

# 3.6 Presupuesto -------------------------------------------------------
s6 += [H2('3.6 Presupuesto'),
       P('El Sprint 6 costó ₦7,903: ₦7,785 de mano de obra (74.5 horas a la tarifa de cada rol) y ₦118 de gastos varios. '
         'Con él, el proyecto lleva ₦66,328 de ₦1,000,000: el 6.6 % del total y el 69.8 % de la fase 1, que cubre el MVP '
         'académico hasta el Sprint 8.'),
       tabla(['Concepto', 'Al cierre del Sprint 5', 'Al cierre del Sprint 6'],
             [['Horas facturadas (sprints 0 a N)', '552.5', '627.0'],
              ['Mano de obra facturada', '₦58,425', '₦66,210 (media de ₦105.6 por hora)'],
              ['Gastos varios', '—', '₦118 (desde este sprint)'],
              ['Costo total facturado', '₦58,425', '₦66,328'],
              ['Costo por punto (sprints 2 a N)', '₦536.5', '₦534.0 de mano de obra (₦55,535 entre 104 puntos)'],
              ['Proyección de la fase 1', 'Unos ₦91,400', 'Unos ₦84,500, con dos sprints más de unos ₦9,100'],
              ['Saldo del presupuesto', '₦941,575', '₦933,672']],
             [3500, 2300, 3560]),
       vacio(),
       tabla(['Rol', 'Horas (sprints 0 a 6)', 'Tarifa', 'Costo'],
             [['Product Owner', '119.5', '₦120', '₦14,340'],
              ['Scrum Master', '112.0', '₦110', '₦12,320'],
              ['Developers', '243.0', '₦100', '₦24,300'],
              ['Developer (QA)', '152.5', '₦100', '₦15,250']],
             [3360, 2200, 1600, 2200], total=['Total de mano de obra', '627.0', '', '₦66,210']),
       vacio(),
       P([('Gastos varios: ', True),
          ('desde este sprint cobramos también lo que el proyecto gasta fuera de las horas, prorrateado a la semana del '
           'sprint: electricidad de equipos y sesiones (₦18), internet de los cinco hogares (₦16), suscripciones y '
           'almacenamiento en la nube (₦12), transporte y alimentación de la sesión conjunta y la revisión (₦62) y desgaste '
           'de los equipos (₦10). En los sprints anteriores no los registramos.', False)]),
       P([('Desvío del sprint: ', True),
          ('estimamos unos ₦11,000 contando con PB-18. Sin ella el sprint quedó en 15 puntos y costó ₦7,903, un 28 % menos. '
           'El ahorro baja la proyección de la fase 1 de ₦91,400 a unos ₦84,500, 11 % por debajo de lo presupuestado, y '
           'deja margen para PB-18 en el Sprint 7.', False)]),
       P([('Costo de lo construido en el sprint: ', True),
          ('a ₦534 por punto, corregir y eliminar, la ficha de emergencia y la etapa de ZAP costaron unos ₦2,670 cada una. '
           'La gestión y la documentación (planificación, revisión, retrospectiva, documento y factura) fueron el 32 % de '
           'la mano de obra del sprint (₦2,475).', False)])]

# 3.7 Evidencias de calidad ------------------------------------------------
casos = [
    ('CP-01', 'Inicio de sesión del paciente con credenciales válidas e inválidas', 'HU-01', 'Selenium', 'Automatizado, pasa'),
    ('CP-02', 'Abrir una cartilla ajena cambiando el identificador devuelve 404', 'HU-01', 'Servicios', 'Automatizado, pasa'),
    ('CP-03', 'Un profesional autenticado sin permiso no consulta ninguna cartilla', 'HU-02', 'Selenium', 'Automatizado, pasa'),
    ('CP-04', 'Carga de un registro con documento de prueba y campos mínimos', 'HU-03', 'Selenium', 'Automatizado, pasa'),
    ('CP-05', 'Un registro sin documento queda marcado y se muestra como autodeclarado', 'HU-03, HU-11', 'Selenium', 'Automatizado, pasa'),
    ('CP-06', 'Cartilla agrupada por categoría y ordenada por fecha', 'HU-04', 'Selenium', 'Automatizado, pasa'),
    ('CP-07', 'Eliminar un registro no borra los eventos de la bitácora', 'HU-05', 'Servicios y Selenium', 'Automatizado, pasa (nuevo)'),
    ('CP-08', 'Creación de permiso con alcance y vigencia', 'HU-07', 'Selenium', 'Automatizado, pasa'),
    ('CP-09', 'Canje del código y vista limitada al alcance autorizado', 'HU-08', 'Selenium', 'Automatizado, pasa'),
    ('CP-10', 'Categoría fuera del permiso se deniega, se explica y queda registrada', 'HU-08', 'Selenium', 'Automatizado, pasa'),
    ('CP-11', 'Permiso revocado deja de funcionar de inmediato y la consulta abierta se vacía sola', 'HU-09', 'Selenium', 'Automatizado, pasa'),
    ('CP-12', 'La bitácora no se puede editar desde la interfaz', 'HU-10', 'Selenium', 'Automatizado, pasa'),
    ('CP-13', 'Una ficha de emergencia vacía no expone ningún dato', 'HU-06', 'Servicios y Selenium', 'Automatizado, pasa (nuevo)'),
    ('CP-14', 'El acceso de emergencia exige motivo y genera notificación', 'HU-12', 'Selenium', 'Pendiente (PB-18, Sprint 7)'),
    ('CP-15', 'Adivinar la dirección de un documento devuelve 404', 'HU-04, HU-11', 'Servicios', 'Automatizado, pasa'),
    ('CP-16', 'El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos', 'HU-07', 'Servicios', 'Automatizado, pasa'),
    ('CP-17', 'Registro de la paciente: cuenta creada, aviso, ingreso y cartilla vacía; los datos inválidos se nombran', 'HU-13', 'Selenium', 'Automatizado, pasa'),
    ('CP-18', 'La clave se guarda con BCrypt, la cédula repetida no se confirma y un profesional no puede registrarse', 'HU-13', 'Servicios', 'Automatizado, pasa'),
]
s6 += [H2('3.7 Evidencias de calidad'),
       P('CP-07 y CP-13 se definieron como pruebas de servicios, y las hicimos además de punta a punta en el navegador. '
         'La de CP-07 recorre lo que haría una paciente: agrega un registro, lo corrige adjuntando el papel, cancela una '
         'vez la eliminación y luego la confirma, y comprueba que la Actividad sumó una entrada sin perder ninguna. Otra '
         'prueba deja a un médico con la consulta abierta mientras la paciente elimina, y verifica que al recargar ya no '
         'lo ve.'),
       tabla(['Caso', 'Qué verifica', 'HU', 'Tipo', 'Estado'], [list(c) for c in casos], [900, 3960, 1200, 1300, 2000]),
       vacio(),
       P('La rama principal corre 293 pruebas en cada cambio (258 al cierre del Sprint 5): 260 de servicios y de la capa '
         'web, y 33 en Chrome. Las pruebas que escribimos este sprint trabajan con registros que crean y borran ellas '
         'mismas, para no depender de lo que dejaron corridas anteriores.')]

rs_estado = [
    ('RS-01', 'Implementado y probado (CP-01): sesión de 30 minutos e intentos fallidos registrados'),
    ('RS-02', 'Implementado y probado (CP-02); corregir, eliminar y la ficha también responden 404 ante lo ajeno'),
    ('RS-03', 'Implementado y probado (CP-03)'),
    ('RS-04', 'Implementado y probado (CP-09)'),
    ('RS-05', 'Implementado y probado (CP-09)'),
    ('RS-06', 'Implementado y probado (CP-08, CP-11)'),
    ('RS-07', 'Implementado y probado (CP-07, CP-12): eliminar anota y no borra'),
    ('RS-08', 'En parte (CP-13): la ficha solo lleva lo que la paciente marcó; su apertura llega con PB-18'),
    ('RS-09', 'Pendiente: apertura de emergencia (PB-18)'),
    ('RS-10', 'Pendiente: depende del despliegue; ZAP pide HSTS cuando haya HTTPS'),
    ('RS-11', 'Implementado y probado: BCrypt (CP-18)'),
    ('RS-12', 'Implementado en todas las rutas, incluidas las nuevas'),
    ('RS-13', 'Implementado y probado (CP-15); el archivo de un registro eliminado se borra del almacén'),
    ('RS-14', 'Cumplido: no existe ninguna ruta de búsqueda'),
    ('RS-15', 'Cumplido: datos sintéticos con marca visible (PB-13)'),
]
rs_tabla = copy.deepcopy(T[23])
for tr, (rid, est) in zip(filas(rs_tabla)[1:], rs_estado):
    assert texto(celdas(tr)[0]) == rid
    fijar_celda(celdas(tr)[3], est)
fijar_anchos(rs_tabla, [850, 3700, 1900, 2910])

s6 += [H2('3.8 Evidencias de seguridad'), H2('3.8.1 Requerimientos de seguridad'),
       P('Este sprint movió tres requerimientos: RS-07 suma la prueba de que eliminar no borra la bitácora, RS-08 queda '
         'en parte con la ficha configurable, y RS-13 cubre ahora el borrado del archivo cuando se elimina un registro.'),
       rs_tabla, vacio(),
       H2('3.8.2 Revisiones de acceso'),
       tabla(['Entrega', 'Resultado', 'Qué se revisó'],
             [['H8, corregir y eliminar', 'Apto', 'Titularidad en las tres rutas nuevas, token CSRF en la eliminación, que el archivo se borre solo si la eliminación se confirma y que la bitácora no tenga cómo borrarse'],
              ['H9, ficha configurable', 'Apto', 'Que un identificador ajeno no entre a la ficha, que la vista para urgencias no lleve documentos ni identificadores y que un profesional no pueda configurarla'],
              ['H10, ZAP y cabeceras', 'Apto', 'Sin secretos en el pipeline ni en los scripts del análisis']],
             [2300, 1300, 5760]),
       vacio(),
       H2('3.8.3 Análisis dinámico con OWASP ZAP'),
       P('ZAP corre en modo baseline: recorre la aplicación levantada en el pipeline y analiza cada respuesta sin atacarla. '
         'El primer análisis no encontró nada de riesgo alto, pero sí cabeceras que faltaban. Las agregamos ese mismo día y '
         'el análisis siguiente lo confirmó:'),
       tabla(['Riesgo', 'Primer análisis', 'Después de las cabeceras', 'Qué queda'],
             [['Alto', '0', '0', '—'],
              ['Medio', '2', '2', 'Un falso positivo (un formulario que solo cierra un diálogo) y los estilos en línea del diseño, que la CSP todavía permite'],
              ['Bajo', '4', '1', 'Falta la cabecera Cross-Origin-Embedder-Policy'],
              ['Informativo', '3', '3', 'Avisos sin riesgo']],
             [1400, 1700, 2100, 4160]),
       vacio()]
s6 += imagen_ancha('08-reporte-zap.jpg', 5577840, 'Resumen del reporte de ZAP del último pipeline del sprint.')
s6 += [P('Los dos avisos medios que quedan no bloquean la entrega, pero el de los estilos en línea es real: para '
         'cerrarlo hay que mover esos estilos a la hoja de estilos y quitar la excepción de la CSP. Queda como acción del '
         'Sprint 7.')]

s6 += [H2('3.9 Evidencias de DevOps'), H2('3.9.1 Modelo de datos'),
       P('El esquema no cambió: siguen las migraciones V1 y V2. La tabla emergencia_item existía desde el esquema inicial '
         'y este sprint empezó a usarse; cuando se elimina un registro, su línea de la ficha y su documento caen con él, '
         'y la bitácora, que no lo referencia, queda intacta.'),
       H2('3.9.2 Repositorio e integración continua'),
       tabla(['Pull request', 'Contenido', 'Tipo'],
             [['#29', 'PB-16: etapa de seguridad con OWASP ZAP y cabeceras de seguridad', 'H10'],
              ['#30', 'PB-08: corregir y eliminar registros', 'H8'],
              ['#31', 'PB-17: ficha de emergencia configurable', 'H9'],
              ['#27, #28 y #32', 'Ajustes a los entregables del Sprint 5, planificación y cierre del Sprint 6', 'Tareas varias']],
             [1600, 5960, 1800]),
       vacio(),
       P('Los tres pull requests de código salieron uno de otro, porque compartían los archivos de registro del sprint, y '
         'se integraron en ese orden.'),
       tabla(['Etapa', 'Qué ejecuta', 'Duración'],
             [['build', 'Compilación del proyecto y de las pruebas con Maven', '29 s'],
              ['test', 'Las 260 pruebas de servicios y de la capa web', '51 s'],
              ['deploy-test', 'Arma el jar, lo levanta con un PostgreSQL desechable y comprueba que responde', '67 s'],
              ['e2e', 'Vuelve a levantar la aplicación y corre las 33 pruebas de Selenium en Chrome', '172 s'],
              ['security', 'Levanta el mismo jar y lo analiza con OWASP ZAP; guarda el reporte HTML y JSON', '122 s, en paralelo a e2e']],
             [1800, 5560, 2000]),
       vacio(),
       P('El pipeline corrió 10 veces en el sprint. Los tres en rojo fueron todos de la etapa nueva mientras la ajustábamos '
         'al runner de GitLab: la imagen de ZAP trae Java 17 y la aplicación pide 21, su Python no aceptaba un parámetro, '
         'la base no estaba donde la buscábamos y el análisis no podía guardar el reporte. Los otros siete terminaron '
         'en verde, entre ellos todos los posteriores.'),
       recuadro('Evidencia del pipeline: el último del sprint, en el proyecto privado gitlab.com/grupo-axon/axon, terminó con '
                'build, test, deploy-test, e2e y security en verde, 293 pruebas sin fallas y el reporte de ZAP sin hallazgos '
                'de riesgo alto, en 5 minutos 19 segundos.'),
       vacio()]

s6 += [H2('3.10 Métricas del sprint'),
       tabla(['Métrica', 'Qué demuestra', 'Valor'],
             [['Requisitos funcionales especificados', 'Cobertura de la definición de requisitos', '17'],
              ['Requisitos no funcionales especificados', 'Atributos de calidad cubiertos según ISO 25010', '10'],
              ['Requerimientos de seguridad definidos', 'Alcance del eje de seguridad', '15'],
              ['Historias con criterios de aceptación', 'Base de la verificación', '13'],
              ['Requisitos con traza hasta un caso de prueba', 'Verificabilidad del conjunto', '17 de 17'],
              ['Casos de prueba definidos', 'Base de la evidencia de calidad', '18'],
              ['Cambios de requisitos registrados y justificados', 'Control de cambios aplicado', '15 (ninguno en este sprint)'],
              ['Ítems del backlog completados', 'Velocidad real del equipo', '3 de 3'],
              ['Puntos de historia completados', 'Base para proyectar los sprints restantes', '15 de 15'],
              ['Casos de prueba automatizados que pasan', 'Cobertura efectiva de calidad', '17 de 18'],
              ['Pruebas automáticas en verde', 'Red de seguridad del código', '293'],
              ['Pipelines en verde', 'Integración continua funcionando', '7 de 10'],
              ['Hallazgos de riesgo alto abiertos en OWASP ZAP', 'Estado de la evidencia de seguridad', '0'],
              ['Decisiones registradas', 'Gestión trazable de lo que no estaba definido', '8 (44 en total)']],
             [4041, 3829, 1490]),
       vacio(),
       tabla(['Sprint', 'Comprometido', 'Completado', 'Nota'],
             [['Sprint 1', '—', '—', 'Reformulación de requisitos y prototipo; sin código'],
              ['Sprint 2', '73 (borrador)', '21', 'Base de la aplicación e ingreso de paciente y profesional'],
              ['Sprint 3', '26', '26', 'Cuenta, cartilla, visor, datos de prueba y carga de registros'],
              ['Sprint 4', '24', '24', 'Permisos, canje, consulta autorizada y solicitud de ampliación'],
              ['Sprint 5', '18', '18', 'Actividad, suite Selenium y pipeline en GitLab'],
              ['Sprint 6', '15', '15', 'Corregir y eliminar, ficha de emergencia y OWASP ZAP']],
             [1400, 1800, 1500, 4660]),
       vacio(),
       P('Desde el Sprint 3 el equipo completa todo lo que compromete. La velocidad baja porque comprometemos menos cuando '
         'el trabajo es nuevo para nosotros (Selenium en el Sprint 5, ZAP en el 6), no porque se quede trabajo sin hacer. '
         'Para el Sprint 7 quedan los 8 puntos de PB-18.')]

s6 += [H2('3.11 Retrospectiva'),
       P('Hicimos la retrospectiva el 30 de octubre de 2026, después de la revisión.'),
       H2('3.11.1 Seguimiento de las acciones anteriores'),
       tabla(['#', 'Acción del Sprint 5', 'Estado al cierre del Sprint 6'],
             [['1', 'Revisar cada pantalla nueva en PC y en teléfono antes de cerrar el hito', 'Hecha: las tres pantallas nuevas se revisaron a 375 y 1440 px'],
              ['2', 'Anotar en cada pull request quién lo revisó', 'En parte: los seis se revisaron en persona, pero el pull request no dice quién'],
              ['3', 'Cerrar P-07 y P-18 a P-21 antes de empezar H8', 'Hecha en la planificación (DEC-37 a DEC-41)'],
              ['4', 'Darle a la suite de Selenium una base propia o limpiar sus datos', 'En parte: las pruebas nuevas limpian lo que crean; las anteriores no'],
              ['5', 'Guardar la evidencia de la revisión y la retrospectiva el mismo día', 'Hecha']],
             [600, 5160, 3600]),
       vacio(),
       H2('3.11.2 Qué hicimos'),
       P('Terminamos el núcleo del backlog. Corregir y eliminar llegó con la regla más delicada resuelta: lo que la paciente '
         'borra desaparece de su cartilla y de la vista del médico, pero no del historial de quién lo vio. Y la seguridad '
         'dejó de ser una promesa para el final: cada cambio pasa por un análisis que cualquiera puede leer.'),
       P('La planificación sirvió: cerrar las cinco preguntas antes de empezar evitó que H8 se detuviera a mitad de camino.'),
       H2('3.11.3 Qué nos costó'),
       P('La etapa de ZAP. Funcionaba en la documentación y no en el runner: tardamos cuatro intentos en entender que el '
         'runner usa contenedores y no ve la base donde creíamos. La lección: probar primero el entorno más chico posible '
         'y después la herramienta.'),
       P('La ficha del diseño mostraba datos que el modelo no tiene, grupo sanguíneo y contacto de emergencia. Lo notamos '
         'al construirla, no al planificarla. Y una vez, en una corrida local con la máquina cargada, una prueba de '
         'Selenium del canje falló por tiempo; repetida, pasó, pero una prueba intermitente es un aviso.'),
       H2('3.11.4 Qué haremos en el Sprint 7'),
       tabla(['#', 'Acción', 'Responsable'],
             [['1', 'Llevar P-01 y P-02 a la docente antes de la planificación, para que PB-18 pueda entrar', 'María'],
              ['2', 'Decidir P-22: si la ficha suma grupo sanguíneo y contacto, y cómo', 'María y Justine'],
              ['3', 'Quitar los estilos en línea y la excepción de la CSP que ZAP marca como riesgo medio', 'Andrés'],
              ['4', 'Darle a la suite de Selenium una base propia, y mirar las esperas de las pruebas de canje', 'Hernán'],
              ['5', 'Cerrar o descartar los defectos bajos que vienen del Sprint 5', 'Tiphany'],
              ['6', 'Anotar en cada pull request quién lo revisó, al aprobarlo', 'Hernán']],
             [600, 6560, 2200]),
       vacio(),
       P('Compromiso propuesto para el Sprint 7: la apertura de emergencia (PB-18, 8 puntos) si se deciden P-01 y P-02, '
         'junto con las acciones de esta retrospectiva.')]

riesgos = copy.deepcopy(T[30])
fijar_fila(filas(riesgos)[4], [None, None, 'Cuentas de prueba sembradas; verificación contra un registro oficial declarada como fase posterior'])
fijar_fila(filas(riesgos)[8], ['El núcleo ya está completo; lo que queda depende de decisiones externas', 'La apertura de emergencia no llega a la entrega final',
                                'Llevar P-01 y P-02 a la docente antes del Sprint 7; si no se deciden, la ficha se entrega configurable'])
for vals in [
        ['La CSP todavía permite estilos en línea', 'ZAP lo marca como riesgo medio', 'Mover los estilos a la hoja de estilos en el Sprint 7'],
        ['Decisiones abiertas (P-01, P-02, P-15, P-22)', 'Retrabajo si se decide distinto', 'Cada una está registrada con lo que hoy hace la aplicación'],
        ['El análisis de ZAP depende de una imagen y una descarga externas', 'Sin evidencia de seguridad si alguna falla', 'El job deja su log como artefacto; el análisis también se puede correr a mano con ZAP de escritorio'],
        ['Pruebas de Selenium que dependen de datos de corridas anteriores', 'Fallos intermitentes', 'Base propia para la suite (acción 4)']]:
    clonar_fila(riesgos, 8, vals)
s6 += [H2('3.12 Riesgos declarados'), riesgos, vacio()]

s6 += [H2('3.13 Ceremonias y evidencias de gestión'),
       tabla(['Ceremonia o artefacto', 'Fecha', 'Evidencia'],
             [['Planificación del sprint', '26/10/2026, 1 h', 'Acta en el registro del sprint y decisiones DEC-37 a DEC-41'],
              ['Revisión del sprint', '30/10/2026, 1 h', 'Acta en el registro del sprint y demostración con la aplicación real'],
              ['Retrospectiva', '30/10/2026, 45 min', 'Acta en el registro del sprint'],
              ['Registro de sesiones de trabajo', '26/10/2026', 'Sesión conjunta registrada en el repositorio, con sus horas'],
              ['Pull requests del sprint', '26 al 30/10/2026', 'Seis (3.9.2), cada uno con quién lo revisó'],
              ['Reporte de seguridad', 'Cada pipeline', 'Reporte de ZAP guardado como artefacto del pipeline (3.8.3)']],
             [3200, 2900, 3260]),
       vacio()]

insertar_despues(ancla, s6)

# ---------------------------------------------------------------- 4. Herramientas

herr = T[31]
for vals in [['Repositorio', 'GitHub', 'Código, ramas, pull requests y revisión; copia pública al cierre de cada sprint'],
             ['Datos', 'Flyway', 'Migraciones versionadas del esquema de PostgreSQL'],
             ['Interfaz', 'Thymeleaf', 'Vistas renderizadas en el servidor, sin framework de frontend'],
             ['Asistencia', 'Claude Code', 'Agente de desarrollo con los procedimientos del repositorio: abrir sesión, cerrar hito, revisar criterios y acceso']]:
    clonar_fila(herr, 7, vals)

# ---------------------------------------------------------------- 5. Rúbrica

rub = T[32]
fijar_fila(filas(rub)[1], [None, None, 'Criterios de aceptación 2.9, historias del MVP 3.4, casos de prueba 3.7, indicadores 3.5.1, trazabilidad 2.11'])
fijar_fila(filas(rub)[2], [None, None, 'Requerimientos 3.8.1, revisiones de acceso 3.8.2, análisis dinámico con OWASP ZAP 3.8.3'])
fijar_fila(filas(rub)[3], [None, None, 'Backlog 2.10, compromiso 3.2, pipeline 3.9.2, métricas 3.10, retrospectiva 3.11, ceremonias 3.13'])
fijar_fila(filas(rub)[4], [None, None, 'Triple restricción 3.5, presupuesto 3.6, trazabilidad 2.11, control de cambios 2.12, decisiones 3.3.3, riesgos 3.12'])

# ---------------------------------------------------------------- 7. Reflexión final

reflexion = [
    'Eliminar parecía la historia más simple del backlog y resultó la que mejor explica el proyecto. Borrar un dato es '
    'fácil; borrarlo sin borrar quién lo vio obliga a que la bitácora no dependa de nada que la paciente pueda quitar. '
    'Esa decisión se tomó en el Sprint 1, en el modelo de datos, y este sprint la cobró.',
    'La ficha de emergencia nos enseñó a leer el diseño con el modelo al lado. La pantalla prometía datos que no '
    'teníamos dónde guardar; en lugar de inventarlos, lo dejamos dicho como una pregunta para la Product Owner.',
    'Con ZAP aprendimos que una herramienta de seguridad no vale por correrla una vez, sino por correrla siempre. El '
    'primer análisis no encontró nada grave, pero sí lo que faltaba, y el segundo comprobó que lo habíamos corregido.',
    'Cerramos el núcleo del producto. Lo que queda depende de decisiones que no son solo técnicas, y eso también es una '
    'forma de saber que el trabajo técnico está hecho.',
]
viejos = [parrafo(x) for x in ('La lección de este sprint', 'También quedó claro que la elicitación', 'El prototipo enseñó algo',
                               'Distinguir un requisito funcional', 'Y documentar un cambio de requisitos')]
for p, t in zip(viejos, reflexion):
    fijar_texto(p, t)
body.remove(viejos[4])

# ---------------------------------------------------------------- Referencias

pg = parrafo('PostgreSQL Global Development Group')
red = copy.deepcopy(pg)
fijar_texto(red, 'Redgate. (s. f.). Flyway documentation. https://documentation.red-gate.com/flyway')
parrafo('Procuraduría de la Administración').addnext(red)
sch = copy.deepcopy(pg)
fijar_texto(sch, 'Schwaber, K., y Sutherland, J. (2020). La Guía de Scrum. https://scrumguides.org/')
red.addnext(sch)
thy = copy.deepcopy(pg)
fijar_texto(thy, 'Thymeleaf. (s. f.). Thymeleaf documentation. https://www.thymeleaf.org/documentation.html')
parrafo('Spring. (s. f.)').addnext(thy)
# GitLab ya está en las referencias del documento base.
zap = copy.deepcopy(pg)
fijar_texto(zap, 'OWASP Foundation. (s. f.). ZAP Baseline Scan. https://www.zaproxy.org/docs/docker/baseline-scan/')
parrafo('OWASP Foundation. (s. f.). OWASP ZAP documentation').addnext(zap)
mdn = copy.deepcopy(pg)
fijar_texto(mdn, 'Mozilla. (s. f.). Content Security Policy (CSP). MDN Web Docs. https://developer.mozilla.org/es/docs/Web/HTTP/CSP')
parrafo('Ministerio de Salud de Panamá').addnext(mdn)
fijar_texto(parrafo('Selenium no prueba lógica interna'),
            'Selenium no prueba lógica interna de forma aislada. Por eso la etapa de pruebas del pipeline incluye también '
            'pruebas de la capa de servicios, según la columna de tipo de la sección 3.7.')

# ---------------------------------------------------------------- imágenes del prototipo que ya no se usan

usadas = {b.get(qn('r:embed')) for b in body.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip')}
for rid, rel in list(d.part.rels.items()):
    if rel.reltype.endswith('/image') and rid not in usadas:
        d.part.rels.pop(rid)

# Maquetación: ni títulos ni encabezados de tabla sueltos al pie de una página, y el encabezado se repite
# cuando una tabla cruza de página.
import re

def mantener_con_siguiente(p):
    ppr = p.find(qn('w:pPr'))
    if ppr is None:
        ppr = parse_xml('<w:pPr ' + W + '/>')
        p.insert(0, ppr)
    if ppr.find(qn('w:keepNext')) is None:
        kn = parse_xml('<w:keepNext ' + W + '/>')
        ps = ppr.find(qn('w:pStyle'))
        (ps.addnext(kn) if ps is not None else ppr.insert(0, kn))


TITULO = re.compile(r'^(\d+(\.\d+)*\s|Anexo A|Nota final$|Referencias$|¿Cómo impacta)')
for p in body.iterchildren(qn('w:p')):
    r = p.find(qn('w:r'))
    if r is not None and r.find('.//' + qn('w:b')) is not None and TITULO.match(texto(p)):
        mantener_con_siguiente(p)
for tbl in body.iterchildren(qn('w:tbl')):
    trs = filas(tbl)
    if len(trs) < 2:
        continue
    enc = trs[0]
    trpr = enc.find(qn('w:trPr'))
    if trpr is not None and trpr.find(qn('w:tblHeader')) is None:
        trpr.insert(0, parse_xml('<w:tblHeader ' + W + '/>'))
    for p in enc.iter(qn('w:p')):
        mantener_con_siguiente(p)

# Identificadores únicos para cada imagen: las nuevas se crearon fuera del cuerpo y pueden repetirse.
WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr'
for i, dp in enumerate(d.element.iter(WP), start=1001):
    dp.set('id', str(i))


d.core_properties.title = 'AXON · Sprint 6'
d.save(OUT)
print('listo:', OUT)
