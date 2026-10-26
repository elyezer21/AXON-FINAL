# -*- coding: utf-8 -*-
"""Anota las horas de un sprint en curso en el Excel de costos.

Copia el Excel del sprint anterior y le agrega, al final del Registro de horas, las filas del sprint que
dice el JSON, con las mismas fórmulas de Rol, Tarifa e Importe. Si el sprint no está en Parámetros, lo
agrega, y suma el sprint a «Participa en». Se corre de nuevo después de cada sesión: el JSON tiene todas
las filas del sprint y el Excel de salida se rehace entero desde el anterior, así que nada se duplica.
Si el Excel ya tiene filas de ese sprint, se reemplazan en su lugar: así se corrige un sprint ya cerrado
(con el mismo archivo de entrada y de salida).

openpyxl no conserva las listas desplegables de Excel (sprint, categoría e integrante): aquí se vuelven a
poner como validaciones normales, con los mismos rangos.

Uso: py anotar_horas.py <costos_anterior.xlsx> <horas_sprintN.json> <costos_salida.xlsx>

El JSON dice: sprint («Sprint 4»), entregable, resultado, corto («S4») y actividades: una lista de
{categoria, actividad, horas: {integrante: horas}}, en el orden en que se hicieron. Opcionales: otros
({concepto, importe, nota}: la fila del sprint en Otros costos; si falta, va en cero con el texto de la anterior)
y nota (reemplaza la nota de Parámetros).
"""
import copy
import json
import sys
import warnings

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

ANTERIOR, CONFIG, SALIDA = sys.argv[1:4]
cfg = json.load(open(CONFIG, encoding='utf-8'))

warnings.simplefilter('ignore')  # avisa que no lee las validaciones de Excel; se reponen abajo
libro = openpyxl.load_workbook(ANTERIOR)
param = libro['Parámetros']
registro = libro['Registro de horas']
otros = libro['Otros costos']

# ---------------------------------------------------------------- el sprint en Parámetros
# Los sprints van de la fila 19 hasta antes de «Categoría de costo»: 6 filas en el Excel original, 10 desde el
# Sprint 6 (ampliar_costos.py). Las 10 categorías y la nota van debajo de ese encabezado.
CAT = next(f for f in range(19, 60) if param.cell(f, 1).value == 'Categoría de costo')
FILAS_SPRINT = range(19, CAT - 1)
sprints = {param.cell(f, 1).value: f for f in FILAS_SPRINT}
if cfg['sprint'] not in sprints:
    libre = next(f for f in FILAS_SPRINT if param.cell(f, 1).value is None)
    for col in range(1, 5):
        param.cell(libre, col)._style = copy.copy(param.cell(libre - 1, col)._style)
    param.cell(libre, 1).value = cfg['sprint']
    param.cell(libre, 2).value = cfg['entregable']
    param.cell(libre, 3).value = cfg['resultado']
else:
    param.cell(sprints[cfg['sprint']], 3).value = cfg['resultado']
for f in range(11, 16):
    participa = param.cell(f, 4).value or ''
    if cfg['corto'] not in participa.split(', '):
        param.cell(f, 4).value = participa + ', ' + cfg['corto']

# ---------------------------------------------------------------- las filas del Registro de horas
ultima = max(f for f in range(5, registro.max_row + 1) if registro.cell(f, 1).value)
modelo = [copy.copy(registro.cell(ultima, col)._style) for col in range(1, 10)]
# Se leen las filas que ya hay (sprint, n.º, categoría, actividad, integrante, horas) y las del sprint del JSON
# van en el lugar de las suyas, o al final si es nuevo; después se reescribe el bloque entero.
filas = [[registro.cell(f, c).value for c in (1, 2, 3, 4, 5, 7)] for f in range(5, ultima + 1)]
nuevas = [[cfg['sprint'], numero, act['categoria'], act['actividad'], integrante, horas]
          for numero, act in enumerate(cfg['actividades'], start=1) for integrante, horas in act['horas'].items()]
antes = next((i for i, f in enumerate(filas) if f[0] == cfg['sprint']), len(filas))
filas = [f for f in filas[:antes] if f[0] != cfg['sprint']] + nuevas + [f for f in filas[antes:] if f[0] != cfg['sprint']]
for fila in range(5, max(ultima, 4 + len(filas)) + 1):
    for col in range(1, 10):
        registro.cell(fila, col).value = None
for fila, (sprint, numero, categoria, actividad, integrante, horas) in enumerate(filas, start=5):
    valores = [sprint, numero, categoria, actividad, integrante,
               f'=IFERROR(INDEX(Parámetros!$B$11:$B$16,MATCH(E{fila},Parámetros!$A$11:$A$16,0)),"")',
               horas, f'=IFERROR(INDEX(Parámetros!$E$11:$E$16,MATCH(E{fila},Parámetros!$A$11:$A$16,0)),0)',
               f'=G{fila}*H{fila}']
    for col, valor in enumerate(valores, start=1):
        celda = registro.cell(fila, col)
        celda.value = valor
        celda._style = copy.copy(modelo[col - 1])
fila = 4 + len(filas)
registro.auto_filter.ref = f'A4:I{fila}'

# ---------------------------------------------------------------- Otros costos y la nota de Parámetros
# Cada sprint lleva su fila en Otros costos, aunque sea en cero; si el JSON no dice otra cosa, copia la anterior.
# Si el sprint ya tiene su fila y el JSON trae «otros» (gastos varios, desde el Sprint 6), se reemplaza.
ultima_otros = max(f for f in range(5, otros.max_row + 1) if otros.cell(f, 1).value)
propia = next((f for f in range(5, ultima_otros + 1) if otros.cell(f, 1).value == cfg['sprint']), None)
if propia and cfg.get('otros'):
    for col, clave in ((2, 'concepto'), (3, 'importe'), (4, 'nota')):
        otros.cell(propia, col).value = cfg['otros'][clave]
if not propia:
    gasto = cfg.get('otros', {})
    valores = [cfg['sprint'], gasto.get('concepto', otros.cell(ultima_otros, 2).value),
               gasto.get('importe', 0), gasto.get('nota', otros.cell(ultima_otros, 4).value)]
    for col, valor in enumerate(valores, start=1):
        celda = otros.cell(ultima_otros + 1, col)
        celda.value = valor
        celda._style = copy.copy(otros.cell(ultima_otros, col)._style)
if cfg.get('nota'):
    param.cell(CAT + 11, 1).value = cfg['nota']

# ---------------------------------------------------------------- listas desplegables
registro.data_validations.dataValidation = []  # si el Excel ya pasó por aquí, no se duplican
otros.data_validations.dataValidation = []


def lista(hoja, formula, rango):
    v = DataValidation(type='list', formula1=formula, allow_blank=True)
    v.add(rango)
    hoja.add_data_validation(v)

lista(registro, f'=Parámetros!$A$19:$A${CAT - 2}', 'A5:A521')
lista(registro, f'=Parámetros!$A${CAT + 1}:$A${CAT + 10}', 'C5:C521')
lista(registro, '=Parámetros!$A$11:$A$16', 'E5:E521')
lista(otros, f'=Parámetros!$A$19:$A${CAT - 2}', 'A5:A200')

libro.save(SALIDA)
total = sum(sum(a['horas'].values()) for a in cfg['actividades'])
print(f'{cfg["sprint"]}: {len(nuevas)} filas, {total:g} horas, en {SALIDA}')
