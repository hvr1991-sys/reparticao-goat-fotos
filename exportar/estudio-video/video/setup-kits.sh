#!/usr/bin/env bash
# Baixa os kits completos de edição (frameworks, não só skills) para video/kits/.
# Ficam fora do git: Herk Edit Kit (~900 MB com exemplos) e OpenMontage (licença AGPL).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p kits
clone() { [ -d "kits/$2" ] || git clone --depth 1 "https://github.com/$1.git" "kits/$2"; }
clone nateherkai/herk-edit-kit herk-edit-kit
clone OpenMontageInc/OpenMontage openmontage
(cd kits/herk-edit-kit && npm install --no-audit --no-fund --onnxruntime-node-install-cuda=skip)
