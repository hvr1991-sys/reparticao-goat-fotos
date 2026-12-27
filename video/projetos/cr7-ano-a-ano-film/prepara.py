#!/usr/bin/env python3
"""Deixa toda foto com a bola do mesmo tamanho (170 px) e grava onde ela está. Uso: prepara.py <pasta de trabalho>
Lê <pasta>/escolha.json = {"2009": [["cm/x.jpg", cx, cy, d] ...]} (centro e diâmetro da bola na foto; d = 0: sem bola, vem [arq, cx, cy, 0, escala])."""
import json, sys, os, glob
from PIL import Image
W = sys.argv[1]; E = json.load(open(f"{W}/escolha.json")); B = 170; out = {}
for f in glob.glob("assets/img/f-*.jpg"): os.remove(f)
for ano, L in E.items():
    out[ano] = []
    for k, (arq, cx, cy, d, *r) in enumerate(L):
        im = Image.open(f"{W}/{arq}").convert("RGB"); s = B / d if d else r[0]
        x0, x1 = max(0, cx - 760 / s), min(im.width, cx + 760 / s); y0, y1 = max(0, cy - 1250 / s), min(im.height, cy + 400 / s)
        q = im.crop((round(x0), round(y0), round(x1), round(y1))); w, h = round(q.width * s), round(q.height * s); n = f"f-{ano}-{k}"
        q.resize((w, h), Image.LANCZOS).save(f"assets/img/{n}.jpg", quality=80)
        out[ano].append([n, w, h, round((cx - round(x0)) * s, 1), round((cy - round(y0)) * s, 1), 1 if d else 0])
json.dump(out, open("fotos.json", "w"), separators=(",", ":")); print({a: len(v) for a, v in out.items()})
