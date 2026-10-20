# -*- coding: utf-8 -*-
"""Factura de un sprint, en su propio archivo, con el formato de las facturas del equipo.

Toma como molde la factura 003 de `docs/entregas/sprint-2/factura/AXON_Facturas_Sprints_0-2.docx` y le pone los datos:
encabezado, partidas, horas por integrante, saldo del presupuesto, observación y nota.

Uso: py generar_factura.py <molde.docx> <factura_sprintN.json> <salida.docx>
El JSON de la factura dice número, fecha, sprint, estado, tarifa, saldo anterior, observación, nota, integrantes y
el archivo con las horas (partidas con las horas de cada integrante, como `horas_sprint3.json`).
"""
import copy
import json
import os
import sys

import docx
from docx.oxml.ns import qn

MOLDE, CONFIG, OUT = sys.argv[1:4]
cfg = json.load(open(CONFIG, encoding='utf-8'))
partidas = json.load(open(os.path.join(os.path.dirname(CONFIG), cfg['horas']), encoding='utf-8'))['partidas']
TARIFA = cfg['tarifa']

por_integrante = {nombre: 0.0 for nombre, _ in cfg['integrantes']}
for _, _, _, hs in partidas:
    for quien, horas_quien in hs.items():
        por_integrante[quien] += horas_quien
horas = sum(por_integrante.values())
importe = horas * TARIFA

d = docx.Document(MOLDE)
body = d.element.body


def h(x):
    return '%.1f' % x


def n(x):
    return '₦{:,.2f}'.format(x)


def texto(el):
    return ''.join(t.text or '' for t in el.iter(qn('w:t')))


def parrafo(prefijo):
    return next(p for p in body.iterchildren(qn('w:p')) if texto(p).startswith(prefijo))


def poner(p, nuevo):
    """Cambia el texto del párrafo. Si empieza con una etiqueta en su propia corrida («Observación:»), la conserva."""
    rs = [r for r in p.findall(qn('w:r')) if r.find(qn('w:t')) is not None]
    etiqueta = rs[0].find(qn('w:t')).text if rs else ''
    conserva = 1 if len(rs) > 1 and etiqueta.rstrip().endswith(':') and nuevo.startswith(etiqueta.strip()) else 0
    if conserva:
        nuevo = nuevo[len(etiqueta.strip()):].lstrip()
        nuevo = (' ' if not etiqueta.endswith(' ') else '') + nuevo
    destino = rs[conserva]
    for r in rs[conserva + 1:]:
        p.remove(r)
    for pe in p.findall(qn('w:proofErr')):
        p.remove(pe)
    t = destino.find(qn('w:t'))
    t.text = nuevo
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def reemplazar(p, viejo, nuevo):
    for t in p.iter(qn('w:t')):
        if t.text and viejo in t.text:
            t.text = t.text.replace(viejo, nuevo)
            return
    raise KeyError(viejo)


def filas(tbl):
    return tbl.findall(qn('w:tr'))


def fijar_fila(tr, valores):
    for tc, v in zip(tr.findall(qn('w:tc')), valores):
        if v is not None:
            poner(tc.find(qn('w:p')), v)


# Solo queda la factura 003, que sirve de molde: fuera el resumen y las facturas 001 y 002.
inicio = parrafo('FACTURA N.º 003')
for el in list(body.iterchildren()):
    if el is inicio:
        break
    body.remove(el)

poner(inicio, 'FACTURA N.º ' + cfg['numero'])
cab = parrafo('Fecha:')
reemplazar(cab, '1 de octubre de 2026', cfg['fecha'])
reemplazar(cab, 'Sprint 2, requisitos completos y prototipo (documento Sprint 1 v3)', cfg['sprint'])
reemplazar(cab, 'Entregado', cfg['estado'])

detalle, por_persona = [el for el in body.iterchildren(qn('w:tbl'))]
fs = filas(detalle)
molde, subtotal = fs[1], fs[-3]
for tr in fs[1:-3]:
    detalle.remove(tr)
for num, cat, act, hs in partidas:
    tr = copy.deepcopy(molde)
    hh = sum(hs.values())
    fijar_fila(tr, [str(num), act, cat, h(hh), n(hh * TARIFA)])
    subtotal.addprevious(tr)
fs = filas(detalle)
fijar_fila(fs[-3], ['Subtotal (%s horas a ₦%d c/u)' % (h(horas), TARIFA), n(importe)])
fijar_fila(fs[-2], [None, n(0)])
fijar_fila(fs[-1], [None, n(importe)])

for tr in filas(por_persona)[1:-1]:
    quien = texto(tr.findall(qn('w:tc'))[0])
    fijar_fila(tr, [None, None, h(por_integrante[quien]), n(por_integrante[quien] * TARIFA)])
fijar_fila(filas(por_persona)[-1], [None, None, h(horas), n(importe)])

presupuesto = parrafo('Presupuesto:')
poner(presupuesto, 'Presupuesto: teníamos %s y con esta factura quedan %s.'
      % (n(cfg['saldo_antes']), n(cfg['saldo_antes'] - importe)))
obs = parrafo('Observación:')
poner(obs, cfg['observacion'])
if cfg.get('nota'):
    # La nota se lleva el espacio grande que separa del «Aprobado por»; la observación queda como un párrafo más.
    nota = copy.deepcopy(obs)
    poner(nota, cfg['nota'])
    obs.addnext(nota)
    obs.replace(obs.find(qn('w:pPr')), copy.deepcopy(presupuesto.find(qn('w:pPr'))))

d.core_properties.title = 'AXON · Factura N.º %s' % cfg['numero']
d.save(OUT)
print('listo:', OUT, '|', h(horas), 'horas,', n(importe), '| saldo:', n(cfg['saldo_antes'] - importe))
