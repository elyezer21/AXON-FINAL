# -*- coding: utf-8 -*-
"""Factura de un sprint, en su propio archivo, con el formato de las facturas del equipo.

Las horas salen del Registro de horas del Excel de costos (la única fuente de datos); el formato, de
`molde_factura.docx` (la factura 003 tal como se entregó). Se llenan el encabezado, las partidas, las horas por
integrante, el saldo del presupuesto, la observación y la nota.

Uso: py generar_factura.py <molde_factura.docx> <factura_sprintN.json> <salida.docx>

El JSON dice: numero, fecha, sprint, estado, observacion, nota, integrantes ([nombre, rol]), costos (ruta al Excel,
relativa al JSON) y registro (el nombre del sprint en el Registro de horas, «Sprint N»). La tarifa de cada integrante
sale de la columna Tarifa de Parámetros (la de su rol), y el saldo, de lo facturado en los sprints anteriores.
"""
import copy
import json
import os
import sys
import warnings
from collections import OrderedDict

import docx
import openpyxl
from docx.oxml.ns import qn

MOLDE, CONFIG, OUT = sys.argv[1:4]
cfg = json.load(open(CONFIG, encoding='utf-8'))

# ---------------------------------------------------------------- horas y tarifas, desde el Excel
warnings.simplefilter('ignore')  # openpyxl avisa que no lee las validaciones; solo se lee, nunca se guarda
libro = openpyxl.load_workbook(os.path.join(os.path.dirname(CONFIG), cfg['costos']), read_only=True)
param = libro['Parámetros']
TARIFA = {fila[0]: fila[4] for fila in param.iter_rows(min_row=11, max_row=16, values_only=True) if fila[0]}
PRESUPUESTO = param['B7'].value
# Los sprints, de la fila 19 hasta «Categoría de costo» (6 filas en el Excel original, 10 desde el Sprint 6).
orden = []
for fila in param.iter_rows(min_row=19, max_row=60, values_only=True):
    if fila[0] == 'Categoría de costo':
        break
    if fila[0]:
        orden.append(fila[0])
registro = libro['Registro de horas']
partidas = OrderedDict()
por_integrante = OrderedDict((nombre, 0.0) for nombre, _ in cfg['integrantes'])
anterior = 0.0
for fila in registro.iter_rows(min_row=5, values_only=True):
    sprint, num, cat, act, quien, _, horas_fila = fila[:7]
    if not sprint or not horas_fila:
        continue
    if orden.index(sprint) < orden.index(cfg['registro']):
        anterior += horas_fila * TARIFA[quien]
    if sprint != cfg['registro']:
        continue
    p = partidas.setdefault(num, {'categoria': cat, 'actividad': act, 'horas': 0.0, 'importe': 0.0})
    p['horas'] += horas_fila
    p['importe'] += horas_fila * TARIFA[quien]
    por_integrante[quien] += horas_fila
# Otros costos (gastos varios desde el Sprint 6): los del sprint van en su fila de la factura, y los anteriores
# también restan del presupuesto.
otros = 0.0
for fila in libro['Otros costos'].iter_rows(min_row=5, values_only=True):
    sprint, _, importe_otros = fila[:3]
    if not sprint or not importe_otros:
        continue
    if orden.index(sprint) < orden.index(cfg['registro']):
        anterior += importe_otros
    elif sprint == cfg['registro']:
        otros += importe_otros
horas = sum(p['horas'] for p in partidas.values())
importe = sum(p['importe'] for p in partidas.values())
saldo_antes = PRESUPUESTO - anterior
assert abs(horas - sum(por_integrante.values())) < 1e-9, 'hay horas de alguien que no está en la lista de integrantes'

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


def corridas(p):
    return [r for r in p.findall(qn('w:r')) if r.find(qn('w:t')) is not None]


def poner(p, nuevo):
    """Cambia el texto del párrafo. Si empieza con una etiqueta en su propia corrida («Observación:»), la conserva."""
    rs = corridas(p)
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


def campo(p, etiqueta, valor):
    """En el encabezado, el valor es la corrida que sigue a la etiqueta en negrita («Fecha: »)."""
    rs = corridas(p)
    i = next(i for i, r in enumerate(rs) if r.find(qn('w:t')).text.strip() == etiqueta)
    rs[i + 1].find(qn('w:t')).text = valor


def filas(tbl):
    return tbl.findall(qn('w:tr'))


def fijar_fila(tr, valores):
    for tc, v in zip(tr.findall(qn('w:tc')), valores):
        if v is not None:
            poner(tc.find(qn('w:p')), v)


poner(parrafo('FACTURA N.º'), 'FACTURA N.º ' + cfg['numero'])
cab = parrafo('Fecha:')
campo(cab, 'Fecha:', cfg['fecha'])
campo(cab, 'Sprint:', cfg['sprint'])
campo(cab, 'Estado:', cfg['estado'])

detalle, por_persona = [el for el in body.iterchildren(qn('w:tbl'))]
fs = filas(detalle)
molde_partida, subtotal = fs[1], fs[-3]
for tr in fs[1:-3]:
    detalle.remove(tr)
for num, p in partidas.items():
    tr = copy.deepcopy(molde_partida)
    fijar_fila(tr, [str(num), p['actividad'], p['categoria'], h(p['horas']), n(p['importe'])])
    subtotal.addprevious(tr)
fs = filas(detalle)
fijar_fila(fs[-3], ['Subtotal (%s horas, a la tarifa de cada rol)' % h(horas), n(importe)])
fijar_fila(fs[-2], ['Gastos varios' if otros else None, n(otros)])
fijar_fila(fs[-1], [None, n(importe + otros)])

fs = filas(por_persona)
molde_persona, total = fs[1], fs[-1]
for tr in fs[1:-1]:
    por_persona.remove(tr)
for nombre, rol in cfg['integrantes']:
    tr = copy.deepcopy(molde_persona)
    fijar_fila(tr, [nombre, '%s · ₦%d/h' % (rol, TARIFA[nombre]), h(por_integrante[nombre]),
                    n(por_integrante[nombre] * TARIFA[nombre])])
    total.addprevious(tr)
fijar_fila(total, [None, None, h(horas), n(importe)])

presupuesto = parrafo('Presupuesto:')
poner(presupuesto, 'Presupuesto: teníamos %s y con esta factura quedan %s.'
      % (n(saldo_antes), n(saldo_antes - importe - otros)))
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
print('listo:', os.path.basename(OUT), '|', cfg['registro'], h(horas), 'horas,', n(importe), '+ gastos', n(otros),
      '| saldo:', n(saldo_antes - importe - otros))
