# -*- coding: utf-8 -*-
"""Capturas del Sprint 5 en la app real: la Actividad que deja el recorrido de aceptación, y la app en una computadora.

La paciente comparte medicamentos y alergias, la doctora canjea y pide vacunas (se le niega), la paciente revoca y
abre Actividad: arriba quedan los cinco eventos. Después, Actividad y Compartir en 1440 px. Usa el Chrome instalado.
La app debe estar corriendo con los datos sintéticos de `dev`.

Uso: py capturar_sprint5.py <url base> <carpeta de salida>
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


def telefono(browser):
    return browser.new_context(viewport={'width': 375, 'height': 812}, device_scale_factor=2,
                               is_mobile=True, has_touch=True, locale='es-PA')


def entrar_paciente(page):
    page.goto(BASE + '/')
    page.fill('#cedula', '8-912-2043')
    page.fill('#clave', CLAVE)
    page.click('[data-testid=boton-entrar]')
    page.wait_for_url('**/cartilla')


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    ana = telefono(browser).new_page()
    pro_ctx = telefono(browser)
    pro = pro_ctx.new_page()

    entrar_paciente(ana)
    # Deja la lista limpia: revoca lo que haya quedado activo de otra corrida
    ana.goto(BASE + '/permisos')
    while ana.locator('[data-testid^=revocar-]').count():
        ana.locator('[data-testid^=revocar-]').first.click()
        ana.wait_for_selector('[data-testid=aviso-revocado]')

    # Comparte medicamentos y alergias por dos horas
    ana.goto(BASE + '/compartir')
    ana.click('[data-testid=categoria-medicamentos]')
    ana.click('[data-testid=vigencia-120]')
    ana.click('[data-testid=boton-generar-codigo]')
    ana.wait_for_selector('[data-testid=codigo-generado]')
    codigo = ana.get_attribute('[data-testid=codigo-generado]', 'data-codigo')
    print('código', codigo)

    # La doctora canjea y pide vacunas en otra pestaña, con la consulta abierta
    pro.goto(BASE + '/pro')
    pro.fill('#idoneidad', 'MED-4471')
    pro.fill('#clave', CLAVE)
    pro.click('[data-testid=boton-entrar]')
    pro.wait_for_url('**/pro/canjear')
    pro.fill('[data-testid=campo-codigo]', codigo)
    pro.click('[data-testid=boton-canjear]')
    pro.wait_for_selector('[data-testid=consulta]')
    pedir = pro.get_attribute('[data-testid=pedir-vacunas]', 'href')
    otra = pro_ctx.new_page()
    otra.goto(BASE + pedir)
    otra.wait_for_selector('[data-testid=alerta-fuera-de-alcance]')
    otra.close()

    # Ana revoca; la consulta de la doctora se vacía sola
    ana.goto(BASE + '/permisos')
    ana.locator('article[data-testid^=permiso-]', has_text=codigo).locator('[data-testid^=revocar-]').click()
    ana.wait_for_selector('[data-testid=aviso-revocado]')
    pro.wait_for_selector('[data-testid=consulta-cortada]:visible', timeout=15000)
    guardar(pro, '01-consulta-cortada.jpg')

    # Actividad: los cinco eventos arriba
    ana.goto(BASE + '/actividad')
    ana.wait_for_selector('[data-testid=lista-actividad]')
    guardar(ana, '02-actividad.jpg')

    # La misma app en una computadora
    pc = browser.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1, locale='es-PA').new_page()
    entrar_paciente(pc)
    pc.goto(BASE + '/actividad')
    pc.wait_for_selector('[data-testid=lista-actividad]')
    guardar(pc, '03-actividad-pc.jpg')
    pc.goto(BASE + '/compartir')
    pc.click('[data-testid=categoria-medicamentos]')
    pc.click('[data-testid=categoria-vacunas]')
    guardar(pc, '04-compartir-pc.jpg')

    browser.close()
