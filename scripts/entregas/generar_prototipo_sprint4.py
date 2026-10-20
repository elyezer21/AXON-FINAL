# -*- coding: utf-8 -*-
"""Documento del prototipo funcional al cierre del Sprint 4: capturas de la app y su explicación.

Uso: py generar_prototipo_sprint4.py <capturas> <salida.docx>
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

CAPS, OUT = sys.argv[1:3]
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
p('Recorrido por la aplicación al cierre del Sprint 4', size=12, align=WD_ALIGN_PARAGRAPH.CENTER, despues=80)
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
r = enc.add_run('AXON · Prototipo funcional · Sprint 4')
r.font.size, r.font.color.rgb = Pt(8), GRIS
pie = nueva.footer.paragraphs[0]
pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
pie._p.append(parse_xml('<w:fldSimple %s w:instr="PAGE"><w:r><w:rPr><w:sz w:val="16"/><w:color w:val="595959"/></w:rPr>'
                        '<w:t>2</w:t></w:r></w:fldSimple>' % nsdecls('w')))



# ---------------------------------------------------------------- 1. La paciente comparte

titulo('1. La paciente comparte su cartilla')
pantalla('01-compartir.jpg', 'Qué le vas a mostrar', [
    'Desde el botón central de la barra, Ana llega a Compartir. Cada categoría dice cuántos registros tiene, y ninguna '
    'viene marcada: lo que se comparte lo elige ella.'])
pantalla('02-compartir-marcado.jpg', 'Alcance, tiempo y propósito', [
    'Para esta consulta marca Diagnósticos y Otros documentos, elige 2 horas y el propósito.',
    'El resumen dice qué queda fuera y aclara que el médico no lo ve ni sabe que existe.'])
pantalla('03-codigo.jpg', 'Dicta este código', [
    'Al generar el permiso, Ana recibe un código de seis caracteres. No lleva I, O, 0, 1, 5 ni 8, para que no se '
    'confundan al dictarlo.',
    'Debajo ve lo que podrá ver el médico y cuánto le queda al permiso, que vence solo.'])

# ---------------------------------------------------------------- 2. El profesional canjea

titulo('2. La doctora canjea el código')
pantalla('04-canje-invalido.jpg', 'Un código que no existe', [
    'La Dra. Rivera entra con su número de idoneidad y solo encuentra el campo del código. No hay buscador ni lista de '
    'pacientes.',
    'Si el código no existe, el mensaje lo dice y recuerda qué caracteres no se usan. Cada fallo cuenta: con 10 en 15 '
    'minutos, esa cuenta no puede canjear por un rato.'])
pantalla('05-canje.jpg', 'Canjear', [
    'El código se acepta en minúsculas y sin el guion, como suele teclearlo alguien con prisa.'])
pantalla('06-consulta.jpg', 'Consulta autorizada', [
    'La doctora ve el nombre de la paciente, el propósito y el tiempo que le queda.',
    'Un aviso le recuerda que la cartilla tiene lo que la paciente registró y que no es un expediente completo.'])
pantalla('08-consulta-documento.jpg', 'El documento', [
    'Solo aparecen las dos categorías autorizadas. Lo demás no llega ni al HTML de la página.',
    'El documento se abre dentro de la consulta. Antes de servirlo, el servidor vuelve a revisar que el permiso siga '
    'vigente y que el registro esté en el alcance.'])

# ---------------------------------------------------------------- 3. Fuera del permiso

titulo('3. Lo que no está en el permiso')
pantalla('09-fuera-del-permiso.jpg', 'Fuera del alcance', [
    'Al final de la consulta hay un botón por cada categoría que no se compartió. Si la doctora pide Medicamentos, la '
    'aplicación se lo niega, le explica por qué y anota el intento en la actividad de la paciente.',
    'En un teléfono de este ancho el botón de abajo se sale de su recuadro. Lo corregimos en el Sprint 5.'])
pantalla('10-solicitud-enviada.jpg', 'Pedir que lo agregue', [
    'Desde ahí la doctora puede pedirle a la paciente que agregue esa categoría. La solicitud queda anotada para Ana, '
    'que decide desde su teléfono.'])

# ---------------------------------------------------------------- 4. Revocar

titulo('4. La paciente revoca')
pantalla('11-permisos.jpg', 'Quién puede ver tu cartilla', [
    'En Permisos, Ana ve cada código con su estado: activo con el tiempo que le queda, vencido o revocado. También ve '
    'quién lo canjeó y qué alcance tiene.'])
pantalla('12-revocado.jpg', 'Revocar ahora', [
    'Un toque corta el permiso, sin confirmación, porque cortar es lo urgente.',
    'El aviso aclara que lo que la doctora ya vio sigue anotado: revocar no borra el historial.'])
pantalla('13-consulta-cortada.jpg', 'La consulta se vacía', [
    'La doctora no tuvo que recargar. La consulta pregunta su estado cada 5 segundos y, al saber que el permiso se '
    'cortó, quita la cartilla de la pantalla.'])
pantalla('14-consulta-recargada.jpg', 'Si vuelve a entrar', [
    'Si recarga o vuelve por la misma dirección, el servidor ya no arma la cartilla: solo le ofrece canjear otro código.'])

d.core_properties.title = 'AXON · Prototipo funcional · Sprint 4'
d.core_properties.author = 'Equipo AXON'
d.save(OUT)
print('listo:', OUT, 'figuras:', n_fig[0])
