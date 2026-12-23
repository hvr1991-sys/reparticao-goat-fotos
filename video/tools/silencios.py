#!/usr/bin/env python3
"""Remove silêncios com o auto-editor (mais preciso que o corte por nível simples).
Uso: python3 video/tools/silencios.py VIDEO [-o saida.mp4] [--limiar 4] [--margem 0.15] [--pular-menor 0.3]
--limiar: volume (%) abaixo do qual é silêncio; --margem: respiro mantido antes/depois da fala;
--pular-menor: silêncio menor que isso não é cortado (evita cortes picotados).
Também grava <saida>.cortes.json com os trechos mantidos, para casar legenda e motion com o vídeo novo."""
import argparse, json, subprocess, sys, os
ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("-o", "--saida")
ap.add_argument("--limiar", type=float, default=4.0); ap.add_argument("--margem", type=float, default=0.15)
ap.add_argument("--pular-menor", type=float, default=0.3)
a = ap.parse_args()
out = a.saida or os.path.splitext(a.video)[0] + "-sem-pausas.mp4"
base = ["auto-editor", a.video, "--edit", f"audio:threshold={a.limiar / 100:.3f}", "--margin", f"{a.margem}s",
        "--smooth", f"{a.pular_menor}s,0.1s", "--progress", "none"]
subprocess.run(base + ["-o", out, "--no-open"], check=True)
tl = os.path.splitext(out)[0] + ".v3"
subprocess.run(base + ["--export", "v3", "-o", tl, "--no-open"], check=True, stdout=subprocess.DEVNULL)
if os.path.exists(tl):
    os.replace(tl, out + ".cortes.json")
print("pronto:", out)
