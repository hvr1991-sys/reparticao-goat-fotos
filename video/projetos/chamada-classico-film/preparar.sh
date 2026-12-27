#!/bin/bash
# preparar.sh <pasta de trabalho>: baixa os lances (X) e o modelo de recorte e gera os recortes que o render.py usa
AQ=$(cd "$(dirname "$0")" && pwd); F=$AQ/../../../fotos; mkdir -p $1/v $1/m $1/mt; cd $1
b(){ python3 $AQ/../../tools/baixar.py https://x.com/i/status/$2 v/$1.mp4; }
b g990 2133279744607371620; b g991 2133282261349106018; b dz 2133660868500238672; b ain 2130033170330321305; b qad 2128925269046300718; b falta 2057544125147418682
curl -fsSL -o m/rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
m(){ python3 $AQ/matte.py "$@"; }; E=ec381e49-a954-48b3-ae85-88935c63eae8-j83
m corre v/g991.mp4 8.85 2.5 30 720; m festa v/g991.mp4 20.6 1.9 30 720
m poster $F/01737ba0-b68b-415a-b542-779f132a0f88-j44/1.png 0 0 1 1920; m wat $F/$E/1.png 0 0 1 1920; m beijo $F/$E/3.png 0 0 1 1920
m neves $F/59d45235-d7f1-460f-a1fa-b72e50df8038-j127/1.png 0 0 1 1920; m heart $F/7d5fd9a3-6b76-4ead-bbc6-130b55d86e8f-j152/1.png 0 0 1 1920
