"""Baja un JRE 21 de Adoptium y lo deja en el directorio que se le pase (job zap-baseline, PB-16).

La imagen de ZAP trae Java 17 y la app está compilada para 21. Se usa Python porque es lo que la imagen
trae seguro, y el job corre sin root.
"""
import io
import sys
import tarfile
import urllib.request

URL = "https://api.adoptium.net/v3/binary/latest/21/ga/linux/x64/jre/hotspot/normal/eclipse"

destino = sys.argv[1]
# Sin un User-Agent propio, la API de Adoptium responde 403 al de urllib.
pedido = urllib.request.Request(URL, headers={"User-Agent": "axon-ci/1.0"})
with urllib.request.urlopen(pedido, timeout=120) as respuesta:
    datos = respuesta.read()
with tarfile.open(fileobj=io.BytesIO(datos), mode="r:gz") as tar:
    miembros = []
    for miembro in tar.getmembers():
        partes = miembro.name.split("/", 1)
        if len(partes) < 2 or not partes[1]:
            continue
        miembro.name = partes[1]
        miembros.append(miembro)
    # Los nombres vienen de Adoptium por HTTPS; la imagen trae un Python 3.11 sin el parámetro filter.
    tar.extractall(destino, members=miembros)
print("JRE 21 en", destino)
