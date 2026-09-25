---
name: cerrar-hito
description: Cierre de un hito o PB de AXON. Úsala cuando el usuario diga "cerremos", "terminamos el hito", "ya quedó" o antes de dar por hecho un hito o PB.
---

# Cerrar hito

Un hito no está hecho porque la pantalla se vea bien. Está hecho cuando su verificación pasa.

1. **Verificación.** Ejecuta el bloque "Verificación" del hito en `PLAN.md`, tal cual. Si algo
   falla, arréglalo y vuelve a correr. No sigas con la verificación en rojo.
2. **Criterios.** Lanza el agente `verificador-criterios` con el hito y sus HU. Si reporta algún
   criterio en `FALLA`, arréglalo. Si reporta `NO VERIFICABLE`, anótalo en el paso 5.
3. **Acceso.** Si el cambio toca controladores, servicios, seguridad, plantillas con datos del
   paciente, documentos, permisos o bitácora, lanza el agente `guardian-acceso` sobre
   `git diff main...HEAD`. Todo hallazgo `BLOQUEA` se corrige antes de seguir.
4. **Secretos.** `git diff main...HEAD` no debe traer claves, tokens ni `.env`. Si aparece un
   archivo privado nuevo, márcalo `export-ignore` en `.gitattributes`.
5. **Registros** (solo lo que cambió, sin reescribir lo demás):
   - `PROGRESS.md`: fila del hito, "Dónde quedó todo" en tres a cinco líneas, deuda técnica nueva.
   - `docs/BACKLOG.md`: estado del PB (`en revisión` si falta el PR, `hecho` si ya está en `main`).
   - `docs/sprints/SPRINT-N.md`: **agrega una línea al final** de "Registro de sesiones".
   - Decisiones tomadas en la sesión → `/registrar-decision`. Cambios a requisitos → `docs/CAMBIOS.md`.
6. **Commit.** Uno por hito, en español, en imperativo, sin ninguna línea de atribución
   (`Co-Authored-By`, "Generated with", `Claude-Session`). El autor es quien está en `git config`.
   Muéstrale el mensaje al usuario antes de commitear.
7. Pregunta si abre el PR ahora (`/abrir-pr`). No arranques el siguiente hito.
