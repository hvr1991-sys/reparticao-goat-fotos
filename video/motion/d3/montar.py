#!/usr/bin/env python3
"""Gráficos animados com d3, prontos para o HyperFrames.
Uso: python3 video/motion/d3/montar.py spec.json pasta_da_peca
spec: {"tipo":"rosca|area|calor|comparacao","titulo":"...","fonte":"de onde vem o dado","dados":[...],
       "destaque":"rótulo","cor":"#FF5B2E","fundo":"#0E0E12","texto":"#F2F0EC","duracao":5,"formato":"9:16","sufixo":"%"}
dados: rosca/comparacao -> [{"rotulo":"Reels","valor":62}, ...] | comparacao aceita também "antes": [{"rotulo","antes","depois"}]
       area -> [{"rotulo":"Jan","valor":12}, ...] | calor -> [{"linha":"Seg","coluna":"18h","valor":7}, ...]
Depois: npx hyperframes render <pasta> -o grafico.mp4  (ou encaixe como clipe no filme).
Só use números que o cliente passou; em amostra, escreva "DADOS ILUSTRATIVOS" em "fonte"."""
import json, os, shutil, sys
if len(sys.argv) != 3: sys.exit(__doc__)
aqui = os.path.dirname(os.path.abspath(__file__)); vend = os.path.join(aqui, "..", "vendor")
s = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
if s.get("tipo") not in ("rosca", "area", "calor", "comparacao"): sys.exit("tipo precisa ser rosca, area, calor ou comparacao")
if not s.get("dados"): sys.exit("faltam os dados")
W, H = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}[s.get("formato", "9:16")]
os.makedirs(os.path.join(out, "assets"), exist_ok=True)
for f in ("d3.min.js", "gsap.min.js"): shutil.copy(os.path.join(vend, f), os.path.join(out, "assets", f))
shutil.copy(os.path.join(aqui, "..", "..", "tools", "fontes", "BarlowCondensed-Bold.ttf"), os.path.join(out, "assets"))
shutil.copy(os.path.join(aqui, "..", "..", "tools", "fontes", "BarlowCondensed-SemiBold.ttf"), os.path.join(out, "assets"))
t = open(os.path.join(aqui, "modelo.html"), encoding="utf-8").read()
for k, v in {"__W__": W, "__H__": H, "__DUR__": s.get("duracao", 5), "__FUNDO__": s.get("fundo", "#0E0E12"), "__TEXTO__": s.get("texto", "#F2F0EC")}.items():
    t = t.replace(k, str(v))
t = t.replace("__SPEC__", json.dumps(s, ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(t)
json.dump({"paths": {}}, open(os.path.join(out, "hyperframes.json"), "w"))
print("pronto:", out)
