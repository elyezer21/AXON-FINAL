# Registro de decisiones

Qué se decidió, por qué y qué se descartó. Sirve para tres cosas: que nadie rediscuta lo ya
decidido, que el agente no invente, y que la sección de gestión de cada sprint tenga evidencia.

**Cómo se agrega:** con `/registrar-decision`, o a mano copiando el formato. Numeración corrida,
nunca se reutiliza un número. Una decisión que se revierte no se borra: se agrega una nueva que la
reemplaza y se marca la vieja como `reemplazada por DEC-NN`.

**Diferencia con `CAMBIOS.md`:** si la decisión cambia un requisito, una historia, un criterio o un
caso de prueba ya entregado, además va un CR en `CAMBIOS.md`.

---

## Pendientes

Lo que falta decidir. Quien lo resuelva lo mueve a "Tomadas" con número DEC. «Quién decide» sigue los roles del
equipo desde el 20 de octubre (PR #22): María es la PO y Justine lleva la interfaz y el backend.

| ID | Pregunta | Bloquea | Quién decide |
|---|---|---|---|
| — | Ninguna. Las preguntas abiertas (P-03, P-04, P-05, P-08, P-12, P-15 y P-17) se cerraron en el Sprint 10 con DEC-50 a DEC-55. | — | — |

---

## Tomadas

### DEC-01 · 2026-09-24 · Dos repositorios: privado del equipo y público de portafolio
- **Contexto:** el equipo necesita un lugar para archivos internos (agénticos, plan, entregas) y
  Hernán quiere un repo público para portafolio.
- **Decisión:** `hernansolano/axon-team` (privado) es donde se trabaja. `hernansolano/axon`
  (público) se genera con `scripts/publicar.sh`: una foto de `main` sin lo marcado `export-ignore`
  en `.gitattributes`, sin historial, un commit por versión.
- **Descartado:** espejo completo (publicaría lo interno); una rama pública (el historial filtra);
  `git filter-repo` en cada publicación (frágil y reescribe historia).
- **Consecuencia:** todo archivo privado nuevo se marca `export-ignore` en el mismo commit.

### DEC-02 · 2026-09-24 · Ningún secreto entra a ningún repo
- **Decisión:** credenciales en `.env` local (ignorado), secretos del CI en las variables del CI, y
  entre personas por un gestor de contraseñas compartido. En el repo solo `.env.example`.
- **Por qué:** lo que entra al historial no sale, y el privado se clona en cinco máquinas.

### DEC-03 · 2026-09-24 · Manda la numeración de casos de prueba del docx del Sprint 1
- **Decisión:** `docs/CRITERIOS.md` y `PLAN.md` se renumeran según la sección 3.4 del docx. Los dos
  casos que solo existían en el repo pasan a CP-15 y CP-16. Ver CR-13.
- **Por qué:** el docx ya fue entregado y evaluado; la acción 7 de la retro cita esa numeración.

### DEC-04 · 2026-09-24 · Se descarta el prototipo HTML
- **Decisión:** se borra `prototipo/`. Queda en el historial (commit `22c22fc`).
- **Por qué:** cumplió su función de validar el recorrido; la implementación real es Spring +
  Thymeleaf. Las preguntas que dejó abiertas pasaron a P-05…P-10.

### DEC-05 · 2026-09-24 · Ramas por PB y atribución solo del autor
- **Decisión:** una rama corta por PB (`pb-10-canje`), entra a `main` por pull request. Todo commit y
  todo push llevan solo al autor configurado en `git config`; nada de `Co-Authored-By` ni firmas de
  herramientas. Lo hacen cumplir `githooks/commit-msg` y `githooks/pre-push`.
- **Descartado:** una rama por persona (acumula divergencia y esconde el trabajo hasta el final).

### DEC-06 · 2026-09-24 · Las entregas solo en el repo privado
- **Decisión:** los docx de cada sprint van en `docs/entregas/`, marcados `export-ignore`.
- **Por qué:** contienen datos personales del equipo (cédulas).

### DEC-07 · 2026-09-27 · PostgreSQL 17 como versión única
- **Contexto:** la guía pedía PostgreSQL 16 sin justificación, y nadie la había instalado todavía.
- **Decisión:** todo el equipo instala PostgreSQL 17 y la imagen de Postgres del CI usa la misma
  versión mayor. Aplicado en `INICIO.md` y `docs/HERRAMIENTAS.md`.
- **Descartado:** 16 (más vieja sin motivo, soporte hasta nov 2028); 18 (la Flyway de Spring Boot
  puede avisar "upgrade recommended"). La 17 tiene soporte hasta nov 2029.

### DEC-08 · 2026-09-28 · El repo público lleva solo README y código
- **Contexto:** DEC-01 publicaba `docs/ESPEC.md`, `UI.md`, `CRITERIOS.md` y las capturas, y el
  README tenía equipo, docente, grupo e instrucciones de desarrollo.
- **Decisión:** toda la carpeta `docs/` es `export-ignore`, y `publicar.sh` rechaza cualquier `docs/`.
  El README es solo la descripción general de la app. Precisa DEC-01.
- **Descartado:** publicar la especificación y el diseño (exponen el proceso y los datos de prueba).

### DEC-09 · 2026-09-28 · El diseño v4 es la fuente visual
- **Contexto:** el diseño cambió respecto de las capturas `docs/pantallas/` y de `docs/UI.md` §1
  (paleta cálida papel/tinta). El equipo entregó el handoff `AXON v4.dc.html`.
- **Decisión:** `docs/diseno-v4/AXON v4.dc.html` es la guía de diseño: paleta fría en `oklch`,
  Montserrat/Questrial para la marca, Figtree para la interfaz, Instrument Serif para los títulos,
  Geist Mono para códigos y contadores, Material Symbols Rounded para los iconos. Manda sobre
  `UI.md` §1 y sobre las capturas en lo visual. Los textos y la estructura de `UI.md` siguen
  vigentes salvo donde v4 los cambia.
- **Descartado:** mantener la paleta cálida; abrir el HTML como prototipo en producción (usa un
  runtime propio, `support.js`, que no se implementa).
- **Consecuencia:** `UI.md` §1 queda desactualizado y se reescribe al cerrar H1.

### DEC-10 · 2026-09-28 · Fuentes e iconos: un solo fragmento, alojamiento propio antes de H6
- **Decisión:** Google Fonts y Material Symbols se cargan desde un único fragmento Thymeleaf
  (`fragments/fuentes`). Antes de H6 se alojan en `/static` para no depender de terceros en ZAP y
  en una demo sin internet; el cambio toca solo ese fragmento y `base.css`.
- **Descartado:** alojarlos desde ya (descargar y subir archivos binarios sin necesidad todavía).
- **Cumplida (2026-10-20, H6):** el fragmento es `fragments/head.html` y la hoja `css/fuentes.css`. Se alojó el subconjunto «latin» de cada familia y Material Symbols Rounded completo (3.2 MB en `static/fonts/`, licencias en `LICENCIAS.md`); `/fonts/**` no exige sesión porque el login también las usa.

### DEC-11 · 2026-09-28 · Los `data-testid` siguen `UI.md` §5, no los ids del prototipo v4
- **Decisión:** `campo-cedula`, `campo-clave`, `boton-entrar`, `nav-cartilla`… según `UI.md` §5.
  Los ids `axon-*` y `login-*` del HTML de diseño no se usan.
- **Por qué:** los casos de prueba y la convención de `AGENTS.md` ya dependen de esos nombres.
- **Consecuencia:** "Entrar con huella" y "Cambiar de sesión" del diseño no se implementan
  (UI.md §4, pantalla 14: la huella queda fuera del MVP; el cambio de sesión es de demostración).

### DEC-12 · 2026-09-28 · El registro de cuentas queda fuera del alcance; el botón avisa (para el paciente, reemplazada por DEC-16)
- **Contexto:** ESPEC §8 siembra las cuentas y ninguna HU cubre registrarse. Sin embargo, un login
  sin "registrarse" parece un hueco a quien lo prueba. ESPEC §9 (pregunta 4) ya deja fuera la
  verificación de idoneidad.
- **Decisión:** ambos logins llevan un botón "Registrarme" que abre un aviso: el registro de
  cuentas está fuera del alcance del proyecto y las cuentas de esta versión vienen cargadas. No hay
  ruta ni formulario de alta.
- **Descartado:** implementar el alta (no hay HU ni criterios); dejar el login sin ninguna pista.
- **Consecuencia:** si el alcance cambia, hace falta HU, criterios, CP y, para profesionales, decidir
  cómo se verifica la idoneidad (P-04). Los textos del aviso son provisionales (P-07).

### DEC-13 · 2026-09-28 · El alfabeto de ESPEC §4 manda sobre los códigos de ejemplo (resuelve P-06)
- **Decisión:** el generador usa solo `ABCDEFGHJKLMNPQRSTUVWXYZ234679`. Los ejemplos con caracteres
  excluidos se reemplazaron: `R4T-88B` pasa a `R4T-9NC` y `H8N-34D` a `H7N-34D`, en `docs/UI.md` y
  en `docs/diseno-v4/`.
- **Por qué:** los códigos se dictan en voz alta; el `8` se confunde con `B` y con `S`, y el `5` con `S`.
- **Consecuencia:** CP-16 (diez mil códigos sin `I`, `O`, `0`, `1`, `5` ni `8`) sigue siendo la prueba.

### DEC-14 · 2026-09-28 · Los intentos fallidos de login se guardan en una tabla propia (resuelve P-14)
- **Contexto:** RS-01 exige registrarlos, pero `bitacora` es por paciente y su `tipo_evento` no tiene
  un evento para esto: un intento fallido puede ni siquiera corresponder a una cuenta.
- **Decisión:** tabla `intento_fallido` (V2): tipo de cuenta, identificador tecleado (recortado y sin
  caracteres de control), dirección de origen, motivo y momento. Nunca se guarda la clave. Es de
  solo inserción, con el mismo trigger que la bitácora. Si el guardado falla, el login sigue
  rechazándose y el error va al log.
- **Descartado:** un evento nuevo en `bitacora` (obliga a inventar un paciente); solo el log del
  servidor (no es consultable ni sobrevive a un reinicio).
- **Consecuencia:** no se le muestra a la paciente por ahora (no está en el diseño v4); si se quiere,
  es una decisión de H5. ESPEC §2 se actualiza con la tabla.

### DEC-15 · 2026-09-28 · Los archivos de ejemplo del sembrado son de PB-13, no de H1
- **Contexto:** `PLAN.md` H1 pedía los siete registros de Ana "y sus archivos de ejemplo". `EQUIPO.md`
  asigna esos archivos, con marca visible "SINTÉTICO", a PB-13 (Andrés), y `REVISION.md` T-03 fija
  que vivan en `src/main/resources/semilla/` y se copien al almacén al sembrar.
- **Decisión:** H1 se cierra con los registros y los documentos sembrados solo como metadatos (tamaño
  0, sin archivo). `DevDataSeeder` (solo perfil `dev` y solo contra una base local) es un adelanto
  provisional: PB-13 lo reemplaza por su migración de datos y sus archivos, y H2 los sirve.
- **Descartado:** generar aquí imágenes y PDF de relleno (pisa PB-13 y T-03) y aplazar todo H1.
- **Consecuencia:** hasta H2, abrir un documento no es posible; no hay pantalla que lo intente.

### DEC-16 · 2026-09-29 · El registro de cuenta del paciente entra al alcance (reemplaza DEC-12 para el paciente)
- **Contexto:** el Sprint 1 no incluyó registrarse; las cuentas eran sembradas (ESPEC §8). Hernán
  decidió que el paciente sí debe poder crear su cuenta.
- **Decisión:** nueva HU-13 y RF-17, PB-20 de 5 puntos provisionales, hito H1b, Sprint 2, fase 1. Tras
  registrarse la paciente va al login con un aviso y entra con su cédula y su clave: la cuenta se crea
  sin abrir sesión. Si la cédula ya tiene cuenta, el mensaje es neutro y no confirma que existe (RS-14).
  El botón "Registrarme" del login del paciente deja de mostrar el aviso de fuera de alcance.
- **Sigue igual (DEC-12):** el profesional no se registra; sus cuentas se cargan a mano y la
  verificación de la idoneidad queda fuera (ESPEC §9, pregunta 4).
- **Pendiente:** las reglas del formulario, en P-15. La recuperación de cuenta sigue en P-03.
- **Consecuencia:** CR-14. El diseño v4 no trae la pantalla: se compone con los elementos del login.

### DEC-17 · 2026-10-05 · H1b aplica las propuestas de P-15 como reglas provisionales
- **Contexto:** P-15 sigue abierta y `PLAN.md` (H1b) manda usar sus propuestas mientras tanto.
- **Decisión:** cédula provincia-tomo-asiento con provincia 1 a 13; clave de al menos 8 caracteres,
  distinta de la cédula y de hasta 72 bytes (tope de BCrypt); un mensaje por dato; la cédula repetida
  deja el formulario con el mensaje neutro; una paciente con sesión en `/registro` vuelve a su
  cartilla; sin límite de registros por origen.
- **Descartado:** validar contra el Registro Civil y aceptar `E-`, `N-` o `PE-` sin regla definida. La parte de la cédula queda reemplazada por DEC-24.
- **Riesgo aceptado (guardián, REVISAR):** el texto es neutro, pero el resultado no: una cédula nueva
  va al login y una repetida se queda en el formulario, así que se puede saber si una cédula tiene
  cuenta, y alguien puede registrar la cédula de otra persona antes que ella. No da acceso a datos.
  Sin verificar a la persona por otra vía no se evita del todo; lo acota el límite por origen de P-15.
- **Consecuencia:** los textos agregados están en `UI.md` 01b. Si P-15 cambia, se tocan
  `RegistrationForm` y `RegistrationController`.

### DEC-18 · 2026-10-05 · La demo en vivo corre en una laptop con el hotspot de un celular
- **Contexto:** el recorrido de aceptación se va a mostrar en vivo, con paciente y profesional en
  dispositivos distintos. `PLAN.md` no decía cómo.
- **Decisión:** Hernán decidió que AXON corre en una laptop (Maven y Postgres locales) conectada al
  hotspot de un celular; los demás dispositivos entran por `http://<IP-de-la-laptop>:8081`.
- **Descartado:** servidor público (Docker excluido y `deploy-test` sin destino, P-11), router propio
  y el WiFi de la universidad, que suele aislar los dispositivos entre sí.
- **Consecuencia:** permitir Java en el firewall de Windows y escribir una guía de demo (tarea
  `varios-`). Por IP local no hay HTTPS: la PWA de H10 no se instala así.

### DEC-19 · 2026-10-05 · La vista del profesional se actualiza sola al revocarse o vencer el permiso
- **Contexto:** el recorrido decía "la Dra. Rivera recarga y ya no ve nada". Para la demo en vivo
  (DEC-18), Hernán decidió que se vea sin recargar.
- **Decisión:** la vista de consulta deja de mostrar la cartilla sola cuando el permiso se revoca o
  vence. El servidor sigue decidiendo: cada solicitud vuelve a validar el permiso.
- **Pendiente:** el mecanismo y el texto, en P-16.
- **Consecuencia:** CR-15.

### DEC-20 · 2026-10-05 · Estado `hecho (falta Selenium)` en el backlog
- **Contexto:** la regla del backlog pedía todos los CP en verde para marcar `hecho`, pero los CP de
  tipo Selenium se automatizan juntos en H6. PB-02, PB-03 y PB-20 están en `main` y verificados.
- **Decisión:** el equipo decidió marcarlos `hecho (falta Selenium)`: en `main`, con su verificación y
  sus CP de servicios en verde. La nota en `BACKLOG.md` dice qué CP le falta a cada uno.
- **Descartado:** dejarlos `en curso` hasta H6, porque el sprint no mostraría el trabajo hecho.
- **Consecuencia:** H6 tiene que cerrar esos CP. Hasta entonces la velocidad se informa con esa nota.

### DEC-21 · 2026-10-05 · `/documento/{id}` usa el UUID de `ruta_almacen` y responde 404 a todo lo que no sirve
- **Contexto:** ESPEC §3 dice `/documento/{id}`; `PLAN.md` H2 y `REVISION.md` R-08 piden un UUID y 404, no 403.
- **Decisión:** el id es el UUID de `ruta_almacen`. Documento inexistente, de otra paciente, id mal formado o
  archivo borrado del disco dan el mismo 404, igual que `/cartilla/{id}` ajeno o inexistente (CP-02, CP-15).
  El archivo sale `inline`, con `no-store`, `nosniff` y `Content-Security-Policy: sandbox`, y solo si es PDF,
  JPEG, PNG o WebP; otro tipo da 404 (guardián de acceso: un HTML o SVG correría con la sesión). En H2 solo lo abre la dueña.
- **Descartado:** el id numérico de `documento` (adivinable aunque se valide); 403 para lo ajeno (confirma que existe).
- **Consecuencia:** H4 agrega al profesional con permiso vigente y escribe `CONSULTA` en cada apertura (R-08).

### DEC-22 · 2026-10-05 · El visor carga el archivo con `fetch` y muestra sus tres estados en el navegador
- **Contexto:** HU-04 §7 y las pantallas 03 a 06 piden cargando, error con reintento y sin documento.
- **Decisión:** `axon.js` pide el archivo, lo muestra desde un blob (imagen en `<img>`, PDF en `<iframe>` con el
  visor nativo) y deja el estado en `data-estado` (`cargando`, `listo`, `error`) para Selenium. Una respuesta
  redirigida (sesión vencida) cuenta como error. Sin archivo en `semilla/` (DEC-15) el sembrado guarda solo los
  metadatos y el visor muestra «El documento no cargó». Fotografiar, corregir y eliminar quedan deshabilitados hasta H7 y H8.
- **Descartado:** `<img src>` o `<iframe src>` directos a la ruta (no detectan el error del PDF); generar archivos de relleno (DEC-15).

### DEC-23 · 2026-10-06 · H7 (agregar un registro) se adelanta al Sprint 3, antes de H3 (resuelve P-13)
- **Contexto:** la retro del Sprint 1 prometió la carga de registros; `PLAN.md` la dejaba en la fase 2. H3 sin H4 no
  se puede demostrar (un código que nadie canjea) y quedan 5 o 6 sprints.
- **Decisión:** el equipo decide una historia completa por Review. Sprint 3: H2, PB-13 y H7 («mi cartilla es mía»).
  Sprint 4: H3 y H4 juntos (la demo del canje). Sprint 5: H5 y H6. Después: H8, H9 y H10. H7 sigue sus reglas
  de `PLAN.md` y reutiliza el almacén y los tipos permitidos de H2 (DEC-21).
- **Descartado:** H3 en el Sprint 3 (media historia en la Review); H7 hasta el Sprint 5 (incumple la retro).
- **Consecuencia:** el Sprint 4 queda en 24 puntos (21 sin PB-19, que se recorta primero) y exige decidir P-16 antes. Si H7 cierra antes del viernes, H3 puede empezar.

### DEC-24 · 2026-10-06 · La cédula acepta todas las variantes panameñas (resuelve la parte de cédula de P-15)
- **Contexto:** DEC-17 solo aceptaba provincia-tomo-asiento (1 a 13) y dejaba fuera a extranjeros, naturalizados,
  nacidos en el extranjero y los registros `AV` y `PI`: esas pacientes no podían crear su cuenta.
- **Decisión:** el patrón de `github.com/merlos/cedula-panama` (MIT): `PE`, `E`, `N` o provincia 1 a 13 con sufijo
  `AV` o `PI` opcional, tomo de 1 a 4 dígitos y asiento de 1 a 6. Vive en `Cedula.java`. La cédula se guarda y se
  busca en mayúsculas y sin espacios, así que `pe-8-1234` y `PE-8-1234` son la misma cuenta, también en el login
  y en los intentos fallidos.
  Sigue sin validarse contra el Registro Civil. El mensaje de error de `UI.md` no cambia.
- **Descartado:** dejar el formato provisional (excluye pacientes reales); un patrón por tipo con mensajes distintos.

### DEC-25 · 2026-10-07 · Los datos de ESPEC §8 los siembra `DevDataSeeder`, no una migración de Flyway (PB-13)
- **Contexto:** `EQUIPO.md` pide los datos de PB-13 «como migración de datos», y DEC-15 dejaba el sembrado de dev como adelanto provisional.
  Una migración de Flyway corre en cualquier base, no copia archivos al almacén y metería cuentas con clave conocida fuera de una base local (RS-11, RS-15).
- **Decisión:** `DevDataSeeder` es el mecanismo definitivo: solo en el perfil `dev` y solo contra una base local. Los archivos de ejemplo (3 JPG y 2 PDF, con la marca visible
  «SINTÉTICO») viven en `src/main/resources/semilla/` y los genera `scripts/GenerarSemilla.java`. En una base ya sembrada, repone los archivos de Ana que falten en el almacén.
- **Descartado:** Flyway con los datos (por lo anterior); Flyway solo en `dev` con UUID fijos (más piezas y pierde el candado de base local); pedir a cada quien que reinicie su base.
- **Consecuencia:** el sembrado solo lee de `semilla/` sus cinco nombres, porque `nombre_original` viene de la base (guardián). H7 valida el nombre de lo subido.

### DEC-26 · 2026-10-07 · H7 acepta el documento por su contenido, uno por registro, y no lo conserva si falta un dato
- **Contexto:** `PLAN.md` H7 pide imagen o PDF guardado con nombre UUID; DEC-23 manda reutilizar los tipos de DEC-21 y DEC-25 pide validar el nombre de lo subido. ESPEC no dice cómo se reconoce el tipo.
- **Decisión:** el tipo sale de los primeros bytes (JPEG, PNG, WebP o PDF, en `DocumentUpload`), no de la extensión ni del tipo que manda el navegador. Uno por registro (`documento.registro_id` es único):
  la foto o el PDF. El nombre queda sin carpetas ni caracteres de control, recortado a 200. Si falta un dato no se guarda nada, tampoco el archivo, y se pide adjuntarlo otra vez; una fecha o
  una categoría que no se entienden cuentan como faltantes. Tope provisional de 10 MB (P-18). Al guardar se vuelve a la cartilla, como en v4.
- **Descartado:** confiar en la extensión o en el tipo del navegador (un HTML llamado `.jpg` pasaría); guardar el archivo en un temporal entre intentos (más piezas y archivos huérfanos).
- **Consecuencia:** los textos de error del documento quedan provisionales en P-07; «Fotografiar el papel» del detalle queda en P-19.

### DEC-27 · 2026-10-07 · El enlace de la pantalla 07 pasa a «O adjunta otro archivo» y abre la galería
- **Contexto:** probando en un iPhone, el equipo vio que solo se podía tomar la foto o subir un PDF: una foto ya guardada en la galería no entraba. HU-03 pide «una imagen o un PDF».
- **Decisión:** el equipo decidió que la cámara siga a un toque (`capture="environment"`, como pide `PLAN.md`) y que el enlace `o adjuntar un pdf que te enviaron` pase a `O adjunta otro archivo`,
  sin `capture` y con JPG, PNG, WebP o PDF: el teléfono ofrece galería, archivos o cámara. Debajo, la nota `JPG, PNG, WebP o PDF · hasta 10 MB`. El navegador avisa antes de enviar un tipo
  que no sirve (un HEIC elegido desde Archivos) y el servidor lo vuelve a revisar por el contenido (DEC-26). `UI.md` 07 queda actualizado.
- **Descartado:** quitar `capture` al botón de la cámara (pierde la foto a un toque y contradice `PLAN.md`); un tercer enlace solo para la galería (más ruido en la pantalla).

### DEC-28 · 2026-10-12 · La hora sale de un reloj inyectable (`java.time.Clock`)
- **Contexto:** ESPEC §2 pide que `VENCIDO` se calcule comparando `vence_en` con el momento actual, sin tarea que toque la base. Probarlo con la hora del sistema obliga a esperar 15 minutos o a escribir fechas a mano.
- **Decisión:** un solo bean `Clock` con la zona `America/Panama`. Todo lo que mira la hora (crear, vencer, revocar, «generado hoy 8:55») la pide a ese reloj; las pruebas pasan uno fijo y lo adelantan.
- **Descartado:** `Instant.now()` disperso (no se puede probar el vencimiento); una tarea programada que marque vencidos (ESPEC la prohíbe); calcular el estado en SQL con `now()` (la prueba no controla la hora de la base).
- **Consecuencia:** H4 valida el canje con el mismo reloj, así el código vence a la misma hora en las dos pantallas.

### DEC-29 · 2026-10-12 · Cómo quedan las pantallas 09, 10 y 11 (H3)
- **Contexto:** `UI.md` y el diseño v4 no coinciden en varios textos (botón, propósitos, títulos), v4 genera códigos con otro alfabeto, y ninguno define la lista vacía ni qué categoría viene marcada.
- **Decisión:** por DEC-09 mandan los textos de v4 (`Generar el código`, `Quién puede ver tu cartilla`, propósitos `Consulta general`, `Entrega de resultados`, `Segunda opinión` y `Control prenatal`); el alfabeto es el de ESPEC §4 (CP-16).
  Ninguna categoría viene marcada y la vigencia empieza en 2 horas. Revocar no pide confirmación, como en v4, y avisa que el código ya no sirve y que la actividad no se borra. El contador lo lleva el navegador y, al llegar a cero, recarga para que el servidor diga el estado.
- **Descartado:** marcar Medicamentos por defecto, como el prototipo (compartiría algo que la paciente no eligió); confirmar antes de revocar (frena el corte, que es lo urgente).
- **Consecuencia:** el texto de la lista vacía (`Todavía no has compartido tu cartilla.`) queda provisional en P-07. Las filas de `bitacora` las escribe por ahora el servicio de permisos; la vista llega con H5 (PB-12).

### DEC-30 · 2026-10-13 · La consulta del profesional pregunta su estado cada 5 segundos (resuelve P-16)
- **Contexto:** DEC-19 y CR-15 piden que la consulta abierta deje de mostrar la cartilla sola al revocarse o vencer el permiso, sin recargar. Faltaba el mecanismo y el texto.
- **Decisión:** el equipo eligió la consulta periódica: un JS externo pide cada 5 s `GET /pro/consulta/{id}/estado`, que solo devuelve si sigue vigente y cuánto le queda, con la misma validación del servidor. Si se cortó, quita la cartilla del documento y muestra el texto del canje (`Ese código ya venció` o `La paciente revocó este código`).
  Si la sesión se perdió, también la quita y lo dice (texto provisional en P-07).
- **Descartado:** Server-Sent Events (una conexión abierta por consulta y avisos desde la revocación: más piezas y más difícil de probar con Selenium); recargar la página (CR-15 pide que no).

### DEC-31 · 2026-10-13 · Canjear un código vencido, revocado o de otro profesional se anota como denegación (resuelve P-10)
- **Contexto:** el prototipo anotaba esos intentos en la actividad de la paciente; ESPEC no lo decía.
- **Decisión:** el equipo decidió que se anoten como `CONSULTA_DENEGADA` en la bitácora de la paciente dueña del código, con el profesional, el permiso y el motivo. Un código que no existe no es de nadie: va solo a `intento_fallido`.
- **Descartado:** anotar solo las categorías pedidas fuera del alcance (la paciente no se enteraría de que alguien probó un código suyo).

### DEC-32 · 2026-10-13 · Tope de 10 canjes fallidos en 15 minutos por profesional
- **Contexto:** el guardián (H3) advirtió que el código tiene unos 29 bits: sin tope, se puede adivinar probando.
- **Decisión:** el equipo eligió 10 fallos en 15 minutos. Cada canje fallido queda en `intento_fallido` con el motivo `CANJE_…` y la idoneidad. Con 10 en la ventana, esa cuenta no puede canjear hasta que salgan de ella, ni siquiera un código válido, y el mensaje lo dice (texto provisional en P-07).
- **Descartado:** 5 fallos (castiga a quien teclea mal); dejarlo para H10.

### DEC-33 · 2026-10-13 · PB-19 deja solo la solicitud de ampliación
- **Contexto:** UI.md 17 tiene un botón `Pedir …` por categoría no autorizada, y 18 dice que el permiso «se amplía con el mismo código». RF-15 pide que el profesional pueda solicitar la ampliación.
- **Decisión:** como en v4, `Pedir vacunas` lleva a la pantalla 18, que deniega y anota `CONSULTA_DENEGADA`. Ahí, el botón `Pedir que agregue vacunas` (texto provisional, P-07) anota `SOLICITUD_AMPLIACION` en la bitácora de la paciente y avisa que se envió.
  Que la paciente amplíe el permiso con el mismo código queda fuera de este sprint (P-21).
- **Descartado:** ampliar el permiso existente ahora (no hay pantalla ni textos definidos).

### DEC-34 · 2026-10-13 · Cómo quedan las pantallas 15 a 18 (H4)
- **Contexto:** UI.md y v4 no coinciden en los textos del canje, la cabecera pide la edad y no hay fecha de nacimiento en el modelo, y la ruta `/documento/{id}` está en la cadena de la paciente.
- **Decisión:** por DEC-09 mandan los textos de v4 en el canje (`Código vencido` · `Ese código ya venció`…), y la cabecera lleva el nombre sin la edad. El canje no distingue mayúsculas ni exige el guion, y el mismo profesional puede volver a canjear su código para reabrir la consulta.
  Cada carga de la consulta y cada documento que abre el profesional quedan como `CONSULTA`. El documento sale por `/pro/consulta/{id}/documento/{uuid}`, que vuelve a validar el permiso, su vigencia y que el registro esté en el alcance.
- **Descartado:** abrir `/documento/{id}` al profesional (mezclaría las dos cadenas de seguridad); inventar una edad.
- **Consecuencia:** la edad de la cabecera queda en P-07, junto con los textos nuevos del canje (vacío, ya canjeado por otro, tope).

### DEC-35 · 2026-10-20 · Actividad usa las marcas de v4 (resuelve P-09)
- **Contexto:** UI.md 13 define tres marcas (○ ■ ◆) y no dice cuál lleva `CONSULTA_DENEGADA`; el diseño v4, que manda en lo visual (DEC-09), tiene cuatro.
- **Decisión:** como en v4, un círculo con icono por entrada: `person` gris para lo tuyo, `visibility` para la consulta autorizada (canje, consulta y documento), `block` rojo para el intento denegado y `emergency` rojo lleno para la emergencia, con su etiqueta (`Acción tuya`, `Consulta autorizada`, `Intento denegado`, `Acceso de emergencia`).
  `SOLICITUD_AMPLIACION`, que v4 no tiene, lleva `playlist_add` con borde punteado y `Solicitud de ampliación` (provisional). Las frases de cada entrada y la lista vacía quedan provisionales en P-07.
- **Descartado:** los símbolos ○ ■ ◆ de UI.md (v4 los reemplazó); anotar la solicitud como denegada (no es un intento de ver).

### DEC-36 · 2026-10-20 · El pipeline corre en GitLab con un espejo desde GitHub (resuelve P-11)
- **Contexto:** el código vive en GitHub (`axon-team`) y la rúbrica evalúa GitLab CI. Los runners compartidos de GitLab.com corren cada job en una imagen de contenedor.
- **Decisión:** Hernán eligió la propuesta de `HERRAMIENTAS.md`: la Action `.github/workflows/espejo-gitlab.yml` empuja cada rama a un proyecto privado de GitLab.com con un token guardado como secreto, y allí corre `.gitlab-ci.yml` (`build`, `test`, `deploy-test`, `e2e`).
  Usar imágenes en los runners no choca con «nada de Docker»: esa exclusión es del ambiente de desarrollo; en el repo no hay Dockerfile y nadie instala Docker. La base del CI es un Postgres desechable sin clave.
- **Descartado:** subir a GitLab a mano (se olvida y el pipeline queda atrás); un runner propio en una máquina del equipo (depende de que esté encendida).
- **Consecuencia:** Hernán crea el proyecto, el token y valida la cuenta de GitLab; `deploy-test` levanta la app dentro del job y comprueba `/salud`, porque no hay servidor de pruebas (DEC-18). La etapa `security` (ZAP) llega con H10.

### DEC-37 · 2026-10-26 · Los textos que redactó la app quedan definitivos (resuelve P-07)
- **Contexto:** UI.md no trae los errores de login, cédula e idoneidad, códigos (vacío, ya canjeado, tope), 403/404, listas vacías, errores del documento, ni las frases de Actividad. Los redactamos en H1 a H7 y están cubiertos por las pruebas.
- **Decisión:** la Planning del Sprint 6 los aprueba tal como están en la app y se listan en UI.md §6. Los textos nuevos de H8 y H9 siguen el mismo tono (nombran el dato, sin tecnicismos) y se agregan a la misma sección.
- **Descartado:** revisarlos uno por uno antes de H8 (frenaría el sprint por textos que ya funcionan).

### DEC-38 · 2026-10-26 · El tope de 10 MB por documento queda definitivo (resuelve P-18)
- **Contexto:** H7 aplicó 10 MB como provisional (DEC-26) y alcanzó para las fotos y PDF que probamos en teléfono.
- **Decisión:** 10 MB por documento, al crear y al adjuntar desde el detalle (H8). Spring sigue aceptando hasta 13 MB para poder nombrar el error.
- **Descartado:** subirlo (más memoria por petición sin un caso que lo pida).

### DEC-39 · 2026-10-26 · La fecha del registro no puede ser futura (resuelve P-20)
- **Contexto:** H7 aceptaba del 1900-01-01 al 2100-12-31 (DEC-26). Un registro de la cartilla es algo que ya pasó: una vacuna puesta, un examen hecho.
- **Decisión:** se acepta del 1900-01-01 hasta hoy, al crear y al corregir. Una fecha futura tiene su propio mensaje: «La fecha no puede ser posterior a hoy.» Antes de 1900 sigue contando como fecha faltante.
- **Descartado:** aceptar fechas futuras para citas o próximas dosis (la cartilla no es una agenda).

### DEC-40 · 2026-10-26 · «Fotografiar el papel» entra en H8 (resuelve P-19)
- **Contexto:** UI.md 06 pone el botón en el detalle de un registro sin documento, y H7 lo dejó deshabilitado (DEC-22).
- **Decisión:** H8 lo habilita como parte de corregir: adjunta un documento con las mismas reglas de H7 (tipo por contenido, 10 MB), y la procedencia pasa sola a `CON_DOCUMENTO` porque es derivada (ESPEC §2). Corregir no va a la bitácora: ESPEC solo define `REGISTRO_ELIMINADO` para los registros. El documento que ya tenía un registro no se reemplaza.
- **Descartado:** dejarlo para fase 2 (la pantalla 06 quedaría con un botón muerto en la Review).

### DEC-41 · 2026-10-26 · Para ampliar un permiso se crea un código nuevo (resuelve P-21)
- **Contexto:** UI.md 18 dice que el permiso «se amplía con el mismo código», pero nada define dónde ni cómo. H4 solo deja la solicitud (DEC-33).
- **Decisión:** en esta versión, la paciente ve la solicitud en Actividad y, si quiere, crea un código nuevo desde Compartir con las categorías que falten. Ampliar el mismo código queda en fase 2.
- **Descartado:** editar el alcance de un permiso vigente (cambia lo que el profesional ya ve sin un canje nuevo).

### DEC-42 · 2026-10-26 · Cada línea de la ficha de emergencia es un registro de la cartilla
- **Contexto:** ESPEC §2 arma la ficha con `emergencia_item` (paciente y registro). La pantalla 12 de v4 muestra cinco líneas con etiqueta propia (alergias graves, medicamentos críticos, condición relevante, grupo sanguíneo, contacto de emergencia); las dos últimas no son registros y el modelo no tiene dónde guardarlas.
- **Decisión:** como dice ESPEC, la paciente marca registros de su cartilla, uno por línea: la etiqueta en monoespaciada es su categoría y el dato en serif es su título. El resumen junta los títulos marcados con comas, con la frase de UI.md 12; sin nada marcado dice `Tu ficha está vacía: en urgencias no se verá ningún dato tuyo.` Guardar deja exactamente lo marcado y descarta ids que no son de la paciente.
  `fichaParaUrgencias` devuelve solo categoría, título y fecha de lo marcado, sin documentos ni ids; vacía, no lee ningún registro (CP-13). La abre HU-12 (PB-18, Sprint 7).
- **Descartado:** inventar columnas para grupo sanguíneo y contacto (no están en ESPEC; quedan en P-22); etiquetas propias por línea (no hay dónde guardarlas).

### DEC-43 · 2026-10-26 · La etapa de ZAP falla solo por riesgo alto, y la app suma las cabeceras que pidió
- **Contexto:** H10 pide ZAP baseline en el pipeline con el reporte como artefacto. La imagen de ZAP trae Java 17 y corre sin root; la app pide Java 21 y su base. El primer baseline dio 0 altos, 2 medios (sin CSP; «sin token CSRF» en un `<form method="dialog">` que no envía nada) y 4 bajos de cabeceras.
- **Decisión:** el job `zap-baseline` (etapa `security`) baja un JRE 21, levanta el jar de `deploy-test` con la base del servicio, corre `zap-baseline.py` y guarda el reporte HTML y JSON cuatro semanas. Falla solo si hay riesgo alto (`ci/zap/riesgo-alto.py`); medios y bajos quedan en el reporte. Corre como root para poder escribir el reporte.
  Las dos cadenas de seguridad mandan CSP (`script-src 'self'`; `blob:` para el visor y la vista previa; estilos en línea por v4), Permissions-Policy (sin cámara: el input con capture abre la del sistema) y COOP y CORP `same-origin`.
- **Descartado:** fallar por avisos medios (el del diálogo es un falso positivo y frenaría todo el pipeline); un escaneo activo (`zap-full-scan`), que ataca la app y tarda mucho más: queda para cuando haya un ambiente de pruebas propio.

### DEC-44 · 2026-10-27 · La PWA de H10 queda fuera del alcance (cierra REVISION A-03 y S-04)
- **Contexto:** H10 traía `manifest.webmanifest`, íconos y service worker desde `PLAN.md`, pero la PWA no tiene RF, HU, PB ni puntos, y el docx deja la app móvil fuera: el MVP es web adaptable (RNF-04). Los entregables del Sprint 6 la presentaron como «instalar AXON en el teléfono», que se lee como una app aparte.
- **Decisión:** Hernán decidió dejarla fuera. H10 queda solo con OWASP ZAP (PB-16, hecho). Se quitó de los entregables del Sprint 6, de `SPRINT-6.md`, `SPRINT-7.md`, `PLAN.md` y `PROGRESS.md`.
- **Descartado:** agregarla como PB nuevo por CR: no se puede demostrar, porque instalarla exige HTTPS o localhost y la demo corre por IP local (DEC-18) y el emulador por `10.0.2.2`, que no cuenta como localhost; además, un service worker podría dejar páginas autenticadas en caché (S-04).

### DEC-45 · 2026-11-10 · Identificar por cédula exacta en urgencias (resuelve P-01)
- **Contexto:** PB-18 requiere identificar a la paciente sin habilitar búsquedas ni enumeración de cuentas.
- **Decisión:** propuesta de la PO aprobada por la docente: solo un profesional autenticado introduce cédula exacta; el sistema exige motivo, confirmación y controles contra enumeración (límites de intentos, respuestas neutras y trazabilidad de solicitudes). La cédula por sí sola no autoriza el acceso.
- **Descartado:** buscador por nombre, listados de pacientes y acceso sin motivo.
- **Consecuencia:** implementar y probar denegaciones, limitación de intentos y alcance exclusivo de ficha de emergencia en PB-18.

### DEC-46 · 2026-11-10 · Aviso interno en Actividad (resuelve P-02)
- **Contexto:** HU-12 exige notificar a la paciente al consultar su ficha de emergencia.
- **Decisión:** propuesta de la PO aprobada por la docente: registrar una notificación interna visible en Actividad, con identidad del profesional, momento y motivo; conservar el evento para consulta posterior. No se afirma entrega en tiempo real fuera de la app.
- **Descartado:** correo electrónico y SMS en el alcance actual.
- **Consecuencia:** la apertura autorizada debe registrar el evento antes de declarar completado el acceso y verificar la visualización en Actividad.

### DEC-47 · 2026-11-10 · Datos opcionales específicos de emergencia (resuelve P-22)
- **Contexto:** DEC-42 vincula registros médicos existentes a la ficha, pero el diseño contempla grupo sanguíneo y contacto sin almacenamiento específico.
- **Decisión:** la PO aprueba agregar grupo sanguíneo con Rh, nombre del contacto, relación y teléfono, todos opcionales. Alergias, medicamentos y diagnósticos siguen referenciados desde la cartilla sin copiarse; el paciente controla qué datos adicionales se exponen. Grupo sanguíneo declarado no equivale a dato clínicamente verificado.
- **Descartado:** duplicar información médica en campos paralelos y convertir estos datos en obligatorios.
- **Consecuencia:** ampliar requisitos mediante CR-16 y estimar PB-21 por separado antes de comprometer desarrollo; mantener PB-18 como prioridad.

### DEC-48 · 2026-11-23 · Nuevo Product Owner: continuidad de la línea actual (Sprint 9)
- **Contexto:** el curso reasigna el rol de PO en el Sprint 9. Amir Acevedo reemplaza a María Ferrer con el mismo equipo (Yamar Camarena SM, Gabriel Rivera y Elyezer Portillo Dev).
- **Decisión:** el nuevo PO no pide funciones nuevas; prioriza cerrar PB-18 y PB-21, medir el rendimiento y explicar el producto dentro de la app (PB-22, página pública `/novedades`) antes del cierre del Sprint 10.
- **Descartado:** abrir funcionalidades de fase posterior (recuperación de cuenta P-03, verificación de idoneidad P-04) a dos sprints del cierre.
- **Consecuencia:** PB-22 y PB-23 entran al backlog; los PR siguen la regla de rama por PB y revisión cruzada.

### DEC-49 · 2026-11-23 · Estimación de PB-21 y meta de rendimiento (resuelve la acción de la retro del Sprint 8)
- **Decisión:** PB-21 se estima en 5 puntos (formulario, validación, migración V3, vista previa y pruebas ya integrados). La meta de rendimiento es p95 < 500 ms por pantalla principal medido en local con `scripts/medir-rendimiento.ps1`; el Sprint 9 midió p95 < 40 ms.
- **Descartado:** prueba de carga con usuarios concurrentes (no hay ambiente de pruebas propio; queda como recomendación para producción).

### DEC-50 · 2026-11-30 · Recuperación de cuenta con código de recuperación (resuelve P-03, ESPEC §9.3)
- **Contexto:** el PO del Sprint 10 (Amir Acevedo) pide cerrar todo lo pendiente antes de la Review final. P-03 estaba como fase posterior.
- **Decisión:** al crear la cuenta la paciente recibe, una sola vez, un código de recuperación de 12 caracteres del alfabeto de ESPEC §4. Con su cédula y ese código fija una clave nueva en `/recuperar`; el código usado deja de servir y recibe otro. Solo se guarda el hash BCrypt (`paciente.hash_recuperacion`, migración V5). Cinco fallos en 15 minutos bloquean la cédula y el aviso nunca dice qué dato falló (RS-01, RS-14). El cambio queda en la bitácora (`CLAVE_RECUPERADA`). Desde la sesión puede generar un código nuevo (`/cuenta/recuperacion`).
- **Descartado:** correo o SMS (no hay servicio de mensajería y los datos son sintéticos); preguntas de seguridad (fáciles de adivinar).
- **Consecuencia:** PB-28 y CP-22. El cifrado en reposo con clave derivada no entra al MVP.

### DEC-51 · 2026-11-30 · Idoneidad vigente al iniciar sesión (resuelve P-04, ESPEC §9.4)
- **Decisión:** tabla `registro_idoneidad` (migración V5) como copia local del registro oficial, cargada por la institución. El login del profesional consulta su número: si no está VIGENTE (SUSPENDIDA, VENCIDA o ausente), la cuenta queda deshabilitada y el ingreso falla con el aviso genérico. En dev, el sembrado carga una copia sintética (MED-4471 y MED-2210 vigentes; MED-3105 suspendida, con cuenta, para probar el bloqueo).
- **Descartado:** consulta en línea a un servicio oficial (no hay una API pública disponible para el curso); registro abierto de profesionales (DEC-12 sigue).
- **Consecuencia:** PB-29 y CP-23.

### DEC-52 · 2026-11-30 · COEP activo (cierra el aviso bajo de ZAP)
- **Decisión:** `Cross-Origin-Embedder-Policy: require-corp` en las dos cadenas. AXON no carga nada de terceros (sin CDN) y los documentos se muestran desde `blob:` del mismo origen, así que no bloquea nada. Verificado con la regresión Selenium en Chrome y con ZAP.
- **Descartado:** `credentialless` (no hace falta: no hay recursos de otros orígenes).
- **Consecuencia:** PB-30 y CP-24. Safari/iOS no se probó en el laboratorio; si bloqueara algo, la reversión es quitar una línea de `SecurityConfig`.

### DEC-53 · 2026-11-30 · Visor de PDF con enlace para abrirlo aparte (resuelve P-17 y la limitación de Firefox)
- **Decisión:** se mantiene el visor nativo del navegador (pagina solo) y, debajo, «¿No lo ves? Ábrelo aparte», que abre `/documento/{id}` con la misma sesión. Así funciona también en Firefox con el visor integrado apagado.
- **Descartado:** contador de páginas propio (pdf.js agregaría una dependencia grande y CSP más permisiva).

### DEC-54 · 2026-11-30 · Cierre de P-05, P-08 y P-15
- **P-05:** la clave de las cuentas sintéticas es la de `application-dev.yml` (`axon.seed.clave`), solo en dev y solo contra una base local (RS-11, RS-15). ESPEC §8 no la repite.
- **P-08:** gana la captura 02 con los colores de v4 (DEC-09) y borde sólido; el autodeclarado mantiene el borde punteado (ESPEC §7).
- **P-15:** reglas definitivas del registro: al menos 8 caracteres, máximo 72 bytes (BCrypt), distinta de la cédula. No se limita el número de registros por origen: el registro no revela si la cédula existe (RS-14).

### DEC-55 · 2026-11-30 · Protección de `main` (resuelve P-12)
- **Decisión:** en `elyezer21/AXON-FINAL` (repositorio oficial desde el Sprint 9) se trabaja por rama `pb-NN`, PR hacia `main`, pipeline en verde y revisión cruzada (Definición de Hecho). GitHub Free no ofrece reglas de protección en repositorios privados; la regla la cumple el equipo y la verifica el SM.
- **Descartado:** pagar un plan para un repositorio académico.
