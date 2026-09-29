# Cómo arrancar

Cinco partes: instalar lo necesario, preparar la base, armar el repo, configurar git, y la primera
sesión. Calcula una hora la primera vez, casi toda esperando descargas.

Los comandos de Windows son para **PowerShell**. Cópialos uno por uno; cada bloque dice cómo
comprobar que funcionó antes de pasar al siguiente.

---

## 1. Qué hay que instalar

Necesitas **Java 21**, **Maven** y **PostgreSQL 17**. Git seguramente ya lo tienes.

### Windows

#### 1.1 Java 21

```powershell
winget install EclipseAdoptium.Temurin.21.JDK
```

Ahora apunta `JAVA_HOME` a ese JDK. **No te saltes esto**: Maven no usa el `java` del PATH sino
el de `JAVA_HOME`, y si ahí quedó un JDK viejo (17, 11…) de otra materia, la compilación falla con
`release version 21 not supported` aunque `java -version` diga 21.

```powershell
$jdk = (Get-ChildItem "C:\Program Files\Eclipse Adoptium" -Directory -Filter "jdk-21*" | Select-Object -First 1).FullName
$jdk
[Environment]::SetEnvironmentVariable("JAVA_HOME", $jdk, "User")
```

La segunda línea debe imprimir algo como `C:\Program Files\Eclipse Adoptium\jdk-21.0.x-hotspot`.
Si imprime vacío, el JDK no se instaló: repite el `winget install`.

#### 1.2 Maven

**Maven no está en winget** (`winget install Apache.Maven` no encuentra nada). Se descarga el zip
oficial a una carpeta tuya y se agrega al PATH; no necesita permisos de administrador:

```powershell
$ProgressPreference = 'SilentlyContinue'
$tools = "$env:USERPROFILE\tools"
New-Item -ItemType Directory -Force $tools | Out-Null
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.16/apache-maven-3.9.16-bin.zip" -OutFile "$tools\maven.zip"
Expand-Archive "$tools\maven.zip" -DestinationPath $tools -Force
Remove-Item "$tools\maven.zip"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
[Environment]::SetEnvironmentVariable("Path", "$userPath;$tools\apache-maven-3.9.16\bin", "User")
```

Queda en `C:\Users\<tú>\tools\apache-maven-3.9.16`. Corre el bloque una sola vez: si lo repites,
agrega la carpeta dos veces al PATH (no rompe nada, pero ensucia).

#### 1.3 PostgreSQL 17

```powershell
winget install PostgreSQL.PostgreSQL.17 --interactive
```

El `--interactive` es necesario: sin él winget instala en silencio y **nunca te pregunta la
contraseña** del usuario `postgres`. Windows va a pedir permiso de administrador; acéptalo. En el
asistente:

- Contraseña del superusuario `postgres`: **anótala**, la usas en el paso 2.
- Puerto: deja `5432`.
- Locale: el que viene por defecto.
- Al final, **desmarca** "Stack Builder". No hace falta.

El instalador no agrega `psql` al PATH. Agrégalo tú:

```powershell
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
[Environment]::SetEnvironmentVariable("Path", "$userPath;C:\Program Files\PostgreSQL\17\bin", "User")
```

Y comprueba que el servicio quedó corriendo:

```powershell
Get-Service postgresql*
```

Debe decir `Running`. Si dice `Stopped`: `Start-Service postgresql-x64-17` en una PowerShell
abierta como administrador.

#### 1.4 Git y GitHub CLI

```powershell
winget install Git.Git
winget install GitHub.cli
```

`gh` lo usa `/abrir-pr` para abrir los pull requests. Después de instalarlo: `gh auth login`
(GitHub.com → HTTPS → login con el navegador).

#### 1.5 Claude Code

Si usas la **app de escritorio de Claude** (pestaña Code), no instales nada más. Solo si quieres la
versión de terminal:

```powershell
winget install OpenJS.NodeJS.LTS
npm install -g @anthropic-ai/claude-code
```

#### 1.6 Reinicia y comprueba

**Cierra todas las terminales, IntelliJ y la app de Claude**, y vuelve a abrirlos. Cada programa lee
las variables de entorno al arrancar; si no los reinicias, siguen sin ver Maven ni `psql` aunque ya
estén instalados. En una PowerShell nueva:

```powershell
java -version
mvn -v
psql --version
git --version
gh --version
```

Lo que tiene que salir:

| Comando | Esperado |
|---|---|
| `java -version` | `openjdk version "21...` Temurin |
| `mvn -v` | `Apache Maven 3.9.16` **y** una línea `Java version: 21...` |
| `psql --version` | `psql (PostgreSQL) 17...` |

La línea `Java version` de `mvn -v` es la que importa. Si ahí dice 17 u otra, `JAVA_HOME` sigue mal.

#### Si algo falla

| Síntoma | Causa | Arreglo |
|---|---|---|
| `mvn : El término 'mvn' no se reconoce` | La terminal es anterior al cambio de PATH | Cierra y abre la terminal (y la app de Claude) |
| Sigue sin reconocerse después de reiniciar | El bloque de 1.2 no llegó al final | `Test-Path "$env:USERPROFILE\tools\apache-maven-3.9.16\bin\mvn.cmd"`; si da `False`, repite 1.2 |
| `mvn -v` dice `Java version: 17` (u otra) | `JAVA_HOME` apunta a otro JDK | Repite 1.1 y reinicia la terminal |
| `psql` no se reconoce | Falta su carpeta en el PATH | Repite el segundo bloque de 1.3 y reinicia |
| `password authentication failed for user "postgres"` | Contraseña distinta a la del asistente | Usa la que anotaste. Si la perdiste: desinstala desde *Configuración → Aplicaciones* y repite 1.3 |
| `could not connect to server: Connection refused` | El servicio no está corriendo | `Get-Service postgresql*` y arráncalo |
| `WARNING: Console code page (437) differs from Windows code page (1252)` | Aviso de `psql` en Windows | Inofensivo. Si molesta, `chcp 1252` antes |

### macOS

```bash
brew install openjdk@21 maven postgresql@17 git gh
brew services start postgresql@17
brew link --force postgresql@17
```

Si `java -version` no encuentra nada después de instalar:

```bash
sudo ln -sfn $(brew --prefix)/opt/openjdk@21/libexec/openjdk.jdk \
  /Library/Java/JavaVirtualMachines/openjdk-21.jdk
```

En macOS con Homebrew el superusuario no es `postgres` sino tu usuario del sistema y no tiene
contraseña: en el paso 2 cambia `-U postgres` por `-d postgres`.

### Linux con apt

```bash
sudo apt update
sudo apt install openjdk-21-jdk maven postgresql git gh
sudo systemctl start postgresql
```

En Linux el superusuario entra sin contraseña con `sudo -u postgres`: en el paso 2 cambia
`psql -U postgres` por `sudo -u postgres psql`.

---

## 2. Prepara la base de datos

```
psql -U postgres -c "CREATE DATABASE axon;"
psql -U postgres -c "CREATE USER axon WITH PASSWORD 'axon';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE axon TO axon;"
psql -U postgres -d axon -c "GRANT ALL ON SCHEMA public TO axon;"
```

Cada uno pide la contraseña de `postgres` que anotaste. Cada uno debe responder `CREATE DATABASE`,
`CREATE ROLE` o `GRANT`.

**La última línea no es opcional.** Desde PostgreSQL 15 el permiso sobre la base ya no incluye el
esquema `public`, así que sin ella Flyway va a fallar al crear tablas con un error de permisos que
no dice nada útil.

Comprueba que entras con el usuario nuevo (contraseña `axon`):

```
psql -U axon -d axon -c "SELECT current_user;"
```

Debe responder `axon`. Esa contraseña es solo para tu base local; no es un secreto del proyecto.

---

## 3. Clona el repo

El repo del equipo es privado; pídele a Hernán que te invite como colaborador.

**No lo clones dentro de OneDrive** (ni Escritorio ni Documentos si los sincroniza OneDrive).
OneDrive bloquea archivos de `target/` mientras los sube y Maven falla al limpiar o compilar.
Usa una carpeta fuera, por ejemplo `C:\dev`:

```powershell
New-Item -ItemType Directory -Force C:\dev | Out-Null
cd C:\dev
git clone https://github.com/hernansolano/axon-team.git
cd axon-team
```

Crea tu `.env` local a partir del ejemplo:

```powershell
Copy-Item .env.example .env
```

Y en `.env` pon `AXON_DB_PASSWORD=axon`. `.env` está en `.gitignore`; nunca se sube.

Qué usa cada rol y cómo: `docs/HERRAMIENTAS.md`.

---

## 4. Que el agente no aparezca como colaborador

Por defecto Claude Code firma cada commit con un `Co-Authored-By` y una línea de "Generated with",
y otras herramientas (Codex, Copilot, Cursor…) pueden hacer algo parecido. En un trabajo
universitario eso no debe aparecer. Hay que hacer dos cosas, porque una sola no basta.

**Primera: el ajuste, solo para Claude Code.** Ya viene en `.claude/settings.json`, que es del repo
y aplica a todos los del grupo que usen Claude Code. Las demás herramientas no lo leen:

```json
{
  "attribution": { "coAuthoredBy": false, "commit": "", "pr": "" },
  "includeCoAuthoredBy": false
}
```

**Segunda: los hooks, para cualquier herramienta.** El ajuste no siempre se respeta cuando el
agente arma el mensaje a mano, y fuera de Claude Code no existe. Los hooks los ejecuta git, no la IA:
`commit-msg` quita cualquier `Co-Authored-By` o firma "Generated with/by" de Claude, Codex, Copilot,
Cursor, Gemini o ChatGPT antes de que el commit se escriba, y `pre-push` rechaza el push si algún
commit tuyo tiene otro autor o una firma:

```
git config core.hooksPath githooks
```

Funciona igual desde PowerShell o Git Bash: Git trae su propio bash para correr los hooks.

**Y el autor de los commits eres tú.** Configúralo antes del primer commit, con un correo
verificado en tu cuenta de GitHub:

```
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo-de-github@ejemplo.com"
```

El agente ejecuta `git commit`, pero el commit queda a nombre de quien esté configurado ahí.

**Compruébalo antes de confiar en él**, en una rama de prueba, nunca en `main`:

```
git switch -c pb-00-prueba
git commit --allow-empty -m "prueba" -m "Co-Authored-By: Claude <noreply@anthropic.com>"
git log -1 --format=%B
```

Si sale solo "prueba", quedó. Borra la rama de prueba:

```
git switch main
git branch -D pb-00-prueba
```

---

## 5. Primera sesión con el agente

Las reglas del proyecto están en `AGENTS.md` y las leen todas las herramientas de IA.

**Con Claude Code:** abre la carpeta del repo y escribe `/abrir-sesion`. Te orienta con
`PROGRESS.md` y `PLAN.md`, te pregunta qué PB y qué rama, y no toca nada hasta que respondas.

**Con Codex, Cursor, Copilot u otra:** abre la carpeta del repo y pídele:

> Lee AGENTS.md y sigue el procedimiento de `.claude/skills/abrir-sesion/SKILL.md`.

Hace lo mismo que `/abrir-sesion`. Para los demás pasos (`cerrar-hito`, `abrir-pr`…), la tabla
"Procedimientos del proyecto" de `AGENTS.md` dice qué archivo seguir.

**Tus preferencias, opcional.** Si quieres que el agente trabaje contigo de cierta forma (por
ejemplo, "explícame cada comando de git antes de ejecutarlo"), en Claude Code créalas en un
`CLAUDE.local.md` en la raíz del repo: se lee en cada sesión, pero está en `.gitignore`, no se sube y
no cambia el agente de los demás. En otra herramienta, usa su configuración personal. Las reglas del
equipo van en `docs/EQUIPO.md` §11 y en `AGENTS.md`, no ahí.

La primera vez toca el hito **H0** (esqueleto). Su verificación es la prueba final de que todo lo de
arriba quedó bien:

```
mvn clean test
mvn spring-boot:run        # http://localhost:8080/salud responde 200
psql -U axon -d axon -c "\dt"
```

Cuando termines el hito, `/cerrar-hito`.

### Sesiones siguientes

Una por hito, siempre igual: `/abrir-sesion`, trabajar, `/cerrar-hito`. Entre sesión y sesión,
`/clear` (o una conversación nueva). El contexto de un hito no le sirve al siguiente: para eso está
`PROGRESS.md`.

### Si se desvía

- Empieza a leer archivos sueltos para orientarse → recuérdale que use `rg` con un símbolo.
- Se mete con dos hitos a la vez → páralo y que cierre el actual.
- Propone React, Docker o app nativa → está en la lista prohibida de `AGENTS.md`.
- Inventa un requisito → que lo anote con `/registrar-decision` y siga con lo que sí está definido.
- Un hito se alarga más de una sesión → que actualice PROGRESS.md con el punto exacto donde quedó,
  antes de que se le acabe el contexto.

---

## 6. Ver la web en tamaño de teléfono

AXON es una **web adaptable**, no una app: se usa desde el navegador del teléfono (RNF-04).

**En la PC.** En Chrome, F12 y luego `Ctrl+Shift+M` (modo dispositivo). Alcanza para el trabajo
diario y para las pruebas.

**En un celular real.** Con el celular en la misma red WiFi, entra a
`http://<ip-de-tu-maquina>:8080`. La IP se ve con `ipconfig` en Windows o `ifconfig` en macOS y
Linux. Hay que permitir el puerto 8080 en el firewall.

**Emulador de Android, opcional.** Solo sirve para probar la PWA en H10, si no hay un celular a mano.
Se instala Android Studio, se arranca un emulador desde Device Manager y, en su Chrome, se entra a
`http://10.0.2.2:8080`. Esa es la dirección con la que el emulador ve el localhost de tu máquina.

**PWA, en H10.** Se agrega un manifest para poder "agregar a la pantalla de inicio" y abrirla sin
barra del navegador. Por dentro sigue siendo la misma web, y por eso Selenium y OWASP ZAP siguen
sirviendo.
