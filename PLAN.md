# AXON · Plan de implementación

Diez hitos. **Uno por sesión.** Cada uno termina con su comando de verificación en verde, un commit
y `PROGRESS.md` actualizado.

Si un hito se está alargando, no lo partas por tu cuenta: anótalo en `PROGRESS.md` y detente.

---

## H0 · Esqueleto

Proyecto Maven con Spring Boot 3, Java 21, Thymeleaf, Spring Security, PostgreSQL y Flyway.
Una página de salud en `/salud` que devuelva la versión. Migración `V1__esquema_inicial.sql` con
todas las tablas de `docs/ESPEC.md`. Perfil `dev` con la base local.

**Verificación**

```
mvn clean test && mvn spring-boot:run   # /salud responde 200
psql -d axon -c "\dt"                   # aparecen las siete tablas
```

---

## H1 · Identidad

Login de paciente por cédula y clave. Login de profesional por idoneidad y clave. Dos roles
separados en Spring Security. Cierre de sesión. Registro de intentos fallidos. Carga inicial de
los datos sintéticos de la sección 8 de la especificación.

Las dos pantallas de ingreso se ven distintas: la del profesional usa fondo oscuro.

**Verificación**

- Sin sesión, `/cartilla` redirige al login y no filtra contenido.
- Un profesional autenticado que entra a `/cartilla` recibe 403.
- Un paciente autenticado que entra a `/pro/canjear` recibe 403.
- Sesión expirada deja de dar acceso.

---

## H2 · Cartilla

Modelo de registro, listado agrupado por categoría y ordenado por fecha descendente, detalle del
registro. Estado vacío de la cartilla. Etiqueta de procedencia con el trazo correcto.

**Verificación**

- Ana ve sus siete registros agrupados en cinco categorías.
- Un paciente no puede abrir `/cartilla/{id}` de un registro ajeno: 404, no 403.
  Un 403 confirmaría que el registro existe.

---

## H3 · Documentos

Carga de imagen o PDF. Almacenamiento en disco con nombre UUID, fuera del directorio público.
Controlador `/documento/{id}` que valida titularidad o permiso vigente. Visor con sus tres estados:
carga, error con botón de reintentar, y ausencia de documento.

`procedencia` se deriva al guardar.

**Verificación**

- Adivinar `/documento/{otro-uuid}` devuelve 404.
- Un profesional sin permiso vigente que pide un documento recibe 404.
- Borrar el archivo del disco a mano deja el registro visible y muestra el estado de error.

---

## H4 · Corregir y eliminar

Edición de categoría, fecha y origen. Eliminación con confirmación. Al eliminar se borra el
documento pero se inserta un evento `REGISTRO_ELIMINADO` en la bitácora y no se toca ningún evento
anterior.

**Verificación**

```
mvn test -Dtest=RegistroServiceTest
```
Debe incluir una prueba que compruebe que el conteo de filas de `bitacora` no disminuye tras borrar.

---

## H5 · Permisos

Selección de categorías y vigencia. Generador de código con el alfabeto de la especificación.
Pantalla del código. Lista de permisos con los estados activo, vencido y revocado. Revocación
inmediata.

**Verificación**

```
mvn test -Dtest=CodigoGeneratorTest
```
Debe comprobar que en diez mil códigos generados no aparece ninguna `I`, `O`, `0`, `1`, `5` ni `8`.

- Un permiso con `vence_en` en el pasado se muestra como vencido sin intervención.
- Revocar deja el código inservible de inmediato.

---

## H6 · Canje y consulta profesional

Canje del código. Vinculación al profesional autenticado. Vista con las categorías autorizadas.
Tres mensajes distintos para código inválido, vencido y revocado. Denegación explicada al pedir una
categoría fuera del alcance. Botón de solicitar ampliación.

Aviso visible de que la cartilla no es un expediente clínico completo.

**Verificación**

- Un permiso de `MEDICAMENTOS` no expone ningún dato de `LABORATORIOS`, ni siquiera en el HTML
  servido. Compruébalo con `curl` y `grep`, no mirando la pantalla.
- Canjear un código ya canjeado por otro profesional se rechaza.
- Cada consulta y cada denegación deja su evento.

---

## H7 · Bitácora

Vista de actividad del paciente en orden descendente. Consultas, canjes, denegaciones,
revocaciones, accesos de emergencia y acciones propias, cada uno distinguible. Sin edición ni
borrado.

**Verificación**

- No existe ninguna ruta POST, PUT ni DELETE que toque `bitacora`. Búscalo con `rg`.

---

## H8 · Emergencia

Configuración de la ficha por el paciente, línea por línea. Ficha vacía que no expone nada.
Confirmación con motivo obligatorio del lado del profesional. Vista con fondo pleno. Evento
`EMERGENCIA` en la bitácora y aviso al paciente en Actividad.

Antes de empezar, resuelve con el equipo la decisión pendiente 1 de la especificación.

**Verificación**

- Una ficha sin ítems marcados devuelve una vista vacía, no los datos del paciente.
- Abrir la ficha no habilita ninguna otra ruta de esa cartilla.

---

## H9 · Pruebas y pipeline

Los catorce casos de prueba del documento del sprint, con Selenium para los de interfaz y JUnit
para los de servicios. `.gitlab-ci.yml` con las etapas build, test, deploy-test, e2e y security.
OWASP ZAP en modo baseline contra el ambiente levantado, con el reporte como artefacto.

**Verificación**

```
mvn verify -Pe2e
```
Los catorce casos pasan. El pipeline termina en verde y conserva el reporte de ZAP.

---

## H10 · PWA y emulador

`manifest.webmanifest`, íconos, `theme-color`, y un service worker mínimo que sirva la cáscara.
Comprobación en el emulador de Android contra `http://10.0.2.2:8080`.

Recuerda: la captura de foto va con `<input type="file" accept="image/*" capture="environment">`.
No uses `getUserMedia`.

**Verificación**

- Se instala en la pantalla de inicio del emulador y abre sin barra de navegador.
- El recorrido completo funciona desde el emulador.

---

## Recorrido de aceptación

Cuando H9 esté cerrado, esto tiene que correr de principio a fin sin tocar la base a mano:

1. Ana entra y ve su cartilla.
2. Agrega un registro con foto.
3. Comparte solo medicamentos y alergias, por dos horas.
4. La Dra. Rivera entra con su cuenta y canjea el código.
5. Ve medicamentos y alergias, con el documento original accesible.
6. Pide vacunas y se le deniega con explicación.
7. Ana revoca el permiso.
8. La Dra. Rivera recarga y ya no ve nada.
9. Ana abre Actividad y encuentra los cinco eventos.

Ese es el video de la Sprint Review.
