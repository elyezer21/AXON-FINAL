# -*- coding: utf-8 -*-
"""Genera el documento de entrega del Sprint 3 a partir del docx del Sprint 1.

Uso: py generar_sprint3.py <sprint1.docx> <salida.docx> <carpeta de capturas>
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

fijar_fila(filas(T[0])[3], [None, 'Sprint 3'])
fijar_fila(filas(T[0])[4], [None, 'Semana del 5 al 9 de octubre de 2026'])
fijar_texto(parrafo('El equipo pasó de seis a cinco'),
            'El equipo trabaja con cinco integrantes desde el Sprint 1 y mantiene los roles de la tabla. En el Sprint 3 '
            'el desarrollo se hizo en sesiones conjuntas, con una sola cuenta del repositorio, y cada pull request se '
            'revisó en persona antes de integrarlo. Cada ítem del backlog conserva su responsable (sección 2.10).')

# ---------------------------------------------------------------- 2. Bases del proyecto

fijar_texto(parrafo('Esta sección reemplaza las bases'),
            'Las bases se reformularon en el Sprint 1, tras la retroalimentación de la revisión del Sprint 0, y se '
            'mantienen. Desde entonces solo cambian mediante un cambio de requisitos registrado: en los sprints 2 y 3 '
            'se registraron tres (CR-13 a CR-15, sección 2.12), y esta versión ya los incorpora.')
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
    'PB-07': 'Hecho, falta Selenium (S3)', 'PB-08': 'Pendiente', 'PB-09': 'Planificado (S4)',
    'PB-10': 'Planificado (S4)', 'PB-11': 'Planificado (S4)', 'PB-12': 'Pendiente (S5)', 'PB-13': 'Hecho (S3)',
    'PB-14': 'En curso: falta el pipeline', 'PB-15': 'Pendiente (S5)', 'PB-16': 'Pendiente (fase 2)',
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
            'La columna de estado refleja el cierre del Sprint 3; entre paréntesis, el sprint en que se hizo o al que está '
            'planificado. «Hecho, falta Selenium» significa que el ítem está integrado en la rama principal y verificado '
            'con sus pruebas de servicios, y que su caso de Selenium se automatiza junto con los demás en el hito H6, '
            'cuando exista la suite (DEC-20). Las estimaciones siguen siendo preliminares hasta que se registre la sesión '
            'de Planning Poker (_______).')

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
            'Sprint 1; CR-13 y CR-14, del Sprint 2; CR-15, del Sprint 3.')
cambios = T[13]
clonar_fila(cambios, 12, ['CR-13', 'Se agregan dos casos de prueba de servicios: CP-15, adivinar la dirección de un documento devuelve 404, y CP-16, el generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos',
                          'RS-13 y RNF-06 se verificaban solo por inspección; al detallar los hitos se vio que ambos se pueden automatizar',
                          'Matriz: RS-13 con CP-15 y RNF-06 con CP-16. Los casos definidos pasan de 14 a 16'])
clonar_fila(cambios, 12, ['CR-14', 'Se agrega el registro de cuenta del paciente: HU-13, RF-17, PB-20, el hito H1b y los casos CP-17 y CP-18. El profesional sigue sin registro',
                          'El Sprint 1 lo dejó fuera y las cuentas eran sembradas; sin él nadie puede probar la aplicación con un usuario propio (DEC-16)',
                          'Matriz: RF-17, HU-13, CP-17 y CP-18. Las historias pasan de 12 a 13, los casos de 16 a 18 y el núcleo de 91 a 96 puntos'])
clonar_fila(cambios, 12, ['CR-15', 'La vista de consulta del profesional se actualiza sola cuando el permiso se revoca o vence: deja de mostrar la cartilla sin que recargue',
                          'Demostración en vivo con varios dispositivos (DEC-18, DEC-19); antes el profesional tenía que recargar',
                          'HU-09 suma el criterio 6 y CP-11 verifica además la vista abierta. El mecanismo queda pendiente (P-16)'])

# 2.13 Glosario
glos = T[14]
for termino, definicion in [
        ('Incremento', 'Lo que un sprint deja funcionando e integrado en la rama principal, demostrable en la revisión'),
        ('Definición de Hecho', 'Condiciones que un ítem del backlog cumple antes de considerarse terminado (sección 3.3.2)'),
        ('Velocidad', 'Puntos de historia completados en un sprint; se usa para proyectar los siguientes'),
        ('Pull request', 'Solicitud para integrar una rama a la rama principal, revisada por otra persona antes de aceptarla')]:
    clonar_fila(glos, 13, [termino, definicion])

# ---------------------------------------------------------------- 3. Sprint 3 (reemplaza la sección del Sprint 1)

inicio = parrafo('3. Sprint 1')
fin = parrafo('4. Herramientas')
quitar, el = [], inicio
while el is not fin:
    quitar.append(el)
    el = el.getnext()
ancla = inicio.getprevious()
for el in quitar:
    body.remove(el)

s3 = []
s3 += [H1('3. Sprint 3'), H2('3.1 Objetivo del sprint'),
       P([('Objetivo: ', True), ('mi cartilla es mía. La paciente crea su cuenta, ve su cartilla organizada, abre el documento '
                                'original de cada registro y agrega registros nuevos con una foto del papel.', False)]),
       P('El objetivo describe una historia completa que se puede mostrar de principio a fin en la revisión. Para '
         'lograrlo, el equipo adelantó la carga de registros y dejó la creación de permisos para el Sprint 4, junto con el '
         'canje: un código que nadie puede canjear todavía no se puede demostrar (DEC-23).')]

s3 += [H2('3.2 Planificación y compromiso'),
       P('El Sprint 2 dejó en la rama principal la base de la aplicación: el esqueleto con Spring Boot, el modelo de datos '
         'en PostgreSQL y el ingreso del paciente y del profesional (PB-01 a PB-04, 21 puntos). Sobre esa base, el Sprint 3 '
         'comprometió cinco ítems y 26 puntos, con la velocidad del Sprint 2 a la vista.'),
       tabla(['ID', 'Ítem', 'Est.', 'Responsable', 'Estado al cierre'],
             [['PB-20', 'Registro de cuenta del paciente (CR-14)', '5', 'Equipo', 'Hecho, falta Selenium'],
              ['PB-07', 'Vista de la cartilla agrupada por categoría', '5', 'María', 'Hecho, falta Selenium'],
              ['PB-06', 'Visor de documento con sus estados', '5', 'María', 'Hecho, falta Selenium'],
              ['PB-13', 'Datos sintéticos de prueba (archivos de ejemplo)', '3', 'Andrés', 'Hecho'],
              ['PB-05', 'Carga de registro con documento, imagen o PDF', '8', 'María', 'Hecho, falta Selenium']],
             [900, 3960, 700, 1500, 2300], total=['', 'Total comprometido y completado', '26', '', '5 de 5']),
       vacio(),
       P('PB-20 entró por el cambio CR-14: se había agregado al Sprint 2 y no alcanzó a construirse. PB-13 se incluyó '
         'porque sin sus archivos de ejemplo los documentos de la cartilla de prueba no cargan en la demostración.')]

s3 += [H2('3.3 Incremento entregado'),
       P('Los cinco ítems quedaron integrados en la rama principal, cada uno por su pull request y con su verificación en '
         'verde. Lo que la paciente puede hacer ahora, por hito:'),
       tabla(['Hito', 'Qué puede hacer la paciente', 'Ítems', 'PR'],
             [['H1b', 'Crear su cuenta con cédula, nombre y clave. La cédula acepta todas las variantes panameñas sin '
                      'distinguir mayúsculas; la clave se guarda con BCrypt, y una cédula repetida recibe un mensaje neutro.', 'PB-20', '#6, #10'],
              ['H2', 'Ver su cartilla agrupada por categoría y abrir cada registro. El documento original se abre dentro del '
                     'registro, con estados de carga, error con reintento y ausencia, y no tiene una dirección que se pueda adivinar.', 'PB-07, PB-06', '#9'],
              ['H1, H2', 'Encontrar en la cartilla sembrada documentos de prueba reales: tres imágenes y dos PDF con la marca «SINTÉTICO».', 'PB-13', '#12'],
              ['H7', 'Agregar un registro con una foto del papel, una imagen de la galería o un PDF, o sin documento. Lo que '
                     'falta se nombra y el botón dice si se guardará con documento o sin él.', 'PB-05', '#13']],
             [900, 6060, 1300, 1100]),
       vacio(),
       H2('3.3.1 La aplicación en el teléfono'),
       P('Capturas de la aplicación real en tamaño de teléfono, con los datos sintéticos del proyecto. A diferencia del '
         'prototipo del Sprint 1, detrás de cada pantalla hay persistencia, control de acceso y pruebas.'),
       tabla_capturas(('01-registro.jpg', 'HU-13', 'Crear mi cuenta',
                       'Cada dato que falta se nombra; nunca «campos obligatorios». La validación ocurre en el servidor.'),
                      ('09-cuenta-creada.jpg', 'HU-13', 'Cuenta creada',
                       'Crear la cuenta no abre sesión: la paciente vuelve al ingreso con un aviso y entra con su cédula y su clave.')),
       vacio(),
       tabla_capturas(('10-cartilla-vacia.jpg', 'HU-04, HU-13', 'Cartilla vacía',
                       'Una cuenta nueva empieza sin registros y sin ver nada de otra paciente. El estado vacío invita a fotografiar el primer papel.'),
                      ('02-detalle-foto.jpg', 'HU-04, HU-11', 'Registro con foto',
                       'El documento se abre dentro del registro y de la sesión; no tiene una dirección propia que se pueda compartir o adivinar.')),
       vacio(),
       tabla_capturas(('03-detalle-pdf.jpg', 'HU-11', 'Registro con PDF',
                       'El PDF se muestra en el mismo marco, con el visor del navegador, y los datos del registro siguen debajo.'),
                      ('04-sin-documento.jpg', 'HU-11', 'Sin documento',
                       'El registro autodeclarado lleva trazo punteado y el aviso de que el médico lo verá así.')),
       vacio(),
       tabla_capturas(('05-agregar.jpg', 'HU-03', 'Agregar un registro',
                       'La cámara se abre con un toque y sin pedir HTTPS. «Otro archivo» abre la galería o un PDF, y la nota dice formatos y tope.'),
                      ('06-agregar-faltan.jpg', 'HU-03', 'Lo que falta, por su nombre',
                       'Si falta un dato, se lista arriba del formulario en el orden de los campos y no se guarda nada.')),
       vacio(),
       tabla_capturas(('07-agregar-foto.jpg', 'HU-03', 'Foto adjunta',
                       'La vista previa confirma el papel antes de guardar, y «Quitar» lo suelta.'),
                      ('08-agregar-guardar.jpg', 'HU-03', 'Guardar con documento',
                       'El botón dice si el registro se guardará con documento o sin él.')),
       vacio(),
       H2('3.3.2 Definición de Hecho'),
       P('Un ítem cuenta como hecho cuando cumple todas estas condiciones. El equipo las revisa al cerrar cada hito, con '
         'dos revisiones automáticas de apoyo: una contra los criterios de aceptación y otra contra la regla de acceso.'),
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
       P('La condición 3 tiene una excepción declarada: los casos de tipo Selenium se automatizan juntos en el hito H6, '
         'cuando exista la suite. Mientras tanto, un ítem integrado y verificado con sus pruebas de servicios se marca '
         '«hecho, falta Selenium» (DEC-20). Cuatro de los cinco ítems del sprint están en esa situación.'),
       H2('3.3.3 Decisiones del sprint'),
       P('Cada vez que el equipo eligió entre alternativas o interpretó algo que la especificación no definía, lo registró '
         'como decisión, con lo que se descartó. En el Sprint 3 se tomaron once:'),
       tabla(['ID', 'Decisión', 'Por qué'],
             [['DEC-17', 'El registro de cuenta aplica, de forma provisional, las reglas propuestas para la clave', 'La pendiente P-15 sigue abierta y el plan manda usar la propuesta mientras se decide'],
              ['DEC-18', 'La demostración en vivo corre en una laptop conectada al hotspot de un celular', 'No hay servidor público, y la red de la universidad suele aislar los dispositivos entre sí'],
              ['DEC-19', 'La vista del profesional deja de mostrar la cartilla sola al revocarse o vencer el permiso', 'En la demostración en vivo debe verse sin que el profesional recargue (CR-15)'],
              ['DEC-20', 'Estado «hecho, falta Selenium» en el backlog', 'Los casos de Selenium se automatizan juntos en H6 y no deben frenar el incremento'],
              ['DEC-21', 'Los documentos se piden por un identificador aleatorio y todo lo que no sirve responde 404', 'Un identificador numérico es adivinable, y un 403 confirmaría que el documento existe'],
              ['DEC-22', 'El visor carga el documento desde el navegador y muestra cargando, error y listo', 'Detectar el error de un PDF y ofrecer reintentar sin perder los datos del registro'],
              ['DEC-23', 'La carga de registros se adelanta al Sprint 3 y los permisos pasan al Sprint 4', 'Una historia completa por revisión'],
              ['DEC-24', 'La cédula acepta todas las variantes panameñas', 'La regla inicial dejaba fuera a extranjeros, naturalizados y otros registros válidos'],
              ['DEC-25', 'Los datos de prueba los siembra la aplicación en desarrollo, no una migración', 'Una migración correría en cualquier base y no copia los archivos de ejemplo'],
              ['DEC-26', 'El documento se acepta por su contenido, uno por registro y de hasta 10 MB', 'Un archivo HTML con nombre de foto no debe poder guardarse'],
              ['DEC-27', 'Además de la cámara, «O adjunta otro archivo» abre la galería o un PDF', 'Al probar en un iPhone, una foto ya guardada en la galería no podía adjuntarse']],
             [1000, 4180, 4180]),
       vacio(),
       P('Quedan pendientes, con responsable, P-16 a P-20: cómo se entera la vista del profesional de la revocación, la '
         'paginación del PDF, el tope de tamaño del documento, adjuntar un documento a un registro ya guardado y el rango de '
         'fechas aceptado.')]

casos = [
    ('CP-01', 'Inicio de sesión del paciente con credenciales válidas e inválidas', 'HU-01', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-02', 'Abrir una cartilla ajena cambiando el identificador devuelve 404', 'HU-01', 'Servicios', 'Automatizado, pasa'),
    ('CP-03', 'Un profesional autenticado sin permiso no consulta ninguna cartilla', 'HU-02', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-04', 'Carga de un registro con documento de prueba y campos mínimos', 'HU-03', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-05', 'Un registro sin documento queda marcado y se muestra como autodeclarado', 'HU-03, HU-11', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-06', 'Cartilla agrupada por categoría y ordenada por fecha', 'HU-04', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-07', 'Eliminar un registro no borra los eventos de la bitácora', 'HU-05', 'Servicios', 'Pendiente (H8)'),
    ('CP-08', 'Creación de permiso con alcance y vigencia', 'HU-07', 'Selenium', 'Pendiente (H3)'),
    ('CP-09', 'Canje del código y vista limitada al alcance autorizado', 'HU-08', 'Selenium', 'Pendiente (H4)'),
    ('CP-10', 'Categoría fuera del permiso se deniega, se explica y queda registrada', 'HU-08', 'Selenium', 'Pendiente (H4)'),
    ('CP-11', 'Permiso revocado deja de funcionar de inmediato y la consulta abierta se vacía sola', 'HU-09', 'Selenium', 'Pendiente (H3, H4)'),
    ('CP-12', 'La bitácora no se puede editar desde la interfaz', 'HU-10', 'Selenium', 'Pendiente (H5)'),
    ('CP-13', 'Una ficha de emergencia vacía no expone ningún dato', 'HU-06', 'Servicios', 'Pendiente (H9)'),
    ('CP-14', 'El acceso de emergencia exige motivo y genera notificación', 'HU-12', 'Selenium', 'Pendiente (H9)'),
    ('CP-15', 'Adivinar la dirección de un documento devuelve 404', 'HU-04, HU-11', 'Servicios', 'Automatizado, pasa'),
    ('CP-16', 'El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos', 'HU-07', 'Servicios', 'Pendiente (H3)'),
    ('CP-17', 'Registro de la paciente: cuenta creada, aviso, ingreso y cartilla vacía; los datos inválidos se nombran', 'HU-13', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-18', 'La clave se guarda con BCrypt, la cédula repetida no se confirma y un profesional no puede registrarse', 'HU-13', 'Servicios', 'Automatizado, pasa'),
]
s3 += [H2('3.4 Evidencias de calidad'),
       P('La estrategia no cambia: Selenium para los recorridos de usuario y pruebas de la capa de servicios para lo que no '
         'se observa desde el navegador. Desde el Sprint 1 se agregaron cuatro casos (CR-13 y CR-14), y en este sprint se '
         'automatizaron los primeros.'),
       tabla(['Caso', 'Qué verifica', 'HU', 'Tipo', 'Estado'], [list(c) for c in casos], [760, 4300, 1200, 1100, 2000]),
       vacio(),
       P('Además de los casos, la rama principal tiene 130 pruebas automáticas en verde, entre pruebas de servicios y de la '
         'capa web, que hoy cubren los criterios de las historias construidas. Cada hito se cerró con su verificación y con '
         'una revisión de los criterios de aceptación uno por uno; ningún hito se integró con un criterio en falla.'),
       P('Limitación declarada: Selenium no acciona la cámara del dispositivo. Las pruebas cargan un archivo de prueba, y '
         'la captura real se verificó a mano en un iPhone, donde apareció un defecto del campo de fecha que el navegador de '
         'escritorio no mostraba y que se corrigió antes de integrar.')]

rs_estado = [
    ('RS-01', 'Implementado: sesión de 30 minutos e intentos fallidos registrados'),
    ('RS-02', 'Implementado y probado (CP-02)'),
    ('RS-03', 'Implementado: el profesional no entra a ninguna ruta del paciente'),
    ('RS-04', 'Pendiente (H3, H4)'),
    ('RS-05', 'Aplicado en lo construido: el filtrado ocurre en el servidor'),
    ('RS-06', 'Pendiente (H3)'),
    ('RS-07', 'En el esquema: tabla sin rutas de edición; se construye en H5'),
    ('RS-08', 'Pendiente (H9)'),
    ('RS-09', 'Pendiente (H9)'),
    ('RS-10', 'Pendiente: depende del despliegue (H10)'),
    ('RS-11', 'Implementado y probado: BCrypt (CP-18)'),
    ('RS-12', 'Implementado en todas las rutas existentes'),
    ('RS-13', 'Implementado y probado (CP-15)'),
    ('RS-14', 'Cumplido: no existe ninguna ruta de búsqueda'),
    ('RS-15', 'Cumplido: datos sintéticos con marca visible (PB-13)'),
]
rs_tabla = copy.deepcopy(T[23])
for tr, (rid, est) in zip(filas(rs_tabla)[1:], rs_estado):
    assert texto(celdas(tr)[0]) == rid
    fijar_celda(celdas(tr)[3], est)
fijar_anchos(rs_tabla, [850, 3700, 1900, 2910])

s3 += [H2('3.5 Evidencias de seguridad'), H2('3.5.1 Requerimientos de seguridad'),
       P('La información queda bajo custodia del sistema, lo que convierte al operador en responsable del tratamiento de '
         'datos sensibles conforme a la Ley 81 de 2019. La columna de estado dice qué está construido y probado al cierre '
         'del Sprint 3.'),
       rs_tabla, vacio(),
       P('Se declara de forma expresa que ningún sistema puede garantizar ser invulnerable. Lo que el diseño busca es reducir '
         'la exposición, acotar el alcance de cada acceso y hacer verificable el uso de los datos.'),
       H2('3.5.2 Verificaciones realizadas y previstas'),
       P('Cada entrega que tocó acceso, documentos o datos de la paciente pasó, antes de integrarse, por una revisión de '
         'seguridad del cambio contra la regla de acceso y los requerimientos anteriores. Un hallazgo que bloquea se corrige '
         'antes de integrar; los demás se corrigen o se aceptan con una decisión registrada.'),
       tabla(['Entrega', 'Resultado', 'Hallazgos y qué se hizo'],
             [['H1b, registro de cuenta', 'Apto', 'Uno para revisar: el resultado del registro deja saber si una cédula ya tiene cuenta. Aceptado como riesgo provisional (DEC-17)'],
              ['H2, cartilla y documentos', 'Apto', 'Uno importante (tipos de archivo que se sirven) y uno menor, corregidos antes de integrar'],
              ['PB-20, formato de cédula', 'Apto', 'Uno menor (intentos fallidos con la cédula normalizada), corregido'],
              ['PB-13, datos sintéticos', 'Apto', 'Uno para revisar: un nombre de archivo de la base podía usarse como ruta. Corregido'],
              ['H7, agregar un registro', 'Apto', 'Dos para revisar (archivo borrado si el commit queda en duda; caracteres de control y rango de fecha), corregidos']],
             [2500, 1200, 5660]),
       vacio(),
       recuadro('OWASP ZAP todavía no se ejecuta: entra con PB-16, en modo baseline scan contra el ambiente desplegado, y se '
                'complementa con exploración manual mediante su proxy desde el hito H4. Revisará rutas protegidas sin sesión, '
                'una cartilla ajena cambiando el identificador, un código vencido o revocado, documentos por dirección '
                'predecible y categorías fuera del alcance. Dos de esos casos ya tienen hoy prueba automática (CP-02 y CP-15).'),
       vacio()]

s3 += [H2('3.6 Evidencias de DevOps'), H2('3.6.1 Modelo de datos'),
       P('La persistencia usa PostgreSQL 17 y el esquema se versiona con migraciones de Flyway: V1, el esquema inicial, y '
         'V2, los intentos fallidos. El modelo se organiza en torno al paciente y no en torno a la institución.'),
       tabla(['Entidad', 'Contenido'],
             [['paciente', 'Titular de la cartilla: cédula única, nombre y clave guardada con BCrypt'],
              ['profesional', 'Cuenta del profesional, con su número de idoneidad y su institución'],
              ['registro', 'Categoría, título, fecha del documento e institución de origen. La procedencia no se guarda: se deriva de que exista un documento'],
              ['documento', 'Nombre original, tipo y tamaño del archivo, y el identificador aleatorio con el que se guarda fuera de lo público'],
              ['permiso', 'Código, alcance autorizado, vigencia, estado y profesional que lo canjeó'],
              ['emergencia_item', 'Registros que el paciente designa para su ficha de emergencia'],
              ['bitacora', 'Eventos de solo inserción: consultas, canjes, revocaciones, denegaciones y eliminaciones'],
              ['intento_fallido', 'Intentos de ingreso fallidos, de solo inserción (RS-01)']],
             [2200, 7160]),
       vacio(),
       P('Los datos de prueba los siembra la propia aplicación al arrancar en el perfil de desarrollo, solo contra una base '
         'local, con sus documentos de ejemplo marcados «SINTÉTICO» (DEC-25).'),
       recuadro('Evidencia de base de datos: _______ (captura de las tablas en PostgreSQL)'),
       vacio(),
       H2('3.6.2 Repositorio e integración continua'),
       P('El código vive en un repositorio privado en GitHub; al cierre de cada sprint se publica una copia pública, sin '
         'historial ni archivos internos del equipo. Nadie trabaja directo en la rama principal: cada ítem va en su rama, se '
         'integra por pull request y entra con un merge commit. Dos ganchos de git rechazan los commits con líneas de '
         'atribución de herramientas o con otro autor.'),
       tabla(['Pull request', 'Ítem', 'Integrado'],
             [['#6', 'PB-20, registro de cuenta del paciente', '05/10/2026'],
              ['#9', 'PB-07 y PB-06, detalle del registro, visor y ruta protegida de documentos', '06/10/2026'],
              ['#10', 'PB-20, todas las variantes de cédula panameña', '07/10/2026'],
              ['#12', 'PB-13, archivos de ejemplo sintéticos', '07/10/2026'],
              ['#13', 'PB-05, agregar registros con foto, otro archivo o sin documento', '07/10/2026']],
             [1600, 5960, 1800]),
       vacio(),
       P('Se integraron además tres pull requests de tareas de organización (#7, #8 y #11), que no son ítems del backlog y '
         'no cuentan en la velocidad.'),
       tabla(['Etapa', 'Qué ejecuta'],
             [['build', 'Compilación del proyecto Java con Maven'],
              ['test', 'Pruebas de servicios y de las reglas de autorización'],
              ['deploy-test', 'Arranque del ambiente de pruebas configurado'],
              ['e2e', 'Ejecución de la suite de Selenium sobre el ambiente levantado'],
              ['security', 'Ejecución de OWASP ZAP y conservación del reporte como artefacto']],
             [2200, 7160]),
       vacio(),
       P('El pipeline todavía no corre: se construye en el hito H6, y PB-14 sigue en curso. Falta decidir cómo se conecta '
         'el repositorio de GitHub con GitLab CI, la herramienta evaluada (P-11). Mientras tanto, cada hito se verifica en '
         'local con la suite completa antes de integrarse. El orden de las etapas no es arbitrario: Selenium y OWASP ZAP '
         'necesitan la aplicación en ejecución, así que el arranque del ambiente tiene que precederlos.')]

s3 += [H2('3.7 Métricas del sprint'),
       tabla(['Métrica', 'Qué demuestra', 'Valor'],
             [['Requisitos funcionales especificados', 'Cobertura de la definición de requisitos', '17'],
              ['Requisitos no funcionales especificados', 'Atributos de calidad cubiertos según ISO 25010', '10'],
              ['Requerimientos de seguridad definidos', 'Alcance del eje de seguridad', '15'],
              ['Historias con criterios de aceptación', 'Base de la verificación', '13'],
              ['Requisitos con traza hasta un caso de prueba', 'Verificabilidad del conjunto', '17 de 17'],
              ['Casos de prueba definidos', 'Base de la evidencia de calidad', '18'],
              ['Cambios de requisitos registrados y justificados', 'Control de cambios aplicado', '15 (1 en este sprint)'],
              ['Ítems del backlog completados', 'Velocidad real del equipo', '5 de 5'],
              ['Puntos de historia completados', 'Base para proyectar los sprints restantes', '26 de 26'],
              ['Casos de prueba automatizados que pasan', 'Cobertura efectiva de calidad', '3 de 18'],
              ['Pruebas automáticas en verde', 'Red de seguridad del código', '130'],
              ['Hallazgos de riesgo alto abiertos en OWASP ZAP', 'Estado de la evidencia de seguridad', 'Sin medir (H10)'],
              ['Hallazgos de la revisión de seguridad resueltos antes de integrar', 'Seguridad en el desarrollo', '7 de 7 (1 aceptado)'],
              ['Decisiones registradas', 'Gestión trazable de lo que no estaba definido', '11 (27 en total)']],
             [4041, 3829, 1490]),
       vacio(),
       tabla(['Sprint', 'Comprometido', 'Completado', 'Nota'],
             [['Sprint 1', '—', '—', 'Reformulación de requisitos y prototipo; sin código'],
              ['Sprint 2', '73 (borrador)', '21', 'Base de la aplicación e ingreso de paciente y profesional'],
              ['Sprint 3', '26', '26', 'Cuenta, cartilla, visor, datos de prueba y carga de registros']],
             [1400, 1800, 1500, 4660]),
       vacio(),
       P('La velocidad pasó de 21 a 26 puntos. El compromiso bajó de 73 puntos en el borrador del Sprint 2 a 26 en el '
         'Sprint 3: es la recalibración que pedía la retrospectiva del Sprint 1, y el equipo se compromete ahora con lo que '
         'demostró poder terminar. Quedan 49 puntos de núcleo, unos dos sprints a esta velocidad, más 16 deseables.'),
       P('Las métricas de producto previstas en el Sprint 1 (tiempo desde el canje hasta ver el resumen, proporción de '
         'accesos de emergencia y consultas denegadas por alcance) dependen del canje y de la bitácora, y se empiezan a medir '
         'cuando existan, en los sprints 4 y 5.')]

s3 += [H2('3.8 Retrospectiva'), H2('3.8.1 Seguimiento de las acciones anteriores'),
       P('La retrospectiva del Sprint 2 no quedó registrada, así que se sigue el estado de las acciones que acordó la del '
         'Sprint 1.'),
       tabla(['#', 'Acción', 'Estado al cierre del Sprint 3'],
             [['1', 'Validar con la docente el enfoque reformulado y la regla de acceso de emergencia', '_______'],
              ['2', 'Realizar la sesión de Planning Poker y registrar la evidencia', '_______'],
              ['3', 'Aplicar la encuesta del Anexo A', '_______'],
              ['4', 'Construir la carga de registros y la vista de la cartilla', 'Hecho en el Sprint 3'],
              ['5', 'Implementar la creación de permisos con alcance y vigencia', 'Pasa al Sprint 4 (DEC-23)'],
              ['6', 'Construir el canje y la vista profesional autorizada', 'Pasa al Sprint 4 (DEC-23)'],
              ['7', 'Automatizar los casos CP-01, CP-04 y CP-06', 'Pendiente para H6; CP-02, CP-15 y CP-18 ya son automáticos'],
              ['8', 'Incorporar el arranque del ambiente y OWASP ZAP al pipeline', 'Pendiente (H6 y H10; P-11)'],
              ['9', 'Medir la velocidad real y recalibrar el compromiso', 'Hecho: 21 y 26 puntos; compromiso de 26']],
             [600, 5160, 3600]),
       vacio(),
       H2('3.8.2 Qué hicimos'),
       P('El objetivo se cumplió completo: la paciente crea su cuenta, ve su cartilla agrupada, abre el documento original '
         'dentro del registro y agrega registros nuevos con una foto, una imagen de la galería o un PDF. Es la primera entrega en '
         'que la paciente puede usar el producto para su propósito: guardar sus papeles y volver a encontrarlos.'),
       P('Cada hito se cerró con su verificación, una revisión de los criterios de aceptación y una revisión de seguridad '
         'del cambio. Sus hallazgos se corrigieron antes de integrar, salvo uno que se aceptó con una decisión registrada. '
         'La aplicación se probó contra PostgreSQL y en un iPhone real. El equipo trabajó en sesiones conjuntas y revisó '
         'cada pull request en persona.'),
       P('También se reordenó la hoja de ruta para mostrar una historia completa en cada revisión: la carga de registros '
         'se adelantó y los permisos pasaron al Sprint 4, junto con el canje.'),
       H2('3.8.3 Qué nos costó'),
       P('Los casos de Selenium se acumulan: seis casos esperan la suite del hito H6 (CP-01, CP-03, CP-04, CP-05, CP-06 y '
         'CP-17). Hoy los cubren pruebas de la capa web, pero la evidencia desde el navegador llega tarde y concentrada.'),
       P('Quedan decisiones provisionales que esperan al Product Owner (P-07, P-15, P-18, P-19 y P-20). Se aplicaron para '
         'no frenar el trabajo, pero cada una puede obligar a rehacer algo si se decide distinto. Ya pasó con la regla de la '
         'cédula, que se rehízo a mitad del sprint para aceptar a extranjeros y naturalizados.'),
       P('El defecto del campo de fecha en el iPhone y la necesidad de adjuntar una foto de la galería solo aparecieron al '
         'probar en el teléfono. Y las ceremonias y la retrospectiva del Sprint 2 no quedaron registradas.'),
       H2('3.8.4 Qué haremos en el Sprint 4'),
       tabla(['#', 'Acción', 'Responsable'],
             [['1', 'Dejar constancia en cada pull request de quién lo revisó en persona', 'Hernán'],
              ['2', 'Decidir cómo se entera la vista del profesional de la revocación (P-16) antes de construir el canje', 'Hernán'],
              ['3', 'Cerrar con el Product Owner las decisiones provisionales P-07, P-18, P-19 y P-20', 'María'],
              ['4', 'Registrar la planificación, la revisión y la retrospectiva con fecha y evidencia', 'Scrum Master'],
              ['5', 'Empezar el montaje de la suite de Selenium para no acumular más casos', 'Andrés'],
              ['6', 'Probar en un teléfono real cada hito que tenga pantalla', '_______']],
             [600, 6560, 2200]),
       vacio(),
       P('Compromiso propuesto para el Sprint 4: la demostración del canje. Creación de permisos, estados y revocación, y '
         'canje con la vista profesional (PB-09, PB-11 y PB-10, 21 puntos), más la solicitud de ampliación (PB-19, 3 puntos) '
         'si la planificación lo confirma.')]

riesgos = copy.deepcopy(T[30])
fijar_fila(filas(riesgos)[4], [None, None, 'Cuentas de prueba sembradas; verificación contra un registro oficial declarada como fase posterior'])
fijar_fila(filas(riesgos)[8], ['Con 26 puntos por sprint, el núcleo pendiente (49 puntos) toma unos dos sprints', 'Lo deseable puede quedar fuera',
                                'Orden de recorte declarado en 2.10 y recalibración en cada planificación'])
for vals in [
        ['Los casos de Selenium se concentran en un solo hito (H6)', 'La evidencia de calidad llega tarde', 'Empezar el montaje de la suite en el Sprint 4, en paralelo al canje'],
        ['Decisiones provisionales sin cerrar (P-07, P-15, P-18 a P-20)', 'Retrabajo si se decide distinto', 'Cada una está aplicada y registrada; se revisan en la planificación del Sprint 4'],
        ['El pipeline evaluado (GitLab CI) no está conectado al repositorio en GitHub', 'Falta la evidencia del pipeline', 'Decidir P-11 antes del hito H6']]:
    clonar_fila(riesgos, 8, vals)
s3 += [H2('3.9 Riesgos declarados'), riesgos, vacio()]

s3 += [H2('3.10 Ceremonias y evidencias de gestión'),
       P('Las ceremonias del sprint se registran con su fecha y una evidencia. Lo que el repositorio no muestra queda marcado '
         'para que el equipo lo complete.'),
       tabla(['Ceremonia o artefacto', 'Fecha', 'Evidencia'],
             [['Planificación del sprint', '_______ (compromiso acordado el 06/10/2026, DEC-23)', '_______'],
              ['Revisión del sprint', '_______', '_______'],
              ['Retrospectiva', '_______', '_______'],
              ['Tablero del sprint', '—', '_______'],
              ['Registro de sesiones de trabajo', '05/10 al 07/10/2026', 'Cinco sesiones registradas en el repositorio, una por entrega'],
              ['Pull requests del sprint', '05/10 al 07/10/2026', 'Cinco de ítems del backlog y tres de organización (3.6.2)']],
             [3200, 2900, 3260]),
       vacio()]

insertar_despues(ancla, s3)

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
    'La lección de este sprint fue que una historia está terminada cuando alguien puede usarla, no cuando el código '
    'compila. El equipo eligió un objetivo que se pudiera mostrar completo, desde crear la cuenta hasta guardar un papel, '
    'y por eso adelantó la carga de registros y dejó los permisos para después: medio flujo construido no le demuestra '
    'nada a nadie.',
    'Probar en el dispositivo real cambió lo que sabíamos. En el navegador de escritorio todo funcionaba; en un iPhone, '
    'el campo de fecha se salía de su columna, y al usar la cámara apareció una necesidad que nadie había escrito: guardar '
    'una foto que ya estaba en la galería. Las dos se resolvieron en el mismo sprint porque se probaron antes de integrar, '
    'no después de entregar.',
    'Revisar cada cambio contra la regla de acceso antes de integrarlo encontró siete hallazgos que las pruebas no veían, '
    'como un nombre de archivo que podía usarse para leer fuera de su carpeta. Un consultor que solo prueba lo que el '
    'sistema debe hacer, y no lo que no debe permitir, entrega software que funciona y que se puede abusar.',
    'Y registrar las decisiones, incluso las pequeñas, evitó rediscutir lo ya acordado: once en este sprint, cada una con '
    'lo que se descartó y por qué. Las que dependían de otra persona quedaron como pendientes con responsable, aplicadas de '
    'forma provisional para no frenar el trabajo. Fuera del aula, esa diferencia entre decidir y asumir es la que sostiene '
    'un proyecto cuando cambia quien lo mira.',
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

d.core_properties.title = 'AXON · Sprint 3'
d.save(OUT)
print('listo:', OUT)
