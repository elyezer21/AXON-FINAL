# Cómo arrancar

Cinco partes: instalar lo necesario, preparar la base, armar el repo, configurar git, y la primera
sesión. Calcula una hora la primera vez, casi toda esperando descargas.

---

## 1. Qué hay que instalar

Necesitas cuatro cosas: **Java 21**, **Maven**, **PostgreSQL** y **Node** (este último solo porque
Claude Code corre sobre él). Git seguramente ya lo tienes.

### Windows

Abre PowerShell y corre:

```powershell
winget install EclipseAdoptium.Temurin.21.JDK
winget install Apache.Maven
winget install PostgreSQL.PostgreSQL.16
winget install Git.Git
winget install OpenJS.NodeJS.LTS
```

El instalador de PostgreSQL te va a pedir una contraseña para el usuario `postgres`. **Anótala**,
la vas a necesitar en el paso 2. Deja el puerto en 5432.

Cierra PowerShell y ábrelo de nuevo para que tome las variables de entorno.

### macOS

```bash
brew install openjdk@21 maven postgresql@16 git node
brew services start postgresql@16
```

Si `java -version` no encuentra nada después de instalar:

```bash
sudo ln -sfn $(brew --prefix)/opt/openjdk@21/libexec/openjdk.jdk \
  /Library/Java/JavaVirtualMachines/openjdk-21.jdk
```

### Linux con apt

```bash
sudo apt update
sudo apt install openjdk-21-jdk maven postgresql git nodejs npm
sudo systemctl start postgresql
```

### Claude Code

En cualquiera de los tres:

```
npm install -g @anthropic-ai/claude-code
```

### Comprueba que quedó bien

```
java -version      # 21.x
mvn -version       # 3.9 o superior
psql --version     # 16 o superior
git --version
claude --version
```

Si alguno falla, es variable de entorno. En Windows, reinicia la terminal. Si sigue, agrega a mano
la carpeta `bin` de esa herramienta al PATH.

---

## 2. Prepara la base de datos

```
psql -U postgres -c "CREATE DATABASE axon;"
psql -U postgres -c "CREATE USER axon WITH PASSWORD 'axon';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE axon TO axon;"
psql -U postgres -d axon -c "GRANT ALL ON SCHEMA public TO axon;"
```

Te va a pedir la contraseña de `postgres` que anotaste.

**La última línea no es opcional.** Desde PostgreSQL 15 el permiso sobre la base ya no incluye el
esquema `public`, así que sin ella Flyway va a fallar al crear tablas con un error de permisos que
no dice nada útil.

Comprueba que entras con el usuario nuevo:

```
psql -U axon -d axon -c "SELECT current_user;"
```

---

## 3. Clona el repo

El repo del equipo es privado; pídele a Hernán que te invite como colaborador.

```
git clone https://github.com/hernansolano/axon-team.git
cd axon-team
```

Qué usa cada rol y cómo: `docs/HERRAMIENTAS.md`.

---

## 4. Que el agente no aparezca como colaborador

Por defecto Claude Code firma cada commit con un `Co-Authored-By` y una línea de "Generated with".
En un trabajo universitario eso no debe aparecer. Hay que hacer dos cosas, porque una sola no basta.

**Primera: el ajuste.** Ya viene en `.claude/settings.json`, que es del repo y aplica a todos los
del grupo:

```json
{
  "attribution": { "coAuthoredBy": false, "commit": "", "pr": "" },
  "includeCoAuthoredBy": false
}
```

**Segunda: los hooks.** El ajuste no siempre se respeta cuando el agente arma el mensaje a mano.
`commit-msg` quita cualquier `Co-Authored-By` o firma antes de que el commit se escriba, y
`pre-push` rechaza el push si algún commit tiene otro autor que tú:

```
git config core.hooksPath githooks
```

En Windows con Git Bash o WSL funciona igual. Si usas PowerShell puro, el hook corre de todas formas
porque Git trae su propio bash.

**Compruébalo antes de confiar en él:**

```
git commit --allow-empty -m "prueba$(printf '\n\nCo-Authored-By: Claude <noreply@anthropic.com>')"
git log -1 --format=%B
```

Si sale solo "prueba", quedó. Borra el commit de prueba con `git reset HEAD~1`, que no toca tus
archivos. Hazlo en tu rama, nunca en `main`.

**Y el autor de los commits eres tú.** Configúralo antes del primer commit real, con un correo
verificado en tu cuenta de GitHub:

```
git config --global user.name "Tu Nombre"
git config --global user.email "tu-correo-de-github@ejemplo.com"
```

El agente ejecuta `git commit`, pero el commit queda a nombre de quien esté configurado ahí.

---

## 5. Primera sesión de Claude Code

Desde la raíz del repo, `claude`, y pega esto:

> Lee CLAUDE.md, PLAN.md y PROGRESS.md. No leas nada más todavía.
> Vamos con el hito H0 y solo con H0.
> Dime primero, en dos o tres líneas, qué archivos vas a crear. Espera mi visto bueno.
> Después impleméntalo, ejecuta la verificación de H0, actualiza PROGRESS.md y haz commit.
> Cuando termines, para. No arranques H1.

### Sesiones siguientes

Una por hito, siempre igual:

> Lee CLAUDE.md y PROGRESS.md. Vamos con el hito HN.
> Dime qué vas a tocar antes de escribir nada.

Entre sesión y sesión, `/clear`. El contexto de un hito no le sirve al siguiente: para eso está
PROGRESS.md.

### Si se desvía

- Empieza a leer archivos sueltos para orientarse → recuérdale que use `rg` con un símbolo.
- Se mete con dos hitos a la vez → páralo y que cierre el actual.
- Propone React, Docker o app nativa → está en la lista prohibida de CLAUDE.md.
- Inventa un requisito → que lo anote en PROGRESS.md y siga con lo que sí está definido.
- Un hito se alarga más de una sesión → que actualice PROGRESS.md con el punto exacto donde quedó,
  antes de que se le acabe el contexto.

---

## 6. Ver la app en el celular

**Android.** Instala Android Studio, abre Device Manager y arranca cualquier emulador reciente.
Dentro del emulador abre Chrome y entra a `http://10.0.2.2:8080`. Esa es la dirección con la que el
emulador ve el localhost de tu máquina. No hace falta instalar nada más.

**iPhone.** El simulador solo existe en macOS con Xcode. Sin Mac, la alternativa es un iPhone real
en la misma red WiFi entrando a `http://<ip-de-tu-maquina>:8080`. La IP la ves con `ipconfig` en
Windows o `ifconfig` en macOS y Linux. Vas a necesitar permitir el puerto 8080 en el firewall.

**Para la defensa.** Después del hito H10 se instala en la pantalla de inicio y abre sin barra de
navegador, así que se ve como una app aunque por dentro siga siendo web. Eso es justo lo que permite
que Selenium y OWASP ZAP sigan sirviendo.
