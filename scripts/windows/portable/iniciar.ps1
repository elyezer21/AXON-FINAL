# AXON portable: arranca PostgreSQL y la app desde esta carpeta, sin instalar nada (PB-24, Sprint 9).
param([int]$Puerto = 8080, [int]$PgPuerto = 54330, [switch]$SinNavegador)
$ErrorActionPreference = "Continue"
$Raiz = Split-Path $PSScriptRoot -Parent
$Java = Join-Path $PSScriptRoot "java\bin\java.exe"
$Pg = Join-Path $PSScriptRoot "postgresql\bin"
$Datos = Join-Path $Raiz "datos"
$PgData = Join-Path $Datos "base"
$Clave = Join-Path $Datos "clave.txt"
New-Item -ItemType Directory -Force $Datos | Out-Null
Write-Host ""
Write-Host "  AXON - Cartilla medica digital (datos sinteticos de prueba)" -ForegroundColor Cyan
Write-Host "  ---------------------------------------------------------"

# Puerto libre para la app
$ocupado = Get-NetTCPConnection -LocalPort $Puerto -State Listen -ErrorAction SilentlyContinue
if ($ocupado) { $Puerto = 8081; Write-Host "  El puerto 8080 esta ocupado: se usa el 8081." -ForegroundColor Yellow }

# 1. Base de datos (la primera vez se crea dentro de la carpeta "datos")
if (-not (Test-Path (Join-Path $PgData "PG_VERSION"))) {
    Write-Host "  Primera vez: preparando la base de datos..." -ForegroundColor Yellow
    $pw = -join ((48..57) + (97..122) | Get-Random -Count 20 | ForEach-Object { [char]$_ })
    Set-Content $Clave $pw -NoNewline
    & "$Pg\initdb.exe" -D $PgData -U axon -A scram-sha-256 --pwfile=$Clave -E UTF8 --locale=C | Out-Null
}
& "$Pg\pg_ctl.exe" -D $PgData status *> $null
if ($LASTEXITCODE -ne 0) {
    # Windows reserva rangos de puertos (Hyper-V, Docker): se usa el primero que de verdad se pueda abrir.
    foreach ($p in @($PgPuerto, 55432, 45432, 15432, 5434)) {
        try { $l = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, $p); $l.Start(); $l.Stop(); $PgPuerto = $p; break } catch { }
    }
    Write-Host "  Arrancando la base de datos..."
    & "$Pg\pg_ctl.exe" -D $PgData -l (Join-Path $Datos "postgres.log") -o "-p $PgPuerto -h localhost" -w start
} else {
    # Ya estaba corriendo: se usa el puerto con el que arrancó (cuarta línea de postmaster.pid).
    $PgPuerto = [int]((Get-Content (Join-Path $PgData "postmaster.pid"))[3])
}
$pw = Get-Content $Clave
$env:PGPASSWORD = $pw
$existe = & "$Pg\psql.exe" -U axon -h localhost -p $PgPuerto -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='axon'"
if ($existe -ne "1") { & "$Pg\createdb.exe" -U axon -h localhost -p $PgPuerto axon }
Remove-Item Env:PGPASSWORD

# 2. App: se abre el navegador cuando responde
$env:AXON_DB_URL = "jdbc:postgresql://localhost:$PgPuerto/axon"
$env:AXON_DB_USER = "axon"
$env:AXON_DB_PASSWORD = $pw
$env:AXON_ALMACEN_DIR = Join-Path $Datos "almacen"
Write-Host "  Abriendo AXON en http://localhost:$Puerto ... (unos 15 segundos)"
Write-Host ""
Write-Host "  Cuentas de prueba, clave axon1234:" -ForegroundColor Green
Write-Host "    Paciente:     cedula 8-912-2043"
Write-Host "    Profesional:  http://localhost:$Puerto/pro  con MED-4471 o MED-2210"
Write-Host ""
Write-Host "  Para CERRAR AXON, cierra esta ventana o presiona Ctrl+C." -ForegroundColor Yellow
Write-Host ""
$url = "http://localhost:$Puerto"
if (-not $SinNavegador) { Start-Job -ArgumentList $url -ScriptBlock {
    param($u)
    for ($i = 0; $i -lt 90; $i++) {
        try { Invoke-WebRequest "$u/salud" -UseBasicParsing -TimeoutSec 2 | Out-Null; Start-Process $u; return } catch { Start-Sleep 1 }
    }
} | Out-Null }
try {
    Set-Location $Datos
    & $Java -jar (Join-Path $Raiz "app\axon.jar") "--server.port=$Puerto" "--spring.profiles.active=dev" "--logging.level.root=WARN" "--logging.level.pa.axon=INFO"
} finally {
    & "$Pg\pg_ctl.exe" -D $PgData stop -m fast *> $null
}
