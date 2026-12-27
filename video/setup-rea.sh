#!/usr/bin/env bash
# Prepara o medidor de referências (REA Video, Apache 2.0) num ambiente só dele, em video/kits/rea (fora do git).
# Leva uns 15 s, não baixa modelo e não usa chave. O decupar_ref.py já roda isto sozinho na primeira vez.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")" && pwd)"
DEST="$RAIZ/kits/rea"
[ -f "$DEST/.pronto" ] && exit 0
rm -rf "$DEST"; mkdir -p "$RAIZ/kits"
"${PYTHON:-python3}" -m venv "$DEST"
"$DEST/bin/pip" install --quiet --disable-pip-version-check "$(ls "$RAIZ"/tools/vendor/rea_video-*.whl)[ocr]"
# em Python até 3.12 o leitor de texto traz um OpenCV com janela que atrapalha o outro
if "$DEST/bin/pip" show opencv-python >/dev/null 2>&1; then
  "$DEST/bin/pip" uninstall --quiet -y opencv-python
  "$DEST/bin/pip" install --quiet --disable-pip-version-check --force-reinstall --no-deps "opencv-python-headless>=4.8,<5"
fi
"$DEST/bin/python" -c "import rea_video.packaging, rea_video.features"
touch "$DEST/.pronto"
