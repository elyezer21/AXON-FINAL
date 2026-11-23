<#
  AXON en Windows con un solo comando, sin permisos de administrador (PB-24, Sprint 9).

  La primera vez descarga a una carpeta tuya Java 21 (Temurin), Maven 3.9 y PostgreSQL 17 portables,
  crea la base "axon" con una clave al azar, escribe el .env del repo y abre la app con datos
  sinteticos. Las siguientes veces solo arranca PostgreSQL y la app.

  Uso (desde la raiz del repo), o doble clic en ABRIR-AXON.bat:
    powershell -ExecutionPolicy Bypass -File scripts\windows\abrir-axon.ps1
    ... -Red          # deja entrar a otros equipos de la misma red Wi-Fi (muestra la direccion)
    ... -Puerto 8081  # otro puerto para la app
#>
param(
    [string]$Tools = "$env:USERPROFILE\axon-tools",
    [string]$PgData = "",
    [int]$Puerto = 8080,
    [int]$PgPuerto = 5433,
    [switch]$Red,
    [switch]$SoloPreparar
)
# Continue: pg_ctl y psql escriben avisos normales en stderr, que con "Stop" cortarian el script.
$ErrorActionPreference = "Continue"
$ProgressPreference = "SilentlyContinue"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
if (-not $PgData) { $PgData = Join-Path $Tools "pgdata" }
New-Item -ItemType Directory -Force $Tools | Out-Null
function Paso($t) { Write-Host "`n==> $t" -ForegroundColor Cyan }

# 1. Java 21
$jdk = Get-ChildItem $Tools -Directory -Filter "jdk-21*" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $jdk) {
    Paso "Descargando Java 21 (Temurin)..."
    Invoke-WebRequest "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jdk/hotspot/normal/eclipse" -OutFile "$Tools\jdk.zip"
    Expand-Archive "$Tools\jdk.zip" -DestinationPath $Tools -Force; Remove-Item "$Tools\jdk.zip"
    $jdk = Get-ChildItem $Tools -Directory -Filter "jdk-21*" | Select-Object -First 1
}
# 2. Maven
$mvnDir = Get-ChildItem $Tools -Directory -Filter "apache-maven-3.9*" -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $mvnDir) {
    Paso "Descargando Maven 3.9.11..."
    Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.11/apache-maven-3.9.11-bin.zip" -OutFile "$Tools\mvn.zip"
    Expand-Archive "$Tools\mvn.zip" -DestinationPath $Tools -Force; Remove-Item "$Tools\mvn.zip"
    $mvnDir = Get-ChildItem $Tools -Directory -Filter "apache-maven-3.9*" | Select-Object -First 1
}
# 3. PostgreSQL 17 (binarios portables de EDB)
$pgBin = $null
if (Test-Path "$Tools\pg17\pgsql\bin\pg_ctl.exe") { $pgBin = "$Tools\pg17\pgsql\bin" }
if (-not $pgBin) {
    Paso "Descargando PostgreSQL 17 (unos 300 MB, solo la primera vez)..."
    $ok = $false
    foreach ($v in "17.7-1", "17.6-1", "17.5-1") {
        try { Invoke-WebRequest "https://get.enterprisedb.com/postgresql/postgresql-$v-windows-x64-binaries.zip" -OutFile "$Tools\pg.zip"; $ok = $true; break } catch { }
    }
    if (-not $ok) { throw "No se pudo descargar PostgreSQL. Revisa la conexion a internet." }
    Expand-Archive "$Tools\pg.zip" -DestinationPath "$Tools\pg17" -Force; Remove-Item "$Tools\pg.zip"
    $pgBin = "$Tools\pg17\pgsql\bin"
}
$env:JAVA_HOME = $jdk.FullName
$env:Path = "$($jdk.FullName)\bin;$($mvnDir.FullName)\bin;$pgBin;$env:Path"

# 4. Base de datos: cluster propio, base axon y usuario axon
$claveFile = Join-Path $Tools "clave-postgres.txt"
if (-not (Test-Path (Join-Path $PgData "PG_VERSION"))) {
    Paso "Creando la base de datos local..."
    $pw = -join ((48..57) + (97..122) | Get-Random -Count 20 | ForEach-Object { [char]$_ })
    Set-Content $claveFile $pw -NoNewline
    & "$pgBin\initdb.exe" -D $PgData -U postgres -A scram-sha-256 --pwfile=$claveFile -E UTF8 --locale=C | Out-Null
}
& "$pgBin\pg_ctl.exe" -D $PgData status *> $null
if ($LASTEXITCODE -ne 0) {
    Paso "Arrancando PostgreSQL en el puerto $PgPuerto..."
    # Sin redirigir la salida: el servidor hereda la consola y una tubería dejaría el script esperando.
    & "$pgBin\pg_ctl.exe" -D $PgData -l (Join-Path $Tools "postgres.log") -o "-p $PgPuerto" -w start
}
$env:PGPASSWORD = Get-Content $claveFile
$envFile = Join-Path $Repo ".env"
$existe = & "$pgBin\psql.exe" -U postgres -h localhost -p $PgPuerto -tAc "SELECT 1 FROM pg_database WHERE datname='axon'"
if ($existe -ne "1" -or -not (Test-Path $envFile)) {
    $ap = -join ((48..57) + (97..122) | Get-Random -Count 16 | ForEach-Object { [char]$_ })
    if ($existe -ne "1") {
        & "$pgBin\psql.exe" -U postgres -h localhost -p $PgPuerto -q -c "CREATE USER axon WITH PASSWORD '$ap';" -c "CREATE DATABASE axon OWNER axon;" | Out-Null
    } else {
        & "$pgBin\psql.exe" -U postgres -h localhost -p $PgPuerto -q -c "ALTER USER axon WITH PASSWORD '$ap';" | Out-Null
    }
    Set-Content $envFile "AXON_DB_URL=jdbc:postgresql://localhost:$PgPuerto/axon`nAXON_DB_USER=axon`nAXON_DB_PASSWORD=$ap"
}
Remove-Item Env:PGPASSWORD

if ($SoloPreparar) { Write-Host "`nListo: herramientas y base preparadas." -ForegroundColor Green; return }

# 5. Abrir la app
Set-Location $Repo
$mvnArgs = @("-B", "-q", "spring-boot:run", "-Dspring-boot.run.arguments=--server.port=$Puerto")
if ($Red) {
    $ip = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127|169\.254)' -and $_.PrefixOrigin -ne 'WellKnown' } | Select-Object -First 1).IPAddress
    Write-Host "`nOtros equipos de tu red entran en: http://$($ip):$Puerto" -ForegroundColor Yellow
    Write-Host "Si Windows pregunta por el firewall, permite el acceso en redes privadas." -ForegroundColor Yellow
}
Write-Host "`nAXON se abre en http://localhost:$Puerto  (Ctrl+C para detener)" -ForegroundColor Green
Write-Host "Cuentas de prueba (datos sinteticos), clave axon1234: paciente 8-912-2043 | profesional MED-4471 o MED-2210 en /pro"
mvn @mvnArgs
