"""Falla si el reporte JSON de ZAP trae alertas de riesgo alto (job zap-baseline, PB-16).

Imprime un resumen por nivel de riesgo para que se vea en el log del job sin abrir el reporte.
"""
import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    reporte = json.load(f)

nombres = {"3": "alto", "2": "medio", "1": "bajo", "0": "informativo"}
conteo = {nivel: 0 for nivel in nombres}
altas = []
for sitio in reporte.get("site", []):
    for alerta in sitio.get("alerts", []):
        nivel = str(alerta.get("riskcode", "0"))
        conteo[nivel] = conteo.get(nivel, 0) + 1
        print(f"[{nombres.get(nivel, nivel)}] {alerta.get('pluginid')} {alerta.get('name')} ({alerta.get('count')})")
        if nivel == "3":
            altas.append(alerta.get("name"))

print("Resumen:", ", ".join(f"{nombres[n]} {conteo[n]}" for n in ("3", "2", "1", "0")))
if altas:
    print("Hay hallazgos de riesgo alto:", "; ".join(altas))
    sys.exit(1)
print("Sin hallazgos de riesgo alto.")
