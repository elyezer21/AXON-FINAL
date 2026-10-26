# AXON · Interfaz

Las capturas del diseño están en `docs/pantallas/`, numeradas igual que las secciones de aquí.
**Abre solo las del hito que estás haciendo.** Son imágenes: cada una que abras cuesta contexto.

Los textos de este archivo son los definitivos. **No los reescribas ni los mejores.** Varios salen
directamente de un requisito y su redacción es parte del cumplimiento.

> **Actualización (DEC-09, 2026-09-28).** En lo visual manda el diseño v4:
> `docs/diseno-v4/AXON v4.dc.html`, implementado en `src/main/resources/static/css/axon.css`.
> La paleta cálida de abajo y las capturas de `docs/pantallas/` quedan como historia. La
> estructura, los textos y los `data-testid` de este archivo siguen vigentes salvo donde v4 los
> cambia (por ejemplo, el login del paciente).

---

## 1. Sistema visual (anterior a v4)

Colores muestreados del diseño, no inventados. Van como variables CSS en `:root`.

```css
--papel:        #F6F2EA;   /* fondo de toda la app del paciente */
--campo:        #FCFCFC;   /* fondo de inputs */
--linea:        #E4DDCF;   /* separadores y bordes */
--tinta:        #2D251C;   /* texto principal, botones, fondo del profesional */
--tenue:        #8B8B8B;   /* metadatos, etiquetas pequeñas */
--activo:       #374F9D;   /* permiso vigente, contador de tiempo */
--alerta:       #A9241E;   /* denegado, revocar, emergencia */
--alerta-suave: #F2E6DE;   /* fondo de los avisos de denegación */
```

**Tipografía.** Dos familias, con papeles distintos y sin mezclarse:

- **Serif** para todo el contenido: títulos, nombres de medicamento, datos clínicos, párrafos.
  Pila: `Georgia, 'Times New Roman', serif`.
- **Monoespaciada** para metadatos y etiquetas del sistema: fechas, nombres de institución,
  encabezados de grupo, códigos, notas al pie. Pila:
  `ui-monospace, 'SF Mono', Consolas, monospace`.

La regla que hace que se vea así: **el dato clínico pesa más que la etiqueta del sistema.**
"Losartán 50 mg" va en serif grande; "enero 2026 · Clínica del Este" va en monoespaciada pequeña y
gris. En la mayoría de apps de salud es al revés.

**Las etiquetas de sección van en minúscula**, en monoespaciada, con una línea de puntos que llega
hasta el contador de la derecha: `diagnósticos y antecedentes ———— 2 registros`.

**Procedencia.** Se distingue por el trazo del borde, no por el color, porque el documento se
imprime en blanco y negro.

- `lo dijo la paciente` → borde punteado, texto en cursiva, color `--tenue`
- `con documento · imagen` o `con documento · pdf` → borde sólido, fondo `--tinta`, texto claro

**El profesional usa fondo `--tinta` con texto claro.** Es otra puerta y tiene que notarse desde el
primer segundo.

**La ficha de emergencia es la única pantalla con cabecera de fondo pleno** en `--alerta`.

---

## 2. Estructura común

**Barra superior del paciente:** hora a la izquierda, `axon` centrado en monoespaciada, y
`cambiar de sesión` a la derecha como enlace subrayado.

**Barra inferior del paciente**, siempre presente, cinco destinos:
`Cartilla · Compartir · Permisos · Emergencia · Actividad`. El activo en negrita.

**Barra superior del profesional:** `axon · profesional`, luego `Dra. Rivera · MED-4471` en tenue,
y un botón `salir` a la derecha. **No hay barra inferior.**

---

## 3. Pantallas del paciente

### 01 · Login

Logo, luego `AXON` grande en serif, y debajo:

> Tus documentos médicos, en tu teléfono. Tú decides quién los ve y por cuánto tiempo.

Campos: `cédula`, `clave`. Botón `Entrar`.
Separado por una línea de puntos, abajo:

> ¿Eres médico y te dieron un código?

Botón secundario `Entrar como profesional`.

### 01b · Registro (CR-14, DEC-16; el diseño v4 no lo trae)

Misma estructura y hero oscuro que el login del paciente; a la derecha, el formulario. Se compone con
los campos, botones y avisos que ya existen en `axon.css`. **Textos provisionales** (P-07, P-15).

> **Crear cuenta**
> Con tu cédula y una clave para AXON.

Campos: `cédula`, `nombre`, `clave`, `repite tu clave`. Botón `Crear mi cuenta`. Debajo:
`¿Ya tienes cuenta? Entrar`, que vuelve al login.

Errores: cada uno **nombra el dato**, nunca «campos obligatorios». Ejemplos: `Falta tu cédula.` ·
`La cédula no tiene el formato 8-912-2043.` · `Falta tu nombre.` ·
`La clave debe tener al menos 8 caracteres.` · `Las dos claves no coinciden.`
Agregados en H1b, también provisionales: `Falta tu clave.` · `Falta repetir tu clave.` ·
`La clave no puede ser tu cédula.` · `La clave es demasiado larga.` (más de 72 bytes, el tope de
BCrypt) · `El nombre puede tener hasta 120 caracteres.` Un mensaje por dato: si falta, no se agrega
el de formato.

Cédula que ya tiene cuenta, sin confirmarlo:

> No pudimos crear la cuenta con esos datos. Si ya te registraste, entra con tu cédula y tu clave.

Al crearla, va al login con un aviso: `Tu cuenta está lista. Entra con tu cédula y tu clave.`

`data-testid`: `campo-cedula`, `campo-nombre`, `campo-clave`, `campo-clave-confirmar`,
`boton-crear-cuenta`, `enlace-entrar`, `alerta-registro`, `aviso-cuenta-creada`.

### 02 · Mi cartilla

Título `Mi cartilla` con el conteo a la derecha: `7 registros`.
Grupos por categoría, en el orden del enum. Dentro de cada grupo, fecha descendente.

Cada registro: título en serif, luego `mes año · Institución` en monoespaciada tenue, luego la
etiqueta de procedencia. Cuando no hay institución: `Sin institución anotada`.

**Estado vacío:** invita a fotografiar el primer papel. No explica la aplicación.

### 03 y 04 · Detalle del registro

`← mi cartilla` arriba. El documento ocupa la parte superior, grande. Si es PDF se muestra como hoja
dentro del mismo marco, con `pdf · página 1 de 1` y `página siguiente →` cuando aplique.

Debajo, título y subtítulo, luego las filas: `categoría`, `fecha`, `institución`, `procedencia`.
Después, en monoespaciada pequeña:

> el documento se abre dentro de este registro y de tu sesión · no tiene dirección propia que se
> pueda compartir

Al final, `corregir` y `eliminar` como enlaces, no como botones, para que no le compitan a la
lectura. `eliminar` en `--alerta`.

### 05 · Documento que no carga

Recuadro arriba en lugar del documento:

> **El documento no cargó**
> El registro y sus datos están intactos. Puede ser tu conexión: vuelve a intentar.

Botón `Volver a intentar`. Los datos del registro siguen abajo, completos.

### 06 · Registro sin documento

Recuadro de borde punteado:

> **Sin documento**
> Lo escribiste tú, sin adjuntar el papel. El médico lo verá marcado así. Si tienes el documento,
> adjúntalo.

Botón `Fotografiar el papel`. La fila de procedencia dice `Lo dijo la paciente, sin documento`.

### 07 · Agregar un registro

`← cancelar` arriba. Zona de captura:

> **Tomar la foto del papel**
> se abre la cámara del navegador

Debajo, enlace `O adjunta otro archivo` (galería, archivos o PDF; sin cámara forzada) y, bajo él, en
monoespaciada tenue: `JPG, PNG, WebP o PDF · hasta 10 MB` (DEC-27; el tope sigue provisional, P-18).

Aviso en recuadro punteado:

> El documento es opcional. Si lo guardas sin adjuntar nada, el registro queda marcado *lo dijo la
> paciente*, y el médico lo verá así.

Campos, en este orden: `qué dice el papel` (texto libre), `qué es` (las cinco categorías en filas
completas, no en chips, porque los nombres son largos), `cuándo` (fecha), `dónde te lo dieron`.

**Validación.** Nunca "campos obligatorios". Se listan arriba del formulario, en el orden en que
aparecen los campos:

> **Para guardarlo nos faltan estos datos:**
> Qué dice el papel: el medicamento, la vacuna o el examen.
> De qué se trata, entre las cinco categorías.
> La fecha que aparece en el papel.

**El botón cambia de texto** según haya documento adjunto: `Guardar con documento` o
`Guardar sin documento`.

### 09 · Compartir

> **H3 (DEC-29).** En 09, 10 y 11 mandan los textos de v4 donde cambian los de aquí: botón `Generar el código`
> (`Marca al menos una categoría` sin ninguna marcada), propósitos `Consulta general`, `Entrega de resultados`,
> `Segunda opinión` y `Control prenatal`, y en 11 el título `Quién puede ver tu cartilla`. Ninguna categoría viene
> marcada. Lista vacía, provisional (P-07): `Todavía no has compartido tu cartilla.`

Título: `¿Qué le vas a mostrar?`

Las cinco categorías con casilla y conteo debajo de cada una (`2 registros`). Las no marcadas se ven
atenuadas.

Debajo, bajo la etiqueta `queda fuera`, la lista de las no marcadas y esta línea:

> El médico no lo ve ni sabe que existe.

Luego `por cuánto tiempo`: `15 min` · `2 horas` · `24 horas`.
Luego `para qué`: desplegable con `Consulta general`, `Entrega de resultados`, `Control`, `Otro`.

Botón `Crear el código`.

### 10 · El código

Título `Dicta este código`, con el propósito a la derecha en tenue.

El código grande, en monoespaciada, dentro de un marco. Debajo, en pequeño, el mismo código y:

> el médico lo teclea en su cuenta profesional

Luego la franja de estado, en `--activo`: `● Permiso activo` a la izquierda y el tiempo restante a
la derecha, contando.

Después `podrá ver` con las categorías, y `Queda fuera: ...` con las demás.

Botones: `Ver mis permisos` y `Revocar este permiso` (este en `--alerta`).

### 11 · Permisos

Título `Permisos`. Una tarjeta por permiso, con el código en monoespaciada arriba a la derecha.

El estado va arriba a la izquierda y se distingue por marca y trazo, no solo por color:

- `● activo · 1 h 59 min` → punto lleno, borde sólido, color `--activo`
- `○ vencido` → círculo vacío, borde punteado, color `--tenue`
- `☒ revocado por ti` → aspa, borde sólido, color `--alerta`

Dentro: quién lo canjeó, o `Sin canjear` si nadie todavía. Luego `Alcance: ...` y
`Propósito · generado ...`.

Solo los activos muestran `Revocar ahora`.

Al revocar, avisar que ese código deja de servir y que la bitácora no se borra.

### 12 · Ficha de emergencia

> **Ficha de emergencia**
> Si llegas a una urgencia y no puedes hablar, esto es **lo único** que un médico podrá ver, sin
> código de por medio. Lo eliges tú, línea por línea.

Lista con casillas. Cada línea lleva su etiqueta en monoespaciada arriba y el dato en serif debajo:
`alergias graves`, `medicamentos críticos`, `condición relevante`, `grupo sanguíneo`,
`contacto de emergencia`.

Al final, un recuadro de resumen que se arma con lo marcado:

> En urgencias se verán **alergias graves, medicamentos críticos, contacto de emergencia** y nada
> más: ni tus documentos, ni tu bitácora, ni el resto de la cartilla.
> *cada apertura queda registrada en Actividad y te llega una notificación*

**Ficha vacía:** el resumen dice que no se verá nada y la ficha no expone ningún dato.

### 13 · Actividad

> **Actividad**
> no se puede editar ni borrar · 4 entradas

Cada entrada con su marca a la izquierda:

- `○` acciones propias del paciente, con el actor en `Tú`
- `■` consulta autorizada de un profesional
- `◆` acceso de emergencia, con el actor en `--alerta`

Formato: actor en serif negrita, descripción en serif, y abajo `fecha · tipo de evento` en
monoespaciada tenue.

Ejemplos reales del diseño:

> **Tú** · Generaste el código AFT-UN4 para medicamentos y alergias · *ahora mismo · tú*
> **Dr. Solís · Laboratorio Santa Ana** · Canjeó R4T-9NC y vio laboratorios y estudios · *hoy 9:02 · consulta autorizada*
> **Dra. Batista · Urgencias** · Abrió tu ficha de emergencia · paciente inconsciente tras caída · *12 ago, 11:20 p. m. · acceso de emergencia*

---

## 4. Pantallas del profesional

### 14 · Login profesional

Fondo `--tinta`. Etiqueta `acceso profesional` arriba.

> **Entra con tu cuenta y canjea el código del paciente.**
> Tener cuenta no te da acceso a ninguna cartilla. El acceso lo abre el paciente, un código a la vez.

Campos `idoneidad` y `clave`. Botón `Entrar`.
Abajo, enlace `soy paciente, no médico`.

En el diseño hay un botón `Entrar con huella · 2 segundos`. **No se implementa en el MVP.** Déjalo
fuera; está documentado como evolución.

### 15 · Canjear

> **H4 (DEC-34).** En 15 a 18 mandan los textos de v4 donde cambian los de aquí: en 16, `Ese código ya venció` con «El
> permiso tenía una duración fijada por la paciente y se cumplió…» y `La paciente revocó este código` con «Lo cortó antes
> de que venciera…», cada uno con su etiqueta (`Código inválido`, `Código vencido`, `Código revocado`). La cabecera de 17
> lleva el nombre sin la edad. El botón de emergencia de 15 llega con H9. Con la consulta abierta, si el permiso se corta,
> la pantalla muestra esos mismos textos (DEC-30).

> **Teclea el código del paciente**
> Seis caracteres, sin distinguir mayúsculas. Solo verás lo que ese código autorice, mientras esté
> vigente.

Campo con máscara `— — — - — — —`. Botón `Canjear`.

Al pie, en monoespaciada tenue:

> aquí no hay buscador de pacientes, ni historial, ni sugerencias · esta pantalla está vacía a
> propósito

Y separado, el botón en `--alerta`: `Paciente inconsciente · ficha de emergencia`.

### 16 · Código que no sirve

Tres mensajes distintos. Nunca un error genérico.

**Inválido:**
> **Ese código no existe**
> Revise los seis caracteres con la paciente. No hay O ni I ni números 0, 1, 5 y 8 para evitar
> confusiones.

**Vencido:**
> **Ese código ya venció**
> Pídale a la paciente que genere uno nuevo desde Compartir.

**Revocado:**
> **La paciente cerró este acceso**
> El permiso fue revocado. Si lo necesita, pídale uno nuevo.

### 17 · Consulta autorizada

Cabecera: `Ana Cedeño · 34 años`, el propósito a la izquierda y el tiempo restante a la derecha en
`--activo`, contando.

Aviso en recuadro, siempre visible:

> Esta cartilla contiene **lo que la paciente registró**. No es un expediente clínico completo: la
> ausencia de un dato no significa ausencia de la condición.

Luego `autorizado por la paciente` con las categorías, y los registros. Cada uno con su procedencia
y, si tiene documento, el enlace `abrir el documento`.

Al final:

> ¿Necesita algo que no está aquí? Pídaselo a la paciente.

Un botón por cada categoría no autorizada: `Pedir vacunas`, `Pedir diagnósticos y antecedentes`, etc.

### 18 · Fuera del permiso

> **Vacunas no está en este permiso**
> La paciente no incluyó esta categoría en el código que le dio. No es una falla del sistema: es el
> sistema haciendo su trabajo.

Luego `lo que sí autorizó` con las categorías del permiso, y un recuadro:

> Pídale que agregue **vacunas** desde su teléfono: entra a Compartir, marca la categoría y el
> permiso se amplía con el mismo código.

Al pie: *este intento quedó anotado en la actividad de la paciente*.
Botón `Volver a lo autorizado`.

### 19 · Confirmar emergencia

Recuadro en `--alerta`:

> **¿Abrir la ficha de emergencia?**
> Solo para pacientes que no pueden autorizar. Queda registrado con tu nombre e idoneidad, y el
> paciente será notificado.

Desplegable `motivo` con: `Paciente inconsciente`, `Paciente no puede comunicarse`,
`Emergencia con riesgo vital`, `Otro`. Si es `Otro`, se habilita un campo de texto obligatorio.

Botones `Abrir ficha` y `Cancelar`.

### 20 · Ficha de emergencia

Cabecera de fondo pleno en `--alerta`:

> ◆ acceso de emergencia
> **Ana Cedeño · 34 años**
> Paciente inconsciente · ahora mismo

Aviso:

> Esta ficha contiene **solo lo que la paciente preconfiguró** para una urgencia. No es su cartilla,
> no es un expediente, y puede estar incompleta.
> *este acceso quedó registrado con su idoneidad · la paciente ya fue notificada*

Luego las secciones marcadas por la paciente, cada una con su etiqueta en monoespaciada y el dato en
serif grande.

Botón `Cerrar la ficha`.

---

## 5. Identificadores de prueba

Selenium selecciona por `data-testid`. Convención, en kebab-case:

| Patrón | Ejemplo |
|---|---|
| Campo de formulario | `campo-cedula`, `campo-clave`, `campo-codigo`, `campo-fecha` |
| Botón de acción | `boton-entrar`, `boton-canjear`, `boton-guardar`, `boton-revocar` |
| Elemento de lista | `registro-{id}`, `permiso-{id}`, `evento-{id}` |
| Grupo de categoría | `grupo-medicamentos`, `grupo-vacunas` |
| Casilla de categoría | `categoria-vacunas` |
| Estado o aviso | `alerta-fuera-de-alcance`, `alerta-codigo-invalido`, `estado-permiso-activo` |
| Procedencia | `procedencia-{id}` con valor `autodeclarado` o `con-documento` |
| Navegación | `nav-cartilla`, `nav-compartir`, `nav-permisos` |

Nunca selectores por clase de estilo, por texto visible ni por posición.

---

## 6. Textos que v4 no traía (DEC-37)

Los redactó la app en H1 a H7 y la Planning del Sprint 6 los dejó definitivos. Se usan tal cual, como el resto de
este archivo. H8 y H9 agregan aquí los suyos.

| Pantalla | Situación | Texto |
|---|---|---|
| 01 Login | Cédula o clave que no coinciden | `La cédula o la clave no coinciden. Revisa los dos datos.` |
| 01b Registro | Datos que faltan | `Falta tu cédula.` · `Falta tu nombre.` · `Falta tu clave.` · `Falta repetir tu clave.` |
| 01b Registro | Cédula y clave | `La cédula no tiene el formato 8-912-2043.` · `La clave debe tener al menos 8 caracteres.` · `La clave no puede ser tu cédula.` · `Las dos claves no coinciden.` |
| 07 Agregar | Documento | `El documento tiene que ser una foto (JPG, PNG o WebP) o un PDF.` · `El documento pesa más de 10 MB.` · `Adjunta un solo documento: la foto o el otro archivo.` |
| 07 Agregar y corregir | Fecha futura (DEC-39) | `La fecha no puede ser posterior a hoy.` |
| 11 Permisos | Lista vacía | `Todavía no has compartido tu cartilla.` |
| 13 Actividad | Lista vacía | `Todavía no hay nada en tu actividad.` |
| 14 Login profesional | Idoneidad o clave que no coinciden | `La idoneidad o la clave no coinciden. Revisa los dos datos.` |
| 15 y 16 Canje | Código vacío, ya canjeado y tope | `Falta el código` · `Ese código ya lo canjeó otro profesional` · `Demasiados intentos` (DEC-34) |
| 17 Consulta | Sin registros en el alcance | `La paciente no tiene registros en lo que autorizó.` |
| 403 | Sin acceso | `No tienes acceso a esta página` |
| 03 y 04 Detalle (H8) | Confirmar la eliminación | `¿Eliminar este registro?` · `Sale de tu cartilla y de los permisos que tienes vigentes. Lo que ya quedó en tu actividad no se borra.` · con documento, además: `El documento también se borra.` · botones `Sí, eliminar` y `Cancelar` |
| Corregir (H8) | Encabezado y botón | Etiqueta `Corregir`, el título del registro y `Corrige de qué se trata, la fecha o dónde te lo dieron.` · botón `Guardar la corrección`, o `Guardar con documento` si se adjunta |
| Corregir (H8, DEC-40) | Registro sin documento | `Fotografiar el papel` · `Lo escribiste tú, sin adjuntar el papel. Si lo adjuntas ahora, el médico lo verá con documento.` |
| 13 Actividad (H8) | Registro eliminado | `Eliminaste «título», de Categoría` |
| 12 Emergencia (H9, DEC-42) | Ficha vacía | `Tu ficha está vacía: en urgencias no se verá ningún dato tuyo.` |
| 12 Emergencia (H9) | Al guardar y sin registros | `Guardamos tu ficha.` · botón `Guardar la ficha` · sin registros: `Todavía no tienes registros. Agrega uno a tu cartilla y luego elige si va en la ficha.` |
