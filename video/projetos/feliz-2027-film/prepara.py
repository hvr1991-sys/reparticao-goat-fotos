#!/usr/bin/env python3
"""Corta as fotos originais (pasta passada no 1º argumento) nos tamanhos usados na cena. Links das originais em fotos.json."""
import json, sys, os
from PIL import Image, ImageFilter, ImageOps
O, D = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); I = f"{D}/assets/img"
# foto cheia 9:16: centro x, centro y, fração da altura usada
CHEIAS = dict(bola=("serb_b0_33", .52, .42, .62), torcedor=("conc_conc0_197", .5, .5, .8), taca=("nwsl_nwsl0_181", .5, .3, .6),
  s1=("spl_spl0_63", .47, .5, 1), s1b=("spl_spl0_63", .43, .3, .5), s2=("spl_spl0_198", .52, .5, 1), s3=("spl_spl0_30", .42, .5, 1), s4=("spl_spl1_25", .5, .55, .8),
  b1=("bun_bun0_36", .48, .5, 1), b2=("bun_bun0_197", .52, .5, 1), b3=("bun_bun0_41", .55, .5, 1), b4=("bun_bun0_58", .55, .45, .9),
  r1=("serb_b0_122", .47, .5, 1), r2=("serb_b0_147", .48, .42, .85), r3=("serb_b0_11", .43, .3, .6), r4=("serb_b0_73", .53, .5, 1),
  n1=("nwsl_nwsl0_119", .42, .45, .9), n2=("nwsl_nwsl0_126", .5, .5, 1), n3=("nwsl_nwsl0_110", .5, .5, 1), n4=("nwsl_nwsl0_121", .52, .45, .9),
  c1=("conc_conc0_143", .52, .55, .9), c2=("conc_conc0_144", .62, .4, .75), c3=("conc_conc0_160", .42, .5, 1), c4=("conc_conc0_107", .55, .45, .9), c5=("conc_conc0_187", .5, .4, .8), c6=("conc_conc0_144", .45, .5, 1))
QUAD = dict(q1=("serb_b0_8", .62, .3, .38), q2=("serb_b0_79", .52, .42, .8), q3=("serb_b0_5", .5, .3, .5), q4=("serb_b0_58", .52, .4, .8), q5=("serb_b0_51", .55, .42, .5), q6=("serb_b0_33", .5, .5, .7), q7=("serb_b0_7", .5, .4, .8), q8=("serb_b0_1", .55, .28, .4))
def corta(f, cx, cy, fr, W, H, s):
    im = Image.open(f"{O}/{f}.jpg").convert("RGB"); h = im.height * fr; w = h * W / H
    if w > im.width: w = im.width; h = w * H / W
    x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    im.resize((W, H), Image.LANCZOS, (x, y, x + w, y + h)).save(s, quality=91); return round(W / w, 2)
if __name__ == "__main__":
    for n, a in CHEIAS.items(): print(n, corta(*a, 1188, 2112, f"{I}/{n}.jpg"), end=" | ")
    for n, a in QUAD.items(): print(n, corta(*a, 640, 640, f"{I}/{n}.jpg"), end=" | ")
    # as costas do Cristiano: o 7 da camisa sempre com 370 px de altura e centro em (862, 1255), na tela de 1080x1920
    for i, o in json.load(open(f"{D}/sete.json")).items():
        x0, y0, x1, y1 = o["b"]; z = 370 / (y1 - y0); a = 1 / z
        im = Image.open(f"{O}/{os.path.basename(o['f'])}").convert("RGB")
        if a > 1: im = im.resize((round(im.width / a), round(im.height / a)), Image.LANCZOS); x0, y0, x1, y1 = [v / a for v in (x0, y0, x1, y1)]; a = 1
        t = im.transform((1080, 1466), Image.AFFINE, (a, 0, (x0 + x1) / 2 - 862 * a, 0, a, (y0 + y1) / 2 - 1255 * a), Image.BICUBIC)
        g = round(1255 - (y0 + y1) / 2 / a) + 3  # céu que falta acima da foto: espelha o próprio fundo, desfocado
        if g > 3: t.paste(ImageOps.flip(t.crop((0, g, 1080, 2 * g))).filter(ImageFilter.GaussianBlur(14)), (0, 0))
        t.save(f"{I}/sete{i}.jpg", quality=91); print("sete", i, round(z, 2), end=" | ")
