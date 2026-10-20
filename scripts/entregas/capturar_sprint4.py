# -*- coding: utf-8 -*-
"""Capturas del recorrido del Sprint 4 en la app real, en tamaño de teléfono (375 x 812, a 2x).

Compartir -> código -> canje -> consulta -> fuera del permiso -> revocar y ver que la consulta se vacía.
Usa el Chrome instalado. La app debe estar corriendo con los datos sintéticos de `dev`.

Uso: py capturar_sprint4.py <url base> <carpeta de salida>
"""
import io
import os
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

BASE, OUT = sys.argv[1].rstrip('/'), sys.argv[2]
CLAVE = 'axon1234'
os.makedirs(OUT, exist_ok=True)


def guardar(page, nombre, completa=False):
    png = page.screenshot(full_page=completa)
    Image.open(io.BytesIO(png)).convert('RGB').save(os.path.join(OUT, nombre), quality=85)
    print('captura', nombre)


def contexto(browser):
    return browser.new_context(viewport={'width': 375, 'height': 812}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='es-PA')


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    ana = contexto(browser).new_page()
    pro = contexto(browser).new_page()

    # La paciente entra y elige qué compartir
    ana.goto(BASE + '/')
    ana.fill('#cedula', '8-912-2043')
    ana.fill('#clave', CLAVE)
    ana.click('[data-testid=boton-entrar]')
    ana.wait_for_url('**/cartilla')

    # Deja la lista limpia: revoca lo que haya quedado activo de otra corrida
    ana.goto(BASE + '/permisos')
    while ana.locator('[data-testid^=revocar-]').count():
        ana.locator('[data-testid^=revocar-]').first.click()
        ana.wait_for_selector('[data-testid=aviso-revocado]')

    ana.goto(BASE + '/compartir')
    guardar(ana, '01-compartir.jpg')
    # Diagnósticos y Otros documentos: las categorías de Ana sin los registros «(prueba H7)»
    ana.click('[data-testid=categoria-diagnosticos]')
    ana.click('[data-testid=categoria-otros]')
    ana.click('[data-testid=vigencia-120]')
    ana.locator('[data-testid=queda-fuera]').scroll_into_view_if_needed()
    guardar(ana, '02-compartir-marcado.jpg')
    ana.click('[data-testid=boton-generar-codigo]')
    ana.wait_for_selector('[data-testid=codigo-generado]')
    codigo = ana.inner_text('[data-testid=codigo-generado]').strip().splitlines()[0]
    print('código', codigo)
    guardar(ana, '03-codigo.jpg')

    # La profesional entra y canjea
    pro.goto(BASE + '/pro')
    pro.fill('#idoneidad', 'MED-4471')
    pro.fill('#clave', CLAVE)
    pro.click('[data-testid=boton-entrar]')
    pro.wait_for_url('**/pro/canjear')
    pro.fill('[data-testid=campo-codigo]', 'ABC-234')
    pro.click('[data-testid=boton-canjear]')
    pro.wait_for_load_state()
    guardar(pro, '04-canje-invalido.jpg')
    pro.goto(BASE + '/pro/canjear')
    pro.fill('[data-testid=campo-codigo]', codigo.lower().replace('-', ''))
    guardar(pro, '05-canje.jpg')
    pro.click('[data-testid=boton-canjear]')
    pro.wait_for_selector('[data-testid=consulta]')
    guardar(pro, '06-consulta.jpg')
    guardar(pro, '07-consulta-completa.jpg', completa=True)

    # Un documento autorizado, dentro de la consulta
    abrir = pro.locator('[data-testid^=abrir-documento-]').first
    abrir.click()
    pro.wait_for_selector('[data-testid=visor-contenido]:not([hidden])')
    pro.wait_for_timeout(1500)
    pro.locator('[data-testid=visor-documento]').first.evaluate('e => e.scrollIntoView()')
    pro.evaluate('window.scrollBy(0, -260)')
    guardar(pro, '08-consulta-documento.jpg')

    # Lo que queda fuera del permiso
    pro.click('[data-testid=pedir-medicamentos]')
    pro.wait_for_selector('[data-testid=alerta-fuera-de-alcance]')
    guardar(pro, '09-fuera-del-permiso.jpg')
    pro.click('[data-testid=boton-solicitar-ampliacion]')
    pro.wait_for_selector('[data-testid=solicitud-enviada]')
    guardar(pro, '10-solicitud-enviada.jpg')
    pro.click('[data-testid=volver-a-lo-autorizado]')
    pro.wait_for_selector('[data-testid=consulta]')

    # La paciente revoca y la consulta se vacía sola
    ana.goto(BASE + '/permisos')
    guardar(ana, '11-permisos.jpg')
    ana.locator('article[data-testid^=permiso-]', has_text=codigo).locator('[data-testid^=revocar-]').click()
    ana.wait_for_selector('[data-testid=aviso-revocado]')
    guardar(ana, '12-revocado.jpg')
    pro.wait_for_selector('[data-testid=consulta-cortada]:visible', timeout=15000)
    guardar(pro, '13-consulta-cortada.jpg')
    pro.reload()
    pro.wait_for_selector('[data-testid=consulta-cortada]')
    guardar(pro, '14-consulta-recargada.jpg')

    browser.close()
