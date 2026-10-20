# -*- coding: utf-8 -*-
"""Genera el documento de entrega del Sprint 2 a partir del docx del Sprint 1 (v3).

Se escribió el 19 de octubre, después del Sprint 3: el documento refleja el estado al cierre del Sprint 2 (sin lo que
trajeron CR-15 ni las decisiones DEC-17 en adelante). Las utilidades son las mismas de generar_sprint3.py.

Uso: py generar_sprint2.py <sprint1.docx> <salida.docx> <carpeta de capturas>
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


def tabla_capturas(a, b=None):
    """Dos capturas de teléfono con su leyenda, como las tablas del prototipo del Sprint 1. Sin b, la fila lleva una."""
    def leyenda(codigo, titulo, desc):
        return ('<w:tc><w:tcPr><w:tcW w:w="1872" w:type="dxa"/></w:tcPr>'
                '<w:p><w:pPr><w:spacing w:before="80" w:after="20"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(codigo, sz=17, color='6A6A6A') + '</w:p>'
                '<w:p><w:pPr><w:spacing w:after="80"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(titulo, bold=True, sz=20) + '</w:p>'
                '<w:p><w:pPr><w:spacing w:after="80"/><w:rPr><w:lang w:val="es-PA"/></w:rPr></w:pPr>' + corrida(desc, sz=18, color='333333') + '</w:p></w:tc>')
    imagen = '<w:tc><w:tcPr><w:tcW w:w="2808" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:spacing w:before="80" w:after="80"/></w:pPr></w:p></w:tc>'
    xml = ('<w:tbl ' + W + '><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:jc w:val="center"/><w:tblLayout w:type="fixed"/>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           '<w:tblGrid><w:gridCol w:w="2808"/><w:gridCol w:w="1872"/><w:gridCol w:w="2808"/><w:gridCol w:w="1872"/></w:tblGrid>'
           '<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>' + imagen + leyenda(*a[1:]) + imagen
           + (leyenda(*b[1:]) if b else leyenda('', '', '')) + '</w:tr></w:tbl>')
    tbl = parse_xml(xml)
    tcs = tbl.findall('.//' + qn('w:tc'))
    for tc, item in ((tcs[0], a), (tcs[2], b)):
        if item is None:
            continue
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

fijar_fila(filas(T[0])[3], [None, 'Sprint 2'])
fijar_fila(filas(T[0])[4], [None, 'Semana del 28 de septiembre al 2 de octubre de 2026'])
fijar_texto(parrafo('El equipo pasó de seis a cinco'),
            'El equipo trabaja con cinco integrantes desde el Sprint 1 y mantiene los roles de la tabla. En el Sprint 2 '
            'empezó el desarrollo de la aplicación: se trabajó en sesiones conjuntas, con una sola cuenta del repositorio, '
            'y cada pull request se revisó en persona antes de integrarlo. Cada ítem del backlog conserva su responsable '
            '(sección 2.10).')

# ---------------------------------------------------------------- 2. Bases del proyecto

fijar_texto(parrafo('Esta sección reemplaza las bases'),
            'Las bases se reformularon en el Sprint 1, tras la retroalimentación de la revisión del Sprint 0, y se '
            'mantienen. Desde entonces solo cambian mediante un cambio de requisitos registrado: en el Sprint 2 se '
            'registraron dos (CR-13 y CR-14, sección 2.12), y esta versión ya los incorpora.')
fijar_fila(filas(T[2])[1], ['Registro de cuenta e inicio de sesión del paciente (CR-14)', None])
fijar_fila(filas(T[5])[4], [None, None, 'Instrumento en el Anexo A. Aplicación: _______'])

# 2.6 RF-17, 2.8 épicas y 2.9 HU-13 (CR-14)
clonar_fila(T[6], 16, ['RF-17', 'Permitir al paciente crear su cuenta con cédula, nombre y clave, sin abrir sesión al crearla',
                       'N-01 (CR-14)', 'HU-13'])
fijar_fila(filas(T[8])[1], [None, None, 'HU-01, HU-02, HU-13'])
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

# 2.10 Backlog: estado al cierre del Sprint 2
estados = {
    'PB-01': 'Hecho (S2)', 'PB-02': 'Hecho, falta Selenium (S2)', 'PB-03': 'Hecho, falta Selenium (S2)',
    'PB-04': 'Hecho (S2)', 'PB-05': 'Planificado (S3)', 'PB-06': 'Planificado (S3)', 'PB-07': 'Planificado (S3)',
    'PB-08': 'Pendiente', 'PB-09': 'Pendiente', 'PB-10': 'Pendiente', 'PB-11': 'Pendiente', 'PB-12': 'Pendiente',
    'PB-13': 'En curso: faltan los archivos de ejemplo', 'PB-14': 'En curso: falta el pipeline', 'PB-15': 'Pendiente',
    'PB-16': 'Pendiente (fase 2)',
}
backlog = T[10]
for tr in filas(backlog)[1:]:
    pb = texto(celdas(tr)[0])
    if pb in estados:
        fijar_celda(celdas(tr)[5], estados[pb])
clonar_fila(backlog, 16, ['PB-20', 'Registro de cuenta del paciente (CR-14)', 'HU-13, RF-17', '5', 'Equipo',
                          'Planificado (S3)'], antes_de=len(filas(backlog)) - 1)
fijar_celda(celdas(filas(backlog)[-1])[3], '96')
fijar_anchos(backlog, [850, 3350, 1250, 600, 1410, 1900])
fijar_texto(parrafo('El backlog suma 107 puntos'),
            'El backlog suma 112 puntos, de los cuales 96 son núcleo: el cambio CR-14 agregó PB-20, el registro de cuenta '
            'del paciente, con 5 puntos provisionales. El trabajo de interfaz se repartió entre cuatro integrantes en lugar '
            'de concentrarse en el Scrum Master, que tiene dedicación parcial por su rol de facilitación. La vista '
            'profesional y la de permisos se asignaron al responsable de seguridad porque son la cara visible de la lógica '
            'de canje, alcance y bitácora que él construye.')
fijar_texto(parrafo('Las estimaciones son preliminares'),
            'La columna de estado refleja el cierre del Sprint 2; entre paréntesis, el sprint en que se hizo o al que está '
            'planificado. «Hecho, falta Selenium» significa que el ítem está integrado en la rama principal y verificado '
            'con sus pruebas de servicios, y que su caso de Selenium se automatiza cuando exista la suite, en el hito H6. '
            'Las estimaciones siguen siendo preliminares hasta que se registre la sesión de Planning Poker (_______).')

# 2.11 Trazabilidad (CR-13 y CR-14)
traz = T[12]
for tr in filas(traz)[1:]:
    rf = texto(celdas(tr)[1])
    nuevo_v = {'RF-07': 'CP-08 y CP-16', 'RF-13': 'CP-05 y CP-15'}.get(rf)
    if nuevo_v:
        fijar_celda(celdas(tr)[4], nuevo_v)
clonar_fila(traz, 16, ['N-01 (CR-14)', 'RF-17', 'HU-13', 'PB-20', 'CP-17 y CP-18'])
fijar_texto(parrafo('Permite responder en un momento'),
            'Permite responder en un momento de dónde salió cada requisito y cómo se demuestra que se cumple. En el '
            'Sprint 2 se agregó la fila de RF-17 (CR-14), y la verificación de RF-07 y RF-13 suma los casos CP-16 y CP-15 '
            '(CR-13).')

# 2.12 Cambios
fijar_texto(parrafo('El proyecto modificó su base de requisitos'),
            'Cada cambio a un requisito, una historia, un criterio o un caso de prueba se registra con su motivo y su '
            'impacto, para que sea trazable y evaluable y no parezca una reescritura sin motivo. CR-01 a CR-12 son del '
            'Sprint 1; CR-13 y CR-14, del Sprint 2.')
cambios = T[13]
clonar_fila(cambios, 12, ['CR-13', 'Se agregan dos casos de prueba de servicios: CP-15, adivinar la dirección de un documento devuelve 404, y CP-16, el generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos',
                          'RS-13 y RNF-06 se verificaban solo por inspección; al detallar los hitos se vio que ambos se pueden automatizar',
                          'Matriz: RS-13 con CP-15 y RNF-06 con CP-16. Los casos definidos pasan de 14 a 16'])
clonar_fila(cambios, 12, ['CR-14', 'Se agrega el registro de cuenta del paciente: HU-13, RF-17, PB-20, el hito H1b y los casos CP-17 y CP-18. El profesional sigue sin registro',
                          'El Sprint 1 lo dejó fuera y las cuentas eran sembradas; sin él nadie puede probar la aplicación con un usuario propio (DEC-16)',
                          'Matriz: RF-17, HU-13, CP-17 y CP-18. Las historias pasan de 12 a 13, los casos de 16 a 18 y el núcleo de 91 a 96 puntos'])

# 2.13 Glosario
glos = T[14]
for termino, definicion in [
        ('Incremento', 'Lo que un sprint deja funcionando e integrado en la rama principal, demostrable en la revisión'),
        ('Definición de Hecho', 'Condiciones que un ítem del backlog cumple antes de considerarse terminado (sección 3.3.2)'),
        ('Velocidad', 'Puntos de historia completados en un sprint; se usa para proyectar los siguientes'),
        ('Pull request', 'Solicitud para integrar una rama a la rama principal, revisada por otra persona antes de aceptarla'),
        ('Migración', 'Script versionado que crea o cambia el esquema de la base de datos; Flyway los aplica en orden')]:
    clonar_fila(glos, 13, [termino, definicion])

# ---------------------------------------------------------------- 3. Sprint 2 (reemplaza la sección del Sprint 1)

inicio = parrafo('3. Sprint 1')
fin = parrafo('4. Herramientas')
quitar, el = [], inicio
while el is not fin:
    quitar.append(el)
    el = el.getnext()
ancla = inicio.getprevious()
for el in quitar:
    body.remove(el)

s2 = []
s2 += [H1('3. Sprint 2'), H2('3.1 Objetivo del sprint'),
       P([('Objetivo: ', True), ('cimientos e identidad. La paciente y el profesional entran a la aplicación, cada uno '
                                'solo a lo suyo, sobre una base con persistencia y control de acceso.', False)]),
       P('El prototipo de 20 pantallas, presentado con el documento del Sprint 1 (versión 3), fue el punto de partida. '
         'Sobre él se construyó la aplicación real: el esqueleto con Spring Boot, el modelo de datos en PostgreSQL, el '
         'ingreso de los dos roles y el diseño aplicado a las pantallas. Sin esa base nadie del equipo podía trabajar en '
         'paralelo, así que fue lo primero.')]

s2 += [H2('3.2 Planificación y compromiso'),
       P('El borrador del compromiso salió de la retrospectiva del Sprint 1 y sumaba 73 puntos en doce ítems: 68 más '
         'PB-20, que entró con el cambio CR-14. Para una semana y sin una velocidad conocida era demasiado, y se propuso '
         'recortarlo a 24 puntos con los cimientos primero. La planificación que lo decidiera no quedó registrada, así que '
         'la tabla muestra el borrador con el estado de cada ítem al cierre.'),
       tabla(['ID', 'Ítem', 'Est.', 'Responsable', 'Estado al cierre'],
             [['PB-01', 'Base Spring Boot, navegación de cinco módulos y roles', '3', 'María', 'Hecho'],
              ['PB-04', 'Modelo de datos y persistencia en PostgreSQL', '8', 'Justine', 'Hecho'],
              ['PB-02', 'Autenticación del paciente', '5', 'Justine', 'Hecho, falta Selenium'],
              ['PB-03', 'Autenticación del profesional', '5', 'Hernán', 'Hecho, falta Selenium'],
              ['PB-20', 'Registro de cuenta del paciente (CR-14)', '5', 'Equipo', 'Pasa al Sprint 3'],
              ['PB-07', 'Vista de la cartilla agrupada por categoría', '5', 'María', 'Pasa al Sprint 3'],
              ['PB-05', 'Carga de registro con documento, imagen o PDF', '8', 'María', 'Pasa al Sprint 3'],
              ['PB-09', 'Creación de permiso granular y temporal', '8', 'Justine', 'No iniciado'],
              ['PB-10', 'Canje y vista profesional autorizada', '8', 'Hernán', 'No iniciado'],
              ['PB-14', 'Repositorio y pipeline de compilación y pruebas', '5', 'Hernán', 'En curso: falta el pipeline'],
              ['PB-16', 'Etapa de análisis dinámico con OWASP ZAP', '5', 'Hernán', 'No iniciado'],
              ['PB-15', 'Selenium: CP-01, CP-04 y CP-06', '8', 'Andrés', 'No iniciado']],
             [900, 3960, 700, 1500, 2300], total=['', 'Comprometido en el borrador y completado', '73', '', '21 (4 ítems)']),
       vacio(),
       P('Se completaron cuatro ítems y 21 puntos: es la primera velocidad medida del equipo. Además se adelantó parte de '
         'PB-13: la aplicación siembra en desarrollo los datos sintéticos de la especificación, sin los archivos de '
         'ejemplo, que siguen pendientes (DEC-15).')]

s2 += [H2('3.3 Incremento entregado'),
       P('Los cuatro ítems quedaron integrados en la rama principal por un solo pull request, con su verificación en '
         'verde. Lo que se puede hacer ahora, por hito:'),
       tabla(['Hito', 'Qué queda funcionando', 'Ítems', 'PR'],
             [['H0', 'La aplicación con Spring Boot 3.5 y Java 21. El esquema se crea con migraciones de Flyway en '
                     'PostgreSQL 17, y el diseño v4 está aplicado a todas las pantallas, con la navegación de cinco módulos.', 'PB-01, PB-04', '#5'],
              ['H1', 'La paciente entra con su cédula y su clave, y el profesional con su idoneidad y su clave, por dos '
                     'puertas separadas: cada rol entra solo a lo suyo. La paciente ve su cartilla real, agrupada por '
                     'categoría. Los intentos fallidos quedan guardados.', 'PB-02, PB-03, PB-04', '#5'],
              ['—', 'El repositorio privado y su copia pública, ganchos que rechazan commits firmados por herramientas o de '
                    'otro autor, la guía de instalación y los acuerdos de trabajo del equipo.', 'PB-14 (en curso)', '#1 a #4']],
             [900, 6060, 1300, 1100]),
       vacio(),
       H2('3.3.1 La aplicación en el teléfono'),
       P('Capturas de la aplicación al cierre del Sprint 2, en tamaño de teléfono y con los datos sintéticos del proyecto. '
         'Las pantallas siguen el prototipo, pero ahora detrás de cada una hay sesión, base de datos y reglas de acceso.'),
       tabla_capturas(('01-ingreso.jpg', 'HU-01', 'Ingreso de la paciente',
                       'Entra con su cédula y su clave. La portada resume lo que promete el producto: nadie abre su cartilla sin su código.'),
                      ('02-registrarme-aviso.jpg', 'DEC-12', 'Registrarme',
                       'Las cuentas de esta versión vienen sembradas, y el botón avisa que el registro está fuera del alcance. CR-14 lo cambia para el Sprint 3.')),
       vacio(),
       tabla_capturas(('03-cartilla-diagnosticos.jpg', 'HU-04', 'La cartilla',
                       'Al entrar, la paciente ve sus registros agrupados por categoría, cada uno marcado con documento o como dicho por ella.'),
                      ('04-modulo-pendiente.jpg', 'RF-01', 'Cinco módulos',
                       'La barra inferior ya lleva a los cinco módulos. Los que aún no tienen lógica lo dicen y nombran el hito que los conecta.')),
       vacio(),
       tabla_capturas(('05-pro-ingreso.jpg', 'HU-02', 'Ingreso del profesional',
                       'Entra con su idoneidad y su clave. La pantalla aclara que tener cuenta no le da acceso a ninguna cartilla.'),
                      ('06-pro-canjear.jpg', 'HU-08', 'Canjear un código',
                       'Es lo único que ve el profesional al entrar: no hay buscador ni lista de pacientes. El canje se conecta en el hito H4.')),
       vacio(),
       tabla_capturas(('07-pro-sin-acceso.jpg', 'RS-03', 'Sin acceso',
                       'Si el profesional intenta abrir una ruta de la paciente, recibe esta página y no ve ningún dato.')),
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
       P('La condición 3 tiene una excepción declarada: los casos de tipo Selenium se automatizan cuando exista la suite, '
         'en el hito H6. PB-02 y PB-03 quedaron integrados y verificados con pruebas de la capa web, y su caso de Selenium '
         'sigue pendiente.'),
       H2('3.3.3 Decisiones del sprint'),
       P('Cada vez que el equipo eligió entre alternativas o interpretó algo que la especificación no definía, lo registró '
         'como decisión, con lo que se descartó. En el Sprint 2 se tomaron diez:'),
       tabla(['ID', 'Decisión', 'Por qué'],
             [['DEC-07', 'Todo el equipo y el pipeline usan PostgreSQL 17', 'La guía pedía la 16 sin motivo; la 17 tiene soporte hasta 2029'],
              ['DEC-08', 'La copia pública del repositorio lleva solo la descripción de la aplicación y el código', 'La especificación y el diseño exponen el proceso y los datos de prueba'],
              ['DEC-09', 'El diseño v4 es la guía visual de la aplicación', 'El equipo entregó un diseño nuevo que reemplaza la paleta y las capturas anteriores'],
              ['DEC-10', 'Fuentes e iconos se cargan desde un solo fragmento y se alojan en la aplicación antes de H6', 'No depender de terceros en la prueba de seguridad ni en una demostración sin internet'],
              ['DEC-11', 'Los identificadores de prueba siguen la especificación de interfaz, no los del diseño', 'Los casos de prueba ya dependen de esos nombres'],
              ['DEC-12', 'El registro de cuentas queda fuera del alcance y «Registrarme» lo avisa', 'No había historia ni criterios para registrarse, y un ingreso sin ninguna pista parecía un hueco'],
              ['DEC-13', 'Los códigos usan solo un alfabeto sin caracteres que se confundan', 'Se dictan en voz alta: el 8 se confunde con la B y el 5 con la S'],
              ['DEC-14', 'Los intentos fallidos de ingreso van a una tabla propia, de solo inserción', 'Un intento fallido puede no corresponder a ninguna paciente, y la bitácora es por paciente'],
              ['DEC-15', 'Los datos de prueba se siembran sin archivos; los archivos de ejemplo son de PB-13', 'No pisar el trabajo de PB-13 ni frenar el ingreso'],
              ['DEC-16', 'La paciente sí puede crear su cuenta (reemplaza DEC-12 para la paciente)', 'Sin registro, nadie puede probar la aplicación con un usuario propio (CR-14)']],
             [1000, 4180, 4180]),
       vacio(),
       P('Quedan abiertas, con responsable, P-11, P-12 y P-15: cómo se conecta el repositorio de GitHub con GitLab CI, '
         'cómo se protege la rama principal y las reglas del formulario de registro.')]

casos = [
    ('CP-01', 'Inicio de sesión del paciente con credenciales válidas e inválidas', 'HU-01', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-02', 'Abrir una cartilla ajena cambiando el identificador devuelve 404', 'HU-01', 'Servicios', 'Pendiente (H2)'),
    ('CP-03', 'Un profesional autenticado sin permiso no consulta ninguna cartilla', 'HU-02', 'Selenium', 'Falta Selenium (H6)'),
    ('CP-04', 'Carga de un registro con documento de prueba y campos mínimos', 'HU-03', 'Selenium', 'Pendiente (H7)'),
    ('CP-05', 'Un registro sin documento queda marcado y se muestra como autodeclarado', 'HU-03, HU-11', 'Selenium', 'Pendiente (H7)'),
    ('CP-06', 'Cartilla agrupada por categoría y ordenada por fecha', 'HU-04', 'Selenium', 'Pendiente (H2)'),
    ('CP-07', 'Eliminar un registro no borra los eventos de la bitácora', 'HU-05', 'Servicios', 'Pendiente (H8)'),
    ('CP-08', 'Creación de permiso con alcance y vigencia', 'HU-07', 'Selenium', 'Pendiente (H3)'),
    ('CP-09', 'Canje del código y vista limitada al alcance autorizado', 'HU-08', 'Selenium', 'Pendiente (H4)'),
    ('CP-10', 'Categoría fuera del permiso se deniega, se explica y queda registrada', 'HU-08', 'Selenium', 'Pendiente (H4)'),
    ('CP-11', 'Permiso revocado deja de funcionar de inmediato', 'HU-09', 'Selenium', 'Pendiente (H3, H4)'),
    ('CP-12', 'La bitácora no se puede editar desde la interfaz', 'HU-10', 'Selenium', 'Pendiente (H5)'),
    ('CP-13', 'Una ficha de emergencia vacía no expone ningún dato', 'HU-06', 'Servicios', 'Pendiente (H9)'),
    ('CP-14', 'El acceso de emergencia exige motivo y genera notificación', 'HU-12', 'Selenium', 'Pendiente (H9)'),
    ('CP-15', 'Adivinar la dirección de un documento devuelve 404', 'HU-04, HU-11', 'Servicios', 'Pendiente (H2)'),
    ('CP-16', 'El generador nunca produce I, O, 0, 1, 5 ni 8 en diez mil códigos', 'HU-07', 'Servicios', 'Pendiente (H3)'),
    ('CP-17', 'Registro de la paciente: cuenta creada, aviso, ingreso y cartilla vacía; los datos inválidos se nombran', 'HU-13', 'Selenium', 'Pendiente (H1b)'),
    ('CP-18', 'La clave se guarda con BCrypt, la cédula repetida no se confirma y un profesional no puede registrarse', 'HU-13', 'Servicios', 'Pendiente (H1b)'),
]
s2 += [H2('3.4 Evidencias de calidad'),
       P('La estrategia no cambia: Selenium para los recorridos de usuario y pruebas de la capa de servicios para lo que no '
         'se observa desde el navegador. En el Sprint 2 se agregaron cuatro casos (CR-13 y CR-14).'),
       tabla(['Caso', 'Qué verifica', 'HU', 'Tipo', 'Estado'], [list(c) for c in casos], [760, 4300, 1200, 1100, 2000]),
       vacio(),
       P('Al cierre, la rama principal tiene 26 pruebas automáticas en verde: las reglas de acceso de cada rol (sin sesión '
         'se vuelve al ingreso, la paciente no entra a lo del profesional ni el profesional a lo de la paciente, y los '
         'formularios exigen la protección contra falsificación de peticiones), el registro de los intentos fallidos y el '
         'sembrado, que solo corre contra una base local. Todavía ningún caso de prueba está automatizado como tal: CP-01 '
         'y CP-03 esperan la suite de Selenium, y mientras tanto los cubren estas pruebas de la capa web.')]

rs_estado = [
    ('RS-01', 'Implementado: sesión de 30 minutos e intentos fallidos registrados'),
    ('RS-02', 'Pendiente (H2): hoy la paciente solo ve su propia cartilla'),
    ('RS-03', 'Implementado y probado: el profesional no entra a ninguna ruta del paciente'),
    ('RS-04', 'Pendiente (H3, H4)'),
    ('RS-05', 'Aplicado en lo construido: el filtrado ocurre en el servidor'),
    ('RS-06', 'Pendiente (H3)'),
    ('RS-07', 'En el esquema: tabla de solo inserción, sin rutas de edición; se construye en H5'),
    ('RS-08', 'Pendiente (H9)'),
    ('RS-09', 'Pendiente (H9)'),
    ('RS-10', 'Pendiente: depende del despliegue (H10)'),
    ('RS-11', 'Implementado: BCrypt'),
    ('RS-12', 'Implementado en las rutas existentes'),
    ('RS-13', 'Pendiente (H2)'),
    ('RS-14', 'Cumplido: no existe ninguna ruta de búsqueda'),
    ('RS-15', 'Cumplido: datos sintéticos de la especificación'),
]
rs_tabla = copy.deepcopy(T[23])
for tr, (rid, est) in zip(filas(rs_tabla)[1:], rs_estado):
    assert texto(celdas(tr)[0]) == rid
    fijar_celda(celdas(tr)[3], est)
fijar_anchos(rs_tabla, [850, 3700, 1900, 2910])

s2 += [H2('3.5 Evidencias de seguridad'), H2('3.5.1 Requerimientos de seguridad'),
       P('La información queda bajo custodia del sistema, lo que convierte al operador en responsable del tratamiento de '
         'datos sensibles conforme a la Ley 81 de 2019. La columna de estado dice qué está construido y probado al cierre '
         'del Sprint 2.'),
       rs_tabla, vacio(),
       P('Se declara de forma expresa que ningún sistema puede garantizar ser invulnerable. Lo que el diseño busca es reducir '
         'la exposición, acotar el alcance de cada acceso y hacer verificable el uso de los datos.'),
       H2('3.5.2 Verificaciones realizadas y previstas'),
       P('Antes de integrar el esqueleto y el ingreso, el cambio pasó por una revisión de seguridad contra la regla de '
         'acceso y los requerimientos anteriores. Un hallazgo que bloquea se corrige antes de integrar; los demás se '
         'corrigen o se dejan registrados como deuda.'),
       tabla(['Entrega', 'Resultado', 'Hallazgos y qué se hizo'],
             [['H0 y H1, esqueleto e ingreso', 'Apto', 'Ninguno que bloquee. Quedan registrados para el despliegue: la cookie '
               'de sesión solo por HTTPS, quitar el permiso de vaciar las tablas de solo inserción, un tope a los intentos '
               'fallidos y validar en el servidor el largo de lo que se escribe']],
             [2500, 1200, 5660]),
       vacio(),
       recuadro('OWASP ZAP todavía no se ejecuta: entra con PB-16, en modo baseline scan contra el ambiente desplegado, y se '
                'complementa con exploración manual mediante su proxy desde el hito H4. Revisará rutas protegidas sin sesión, '
                'una cartilla ajena cambiando el identificador, un código vencido o revocado, documentos por dirección '
                'predecible y categorías fuera del alcance.'),
       vacio()]

s2 += [H2('3.6 Evidencias de DevOps'), H2('3.6.1 Modelo de datos'),
       P('La persistencia usa PostgreSQL 17 y el esquema se versiona con migraciones de Flyway: V1, el esquema inicial, y '
         'V2, los intentos fallidos (DEC-14). El modelo se organiza en torno al paciente y no en torno a la institución.'),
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
       P('La aplicación siembra los datos de prueba al arrancar en el perfil de desarrollo, solo contra una base local y '
         'solo si está vacía: una paciente, dos profesionales y siete registros. Los documentos se siembran solo como '
         'datos, sin archivo, hasta que PB-13 traiga los archivos de ejemplo (DEC-15).'),
       recuadro('Evidencia de base de datos: _______ (captura de las tablas en PostgreSQL)'),
       vacio(),
       H2('3.6.2 Repositorio e integración continua'),
       P('El código vive en un repositorio privado en GitHub; al cierre de cada sprint se publica una copia pública, sin '
         'historial ni archivos internos del equipo (DEC-08). Nadie trabaja directo en la rama principal: cada ítem va en '
         'su rama, se integra por pull request y entra con un merge commit. Dos ganchos de git rechazan los commits con '
         'líneas de atribución de herramientas o con otro autor.'),
       tabla(['Pull request', 'Qué integra', 'Integrado'],
             [['#1', 'Guía de instalación corregida, con PostgreSQL 17 (DEC-07)', '28/09/2026'],
              ['#2', 'README del equipo separado del README público', '28/09/2026'],
              ['#3', 'Acuerdos de trabajo del equipo', '28/09/2026'],
              ['#4', 'Reglas del proyecto en un solo archivo, válido para cualquier herramienta de IA', '28/09/2026'],
              ['#5', 'PB-01 a PB-04: esqueleto, ingreso de paciente y profesional y navegación con el diseño v4', '28/09/2026']],
             [1600, 5960, 1800]),
       vacio(),
       P('Los cuatro primeros son tareas de organización, que no son ítems del backlog y no cuentan en la velocidad.'),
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

s2 += [H2('3.7 Métricas del sprint'),
       tabla(['Métrica', 'Qué demuestra', 'Valor'],
             [['Requisitos funcionales especificados', 'Cobertura de la definición de requisitos', '17'],
              ['Requisitos no funcionales especificados', 'Atributos de calidad cubiertos según ISO 25010', '10'],
              ['Requerimientos de seguridad definidos', 'Alcance del eje de seguridad', '15'],
              ['Historias con criterios de aceptación', 'Base de la verificación', '13'],
              ['Requisitos con traza hasta un caso de prueba', 'Verificabilidad del conjunto', '17 de 17'],
              ['Casos de prueba definidos', 'Base de la evidencia de calidad', '18'],
              ['Cambios de requisitos registrados y justificados', 'Control de cambios aplicado', '14 (2 en este sprint)'],
              ['Ítems del backlog completados', 'Velocidad real del equipo', '4 de 12 del borrador'],
              ['Puntos de historia completados', 'Base para proyectar los sprints restantes', '21 de 73'],
              ['Casos de prueba automatizados que pasan', 'Cobertura efectiva de calidad', '0 de 18'],
              ['Pruebas automáticas en verde', 'Red de seguridad del código', '26'],
              ['Hallazgos de riesgo alto abiertos en OWASP ZAP', 'Estado de la evidencia de seguridad', 'Sin medir (H10)'],
              ['Hallazgos de la revisión de seguridad que bloquean', 'Seguridad en el desarrollo', '0 (4 registrados para el despliegue)'],
              ['Decisiones registradas', 'Gestión trazable de lo que no estaba definido', '10 (16 en total)']],
             [4041, 3829, 1490]),
       vacio(),
       tabla(['Sprint', 'Comprometido', 'Completado', 'Nota'],
             [['Sprint 1', '—', '—', 'Reformulación de requisitos y prototipo; sin código'],
              ['Sprint 2', '73 (borrador)', '21', 'Base de la aplicación e ingreso de paciente y profesional']],
             [1400, 1800, 1500, 4660]),
       vacio(),
       P('La primera velocidad medida es de 21 puntos, menos de un tercio del borrador. Quedan 75 puntos de núcleo: a esta '
         'velocidad son unos cuatro sprints, más 16 deseables. El compromiso del Sprint 3 tiene que partir de esta cifra y '
         'no de lo que el equipo quisiera terminar.'),
       P('Las métricas de producto previstas en el Sprint 1 (tiempo desde el canje hasta ver el resumen, proporción de '
         'accesos de emergencia y consultas denegadas por alcance) dependen del canje y de la bitácora, y se empiezan a medir '
         'cuando existan.')]

s2 += [H2('3.8 Retrospectiva'),
       P('La retrospectiva del Sprint 2 no quedó registrada en su momento. Esta sección la reconstruye a partir de lo que '
         'quedó en el repositorio, y el equipo debe confirmarla.'),
       H2('3.8.1 Seguimiento de las acciones anteriores'),
       tabla(['#', 'Acción', 'Estado al cierre del Sprint 2'],
             [['1', 'Validar con la docente el enfoque reformulado y la regla de acceso de emergencia', '_______'],
              ['2', 'Realizar la sesión de Planning Poker y registrar la evidencia', '_______'],
              ['3', 'Aplicar la encuesta del Anexo A', '_______'],
              ['4', 'Construir la carga de registros y la vista de la cartilla', 'La cartilla ya muestra los registros; el resto pasa al Sprint 3'],
              ['5', 'Implementar la creación de permisos con alcance y vigencia', 'No iniciado'],
              ['6', 'Construir el canje y la vista profesional autorizada', 'No iniciado; la pantalla de canje ya existe, sin lógica'],
              ['7', 'Automatizar los casos CP-01, CP-04 y CP-06', 'Pendiente: la suite de Selenium no está montada'],
              ['8', 'Incorporar el arranque del ambiente y OWASP ZAP al pipeline', 'Pendiente (H6 y H10; P-11)'],
              ['9', 'Medir la velocidad real y recalibrar el compromiso', 'Medida: 21 puntos']],
             [600, 5160, 3600]),
       vacio(),
       H2('3.8.2 Qué hicimos'),
       P('La aplicación existe: la paciente y el profesional entran por puertas separadas, cada uno solo a lo suyo, y la '
         'paciente ve su cartilla real. La regla del proyecto ya se cumple en lo construido: tener cuenta de profesional no '
         'abre ninguna ruta de la paciente, y eso está probado.'),
       P('También quedó armado el modo de trabajo: repositorio privado con copia pública, una rama por ítem, pull requests '
         'revisados en persona, ganchos que impiden firmar commits con herramientas y decisiones registradas con lo que se '
         'descartó. El diseño v4 se adoptó con una decisión y quedó aplicado en todas las pantallas.'),
       H2('3.8.3 Qué nos costó'),
       P('El borrador del compromiso prometía casi todo el núcleo en una semana, y se terminó menos de un tercio. Faltó una '
         'planificación registrada que lo recortara antes de empezar.'),
       P('Al probar el ingreso apareció un hueco que el prototipo escondía: no había forma de crear una cuenta. Se resolvió '
         'con un cambio de requisitos (CR-14) y no improvisando, pero llegó al final del sprint y pasó al siguiente.'),
       P('Selenium y el pipeline no empezaron, y las ceremonias y la retrospectiva del sprint no quedaron registradas.'),
       H2('3.8.4 Qué haremos en el Sprint 3'),
       tabla(['#', 'Acción', 'Responsable'],
             [['1', 'Comprometernos según la velocidad medida, alrededor de 21 puntos', 'María'],
              ['2', 'Construir primero el registro de cuenta de la paciente (CR-14)', 'Equipo'],
              ['3', 'Traer los archivos de ejemplo sintéticos para que la cartilla abra documentos', 'Andrés'],
              ['4', 'Registrar la planificación, la revisión y la retrospectiva con fecha y evidencia', 'Scrum Master'],
              ['5', 'Decidir cómo se conecta GitHub con GitLab CI (P-11)', 'Hernán']],
             [600, 6560, 2200]),
       vacio()]

riesgos = copy.deepcopy(T[30])
fijar_fila(filas(riesgos)[4], [None, None, 'Cuentas de prueba sembradas; verificación contra un registro oficial declarada como fase posterior'])
fijar_fila(filas(riesgos)[8], ['Con 21 puntos por sprint, el núcleo pendiente (75 puntos) toma unos cuatro sprints', 'Lo deseable puede quedar fuera',
                                'Orden de recorte declarado en 2.10 y recalibración en cada planificación'])
for vals in [
        ['El borrador de compromiso (73 puntos) triplica la velocidad medida', 'Promesas que no se cumplen en la revisión', 'Comprometer el Sprint 3 a partir de los 21 puntos medidos'],
        ['La suite de Selenium y el pipeline no han empezado', 'La evidencia de calidad llega tarde', 'Montar la suite en el hito H6'],
        ['El pipeline evaluado (GitLab CI) no está conectado al repositorio en GitHub', 'Falta la evidencia del pipeline', 'Decidir P-11 antes del hito H6']]:
    clonar_fila(riesgos, 8, vals)
s2 += [H2('3.9 Riesgos declarados'), riesgos, vacio()]

s2 += [H2('3.10 Ceremonias y evidencias de gestión'),
       P('Las ceremonias del sprint se registran con su fecha y una evidencia. Lo que el repositorio no muestra queda marcado '
         'para que el equipo lo complete.'),
       tabla(['Ceremonia o artefacto', 'Fecha', 'Evidencia'],
             [['Planificación del sprint', '_______', '_______'],
              ['Revisión del sprint', '_______', 'Se presentó el prototipo de 20 pantallas con el documento del Sprint 1 (versión 3)'],
              ['Retrospectiva', '_______', '_______'],
              ['Tablero del sprint', '—', '_______'],
              ['Registro de sesiones de trabajo', '24/09 y 28/09/2026', 'Dos sesiones registradas en el repositorio'],
              ['Pull requests del sprint', '28/09/2026', 'Uno de ítems del backlog y cuatro de organización (3.6.2)']],
             [3200, 2900, 3260]),
       vacio()]

insertar_despues(ancla, s2)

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
    'La lección de este sprint fue que los cimientos no se ven, pero deciden todo lo demás. El borrador del compromiso '
    'prometía cartilla, permisos, canje y pipeline en una semana; lo que de verdad se terminó fue la base: el esqueleto, el '
    'modelo de datos y el ingreso de los dos roles. Sin esa base nadie del equipo podía trabajar en paralelo, y por eso fue '
    'lo primero.',
    'Separar a la paciente y al profesional en dos puertas desde el principio hizo que la regla del proyecto se cumpliera '
    'antes de que existieran los permisos: un profesional con cuenta no entra a ninguna ruta de la paciente, y está probado. '
    'Es más fácil empezar cerrado y abrir con permiso que tapar huecos cuando el sistema ya creció.',
    'Pasar del prototipo a la aplicación real mostró lo que el prototipo escondía. Un ingreso sin forma de crear la cuenta '
    'parecía un error a quien lo probaba, y eso se resolvió con un cambio de requisitos registrado en lugar de agregarlo a '
    'escondidas. Lo mismo con el diseño v4: se adoptó con una decisión y se dejó dicho qué parte de la especificación '
    'quedaba desactualizada.',
    'Y medir la primera velocidad, 21 puntos frente a 73 prometidos, fue incómodo pero necesario. Es el dato que faltaba '
    'para comprometernos con honestidad, y fuera del aula es lo que separa un plan de una lista de deseos.',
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

d.core_properties.title = 'AXON · Sprint 2'
d.save(OUT)
print('listo:', OUT)
