# -*- coding: utf-8 -*-
"""Genera el documento de entrega del Sprint 4 a partir del docx del Sprint 1, con la estructura del del Sprint 3.

Uso: py generar_sprint4.py <sprint1.docx> <salida.docx> <carpeta de capturas>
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
        p.add_run().add_picture(os.path.join(CAPS, item[0]), width=Emu(1554480))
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


# ---------------------------------------------------------------- 1. Información del equipo

fijar_fila(filas(T[0])[3], [None, 'Sprint 4'])
fijar_fila(filas(T[0])[4], [None, 'Semana del 12 al 16 de octubre de 2026'])
fijar_texto(parrafo('El equipo pasó de seis a cinco'),
            'El equipo trabaja con cinco integrantes desde el Sprint 1 y mantiene los roles de la tabla. En el Sprint 4 '
            'el desarrollo se hizo en sesiones conjuntas, con una sola cuenta del repositorio, y cada pull request se '
            'revisó en persona antes de integrarlo. Cada ítem del backlog conserva su responsable (sección 2.10).')

# ---------------------------------------------------------------- 2. Bases del proyecto

fijar_texto(parrafo('Esta sección reemplaza las bases'),
            'Las bases se reformularon en el Sprint 1, tras la retroalimentación de la revisión del Sprint 0, y se '
            'mantienen. Desde entonces solo cambian mediante un cambio de requisitos registrado: en los sprints 2 y 3 '
            'se registraron tres (CR-13 a CR-15, sección 2.12), y esta versión ya los incorpora. En el Sprint 4 no hubo '
            'cambios nuevos.')
fijar_fila(filas(T[2])[1], ['Registro de cuenta e inicio de sesión del paciente (CR-14)', None])
fijar_fila(filas(T[5])[4], [None, None, 'Instrumento en el Anexo A. Aplicación: _______'])

# 2.6 RF-17
clonar_fila(T[6], 16, ['RF-17', 'Permitir al paciente crear su cuenta con cédula, nombre y clave, sin abrir sesión al crearla',
                       'N-01 (CR-14)', 'HU-13'])
# 2.8 Épicas
fijar_fila(filas(T[8])[1], [None, None, 'HU-01, HU-02, HU-13'])
# 2.9 HU-09 criterio 6 y HU-13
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

# 2.10 Backlog: estado al cierre del Sprint 3
estados = {
    'PB-01': 'Hecho (S2)', 'PB-02': 'Hecho, falta Selenium (S2)', 'PB-03': 'Hecho, falta Selenium (S2)',
    'PB-04': 'Hecho (S2)', 'PB-05': 'Hecho, falta Selenium (S3)', 'PB-06': 'Hecho, falta Selenium (S3)',
    'PB-07': 'Hecho, falta Selenium (S3)', 'PB-08': 'Pendiente', 'PB-09': 'Hecho, falta Selenium (S4)',
    'PB-10': 'Hecho, falta Selenium (S4)', 'PB-11': 'Hecho, falta Selenium (S4)', 'PB-12': 'Planificado (S5)', 'PB-13': 'Hecho (S3)',
    'PB-14': 'En curso: pipeline en S5', 'PB-15': 'Planificado (S5)', 'PB-16': 'Pendiente (fase 2)',
}
backlog = T[10]
for tr in filas(backlog)[1:]:
    pb = texto(celdas(tr)[0])
    if pb in estados:
        fijar_celda(celdas(tr)[5], estados[pb])
clonar_fila(backlog, 16, ['PB-20', 'Registro de cuenta del paciente (CR-14)', 'HU-13, RF-17', '5', 'Equipo',
                          'Hecho, falta Selenium (S3)'], antes_de=len(filas(backlog)) - 1)
fijar_celda(celdas(filas(backlog)[-1])[3], '96')
fijar_anchos(backlog, [850, 3350, 1250, 600, 1410, 1900])
fijar_texto(parrafo('El backlog suma 107 puntos'),
            'El backlog suma 112 puntos, de los cuales 96 son núcleo: el cambio CR-14 agregó PB-20, el registro de cuenta '
            'del paciente, con 5 puntos provisionales. El trabajo de interfaz se repartió entre cuatro integrantes en lugar '
            'de concentrarse en el Scrum Master, que tiene dedicación parcial por su rol de facilitación. La vista '
            'profesional y la de permisos se asignaron al responsable de seguridad porque son la cara visible de la lógica '
            'de canje, alcance y bitácora que él construye.')
fijar_texto(parrafo('Las estimaciones son preliminares'),
            'La columna de estado refleja el cierre del Sprint 4; entre paréntesis, el sprint en que se hizo o al que está '
            'planificado. «Hecho, falta Selenium» significa que el ítem está integrado en la rama principal y verificado '
            'con sus pruebas de servicios, y que su caso de Selenium se automatiza junto con los demás en el hito H6, '
            'cuando exista la suite (DEC-20). Las estimaciones siguen siendo preliminares hasta que se registre la sesión '
            'de Planning Poker (_______). De los deseables, PB-19, la solicitud de ampliación, se hizo en el Sprint 4.')

# 2.11 Trazabilidad
traz = T[12]
for tr in filas(traz)[1:]:
    rf = texto(celdas(tr)[1])
    nuevo_v = {'RF-07': 'CP-08 y CP-16', 'RF-10': 'CP-11, ampliado por CR-15', 'RF-13': 'CP-05 y CP-15'}.get(rf)
    if nuevo_v:
        fijar_celda(celdas(tr)[4], nuevo_v)
clonar_fila(traz, 16, ['N-01 (CR-14)', 'RF-17', 'HU-13', 'PB-20', 'CP-17 y CP-18'])
fijar_texto(parrafo('Permite responder en un momento'),
            'Permite responder en un momento de dónde salió cada requisito y cómo se demuestra que se cumple. Desde el '
            'Sprint 1 se agregó la fila de RF-17 (CR-14), y la verificación de RF-07 y RF-13 suma los casos CP-16 y CP-15 '
            '(CR-13).')

# 2.12 Cambios
fijar_texto(parrafo('El proyecto modificó su base de requisitos'),
            'Cada cambio a un requisito, una historia, un criterio o un caso de prueba se registra con su motivo y su '
            'impacto, para que sea trazable y evaluable y no parezca una reescritura sin motivo. CR-01 a CR-12 son del '
            'Sprint 1; CR-13 y CR-14, del Sprint 2; CR-15, del Sprint 3, y quedó cumplido en el Sprint 4. En el Sprint 4 no '
            'se registraron cambios nuevos.')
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
        ('Pull request', 'Solicitud para integrar una rama a la rama principal, revisada por otra persona antes de aceptarla')]:
    clonar_fila(glos, 13, [termino, definicion])

# ---------------------------------------------------------------- 3. Sprint 4 (reemplaza la sección del Sprint 1)

inicio = parrafo('3. Sprint 1')
fin = parrafo('4. Herramientas')
quitar, el = [], inicio
while el is not fin:
    quitar.append(el)
    el = el.getnext()
ancla = inicio.getprevious()
for el in quitar:
    body.remove(el)

s4 = []
s4 += [H1('3. Sprint 4'), H2('3.1 Objetivo del sprint'),
       P([('Objetivo: ', True), ('la demostración del canje. La paciente comparte un código con el alcance y la vigencia que '
                                'elige, el profesional lo canjea y ve solo eso, y cuando ella lo revoca deja de verlo de '
                                'inmediato.', False)]),
       P('Es la historia central del producto: tener cuenta profesional no da acceso a nada si la paciente no lo abre. '
         'Por eso hicimos juntos la creación de permisos y el canje (DEC-23): un código que nadie puede canjear no se '
         'puede mostrar.')]

s4 += [H2('3.2 Planificación y compromiso'),
       P('El Sprint 3 dejó a la paciente con su cuenta, su cartilla y la carga de registros (26 puntos). En la planificación '
         'del 12 de octubre nos comprometimos con cuatro ítems y 24 puntos, cerca de la velocidad de los dos sprints '
         'anteriores. Si había que recortar, salía primero PB-19, que es deseable.'),
       tabla(['ID', 'Ítem', 'Est.', 'Responsable', 'Estado al cierre'],
             [['PB-09', 'Creación de permiso granular y temporal', '8', 'Justine', 'Hecho, falta Selenium'],
              ['PB-11', 'Estados de permiso y revocación', '5', 'Hernán', 'Hecho, falta Selenium'],
              ['PB-10', 'Canje y vista profesional autorizada', '8', 'Hernán', 'Hecho, falta Selenium'],
              ['PB-19', 'Solicitud de ampliación de alcance (deseable)', '3', '_______', 'Hecho, falta Selenium']],
             [900, 3960, 700, 1500, 2300], total=['', 'Total comprometido y completado', '24', '', '4 de 4']),
       vacio(),
       P('Antes de empezar el canje decidimos cómo se entera la consulta abierta de que el permiso se cortó (P-16), como '
         'acordamos en la retrospectiva anterior: pregunta su estado cada 5 segundos (DEC-30).')]

s4 += [H2('3.3 Incremento entregado'),
       P('Los cuatro ítems quedaron integrados en la rama principal, por dos pull requests, con su verificación en verde. '
         'Lo que cada uno puede hacer ahora:'),
       tabla(['Hito', 'Qué se puede hacer', 'Ítems', 'PR'],
             [['H3', 'La paciente marca qué categorías comparte, por cuánto tiempo (15 minutos, 2 horas o 24 horas) y para '
                     'qué, y ve lo que queda fuera. Recibe un código de seis caracteres sin letras ni números que se '
                     'confundan. En Permisos ve cada código activo, vencido o revocado, y lo revoca con un toque.', 'PB-09, PB-11', '#16'],
              ['H4', 'El profesional canjea el código sin distinguir mayúsculas ni escribir el guion. Ve solo las categorías '
                     'autorizadas, con el aviso de que no es un expediente completo y el tiempo que le queda, y abre sus '
                     'documentos. Si el permiso se revoca o vence, la consulta se vacía sola.', 'PB-10', '#17'],
              ['H4', 'Si el profesional pide una categoría que no está en el permiso, se le niega, se le explica y queda '
                     'anotado. Desde ahí puede pedirle a la paciente que la agregue.', 'PB-19', '#17']],
             [900, 6060, 1300, 1100]),
       vacio(),
       P('El servidor filtra por alcance antes de armar la vista: lo comprobamos contra PostgreSQL leyendo el HTML de '
         'una consulta, no solo la pantalla. Crear, canjear, consultar, abrir un documento, revocar, cada denegación y cada '
         'solicitud ya se escriben en la bitácora; la vista de Actividad llega en el Sprint 5.'),
       H2('3.3.1 La aplicación en el teléfono'),
       P('Capturas de la aplicación real en tamaño de teléfono, con los datos sintéticos del proyecto: Ana Cedeño comparte '
         'y la Dra. Rivera canjea.'),
       tabla_capturas(('02-compartir-marcado.jpg', 'HU-07', 'Qué le vas a mostrar',
                       'Ninguna categoría viene marcada. El resumen dice qué queda fuera y que el médico no sabe que existe.'),
                      ('03-codigo.jpg', 'HU-07', 'Dicta este código',
                       'Seis caracteres sin I, O, 0, 1, 5 ni 8, con lo que podrá ver y el tiempo que le queda.')),
       vacio(),
       tabla_capturas(('05-canje.jpg', 'HU-08', 'Canjear el código',
                       'Se acepta en minúsculas y sin guion. No hay buscador ni lista de pacientes.'),
                      ('06-consulta.jpg', 'HU-08', 'Consulta autorizada',
                       'Solo lo autorizado, el tiempo restante y el aviso de que no es un expediente clínico completo.')),
       vacio(),
       tabla_capturas(('08-consulta-documento.jpg', 'HU-08, HU-11', 'Documento autorizado',
                       'El documento se abre dentro de la consulta; el servidor vuelve a revisar el permiso antes de servirlo.'),
                      ('10-solicitud-enviada.jpg', 'HU-08, RF-15', 'Fuera del permiso',
                       'Lo no autorizado se niega y se explica. La solicitud de agregarlo queda anotada para la paciente.')),
       vacio(),
       tabla_capturas(('12-revocado.jpg', 'HU-09', 'Revocar',
                       'Un toque corta el código. Lo que el médico ya vio sigue anotado: revocar no borra el historial.'),
                      ('13-consulta-cortada.jpg', 'HU-09', 'La consulta se vacía',
                       'Sin recargar, en menos de seis segundos la consulta abierta deja de mostrar la cartilla (CR-15).')),
       vacio(),
       H2('3.3.2 Definición de Hecho'),
       P('No cambió. Un ítem cuenta como hecho cuando cumple todas estas condiciones; las revisamos al cerrar cada hito, '
         'con una revisión automática contra los criterios de aceptación y otra contra la regla de acceso.'),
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
       P('La condición 3 mantiene su excepción: los casos de Selenium se automatizan juntos en el hito H6, y mientras tanto '
         'un ítem integrado y verificado con sus pruebas de servicios se marca «hecho, falta Selenium» (DEC-20). Los cuatro '
         'ítems del sprint están así.'),
       H2('3.3.3 Decisiones del sprint'),
       P('Registramos siete decisiones, cada una con lo que descartamos:'),
       tabla(['ID', 'Decisión', 'Por qué'],
             [['DEC-28', 'La hora sale de un reloj inyectable', 'Probar el vencimiento sin esperar 15 minutos y sin una tarea que toque la base'],
              ['DEC-29', 'Textos y comportamiento de compartir, el código y los permisos', 'Ninguna categoría marcada por defecto y revocar sin confirmación, porque el corte es lo urgente'],
              ['DEC-30', 'La consulta pregunta su estado cada 5 segundos', 'Que se vacíe sola al revocar sin una conexión abierta por consulta (resuelve P-16)'],
              ['DEC-31', 'Canjear un código vencido, revocado o ajeno se anota como denegación', 'La paciente debe enterarse de que alguien probó un código suyo (resuelve P-10)'],
              ['DEC-32', 'Tope de 10 canjes fallidos en 15 minutos por profesional', 'El código tiene unos 29 bits: sin tope se puede adivinar probando'],
              ['DEC-33', 'PB-19 deja solo la solicitud de ampliación', 'Ampliar el permiso con el mismo código no tiene pantalla ni textos definidos'],
              ['DEC-34', 'Textos de las pantallas de canje y consulta, y documento por una ruta propia del profesional', 'No mezclar las dos cadenas de seguridad ni inventar una edad que el modelo no tiene']],
             [1000, 4180, 4180]),
       vacio(),
       P('Queda una pendiente nueva, P-21: desde dónde amplía la paciente un permiso con el mismo código.')]

casos = [
    ('CP-01', 'Inicio de sesión del paciente con credenciales válidas e inválidas', 'HU-01', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-02', 'Abrir una cartilla ajena cambiando el identificador devuelve 404', 'HU-01', 'Servicios', 'Automatizado, pasa'),
    ('CP-03', 'Un profesional autenticado sin permiso no consulta ninguna cartilla', 'HU-02', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-04', 'Carga de un registro con documento de prueba y campos mínimos', 'HU-03', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-05', 'Un registro sin documento queda marcado y se muestra como autodeclarado', 'HU-03, HU-11', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-06', 'Cartilla agrupada por categoría y ordenada por fecha', 'HU-04', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-07', 'Eliminar un registro no borra los eventos de la bitácora', 'HU-05', 'Servicios', 'Pendiente (H8)'),
    ('CP-08', 'Creación de permiso con alcance y vigencia', 'HU-07', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-09', 'Canje del código y vista limitada al alcance autorizado', 'HU-08', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-10', 'Categoría fuera del permiso se deniega, se explica y queda registrada', 'HU-08', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-11', 'Permiso revocado deja de funcionar de inmediato y la consulta abierta se vacía sola', 'HU-09', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-12', 'La bitácora no se puede editar desde la interfaz', 'HU-10', 'Selenium', 'Pendiente (H5)'),
    ('CP-13', 'Una ficha de emergencia vacía no expone ningún dato', 'HU-06', 'Servicios', 'Pendiente (H9)'),
    ('CP-14', 'El acceso de emergencia exige motivo y genera notificación', 'HU-12', 'Selenium', 'Pendiente (H9)'),
    ('CP-15', 'Adivinar la dirección de un documento devuelve 404', 'HU-04, HU-11', 'Servicios', 'Automatizado, pasa'),
    ('CP-16', 'El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos', 'HU-07', 'Servicios', 'Automatizado, pasa'),
    ('CP-17', 'Registro de la paciente: cuenta creada, aviso, ingreso y cartilla vacía; los datos inválidos se nombran', 'HU-13', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-18', 'La clave se guarda con BCrypt, la cédula repetida no se confirma y un profesional no puede registrarse', 'HU-13', 'Servicios', 'Automatizado, pasa'),
]
s4 += [H2('3.4 Evidencias de calidad'),
       P('La estrategia no cambia: Selenium para los recorridos de usuario y pruebas de servicios para lo que no se ve '
         'desde el navegador. En este sprint se automatizó CP-16.'),
       tabla(['Caso', 'Qué verifica', 'HU', 'Tipo', 'Estado'], [list(c) for c in casos], [760, 4300, 1200, 1100, 2000]),
       vacio(),
       P('La rama principal tiene 216 pruebas automáticas en verde (130 al cierre del Sprint 3). Las nuevas cubren hoy, '
         'desde la capa web y de servicios, los criterios de CP-08 a CP-11: el alcance, los estados del permiso, el canje '
         'con cada código que no sirve, la denegación y el estado que consulta la vista abierta.'),
       P('Probamos además a mano, contra PostgreSQL, que el HTML de un permiso de Medicamentos no trae nada de '
         'Laboratorios, y que revocar vació la consulta abierta en el navegador en menos de 6 segundos.')]

rs_estado = [
    ('RS-01', 'Implementado: sesión de 30 minutos e intentos fallidos registrados'),
    ('RS-02', 'Implementado y probado (CP-02)'),
    ('RS-03', 'Implementado: sin un código canjeado, el profesional no ve ninguna cartilla'),
    ('RS-04', 'Implementado: permiso, vigencia y alcance se validan en el servidor en cada carga'),
    ('RS-05', 'Implementado: lo no autorizado no viaja en el HTML'),
    ('RS-06', 'Implementado: vence solo y se revoca con efecto inmediato'),
    ('RS-07', 'La base rechaza cambiar la bitácora; la vista llega en H5'),
    ('RS-08', 'Pendiente (H9)'),
    ('RS-09', 'Pendiente (H9)'),
    ('RS-10', 'Pendiente: depende del despliegue (H10)'),
    ('RS-11', 'Implementado y probado: BCrypt (CP-18)'),
    ('RS-12', 'Implementado en todas las rutas existentes'),
    ('RS-13', 'Implementado y probado (CP-15); el profesional abre documentos por una ruta propia'),
    ('RS-14', 'Cumplido: no existe ninguna ruta de búsqueda'),
    ('RS-15', 'Cumplido: datos sintéticos con marca visible (PB-13)'),
]
rs_tabla = copy.deepcopy(T[23])
for tr, (rid, est) in zip(filas(rs_tabla)[1:], rs_estado):
    assert texto(celdas(tr)[0]) == rid
    fijar_celda(celdas(tr)[3], est)
fijar_anchos(rs_tabla, [850, 3700, 1900, 2910])

s4 += [H2('3.5 Evidencias de seguridad'), H2('3.5.1 Requerimientos de seguridad'),
       P('Este sprint construyó el corazón de la regla de acceso, así que es el que más mueve esta tabla. La columna de '
         'estado dice qué está construido al cierre del Sprint 4.'),
       rs_tabla, vacio(),
       P('Ningún sistema puede garantizar ser invulnerable. Lo que buscamos es reducir la exposición, acotar el alcance de '
         'cada acceso y que el uso de los datos se pueda verificar.'),
       H2('3.5.2 Verificaciones realizadas y previstas'),
       P('Los dos hitos pasaron por la revisión de seguridad del cambio antes de integrarse. Lo que bloqueaba se corrigió '
         'antes del commit; lo demás quedó como deuda registrada.'),
       tabla(['Entrega', 'Resultado', 'Hallazgos y qué se hizo'],
             [['H3, permisos', 'Apto', 'Revocar no bloqueaba la fila: un canje al mismo tiempo podía dejar la revocación sin el '
                                        'profesional. Corregido. Quedó como deuda probar contra PostgreSQL la consulta que revoca, y la '
                                        'advertencia de limitar los canjes, que se resolvió en H4'],
              ['H4, canje y consulta', 'Apto', 'Cuatro corregidos antes del commit: el documento negado no iba a la bitácora, el tope '
                                               'de canjes no bloqueaba por profesional, la solicitud se podía repetir y el intento '
                                               'fallido quedaba fuera de la transacción. El resto quedó como deuda registrada']],
             [2500, 1200, 5660]),
       vacio(),
       recuadro('OWASP ZAP todavía no se ejecuta: entra con PB-16, en modo baseline scan contra el ambiente desplegado. '
                'Con el canje construido ya existen los casos que más nos interesa que revise: un código vencido o revocado, '
                'categorías fuera del alcance y documentos pedidos por otra ruta.'),
       vacio()]

s4 += [H2('3.6 Evidencias de DevOps'), H2('3.6.1 Modelo de datos'),
       P('El esquema no cambió: siguen las migraciones V1 y V2 de Flyway. Los permisos usan la tabla que ya estaba en el '
         'esquema inicial, con el alcance como lista de categorías.'),
       tabla(['Entidad', 'Contenido'],
             [['paciente', 'Titular de la cartilla: cédula única, nombre y clave guardada con BCrypt'],
              ['profesional', 'Cuenta del profesional, con su número de idoneidad y su institución'],
              ['registro', 'Categoría, título, fecha del documento e institución de origen. La procedencia se deriva de que exista un documento'],
              ['documento', 'Nombre original, tipo y tamaño del archivo, y el identificador aleatorio con el que se guarda fuera de lo público'],
              ['permiso', 'Código, alcance autorizado, vigencia, propósito, estado y profesional que lo canjeó. Vencido se calcula, no se escribe'],
              ['emergencia_item', 'Registros que el paciente designa para su ficha de emergencia'],
              ['bitacora', 'Eventos de solo inserción: permisos creados y revocados, canjes, consultas, denegaciones y solicitudes'],
              ['intento_fallido', 'Intentos de ingreso y de canje fallidos, de solo inserción (RS-01, DEC-32)']],
             [2200, 7160]),
       vacio(),
       recuadro('Evidencia de base de datos: _______ (captura de las tablas permiso y bitacora en PostgreSQL)'),
       vacio(),
       H2('3.6.2 Repositorio e integración continua'),
       P('El flujo no cambió: cada ítem va en su rama, entra a la rama principal por pull request con un merge commit, y '
         'al cierre del sprint se publica una copia pública sin historial ni archivos internos.'),
       tabla(['Pull request', 'Ítems', 'Hito'],
             [['#16', 'PB-09 y PB-11, compartir, el código y la lista de permisos con revocación', 'H3'],
              ['#17', 'PB-10 y PB-19, canje, consulta autorizada y solicitud de ampliación', 'H4']],
             [1600, 5960, 1800]),
       vacio(),
       tabla(['Etapa', 'Qué ejecuta'],
             [['build', 'Compilación del proyecto Java con Maven'],
              ['test', 'Pruebas de servicios y de las reglas de autorización'],
              ['deploy-test', 'Arranque del ambiente de pruebas configurado'],
              ['e2e', 'Ejecución de la suite de Selenium sobre el ambiente levantado'],
              ['security', 'Ejecución de OWASP ZAP y conservación del reporte como artefacto']],
             [2200, 7160]),
       vacio(),
       P('El pipeline sigue sin correr: se construye en el hito H6, en el Sprint 5, y falta decidir cómo se conecta GitHub '
         'con GitLab CI (P-11). Mientras tanto cada hito se verifica en local con la suite completa antes de integrarse.')]

s4 += [H2('3.7 Métricas del sprint'),
       tabla(['Métrica', 'Qué demuestra', 'Valor'],
             [['Requisitos funcionales especificados', 'Cobertura de la definición de requisitos', '17'],
              ['Requisitos no funcionales especificados', 'Atributos de calidad cubiertos según ISO 25010', '10'],
              ['Requerimientos de seguridad definidos', 'Alcance del eje de seguridad', '15'],
              ['Historias con criterios de aceptación', 'Base de la verificación', '13'],
              ['Requisitos con traza hasta un caso de prueba', 'Verificabilidad del conjunto', '17 de 17'],
              ['Casos de prueba definidos', 'Base de la evidencia de calidad', '18'],
              ['Cambios de requisitos registrados y justificados', 'Control de cambios aplicado', '15 (ninguno en este sprint)'],
              ['Ítems del backlog completados', 'Velocidad real del equipo', '4 de 4'],
              ['Puntos de historia completados', 'Base para proyectar los sprints restantes', '24 de 24'],
              ['Casos de prueba automatizados que pasan', 'Cobertura efectiva de calidad', '4 de 18'],
              ['Pruebas automáticas en verde', 'Red de seguridad del código', '216'],
              ['Hallazgos de riesgo alto abiertos en OWASP ZAP', 'Estado de la evidencia de seguridad', 'Sin medir (H10)'],
              ['Hallazgos de la revisión de seguridad corregidos antes de integrar', 'Seguridad en el desarrollo', '5'],
              ['Decisiones registradas', 'Gestión trazable de lo que no estaba definido', '7 (34 en total)']],
             [4041, 3829, 1490]),
       vacio(),
       tabla(['Sprint', 'Comprometido', 'Completado', 'Nota'],
             [['Sprint 1', '—', '—', 'Reformulación de requisitos y prototipo; sin código'],
              ['Sprint 2', '73 (borrador)', '21', 'Base de la aplicación e ingreso de paciente y profesional'],
              ['Sprint 3', '26', '26', 'Cuenta, cartilla, visor, datos de prueba y carga de registros'],
              ['Sprint 4', '24', '24', 'Permisos, canje, consulta autorizada y solicitud de ampliación']],
             [1400, 1800, 1500, 4660]),
       vacio(),
       P('La velocidad se mantiene: 21, 26 y 24 puntos, un promedio de 23.7. Quedan 28 puntos de núcleo (la bitácora, el '
         'pipeline, Selenium, corregir y eliminar, y OWASP ZAP), algo más de un sprint, y 13 deseables. Para el Sprint 5 '
         'proponemos 18 puntos (H5 y H6), porque montar Selenium y el pipeline tiene más incertidumbre que el código de '
         'pantallas.'),
       P('Las métricas de producto previstas en el Sprint 1 ya se pueden medir porque el canje existe y escribe en la '
         'bitácora: tiempo desde el canje hasta ver el resumen y consultas denegadas por alcance. Las sacaremos de la '
         'bitácora cuando su vista esté construida, en el Sprint 5.')]

s4 += [H2('3.8 Retrospectiva'),
       P('Hicimos la retrospectiva el 16 de octubre de 2026, después de la revisión.'),
       H2('3.8.1 Seguimiento de las acciones anteriores'),
       tabla(['#', 'Acción del Sprint 3', 'Estado al cierre del Sprint 4'],
             [['1', 'Dejar constancia en cada pull request de quién lo revisó en persona', 'En parte: los PR tienen la sección, pero el nombre quedó sin llenar'],
              ['2', 'Decidir P-16 antes de construir el canje', 'Hecha (DEC-30)'],
              ['3', 'Cerrar con el Product Owner P-07, P-18, P-19 y P-20', 'Abierta: las cuatro siguen pendientes'],
              ['4', 'Registrar planificación, revisión y retrospectiva con fecha y evidencia', 'En parte: las tres tienen fecha; falta la evidencia'],
              ['5', 'Empezar el montaje de la suite de Selenium', 'Abierta: pasa al Sprint 5 como compromiso'],
              ['6', 'Probar en un teléfono real cada hito que tenga pantalla', '_______']],
             [600, 5160, 3600]),
       vacio(),
       H2('3.8.2 Qué hicimos'),
       P('Cumplimos el objetivo completo. La demostración del canje funciona de punta a punta, incluida la consulta que se '
         'vacía sola al revocar, que era el cambio CR-15. Es la primera vez que la regla de acceso se puede ver funcionando y '
         'no solo leer.'),
       P('Decidimos P-16 antes de empezar el canje, como acordamos, y dejamos por escrito las decisiones del hito antes de '
         'escribir código. La revisión de seguridad encontró cinco problemas que las pruebas no veían y los corregimos antes '
         'de integrar.'),
       H2('3.8.3 Qué nos costó'),
       P('Selenium sigue sin empezar. Ya son diez los casos que esperan la suite (CP-01, 03, 04, 05, 06, 08, 09, 10, 11 y '
         '17), y es la segunda vez que la acción queda abierta.'),
       P('Las decisiones que esperan al Product Owner no avanzaron y se sumó una (P-21). La revisión en persona se hizo, '
         'pero no quedó anotada en los pull requests. Y no probamos en un teléfono real: al tomar las capturas del cierre '
         'vimos que en la pantalla de fuera del permiso el botón «Pedir que agregue…» se sale de su recuadro a 375 px.'),
       H2('3.8.4 Qué haremos en el Sprint 5'),
       tabla(['#', 'Acción', 'Responsable'],
             [['1', 'Anotar en el pull request quién lo revisó, antes del merge', 'Hernán'],
              ['2', 'Empezar la suite de Selenium el primer día, con CP-08 a CP-11', 'Andrés'],
              ['3', 'Cerrar con el Product Owner P-07, P-18, P-19, P-20 y P-21', 'María y Tiphany'],
              ['4', 'Arreglar el botón «Pedir que agregue…» en teléfono', 'Hernán'],
              ['5', 'Probar en un teléfono real cada hito que tenga pantalla', '_______'],
              ['6', 'Guardar la evidencia de la revisión y la retrospectiva el mismo día', 'María']],
             [600, 6560, 2200]),
       vacio(),
       P('Compromiso propuesto para el Sprint 5: la bitácora visible para la paciente (PB-12) y el pipeline con la suite de '
         'Selenium (PB-14 y PB-15), 18 puntos, a confirmar en la planificación.')]

riesgos = copy.deepcopy(T[30])
fijar_fila(filas(riesgos)[4], [None, None, 'Cuentas de prueba sembradas; verificación contra un registro oficial declarada como fase posterior'])
fijar_fila(filas(riesgos)[8], ['Con unos 24 puntos por sprint, el núcleo pendiente (28 puntos) toma algo más de un sprint', 'Lo deseable puede quedar fuera',
                                'Orden de recorte declarado en 2.10 y recalibración en cada planificación'])
for vals in [
        ['Diez casos de Selenium se concentran en un solo hito (H6)', 'La evidencia de calidad llega tarde', 'Suite como primer compromiso del Sprint 5, empezando por el canje'],
        ['Decisiones provisionales sin cerrar (P-07, P-15, P-18 a P-21)', 'Retrabajo si se decide distinto', 'Cada una está aplicada y registrada; se revisan en la planificación del Sprint 5'],
        ['Adivinar un código probando', 'Acceso sin que la paciente lo abra', 'Tope de 10 canjes fallidos en 15 minutos por profesional (DEC-32)'],
        ['El pipeline evaluado (GitLab CI) no está conectado al repositorio en GitHub', 'Falta la evidencia del pipeline', 'Decidir P-11 al empezar el hito H6']]:
    clonar_fila(riesgos, 8, vals)
s4 += [H2('3.9 Riesgos declarados'), riesgos, vacio()]

s4 += [H2('3.10 Ceremonias y evidencias de gestión'),
       P('Cada ceremonia con su fecha y su evidencia. Lo que el repositorio no muestra queda marcado para completarlo.'),
       tabla(['Ceremonia o artefacto', 'Fecha', 'Evidencia'],
             [['Planificación del sprint', '12/10/2026, 1 h 30 min', '_______'],
              ['Revisión del sprint', '16/10/2026', '_______'],
              ['Retrospectiva', '16/10/2026', '_______'],
              ['Tablero del sprint', '—', '_______'],
              ['Registro de sesiones de trabajo', '12/10 al 14/10/2026', 'Dos sesiones registradas en el repositorio, una por hito'],
              ['Pull requests del sprint', '—', 'Dos, uno por hito (3.6.2)']],
             [3200, 2900, 3260]),
       vacio()]

insertar_despues(ancla, s4)

# ---------------------------------------------------------------- 4. Herramientas

herr = T[31]
for vals in [['Repositorio', 'GitHub', 'Código, ramas, pull requests y revisión; copia pública al cierre de cada sprint'],
             ['Datos', 'Flyway', 'Migraciones versionadas del esquema de PostgreSQL'],
             ['Interfaz', 'Thymeleaf', 'Vistas renderizadas en el servidor, sin framework de frontend'],
             ['Asistencia', 'Claude Code', 'Agente de desarrollo con los procedimientos del repositorio: abrir sesión, cerrar hito, revisar criterios y acceso']]:
    clonar_fila(herr, 7, vals)

# ---------------------------------------------------------------- 5. Rúbrica

rub = T[32]
fijar_fila(filas(rub)[3], [None, None, 'Backlog 2.10, compromiso 3.2, pipeline 3.6.2, métricas 3.7, retrospectiva 3.8, ceremonias 3.10'])
fijar_fila(filas(rub)[4], [None, None, 'Requisitos 2.6, trazabilidad 2.11, control de cambios 2.12, decisiones 3.3.3, riesgos 3.9'])

# ---------------------------------------------------------------- 7. Reflexión final

reflexion = [
    'Lo más valioso de este sprint fue ver la regla de acceso funcionando delante de nosotros. Durante tres sprints '
    'la escribimos en documentos; ahora una doctora con cuenta no ve nada hasta que la paciente le dicta un código, y '
    'deja de verlo cuando ella lo corta. Explicarlo convence menos que mostrarlo.',
    'Aprendimos que «ocultar» y «no enviar» son cosas distintas. Una pantalla puede no mostrar una categoría y aun así '
    'tenerla en el HTML. Por eso comprobamos el filtrado leyendo lo que el servidor manda, y no mirando la pantalla.',
    'Decidir antes de construir nos ahorró trabajo. Las cinco decisiones del canje (el aviso del corte, las denegaciones, '
    'el tope de intentos y el alcance de la ampliación) se tomaron con sus alternativas a la vista. El código siguió esas '
    'decisiones.',
    'Lo que no hicimos también enseña. Dejamos la suite de Selenium para después dos sprints seguidos y el pendiente ya '
    'es grande. Un problema de diseño en el teléfono lo vimos recién al tomar las capturas del cierre. En el Sprint 5 '
    'lo atendemos primero.',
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

d.core_properties.title = 'AXON · Sprint 4'
d.save(OUT)
print('listo:', OUT)
