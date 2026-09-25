---
name: abrir-sesion
description: Arranque de una sesión de trabajo en AXON. Úsala al empezar cualquier sesión, o cuando el usuario diga "iniciemos", "nueva sesión", "¿dónde quedamos?" o "vamos con el hito/PB X".
---

# Abrir sesión

Objetivo: orientarse gastando el mínimo de contexto y no tocar nada hasta que el usuario apruebe.

1. Lee `PROGRESS.md` (sección "Estado") y, de `PLAN.md`, **solo** la sección del hito que toca.
   No abras capturas, ESPEC ni UI todavía.
2. Corre `git status --short`, `git branch --show-current` y `git log --oneline -5`.
3. Pregunta, si el usuario no lo dijo:
   - quién es (para el registro del sprint) y en qué **PB** trabaja (ver `docs/BACKLOG.md`);
   - si ya tiene rama. Si está en `main`, propón crear `pb-NN-nombre-corto` desde `main`
     actualizada (`git pull` primero). Nunca se trabaja directo en `main`.
4. Revisa en `docs/DECISIONES.md` si alguna pendiente (P-NN) bloquea ese hito. Si sí, dilo antes
   de proponer nada.
5. Responde en este formato, corto:
   - **Toca:** PB-NN / HN, rama.
   - **Voy a leer:** los archivos y capturas que ese hito lista en `PLAN.md`, nada más.
   - **Voy a tocar:** lista de archivos. Si son más de cinco, dilo y pide visto bueno.
   - **Bloqueos:** P-NN pendientes, herramientas que falten (`mvn -v`, `psql --version`).
6. Espera el visto bueno. No escribas código en esta skill.
