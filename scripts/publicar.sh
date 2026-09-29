#!/usr/bin/env bash
# Publica una foto de `main` en el repo público, sin lo marcado export-ignore
# en .gitattributes. No copia historial: el público recibe un commit por versión.
#
#   bash scripts/publicar.sh "versión Sprint 2"            # solo muestra qué se publicaría
#   bash scripts/publicar.sh "versión Sprint 2" --enviar   # publica
#
# Exige gitleaks instalado para --enviar. Ver docs/HERRAMIENTAS.md.
set -euo pipefail

PUBLICO="${AXON_PUBLICO:-https://github.com/hernansolano/axon.git}"
MENSAJE="${1:?Uso: bash scripts/publicar.sh \"versión Sprint N\" [--enviar]}"
ENVIAR="${2:-}"

RAIZ="$(git rev-parse --show-toplevel)"
NOMBRE="$(git -C "$RAIZ" config user.name)"
CORREO="$(git -C "$RAIZ" config user.email)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if ! git -C "$RAIZ" diff --quiet main -- || [ -n "$(git -C "$RAIZ" status --porcelain)" ]; then
  echo "Aviso: hay cambios sin commitear. Se publica lo que está commiteado en main."
fi

# 1. Clona el público (o empieza uno vacío si todavía no tiene commits).
if ! git clone -q --depth 1 "$PUBLICO" "$TMP/pub" 2>/dev/null || [ -z "$(git -C "$TMP/pub" rev-parse --verify -q HEAD 2>/dev/null)" ]; then
  rm -rf "$TMP/pub"; git init -q -b main "$TMP/pub"
  git -C "$TMP/pub" remote add origin "$PUBLICO"
fi

# 2. Reemplaza su contenido por la foto filtrada de main.
git -C "$TMP/pub" rm -rq --ignore-unmatch . >/dev/null
git -C "$RAIZ" archive --format=tar main | tar -x -C "$TMP/pub"

# El README del equipo nunca sale: el público lleva README.publico.md como README.md.
if ! git -C "$RAIZ" show main:README.publico.md > "$TMP/pub/README.md" 2>/dev/null; then
  echo "ERROR: falta README.publico.md en main. No se publica el README del equipo."
  exit 1
fi

# 3. Comprobaciones que no dependen de que .gitattributes esté bien.
PROHIBIDOS='(^|/)(docs|\.claude|CLAUDE\.md|CLAUDE\.local\.md|AGENTS\.md|PROGRESS\.md|PLAN\.md|INICIO\.md|githooks|scripts|entregas|sprints|\.env)(/|$)'
if (cd "$TMP/pub" && find . -path ./.git -prune -o -print | grep -E "$PROHIBIDOS"); then
  echo "ERROR: la foto trae archivos privados (arriba). Revisa export-ignore en .gitattributes."
  exit 1
fi
if grep -r -i -l -E '^(co-authored-by:|claude-session:|.*generated (with|by) \[?(github )?(claude|codex|copilot|cursor|gemini|chatgpt|openai))' "$TMP/pub" --exclude-dir=.git; then
  echo "ERROR: hay texto de atribución en los archivos de arriba."
  exit 1
fi

if command -v gitleaks >/dev/null 2>&1; then
  gitleaks detect --no-git --redact --source "$TMP/pub" || { echo "ERROR: gitleaks encontró posibles secretos."; exit 1; }
elif [ "$ENVIAR" = "--enviar" ]; then
  echo "ERROR: gitleaks no está instalado. No se publica sin revisar secretos."
  exit 1
else
  echo "Aviso: gitleaks no está instalado; la publicación real lo va a exigir."
fi

# 4. Muestra el resultado y, si se pidió, publica.
git -C "$TMP/pub" add -A
echo; echo "== Archivos que quedarían en el repo público =="
(cd "$TMP/pub" && git ls-files)
echo; echo "== Cambios respecto de la versión pública anterior =="
git -C "$TMP/pub" status --short

if [ "$ENVIAR" != "--enviar" ]; then
  echo; echo "Simulación. Para publicar: bash scripts/publicar.sh \"$MENSAJE\" --enviar"
  exit 0
fi

if git -C "$TMP/pub" diff --cached --quiet; then
  echo "No hay cambios que publicar."; exit 0
fi
git -C "$TMP/pub" -c user.name="$NOMBRE" -c user.email="$CORREO" -c core.hooksPath=/dev/null \
  commit -q -m "$MENSAJE"
git -C "$TMP/pub" push -q origin HEAD:main
echo "Publicado en $PUBLICO como \"$MENSAJE\", a nombre de $NOMBRE <$CORREO>."
