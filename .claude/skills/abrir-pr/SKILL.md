---
name: abrir-pr
description: Prepara y abre un pull request de una rama pb-NN hacia main en axon-team. Úsala cuando el usuario diga "abre el PR", "sube esto", "push" o "quiero que lo revisen".
---

# Abrir PR

1. Comprueba que no estás en `main`. Si lo estás, para: a `main` solo se entra por PR.
2. Si `/cerrar-hito` no corrió en esta rama, corre sus pasos 1 a 4 (verificación, criterios,
   guardián de acceso, secretos).
3. `git fetch origin && git rebase origin/main`. Si hay conflictos, resuélvelos con el usuario.
4. `git push -u origin <rama>`. El hook `pre-push` rechaza commits con otro autor o con líneas de
   atribución: si falla, explica qué commit y cómo corregirlo, no lo esquives con `--no-verify`.
5. Redacta el PR, en español, **sin ninguna línea de atribución de herramientas**:
   - **Título:** `PB-NN · <qué hace, en imperativo>`.
   - **Cuerpo:** qué cambia (tres a cinco viñetas) · HU y CP que cubre · cómo se verificó (salida
     resumida) · resultado del guardián de acceso · decisiones o CR que genera · qué queda pendiente.
6. Si `gh` está instalado: `gh pr create --base main --title ... --body ...`. Si no, muestra el
   título y el cuerpo y el enlace `https://github.com/hernansolano/axon-team/compare/main...<rama>`.
7. Recuerda al usuario que el PR necesita la revisión de otra persona del equipo antes del merge.
