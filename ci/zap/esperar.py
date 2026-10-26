"""Espera a que la app conteste en la URL dada, hasta N segundos (job zap-baseline, PB-16)."""
import sys
import time
import urllib.request

url, limite = sys.argv[1], int(sys.argv[2])
fin = time.time() + limite
while time.time() < fin:
    try:
        with urllib.request.urlopen(url, timeout=5) as respuesta:
            if respuesta.status == 200:
                print("La app contesta en", url)
                sys.exit(0)
    except OSError:
        pass
    time.sleep(2)
print("La app no contestó en", limite, "segundos; ver app.log")
sys.exit(1)
