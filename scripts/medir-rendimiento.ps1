<#
  PB-23 (Sprint 9, RNF de rendimiento): mide el tiempo de respuesta de las pantallas principales de AXON
  contra una instancia ya levantada (por defecto http://localhost:8080, perfil dev con datos sintéticos).
  Entra como la paciente sintética Ana Cedeño, pide cada pantalla N veces y reporta mediana, p95 y máximo.
  Meta (DEC-49): p95 < 500 ms por pantalla en local. Uso:
    pwsh scripts/medir-rendimiento.ps1 [-Base http://localhost:8080] [-Veces 30] [-Clave <clave semilla>]
  La clave por defecto es la de la semilla dev (application-dev.yml). Escribe target/rendimiento.csv.
#>
param(
    [string]$Base = "http://localhost:8080",
    [int]$Veces = 30,
    [string]$Cedula = "8-912-2043",
    [string]$Clave = ""
)
$ErrorActionPreference = "Stop"
if (-not $Clave) {
    $yml = Join-Path $PSScriptRoot "..\src\main\resources\application-dev.yml"
    $Clave = ((Select-String -Path $yml -Pattern '^\s*clave:\s*(\S+)').Matches[0].Groups[1].Value)
}

function Pedir($url, $sesion) {
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $r = Invoke-WebRequest -Uri $url -WebSession $sesion -UseBasicParsing -MaximumRedirection 0 -ErrorAction SilentlyContinue
    $sw.Stop()
    return @{ ms = $sw.Elapsed.TotalMilliseconds; codigo = [int]$r.StatusCode }
}

# Sesión de la paciente: token CSRF del formulario y login.
$s = New-Object Microsoft.PowerShell.Commands.WebRequestSession
$inicio = Invoke-WebRequest -Uri "$Base/" -WebSession $s -UseBasicParsing
$csrf = ([regex]'name="_csrf"[^>]*value="([^"]+)"').Match($inicio.Content).Groups[1].Value
Invoke-WebRequest -Uri "$Base/login" -Method Post -WebSession $s -UseBasicParsing -MaximumRedirection 0 `
    -Body @{ cedula = $Cedula; clave = $Clave; _csrf = $csrf } -ErrorAction SilentlyContinue | Out-Null

$pantallas = [ordered]@{
    "Novedades"          = "/novedades"
    "Cartilla"           = "/cartilla"
    "Compartir"          = "/compartir"
    "Permisos"           = "/permisos"
    "Actividad"          = "/actividad"
    "Emergencia"         = "/emergencia"
}
$filas = @()
foreach ($p in $pantallas.GetEnumerator()) {
    Pedir "$Base$($p.Value)" $s | Out-Null   # calentamiento
    $t = @(); $cod = 0
    for ($i = 0; $i -lt $Veces; $i++) { $r = Pedir "$Base$($p.Value)" $s; $t += $r.ms; $cod = $r.codigo }
    $o = $t | Sort-Object
    $p95 = $o[[math]::Min($o.Count - 1, [math]::Ceiling(0.95 * $o.Count) - 1)]
    $filas += [pscustomobject]@{
        Pantalla = $p.Key; Ruta = $p.Value; HTTP = $cod
        MedianaMs = [math]::Round($o[[int]($o.Count / 2)], 1); P95Ms = [math]::Round($p95, 1)
        MaxMs = [math]::Round($o[-1], 1); Cumple = if ($p95 -lt 500) { "si" } else { "no" }
    }
}
$filas | Format-Table -AutoSize
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot "..\target") | Out-Null
$filas | Export-Csv -NoTypeInformation -Encoding UTF8 (Join-Path $PSScriptRoot "..\target\rendimiento.csv")
if ($filas | Where-Object { $_.HTTP -ne 200 }) { Write-Warning "Alguna pantalla no respondio 200: revisa la sesion o la clave." }
