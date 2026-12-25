#!/usr/bin/env bash
# Baixa o miniPaint numa versão fixa (MIT), para servir de segundo leitor de PSD. Não executa nada dele.
set -euo pipefail; cd "$(dirname "$0")/.."; V=fc921f0; D=vendor/miniPaint
[ -f "$D/index.html" ] && { echo "já existe: $D"; exit 0; }
mkdir -p vendor; git clone -q https://github.com/viliusle/miniPaint "$D"; git -C "$D" checkout -q "$V"; echo "miniPaint $V em $D"
