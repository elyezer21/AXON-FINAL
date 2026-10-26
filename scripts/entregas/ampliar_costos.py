# -*- coding: utf-8 -*-
"""Amplía el Excel de costos de seis sprints (0 a 5) a diez (0 a 9), lo que dura la fase 1 y un poco más.

En Parámetros abre cuatro filas de sprint debajo del Sprint 5 y baja la lista de categorías y la nota. La hoja Resumen
se vuelve a escribir entera con las mismas fórmulas y formatos, ahora para diez sprints: costo por sprint, proyección,
horas por integrante y costo por categoría. Las demás hojas no cambian. Después, anotar_horas.py y
generar_factura.py ubican los sprints y las categorías por sus encabezados, así que sirven para los dos formatos.

Uso: py ampliar_costos.py <costos_0-5.xlsx> <salida.xlsx>
"""
import copy
import sys
import warnings

import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ENTRADA, SALIDA = sys.argv[1:3]
SPRINTS = 10            # filas de sprint en Parámetros: 19 a 28
NUEVAS = 4              # filas que se abren debajo del Sprint 5

warnings.simplefilter('ignore')
libro = openpyxl.load_workbook(ENTRADA)
param = libro['Parámetros']
res = libro['Resumen']
registro = libro['Registro de horas']
otros = libro['Otros costos']

assert param['A26'].value == 'Categoría de costo', 'este Excel ya está ampliado o tiene otro formato'

# ---------------------------------------------------------------- Parámetros
ultima = param.max_row
param.move_range(f'A25:E{ultima}', rows=NUEVAS)
for fila in range(25, 25 + NUEVAS):
    for col in range(1, 5):
        param.cell(fila, col)._style = copy.copy(param.cell(24, col)._style)
for fila in range(ultima, 24, -1):
    if param.row_dimensions[fila].height is not None:
        param.row_dimensions[fila + NUEVAS].height = param.row_dimensions[fila].height
FILA_SPRINT = 19
FILA_CAT = 26 + NUEVAS + 1          # 31: primera categoría
N_CAT = 10
NOTA = FILA_CAT + N_CAT             # 41
assert param.cell(FILA_CAT - 1, 1).value == 'Categoría de costo'
assert (param.cell(NOTA, 1).value or '').startswith('Nota')

# ---------------------------------------------------------------- Resumen: estilos de la versión de seis sprints
def estilo(coord):
    return copy.copy(res[coord]._style)


E = {
    'titulo_seccion': estilo('A7'), 'enc': estilo('B8'), 'enc_a': estilo('A8'),
    's1': [estilo(f'{c}9') for c in 'ABCDEFGHI'], 's1_total': [estilo(f'{c}15') for c in 'ABCDEFGHI'],
    's2_a': estilo('A18'), 's2_b': [estilo('B18'), estilo('B19'), estilo('B20')],
    's3_a': estilo('A24'), 's3_n': estilo('B24'), 's3_th': estilo('H24'), 's3_tc': estilo('I24'),
    's3_tot_a': estilo('A30'), 's3_tot_n': estilo('B30'), 's3_tot_h': estilo('H30'), 's3_tot_c': estilo('I30'),
    's4_a': estilo('A34'), 's4_n': estilo('B34'), 's4_t': estilo('H34'), 's4_p': estilo('I34'),
    's4_tot_a': estilo('A44'), 's4_tot_n': estilo('B44'), 's4_tot_t': estilo('H44'), 's4_tot_p': estilo('I44'),
    'enc_h3': estilo('H23'),
}
alto_enc = res.row_dimensions[8].height
for fila in range(7, res.max_row + 1):
    for col in range(1, res.max_column + 1):
        celda = res.cell(fila, col)
        celda.value = None
        celda._style = copy.copy(res.cell(6, 1)._style)
    res.row_dimensions[fila].height = None

REG = "'Registro de horas'!"
H, IMP, SP, INT, CAT = (REG + '$G$5:$G$521', REG + '$I$5:$I$521', REG + '$A$5:$A$521', REG + '$E$5:$E$521',
                        REG + '$C$5:$C$521')
MIEMBROS = 'Parámetros!$A$11:$A$16'


def poner(coord, valor, est):
    res[coord].value = valor
    res[coord]._style = copy.copy(est)


res['A3'].value = ('Hay espacio para diez sprints (0 a 9). Para uno nuevo, se agrega en Parámetros y sus horas en '
                   'Registro de horas.')

# 1. Costo por sprint
poner('A7', '1. Costo por sprint y consumo del presupuesto', E['titulo_seccion'])
for col, t in enumerate(['Sprint', 'Integrantes con horas', 'Horas', 'Mano de obra (₦)', 'Otros costos (₦)',
                         'Total del sprint (₦)', 'Acumulado (₦)', 'Saldo del presupuesto (₦)',
                         '% del presupuesto consumido'], start=1):
    poner(f'{get_column_letter(col)}8', t, E['enc_a'] if col == 1 else E['enc'])
res.row_dimensions[8].height = alto_enc
P1, U1 = 9, 9 + SPRINTS - 1         # 9 a 18
for i in range(SPRINTS):
    f = P1 + i
    a = f'$A{f}'
    vals = [f'=IF(Parámetros!$A${FILA_SPRINT + i}="","",Parámetros!$A${FILA_SPRINT + i})',
            f'=IF({a}="","",SUMPRODUCT(--(SUMIFS({H},{SP},{a},{INT},{MIEMBROS})>0)))',
            f'=IF({a}="","",SUMIFS({H},{SP},{a}))',
            f'=IF({a}="","",SUMIFS({IMP},{SP},{a}))',
            f"=IF({a}=\"\",\"\",SUMIFS('Otros costos'!$C$5:$C$200,'Otros costos'!$A$5:$A$200,{a}))",
            f'=IF({a}="","",D{f}+E{f})',
            f'=IF({a}="","",SUM($F${P1}:F{f}))',
            f'=IF({a}="","",$B$4-G{f})',
            f'=IF({a}="","",IF($B$4=0,0,G{f}/$B$4))']
    for col, v in enumerate(vals):
        poner(f'{get_column_letter(col + 1)}{f}', v, E['s1'][col])
T1 = U1 + 1                          # 19
for col, v in enumerate(['Total', None, f'=SUM(C{P1}:C{U1})', f'=SUM(D{P1}:D{U1})', f'=SUM(E{P1}:E{U1})',
                         f'=SUM(F{P1}:F{U1})', None, f'=$B$4-F{T1}', f'=IF($B$4=0,0,F{T1}/$B$4)']):
    poner(f'{get_column_letter(col + 1)}{T1}', v, E['s1_total'][col])

# 2. Proyección
S2 = T1 + 2                          # 21
poner(f'A{S2}', '2. Proyección', E['titulo_seccion'])
for k, (etq, f) in enumerate([('Sprints facturados', f'=COUNTIF(F{P1}:F{U1},">0")'),
                              ('Costo promedio por sprint (₦)', f'=IF(B{S2 + 1}=0,0,F{T1}/B{S2 + 1})'),
                              ('Sprints que cubre el saldo a ese ritmo', f'=IF(B{S2 + 2}=0,0,H{T1}/B{S2 + 2})')]):
    poner(f'A{S2 + 1 + k}', etq, E['s2_a'])
    poner(f'B{S2 + 1 + k}', f, E['s2_b'][k])

# 3. Horas por integrante y sprint
S3 = S2 + 5                          # 26
poner(f'A{S3}', '3. Horas por integrante y sprint', E['titulo_seccion'])
E3 = S3 + 1                          # 27
COL_TH, COL_TC = get_column_letter(SPRINTS + 2), get_column_letter(SPRINTS + 3)    # L y M
ULT_SP = get_column_letter(SPRINTS + 1)                                            # K
poner(f'A{E3}', 'Integrante', E['enc_a'])
for i in range(SPRINTS):
    poner(f'{get_column_letter(i + 2)}{E3}', f'=IF(Parámetros!$A${FILA_SPRINT + i}="","",Parámetros!$A${FILA_SPRINT + i})', E['enc'])
poner(f'{COL_TH}{E3}', 'Total horas', E['enc_h3'])
poner(f'{COL_TC}{E3}', 'Total (₦)', E['enc_h3'])
res.row_dimensions[E3].height = alto_enc
for k in range(6):
    f = E3 + 1 + k
    poner(f'A{f}', f'=IF(Parámetros!$A${11 + k}="","",Parámetros!$A${11 + k})', E['s3_a'])
    for i in range(SPRINTS):
        c = get_column_letter(i + 2)
        poner(f'{c}{f}', f'=IF(OR($A{f}="",{c}${E3}=""),"",SUMIFS({H},{INT},$A{f},{SP},{c}${E3}))', E['s3_n'])
    poner(f'{COL_TH}{f}', f'=IF($A{f}="","",SUM(B{f}:{ULT_SP}{f}))', E['s3_th'])
    poner(f'{COL_TC}{f}', f'=IF($A{f}="","",SUMIFS({IMP},{INT},$A{f}))', E['s3_tc'])
T3 = E3 + 7                          # 34
poner(f'A{T3}', 'Total', E['s3_tot_a'])
for i in range(SPRINTS + 2):
    c = get_column_letter(i + 2)
    est = E['s3_tot_n'] if i < SPRINTS else (E['s3_tot_h'] if i == SPRINTS else E['s3_tot_c'])
    poner(f'{c}{T3}', f'=SUM({c}{E3 + 1}:{c}{E3 + 6})', est)

# 4. Costo por categoría y sprint
S4 = T3 + 2                          # 36
poner(f'A{S4}', '4. Costo de mano de obra por categoría y sprint (₦)', E['titulo_seccion'])
E4 = S4 + 1                          # 37
poner(f'A{E4}', 'Categoría', E['enc_a'])
for i in range(SPRINTS):
    c = get_column_letter(i + 2)
    poner(f'{c}{E4}', f'={c}{E3}', E['enc'])
poner(f'{COL_TH}{E4}', 'Total (₦)', E['enc_h3'])
poner(f'{COL_TC}{E4}', '% del total', E['enc_h3'])
res.row_dimensions[E4].height = alto_enc
T4 = E4 + N_CAT + 1                  # 48
for k in range(N_CAT):
    f = E4 + 1 + k
    poner(f'A{f}', f'=Parámetros!$A${FILA_CAT + k}', E['s4_a'])
    for i in range(SPRINTS):
        c = get_column_letter(i + 2)
        poner(f'{c}{f}', f'=IF({c}${E4}="","",SUMIFS({IMP},{CAT},$A{f},{SP},{c}${E4}))', E['s4_n'])
    poner(f'{COL_TH}{f}', f'=SUM(B{f}:{ULT_SP}{f})', E['s4_t'])
    poner(f'{COL_TC}{f}', f'=IF(${COL_TH}${T4}=0,0,{COL_TH}{f}/${COL_TH}${T4})', E['s4_p'])
poner(f'A{T4}', 'Total', E['s4_tot_a'])
for i in range(SPRINTS + 2):
    c = get_column_letter(i + 2)
    est = E['s4_tot_n'] if i < SPRINTS else (E['s4_tot_t'] if i == SPRINTS else E['s4_tot_p'])
    poner(f'{c}{T4}', f'=SUM({c}{E4 + 1}:{c}{E4 + N_CAT})', est)

ancho = res.column_dimensions['B'].width or 15
for i in range(2, SPRINTS + 4):
    res.column_dimensions[get_column_letter(i)].width = ancho

# ---------------------------------------------------------------- listas desplegables con los rangos nuevos
registro.data_validations.dataValidation = []
otros.data_validations.dataValidation = []


def lista(hoja, formula, rango):
    v = DataValidation(type='list', formula1=formula, allow_blank=True)
    v.add(rango)
    hoja.add_data_validation(v)


lista(registro, f'=Parámetros!$A${FILA_SPRINT}:$A${FILA_SPRINT + SPRINTS - 1}', 'A5:A521')
lista(registro, f'=Parámetros!$A${FILA_CAT}:$A${FILA_CAT + N_CAT - 1}', 'C5:C521')
lista(registro, '=Parámetros!$A$11:$A$16', 'E5:E521')
lista(otros, f'=Parámetros!$A${FILA_SPRINT}:$A${FILA_SPRINT + SPRINTS - 1}', 'A5:A200')

libro.save(SALIDA)
print('listo:', SALIDA)
