<#
  PB-24 (Sprint 9): arma el ZIP portable de AXON (app + Java 21 JRE + PostgreSQL 17) para quien no
  quiere instalar nada. Requiere haber corrido antes scripts\windows\abrir-axon.ps1 -SoloPreparar
  (deja Java, Maven y PostgreSQL en %USERPROFILE%\axon-tools).
  Uso:  powershell -ExecutionPolicy Bypass -File scripts\windows\armar-portable.ps1
  Resultado: target\AXON-Portable.zip (unos 140 MB). Se publica como Release en GitHub.
#>
param([string]$Tools = "$env:USERPROFILE\axon-tools")
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
$Repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$jdk = (Get-ChildItem $Tools -Directory -Filter "jdk-21*")[0].FullName
$mvn = (Get-ChildItem $Tools -Directory -Filter "apache-maven-3.9*")[0].FullName
$pg = "$Tools\pg17\pgsql"
$env:JAVA_HOME = $jdk
Set-Location $Repo
& "$mvn\bin\mvn.cmd" -B -q -DskipTests package
$P = Join-Path $Repo "target\AXON-Portable"
if (Test-Path $P) { Remove-Item -Recurse -Force $P }
New-Item -ItemType Directory -Force "$P\app", "$P\sistema" | Out-Null
Copy-Item (Get-ChildItem "$Repo\target\axon-*.jar")[0].FullName "$P\app\axon.jar"
Invoke-WebRequest "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse" -OutFile "$env:TEMP\jre21.zip"
# Se descomprime fuera del proyecto y se copia como "java": el antivirus de Windows puede bloquear el
# renombrado de la carpeta recién extraída.
$tmpJre = Join-Path $env:TEMP ("axon-jre-" + [guid]::NewGuid())
Expand-Archive "$env:TEMP\jre21.zip" -DestinationPath $tmpJre -Force; Remove-Item "$env:TEMP\jre21.zip"
Copy-Item (Get-ChildItem $tmpJre -Directory)[0].FullName "$P\sistema\java" -Recurse
Remove-Item -Recurse -Force $tmpJre -ErrorAction SilentlyContinue
New-Item -ItemType Directory "$P\sistema\postgresql" | Out-Null
foreach ($d in "bin", "lib", "share") { Copy-Item "$pg\$d" "$P\sistema\postgresql\$d" -Recurse }
Remove-Item -Recurse -Force "$P\sistema\postgresql\share\locale" -ErrorAction SilentlyContinue
Copy-Item "$PSScriptRoot\portable\iniciar.ps1" "$P\sistema\"
Copy-Item "$PSScriptRoot\portable\INICIAR AXON.bat", "$PSScriptRoot\portable\LEEME.txt" $P
$z = Join-Path $Repo "target\AXON-Portable.zip"
if (Test-Path $z) { Remove-Item $z }
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::CreateFromDirectory($P, $z, [IO.Compression.CompressionLevel]::Optimal, $true)
Write-Host "Listo: $z"
