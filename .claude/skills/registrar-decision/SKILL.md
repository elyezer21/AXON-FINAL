---
name: registrar-decision
description: Anota una decisión en docs/DECISIONES.md (o una pregunta pendiente). Úsala cuando en la sesión se elija entre alternativas, se resuelva una P-NN, se interprete algo que ESPEC o UI no definen, o el usuario diga "anota esto" o "registra la decisión".
---

# Registrar decisión

1. Lee solo las cabeceras de `docs/DECISIONES.md` (`rg -n "^### DEC-|^\| P-" docs/DECISIONES.md`)
   para saber el siguiente número. Nunca reutilices uno.
2. Decide el tipo:
   - **Tomada** → `### DEC-NN · AAAA-MM-DD · Título corto`, con **Contexto**, **Decisión**,
     **Descartado** y, si aplica, **Consecuencia**. Máximo seis líneas.
   - **Pendiente** → fila `P-NN` en la tabla: pregunta, qué hito bloquea, quién decide.
   - **Resuelve una pendiente** → borra la fila P-NN y crea la DEC citando "resuelve P-NN".
   - **Revierte una decisión** → DEC nueva; en la vieja agrega `reemplazada por DEC-NN`. No borres.
3. Si la decisión modifica un requisito, una HU, un criterio o un CP ya entregado, agrega además un
   CR en `docs/CAMBIOS.md` y enlázalos.
4. No inventes la decisión. Si el usuario no la tomó, va como pendiente.
