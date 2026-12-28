#!/usr/bin/env bash
# Instala o Supertonic 3 (narração local, sem conta nem chave) em video/kits/voz, fora do git. ~15 s; depois disso narra sem internet.
# O projeto foi encerrado pela empresa em jul/2026: versão e modelo ficam fixos. Licença do modelo: licencas/supertonic.txt.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")" && pwd)"; DEST="$RAIZ/kits/voz"
[ -f "$DEST/.pronto" ] && exit 0
rm -rf "$DEST"; mkdir -p "$RAIZ/kits"
"${PYTHON:-python3}" -m venv "$DEST"
"$DEST/bin/pip" install --quiet --disable-pip-version-check supertonic==1.3.1 praat-parselmouth
# dois endereços do mesmo modelo; o Hugging Face às vezes limita quem baixa sem conta: espera e tenta de novo
"$DEST/bin/python" - "$DEST/modelo" <<'P'
import sys, time
from huggingface_hub import snapshot_download
for i in range(6):
    repo, rev = [("Supertone/supertonic-3", "724fb5abbf5502583fb520898d45929e62f02c0b"), ("supertone-oss-archive/supertonic-3", None)][i % 2]
    try: snapshot_download(repo, revision=rev, local_dir=sys.argv[1], allow_patterns=["onnx/*", "voice_styles/*", "config.json", "LICENSE"]); break
    except Exception as e:
        print(f"{repo}: {str(e)[:160]}", file=sys.stderr)
        if i == 5: sys.exit("não deu para baixar o modelo de voz")
        time.sleep(0 if i % 2 == 0 else 45)
P
touch "$DEST/.pronto"
