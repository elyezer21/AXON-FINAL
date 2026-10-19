# -*- coding: utf-8 -*-
"""Documento del prototipo funcional al cierre del Sprint 3: capturas de la app y su explicación.

Uso: py generar_prototipo.py <capturas> <logo.png> <salida.docx>
"""
import os
import sys

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

CAPS, LOGO, OUT = sys.argv[1:4]
GRIS = RGBColor(0x59, 0x59, 0x59)
NEGRO = RGBColor(0x1A, 0x1A, 0x1A)

d = docx.Document()
sec = d.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = Inches(1)
sec.top_margin = sec.bottom_margin = Inches(0.9)

normal = d.styles['Normal']
normal.font.name = 'Arial'
normal.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
normal.font.size = Pt(10.5)
normal.font.color.rgb = NEGRO
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15


def p(texto='', size=None, bold=False, italic=False, color=None, align=None, antes=None, despues=None):
    par = d.add_paragraph()
    if texto:
        r = par.add_run(texto)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
    if align is not None:
        par.alignment = align
    if antes is not None:
        par.paragraph_format.space_before = Pt(antes)
    if despues is not None:
        par.paragraph_format.space_after = Pt(despues)
    return par


def titulo(texto):
    par = p(texto, size=13, bold=True, antes=14, despues=6)
    par.paragraph_format.keep_with_next = True
    return par


def sin_bordes(tabla):
    tblPr = tabla._tbl.tblPr
    tblPr.append(parse_xml('<w:tblBorders %s><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
                           '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>' % nsdecls('w')))


def no_partir(fila):
    trPr = fila._tr.get_or_add_trPr()
    trPr.append(parse_xml('<w:cantSplit %s/>' % nsdecls('w')))


n_fig = [0]


def pantalla(archivo, nombre, parrafos, ancho=1.75):
    """Una fila: la captura con su pie a la izquierda y la explicación a la derecha."""
    n_fig[0] += 1
    t = d.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    sin_bordes(t)
    no_partir(t.rows[0])
    izq, der = t.rows[0].cells
    izq.width, der.width = Inches(2.25), Inches(4.25)
    pi = izq.paragraphs[0]
    pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pi.paragraph_format.space_after = Pt(2)
    pi.add_run().add_picture(os.path.join(CAPS, archivo), width=Inches(ancho))
    primero = True
    for texto in parrafos:
        par = der.paragraphs[0] if primero else der.add_paragraph()
        if primero:
            r = par.add_run(nombre)
            r.bold = True
            par.paragraph_format.space_before = Pt(10)
            par = der.add_paragraph()
            primero = False
        par.add_run(texto)
    p('', despues=4)


# ---------------------------------------------------------------- portada

p('', antes=150)
p('AXON', size=30, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, despues=0)
p('Cartilla médica digital controlada por el paciente', size=12, color=GRIS, align=WD_ALIGN_PARAGRAPH.CENTER, despues=40)
p('Prototipo funcional', size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, despues=4)
p('Recorrido por la aplicación al cierre del Sprint 3', size=12, align=WD_ALIGN_PARAGRAPH.CENTER, despues=80)
for linea in ['Universidad Tecnológica de Panamá',
              'Facultad de Ingeniería de Sistemas Computacionales',
              'Tópicos Especiales I · Grupo 1SF142',
              'Caso 4: Historias clínicas dispersas']:
    p(linea, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER, despues=2)

# ---------------------------------------------------------------- encabezado y pie, desde la segunda sección

nueva = d.add_section(WD_SECTION.NEW_PAGE)
nueva.header.is_linked_to_previous = False
nueva.footer.is_linked_to_previous = False
d.sections[0].header.is_linked_to_previous = False
enc = nueva.header.paragraphs[0]
enc.alignment = WD_ALIGN_PARAGRAPH.RIGHT
r = enc.add_run('AXON · Prototipo funcional · Sprint 3')
r.font.size, r.font.color.rgb = Pt(8), GRIS
pie = nueva.footer.paragraphs[0]
pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
pie._p.append(parse_xml('<w:fldSimple %s w:instr="PAGE"><w:r><w:rPr><w:sz w:val="16"/><w:color w:val="595959"/></w:rPr>'
                        '<w:t>2</w:t></w:r></w:fldSimple>' % nsdecls('w')))


# ---------------------------------------------------------------- 1. Entrar y crear la cuenta

titulo('1. Entrar y crear la cuenta')
pantalla('00-ingreso.jpg', 'Ingreso', [
    'Es la primera pantalla. Arriba, en una frase, para qué sirve AXON; abajo, el ingreso con cédula y clave.',
    'Quien todavía no tiene cuenta usa el botón Registrarme, que está debajo del de Entrar.'])
pantalla('01-registro.jpg', 'Crear la cuenta', [
    'La paciente crea su cuenta con su cédula, su nombre y una clave que escribe dos veces.',
    'Si deja algo vacío, el aviso dice exactamente qué falta, en lugar del típico «campos obligatorios». La revisión la '
    'hace el servidor, no solo el navegador.',
    'La cédula acepta todos los formatos panameños, también los de extranjeros y naturalizados, y no importa si se '
    'escribe en mayúsculas o minúsculas.'])
pantalla('09-cuenta-creada.jpg', 'Cuenta creada', [
    'Crear la cuenta no deja la sesión abierta. La aplicación vuelve al ingreso con un aviso de que la cuenta está lista, '
    'y la paciente entra con los datos que acaba de escoger.'])
pantalla('10-cartilla-vacia.jpg', 'Cartilla vacía', [
    'Es lo primero que ve una cuenta nueva. No hay tutorial ni texto largo: solo la invitación a guardar el primer papel '
    'y el botón para hacerlo.',
    'Una cuenta nueva no ve nada de otras pacientes; su cartilla empieza en cero.'])

# ---------------------------------------------------------------- 2. La cartilla

titulo('2. La cartilla')
pantalla('11-cartilla-lucia.jpg', 'Cartilla con registros', [
    'Con algunos registros guardados, la cartilla se ordena sola por tipo: diagnósticos y antecedentes, medicamentos y '
    'alergias, laboratorios y estudios, vacunas y otros documentos. Dentro de cada grupo va primero lo más reciente.',
    'Cada registro dice de cuándo es, dónde se lo dieron y si tiene el papel adjunto. «Con documento» lleva borde '
    'continuo y «Lo dijo la paciente» borde punteado, para que se distingan aunque se imprima en blanco y negro. Esa '
    'diferencia es la que después le importa al médico.'])
p('En una computadora la misma página se acomoda distinto: la navegación pasa a la izquierda y los grupos se ordenan en '
  'columnas. No hay una versión aparte para escritorio.').paragraph_format.keep_with_next = True
img = d.add_paragraph()
img.alignment = WD_ALIGN_PARAGRAPH.CENTER
img.paragraph_format.keep_with_next = True
img.add_run().add_picture(os.path.join(CAPS, '20-cartilla-escritorio.jpg'), width=Inches(6.0))
pie_e = p('', align=WD_ALIGN_PARAGRAPH.CENTER)
r = pie_e.add_run('La cartilla en una computadora')
r.italic, r.font.size, r.font.color.rgb = True, Pt(8.5), GRIS

# ---------------------------------------------------------------- 3. Abrir un registro

titulo('3. Abrir un registro')
pantalla('12-detalle-foto-lucia.jpg', 'Registro con foto', [
    'Al tocar un registro se abre su detalle, con el papel arriba y en grande.',
    'La imagen se carga dentro de la sesión de la paciente. No tiene un enlace propio que alguien pueda copiar, reenviar '
    'o adivinar cambiando un número.'])
pantalla('13-detalle-abajo-lucia.jpg', 'Datos del registro', [
    'Debajo del papel van los datos: categoría, fecha, institución y procedencia.',
    'Los botones Corregir y Eliminar ya tienen su lugar en la pantalla, pero todavía no funcionan; se construyen en un '
    'sprint posterior.'])
pantalla('03-detalle-pdf.jpg', 'Registro con PDF', [
    'Cuando el documento es un PDF se muestra en el mismo marco, con el visor del navegador, y los datos del registro '
    'siguen debajo.',
    'Esta captura es de Ana Cedeño, la otra paciente de prueba, que ya tenía resultados de laboratorio en PDF.'])
pantalla('14-sin-documento-lucia.jpg', 'Registro sin documento', [
    'Si la paciente no adjuntó nada, el espacio del papel lo dice: lo escribió ella y el médico lo verá marcado así.',
    'El botón para fotografiar el papel después todavía está deshabilitado.'])

# ---------------------------------------------------------------- 4. Agregar un registro

titulo('4. Agregar un registro')
pantalla('15-agregar-lucia.jpg', 'Nuevo registro', [
    'Se llega desde el botón Agregar un registro de la cartilla. Lo primero es el papel: un toque abre la cámara del '
    'teléfono.',
    'Debajo está la opción de subir otro archivo, sea una foto de la galería o un PDF, con los formatos aceptados y el '
    'tamaño máximo a la vista. Adjuntar algo es opcional.'])
pantalla('16-faltan-lucia.jpg', 'Lo que falta', [
    'Si se intenta guardar sin completar, no se guarda nada. Arriba del formulario aparece la lista de lo que falta, en '
    'el mismo orden que los campos y dicho con palabras que entiende cualquiera.'])
pantalla('17-foto-lucia.jpg', 'Foto tomada', [
    'Con la foto tomada aparece una vista previa para revisar que el papel salió completo y se lee. Si no, Quitar la '
    'descarta y se puede tomar otra.'])
pantalla('18-guardar-lucia.jpg', 'Guardar con documento', [
    'Se escoge qué es entre las cinco categorías, la fecha que aparece en el papel y dónde se lo dieron.',
    'El botón cambia según haya documento o no: aquí dice Guardar con documento, y sin foto diría Guardar sin documento.'])
pantalla('19-guardado-lucia.jpg', 'Registro guardado', [
    'Al guardar, la paciente vuelve a su cartilla y el registro nuevo ya aparece en su grupo, con la etiqueta de que tiene '
    'documento.'])

# ---------------------------------------------------------------- 5. El profesional

titulo('5. El lado del profesional')
pantalla('22-pro-ingreso.jpg', 'Ingreso profesional', [
    'El profesional entra por una puerta distinta, con su número de idoneidad. La pantalla es oscura a propósito, para '
    'que nadie confunda las dos entradas.',
    'Desde aquí ya se aclara que tener cuenta no da acceso a ninguna cartilla: el acceso lo abre la paciente con un '
    'código.'])
pantalla('23-pro-canjear.jpg', 'Canjear un código', [
    'Después de entrar, el profesional solo encuentra un campo para el código que le dicte la paciente. No hay buscador '
    'ni lista de pacientes.',
    'El canje todavía no funciona; es lo siguiente que vamos a construir.'])
pantalla('24-pro-sin-acceso.jpg', 'Sin acceso', [
    'Si un profesional con la sesión abierta escribe la dirección de una cartilla, la aplicación no se la muestra.'])

# ---------------------------------------------------------------- 6. Lo que falta

titulo('6. Lo que todavía no funciona')
pantalla('21-compartir-pendiente.jpg', 'Una sección pendiente', [
    'Compartir, Permisos, Emergencia y Actividad ya están en la barra de navegación. Al abrirlas, la aplicación avisa '
    'que esa parte todavía no está conectada.'])
p('Al probar en teléfono notamos un detalle para corregir: en la barra del profesional el nombre se corta, como se ve '
  'en la pantalla de canje. Lo arreglamos junto con el canje.')

d.core_properties.title = 'AXON · Prototipo funcional · Sprint 3'
d.core_properties.author = 'Equipo AXON'
d.save(OUT)
print('listo:', OUT, 'figuras:', n_fig[0])
