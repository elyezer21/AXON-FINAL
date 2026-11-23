@echo off
rem Doble clic: prepara (la primera vez) y abre AXON en http://localhost:8080. Ver ABRIR-AXON.md.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\windows\abrir-axon.ps1" %*
pause
