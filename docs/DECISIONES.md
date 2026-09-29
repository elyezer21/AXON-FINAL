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

Lo que falta decidir. Quien lo resuelva lo mueve a "Tomadas" con número DEC.

| ID | Pregunta | Bloquea | Quién decide |
|---|---|---|---|
| P-01…P-04 | Las cuatro de `docs/ESPEC.md` §9: identificación en emergencia, entrega de la notificación, recuperación de cuenta, verificación de idoneidad | H9 (P-01, P-02) | Equipo + docente |
| P-05 | Clave del Dr. Solís: ESPEC §8 no la da. El prototipo usaba `axon1234` | H1 | PO |
| P-07 | Textos que `docs/UI.md` no define y el prototipo tuvo que redactar: error de login («La cédula o la clave no coinciden. Revisa los dos datos.»), formato de cédula e idoneidad, código vacío o incompleto, código ya canjeado por otro profesional, sesión expirada, pantallas 403/404, cartilla vacía | H1–H4 | PO + María |
| P-08 | Etiqueta «con documento»: la captura 02 usa fondo papel oscuro con borde sólido; UI.md §1 dice fondo `--tinta`. ¿Cuál gana? | H2 | María |
| P-09 | En Actividad, marca para `CONSULTA_DENEGADA`: UI.md solo define ○ ■ ◆. El prototipo usó ■ en `--alerta` | H5 | María |
| P-10 | ¿Intentar un código vencido, revocado o de otro profesional se anota en la bitácora de la paciente como `CONSULTA_DENEGADA`? El prototipo lo hacía | H4 | Hernán + PO |
| P-11 | CI: el código vive en GitHub y la rúbrica evalúa GitLab CI. Propuesta: espejo GitHub → GitLab con una GitHub Action y `.gitlab-ci.yml` corriendo en GitLab. Además, los runners de GitLab.com ejecutan en imágenes Docker: ¿choca con "Docker excluido"? (la exclusión era del ambiente de desarrollo) | H6 | Hernán |
| P-12 | Proteger `main` en `axon-team`: GitHub Free no protege ramas de repos privados. Opción: GitHub Pro gratis con el Student Developer Pack de la cuenta dueña | Trabajo en paralelo | Hernán |
| P-13 | La retro del Sprint 1 compromete "carga de registros" (PB-05, HU-03) para el Sprint 2, pero `PLAN.md` la deja para la fase 2 (H7). ¿Se adelanta H7 o se ajusta el compromiso del sprint? | Planificación Sprint 2 | PO + SM |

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

### DEC-11 · 2026-09-28 · Los `data-testid` siguen `UI.md` §5, no los ids del prototipo v4
- **Decisión:** `campo-cedula`, `campo-clave`, `boton-entrar`, `nav-cartilla`… según `UI.md` §5.
  Los ids `axon-*` y `login-*` del HTML de diseño no se usan.
- **Por qué:** los casos de prueba y la convención de `AGENTS.md` ya dependen de esos nombres.
- **Consecuencia:** "Entrar con huella" y "Cambiar de sesión" del diseño no se implementan
  (UI.md §4, pantalla 14: la huella queda fuera del MVP; el cambio de sesión es de demostración).

### DEC-12 · 2026-09-28 · El registro de cuentas queda fuera del alcance; el botón avisa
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
