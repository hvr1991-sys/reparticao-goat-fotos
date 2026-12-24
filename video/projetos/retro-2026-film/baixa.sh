#!/bin/bash
# baixa os Reels um de cada vez: PED=... TOK=... API=... ./baixa.sh
k=1; for c in DgijHjaRJ1_ Dgirr7zRz4j DhTNgv_R_fj DhT0zSUx0R6 DhTXR8DxxtQ Dg-orkfx5xz DhLexFLR7E1 DgSSCt5x4w9 DfvBW6kRMG9 DhGBMxjR50_ DhIteewR0mo DhLk2MUxlZC; do
f=assets/brutos/$(printf %02d $k).mp4; [ -s $f ] || python3 ../../tools/baixar.py "https://www.instagram.com/reel/$c/" $f --pedido $PED --token $TOK --api $API; k=$((k+1)); done
