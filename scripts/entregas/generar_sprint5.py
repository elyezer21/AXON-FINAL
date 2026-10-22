# -*- coding: utf-8 -*-
"""Genera el documento de entrega del Sprint 5 a partir del docx del Sprint 1, con la estructura del del Sprint 4 y lo que
pide la consigna del Sprint 5: historias corregidas, MVP y su evolución, triple restricción, indicadores y presupuesto.

Uso: py generar_sprint5.py <sprint1.docx> <salida.docx> <carpeta de capturas>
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

fijar_fila(filas(T[0])[3], [None, 'Sprint 5'])
fijar_fila(filas(T[0])[4], [None, 'Semana del 19 al 23 de octubre de 2026'])
fijar_texto(parrafo('El equipo pasó de seis a cinco'),
            'El equipo trabaja con cinco integrantes y los roles de la tabla: María Ferrer es la Product Owner, Tiphany '
            'Díaz la Scrum Master, y Justine Hernández, Andrés Mendoza y Hernán Solano son developers, a cargo del backend '
            'y la calidad, la seguridad y el DevOps, y el QA. En el Sprint 5 el desarrollo se hizo en sesiones conjuntas y '
            'cada pull request se revisó en persona antes de integrarlo.')

# ---------------------------------------------------------------- 2. Bases del proyecto

fijar_texto(parrafo('Esta sección reemplaza las bases'),
            'Las bases se reformularon en el Sprint 1, tras la retroalimentación de la revisión del Sprint 0, y se '
            'mantienen. Desde entonces solo cambian mediante un cambio de requisitos registrado: en los sprints 2 y 3 '
            'se registraron tres (CR-13 a CR-15, sección 2.12), y esta versión ya los incorpora. En el Sprint 5 no hubo '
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

# 2.10 Backlog: estado al cierre del Sprint 5
estados = {
    'PB-01': 'Hecho (S2)', 'PB-02': 'Hecho (S2)', 'PB-03': 'Hecho (S2)', 'PB-04': 'Hecho (S2)', 'PB-05': 'Hecho (S3)',
    'PB-06': 'Hecho (S3)', 'PB-07': 'Hecho (S3)', 'PB-08': 'Planificado (S6)', 'PB-09': 'Hecho (S4)', 'PB-10': 'Hecho (S4)',
    'PB-11': 'Hecho (S4)', 'PB-12': 'Hecho (S5)', 'PB-13': 'Hecho (S3)', 'PB-14': 'Hecho (S5)', 'PB-15': 'Hecho (S5)',
    'PB-16': 'Planificado (S6)',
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
fijar_texto(parrafo('El backlog suma 107 puntos'),
            'El backlog suma 112 puntos, de los cuales 96 son núcleo: el cambio CR-14 agregó PB-20, el registro de cuenta '
            'del paciente, con 5 puntos provisionales. Con los roles actuales, lo pendiente quedó repartido así: corregir '
            'y eliminar (PB-08) a Justine, la etapa de OWASP ZAP (PB-16) a Andrés, y de los deseables, la ficha de '
            'emergencia (PB-17) a Justine y su apertura (PB-18) a Andrés. Los ítems ya hechos conservan a su responsable.')
fijar_texto(parrafo('Las estimaciones son preliminares'),
            'La columna de estado refleja el cierre del Sprint 5; entre paréntesis, el sprint en que se hizo o al que está '
            'planificado. Desde este sprint ningún ítem queda «hecho, falta Selenium»: la suite de extremo a extremo cubre '
            'los casos de la fase 1 y el pipeline los corre en cada cambio. De los deseables, PB-19 se hizo en el Sprint 4. '
            'Quedan 10 puntos de núcleo (PB-08 y PB-16) y 13 deseables (PB-17 y PB-18).')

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
            '(CR-13). Al cierre del Sprint 5, quince de los dieciocho casos tienen su prueba automática.')

# 2.12 Cambios
fijar_texto(parrafo('El proyecto modificó su base de requisitos'),
            'Cada cambio a un requisito, una historia, un criterio o un caso de prueba se registra con su motivo y su '
            'impacto, para que sea trazable y evaluable y no parezca una reescritura sin motivo. CR-01 a CR-12 son del '
            'Sprint 1; CR-13 y CR-14, del Sprint 2; CR-15, del Sprint 3. En los sprints 4 y 5 no se registraron cambios '
            'nuevos.')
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
        ('Pipeline', 'Secuencia automática que compila, prueba y levanta la aplicación en cada cambio'),
        ('Triple restricción', 'Equilibrio entre alcance, tiempo y recursos que define la calidad que se puede entregar')]:
    clonar_fila(glos, 13, [termino, definicion])

# ---------------------------------------------------------------- 3. Sprint 5 (reemplaza la sección del Sprint 1)

inicio = parrafo('3. Sprint 1')
fin = parrafo('4. Herramientas')
quitar, el = [], inicio
while el is not fin:
    quitar.append(el)
    el = el.getnext()
ancla = inicio.getprevious()
for el in quitar:
    body.remove(el)

s5 = []
titulo3 = H1('3. Sprint 5')
titulo3.find(qn('w:pPr')).insert(0, parse_xml('<w:pageBreakBefore ' + W + '/>'))
s5 += [titulo3, H2('3.1 Objetivo del sprint'),
       P([('Objetivo: ', True), ('refinar el MVP. La paciente ve en Actividad quién entró a su cartilla, qué vio y qué se '
                                'le negó, y cada cambio pasa por un pipeline que corre todas las pruebas, Selenium incluido.', False)]),
       P('Con este sprint cierra la fase 1: el producto ya responde a la pregunta del cliente de punta a punta, y su calidad '
         'queda medida en cada cambio y no solo al final.')]

s5 += [H2('3.2 Planificación y compromiso'),
       P('El Sprint 4 dejó la demostración del canje funcionando (24 puntos). En la planificación del 19 de octubre nos '
         'comprometimos con tres ítems y 18 puntos, a propósito por debajo de la velocidad de los dos sprints anteriores: '
         'la suite de Selenium y el pipeline eran trabajo nuevo para el equipo. Antes del pipeline había que decidir cómo '
         'llega el código de GitHub a GitLab (P-11).'),
       tabla(['ID', 'Ítem', 'Est.', 'Responsable', 'Estado al cierre'],
             [['PB-12', 'Bitácora de actividad', '5', 'Andrés', 'Hecho'],
              ['PB-14', 'Repositorio y pipeline de compilación y pruebas', '5', 'Andrés', 'Hecho'],
              ['PB-15', 'Suite de pruebas de extremo a extremo con Selenium', '8', 'Hernán', 'Hecho']],
             [900, 3960, 700, 1500, 2300], total=['', 'Total comprometido y completado', '18', '', '3 de 3']),
       vacio()]

s5 += [H2('3.3 Incremento entregado'),
       P('Los tres ítems y dos arreglos de un sprint anterior quedaron integrados en la rama principal, con su '
         'verificación en verde. Lo que se puede hacer ahora:'),
       tabla(['Hito', 'Qué se puede hacer', 'Ítems', 'PR'],
             [['H5', 'La paciente abre Actividad y ve, de lo más reciente a lo más antiguo, quién entró, qué vio y cuándo: '
                     'lo que ella hizo, cada consulta autorizada, cada intento negado, las solicitudes y los accesos de '
                     'emergencia, cada uno con su marca. No hay nada con qué editar ni borrar.', 'PB-12', '#25'],
              ['H6', 'Cada cambio que se sube a GitHub llega solo a GitLab y corre compilación, pruebas, arranque de la '
                     'aplicación y la suite de Selenium: 258 pruebas, 29 de ellas en el navegador. El recorrido de '
                     'aceptación completo corre como una sola prueba.', 'PB-14, PB-15', '#25'],
              ['H3', 'Arreglos: el botón «Compartir mi cartilla» del menú se ve bien en una computadora, y compartir sin '
                     'propósito nombra el dato en lugar de fallar.', 'PB-09', '#24']],
             [900, 6060, 1300, 1100]),
       vacio(),
       P('Las fuentes y los iconos ahora se sirven desde la propia aplicación (DEC-10): funciona en una demostración sin '
         'internet y ninguna página pide nada a un tercero.'),
       H2('3.3.1 La aplicación'),
       P('Capturas de la aplicación real con los datos sintéticos del proyecto, después del recorrido de aceptación: Ana '
         'comparte medicamentos y alergias, la Dra. Rivera canjea, pide vacunas y se le niega, y Ana revoca.'),
       tabla_capturas(('02-actividad.jpg', 'HU-10', 'Quién vio qué, y cuándo',
                       'Arriba, los cinco eventos del recorrido, cada uno con su marca. La página no tiene nada con qué editar ni borrar.'),
                      ('01-consulta-cortada.jpg', 'HU-09', 'La consulta se vacía',
                       'Al revocar, la consulta abierta de la doctora deja de mostrar la cartilla sin recargar.')),
       vacio(),
       H2('3.3.2 Definición de Hecho'),
       P('No cambió. Desde este sprint se cumple completa: la excepción de la condición 3 ya no hace falta, porque cada caso '
         'de Selenium tiene su prueba.'),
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
       P('Registramos dos decisiones nuevas y cumplimos una que estaba pendiente:'),
       tabla(['ID', 'Decisión', 'Por qué'],
             [['DEC-35', 'Actividad usa las marcas del diseño: acción propia, consulta autorizada, intento denegado, solicitud y emergencia', 'La especificación definía tres marcas y no decía cuál lleva una denegación (resuelve P-09)'],
              ['DEC-36', 'El pipeline corre en GitLab con un espejo automático desde GitHub', 'El código vive en GitHub y la evaluación usa GitLab CI (resuelve P-11). Las imágenes de contenedor solo existen en los runners'],
              ['DEC-10', 'Fuentes e iconos alojados en la aplicación (cumplida)', 'No depender de terceros en una demostración sin internet ni en el análisis de OWASP ZAP']],
             [1000, 4180, 4180]),
       vacio()]

# 3.4 Historias corregidas y MVP -----------------------------------------
s5 += [H2('3.4 Historias corregidas y MVP'),
       P('Después de la primera revisión, cada historia del MVP quedó con su regla de negocio, su validación en el '
         'servidor, la métrica que la comprueba y el riesgo que cubre. Todas responden a la pregunta del cliente: '
         '¿quién alimenta un diario personal? Su dueño. En AXON, la dueña de la cartilla es la paciente.'),
       H2('3.4.1 Historias corregidas'),
       tabla(['Historia', 'Criterio y regla de negocio', 'Validación', 'Métrica (QA)', 'Riesgo y cómo se cubre'],
             [['HU-01 · Como paciente, quiero que solo yo abra mi cartilla, para que no quede expuesta',
               'Entra con su cédula en cualquier variante panameña; el error no dice qué dato falló',
               'Sin sesión no responde ninguna ruta de la cartilla; cambiar el id da 404', 'CP-01 y CP-02; 0 cartillas ajenas abiertas',
               'Adivinar claves: cada intento fallido queda anotado'],
              ['HU-13 · Como paciente, quiero crear mi cuenta, para empezar sin que nadie me registre',
               'Clave de 8 o más, distinta de la cédula; crear la cuenta no abre sesión',
               'El error nombra cada dato que falta; cédula repetida, mensaje neutro', 'CP-17 y CP-18',
               'Cuentas en masa desde un origen: límite pendiente (P-15)'],
              ['HU-03 · Como paciente, quiero guardar un registro con su papel, para tener mi cartilla al día',
               'Foto o PDF, con categoría, fecha e institución; con documento o sin él, y se marca cuál',
               'Sin categoría o sin fecha no se guarda, y se nombra el dato que falta', 'CP-04, ahora en el navegador',
               'Archivos que no son documentos: solo imagen o PDF, con tope de tamaño (P-18)'],
              ['HU-04 y HU-11 · Como paciente, quiero mi cartilla ordenada y saber qué tiene su papel',
               'Por categoría y fecha; lo que dijo la paciente se marca distinto de lo que tiene documento',
               'Documento ajeno, inexistente o borrado: la misma respuesta', 'CP-05, CP-06 y CP-15',
               'Documento por dirección adivinable: identificador aleatorio'],
              ['HU-02 · Como profesional, quiero entrar con mi cuenta, para que cada consulta quede a mi nombre',
               'Tener cuenta no da acceso: sin un código vigente no ve nada', 'No existe ninguna ruta que busque pacientes',
               'CP-03; 0 rutas de búsqueda', 'Idoneidad sin verificar contra un registro (P-04)'],
              ['HU-07 · Como paciente, quiero autorizar por categorías y por tiempo, para no entregar toda mi cartilla',
               '15 minutos, 2 horas o 24 horas, con propósito; nada viene marcado; se muestra lo que queda fuera',
               'Todo se revisa en el servidor; sin propósito se nombra el dato', 'CP-08; CP-16 con 10 000 códigos',
               'Adivinar el código: alfabeto sin ambigüedades y tope de 10 fallos'],
              ['HU-08 · Como profesional, quiero canjear el código, para ver solo lo que la paciente decidió',
               'Sin distinguir mayúsculas ni exigir guion; un mensaje para inválido, vencido, revocado y ya canjeado',
               'Lo no autorizado no viaja en el HTML', 'CP-09 y CP-10; 0 categorías ajenas en el HTML',
               'Que el dato viaje oculto: se prueba sobre el HTML crudo'],
              ['HU-09 · Como paciente, quiero revocar un permiso, para cortar el acceso cuando quiera',
               'Efecto inmediato; la consulta abierta se vacía sola (CR-15)', 'Solo la dueña revoca; el servidor decide el corte',
               'CP-11: corte en menos de 6 s, sin recargar', 'Que siga viendo: la pantalla pregunta al servidor cada 5 s'],
              ['HU-10 · Como paciente, quiero ver quién consultó mi información, cuándo y qué recibió',
               'De lo más reciente a lo más antiguo; incluye lo negado, lo revocado y lo propio, cada uno con su marca',
               'Solo lectura: ni formularios ni otro método que GET', 'CP-12; 5 de 5 eventos del recorrido',
               'Que se altere el historial: la base rechaza cambios y borrados']],
             [2200, 2000, 1800, 1560, 1800]),
       vacio(),
       H2('3.4.2 MVP y su evolución'),
       P([('MVP: ', True), ('la cartilla que alimenta y controla su dueña, la paciente. Guarda sus papeles con su procedencia '
                           '(HU-13, HU-01, HU-03, HU-04, HU-11), comparte por categoría y por tiempo con un médico que no '
                           'puede buscar a nadie (HU-07, HU-02, HU-08), corta el acceso cuando quiere y ve quién entró '
                           '(HU-09, HU-10). Es funcional, se mide con quince casos de prueba automatizados y se demuestra '
                           'con el recorrido completo en el Sprint 6.', False)]),
       tabla(['Decisión', 'Qué', 'Cómo responde a la pregunta'],
             [['MVP inicial (Sprint 3)', 'Cuenta propia, cartilla ordenada con el documento original y agregar registros con una foto. Compartir era solo diseño', 'Ella ya podía alimentar su cartilla, pero no controlar quién la veía'],
              ['Se agregó', 'Compartir, canje y revocación; la consulta que se vacía sola (CR-15); Actividad; las pruebas Selenium y el pipeline', 'Ella decide quién ve qué, lo corta cuando quiere y ve quién usó lo que alimentó'],
              ['Se eliminó', 'Entrar con huella y cambiar de sesión, que venían en el diseño', 'No hacen falta para alimentar ni controlar la cartilla'],
              ['Se postergó', 'Corregir y eliminar registros (H8) y la ficha de emergencia (H9), al Sprint 6; ampliar un permiso con el mismo código (P-21)', 'Primero lo que ella usa todos los días; abrir la ficha en una emergencia espera decidir cómo el médico identifica a la paciente y cómo se le avisa (P-01, P-02)'],
              ['Se priorizó', 'Control de acceso y trazabilidad: todo se valida en el servidor y queda anotado', 'Es su cartilla: solo ella decide quién la ve']],
             [1700, 4060, 3600]),
       vacio()]

# 3.5 Triple restricción --------------------------------------------------
s5 += [H2('3.5 Triple restricción'),
       P('La presentamos como la presentaría una consultora a su cliente: qué entra y qué no, en cuánto tiempo, con qué '
         'recursos y con qué calidad.'),
       tabla(['Restricción', 'Situación al cierre del Sprint 5'],
             [['Alcance', ['En el MVP: HU-01, 02, 03, 04, 07, 08, 09, 10, 11 y 13, todas hechas.',
                           'Postergadas: HU-05 (corregir y eliminar), HU-06 y HU-12 (emergencia) y ampliar un permiso con el mismo código.',
                           'Justificación: la consulta autorizada y su trazabilidad son lo que responde a la pregunta; emergencia necesita decidir cómo se identifica a la paciente y cómo se le avisa (P-01, P-02).',
                           'Riesgos: emergencia es lo más sensible en lo legal; los textos provisionales (P-07) pueden cambiar.']],
              ['Tiempo', ['Velocidad: 21, 26, 24 y 18 puntos en los sprints 2 a 5 (promedio 22).',
                          'Horas del Sprint 5: 104.5, en dos sesiones conjuntas y las ceremonias.',
                          'Estimación por historia: 5.1 horas por punto (452 horas de los sprints 2 a 5 entre 89 puntos): una historia de 5 puntos toma unas 25 horas y una de 8, unas 41.',
                          'Impacto de los cambios del Review: el registro de cuenta (CR-14) sumó 5 puntos y el corte en vivo (CR-15) un criterio a HU-09.']],
              ['Recursos', ['Roles: María (Product Owner), Tiphany (Scrum Master), Justine (backend y calidad), Andrés (seguridad y DevOps) y Hernán (QA).',
                            'Herramientas: Java 21, Spring Boot, PostgreSQL 17, JUnit 5, Selenium 4, GitLab CI y GitHub.',
                            'Limitaciones: sin Docker en el desarrollo y sin servidor de pruebas; la etapa deploy-test levanta la aplicación dentro del pipeline.',
                            'Dependencias externas: los runners de GitLab.com, que piden una cuenta verificada; no hay un registro de idoneidad para consultar (P-04); la validación legal de emergencia.']],
              ['Calidad', ['258 pruebas en cada cambio: 229 de servicios y 29 en el navegador.',
                           '15 de 18 casos de prueba automatizados; los 3 restantes son de la fase 2.',
                           'Revisión de acceso antes de cada merge: todas aptas.']]],
             [1600, 7760]),
       vacio(),
       H2('3.5.1 Indicadores de calidad'),
       P('Los indicadores que elegimos en el taller anterior, medidos sobre este sprint:'),
       tabla(['Indicador', 'Cómo se mide', 'Herramienta', 'Resultado del Sprint 5', 'Interpretación'],
             [['LOC / ELOC', 'Líneas agregadas en el sprint y líneas efectivas', 'git diff y un script de conteo',
               '+370 de producto y +1,368 de pruebas; 5,029 efectivas (2,130 de producto)', 'Sprint de calidad: 3.7 líneas de prueba por línea nueva'],
              ['Número de defectos', 'Hallazgos de la revisión de acceso, del verificador y del uso', 'Revisión del PR y verificador de criterios',
               '2 hallados y 2 corregidos (el botón de compartir en PC y el error 500 sin propósito); siguen 5 abiertos de severidad baja', 'Ningún defecto alto abierto'],
              ['Edad de defectos', 'Días entre que se detecta y se cierra', 'Registro del sprint',
               'Corregidos: los 2 venían del Sprint 4 y se cerraron en este. Abiertos: de 9 a 16 días', 'Se escaparon por revisar solo en teléfono; ahora se revisa en los dos tamaños'],
              ['Adecuación funcional', 'Ítems con sus criterios y casos automatizados', 'JUnit 5, MockMvc y Selenium 4',
               '3 de 3 ítems; 15 de 18 casos (eran 4)', 'Faltan CP-07, 13 y 14, de la fase 2'],
              ['Seguridad', 'Altos abiertos, rutas que listan pacientes y datos ajenos en el HTML', 'Revisión de acceso y CP-09; OWASP ZAP en el Sprint 6',
               '0 altos, 0 rutas de búsqueda y 0 categorías ajenas', 'Falta el análisis dinámico'],
              ['Usabilidad', 'Pantallas revisadas en teléfono y en computadora', 'Teléfono real; Chrome a 375 y 1440 px',
               'Actividad probada en un teléfono real; el botón de compartir en PC, corregido', 'Se revisa en los dos tamaños'],
              ['Confiabilidad', 'Pruebas en verde en cada push', 'GitLab CI',
               '258 de 258 (eran 216); 10 de 12 pipelines en verde', 'Los dos en rojo fueron de configuración'],
              ['Mantenibilidad', 'Líneas efectivas por clase', 'Script de conteo', '47 clases, 45 líneas por clase',
               'Crece sin engordar las clases'],
              ['Eficiencia de rendimiento', 'Corte al revocar y duración del pipeline', 'Selenium (CP-11) y GitLab CI',
               'Corte en menos de 6 s; pipeline de 5 min 15 s', 'Cabe en cada cambio']],
             [1500, 2000, 1800, 2160, 1900]),
       vacio()]

# 3.6 Presupuesto -------------------------------------------------------
s5 += [H2('3.6 Presupuesto'),
       P('El presupuesto del proyecto es de ₦1,000,000 (₦1 = $1). En el Sprint 3 cobrábamos ₦10 la hora para todos y el '
         'presupuesto no tenía un plan. Desde el Sprint 4 cobramos como consultora, por rol, y lo repartimos por fases: '
         'el MVP académico (sprints 0 a 8) es la fase 1.'),
       tabla(['Concepto', 'Inicial (Sprint 3)', 'Refinado (Sprint 5)'],
             [['Costo por hora', '₦10 para todos', 'Consultoría por rol: Product Owner ₦120, Scrum Master ₦110, developer ₦100'],
              ['Horas facturadas', '339.5 (sprints 0 a 3)', '552.5 (sprints 0 a 5)'],
              ['Costo facturado', '₦3,395', '₦58,425, una media de ₦105.7 por hora'],
              ['Costo de la fase 1 (sprints 0 a 8)', 'Unos ₦9,000 (900 horas a ₦10)', 'Unos ₦91,400 proyectados, de ₦95,000'],
              ['Reparto', '₦1,000,000 sin repartir', 'Fase 1 ₦95,000; fase 2, preparación para producción, ₦425,000; fase 3, piloto, ₦380,000; reserva ₦100,000'],
              ['Consumido', '0.3 %', '5.8 % del total y 61.5 % de la fase 1']],
             [2000, 2700, 4660]),
       vacio(),
       tabla(['Rol', 'Horas (sprints 0 a 5)', 'Tarifa', 'Costo'],
             [['Product Owner', '108.0', '₦120', '₦12,960'],
              ['Scrum Master', '101.5', '₦110', '₦11,165'],
              ['Developers', '208.0', '₦100', '₦20,800'],
              ['Developer (QA)', '135.0', '₦100', '₦13,500']],
             [3360, 2200, 1600, 2200], total=['Total', '552.5', '', '₦58,425']),
       vacio(),
       P('El costo por historia sale de lo que costó cada punto: ₦47,750 de los sprints 2 a 5 entre 89 puntos, ₦536.5 por '
         'punto.'),
       tabla(['Historia del MVP', 'Puntos', 'Costo'],
             [['HU-01, HU-02, HU-13, HU-04, HU-11, HU-09 y HU-10', '5 cada una', '₦2,680 cada una'],
              ['HU-03 · Guardar un registro', '8', '₦4,290'],
              ['HU-07 · Autorizar', '8', '₦4,290'],
              ['HU-08 · Canjear y consultar, con la ampliación', '11', '₦5,900'],
              ['Base técnica: esqueleto, modelo, datos de prueba, pipeline y Selenium', '27', '₦14,490']],
             [5560, 1600, 2200], total=['Total construido (sprints 2 a 5)', '89', '₦47,750']),
       vacio(),
       P([('Costo del MVP y del Sprint 6: ', True),
          ('el Sprint 6 costará unos ₦11,000 (unas 105 horas para ZAP, corregir y eliminar y la ficha de emergencia), así que '
           'el MVP que se presenta en la segunda revisión cuesta unos ₦69,400. La fase 1 completa, hasta el Sprint 8, queda '
           'en unos ₦91,400: 3.8 % por debajo de lo presupuestado.', False)]),
       P([('Ajustes por los cambios del Review: ', True),
          ('cobrar a tarifa de consultoría llevó el costo de la fase 1 de unos ₦9,000 a unos ₦91,400. La suite de Selenium y el '
           'pipeline (13 puntos) suman unos ₦7,000, el 12 % de lo ejecutado, y el registro de cuenta (CR-14) sumó 5 '
           'puntos, unos ₦2,700.', False)])]

# 3.7 Evidencias de calidad ------------------------------------------------
casos = [
    ('CP-01', 'Inicio de sesión del paciente con credenciales válidas e inválidas', 'HU-01', 'Selenium', 'Automatizado, pasa'),
    ('CP-02', 'Abrir una cartilla ajena cambiando el identificador devuelve 404', 'HU-01', 'Servicios', 'Automatizado, pasa'),
    ('CP-03', 'Un profesional autenticado sin permiso no consulta ninguna cartilla', 'HU-02', 'Selenium', 'Automatizado, pasa'),
    ('CP-04', 'Carga de un registro con documento de prueba y campos mínimos', 'HU-03', 'Selenium', 'Automatizado, pasa'),
    ('CP-05', 'Un registro sin documento queda marcado y se muestra como autodeclarado', 'HU-03, HU-11', 'Selenium', 'Automatizado, pasa'),
    ('CP-06', 'Cartilla agrupada por categoría y ordenada por fecha', 'HU-04', 'Selenium', 'Automatizado, pasa'),
    ('CP-07', 'Eliminar un registro no borra los eventos de la bitácora', 'HU-05', 'Servicios', 'Pendiente (H8, Sprint 6)'),
    ('CP-08', 'Creación de permiso con alcance y vigencia', 'HU-07', 'Selenium', 'Automatizado, pasa'),
    ('CP-09', 'Canje del código y vista limitada al alcance autorizado', 'HU-08', 'Selenium', 'Automatizado, pasa'),
    ('CP-10', 'Categoría fuera del permiso se deniega, se explica y queda registrada', 'HU-08', 'Selenium', 'Automatizado, pasa'),
    ('CP-11', 'Permiso revocado deja de funcionar de inmediato y la consulta abierta se vacía sola', 'HU-09', 'Selenium', 'Automatizado, pasa'),
    ('CP-12', 'La bitácora no se puede editar desde la interfaz', 'HU-10', 'Selenium', 'Automatizado, pasa'),
    ('CP-13', 'Una ficha de emergencia vacía no expone ningún dato', 'HU-06', 'Servicios', 'Pendiente (H9, Sprint 6)'),
    ('CP-14', 'El acceso de emergencia exige motivo y genera notificación', 'HU-12', 'Selenium', 'Pendiente (H9)'),
    ('CP-15', 'Adivinar la dirección de un documento devuelve 404', 'HU-04, HU-11', 'Servicios', 'Automatizado, pasa'),
    ('CP-16', 'El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos', 'HU-07', 'Servicios', 'Automatizado, pasa'),
    ('CP-17', 'Registro de la paciente: cuenta creada, aviso, ingreso y cartilla vacía; los datos inválidos se nombran', 'HU-13', 'Selenium', 'Automatizado, pasa'),
    ('CP-18', 'La clave se guarda con BCrypt, la cédula repetida no se confirma y un profesional no puede registrarse', 'HU-13', 'Servicios', 'Automatizado, pasa'),
]
s5 += [H2('3.7 Evidencias de calidad'),
       P('Este es el sprint de la calidad: los casos de Selenium que esperaban desde el Sprint 2 quedaron automatizados, '
         'y además una prueba corre el recorrido de aceptación de punta a punta, que es el guion de la demostración.'),
       tabla(['Caso', 'Qué verifica', 'HU', 'Tipo', 'Estado'], [list(c) for c in casos], [900, 4160, 1200, 1100, 2000]),
       vacio(),
       P('La rama principal tiene 258 pruebas automáticas en verde: 229 de servicios y de la capa web (216 al cierre del '
         'Sprint 4) y 29 de Selenium. CP-09 se comprueba sobre el HTML tal como lo manda el servidor, y CP-11 verifica '
         'que la consulta se vacía sin que la página se recargue.')]

rs_estado = [
    ('RS-01', 'Implementado y probado (CP-01): sesión de 30 minutos e intentos fallidos registrados'),
    ('RS-02', 'Implementado y probado (CP-02)'),
    ('RS-03', 'Implementado y probado (CP-03): sin un código canjeado, el profesional no ve ninguna cartilla'),
    ('RS-04', 'Implementado y probado (CP-09): permiso, vigencia y alcance se validan en el servidor en cada carga'),
    ('RS-05', 'Implementado y probado (CP-09): lo no autorizado no viaja en el HTML'),
    ('RS-06', 'Implementado y probado (CP-08, CP-11): vence solo y se revoca con efecto inmediato'),
    ('RS-07', 'Implementado y probado (CP-12): la base rechaza cambiar la bitácora y la paciente la ve en Actividad'),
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

s5 += [H2('3.8 Evidencias de seguridad'), H2('3.8.1 Requerimientos de seguridad'),
       P('La columna de estado dice qué está construido al cierre del Sprint 5. Lo nuevo es que casi todo ya tiene una '
         'prueba de navegador que lo demuestra, y la bitácora es visible para la paciente.'),
       rs_tabla, vacio(),
       P('Ningún sistema puede garantizar ser invulnerable. Lo que buscamos es reducir la exposición, acotar el alcance de '
         'cada acceso y que el uso de los datos se pueda verificar.'),
       H2('3.8.2 Verificaciones realizadas y previstas'),
       P('Cada cambio pasó por la revisión de seguridad antes de integrarse. Ninguna bloqueó.'),
       tabla(['Entrega', 'Resultado', 'Hallazgos y qué se hizo'],
             [['H5, Actividad', 'Apto', 'Sin hallazgos: la paciente solo ve su bitácora, la vista solo lee y ningún método la cambia'],
              ['H6, Selenium y pipeline', 'Apto', 'Dos puntos de configuración, atendidos el mismo día: el token del espejo con permisos '
                                                  'mínimos, y el proyecto de GitLab privado y con sus pipelines cerrados'],
              ['Fuentes alojadas', 'Apto', 'Las fuentes se sirven sin sesión, como el resto de lo estático; esa ruta no expone '
                                           'plantillas ni documentos'],
              ['Arreglos de compartir', 'Apto', 'La validación sigue en el servidor y el permiso no se crea sin un propósito válido']],
             [2500, 1200, 5660]),
       vacio(),
       recuadro('OWASP ZAP todavía no se ejecuta: entra en el Sprint 6 (PB-16) como una etapa más del pipeline, en modo '
                'baseline scan contra la aplicación que levanta deploy-test, con el reporte como artefacto.'),
       vacio()]

s5 += [H2('3.9 Evidencias de DevOps'), H2('3.9.1 Modelo de datos'),
       P('El esquema no cambió: siguen las migraciones V1 y V2 de Flyway. Actividad lee la tabla bitacora, que existía '
         'desde el esquema inicial y solo admite inserciones.'),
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
       H2('3.9.2 Repositorio e integración continua'),
       P('El código vive en GitHub y cada rama se copia sola a un proyecto privado de GitLab, donde corre el pipeline '
         '(DEC-36). Cada ítem entra a la rama principal por pull request con un merge commit, revisado en persona.'),
       tabla(['Pull request', 'Contenido', 'Tipo'],
             [['#25', 'PB-12, PB-14 y PB-15: Actividad, suite Selenium, pipeline de GitLab y fuentes alojadas', 'H5 y H6'],
              ['#24', 'PB-09: botón Compartir en PC y compartir sin propósito', 'Arreglo de H3'],
              ['#22 y #23', 'Roles del equipo y presentación entregada del Sprint 1', 'Tareas varias']],
             [1600, 5960, 1800]),
       vacio(),
       tabla(['Etapa', 'Qué ejecuta', 'Duración'],
             [['build', 'Compilación del proyecto y de las pruebas con Maven', '32 s'],
              ['test', 'Las 229 pruebas de servicios y de la capa web', '53 s'],
              ['deploy-test', 'Arma el jar, lo levanta con un PostgreSQL desechable y comprueba que responde', '67 s'],
              ['e2e', 'Vuelve a levantar la aplicación y corre las 29 pruebas de Selenium en Chrome', '164 s'],
              ['security', 'OWASP ZAP contra la aplicación levantada (Sprint 6)', '—']],
             [1800, 6060, 1500]),
       vacio(),
       P('El pipeline corrió 12 veces en el sprint: los dos primeros fallaron mientras se configuraba GitLab (el primer '
         'envío a un proyecto vacío y la verificación de la cuenta) y los otros diez terminaron en verde. El último, el de '
         'la rama principal después de los merges, corrió las 258 pruebas sin fallas.'),
       recuadro('Evidencia del pipeline: el último de la rama principal, en el proyecto privado gitlab.com/grupo-axon/axon, '
                'terminó con build, test, deploy-test y e2e en verde y 258 pruebas sin fallas, en 5 minutos 15 segundos.'),
       vacio()]

s5 += [H2('3.10 Métricas del sprint'),
       tabla(['Métrica', 'Qué demuestra', 'Valor'],
             [['Requisitos funcionales especificados', 'Cobertura de la definición de requisitos', '17'],
              ['Requisitos no funcionales especificados', 'Atributos de calidad cubiertos según ISO 25010', '10'],
              ['Requerimientos de seguridad definidos', 'Alcance del eje de seguridad', '15'],
              ['Historias con criterios de aceptación', 'Base de la verificación', '13'],
              ['Requisitos con traza hasta un caso de prueba', 'Verificabilidad del conjunto', '17 de 17'],
              ['Casos de prueba definidos', 'Base de la evidencia de calidad', '18'],
              ['Cambios de requisitos registrados y justificados', 'Control de cambios aplicado', '15 (ninguno en este sprint)'],
              ['Ítems del backlog completados', 'Velocidad real del equipo', '3 de 3'],
              ['Puntos de historia completados', 'Base para proyectar los sprints restantes', '18 de 18'],
              ['Casos de prueba automatizados que pasan', 'Cobertura efectiva de calidad', '15 de 18'],
              ['Pruebas automáticas en verde', 'Red de seguridad del código', '258'],
              ['Pipelines en verde', 'Integración continua funcionando', '10 de 12'],
              ['Hallazgos de riesgo alto abiertos en OWASP ZAP', 'Estado de la evidencia de seguridad', 'Sin medir (Sprint 6)'],
              ['Decisiones registradas', 'Gestión trazable de lo que no estaba definido', '2 nuevas y 1 cumplida (36 en total)']],
             [4041, 3829, 1490]),
       vacio(),
       tabla(['Sprint', 'Comprometido', 'Completado', 'Nota'],
             [['Sprint 1', '—', '—', 'Reformulación de requisitos y prototipo; sin código'],
              ['Sprint 2', '73 (borrador)', '21', 'Base de la aplicación e ingreso de paciente y profesional'],
              ['Sprint 3', '26', '26', 'Cuenta, cartilla, visor, datos de prueba y carga de registros'],
              ['Sprint 4', '24', '24', 'Permisos, canje, consulta autorizada y solicitud de ampliación'],
              ['Sprint 5', '18', '18', 'Actividad, suite Selenium y pipeline en GitLab']],
             [1400, 1800, 1500, 4660]),
       vacio(),
       P('La velocidad promedio es de 22 puntos. Quedan 10 puntos de núcleo (corregir y eliminar, y OWASP ZAP) y 13 '
         'deseables (la ficha de emergencia y su apertura). Para el Sprint 6 proponemos 15 puntos, o 23 si se deciden '
         'P-01 y P-02 a tiempo para la apertura de emergencia.'),
       P('La métrica de producto que faltaba ya se puede leer: la Actividad de la paciente muestra cada consulta y cada '
         'denegación por alcance, con su fecha y el profesional.')]

s5 += [H2('3.11 Retrospectiva'),
       P('Hicimos la retrospectiva el 23 de octubre de 2026, después de la revisión.'),
       H2('3.11.1 Seguimiento de las acciones anteriores'),
       tabla(['#', 'Acción del Sprint 4', 'Estado al cierre del Sprint 5'],
             [['1', 'Anotar en el pull request quién lo revisó, antes del merge', 'En curso: los PR del sprint tienen la sección de revisión'],
              ['2', 'Empezar la suite de Selenium el primer día, con CP-08 a CP-11', 'En parte: empezó el segundo día, después de H5, y cubrió todos los casos de la fase 1'],
              ['3', 'Cerrar con la Product Owner P-07, P-18, P-19, P-20 y P-21', 'Abierta: siguen pendientes; en el sprint se cerraron P-09 y P-11'],
              ['4', 'Probar en un teléfono real cada hito que tenga pantalla', 'Hecha para H5: el equipo probó Actividad en un teléfono'],
              ['5', 'Guardar la evidencia de la revisión y la retrospectiva el mismo día', 'Hecha: las actas quedaron en el registro del sprint']],
             [600, 5160, 3600]),
       vacio(),
       H2('3.11.2 Qué hicimos'),
       P('Cumplimos el objetivo: la paciente ve en Actividad quién entró, qué vio y qué se le negó, y cada cambio pasa por un '
         'pipeline que corre todas las pruebas, Selenium incluido. Fueron 18 de 18 puntos.'),
       P('Automatizamos todos los casos de la fase 1, más CP-04 y el recorrido completo, y la suite corrió varias veces '
         'seguidas sin fallos. Resolvimos P-09 y P-11 y cumplimos la decisión de alojar las fuentes.'),
       H2('3.11.3 Qué nos costó'),
       P('Poner a andar GitLab: el proyecto vacío no aceptaba el primer envío del espejo, la cuenta tuvo que verificarse '
         'para usar los runners y cambiar la protección de la rama dio error. Fueron varias vueltas antes del primer pipeline '
         'en verde.'),
       P('Un error visual de H3, el botón Compartir en una computadora, llegó hasta este sprint porque en H3 se revisó en '
         'el teléfono y no en PC. La suite de Selenium deja datos en la base de desarrollo en cada corrida, y las decisiones '
         'que esperan a la Product Owner siguen abiertas otro sprint.'),
       H2('3.11.4 Qué haremos en el Sprint 6'),
       tabla(['#', 'Acción', 'Responsable'],
             [['1', 'Revisar cada pantalla nueva en PC y en teléfono antes de cerrar el hito', 'Hernán'],
              ['2', 'Anotar en cada pull request quién lo revisó', 'Hernán'],
              ['3', 'Cerrar P-07 y P-18 a P-21 antes de empezar H8', 'María y Tiphany'],
              ['4', 'Darle a la suite de Selenium una base de datos propia o limpiar sus datos al terminar', 'Hernán'],
              ['5', 'Guardar la evidencia de la revisión y la retrospectiva el mismo día', 'Tiphany']],
             [600, 6560, 2200]),
       vacio(),
       P('Compromiso propuesto para el Sprint 6, la segunda revisión: OWASP ZAP en el pipeline (PB-16), corregir y eliminar '
         'sin borrar la bitácora (PB-08) y la ficha de emergencia (PB-17), 15 puntos; la apertura de emergencia (PB-18) entra '
         'si se deciden P-01 y P-02.')]

riesgos = copy.deepcopy(T[30])
fijar_fila(filas(riesgos)[4], [None, None, 'Cuentas de prueba sembradas; verificación contra un registro oficial declarada como fase posterior'])
fijar_fila(filas(riesgos)[8], ['Con unos 22 puntos por sprint, el núcleo pendiente (10 puntos) cabe en el Sprint 6', 'Lo deseable puede quedar fuera',
                                'Orden de recorte declarado en 2.10 y recalibración en cada planificación'])
for vals in [
        ['La emergencia depende de dos decisiones abiertas (P-01, P-02)', 'La apertura de emergencia no llega a la segunda revisión', 'Llevarlas a la planificación del Sprint 6; si no se deciden, PB-18 sale primero'],
        ['Decisiones provisionales sin cerrar (P-07, P-15, P-18 a P-21)', 'Retrabajo si se decide distinto', 'Cada una está aplicada y registrada; se revisan con la Product Owner'],
        ['El pipeline depende de los runners de GitLab.com y de un token', 'Sin evidencia de integración si se cae o vence', 'Token con permisos mínimos y vencimiento; el pipeline también corre en local con Maven'],
        ['La suite de Selenium deja datos en la base de desarrollo', 'Pruebas que dependen de corridas anteriores', 'Base propia para la suite o limpieza al terminar (acción 4)']]:
    clonar_fila(riesgos, 8, vals)
s5 += [H2('3.12 Riesgos declarados'), riesgos, vacio()]

s5 += [H2('3.13 Ceremonias y evidencias de gestión'),
       P('Cada ceremonia con su fecha y su evidencia.'),
       tabla(['Ceremonia o artefacto', 'Fecha', 'Evidencia'],
             [['Planificación del sprint', '19/10/2026, 1 h', 'Acta en el registro del sprint'],
              ['Revisión del sprint', '23/10/2026, 1 h', 'Acta en el registro del sprint y pipeline de la rama principal en verde'],
              ['Retrospectiva', '23/10/2026, 45 min', 'Acta en el registro del sprint'],
              ['Tablero del sprint', '—', 'Tablero del proyecto en GitHub (axon-team)'],
              ['Registro de sesiones de trabajo', '20/10 y 21/10/2026', 'Sesiones registradas en el repositorio, con sus horas'],
              ['Pull requests del sprint', '—', 'Cuatro (3.9.2)']],
             [3200, 2900, 3260]),
       vacio()]

insertar_despues(ancla, s5)

# ---------------------------------------------------------------- 4. Herramientas

herr = T[31]
for vals in [['Repositorio', 'GitHub', 'Código, ramas, pull requests y revisión; copia pública al cierre de cada sprint'],
             ['Datos', 'Flyway', 'Migraciones versionadas del esquema de PostgreSQL'],
             ['Interfaz', 'Thymeleaf', 'Vistas renderizadas en el servidor, sin framework de frontend'],
             ['Asistencia', 'Claude Code', 'Agente de desarrollo con los procedimientos del repositorio: abrir sesión, cerrar hito, revisar criterios y acceso']]:
    clonar_fila(herr, 7, vals)

# ---------------------------------------------------------------- 5. Rúbrica

rub = T[32]
fijar_fila(filas(rub)[1], [None, None, 'Criterios de aceptación 2.9, historias corregidas 3.4, casos de prueba 3.7, indicadores 3.5.1, trazabilidad 2.11'])
fijar_fila(filas(rub)[2], [None, None, 'Requerimientos 3.8.1, verificaciones 3.8.2, requisitos no funcionales 2.7'])
fijar_fila(filas(rub)[3], [None, None, 'Backlog 2.10, compromiso 3.2, pipeline 3.9.2, métricas 3.10, retrospectiva 3.11, ceremonias 3.13'])
fijar_fila(filas(rub)[4], [None, None, 'Triple restricción 3.5, presupuesto 3.6, trazabilidad 2.11, control de cambios 2.12, decisiones 3.3.3, riesgos 3.12'])

# ---------------------------------------------------------------- 7. Reflexión final

reflexion = [
    'Lo más valioso de este sprint fue dejar de depender de que alguien se acuerde de probar. Hasta ahora cada hito se '
    'verificaba a mano antes de integrarse; ahora cada cambio pasa solo por 258 pruebas, y una de ellas recorre la app '
    'como lo haría la paciente con su doctora.',
    'Aprendimos a presentar el proyecto como consultores: con el alcance, el tiempo, los recursos y la calidad sobre la '
    'mesa, cada decisión de recortar o postergar tiene un número detrás. El presupuesto dejó de ser una cifra fija y pasó '
    'a ser algo que se proyecta y se ajusta.',
    'La Actividad cerró la idea con la que empezamos: si la paciente alimenta su cartilla, también tiene que poder ver '
    'quién la usó. Mostrarlo en la pantalla convence más que explicarlo.',
    'Lo que no hicimos también enseña. Un defecto visual de un sprint anterior llegó hasta aquí porque lo revisamos solo '
    'en el teléfono, y la configuración de GitLab nos costó más de lo previsto. En el Sprint 6 revisamos en los dos '
    'tamaños desde el principio.',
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
gl = copy.deepcopy(pg)
fijar_texto(gl, 'GitLab. (s. f.). GitLab CI/CD documentation. https://docs.gitlab.com/ci/')
pg.addprevious(gl)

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


d.core_properties.title = 'AXON · Sprint 5'
d.save(OUT)
print('listo:', OUT)
