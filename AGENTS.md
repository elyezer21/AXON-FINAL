# AXON

Cartilla médica digital controlada por el paciente. Proyecto académico, UTP, grupo 1SF142.

Estas son las reglas del proyecto para **cualquier agente de IA** (Claude Code, Codex, Cursor,
Copilot u otro) y para las personas del equipo. Claude Code las recibe a través de `CLAUDE.md`, que
importa este archivo; las demás herramientas leen `AGENTS.md` directamente.

**Lee este archivo completo al inicio de cada sesión. No leas nada más hasta saber qué hito toca.**
**Meta de esta entrega:** que HU-01, HU-02, HU-04, HU-07 y HU-08 queden funcionando de verdad.
Todo lo demás es secundario.

| Archivo | Qué contiene | Cuándo se lee |
|---|---|---|
| `PROGRESS.md` | Dónde quedó todo | Al abrir sesión, siempre |
| `PLAN.md` | Los hitos y su verificación | Al abrir sesión, siempre |
| `docs/ESPEC.md` | Modelo, rutas, requisitos, datos sembrados | Cuando toque el backend |
| `docs/CRITERIOS.md` | Criterios de aceptación y casos de prueba | Antes de dar un hito por hecho |
| `docs/UI.md` | Paleta, tipografía y los textos exactos de cada pantalla | Cuando toque una vista |
| `docs/pantallas/` | Capturas del diseño | Solo las del hito actual |
| `docs/BACKLOG.md` | PB con puntos, responsable, hito, CP y estado | Al abrir y al cerrar un PB |
| `docs/DECISIONES.md` | Decisiones tomadas (DEC) y pendientes (P) | Antes de interpretar algo que ESPEC no define |
| `docs/CAMBIOS.md` | Cambios de requisitos (CR-13 en adelante) | Cuando algo cambie un RF, HU, criterio o CP |
| `docs/sprints/SPRINT-N.md` | Compromiso, registro de sesiones y cierre del sprint | Al cerrar una sesión |
| `docs/HERRAMIENTAS.md` | Qué usa cada rol y cómo | Cuando falte una herramienta |
| `docs/EQUIPO.md` | Quién es dueño de qué, orden, revisión cruzada, Definición de Hecho, matriz de RS, acuerdos de trabajo | Al abrir un PB y antes de abrir un PR |
| `docs/entregas/` | Entregables de cada sprint: una carpeta `sprint-N/` con `documento`, `factura`, `presentacion`… | Solo si el usuario lo pide |

Las capturas son imágenes y cada una cuesta contexto. `PLAN.md` dice cuáles necesita cada hito;
no abras otras. El docx de entregas es pesado: la información que necesitas ya está en los `.md`.

### Procedimientos del proyecto

Cada procedimiento está escrito en un archivo Markdown. En Claude Code se invocan con su comando;
en cualquier otra herramienta, **abre el archivo y sigue sus pasos tal cual**.

| Cuándo | Archivo con los pasos | En Claude Code |
|---|---|---|
| Al empezar: orienta, pregunta PB y rama, no toca nada | `.claude/skills/abrir-sesion/SKILL.md` | `/abrir-sesion` |
| Al terminar un hito o PB: verificación, criterios, acceso, registros, commit | `.claude/skills/cerrar-hito/SKILL.md` | `/cerrar-hito` |
| Para mandar la rama a revisión | `.claude/skills/abrir-pr/SKILL.md` | `/abrir-pr` |
| Cada vez que se elige entre alternativas o se interpreta algo no definido | `.claude/skills/registrar-decision/SKILL.md` | `/registrar-decision` |
| Al cierre del sprint: tablas para el documento de entrega | `.claude/skills/cerrar-sprint/SKILL.md` | `/cerrar-sprint` |
| Revisión del diff contra la regla de acceso y los RS (solo lectura) | `.claude/agents/guardian-acceso.md` | agente `guardian-acceso` |
| Verificación de un hito contra `CRITERIOS.md` | `.claude/agents/verificador-criterios.md` | agente `verificador-criterios` |

Cuando un procedimiento diga "lanza el agente X", fuera de Claude Code significa: haz tú esa
revisión siguiendo `.claude/agents/X.md`, sin editar archivos, y reporta el resultado en el mismo
formato que ese archivo pide.

---

## Repositorios

- `hernansolano/axon-team`, **privado**, es `origin`. Todo el trabajo va aquí.
- `hernansolano/axon`, **público**, lo arma `scripts/publicar.sh` con `git archive`, sin historial y
  sin lo marcado `export-ignore` en `.gitattributes`. Nunca se hace push directo ahí.
- Hay dos README: `README.md` es el del equipo y `README.publico.md` es el que el script publica
  como `README.md`. El público solo describe la app: nada de equipo, proceso ni desarrollo.
- **Todo archivo privado nuevo** (interno del equipo, agéntico, con datos del equipo) se marca
  `export-ignore` en el mismo commit que lo crea.
- **Ningún secreto entra a ningún repo**, ni al privado. Van en `.env` (ignorado) o en los secretos
  del CI. En el repo solo va `.env.example` con los nombres. **Nunca leas `.env`.**

---

## La regla que gobierna todo

> Tener cuenta profesional no da acceso a nada. Solo hay acceso cuando coinciden: profesional
> autenticado, permiso válido, categoría dentro del alcance, y vigencia activa.

Si una decisión de implementación choca con esta regla, gana la regla.

Corolarios que no se negocian:

- No existe ninguna ruta que busque o liste pacientes. Ninguna.
- El filtrado se hace en el servidor, antes de construir el modelo de la vista. Ocultar algo en
  la plantilla no es control de acceso.
- Todo acceso, denegación, canje y revocación se escribe en la bitácora.
- Los documentos no se sirven por URL adivinable; pasan por un controlador que valida sesión y
  titularidad o permiso vigente.

---

## Stack, y por qué

| Pieza | Elección | Por qué no se cambia |
|---|---|---|
| Lenguaje | Java 21 | Parte de la combinación evaluada del curso |
| Framework | Spring Boot 3.x | Idem |
| Vistas | Thymeleaf, renderizado en servidor | Selenium prueba el navegador; un SPA añadiría build y despliegue propios |
| Datos | PostgreSQL 17 + Flyway | Migraciones versionadas |
| Seguridad | Spring Security, sesión con cookie | Sin JWT: no hay API pública |
| Pruebas | JUnit 5 + Selenium 4 | Combinación evaluada |
| Seguridad dinámica | OWASP ZAP baseline | Idem |
| CI | GitLab CI | Idem |
| Build | Maven | — |

**Prohibido:** React, Vue, Flutter, React Native, app nativa, JWT, Docker, Lombok.
Docker está excluido por decisión del equipo; el ambiente se levanta con Maven y un Postgres local.

---

## Convenciones

**Idioma.** Código, paquetes y clases en inglés. Rutas, textos de interfaz, nombres de tabla y
columnas en español. Es lo que ya está en la especificación y en el diseño.

**Identificadores de prueba.** Todo elemento con el que Selenium interactúa lleva
`data-testid="..."` en kebab-case. Nunca selectores por clase de estilo, texto o posición.
Ejemplos: `data-testid="campo-cedula"`, `data-testid="boton-canjear"`,
`data-testid="registro-3"`, `data-testid="alerta-fuera-de-alcance"`.

**Commits.** Uno por hito, en español, imperativo: `agrega canje de permiso y vista profesional`.
Siempre en una rama `pb-NN-nombre-corto`; a `main` solo se entra por pull request revisado por otra
persona del equipo. Nunca trabajes directo en `main`.

**Tareas varias.** Guías, README, scripts, `.gitattributes` y organización del repo no son PB: van
en una rama `varios-nombre-corto`, el PR no lleva "PB-NN" y no entran a `docs/BACKLOG.md`, al
registro del sprint ni a la velocidad. Los demás acuerdos del equipo: `docs/EQUIPO.md` §11.

**Nunca firmes un commit.** No agregues `Co-Authored-By`, ni "Generated with/by" de ninguna
herramienta (Claude, Codex, Copilot, Cursor, Gemini…), ni ninguna otra línea de atribución de
herramienta ni de otra persona, ni en commits ni en pull requests. `githooks/commit-msg` las quita y
`githooks/pre-push` rechaza commits de otro autor, pero no los uses como excusa: no las escribas, y
nunca uses `--no-verify` ni `push --force`. El autor de todo commit y todo push es el estudiante
configurado en `git config`.

**Mensajes de error.** Nombran el dato que falta. Nunca "campos obligatorios".

**Los textos de la interfaz salen de `docs/UI.md` tal cual.** No los reescribas ni los mejores.
Varios son parte del cumplimiento de un requisito y su redacción está decidida.

**Nada de datos reales.** Todo el contenido de prueba es sintético.

---

## Cómo trabajar en este repo (importante para no gastar contexto)

1. **Un hito por sesión.** Empieza con el procedimiento `abrir-sesion` y termina con `cerrar-hito`,
   que actualiza `PROGRESS.md`, `docs/BACKLOG.md` y el registro del sprint, y hace el commit. No
   arranques el siguiente hito en la misma sesión.
2. **No leas archivos completos para orientarte.** Usa `grep`/`rg` con el símbolo que buscas.
   `docs/ESPEC.md` es la fuente de verdad; no hace falta releer el PDF de diseño.
3. **Antes de escribir código, di en dos líneas qué vas a tocar.** Si son más de cinco archivos,
   párate y pregunta.
4. **Al cerrar un hito, ejecuta su comando de verificación** (está en `PLAN.md`). Si falla, arréglalo
   antes de dar el hito por hecho.
5. **No refactorices lo que ya pasó su verificación** salvo que el hito actual lo exija.
6. **No inventes requisitos.** Si algo no está en `docs/ESPEC.md`, anótalo como pendiente en
   `docs/DECISIONES.md` (procedimiento `registrar-decision`) y sigue con lo que sí está definido.

---

## Comandos

```
mvn spring-boot:run                      # levanta en :8080
mvn test                                 # unitarias y de servicios
mvn verify -Pe2e                         # suite Selenium (requiere app corriendo)
mvn flyway:migrate                       # migraciones
```

AXON es una web adaptable, no una app. Para verla en tamaño de teléfono: modo dispositivo de Chrome
(F12, `Ctrl+Shift+M`) o un celular en el mismo WiFi. El emulador de Android es opcional y solo para
probar la PWA en H10: Chrome dentro del emulador en `http://10.0.2.2:8080`.

---

## Trampa conocida

`getUserMedia` exige HTTPS salvo en localhost, y `10.0.2.2` **no** cuenta como localhost. La captura
de foto se hace con `<input type="file" accept="image/*" capture="environment">`, que abre la cámara
del sistema sin pedir HTTPS. No intentes usar la API de cámara del navegador.
