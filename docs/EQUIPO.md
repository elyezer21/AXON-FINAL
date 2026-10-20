# Plan de trabajo del equipo

Cómo trabajan los cinco, quién hace qué en cada parte del desarrollo y de la seguridad, y en qué
orden. Sale del documento del Sprint 1 (roles, backlog, requisitos de seguridad, retro y riesgos),
de `PLAN.md` y de `docs/ESPEC.md`.

**Lo que está en _propuesta_** se confirma en la Planning del Sprint 2 y queda como DEC en
`docs/DECISIONES.md`. Lo demás ya estaba decidido en el docx.

Qué instala cada quien y cómo se usa cada herramienta: `docs/HERRAMIENTAS.md`.

---

## 1. En una página

1. **Una persona, un PB, una rama.** Cada PB se hace completo (plantilla, controlador, servicio,
   prueba) por su responsable. No hay "el de frontend" y "el de backend": cada PB es una rebanada
   vertical, como decidió el equipo en el docx (sección 2.10).
2. **Primero los cimientos, después en paralelo.** Mientras no existan el esqueleto, el esquema, el
   layout, la seguridad base y el servicio de bitácora, nadie más puede avanzar sin pisarse (§4).
3. **A `main` solo se entra por pull request**, revisado por otra persona según la matriz del §6.
   Todo lo que toca acceso lo revisa también el agente `guardian-acceso` y, siempre, Hernán.
4. **Un PB está hecho** cuando cumple la Definición de Hecho (§6), no cuando la pantalla se parece
   al diseño.
5. **Cada quien responde por su código en la defensa.** El agente ayuda a escribirlo; entenderlo y
   poder explicarlo es de quien firma el commit.
6. **La seguridad no es un PB aparte:** cada responsable implementa los RS de su parte (§8) y
   Hernán los verifica.

---

## 2. Quién es dueño de qué

Del docx (sección 1 y backlog 2.10). Las pantallas se reparten según el PB que las necesita.

| | Tiphany | María | Justine | Andrés | Hernán |
|---|---|---|---|---|---|
| **Rol Scrum** | Scrum Master | Product Owner + Developer | Developer | Developer | Developer |
| **Área técnica** | Gestión Scrum, documentación y seguimiento | Interfaz del paciente; requisitos y validación funcional | Backend, modelo de datos, permisos | Calidad: Selenium, pruebas de servicios, datos de prueba | Seguridad, acceso, vista profesional, DevOps |
| **PB núcleo** | — | PB-01, 05, 06, 07, 08 | PB-02, 04, 09 | PB-12, 13, 15 | PB-03, 10, 11, 14, 16 |
| **Puntos núcleo** | — | 26 | 21 | 16 | 28 |
| **PB deseables** *(propuesta)* | — | PB-17 | — | — | PB-18, PB-19 |
| **Pantallas** | — | Valida todas; 02–06 cartilla y visor, 07/07b agregar, 12 ficha (deseable), layout común | 01 login paciente, 09 compartir, 10 código | 13 actividad | 14 login profesional, 11 permisos, 15–18 canje y consulta, 19–20 emergencia (deseable) |
| **Hitos principales** | Seguimiento de cada uno | Aceptación de cada uno; H0 (base), H2, H7, H8 | H0 (esquema), H1, H3 | H1 (datos), H5, H6 | H1, H3 (revocar), H4, H6 (CI), H10 |
| **Casos de prueba que automatiza o garantiza** | — | Valida el recorrido de aceptación; CP-05, 06 (con Andrés) | CP-02, 08, 16 | Toda la suite; dueño de CP-01, 12 | CP-03, 09, 10, 11, 15 |
| **Decisiones que le tocan** | — | P-05, 06, 07, 08, 09, 13 | P-14, migraciones | — | P-10, 11, 12 |
| **Secciones del docx de entrega** | 3.1, 3.2, 3.7 métricas, 3.8 retro, ceremonias | 2 (requisitos, HU, trazabilidad, cambios) y 3.9 riesgos | 3.6.1 modelo de datos | 3.4 evidencias de calidad | 3.5 seguridad, 3.6.2 CI |

**Carga.** Hernán (28 puntos, más la revisión de seguridad de todos los PR) y María (26 puntos, más
las tareas de Product Owner) son los más cargados. Andrés es el menos cargado (16). *Propuesta:*
Andrés apoya a Hernán en la exploración manual con ZAP y en la etapa `e2e` del pipeline, y Tiphany,
como Scrum Master, lleva la redacción del docx y le da seguimiento a las decisiones pendientes de María.

---

## 3. Qué hace cada uno

### Hernán Solano (tú) · Seguridad, acceso, vista profesional, DevOps

**Antes de empezar el Sprint 2, como dueño del repo:**
- [ ] Verificar `hernansolano@ieee.org` en GitHub (*Settings → Emails*).
- [ ] Invitar a los cuatro a `axon-team` (*Settings → Collaborators*). Pedirles su usuario de GitHub.
- [ ] Pedir el GitHub Student Developer Pack. Con Pro: proteger `main`, exigir un PR con una
      aprobación, activar `CODEOWNERS` y el tablero en *Projects* (resuelve P-12).
- [ ] Definir con el equipo cómo llega el código a GitLab CI y crear el proyecto en GitLab
      (P-11). No hace falta el pipeline completo todavía: basta con `build` y `test` en el Sprint 2.
- [ ] Crear la organización de Bitwarden y guardar ahí la primera clave que aparezca.
- [ ] Instalar gitleaks.
- [ ] Preguntar a la docente, junto con Tiphany, si el repo público puede abrirse antes del cierre
      del semestre.

**En el desarrollo:**
- **PB-03 · login profesional (H1).** Pantalla 14 con fondo `--tinta`; la configuración de Spring
  Security con los dos roles separados y los dos formularios de login (`/login` y `/pro/login`).
  Paciente en `/pro/**` → 403; profesional en `/cartilla/**` → 403.
- **PB-11 · revocación (H3).** Pantalla 11, `POST /permisos/{id}/revocar`, efecto inmediato y evento
  `PERMISO_REVOCADO`.
- **PB-10 · canje y consulta (H4).** Pantallas 15–18. Es el hito que demuestra el producto. El
  filtrado por alcance va en la consulta a la base, no en la plantilla. Tres mensajes distintos:
  inválido, vencido y revocado.
- **PB-14 · repo y pipeline (H6).** `.gitlab-ci.yml` con `build → test → deploy-test → e2e →
  security`.
- **PB-16 · ZAP (H10).** Exploración manual desde H4 y baseline en el pipeline al final.

**Como responsable de seguridad, de forma continua:**
- Revisar todo PR que toque acceso (lista en el §6), sea de quien sea.
- Llevar la matriz de RS del §8 al día: cada RS con su evidencia.
- Revisar cada semana que no haya secretos ni datos reales en el repo.

### Tiphany Díaz · Scrum Master

- [ ] Armar el tablero con las columnas Backlog → Sprint → En curso → En revisión → Hecho.
- [ ] Facilitar la Planning con Planning Poker y guardar la captura (acción 2 de la retro).
- [ ] Juntar el daily asíncrono (§7) y anotar los bloqueos.
- [ ] Al cierre: `/cerrar-sprint`, velocidad real y recalibración (acción 9 de la retro), y las
      secciones de proceso del docx.
- [ ] Cuidar la duración fija de las ceremonias (§7). Es la mitigación que declaró el docx.

### María Ferrer · Product Owner e interfaz del paciente

**Como Product Owner:**

**Antes y al inicio del Sprint 2:**
- [ ] Validar con la docente el enfoque reformulado y la regla de acceso de emergencia (acción 1 de
      la retro).
- [ ] Crear en GitHub Projects un issue por PB, con el texto de su HU, sus criterios (de
      `CRITERIOS.md`), sus CP y etiquetas `PB-NN`, `HU-NN` y `sprint-N`.
- [ ] Resolver P-05 (clave del Dr. Solís), P-06 (el `8` en los códigos de ejemplo) y P-07 (los
      textos que `UI.md` no define). **Bloquean H1 y H3.**
- [x] Llevar a la Planning una propuesta para P-13 (HU-03 en el Sprint 2 o no). Resuelta en DEC-23.
- [ ] Publicar la encuesta del Anexo A, con al menos 25 respuestas (acción 3 de la retro).

**En cada sprint:**
- Priorizar el backlog antes de la Planning.
- Aprobar todo PR que toque `CRITERIOS.md` o `CAMBIOS.md`. Todo cambio de requisito deja un CR.
- Comentar en los PR de pantallas si los textos no coinciden con `UI.md`. No hace falta programar:
  se hace desde la web de GitHub.
- Antes de la Review, recorrer en la app el "Recorrido de aceptación" de `PLAN.md` y marcar qué
  pasos funcionan.
- Redactar la sección 2 del docx (requisitos, historias, trazabilidad, cambios) y los riesgos.

**Como developer:**
- **PB-01 · base (H0).** Es el esqueleto Spring Boot, el layout Thymeleaf común, la navegación de
  los cinco módulos y la hoja CSS con las variables y las dos pilas tipográficas de `UI.md`.
  *Propuesta:* se hace en pareja con Hernán, en una sesión en la máquina que ya tenga Maven y
  Postgres, porque es el cuello de botella de todo el equipo.
- **PB-07 y PB-06 · cartilla y visor (H2).** Pantallas 02–06: agrupar por categoría, orden
  descendente, procedencia y los tres estados del visor.
- **PB-05 · agregar registro (H7)** y **PB-08 · corregir y eliminar (H8).**
- Cuidar la coherencia visual: los demás usan los fragmentos y las variables que ella define. Si
  alguien necesita un componente nuevo, se lo pide a ella.
- Decidir P-08 (etiqueta «con documento») y P-09 (marca de `CONSULTA_DENEGADA`).

### Justine Hernández · Backend, modelo de datos, permisos

- **PB-04 · modelo (H0–H1).** `V1__esquema_inicial.sql` con las siete tablas de `ESPEC.md` §2, las
  entidades JPA y los repositorios. Es dueña de las migraciones: nadie crea un archivo `V<n>` sin
  pedirle el número (§9).
- **PB-02 · login paciente (H1).** Pantalla 01, login por cédula, claves con BCrypt (RS-11), sesión
  que expira y registro de intentos fallidos (P-14).
- **PB-20 · registro de paciente (H1b), propuesta de responsable.** CR-14: `GET|POST /registro`, pantalla
  01b de `UI.md`, cédula única, clave con BCrypt, va al login con aviso sin abrir sesión y mensaje
  neutro si la cédula existe (CP-17, CP-18). Reglas del formulario: P-15.
- **PB-09 · permisos (H3).** Pantallas 09 y 10, el generador de códigos con el alfabeto de
  `ESPEC.md` §4 (CP-16), y la vigencia calculada al vuelo, nunca guardada como "vencido" por un job.
- Todas las consultas del paciente filtran por el paciente de la sesión. Un registro ajeno
  devuelve 404 (CP-02).

### Andrés Mendoza · Calidad

**En el Sprint 2:**
- [ ] **PB-13 · datos sintéticos.** Los datos de `ESPEC.md` §8 en el sembrado de `dev` (DEC-25: no en
      Flyway), y los archivos de ejemplo (imágenes y PDF) con una marca visible de "SINTÉTICO".
- [ ] **Servicio de bitácora, adelantado de PB-12.** Solo inserción, con un único método
      `registrar(...)`. Lo usan H1, H3 y H4, así que tiene que existir antes que ellos. La pantalla
      de Actividad (13) llega en H5.
- [ ] **Base de Selenium.** Perfil Maven `e2e`, Page Objects y el navegador elegido por propiedad
      (Chrome y Firefox, RNF-03). Primeros casos: CP-01 y CP-03.
- [ ] **Catálogo de `data-testid`** a partir de `UI.md` §5. Revisa que cada PR de pantallas los
      traiga.

**Cada sprint:**
- Automatizar los CP de lo que se cerró ese sprint y mantener la suite en verde.
- Revisar los PR de María (§6).
- Redactar la sección 3.4 del docx con la lista de CP automatizados y los reportes.
- *Propuesta:* apoyar a Hernán en ZAP.

---

## 4. Orden del desarrollo

```
        H0  cimientos (María + Hernán en pareja; Justine el esquema; Andrés datos y bitácora)
         │
         ▼
        H1  identidad ─── Justine: login paciente · Hernán: login profesional
         │                 Andrés: datos sembrados + CP-01, CP-03
         │
   ┌─────┼─────────────────────┐
   ▼     ▼                     ▼
  H2    H3                    (Andrés: suite y CI)
 María  Justine: crear permiso
        Hernán: revocar
   │     │
   └──┬──┘
      ▼
     H4  canje y consulta ─── Hernán   ◄── necesita permisos (H3) y registros (H2)
      │
      ▼
     H5  actividad ─── Andrés            H6  pipeline completo ─── Hernán + Andrés
      │
      ▼
   Recorrido de aceptación de la fase 1 = video de la Review
      │
      ▼
   Fase 2: H7 agregar (María) · H8 corregir (María) · H9 emergencia (deseable) · H10 ZAP y PWA
```

### Lo que debe existir antes de trabajar en paralelo

Son los "contratos" del equipo. Si alguien necesita cambiar uno, lo avisa en el chat y el cambio
va en un PR propio, revisado por el dueño.

| Contrato | Dueño | Hito |
|---|---|---|
| `pom.xml`, estructura de paquetes, perfil `dev`, `/salud` | María (con Hernán) | H0 |
| Esquema `V1`, entidades y repositorios | Justine | H0 |
| Layout, fragmentos, navegación y CSS con las variables de `UI.md` | María | H0 |
| Configuración de Spring Security con los dos roles | Hernán | H1 |
| Servicio de bitácora, solo inserción | Andrés | H1 |
| Datos sintéticos sembrados | Andrés | H1 |
| Catálogo de `data-testid` | Andrés | H1 |

*Propuesta de paquetes, para confirmar en H0.* Separar por área reduce los conflictos. Los nombres
van en inglés, según la convención del repo:
- `identity`: logins y roles;
- `record` y `document`: la cartilla y el visor;
- `permission`: crear y revocar permisos;
- `professional`: canje y consulta;
- `audit`: la bitácora.

---

## 5. Hoja de ruta por sprint · propuesta

Un sprint por semana, como en el docx. **Hay que confirmar las fechas y cuántos sprints quedan en el
semestre** (ver §10). La velocidad real todavía no se conoce, así que el compromiso se recalibra al
cierre del Sprint 2 (acuerdo del equipo en la retro).

| Sprint | Objetivo | PB comprometidos | Pts |
|---|---|---|---|
| **2** | Cimientos e identidad: la paciente y el profesional entran, cada uno solo a lo suyo | PB-01, 04, 02, 03, 13 · además, sin puntos todavía: PB-14 (repo + `build`/`test`), base de Selenium con CP-01 y CP-03, servicio de bitácora | 24 |
| **3** | Mi cartilla es mía: la veo, abro el original y agrego registros (DEC-23) | PB-20 (hecho), 07, 06, 13, 05 · CP-02, 15 | 26 |
| **4** | El producto demostrado: compartir, canjear, consulta limitada, denegación y revocación en vivo | PB-09, 11, 10, 19 (PB-19 se recorta primero) · ZAP manual · P-16 decidida antes | 24 |
| **5** | Fase 1 cerrada con evidencia: actividad, Selenium y pipeline | PB-12, PB-15 (suite completa), PB-14 (pipeline completo) · recorrido de aceptación completo. PB-14 y PB-15 suman sus puntos aquí, cuando se completan | 18 |
| **6** | Fase 2: corregir, eliminar y ficha de emergencia | PB-08, PB-17, PB-16 | 15 |
| **7–8** | Emergencia completa, PWA y holgura | PB-18 y lo que haya quedado | — |

**Diferencias con lo que prometió la retro del Sprint 1** (3.8.3). La Planning debe decidirlas y
dejarlas registradas:
- **Carga de registros (PB-05) en el Sprint 2:** necesita la cartilla (H2), que a su vez necesita
  los cimientos. Entra en el Sprint 3, justo después de H2 (DEC-23, resuelve P-13).
- **Automatizar CP-04 en el Sprint 2:** CP-04 es la carga de registros, así que sigue a PB-05. Se
  propone automatizar CP-01 y CP-03 en el Sprint 2, y CP-06 en el Sprint 3.
- **ZAP en el pipeline en el Sprint 2:** ZAP necesita la app corriendo con rutas protegidas. Se
  propone exploración manual en el Sprint 4 y baseline en el pipeline después.
- **PB-15 (8 pts) abarca varios sprints:** sus puntos solo cuentan cuando se completa entero. Se
  propone partirlo en la Planning (por ejemplo, PB-15a base + CP-01/03 y PB-15b resto de la fase 1)
  para que la velocidad sea medible.

---

## 6. De un issue a `main`

### Definición de Listo, para poder empezar un PB
- Tiene issue con su HU, sus criterios y sus CP.
- Los contratos que necesita (§4) ya están en `main`.
- Ninguna P-NN pendiente lo bloquea.
- Se sabe qué pantallas usa (lo dice `PLAN.md`).

### El flujo
1. Mover el issue a *En curso*.
2. En la terminal: `git switch main`, `git pull` y `git switch -c pb-NN-nombre-corto`.
3. Abrir `claude` y correr `/abrir-sesion`. El agente propone qué va a tocar; se aprueba antes de
   que escriba.
4. Trabajar en commits pequeños. `git pull --rebase origin main` al menos una vez al día.
5. `/cerrar-hito`: corre la verificación, los criterios, el guardián de acceso y los registros.
6. `/abrir-pr`, y el issue pasa a *En revisión*.
7. El revisor revisa en menos de 24 h. Si pide cambios, se corrigen en la misma rama.
8. Merge con *Create a merge commit*, nunca *squash*: el squash de GitHub mete líneas
   `Co-authored-by`. Se borra la rama y el issue pasa a *Hecho*.

**Tamaño.** Un PR con más de ~400 líneas cambiadas se parte. Una rama no vive más de tres días.

### Quién revisa a quién

| Autor | Revisor | Además, si aplica |
|---|---|---|
| María | Andrés (testids y comportamiento) | — |
| Justine | Hernán | — |
| Hernán | Justine | El guardián de acceso siempre |
| Andrés | María | — |

**Siempre pasan por Hernán** los PR que tocan seguridad, login o roles, permisos, canje, consulta
profesional, documentos, bitácora o migraciones. Si el autor es Hernán, los revisa Justine y el
guardián debe dar `APTO`.
**Siempre pasan por María** los cambios en `CRITERIOS.md`, `CAMBIOS.md` o textos de `UI.md`.

### Definición de Hecho
- [ ] La verificación del hito en `PLAN.md` pasa.
- [ ] Todos los criterios de sus HU en `CRITERIOS.md` pasan (agente `verificador-criterios`).
- [ ] Cada CP del PB tiene su prueba automática, y pasa.
- [ ] Los textos salen tal cual de `UI.md` y todo lo interactivo lleva `data-testid`.
- [ ] Si toca acceso: el guardián da `APTO` y Hernán aprueba.
- [ ] Sin secretos ni datos reales. Si hay archivos privados nuevos, están marcados `export-ignore`.
- [ ] Revisado por otra persona y ya en `main`.
- [ ] `BACKLOG.md`, `PROGRESS.md` (si cierra hito) y el registro del sprint actualizados.

---

## 7. Ceremonias y evidencias

Calendario semanal *(propuesta; ajustar a los horarios del grupo)*:

| Cuándo | Qué | Quién | Duración | Evidencia, en `docs/sprints/SPRINT-N.md` |
|---|---|---|---|---|
| Lunes | **Planning** con Planning Poker | Todos; facilita Tiphany; prioriza María | 60 min máx. | Captura del Poker y compromiso con puntos |
| Mar–jue | **Daily asíncrono** en el chat del grupo antes de las 10 p. m.: *qué hice · qué haré · qué me bloquea* | Todos; Tiphany lo junta | 2 min c/u | Resumen semanal de bloqueos |
| Jueves noche | **Corte de código:** lo que no tenga PR aprobado no entra al sprint | Todos | — | — |
| Viernes | **Review:** demo del recorrido de aceptación que ya funcione | Todos; valida María | 30 min | Video o capturas del recorrido |
| Viernes | **Retrospectiva** | Todos; facilita Tiphany | 30 min | Qué hicimos · qué nos costó · acciones con responsable |
| Viernes | `/cerrar-sprint` y armado del docx | Tiphany + María; cada dueño su sección (§2) | — | El docx del sprint en `docs/entregas/sprint-N/documento/` |

**Evidencias que pide la rúbrica, por criterio** (detalle en `HERRAMIENTAS.md` §4):
- **Calidad:** Andrés, con la suite y los reportes.
- **Seguridad:** Hernán, con ZAP y la matriz del §8.
- **Agilidad y DevOps:** Tiphany con el tablero, el Poker y la velocidad; Hernán con el pipeline.
- **Gestión:** María, con requisitos, cambios y riesgos.

---

## 8. Seguridad: quién la implementa y cómo se demuestra

### Matriz de requisitos de seguridad

| RS | Qué exige | Implementa | Hito | Cómo se demuestra |
|---|---|---|---|---|
| RS-01 | Autenticación, expiración de sesión, registro de intentos fallidos | Justine (paciente), Hernán (profesional) | H1 | CP-01; criterios 3 y 5 de HU-01. Dónde se registran los intentos: P-14 |
| RS-02 | El paciente accede solo a su cartilla | Justine + María | H2 | CP-02: registro ajeno → 404 |
| RS-03 | Tener cuenta profesional no da acceso a nada | Hernán | H1, H4 | CP-03 |
| RS-04 | El permiso se valida en el servidor antes de entregar datos | Hernán + Justine | H4 | CP-09 sobre el HTML crudo |
| RS-05 | Ocultar en la interfaz no es control de acceso | Todos; verifica Hernán | H4 | `curl` + `grep` del HTML servido; guardián |
| RS-06 | Vigencia y revocación con efecto inmediato | Justine (vigencia), Hernán (revocar) | H3 | CP-11; verificación de H3 |
| RS-07 | Bitácora de solo inserción | Andrés | H1 (servicio), H5 (vista) | CP-12; `rg` sin update/delete; sin rutas de escritura |
| RS-08 | La ficha de emergencia expone solo lo definido | María (deseable) | H9 | CP-13 |
| RS-09 | Emergencia con motivo y notificación | Hernán (deseable) | H9 | CP-14 |
| RS-10 | HTTPS/TLS donde el despliegue lo permita | Hernán | H10 | Se declara: el ambiente local es HTTP |
| RS-11 | Contraseñas con BCrypt | Justine | H1, H1b | Prueba de servicio: la clave guardada empieza con `$2`; también la del registro (CP-18) |
| RS-12 | Validación de entrada en todas las rutas | Cada dueño en sus formularios | Todos | Bean Validation, consultas parametrizadas, ZAP |
| RS-13 | Documentos sin dirección adivinable | María (visor) + Justine (almacén) | H2 | CP-15 |
| RS-14 | Sin rutas de búsqueda ni listado de pacientes | Todos; verifica Hernán | Todos | Guardián en cada PR; `rg` sobre las rutas. El registro no confirma qué cédulas existen (CP-18) |
| RS-15 | Solo datos sintéticos | Andrés | H1 | Revisión del conjunto de datos |

### Lo que nadie desactiva
Spring Security trae de fábrica varias protecciones: el token CSRF en los formularios, las
cabeceras de seguridad, la cookie de sesión `HttpOnly` y la renovación de sesión al iniciar sesión.
**No se apagan para "hacer que funcione".** Si algo choca con ellas, se consulta con Hernán.
Qué hacer con los hallazgos de ZAP sobre cabeceras (por ejemplo, CSP) se decide en H10.

### Tres niveles de revisión
1. **Mientras se escribe:** el dueño aplica los RS de su parte.
2. **Antes del PR:** `/cerrar-hito` lanza `guardian-acceso` sobre el diff. Un hallazgo `BLOQUEA`
   impide abrir el PR.
3. **En el PR:** Hernán revisa todo lo que toca acceso. Desde H4, ZAP manual sobre los cinco puntos
   de la sección 3.5.2 del docx.

### Secretos y datos
- Ninguna clave entra a ningún repo. Van en `.env` local, en las variables del CI y en Bitwarden
  para compartir entre el equipo.
- Nunca se pegan claves en el chat del grupo ni en un issue.
- Solo datos sintéticos. Ningún documento real, tampoco "solo para probar".

### Si pasa algo
- **Se subió una clave:** avisar a Hernán en el momento y **rotarla**, es decir, dar de baja la
  clave y crear otra. Borrarla del repo no alcanza: ya quedó en el historial y en los clones.
- **Apareció un dato real:** se borra, se avisa a Hernán y a Tiphany, y se revisa cómo llegó.
- **Se encontró una vulnerabilidad:** issue privado con la etiqueta `seguridad`, asignado a Hernán.
  No se discute en público.

---

## 9. Trabajar sin pisarse

| Archivo | Regla |
|---|---|
| `PROGRESS.md` | Solo se toca en el PR que cierra un hito |
| `docs/sprints/SPRINT-N.md` | Solo se agregan líneas al final del registro de sesiones |
| `docs/DECISIONES.md` y `CAMBIOS.md` | Si dos PR usan el mismo número, quien hace merge segundo renumera el suyo |
| `docs/BACKLOG.md` | Cada quien cambia solo el estado de sus PB |
| Migraciones de Flyway | Número asignado por Justine; una migración ya en `main` **nunca** se edita, se crea otra. La base local se puede rehacer (`flyway:clean` + `migrate`, solo en `dev`) |
| Layout, CSS y fragmentos | Los cambia María, o se le pide un PR a ella |
| Configuración de seguridad | La cambia Hernán, o pasa por su revisión |
| `.claude/` (skills, agentes, permisos) | Cambios por PR revisado por Hernán, porque afectan a los cinco |

---

## 10. Trabajar con agentes de IA en equipo

- **Cada developer usa su propia cuenta** y la herramienta que prefiera: Claude Code, Codex,
  Cursor, Copilot u otra.
- **Las reglas son las mismas para todas:** viven en `AGENTS.md`. Codex, Cursor, Copilot y la
  mayoría de herramientas lo leen solas; Claude Code lo recibe porque `CLAUDE.md` lo importa. Una
  regla nueva se escribe en `AGENTS.md`, nunca en `CLAUDE.md`.
- **Todas las sesiones son iguales:** `abrir-sesion`, trabajo en un PB, `cerrar-hito` y
  `abrir-pr`. Entre una sesión y otra, se limpia el contexto (`/clear` o una conversación nueva).
- **Con Claude Code** esos pasos son skills (`/abrir-sesion`…) y agentes, que vienen en `.claude/`.
- **Con otra herramienta** no hay skills ni agentes, pero los pasos son los mismos: se le pide
  *"sigue `.claude/skills/abrir-sesion/SKILL.md`"*, y para la revisión de acceso *"revisa el diff
  siguiendo `.claude/agents/guardian-acceso.md`"*. La tabla "Procedimientos del proyecto" de
  `AGENTS.md` los lista todos. `.claude/settings.json` no aplica fuera de Claude Code, pero los hooks
  de git sí (quitan firmas de cualquier herramienta y revisan el autor), siempre que hayas hecho
  `git config core.hooksPath githooks`.
- **El agente propone y la persona decide.** Se lee lo que escribe antes de aceptarlo. Si propone
  algo prohibido (React, Docker, JWT, Lombok) o una ruta que busque pacientes, se le frena.
- **El agente nunca:**
  - trabaja en `main`;
  - usa `--no-verify`;
  - lee `.env`;
  - firma commits o PR;
  - inventa un requisito. Lo que no está definido va como P-NN.
- **El autor es la persona.** Los hooks lo garantizan técnicamente. En la defensa, cada quien
  explica su PB: *"lo escribió el agente"* no es respuesta.
- **Para ahorrar contexto:** una sesión por PB, y abrir solo las capturas del hito.
- **Preferencias personales:** cada uno las guarda donde su herramienta las lea sin subirlas al
  repo. En Claude Code, un `CLAUDE.local.md` en la raíz ("explícame paso a paso", "no me propongas
  commits"), que está en `.gitignore`; en otras, su configuración personal o global. Nunca en
  `AGENTS.md`: eso lo leen los agentes de todos.

---

## 11. Acuerdos de trabajo

Cómo trabaja el equipo, más allá del producto. Salen de las retros o de una conversación del
equipo; se agregan aquí con un PR `varios-…`, con fecha.

**Qué va dónde**

| Si es… | Va en |
|---|---|
| Una elección entre alternativas técnicas o de producto | `docs/DECISIONES.md` (DEC / P) |
| Un cambio a un requisito, HU, criterio o CP | `docs/CAMBIOS.md` (CR) |
| Una regla de cómo trabajamos todos | Aquí |
| Algo que el agente debe saber en **todas** las sesiones | Además, una línea en `AGENTS.md` |
| Una preferencia de una sola persona | Su `CLAUDE.local.md` o la configuración personal de su herramienta (no se sube) |

**Acuerdos**

| Fecha | Acuerdo |
|---|---|
| 2026-09-28 | Las tareas varias (guías, README, scripts, `.gitattributes`, organización del repo) no son PB. Van en una rama `varios-nombre-corto`, su PR no lleva "PB-NN" y no entran al backlog, al registro del sprint ni a la velocidad. En su PR, la casilla de `BACKLOG.md` va como "no aplica". |

---

## 12. Riesgos del equipo

Complementan los riesgos del producto del docx (3.9).

| Riesgo | Mitigación | Responsable |
|---|---|---|
| H0 se retrasa y bloquea a los cinco | Sesión en pareja el primer día; mientras tanto, Justine escribe el SQL, Andrés los datos y Tiphany los issues, porque nada de eso depende de Maven | María + Hernán |
| Solo una máquina tiene el ambiente listo | Todos instalan según `HERRAMIENTAS.md` antes de la Planning; Tiphany lo pregunta en el primer daily | Cada uno |
| Hernán es cuello de botella de revisión | Revisión en menos de 24 h; si no puede, revisa Justine y el guardián debe dar `APTO` | Hernán |
| Las decisiones de Product Owner se postergan por el desarrollo | Tiempo fijo en la Planning para cerrar pendientes; Tiphany les da seguimiento en el daily | María + Tiphany |
| Conflictos de merge en migraciones o layout | Dueños únicos (§9) y ramas cortas | Justine, María |
| Nadie entiende el código de otro en la defensa | Revisión cruzada real; cada revisor puede explicar lo que aprobó | Todos |
| La velocidad real es menor que la planificada | Orden de recorte del docx (PB-18, PB-17, PB-19) y recalibración al cierre del Sprint 2 | María + Tiphany |

---

## 13. A decidir en la Planning del Sprint 2

1. Fechas del sprint y cuántos sprints quedan en el semestre.
2. P-13 y los ajustes del §5 respecto de la retro.
3. P-11: cómo llega el código a GitLab CI.
4. P-14: dónde se registran los intentos fallidos de login.
5. Las propuestas de este documento: dueños de los PB deseables, la pareja para H0, la estructura
   de paquetes, el apoyo de Andrés en ZAP, partir PB-15 y el calendario de ceremonias.
