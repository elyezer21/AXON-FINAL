# AXON · Plan de implementación

## Meta

**Al cerrar la fase 1 tienen que quedar cinco historias funcionando de verdad**, no maquetadas:

| Historia | Qué demuestra |
|---|---|
| HU-01 | Solo la paciente abre su cartilla |
| HU-02 | El profesional entra con cuenta propia, y eso no le da acceso a nada |
| HU-04 | La cartilla organizada, con la procedencia visible |
| HU-07 | Autorizar por categorías y por tiempo |
| HU-08 | Canjear, ver solo lo autorizado, y recibir la denegación explicada |

Esas cinco sostienen el argumento entero del producto. HU-10, la bitácora, se suma en H5 y es la que
cierra la demostración.

**Lo que se deja para después, y por qué.** HU-03, subir un documento, es la pieza más pesada del
proyecto: captura de cámara, subida multiparte, validación de tipo, almacenamiento con nombre
opaco. Y no demuestra nada que el jurado no vea ya con los registros sembrados. Va en la fase 2.

Los documentos de los registros sembrados **sí se sirven** desde H2, por el endpoint controlado. Lo
que se difiere es crear registros nuevos, no leerlos.

---

## Cómo se trabaja

**Un hito por sesión.** Cada uno termina con su verificación en verde, un commit y `PROGRESS.md`
actualizado. Si un hito se alarga, anótalo en `PROGRESS.md` y detente; no lo partas por tu cuenta.

Antes de cada hito, abre solo las capturas de `docs/pantallas/` que ese hito necesita. Están
listadas en cada uno.

**Orden de ejecución (DEC-23).** Una historia completa por Review: H0 a H2 → **H7** → H3 y H4 →
H5 y H6 → H8, H9 y H10. H7 se adelanta porque solo depende de H2 y se puede demostrar sola; H3 sin
H4 no. Las fases siguen siendo las de abajo: H7 no pasa a ser criterio de cierre de la fase 1.

---

# Fase 1 · Las historias funcionales

## H0 · Esqueleto

Proyecto Maven con Spring Boot 3, Java 21, Thymeleaf, Spring Security, PostgreSQL y Flyway.
Página `/salud` que devuelva la versión. Migración `V1__esquema_inicial.sql` con las siete tablas de
`docs/ESPEC.md`. Perfil `dev` apuntando a la base local. Variables CSS de `docs/UI.md` en una hoja
base, y las dos pilas tipográficas.

**Verificación**

```
mvn clean test
mvn spring-boot:run        # /salud responde 200
psql -U axon -d axon -c "\dt"
```

---

## H1 · Identidad · HU-01 y HU-02

Pantallas: `01-login-paciente.png`, `14-login-medico.png`.

Login de paciente por cédula, login de profesional por idoneidad. Dos roles separados. Cierre de
sesión. Registro de intentos fallidos. Carga de los datos sintéticos de la sección 8 de la
especificación, con los siete registros de Ana. Los archivos de ejemplo llegan con PB-13 y se
sirven en H2 (DEC-15).

Las dos pantallas se ven distintas: la del profesional usa el fondo oscuro `--pro` (DEC-09).

**Verificación**

- Sin sesión, `/cartilla` redirige y no filtra nada del contenido.
- Un profesional autenticado en `/cartilla` recibe 403.
- Un paciente autenticado en `/pro/canjear` recibe 403.
- Credenciales malas no dicen cuál de los dos datos falló.
- Sesión expirada deja de dar acceso.

---

## H1b · Registro de paciente · HU-13 (CR-14)

Sin captura: el diseño v4 no trae esta pantalla (DEC-16). Se compone con los elementos del login del
paciente (`docs/UI.md`, pantalla 01b). No es una de las cinco historias de la meta; se hace antes
que H2 porque es identidad y porque sin él la app no se prueba con un usuario propio.

`GET /registro` y `POST /registro`, públicos. Cédula, nombre, clave y confirmación; validación en
servidor; clave con BCrypt (`PasswordEncoder` que ya existe); cédula única. Al terminar redirige al
login con un aviso de cuenta creada, sin abrir sesión. Cédula repetida: mensaje neutro. El botón
"Registrarme" del login del paciente lleva a `/registro`; el del profesional sigue con el aviso de
fuera de alcance (DEC-12). Las reglas del formulario están en P-15: hasta resolverlas, se usan las
propuestas que ahí se listan y se anotan como provisionales.

**Verificación**

```
mvn clean test
```

- Registrar una cédula nueva crea la cuenta, redirige al login con aviso y no abre sesión.
- Entrar con esa cuenta lleva a una cartilla vacía y a nada de otra paciente.
- Cédula repetida devuelve un aviso neutro que no confirma que la cédula existe.
- Cada dato faltante o inválido se nombra en el mensaje.
- En la base la clave está con BCrypt y no aparece en respuesta ni log.
- Un profesional autenticado en `/registro` no crea cuentas (403).
- No hay ruta que registre profesionales.

---

## H2 · Cartilla · HU-04

Pantallas: `02-cartilla.png`, `03-registro-foto.png`, `04-registro-pdf.png`,
`05-documento-no-carga.png`, `06-registro-sin-documento.png`.

Listado agrupado por categoría y ordenado por fecha descendente. Detalle del registro. Etiqueta de
procedencia con el trazo correcto. Endpoint `/documento/{id}` que valida titularidad. Visor con sus
tres estados: cargando, error con reintento, y sin documento.

`procedencia` se deriva de la existencia del documento; no se escribe a mano.

**Verificación**

- Ana ve sus siete registros en cinco grupos.
- Pedir `/cartilla/{id}` de un registro ajeno devuelve **404, no 403**. Un 403 confirmaría que el
  registro existe.
- Adivinar `/documento/{uuid}` devuelve 404.
- Borrar a mano el archivo del disco deja el registro visible con el estado de error.

---

## H3 · Permisos · HU-07 y HU-09

Pantallas: `09-compartir.png`, `10-codigo.png`, `11-permisos.png`.

Selección de categorías y vigencia. Generador de código con el alfabeto de la especificación.
Pantalla del código con el contador corriendo. Lista de permisos con los tres estados. Revocación
inmediata.

**Verificación**

```
mvn test -Dtest=CodigoGeneratorTest
```

Esa prueba (CP-16) comprueba que en diez mil códigos no aparece ninguna `I`, `O`, `0`, `1`, `5` ni `8`.

- Un permiso con `vence_en` en el pasado se muestra vencido sin que nada lo actualice en la base.
- Revocar deja el código inservible de inmediato.
- La pantalla de compartir muestra qué queda fuera, no solo qué entra.

---

## H4 · Canje y consulta · HU-08

Pantallas: `15-canjear.png`, `16-codigo-invalido.png`, `17-consulta.png`, `18-fuera-permiso.png`.

**Este es el hito que demuestra el producto.** Si algo se va a hacer bien, es este.

Canje del código, vinculación al profesional autenticado, vista con las categorías autorizadas.
Tres mensajes distintos para inválido, vencido y revocado. Denegación explicada al pedir una
categoría fuera del alcance, con el botón de solicitar ampliación. Aviso de que la cartilla no es un
expediente completo. La consulta abierta se vacía sola si el permiso se revoca o vence (CR-15,
DEC-19); el mecanismo se decide antes de empezar (P-16).

**Verificación**

- Un permiso de `MEDICAMENTOS` no expone ni un byte de `LABORATORIOS`. Compruébalo con `curl` sobre
  el HTML servido y `grep`, no mirando la pantalla. Ocultar en la plantilla no cuenta.
- Canjear un código ya canjeado por otro profesional se rechaza.
- Cada consulta y cada denegación deja su evento en la bitácora.
- Los tres mensajes de código inválido son distintos entre sí.
- Con la consulta abierta en otro dispositivo, revocar el permiso la vacía sin recargar.

---

## H5 · Bitácora · HU-10

Pantalla: `13-actividad.png`.

Vista de actividad en orden descendente, con las tres marcas: acciones propias, consulta autorizada
y acceso de emergencia. Sin edición ni borrado.

**Verificación**

- `rg -n "bitacora" --type java` no debe mostrar ningún update ni delete.
- No existe ninguna ruta POST, PUT o DELETE que toque esa tabla.

---

## H6 · Pruebas y pipeline

Los casos de fase 1 de `docs/CRITERIOS.md`: CP-01, 02, 03, 05, 06, 08, 09, 10, 11, 12, 15, 16, 17 y 18
(CRITERIOS manda: CP-17 y CP-18 entraron con CR-14). Además, el recorrido de aceptación de abajo en una sola prueba.
`.gitlab-ci.yml` con build, test, deploy-test y e2e. Antes de empezar, resuelve P-11 de
`docs/DECISIONES.md`: cómo llega el código de GitHub a GitLab.

**Verificación**

```
mvn verify -Pe2e
```

Los catorce casos y el recorrido pasan, y el pipeline termina en verde.

---

### Recorrido de aceptación de la fase 1

Cuando H6 cierre, esto corre de principio a fin sin tocar la base a mano. Es el video de la Sprint
Review:

1. Ana entra con su cédula y ve su cartilla, con las procedencias visibles.
2. Abre un registro y ve el documento original.
3. Comparte solo medicamentos y alergias, por dos horas.
4. La Dra. Rivera entra con su idoneidad. No ve ninguna cartilla.
5. Canjea el código y ve medicamentos y alergias.
6. Pide vacunas y recibe la denegación explicada.
7. Ana revoca el permiso.
8. Sin que la Dra. Rivera recargue, su pantalla deja de mostrar la cartilla (CR-15).
9. Ana abre Actividad y encuentra los cinco eventos, incluido el denegado.

---

# Fase 2 · El resto

## H7 · Agregar un registro · HU-03

Se hace en el Sprint 3, justo después de H2 (DEC-23).

Pantallas: `07-agregar.png`, `07b-validacion.png`.

Captura con `<input type="file" accept="image/*" capture="environment">`. Nada de `getUserMedia`.
Subida de imagen o PDF, almacenamiento con nombre UUID fuera del directorio público. Validación que
nombra el dato que falta. El botón cambia de texto según haya documento.

## H8 · Corregir y eliminar · HU-05

Edición de categoría, fecha y origen. Eliminación con confirmación. Al eliminar se borra el archivo
pero se inserta `REGISTRO_ELIMINADO` y no se toca ningún evento anterior.

**Verificación:** una prueba que compruebe que el conteo de filas de `bitacora` no baja tras borrar.

## H9 · Emergencia · HU-06 y HU-12

Pantallas: `12-emergencia-paciente.png`, `19-confirmar-emergencia.png`,
`20-ficha-emergencia-medico.png`.

Antes de empezar, resuelve con el equipo la decisión pendiente 1 de `docs/ESPEC.md`: cómo identifica
el profesional al paciente sin código.

**Verificación:** una ficha sin ítems marcados devuelve una vista vacía, no los datos del paciente.

## H10 · Seguridad y PWA

OWASP ZAP en modo baseline dentro del pipeline, con el reporte como artefacto. Los casos de fase 2
quedan cubiertos en su hito: CP-04 en H7, CP-07 en H8, CP-13 y CP-14 en H9.
`manifest.webmanifest`, íconos y service worker mínimo. Comprobación en el emulador de Android
contra `http://10.0.2.2:8080`.
