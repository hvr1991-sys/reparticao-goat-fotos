#!/bin/bash
# preparar2.sh <pasta>: baixa os lances da versão 2 (X), o recorte (RVM) e o ampliador (Real-ESRGAN em ONNX) e prepara os quadros
AQ=$(cd "$(dirname "$0")" && pwd); mkdir -p $1/v $1/m $1/mt $1/q; T=$(cd $1 && pwd)
b(){ python3 $AQ/../../tools/baixar.py https://x.com/i/status/$2 $T/v/$1.mp4; }
b g990 2133279744607371620; b g991 2133282261349106018; b dz 2133660868500238672; b ain 2130033170330321305; b qad 2128925269046300718
b hazem 2112271956443554022; b ittihad 2108996312322679217; b khol2 2131429735414530396; b ahli 2094876464059470202; b shab 2131802360523411730; b derby 2054292191535661296; b cls 2123835192699674649
G=https://github.com; curl -fsSL -o $T/m/rvm.onnx $G/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
for n in general general-wdn; do curl -fsSL -o $T/m/$n.pth $G/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-$n-x4v3.pth; done
python3 $AQ/esr_onnx.py $T/m/general.pth $T/m/general-wdn.pth $T/m/esr.onnx 0.5
python3 $AQ/arte.py $T; python3 $AQ/epico.py $T prep
