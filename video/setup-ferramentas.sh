#!/usr/bin/env bash
# Ferramentas de apoio: PySceneDetect, auto-editor e youtube-transcript-api. Com --manim, instala também o Manim.
# d3, rough.js e a fonte do Excalidraw já vêm em video/motion/vendor (não precisa baixar). Pode rodar de novo.
set -euo pipefail
PY="${PYTHON:-python3}"
"$PY" -m pip install --quiet scenedetect opencv-python-headless auto-editor youtube-transcript-api pillow numpy
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
KIT="$RAIZ/.claude/skills/motion-kit/render"
if [ -f "$KIT/package-lock.json" ]; then (cd "$KIT" && npm ci --ignore-scripts --no-audit --no-fund --silent); fi
if [ "${1:-}" = "--manim" ]; then
  case "$(uname -s)" in
    Darwin) command -v brew >/dev/null && brew install pkg-config cairo pango || echo "Instale o Homebrew para o Manim (brew.sh)";;
    Linux) echo "Se o Manim falhar: sudo apt-get install -y libpango1.0-dev libcairo2-dev pkg-config";;
  esac
  "$PY" -m pip install --quiet manim
fi
echo "Pronto. Para ampliar imagens com qualidade, instale o Upscayl (upscayl.org, grátis); sem ele a ferramenta usa o ffmpeg."
