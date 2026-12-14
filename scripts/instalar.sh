#!/usr/bin/env bash
# Instala el Cazaclientes en ~/.cazaclientes (uv + Python 3.12 + browser-use). Se puede repetir sin problema.
set -e
DIR="$HOME/.cazaclientes"
mkdir -p "$DIR"
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

if ! command -v uv >/dev/null 2>&1; then
  echo "→ Instalando uv (gestor de Python)…"
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

if [ ! -x "$DIR/.venv/bin/python" ]; then
  echo "→ Preparando Python 3.12…"
  uv venv -p 3.12 "$DIR/.venv" -q
fi

echo "→ Instalando browser-use…"
uv pip install -p "$DIR/.venv/bin/python" -q -U browser-use python-dotenv

if [ ! -d "/Applications/Google Chrome.app" ] && ! command -v google-chrome >/dev/null 2>&1; then
  echo "⚠ No encuentro Google Chrome. Instálalo desde google.com/chrome y vuelve a lanzar esto."
fi

[ -f "$DIR/.env" ] || printf "# Pega aquí UNA clave (quita la # de la que uses)\n# ANTHROPIC_API_KEY=\n# OPENAI_API_KEY=\n# OPENROUTER_API_KEY=\n" > "$DIR/.env"
echo "✓ Listo. Falta la clave en $DIR/.env"
