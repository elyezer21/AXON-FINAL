# -*- coding: utf-8 -*-
"""Pasa un Excel de costos a la tarifa de consultoría por rol y le agrega el presupuesto por fases.

Hasta el Sprint 4 la tarifa era una sola, ₦10 por hora, y lo facturado no llegaba al 0.5 % del presupuesto. Desde
el 20 de octubre cada integrante cobra la tarifa de su rol (₦1 = $1): Product Owner 120, Scrum Master 110 y
Developer 100, lo que cobra por hora una consultora internacional. El presupuesto de ₦1,000,000 se reparte en tres
fases y una reserva; lo facturado por horas es la fase 1.

Cambia el Excel en su lugar: pone la columna Tarifa en la tabla del equipo, hace que la Tarifa del Registro de
horas la busque por integrante y agrega la hoja «Presupuesto por fases». Se puede correr dos veces sin daño.

Uso: py revalorizar_costos.py <costos.xlsx> [<costos.xlsx> ...]
"""
import copy
import sys
import warnings

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

TARIFAS = {'Product Owner': 120, 'Scrum Master': 110, 'Developer': 100, 'Developer (QA)': 100}
FASES = [
    ('Fase 1', 'MVP académico: los sprints 0 a 8, con las horas del equipo a tarifa de consultoría',
     'Sprints 0 a 8', 95000),
    ('Fase 2', 'Preparación para producción: lo postergado (verificación de idoneidad, notificación de emergencia, '
               'recuperación de cuenta, credencial firmada), auditoría externa de seguridad, validación legal '
               '(Ley 81 de 2019) y clínica, e infraestructura de producción', '6 meses después del curso', 425000),
    ('Fase 3', 'Piloto controlado con pacientes y profesionales: operación, soporte, monitoreo, capacitación y '
               'mejoras con lo que mida el piloto', '12 meses', 380000),
    ('Reserva', 'Contingencia del 10 % para cambios de alcance y riesgos', 'Todo el proyecto', 100000),
]

warnings.simplefilter('ignore')  # openpyxl avisa que no lee las validaciones; se reponen abajo
for ruta in sys.argv[1:]:
    libro = openpyxl.load_workbook(ruta)
    param = libro['Parámetros']
    registro = libro['Registro de horas']
    otros = libro['Otros costos']

    # ------------------------------------------------------------ la tarifa, por rol
    param['B6'].value = 'Según el rol'
    param['C6'].value = '₦ por hora'
    param['D6'].value = 'Tarifa de consultoría internacional, ₦1 = $1 (columna Tarifa del equipo)'
    param['E10'].value = 'Tarifa (₦/h)'
    param['E10']._style = copy.copy(param['D10']._style)
    for f in range(11, 17):
        param.cell(f, 5).value = TARIFAS.get(param.cell(f, 2).value)
        param.cell(f, 5)._style = copy.copy(param.cell(f, 4)._style)
        param.cell(f, 5).number_format = '#,##0'
    param.column_dimensions['E'].width = 13

    for f in range(5, registro.max_row + 1):
        if registro.cell(f, 1).value:
            registro.cell(f, 8).value = (f'=IFERROR(INDEX(Parámetros!$E$11:$E$16,'
                                         f'MATCH(E{f},Parámetros!$A$11:$A$16,0)),0)')
    registro['A2'].value = ('Una fila por persona y actividad. Rol, Tarifa e Importe se calculan solos; la tarifa '
                            'es la del rol de cada integrante (hoja Parámetros). Para un sprint nuevo, agrega filas '
                            'al final y copia las fórmulas de Rol, Tarifa e Importe.')

    # ------------------------------------------------------------ el presupuesto por fases
    if 'Presupuesto por fases' in libro.sheetnames:
        del libro['Presupuesto por fases']
    hoja = libro.create_sheet('Presupuesto por fases', 1)
    resumen = libro['Resumen']
    hoja['A1'].value = 'Presupuesto por fases'
    hoja['A1']._style = copy.copy(resumen['A1']._style)
    hoja['A2'].value = ('El presupuesto de ₦1,000,000 cubre el MVP académico y lo que haría falta para llevarlo a '
                        'producción. Lo facturado por horas es la fase 1; las demás aún no empiezan.')
    hoja['A2']._style = copy.copy(resumen['A2']._style)
    encabezado = ['Fase', 'Qué incluye', 'Cuándo', 'Presupuesto (₦)', 'Ejecutado (₦)', '% ejecutado']
    for col, valor in enumerate(encabezado, start=1):
        celda = hoja.cell(4, col)
        celda.value = valor
        celda._style = copy.copy(resumen.cell(8, min(col, 9))._style)
    estilo_texto = copy.copy(resumen['A9']._style)
    estilo_num = copy.copy(resumen['D9']._style)
    estilo_pct = copy.copy(resumen['I9']._style)
    for i, (fase, que, cuando, monto) in enumerate(FASES):
        f = 5 + i
        ejecutado = ("='Registro de horas'!$I$3+SUM('Otros costos'!$C$5:$C$200)" if fase == 'Fase 1' else 0)
        valores = [fase, que, cuando, monto, ejecutado, f'=IF(D{f}=0,0,E{f}/D{f})']
        estilos = [estilo_texto, estilo_texto, estilo_texto, estilo_num, estilo_num, estilo_pct]
        for col, (valor, estilo) in enumerate(zip(valores, estilos), start=1):
            celda = hoja.cell(f, col)
            celda.value = valor
            celda._style = copy.copy(estilo)
        hoja.cell(f, 2).alignment = openpyxl.styles.Alignment(wrap_text=True, vertical='top')
    total = 5 + len(FASES)
    for col, valor in enumerate(['Total', None, None, f'=SUM(D5:D{total - 1})', f'=SUM(E5:E{total - 1})',
                                 f'=IF(D{total}=0,0,E{total}/D{total})'], start=1):
        celda = hoja.cell(total, col)
        celda.value = valor
        celda._style = copy.copy(resumen.cell(15, min(col, 9))._style)
    hoja.cell(total + 2, 1).value = ('Fase 1 se estimó con unas 900 horas (sprints 0 a 8) a una tarifa media de '
                                     '₦105. El total coincide con el presupuesto dado por la profesora.')
    for col, ancho in zip('ABCDEF', [12, 70, 24, 17, 17, 13]):
        hoja.column_dimensions[col].width = ancho

    # ------------------------------------------------------------ listas desplegables (openpyxl no las conserva)
    registro.data_validations.dataValidation = []
    otros.data_validations.dataValidation = []
    for hoja_v, formula, rango in [(registro, '=Parámetros!$A$19:$A$24', 'A5:A521'),
                                   (registro, '=Parámetros!$A$27:$A$36', 'C5:C521'),
                                   (registro, '=Parámetros!$A$11:$A$16', 'E5:E521'),
                                   (otros, '=Parámetros!$A$19:$A$24', 'A5:A200')]:
        v = DataValidation(type='list', formula1=formula, allow_blank=True)
        v.add(rango)
        hoja_v.add_data_validation(v)

    libro.save(ruta)
    print('revalorizado:', ruta)
