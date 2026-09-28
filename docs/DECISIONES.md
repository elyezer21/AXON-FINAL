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
| P-06 | Los códigos de ejemplo del diseño (`R4T-88B`) usan el `8`, que el alfabeto excluye | H3 | PO |
| P-07 | Textos que `docs/UI.md` no define y el prototipo tuvo que redactar: error de login («La cédula o la clave no coinciden. Revisa los dos datos.»), formato de cédula e idoneidad, código vacío o incompleto, código ya canjeado por otro profesional, sesión expirada, pantallas 403/404, cartilla vacía | H1–H4 | PO + María |
| P-08 | Etiqueta «con documento»: la captura 02 usa fondo papel oscuro con borde sólido; UI.md §1 dice fondo `--tinta`. ¿Cuál gana? | H2 | María |
| P-09 | En Actividad, marca para `CONSULTA_DENEGADA`: UI.md solo define ○ ■ ◆. El prototipo usó ■ en `--alerta` | H5 | María |
| P-10 | ¿Intentar un código vencido, revocado o de otro profesional se anota en la bitácora de la paciente como `CONSULTA_DENEGADA`? El prototipo lo hacía | H4 | Hernán + PO |
| P-11 | CI: el código vive en GitHub y la rúbrica evalúa GitLab CI. Propuesta: espejo GitHub → GitLab con una GitHub Action y `.gitlab-ci.yml` corriendo en GitLab. Además, los runners de GitLab.com ejecutan en imágenes Docker: ¿choca con "Docker excluido"? (la exclusión era del ambiente de desarrollo) | H6 | Hernán |
| P-12 | Proteger `main` en `axon-team`: GitHub Free no protege ramas de repos privados. Opción: GitHub Pro gratis con el Student Developer Pack de la cuenta dueña | Trabajo en paralelo | Hernán |
| P-14 | RS-01 exige registrar los intentos fallidos de login, pero `bitacora` es por paciente y `tipo_evento` (ESPEC §2) no tiene un evento para eso. ¿Tabla propia, evento nuevo o log del servidor? ¿Se le muestra a la paciente? | H1 | Justine + Hernán |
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
