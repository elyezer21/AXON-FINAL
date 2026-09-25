# Guía de herramientas por rol

Qué tiene que instalar cada quien, para qué, y cómo se usa en AXON. Sale de las secciones 1 y 4 del
documento del Sprint 1: la combinación evaluada es **Java + Selenium + OWASP ZAP + GitLab CI**,
con Spring Boot, PostgreSQL, JUnit y Maven.

- La instalación paso a paso de la base (Java, Maven, PostgreSQL, preparar la base) está en
  `INICIO.md`. Aquí se dice **quién** necesita qué y **cómo se usa**.
- El plan de trabajo del equipo (ceremonias, reparto, flujo de revisión) va en un documento aparte,
  todavía pendiente.

---

## 0. Mapa rápido

| Herramienta | Para qué | Quién | Desde |
|---|---|---|---|
| Java 21 (Temurin) | Lenguaje | Developers | Ya |
| Maven 3.9 | Compilar, dependencias, correr pruebas | Developers | H0 |
| Spring Boot 3, Thymeleaf, Spring Security, Flyway | La app. **No se instalan**: los baja Maven | Developers | H0 |
| PostgreSQL 16 + `psql` | Base de datos local | Developers | H0 |
| JUnit 5 | Pruebas de servicios | Developers; dueño Andrés | H1 |
| Selenium 4 | Pruebas de extremo a extremo | Andrés | H6 |
| Chrome y Firefox | Correr la app y Selenium en dos navegadores (RNF-03) | Todos | Ya |
| OWASP ZAP | Análisis dinámico de seguridad | Hernán | Exploración manual desde H4; pipeline en H10 |
| GitLab CI | Pipeline evaluado | Hernán | H6 |
| GitHub | Código, pull requests, tablero Scrum | Todos | Ya |
| Claude Code | Agente de desarrollo, con las skills del repo | Developers | Ya |
| IntelliJ IDEA Community | IDE | Developers | H0 |
| DBeaver | Ver y consultar la base | Justine; opcional el resto | H0 |
| gitleaks | Detectar secretos antes de publicar | Hernán | Ya |
| Bitwarden | Compartir claves entre el equipo | Todos | Cuando haya la primera clave |
| Android Studio (emulador) | Ver la app en un teléfono (RNF-04) | María, Hernán | H2 en adelante |
| GitHub CLI (`gh`) | Abrir PR desde la terminal | Opcional | — |

---

## 1. Lo que instalan todos los developers

María, Justine, Andrés y Hernán. En PowerShell (macOS y Linux: ver `INICIO.md`):

```powershell
winget install EclipseAdoptium.Temurin.21.JDK
winget install Apache.Maven
winget install PostgreSQL.PostgreSQL.16
winget install Git.Git
winget install OpenJS.NodeJS.LTS
winget install JetBrains.IntelliJIDEA.Community
winget install Google.Chrome
winget install Mozilla.Firefox
npm install -g @anthropic-ai/claude-code
```

Si `winget` no encuentra un paquete: `winget search <nombre>` y usa el ID que aparezca. Cierra y
abre la terminal al terminar. Comprueba con `java -version`, `mvn -version`, `psql --version`,
`git --version` y `claude --version`.

**Claude Code** necesita que cada developer tenga su propia cuenta de Claude. Las skills, agentes y
permisos del proyecto vienen en `.claude/` al clonar; no hay que configurar nada.

### Configurar git, una sola vez por máquina

```bash
git config --global user.name "Nombre Apellido"
git config --global user.email "el-correo-de-tu-cuenta-de-github@ejemplo.com"
git clone https://github.com/hernansolano/axon-team.git
cd axon-team
git config core.hooksPath githooks
```

- **El correo tiene que ser uno verificado en tu cuenta de GitHub**, o tus commits no aparecen
  como tuyos.
- `core.hooksPath` activa dos hooks: `commit-msg` quita cualquier línea de atribución y `pre-push`
  rechaza commits con otro autor. Es por clon: cada quien lo corre en el suyo.
- Luego prepara la base con `INICIO.md` §2 y copia `.env.example` a `.env` con tus valores.

### Tiphany (Product Owner)

No necesita el entorno de desarrollo. Le basta una cuenta de GitHub con acceso a `axon-team` y el
navegador. Si quiere editar los `.md` con Claude, el entorno de arriba sin Maven ni PostgreSQL.

---

## 2. Por rol

### Tiphany Díaz · Product Owner

**Herramientas:** GitHub web (Issues y Projects), Microsoft Forms o Google Forms.

- **Backlog vivo:** cada PB de `docs/BACKLOG.md` es un issue en `axon-team`, con etiquetas
  `PB-NN`, `HU-NN` y `sprint-N`. El criterio de "hecho" es el de `docs/CRITERIOS.md`, no el diseño.
- **Criterios y cambios:** todo PR que toque `CRITERIOS.md` o `CAMBIOS.md` necesita su aprobación.
  Un cambio de requisito siempre deja un CR.
- **Decisiones que le tocan:** P-05, P-06, P-07 y P-13 de `docs/DECISIONES.md`.
- **Encuesta del Anexo A:** Forms, mínimo 25 respuestas. Los resultados que confirmen o refuten un
  requisito van como CR.
- **Validación funcional:** antes de cada Review recorre en la app el "Recorrido de aceptación" de
  `PLAN.md`, paso por paso.

### María Ferrer · Scrum Master y UI del paciente

**Como Scrum Master:**
- **Tablero:** GitHub Projects en `axon-team`, con las columnas Backlog, Sprint, En curso,
  En revisión y Hecho. Un issue pasa a *En revisión* cuando tiene PR, y a *Hecho* cuando su PR está
  en `main` y sus CP pasan.
- **Planning Poker:** planningpokeronline.com o cartas físicas. **Captura de pantalla** del
  resultado como evidencia: es la acción 2 de la retro.
- **Registro del sprint:** `docs/sprints/SPRINT-N.md`. Al cierre corre `/cerrar-sprint` en Claude
  Code, que arma las tablas del documento de entrega.

**Como developer:**
- Plantillas Thymeleaf en `src/main/resources/templates/`, con las variables CSS y los textos
  **exactos** de `docs/UI.md`.
- Todo lo que Selenium toca lleva `data-testid="..."` en kebab-case. Coordínalo con Andrés.
- **Vista móvil:** en Chrome, F12 y luego `Ctrl+Shift+M`. Después, en el emulador (ver Hernán).

### Justine Hernández · Backend, modelo de datos, permisos

**Herramientas:** PostgreSQL, `psql`, DBeaver (`winget install dbeaver.dbeaver`), Flyway vía
Maven, JUnit 5.

- **Migraciones:** en `src/main/resources/db/migration/V<n>__descripcion.sql`. **Una migración ya
  aplicada nunca se edita**; se crea la siguiente. `mvn flyway:info` muestra el estado.
- **Datos sensibles:** el filtrado por alcance y vigencia va en el servicio o la consulta, nunca en
  la plantilla. Antes de abrir un PR, el agente `guardian-acceso` lo revisa.
- **Pruebas de servicios:** JUnit 5 con `@SpringBootTest` o `@DataJpaTest`. CP-02, CP-07 y CP-16
  son de este tipo. CP-16 corre con `mvn test -Dtest=CodigoGeneratorTest`.
- **DBeaver:** conexión a `localhost:5432`, base `axon`, usuario `axon`. Úsalo para mirar la base,
  no para cambiarla a mano: los datos de arranque salen de las migraciones.

### Andrés Mendoza · Calidad

**Herramientas:** Selenium 4 y JUnit 5 (dependencias Maven), Chrome y Firefox.

- **No descargues ChromeDriver ni GeckoDriver.** Selenium 4 trae Selenium Manager, que baja el
  driver correcto la primera vez.
- **Estructura:** las pruebas de extremo a extremo van en un perfil Maven `e2e`, que se corre con
  `mvn verify -Pe2e` con la app levantada. Usa Page Objects, uno por pantalla, y **solo**
  selectores `data-testid`. Nunca por clase, texto o posición.
- **Dos navegadores (RNF-03):** el navegador sale de una propiedad del sistema, por ejemplo
  `-Dnavegador=firefox`, y la suite corre en los dos.
- **Cámara:** Selenium no acciona la cámara. Las pruebas cargan un archivo con `sendKeys` sobre el
  `<input type="file">`. Es una limitación declarada en el docx.
- **Datos sintéticos (PB-13):** imágenes y PDF de ejemplo generados por el equipo, con una marca
  visible de "SINTÉTICO". Nunca documentos reales.
- **Evidencia:** los reportes salen en `target/failsafe-reports`. Configura una captura de
  pantalla automática cuando una prueba falla.
- **CP-09** se verifica sobre el HTML crudo (`driver.getPageSource()` o una petición HTTP), no
  sobre lo que se ve.

### Hernán Solano · Seguridad, control de acceso, vista profesional, DevOps

**Herramientas:** OWASP ZAP, gitleaks, GitHub, GitLab, Android Studio y, opcionalmente, `gh`.

```powershell
winget install ZAP.ZAP
winget install Gitleaks.Gitleaks
winget install GitHub.cli
winget install Google.AndroidStudio
```

- **GitHub (`axon-team`):** en *Settings → Collaborators* se invita a los cuatro. Protección de
  `main` (P-12):
  - GitHub Free no la da en repos privados;
  - con el **GitHub Student Developer Pack** la cuenta pasa a Pro y se activa en
    *Settings → Branches*;
  - reglas: exigir PR, al menos una aprobación y el pipeline en verde.
- **Merge de PRs:** usar *Create a merge commit*. El *squash* de GitHub agrega líneas
  `Co-authored-by` cuando hay varios autores.
- **GitLab CI (P-11):**
  - se crea el proyecto en GitLab.com, privado;
  - una GitHub Action empuja `main` y las ramas a GitLab con un token guardado como *secret*;
  - allí corre `.gitlab-ci.yml` con las etapas `build`, `test`, `deploy-test`, `e2e` y `security`;
  - GitLab.com pide validar la cuenta (teléfono o tarjeta) para usar sus runners compartidos. La
    alternativa es registrar un runner propio.
- **OWASP ZAP:**
  - **Manual (desde H4):** ZAP de escritorio como proxy, recorriendo los cinco puntos de la
    sección 3.5.2 del docx (rutas sin sesión, cartilla ajena por id, código vencido o revocado,
    documento por dirección predecible, categoría fuera de alcance).
  - **Pipeline (H10):** `zap-baseline.py` contra el ambiente levantado, con el reporte HTML como
    artefacto.
- **Secretos:** los del pipeline van en *CI/CD Variables* de GitLab (enmascarados) y en *Secrets* de
  GitHub. Entre el equipo, Bitwarden (`winget install Bitwarden.Bitwarden`).
- **Publicar el repo público:** `bash scripts/publicar.sh "versión Sprint N"` en simulación, y con
  `--enviar` para publicar. Exige gitleaks.
- **Emulador:** Chrome dentro del emulador, en `http://10.0.2.2:8080` (`INICIO.md` §6).
- **Revisión de acceso:** el agente `guardian-acceso` revisa todo PR que toque permisos, canje,
  documentos o bitácora, sea de quien sea.

---

## 3. Cómo se hace cada cosa

| Quiero… | Cómo |
|---|---|
| Empezar a trabajar | `git switch main && git pull`, luego `git switch -c pb-NN-nombre-corto`, luego `claude` y `/abrir-sesion` |
| Terminar un hito o PB | `/cerrar-hito`: verifica, revisa criterios y acceso, actualiza registros, hace el commit |
| Mandar a revisión | `/abrir-pr`. Otra persona revisa; el autor no aprueba su propio PR |
| Anotar una decisión | `/registrar-decision` |
| Cambiar un requisito, criterio o CP | Un CR en `docs/CAMBIOS.md` y la aprobación de Tiphany |
| Usar una clave nueva | El nombre va a `.env.example`, el valor a Bitwarden y a las variables del CI. Nunca al repo |
| Crear un archivo que no debe ser público | Marcarlo `export-ignore` en `.gitattributes`, en el mismo commit |
| Cerrar el sprint | `/cerrar-sprint` (María), y después `publicar.sh` (Hernán) |
| Ver la app en el celular | `INICIO.md` §6 |

---

## 4. Evidencias que pide la rúbrica, y de dónde salen

| Criterio (25 pts c/u) | Herramienta | Qué capturar cada sprint |
|---|---|---|
| Calidad del software | Selenium, JUnit | Reporte de la suite y la lista de CP automatizados que pasan |
| Seguridad del desarrollo | OWASP ZAP, `guardian-acceso` | Reporte baseline, notas de la exploración manual y hallazgos altos abiertos |
| Agilidad y DevOps | GitLab CI, GitHub Projects | Pipeline en verde, tablero, Planning Poker, velocidad |
| Gestión del proyecto | `BACKLOG.md`, `CAMBIOS.md`, `DECISIONES.md` | Backlog con estados, CR del sprint, riesgos actualizados |

---

## 5. Lo que no se usa

React, Vue, Flutter, React Native, app nativa, JWT, Lombok y Docker en el ambiente de desarrollo
(ver `CLAUDE.md`). No se descargan drivers de navegador a mano. No se usa `getUserMedia` para la
cámara.
