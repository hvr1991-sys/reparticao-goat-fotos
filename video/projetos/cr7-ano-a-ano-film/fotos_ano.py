#!/usr/bin/env python3
"""v5 e v6: uma ou duas fotos por ano, do próprio ano. fotos_ano.json {ano: {arq, x, y (rosto, fração da foto), h (fração da altura que aparece), alvo}} -> assets/ano/<ano>.jpg (1188x2112).
Uso: fotos_ano.py <pasta com as fotos baixadas>; arq começando com "f-" vem de assets/img."""
import json, sys, os
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; so = sys.argv[2:]
E = {**json.load(open("fotos_ano.json")), **{a + "b": e for a, e in json.load(open("fotos_ano_b.json")).items()}}; os.makedirs("assets/ano", exist_ok=True)  # <ano>b = segunda foto do mesmo ano (v6)
for a, e in E.items():
    if so and a not in so: continue
    p = f"assets/img/{e['arq']}.jpg" if e["arq"].startswith("f-") else f"{W}/{e['arq']}"
    im = Image.open(p).convert("RGB")
    if "corte" in e: x0, y0, x1, y1 = e["corte"]; im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    h = min(e["h"] * im.height, im.height, im.width * 16 / 9); w = h * 9 / 16
    x = min(max(e["x"] * im.width - w * e.get("ax", .5), 0), im.width - w); y = min(max(e["y"] * im.height - h * e.get("alvo", .27), 0), im.height - h)
    im = im.crop((round(x), round(y), round(x + w), round(y + h))); esc = 2112 / h; im = im.resize((1188, 2112), Image.LANCZOS)
    m = np.asarray(im.convert("L")).mean() / 255; g = float(np.clip(np.log(.40) / np.log(max(m, .02)), .7, 1.3))
    im = im.point([round(255 * (i / 255) ** g) for i in range(256)] * 3); im = ImageEnhance.Color(im).enhance(1.12); im = ImageEnhance.Contrast(im).enhance(1.06)
    im.filter(ImageFilter.UnsharpMask(2, 70, 2)).save(f"assets/ano/{a}.jpg", quality=90); print(a, "ampliada %.1fx" % esc)
