# Guía de herramientas por rol

Qué tiene que instalar cada quien, para qué, y cómo se usa en AXON. Sale de las secciones 1 y 4 del
documento del Sprint 1: la combinación evaluada es **Java + Selenium + OWASP ZAP + GitLab CI**,
con Spring Boot, PostgreSQL, JUnit y Maven.

- La instalación paso a paso de la base (Java, Maven, PostgreSQL, preparar la base) está en
  `INICIO.md`. Aquí se dice **quién** necesita qué y **cómo se usa**.
- El plan de trabajo del equipo (quién hace qué, orden, ceremonias, revisión, seguridad) está en
  `docs/EQUIPO.md`.

---

## 0. Mapa rápido

| Herramienta | Para qué | Quién | Desde |
|---|---|---|---|
| Java 21 (Temurin) | Lenguaje | Developers | Ya |
| Maven 3.9 | Compilar, dependencias, correr pruebas | Developers | H0 |
| Spring Boot 3, Thymeleaf, Spring Security, Flyway | La app. **No se instalan**: los baja Maven | Developers | H0 |
| PostgreSQL 17 + `psql` | Base de datos local | Developers | H0 |
| JUnit 5 | Pruebas de servicios | Developers; dueño Hernán | H1 |
| Selenium 4 | Pruebas de extremo a extremo | Hernán | H6 |
| Chrome y Firefox | Correr la app y Selenium en dos navegadores (RNF-03) | Todos | Ya |
| OWASP ZAP | Análisis dinámico de seguridad | Andrés | Exploración manual desde H4; pipeline en H10 |
| GitLab CI | Pipeline evaluado | Andrés | H6 |
| GitHub | Código, pull requests, tablero Scrum | Todos | Ya |
| Claude Code | Agente de desarrollo, con las skills del repo | Developers | Ya |
| IntelliJ IDEA Community | IDE | Developers | H0 |
| DBeaver | Ver y consultar la base | Justine; opcional el resto | H0 |
| gitleaks | Detectar secretos antes de publicar | Andrés y Hernán | Ya |
| Bitwarden | Compartir claves entre el equipo | Todos | Cuando haya la primera clave |
| Modo dispositivo de Chrome (F12, `Ctrl+Shift+M`) | Probar la web en tamaño de teléfono (RNF-04) | Todos | H1 en adelante |
| Android Studio (emulador) | **Opcional.** Un Chrome de celular dentro de la PC, solo para probar la PWA en H10 | Andrés | H10 |
| GitHub CLI (`gh`) | Abrir PR desde la terminal | Opcional | — |

---

## 1. Lo que instalan todos los developers

Justine, Andrés y Hernán. Java 21, Maven, PostgreSQL 17, Git y `gh` se instalan siguiendo
`INICIO.md` §1 paso por paso: **Maven no está en winget**, PostgreSQL necesita `--interactive` y hay
que ajustar `JAVA_HOME` y el PATH, así que no basta con una lista de `winget install`. El resto, en
PowerShell:

```powershell
winget install JetBrains.IntelliJIDEA.Community
winget install Google.Chrome
winget install Mozilla.Firefox
```

Si `winget` no encuentra un paquete: `winget search <nombre>` y usa el ID que aparezca. Cierra y
abre la terminal al terminar. La comprobación completa está en `INICIO.md` §1.6.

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

### Tiphany y María (Scrum Master y Product Owner)

No necesitan el entorno de desarrollo. Les basta una cuenta de GitHub con acceso a `axon-team` y el
navegador. Si quieren editar los `.md` con Claude, el entorno de arriba sin Maven ni PostgreSQL.

---

## 2. Por rol

### Tiphany Díaz · Scrum Master

- **Tablero:** GitHub Projects en `axon-team`, con las columnas Backlog, Sprint, En curso,
  En revisión y Hecho. Un issue pasa a *En revisión* cuando tiene PR, y a *Hecho* cuando su PR está
  en `main` y sus CP pasan.
- **Planning Poker:** planningpokeronline.com o cartas físicas. **Captura de pantalla** del
  resultado como evidencia: es la acción 2 de la retro.
- **Registro del sprint:** `docs/sprints/SPRINT-N.md`. Al cierre corre `/cerrar-sprint` en Claude
  Code, que arma las tablas del documento de entrega.

### María Ferrer · Product Owner

**Herramientas:** GitHub web (Issues y Projects), Microsoft Forms o Google Forms.

- **Backlog vivo:** cada PB de `docs/BACKLOG.md` es un issue en `axon-team`, con etiquetas
  `PB-NN`, `HU-NN` y `sprint-N`. El criterio de "hecho" es el de `docs/CRITERIOS.md`, no el diseño.
- **Criterios y cambios:** todo PR que toque `CRITERIOS.md` o `CAMBIOS.md` necesita su aprobación.
  Un cambio de requisito siempre deja un CR.
- **Decisiones que le tocan:** P-05, P-06, P-07, P-08, P-09 y P-13 de `docs/DECISIONES.md`.
- **Encuesta del Anexo A:** Forms, mínimo 25 respuestas. Los resultados que confirmen o refuten un
  requisito van como CR.
- **Validación funcional:** antes de cada Review recorre en la app el "Recorrido de aceptación" de
  `PLAN.md`, paso por paso.

### Justine Hernández · Backend, modelo de datos, permisos y calidad

**Herramientas:** PostgreSQL, `psql`, DBeaver (`winget install DBeaver.DBeaver.Community`), Flyway vía
Maven, JUnit 5.

- **Migraciones:** en `src/main/resources/db/migration/V<n>__descripcion.sql`. **Una migración ya
  aplicada nunca se edita**; se crea la siguiente. `mvn flyway:info` muestra el estado.
- **Datos sensibles:** el filtrado por alcance y vigencia va en el servicio o la consulta, nunca en
  la plantilla. Antes de abrir un PR, el agente `guardian-acceso` lo revisa.
- **Pruebas de servicios:** JUnit 5 con `@SpringBootTest` o `@DataJpaTest`. CP-02, CP-07 y CP-16
  son de este tipo. CP-16 corre con `mvn test -Dtest=CodigoGeneratorTest`.
- **DBeaver:** conexión a `localhost:5432`, base `axon`, usuario `axon`. Úsalo para mirar la base,
  no para cambiarla a mano: los datos de arranque salen de las migraciones.
- **Plantillas e interfaz (desde el Sprint 5):** Thymeleaf en `src/main/resources/templates/`, con
  las variables CSS y los textos **exactos** de `docs/UI.md`. Todo lo que Selenium toca lleva
  `data-testid="..."` en kebab-case; coordínalo con Hernán.
- **Vista móvil (RNF-04):** AXON es una web adaptable, no una app. Se prueba en Chrome con F12 y
  luego `Ctrl+Shift+M` (modo dispositivo), y de vez en cuando desde un celular real en el mismo WiFi.

### Andrés Mendoza · Seguridad, control de acceso y DevOps

**Herramientas:** OWASP ZAP, gitleaks, GitLab y Bitwarden.

```powershell
winget install ZAP.ZAP
winget install Gitleaks.Gitleaks
winget install Bitwarden.Bitwarden
```

- **GitLab CI (DEC-36):**
  - se crea el proyecto en GitLab.com, **privado** y vacío, y en *Settings → CI/CD → General pipelines* se
    desmarca *Public pipelines*: el espejo lleva todo el repo privado y los artefactos traen el log de la app
    y capturas (guardián, H6);
  - en GitLab, *Settings → Access tokens*: un token de proyecto con rol Developer, alcance
    `write_repository` y fecha de vencimiento;
  - en GitHub (`axon-team`), *Settings → Secrets and variables → Actions*: el secreto `GITLAB_TOKEN` con
    ese token y la variable `GITLAB_PROYECTO` con la ruta del proyecto (`grupo-axon/axon`);
  - desde ahí, `.github/workflows/espejo-gitlab.yml` empuja cada rama a GitLab, y allí corre
    `.gitlab-ci.yml` con las etapas `build`, `test`, `deploy-test`, `e2e` y `security` (OWASP ZAP baseline, DEC-43);
  - GitLab.com pide validar la cuenta (teléfono o tarjeta) para usar sus runners compartidos. La
    alternativa es registrar un runner propio.
- **OWASP ZAP:**
  - **Manual (desde H4):** ZAP de escritorio como proxy, recorriendo los cinco puntos de la
    sección 3.5.2 del docx (rutas sin sesión, cartilla ajena por id, código vencido o revocado,
    documento por dirección predecible, categoría fuera de alcance).
  - **Pipeline (H10, DEC-43):** job `zap-baseline` de la etapa `security`, con `zap-baseline.py` contra el jar levantado y el reporte HTML y JSON como
    artefacto.
- **Secretos:** los del pipeline van en *CI/CD Variables* de GitLab (enmascarados) y en *Secrets* de
  GitHub. Entre el equipo, Bitwarden (`winget install Bitwarden.Bitwarden`).
- **PWA en H10 (opcional):** para comprobar que la web se puede agregar a la pantalla de inicio, un
  celular real en el mismo WiFi o, si no hay, el emulador de Android Studio
  (`winget install Google.AndroidStudio`, varios GB) con Chrome en `http://10.0.2.2:8080`.
  Sigue siendo la misma web, no una app nativa.
- **Revisión de acceso:** el agente `guardian-acceso` revisa todo PR que toque permisos, canje,
  documentos o bitácora, sea de quien sea.

### Hernán Solano · QA y dueño del repo

**Herramientas:** Selenium 4 y JUnit 5 (dependencias Maven), Chrome y Firefox, GitHub y `gh`.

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
- **GitHub (`axon-team`):** en *Settings → Collaborators* se invita a los cuatro. Protección de
  `main` (P-12):
  - GitHub Free no la da en repos privados;
  - con el **GitHub Student Developer Pack** la cuenta pasa a Pro y se activa en
    *Settings → Branches*;
  - reglas: exigir PR, al menos una aprobación y el pipeline en verde.
- **Merge de PRs:** usar *Create a merge commit*. El *squash* de GitHub agrega líneas
  `Co-authored-by` cuando hay varios autores.
- **Publicar el repo público:** `bash scripts/publicar.sh "versión Sprint N"` en simulación, y con
  `--enviar` para publicar. Exige gitleaks.

---

## 3. Cómo se hace cada cosa

| Quiero… | Cómo |
|---|---|
| Empezar a trabajar | `git switch main && git pull`, luego `git switch -c pb-NN-nombre-corto`, luego `claude` y `/abrir-sesion` |
| Terminar un hito o PB | `/cerrar-hito`: verifica, revisa criterios y acceso, actualiza registros, hace el commit |
| Mandar a revisión | `/abrir-pr`. Otra persona revisa; el autor no aprueba su propio PR |
| Anotar una decisión | `/registrar-decision` |
| Cambiar un requisito, criterio o CP | Un CR en `docs/CAMBIOS.md` y la aprobación de María |
| Usar una clave nueva | El nombre va a `.env.example`, el valor a Bitwarden y a las variables del CI. Nunca al repo |
| Crear un archivo que no debe ser público | Marcarlo `export-ignore` en `.gitattributes`, en el mismo commit |
| Cerrar el sprint | `/cerrar-sprint` (Tiphany), y después `publicar.sh` (Hernán) |
| Probar la web en tamaño de teléfono | Chrome, F12 y `Ctrl+Shift+M`; o un celular en el mismo WiFi (`INICIO.md` §6) |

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
(ver `AGENTS.md`). No se descargan drivers de navegador a mano. No se usa `getUserMedia` para la
cámara.
