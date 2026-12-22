#!/usr/bin/env bash
# Prepara as skills de motion (Motionsmith + Claude Animation Skills). Pode rodar de novo sem problema.
# Instala só dentro do projeto: .claude/kit/node_modules (three.js, Playwright), o Chromium do Playwright
# na pasta de cache dele, e o GSAP (do npm) em .claude/kit/vendor. Não apaga nada do projeto.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"  # video/ → raiz do repositório
KIT="$ROOT/.claude/kit"
command -v ffmpeg >/dev/null || { echo "Falta o ffmpeg"; exit 1; }
command -v npm >/dev/null || { echo "Falta o Node.js 18+"; exit 1; }
(cd "$KIT" && npm install --silent --no-audit --no-fund)
(cd "$KIT" && npx --yes playwright install chromium >/dev/null)
mkdir -p "$KIT/vendor"
if [ ! -s "$KIT/vendor/gsap.min.js" ]; then
  (cd "$KIT" && npm install --silent --no-audit --no-fund --no-save gsap@3.12.5)
  cp "$KIT/node_modules/gsap/dist/gsap.min.js" "$KIT/vendor/gsap.min.js"
fi
echo "Motion pronto. O Motionsmith usa o mesmo Playwright: export MOTION_NODE_MODULES=\"$KIT/node_modules\""
