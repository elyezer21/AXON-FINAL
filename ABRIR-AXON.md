# Cómo abrir AXON en tu computadora

Versión 1.0.0 (cierre del Sprint 10): incluye `/novedades` y la guía de uso `/ayuda`. Todos los datos son **sintéticos**.

## Opción 0 · ZIP portable: descomprimir y doble clic (la más sencilla)

1. En GitHub, entra a **Releases** (columna derecha del repo) y descarga **`AXON-Portable.zip`** (unos 140 MB).
2. Clic derecho → **Extraer todo** (por ejemplo, en Documentos).
3. Doble clic en **`INICIAR AXON.bat`**. El navegador se abre solo en http://localhost:8080.

Trae todo adentro (Java 21, PostgreSQL 17 y la app). No instala nada ni pide administrador.
Si Windows dice "Windows protegió su PC": **Más información → Ejecutar de todas formas**.

## Opción VS Code · abrir la carpeta y "ejecutar"

1. Abre la carpeta del repo en VS Code (**Archivo → Abrir carpeta**).
2. Presiona **Ctrl + Shift + B** (o **Terminal → Ejecutar tarea de compilación**) y elige **Abrir AXON**.
3. La primera vez descarga las herramientas (5 a 10 min); después abre en segundos.

## Opción A · Windows, desde el código, sin instalar nada a mano

1. Descarga el repo: botón verde **Code → Download ZIP** en GitHub y descomprímelo, o
   `git clone <url del repo>`.
2. Haz **doble clic en `ABRIR-AXON.bat`** (en la raíz del repo).
3. La primera vez descarga Java 21, Maven y PostgreSQL 17 portables a `C:\Users\<tú>\axon-tools`
   (unos 500 MB, 5 a 10 minutos) y crea la base de datos. No pide permisos de administrador.
4. Cuando la ventana diga `Started AxonApplication`, abre **http://localhost:8080**.
5. Para cerrarla: `Ctrl + C` en la ventana negra. Para volver a abrirla: doble clic otra vez
   (ya no descarga nada).

**Para que otros de tu misma red Wi-Fi la vean**, abre PowerShell en la carpeta del repo y ejecuta
`powershell -ExecutionPolicy Bypass -File scripts\windows\abrir-axon.ps1 -Red`. Te muestra la
dirección (por ejemplo `http://192.168.1.25:8080`). Si Windows pregunta por el firewall, permite
"Redes privadas".

## Opción B · Con Docker

Si tienes Docker Desktop abierto: `docker compose up --build` en la carpeta del repo y abre
**http://localhost:8080**. Para cerrarla: `docker compose down`.

## Opción C · Manual (macOS, Linux o si ya tienes todo)

Java 21, Maven 3.9 y PostgreSQL 17. Pasos completos en [`INICIO.md`](INICIO.md) y en el README.

## Cuentas de prueba

Clave de todas: **`axon1234`** (solo datos sintéticos; viene en `src/main/resources/application-dev.yml`).

| Quién | Dónde | Usuario |
|---|---|---|
| Ana Cedeño, paciente | http://localhost:8080 | cédula `8-912-2043` |
| Dra. Rivera, profesional | http://localhost:8080/pro | idoneidad `MED-4471` |
| Dr. Solís, profesional | http://localhost:8080/pro | idoneidad `MED-2210` |

El profesional **no puede registrarse**: es a propósito (sin verificar la idoneidad, cualquiera podría
hacerse pasar por médico). La paciente sí puede crear una cuenta nueva en "Registrarme".

## Recorrido de la demo

1. Ana entra → **Compartir** → elige categorías y duración → copia el código.
2. En otra ventana (o en incógnito), entra a `/pro` como `MED-4471` → **Canjear** el código → ve solo
   lo autorizado.
3. Ana → **Permisos** → revoca → la consulta del profesional se vacía.
4. Ana → **Actividad**: queda cada acceso.
5. Urgencias: el profesional abre la ficha de emergencia con la cédula exacta, un motivo y la
   confirmación; Ana ve el aviso en Actividad.
6. **Acerca de AXON y novedades** (enlace en el ingreso): qué cambió en cada sprint.

## Problemas comunes

| Pasa esto | Haz esto |
|---|---|
| "El puerto 8080 ya está en uso" | Cierra la otra ventana de AXON, o usa `-Puerto 8081` |
| La primera vez tarda mucho | Es la descarga de herramientas y librerías; las siguientes veces abre en segundos |
| Olvidé la clave | Es `axon1234` para todas las cuentas de prueba |
| Quiero empezar con datos limpios | Cierra AXON y borra la carpeta `C:\Users\<tú>\axon-tools\pgdata` |
