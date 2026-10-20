# -*- coding: utf-8 -*-
"""Anota las horas de un sprint en curso en el Excel de costos.

Copia el Excel del sprint anterior y le agrega, al final del Registro de horas, las filas del sprint que
dice el JSON, con las mismas fórmulas de Rol, Tarifa e Importe. Si el sprint no está en Parámetros, lo
agrega, y suma el sprint a «Participa en». Se corre de nuevo después de cada sesión: el JSON tiene todas
las filas del sprint y el Excel de salida se rehace entero desde el anterior, así que nada se duplica.

openpyxl no conserva las listas desplegables de Excel (sprint, categoría e integrante): aquí se vuelven a
poner como validaciones normales, con los mismos rangos.

Uso: py anotar_horas.py <costos_anterior.xlsx> <horas_sprintN.json> <costos_salida.xlsx>

El JSON dice: sprint («Sprint 4»), entregable, resultado, corto («S4») y actividades: una lista de
{categoria, actividad, horas: {integrante: horas}}, en el orden en que se hicieron.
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
sprints = {param.cell(f, 1).value: f for f in range(19, 25)}
if cfg['sprint'] not in sprints:
    libre = next(f for f in range(19, 25) if param.cell(f, 1).value is None)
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
if any(registro.cell(f, 1).value == cfg['sprint'] for f in range(5, ultima + 1)):
    sys.exit('El Excel anterior ya tiene filas de ' + cfg['sprint'] + ': usa el del sprint anterior.')
modelo = [copy.copy(registro.cell(ultima, col)._style) for col in range(1, 10)]
fila = ultima
for numero, act in enumerate(cfg['actividades'], start=1):
    for integrante, horas in act['horas'].items():
        fila += 1
        valores = [cfg['sprint'], numero, act['categoria'], act['actividad'], integrante,
                   f'=IFERROR(INDEX(Parámetros!$B$11:$B$16,MATCH(E{fila},Parámetros!$A$11:$A$16,0)),"")',
                   horas, '=Parámetros!$B$6', f'=G{fila}*H{fila}']
        for col, valor in enumerate(valores, start=1):
            celda = registro.cell(fila, col)
            celda.value = valor
            celda._style = copy.copy(modelo[col - 1])
registro.auto_filter.ref = f'A4:I{fila}'

# ---------------------------------------------------------------- listas desplegables
def lista(hoja, formula, rango):
    v = DataValidation(type='list', formula1=formula, allow_blank=True)
    v.add(rango)
    hoja.add_data_validation(v)

lista(registro, '=Parámetros!$A$19:$A$24', 'A5:A521')
lista(registro, '=Parámetros!$A$27:$A$36', 'C5:C521')
lista(registro, '=Parámetros!$A$11:$A$16', 'E5:E521')
lista(otros, '=Parámetros!$A$19:$A$24', 'A5:A200')

libro.save(SALIDA)
total = sum(sum(a['horas'].values()) for a in cfg['actividades'])
print(f'{cfg["sprint"]}: {fila - ultima} filas, {total:g} horas, en {SALIDA}')
