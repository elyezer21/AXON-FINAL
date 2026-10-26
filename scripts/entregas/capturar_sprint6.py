# -*- coding: utf-8 -*-
"""Capturas del Sprint 6 en la app real: corregir y eliminar (H8), la ficha de emergencia (H9) y el reporte de ZAP.

Usa una paciente sintética propia, Elena Vergara (`PE-16-2026`), para que la cartilla no muestre los registros que dejan
las pruebas en Ana. Si la cuenta no existe la crea, y si su cartilla está vacía le carga seis registros con los
documentos de `semilla/`. Después: un registro sin documento, corregirlo adjuntando el papel, confirmar la eliminación
de otro, Actividad con la eliminación, y la ficha en teléfono y en PC. Al final, el resumen del reporte de ZAP del
pipeline. Usa el Chrome instalado; la app debe estar corriendo con el perfil `dev`.

Uso: py capturar_sprint6.py <url base> <carpeta de salida> <zap-reporte.html>
"""
import io
import os
import pathlib
import tempfile
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

BASE, OUT, ZAP = sys.argv[1].rstrip('/'), sys.argv[2], sys.argv[3]
SEMILLA = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'main' / 'resources' / 'semilla'
CEDULA, NOMBRE, CLAVE = 'PE-16-2026', 'Elena Vergara', 'Vergara.2026'
CLAVE_PRO = 'axon1234'
os.makedirs(OUT, exist_ok=True)

# La nota de la alergia de Elena, con la misma marca que los documentos de semilla/ (RS-15). Se dibuja en HTML y se
# fotografía con el navegador; no se guarda en el repositorio.
NOTA = """<html><body style="margin:0;background:#e9e4da;display:flex;justify-content:center;padding:28px 0">
<div style="width:520px;background:#fbf8f2;font-family:Georgia,serif;color:#222;box-shadow:0 2px 8px #0003;position:relative">
<div style="background:#b3261e;color:#fff;font:bold 13px Arial;padding:7px 14px">DOCUMENTO SINTÉTICO · NO ES REAL</div>
<div style="padding:22px 26px 30px">
<div style="font-size:19px;font-weight:bold">Centro de Salud de Chilibre</div>
<div style="font:13px Arial;color:#555;border-bottom:1px solid #999;padding-bottom:8px">Nota de atención · alergia</div>
<p style="font:14px/1.7 Arial;margin:16px 0 0">Paciente: Elena Vergara<br>Cédula: {cedula}<br>Fecha: 20 de junio de 2019</p>
<p style="font:14px/1.7 Arial">Motivo: erupción y picazón en brazos y cuello después de la segunda dosis de amoxicilina.</p>
<p style="font:14px/1.7 Arial">Diagnóstico: alergia a la penicilina y derivados.<br>Indicación: evitar penicilinas.
Informar esta alergia en toda consulta.</p>
<p style="font:13px Arial;color:#555;margin-top:26px">Dra. M. Castillo · Medicina general</p></div>
<div style="position:absolute;top:210px;left:70px;transform:rotate(-28deg);font:bold 64px Arial;color:#b3261e44">SINTÉTICO</div>
</div></body></html>"""

# Categoría, título, fecha, institución y documento de semilla (o ninguno)
REGISTROS = [
    ('DIAGNOSTICOS', 'Hipertensión arterial', '2025-11-04', 'Policlínica J. J. Vallarino', None),
    ('MEDICAMENTOS', 'Losartán 50 mg', '2026-01-12', 'Clínica del Este', 'receta-losartan.pdf'),
    ('MEDICAMENTOS', 'Alergia a la penicilina', '2019-06-20', 'Centro de Salud de Chilibre', None),
    ('LABORATORIOS', 'Hemograma completo', '2026-08-27', 'Laboratorio Santa Ana', 'hemograma.pdf'),
    ('VACUNAS', 'Influenza, dosis anual', '2026-09-15', 'Policlínica Villa Esperanza', 'carne-vacunas.jpg'),
    ('OTROS', 'Constancia de atención', '2026-07-08', 'Clínica del Este', None),
]
SLUG = {'DIAGNOSTICOS': 'diagnosticos', 'MEDICAMENTOS': 'medicamentos', 'LABORATORIOS': 'laboratorios',
        'VACUNAS': 'vacunas', 'OTROS': 'otros'}


def guardar(page, nombre, completa=False):
    png = page.screenshot(full_page=completa)
    Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(OUT, nombre), quality=85)
    print('captura', nombre)


def entrar(page):
    page.goto(BASE + '/')
    page.fill('#cedula', CEDULA)
    page.fill('#clave', CLAVE)
    page.click('[data-testid=boton-entrar]')
    page.wait_for_url('**/cartilla')


def id_de(page, titulo):
    fila = page.locator('a[data-testid^=registro-]', has_text=titulo).first
    return fila.get_attribute('data-testid').split('-')[1]


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    tel = browser.new_context(viewport={'width': 375, 'height': 812}, device_scale_factor=2,
                              is_mobile=True, has_touch=True, locale='es-PA')
    p = tel.new_page()

    # La cuenta: si ya existe, el registro responde con el aviso neutro y se entra igual
    p.goto(BASE + '/registro')
    p.fill('#cedula', CEDULA)
    p.fill('#nombre', NOMBRE)
    p.fill('#clave', CLAVE)
    p.fill('#claveConfirmar', CLAVE)
    p.click('[data-testid=boton-crear-cuenta]')
    entrar(p)

    if p.locator('a[data-testid^=registro-]').count() == 0:
        for cat, titulo, fecha, inst, doc in REGISTROS:
            p.goto(BASE + '/cartilla/nuevo')
            if doc:
                p.set_input_files('#archivo', str(SEMILLA / doc))
            p.fill('#titulo', titulo)
            p.click(f'[data-testid=categoria-{SLUG[cat]}]')
            p.eval_on_selector('#fecha', '(el, v) => el.value = v', fecha)
            p.fill('#institucion', inst)
            p.click('[data-testid=boton-guardar]')
            p.wait_for_url('**/cartilla')
        print('cartilla cargada')
    p.goto(BASE + '/cartilla')

    # La nota de la alergia, como foto del papel
    nota = os.path.join(tempfile.mkdtemp(), 'nota-alergia.jpg')
    doc = browser.new_context(viewport={'width': 580, 'height': 600}, device_scale_factor=2).new_page()
    doc.set_content(NOTA.replace('{cedula}', CEDULA))
    Image.open(io.BytesIO(doc.screenshot(full_page=True))).convert('RGB').save(nota, quality=88)
    doc.close()

    # Antes de corregir, Elena comparte medicamentos con la Dra. Rivera, que lo revisa: así Actividad tiene historia
    if p.locator('a[data-testid^=registro-]', has_text='Constancia de atención').count():
        p.goto(BASE + '/compartir')
        p.click('[data-testid=categoria-medicamentos]')
        p.click('[data-testid=categoria-diagnosticos]')
        p.click('[data-testid=vigencia-120]')
        p.click('[data-testid=boton-generar-codigo]')
        p.wait_for_selector('[data-testid=codigo-generado]')
        codigo = p.get_attribute('[data-testid=codigo-generado]', 'data-codigo')
        pro = tel.browser.new_context(viewport={'width': 375, 'height': 812}, locale='es-PA').new_page()
        pro.goto(BASE + '/pro')
        pro.fill('#idoneidad', 'MED-4471')
        pro.fill('#clave', CLAVE_PRO)
        pro.click('[data-testid=boton-entrar]')
        pro.wait_for_url('**/pro/canjear')
        pro.fill('[data-testid=campo-codigo]', codigo)
        pro.click('[data-testid=boton-canjear]')
        pro.wait_for_selector('[data-testid=consulta]')
        pro.close()

    # H8: el registro sin documento, y corregirlo adjuntando la nota de la alergia
    p.goto(BASE + '/cartilla')
    alergia = id_de(p, 'Alergia a la penicilina')
    p.goto(f'{BASE}/cartilla/{alergia}')
    if p.locator('[data-testid=visor-sin-documento]').count():
        guardar(p, '01-registro-sin-documento.jpg')
        p.click('[data-testid=registro-adjuntar]')
        p.wait_for_url(f'**/cartilla/{alergia}/editar')
        p.set_input_files('#archivo', nota)
        p.wait_for_selector('[data-testid=documento-adjunto]:visible')
        p.wait_for_timeout(400)
        guardar(p, '02-corregir-con-papel.jpg')
        p.click('[data-testid=boton-guardar]')
        p.wait_for_url(f'**/cartilla/{alergia}')
        p.wait_for_selector('[data-testid=visor-documento][data-estado=listo]')
        guardar(p, '03-registro-con-documento.jpg')

    # Eliminar con confirmación
    p.goto(BASE + '/cartilla')
    if p.locator('a[data-testid^=registro-]', has_text='Constancia de atención').count():
        constancia = id_de(p, 'Constancia de atención')
        p.goto(f'{BASE}/cartilla/{constancia}?eliminar=')
        p.locator('[data-testid=confirmar-eliminar]').scroll_into_view_if_needed()
        p.evaluate('window.scrollBy(0, 120)')
        guardar(p, '04-confirmar-eliminar.jpg')
        p.click('[data-testid=boton-eliminar]')
        p.wait_for_url('**/cartilla')

    p.goto(BASE + '/actividad')
    p.wait_for_selector('[data-testid=lista-actividad]')
    guardar(p, '05-actividad-eliminacion.jpg')

    # H9: la ficha de emergencia, marcada y guardada
    p.goto(BASE + '/emergencia')
    for titulo in ('Hipertensión arterial', 'Losartán 50 mg', 'Alergia a la penicilina'):
        linea = p.locator('label[data-testid^=ficha-registro-]', has_text=titulo)
        if not linea.locator('input').is_checked():
            linea.click()
    p.click('[data-testid=boton-guardar-ficha]')
    p.wait_for_selector('[data-testid=aviso-ficha-guardada]')
    p.mouse.move(0, 0)
    guardar(p, '06-ficha-emergencia.jpg')

    pc_ctx = browser.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1, locale='es-PA')
    pc = pc_ctx.new_page()
    entrar(pc)
    pc.goto(BASE + '/emergencia')
    guardar(pc, '07-ficha-emergencia-pc.jpg')

    # El reporte de ZAP del pipeline, abierto en el navegador
    rep = browser.new_context(viewport={'width': 1280, 'height': 860}, device_scale_factor=1).new_page()
    rep.goto(pathlib.Path(ZAP).resolve().as_uri())
    guardar(rep, '08-reporte-zap.jpg')
    # Solo el resumen, para la presentación
    Image.open(os.path.join(OUT, '08-reporte-zap.jpg')).crop((0, 0, 920, 470)).save(
        os.path.join(OUT, '09-reporte-zap-resumen.jpg'), quality=90)

    os.remove(nota)
    browser.close()
