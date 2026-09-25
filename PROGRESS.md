# Progreso

El agente actualiza este archivo al cerrar cada hito. Es lo primero que se lee en una sesión nueva,
después de `CLAUDE.md`. Manténlo corto: si crece más de dos páginas, resume los hitos viejos en una
línea cada uno. Las decisiones van en `docs/DECISIONES.md`, no aquí.

---

## Estado

**Sprint actual:** 2 (`docs/sprints/SPRINT-2.md`). **Hito actual:** H0, sin empezar.

| Hito | Estado | Commit |
|---|---|---|
| Organización del repo y flujo de trabajo | hecho | ver `git log` |
| H0 Esqueleto | pendiente: faltan Maven y PostgreSQL en la máquina de Hernán | |
| H1 Identidad | pendiente | |
| H2 Cartilla | pendiente | |
| H3 Permisos | pendiente | |
| H4 Canje y consulta | pendiente | |
| H5 Bitácora | pendiente | |
| H6 Pruebas y pipeline | pendiente | |
| H7 Agregar un registro | pendiente | |
| H8 Corregir y eliminar | pendiente | |
| H9 Emergencia | pendiente | |
| H10 Seguridad y PWA | pendiente | |

---

## Dónde quedó todo

Todavía no hay código de la app. El 2026-09-24 se organizó el repo:
- Hay dos repos: `axon-team`, privado y `origin`; y `axon`, público, que se genera con
  `scripts/publicar.sh`.
- Hooks que dejan solo al autor: `commit-msg` y `pre-push`.
- Registros de backlog, decisiones, cambios y sprints.
- Skills `/abrir-sesion`, `/cerrar-hito`, `/abrir-pr`, `/registrar-decision` y `/cerrar-sprint`.
- Agentes `guardian-acceso` y `verificador-criterios`.
- Guía de herramientas por rol.

Además, se borró el prototipo HTML (DEC-04) y los CP se renumeraron según el docx (DEC-03, CR-13).

**Lo próximo:** H0, hecho por una sola persona antes de trabajar en paralelo. Antes de H1 hay que
resolver P-05. Antes de planificar el sprint, P-13.

---

## Deuda técnica

- Handoff de Claude Design (`AXON v2.dc.html`) sin importar: el conector no estaba disponible.
- Proteger `main` en `axon-team` (P-12) y el camino de GitHub a GitLab CI (P-11).
