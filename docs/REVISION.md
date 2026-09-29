# Revisión de lógica, tareas y alcance · 2026-09-26

Se revisaron las fuentes contra el docx del Sprint 1 y entre sí: `ESPEC.md`, `UI.md`, `CRITERIOS.md`,
`PLAN.md`, `BACKLOG.md`, `EQUIPO.md` y `HERRAMIENTAS.md`. Todavía no hay código, así que este es el
momento más barato para corregir.

**Gravedad:**
- **CRÍTICO**: contradice la regla de acceso o deja sin cumplir un criterio de fase 1.
- **IMPORTANTE**: hay que decidirlo antes del hito que se indica.
- **MENOR**: aclaración o pulido.

Ningún hallazgo está aplicado. Cada uno se resuelve como DEC en `DECISIONES.md`, y si toca un
requisito, un criterio o un CP, también como CR en `CAMBIOS.md`. El resumen por fecha límite está en
el §7.

---

## 1. Lógica del producto

### R-01 · CRÍTICO · "El permiso se amplía con el mismo código" no tiene cómo funcionar
- **Qué pasa:** `UI.md` 18 y el docx (3.3.2) prometen que la paciente marca la categoría en Compartir
  y el mismo código se amplía. Pero:
  - `POST /compartir` crea un permiso nuevo, con otro código;
  - no existe ninguna ruta para ampliar;
  - HU-07 exige un código "asociado **exactamente** a ese alcance";
  - no hay evento de bitácora para una ampliación;
  - el profesional ya vinculado recibiría más datos sin volver a canjear.
- **Propuesta A (recomendada):** ampliar = generar un código nuevo. Se cambia el texto de la
  pantalla 18 y queda un CR. Es menos superficie de ataque y es coherente con HU-07.
- **Propuesta B:** `POST /permisos/{id}/ampliar` más un evento `PERMISO_AMPLIADO`.
- **Decide:** Tiphany + Hernán. **Antes de:** H4.

### R-02 · CRÍTICO · Un criterio de fase 1 depende de un PB que se recorta
- **Qué pasa:** HU-08 crit. 6 (fase 1) exige que el sistema "ofrece solicitar la ampliación". Eso es
  RF-15 → PB-19, que es **deseable** y se recorta tercero. Si se recorta, HU-08 no se cumple.
- **Propuesta:** en fase 1 el criterio se cumple con la pantalla 18, que explica qué se autorizó y
  cómo pedir más. El botón que envía la solicitud (`POST .../solicitar`) queda en PB-19. Se reescribe
  el criterio y queda un CR.
- **Alternativa:** pasar PB-19 (3 pts) al núcleo.
- **Decide:** Tiphany. **Antes de:** H4.

### R-03 · IMPORTANTE · El flujo de "Pedir vacunas" es ambiguo
- **Qué pasa:** la pantalla 17 tiene un botón `Pedir <categoría>` por cada categoría no autorizada.
  ESPEC tiene dos rutas, `GET /pro/consulta/{id}/{categoria}` (deniega) y `POST .../solicitar/{categoria}`.
  La pantalla 18 no tiene ningún botón para enviar la solicitud. No se sabe qué ruta dispara el botón.
- **Tampoco está definido** cómo se entera la paciente de una solicitud: Actividad no tiene marca
  para `SOLICITUD_AMPLIACION` ni para `CONSULTA_DENEGADA` (P-09).
- **Propuesta:**
  - `Pedir X` → GET → pantalla 18 → `CONSULTA_DENEGADA`;
  - si PB-19 entra, la pantalla 18 suma un botón que hace el POST;
  - el texto de ese botón lo define Tiphany y va a `UI.md`.
- **Decide:** Tiphany + Hernán. **Antes de:** H4.

### R-04 · IMPORTANTE · No está definido cuándo se escribe cada evento
- **Qué pasa:** el recorrido de aceptación espera **exactamente cinco** eventos, pero no está
  definido:
  - si `CONSULTA` se registra en cada carga de la vista, solo en la primera, o también al abrir un
    documento;
  - si el paso 8 (recargar tras la revocación) genera otro `CONSULTA_DENEGADA` (P-10).
  Según qué se elija, salen cinco eventos o salen doce.
- **Propuesta:**
  - `PERMISO_CANJEADO` al canjear;
  - `CONSULTA` en cada carga de la vista y en cada apertura de documento, con las categorías
    entregadas (es lo que pide RF-11);
  - `CONSULTA_DENEGADA` en cada intento sobre un permiso propio fuera de alcance, vencido o revocado;
  - el recorrido pasa a decir "los cinco **tipos** de evento".
- **Decide:** Hernán + Andrés. **Antes de:** H4.

### R-05 · IMPORTANTE · La edad se muestra pero no existe en el modelo
- **Qué pasa:** las pantallas 17 y 20 muestran `Ana Cedeño · 34 años`, pero `paciente` no tiene
  fecha de nacimiento.
- **Propuesta:** agregar `fecha_nacimiento` a `paciente` en V1, o quitar la edad de las dos
  pantallas.
- **Decide:** Tiphany + Justine. **Antes de:** H0, porque afecta el esquema.

### R-06 · IMPORTANTE · La ficha de emergencia no cabe en el modelo
- **Qué pasa:** la pantalla 12 ofrece `grupo sanguíneo` y `contacto de emergencia`, que no son
  registros de la cartilla. Pero `emergencia_item` solo apunta a `registro_id`.
- **Propuesta:** dejar `emergencia_item` fuera de V1 y diseñar la ficha en H9, que es deseable.
- **Decide:** Justine. **Antes de:** H0.

### R-07 · MENOR · `VENCIDO` está en el enum pero nunca se guarda
- **Qué pasa:** la regla del modelo dice que el vencimiento se calcula y no se escribe.
- **Propuesta:** la columna guarda solo `ACTIVO` o `REVOCADO`, y el estado efectivo se calcula en el
  servicio. Así nadie escribe `VENCIDO` por error. Se aclara en ESPEC.
- **Decide:** Justine. **Antes de:** H0.

### R-08 · IMPORTANTE · `/documento/{id}` está en las rutas del paciente, pero el profesional también lo usa
- **Qué pasa:** la pantalla 17 tiene `abrir el documento`, pero ESPEC lista la ruta bajo el rol
  `PACIENTE`. Tampoco hay diseño del visor del lado profesional.
- **Propuesta:**
  - una sola ruta que acepta a la dueña, o a un profesional con permiso vigente cuya categoría
    incluya ese registro;
  - `id` es un UUID;
  - cada apertura por un profesional escribe `CONSULTA`;
  - el visor profesional reutiliza los estados del visor del paciente (pantallas 03–05).
- **Decide:** Hernán. **Antes de:** H2.

### R-09 · IMPORTANTE · No hay alta de cuentas, y los datos sembrados no alcanzan
- **Qué pasa:** no existe ninguna ruta para crear la cuenta de un paciente ni la de un profesional.
  El docx (2.2) incluye "cuenta e inicio de sesión". Además:
  - CP-02 (abrir una cartilla ajena) necesita **un segundo paciente**, y ESPEC §8 solo tiene a Ana;
  - HU-04 crit. 6 (cartilla vacía) necesita un paciente **sin registros**;
  - el Dr. Solís no tiene clave (P-05), y eso bloquea la verificación de H4 ("código ya canjeado
    por otro profesional"), no solo H1.
- **Propuesta:**
  - declarar que en el MVP las cuentas son sembradas, como ya se declaró con la idoneidad;
  - agregar a ESPEC §8 un segundo paciente sintético con la cartilla vacía;
  - resolver P-05.
- **Decide:** Tiphany. **Antes de:** H1.

### R-10 · MENOR · "Fotografiar el papel" en un registro que ya existe
La pantalla 06 ofrece adjuntar el documento a un registro autodeclarado, pero no hay ruta ni HU que
lo cubra. HU-05 solo edita categoría, fecha y origen. **Antes de:** H7/H8.

### R-11 · MENOR · HU-05 no tiene pantalla
No existe la captura 08: falta el diseño de corregir y de confirmar la eliminación. H8 va a tener que
reutilizar la pantalla 07 o pedir el diseño. **Decide:** María.

### R-12 · MENOR · El formulario no calza con el modelo
- **Qué pasa:** el campo `qué dice el papel` de la pantalla 07 es uno solo, pero el modelo tiene
  `titulo` y `detalle`.
- **Además:** HU-03 crit. 4 exige solo categoría y fecha, y la validación de `UI.md` también exige
  "qué dice el papel".
- **Decide:** Tiphany.

### R-13 · MENOR · La hora de la barra superior es de la maqueta
El `9:41` que `UI.md` §2 describe como "hora a la izquierda" es la barra de estado del teléfono en la
captura. El teléfono ya la muestra. **Propuesta:** no implementarla y dejar el registro en DEC.

### R-14 · MENOR · Faltan los nombres visibles de las categorías
Están en el glosario del docx ("diagnósticos y antecedentes", "medicamentos y alergias",
"laboratorios y estudios", "vacunas", "otros documentos"), pero no en ESPEC. "Medicamentos y
alergias" es **una** categoría; el paso 3 del recorrido puede leerse como dos. **Propuesta:** llevar
la tabla a ESPEC §2.

### R-15 · MENOR · Faltan rutas de salida
No hay `POST /pro/logout` para el botón `salir` de la barra profesional, y "cambiar de sesión" no
está definido. **Propuesta:** "cambiar de sesión" cierra la sesión y vuelve al login.

### R-16 · IMPORTANTE · La emergencia contradice la regla que gobierna todo
- **Qué pasa:** con HU-12, un profesional con cuenta abre datos de una paciente sin permiso, con solo
  teclear una cédula. Es decir, la cuenta sí da acceso a algo. Además, la cédula permite averiguar
  quién está registrado, lo que va contra el espíritu de RS-14.
- **La docente lo va a preguntar.**
- **Propuesta:** o se recorta PB-18 (ya es el primero en el orden de recorte), o se escribe la
  excepción en la regla con sus mitigaciones:
  - respuesta idéntica exista o no la cédula;
  - límite de intentos;
  - motivo obligatorio;
  - notificación a la paciente.
- **Decide:** Tiphany, con la docente (acción 1 de la retro). **Antes de:** H9. Conviene tenerlo
  resuelto para la defensa.

---

## 2. Seguridad

### S-01 · IMPORTANTE · No hay límite de intentos ni en el login ni en el canje
- **Qué pasa:** RS-01 solo pide *registrar* los intentos fallidos. Cualquier cuenta profesional puede
  probar códigos sin límite. Además, los tres mensajes distintos (no existe, venció, revocado) le
  confirman si un código existió.
- **Propuesta:** un RS nuevo, con su CR:
  - bloqueo temporal tras N fallos por cuenta en el login y en el canje;
  - los canjes fallidos también se registran.
- **Decide:** Hernán. **Antes de:** H1 (login) y H4 (canje).

### S-02 · IMPORTANTE · P-14: dónde se registran los intentos fallidos
Ya está anotado en `DECISIONES.md`. **Antes de:** H1.

### S-03 · IMPORTANTE · La expiración de sesión no tiene un valor
RS-01 y HU-01 crit. 3 la exigen, pero nadie dijo cuánto dura. **Propuesta:** 15 minutos de
inactividad, y un valor corto en el perfil de pruebas para poder verificarla. **Decide:** Hernán.
**Antes de:** H1.

### S-04 · IMPORTANTE · El service worker de la PWA puede guardar datos clínicos en el teléfono
Si cachea páginas autenticadas, quien tome el teléfono las ve sin sesión, que es justo lo que HU-01
quiere evitar. Ver también A-03. **Propuesta:** si hay PWA, el service worker no cachea nada
autenticado, y esas páginas van con `Cache-Control: no-store`.

### S-05 · IMPORTANTE · Lo borrado puede sobrevivir en la bitácora
- **Qué pasa:** si `REGISTRO_ELIMINADO` guarda en `detalle` el título del registro ("Losartán 50
  mg"), el dato clínico sobrevive al borrado. Eso choca con el derecho de eliminación de la Ley 81
  que el propio docx invoca.
- **Propuesta:** `detalle` guarda solo la categoría y la fecha del evento, nunca el contenido
  clínico.
- **Decide:** Andrés + Hernán. **Antes de:** H1, que es cuando se crea el servicio de bitácora.

### S-06 · MENOR · RS-07 se puede reforzar en la base
Un trigger que rechace `UPDATE` y `DELETE` sobre `bitacora` es una evidencia más fuerte que un `rg`
sobre el código. **Decide:** Justine. **Antes de:** H0 o H1.

### S-07 · MENOR · Los botones "Pedir X" pueden revelar datos
Tienen que aparecer para **todas** las categorías no autorizadas, tengan registros o no, y sin
conteos. Si no, delatan qué existe, contra HU-08 crit. 4 y la frase de la pantalla 09 ("ni sabe que
existe").

### S-08 · MENOR · Permiso ajeno o inexistente → 404
Si un profesional pide `/pro/consulta/{id}` de un permiso que no es suyo, o que no existe, recibe 404.
La denegación explicada (pantalla 18) solo aparece sobre un permiso propio y vigente.

### S-09 · MENOR · RS-10 (HTTPS) no tiene dónde aplicarse
No hay ningún despliegue definido. **Propuesta:** declarar que el entorno local es HTTP, y usar HTTPS
si alguna vez se expone la app.

### S-10 · MENOR · Las claves sembradas se publican
ESPEC trae `axon1234` y va al repo público. No es un problema porque los datos son sintéticos, pero
entonces **nunca** se expone a internet una instancia con los datos sembrados.

### S-11 · MENOR · Los documentos no se cifran en reposo
Depende de P-03. Hay que declararlo como limitación.

---

## 3. Alcance y prioridades

### A-01 · IMPORTANTE · Agregar registros (HU-03) quedó fuera de la fase 1, y es lo que respondía al Sprint 0
- **Qué pasa:** la observación del Sprint 0 fue "¿quién alimenta el diario?", y la respuesta del
  producto es "la paciente, fotografiando el papel". Una demo solo con datos sembrados deja esa
  pregunta sin responder. El propio docx se contradice:
  - el principio de mínimo alcance (2.2) no incluye la carga entre las prioridades;
  - la retro (acción 4) la compromete para el Sprint 2.
- **Propuesta:**
  - PB-05 en el **Sprint 4**. En la hoja de ruta de `EQUIPO.md`, María queda libre ese sprint;
  - agregar un paso al recorrido de aceptación: "Ana fotografía un papel nuevo";
  - esto resuelve P-13 y deja un CR.
- **Decide:** Tiphany + María, en la Planning.

### A-02 · IMPORTANTE · La meta de `CLAUDE.md` no coincide con la fase 1
Lista cinco HU (01, 02, 04, 07 y 08). Pero `PLAN.md`, `CRITERIOS.md` y el recorrido de aceptación
incluyen también HU-09 (revocar) y HU-10 (actividad), y parte de HU-11. **Propuesta:** la meta pasa a
ser siete HU, más HU-03 si se aprueba A-01.

### A-03 · IMPORTANTE · La PWA (H10) no está en el docx
No tiene RF, ni PB, ni puntos. Entró por `PLAN.md`. **Propuesta:** o se quita, o se agrega un PB-20
por CR. Se recomienda dejarla fuera o como extra sin compromiso (ver S-04).

### A-04 · MENOR · Emergencia en la barra de navegación
La barra tiene cinco destinos, y uno es Emergencia (PB-17, deseable). Si se recorta, queda un enlace
muerto. **Decide:** María, qué se muestra en ese caso.

### A-05 · MENOR · Faltan derechos del titular
Ni borrar la cuenta ni exportar la cartilla están en alcance, y el docx no lo dice. Es una pregunta
probable en la defensa. **Propuesta:** declararlo fuera de alcance de forma explícita en el
siguiente docx.

---

## 4. Tareas, pipeline y pruebas

### T-01 · CRÍTICO · El pipeline del docx no funciona como está escrito
- **Qué pasa:**
  - En GitLab CI cada etapa es un job aislado: lo que arranca en `deploy-test` ya no existe cuando
    corren `e2e` y `security`. Sin un servidor de pruebas permanente, cada job que necesita la app
    tiene que levantarla, con Postgres como servicio.
  - Los runners de GitLab.com corren en contenedores, y ZAP baseline, Chrome y Firefox headless se
    usan como imágenes. Eso choca con "Docker: prohibido" de `CLAUDE.md`. El docx en realidad solo
    dijo que Docker "no forma parte de la propuesta base".
- **Propuesta:**
  - Una DEC que diga: "la app no se contenedoriza (sin Dockerfile ni compose), pero el CI usa
    imágenes estándar".
  - Las etapas quedan así:
    - `deploy-test` levanta la app en su propio job y verifica que `/salud` responda;
    - `e2e` y `security` levantan la app en su propio job.
  - La alternativa es un runner propio en una laptop, que es frágil.
- **Decide:** Hernán. **Antes de:** empezar PB-14 en el Sprint 2.

### T-02 · IMPORTANTE · No se puede esperar 15 minutos para probar un vencimiento
El vencimiento de un permiso y la expiración de la sesión necesitan un reloj controlable desde las
pruebas. **Propuesta:** inyectar el reloj (`java.time.Clock`), y en las pruebas usar uno fijo. El
prototipo ya tenía un reloj simulado. **Decide:** Justine. **Antes de:** H3.

### T-03 · IMPORTANTE · Los archivos semilla quedan ignorados por git
`/almacen/` está en `.gitignore`. Los archivos de ejemplo de la cartilla tienen que vivir en el repo
(por ejemplo, `src/main/resources/semilla/`) y copiarse al almacén al sembrar. **Decide:** Andrés.
**Antes de:** H1.

### T-04 · IMPORTANTE · Cómo guardar las categorías (RNF-09)
Para que agregar una categoría no obligue a tocar el mecanismo de permisos, el alcance no se guarda
con un tipo `ENUM` de Postgres ni con una máscara de bits: va en una tabla o en un arreglo de texto.
**Decide:** Justine. **Antes de:** H0.

### T-05 · MENOR · Las métricas de producto no tienen responsable
El docx (3.7) promete tres métricas "a partir del Sprint 2". Nadie las tiene asignadas, y con datos
sintéticos miden la demo, no a usuarios reales. **Propuesta:** Andrés las saca con consultas SQL
sobre la bitácora desde el Sprint 4, declarando que son sobre la demo.

### T-06 · MENOR · RNF-01 y RNF-02 no tienen quién los mida
RNF-01 (< 3 s) y RNF-02 (< 10 s, 5 MB) no tienen CP ni responsable, y el límite de 5 MB por archivo
no está en ESPEC. **Propuesta:** Andrés mide los tiempos con Selenium, y el límite se agrega a ESPEC.

### T-07 · MENOR · CP-12 con Selenium no alcanza
Selenium solo prueba que no hay botones. **Propuesta:** complementarlo con una prueba de rutas: un
`PUT` o `DELETE` sobre la actividad devuelve 404 o 405.

### T-08 · MENOR · La demo y las pruebas necesitan dos sesiones a la vez
Ana y la Dra. Rivera tienen que estar conectadas al mismo tiempo. Eso significa dos navegadores o
perfiles para la demo, y dos drivers en Selenium (CP-09, CP-11).

---

## 5. Alineación con el docx del Sprint 1

**Alineado:**
- roles y responsables;
- stack;
- RF-01 a RF-16 y RS-01 a RS-15, idénticos;
- backlog de 91 + 16 puntos y el orden de recorte;
- CP-01 a CP-14 (DEC-03);
- la limitación de la cámara con Selenium;
- la huella fuera del MVP;
- Docker fuera de la propuesta base.

### D-01 · IMPORTANTE · `CRITERIOS.md` tiene criterios que el docx no tiene, sin CR
Todos salen de un RS o RNF que ya estaba en el docx, así que son un refinamiento trazable. Pero
cambian criterios ya entregados y deben quedar como **CR-14**:

| HU | Criterio agregado | Sale de |
|---|---|---|
| HU-01 | crit. 1 "ni siquiera parcial en el HTML"; crit. 5 intentos fallidos registrados | RS-05, RS-01 |
| HU-02 | crit. 4 sin ruta para buscar o listar pacientes | RS-14 |
| HU-04 | crit. 4 "sin institución anotada"; crit. 7 documento que no carga | RNF-08, HU-11 |
| HU-07 | crit. 5 alfabeto; crit. 7 creación registrada | RNF-06, RF-11 |
| HU-08 | crit. 3 código de otro profesional; crit. 4 "no viajan en el HTML"; crit. 8 no es expediente; crit. 9 tiempo restante | RF-08, RS-05, RNF-05 |
| HU-10 | crit. 5 "ni existe endpoint" | RS-07 |

### D-02 · MENOR · La matriz de trazabilidad del docx tiene errores
- RF-15 apunta a CP-10, pero CP-10 prueba la denegación, no la solicitud: RF-15 no tiene un caso real.
- RF-09 se prueba sobre todo con CP-09.
- RF-16 apunta a "revisión del conjunto", que no es un CP. Aun así, la métrica dice "16 de 16 con
  caso de prueba".

Se corrige en el docx del Sprint 2.

### D-03 · MENOR · Acciones de la retro que no se pueden cumplir en el Sprint 2
PB-05, CP-04 y ZAP en el pipeline dependen de piezas que todavía no existen. Ya está tratado en
`EQUIPO.md` §5. Se registra como decisión de la Planning.

### D-04 · MENOR · Erratas en el docx
La portada dice "Justinie" y la tabla dice "Justine". La portada dice "María Felix" y la tabla dice
"María Félix".

---

## 6. Errores en lo armado en las sesiones anteriores

| ID | Qué está mal | Arreglo |
|---|---|---|
| M-01 | El README dice `cp .env.example .env`, pero Spring Boot no lee `.env` por su cuenta | En H0: `spring.config.import=optional:file:.env[.properties]` o variables de entorno |
| M-02 | `publicar.sh` publica el `main` local, que puede estar desactualizado | Hacer `git fetch` y publicar `origin/main` |
| M-03 | La hoja de ruta de `EQUIPO.md` deja PB-05 en el Sprint 5 aunque María queda libre en el 4 | Moverlo al Sprint 4 si se aprueba A-01 |
| M-04 | `pre-push` rechaza una rama que contenga commits de otra persona (por ejemplo, si nace de una rama ajena sin fusionar) | Es intencional; documentar en `EQUIPO.md` que las ramas siempre nacen de `main` |

---

## 7. Qué decidir, y para cuándo

| Antes de… | Hallazgos |
|---|---|
| **La Planning del Sprint 2** | A-01 (P-13), A-02, A-03, D-01 (CR-14), T-01, T-05, T-06 |
| **H0** (esquema) | R-05 edad, R-06 ficha fuera de V1, R-07 estado guardado, T-04 categorías, S-06 trigger, M-01 |
| **H1** | R-09 cuentas y segundo paciente (P-05), S-01 límites, S-02 (P-14), S-03 expiración, S-05 detalle de bitácora, R-15 logout, T-03 archivos semilla |
| **H2** | R-08 documento para el profesional |
| **H3** | T-02 reloj controlable |
| **H4** | R-01 ampliación, R-02 criterio vs PB-19, R-03 flujo de "Pedir", R-04 eventos (P-10), S-07, S-08 |
| **H7 a H9** | R-10, R-11, R-12, R-16, S-04 |
