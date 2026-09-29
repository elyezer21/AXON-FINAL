@AGENTS.md

<!-- Las reglas del proyecto viven en AGENTS.md, que leen todas las herramientas de IA.
     Aquí va solo lo específico de Claude Code. No dupliques reglas en este archivo. -->

## Solo para Claude Code

- Los procedimientos de la tabla "Procedimientos del proyecto" se invocan como skills
  (`/abrir-sesion`, `/cerrar-hito`, `/abrir-pr`, `/registrar-decision`, `/cerrar-sprint`), y
  `guardian-acceso` y `verificador-criterios` como agentes.
- `.claude/settings.json` ya quita la atribución de commits y PR, y bloquea leer `.env`,
  `--force` y `--no-verify`.
- Las preferencias personales de cada persona van en su `CLAUDE.local.md`, que no se sube.
