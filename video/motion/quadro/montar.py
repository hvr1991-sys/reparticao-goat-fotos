#!/usr/bin/env python3
"""Quadro branco desenhado à mão (traço do Excalidraw: rough.js + fonte Excalifont), pronto para o HyperFrames.
Uso: python3 video/motion/quadro/montar.py spec.json pasta_da_peca
Aceita dois formatos:
1) spec próprio: {"titulo":"...","fundo":"#FFFDF7","cor":"#FF5B2E","duracao":8,"formato":"9:16",
   "elementos":[{"tipo":"caixa|circulo|losango|seta|linha|texto","x":0,"y":0,"l":300,"a":160,"texto":"...","em":0.5,"destaque":true}]}
   x, y, l (largura) e a (altura) em pixels do quadro; "em" = segundo em que o elemento é desenhado (use os tempos da fala).
2) arquivo .excalidraw salvo no excalidraw.com: os elementos são desenhados na ordem em que foram criados.
Depois: npx hyperframes render <pasta> -o quadro.mp4"""
import json, os, shutil, sys
if len(sys.argv) != 3: sys.exit(__doc__)
aqui = os.path.dirname(os.path.abspath(__file__)); vend = os.path.join(aqui, "..", "vendor")
s = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]
FM = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}
if s.get("type") == "excalidraw":
    els = [e for e in s["elements"] if not e.get("isDeleted")]
    W, H = FM["9:16"]
    x0 = min(e["x"] + min([0] + [p[0] for p in e.get("points", [])]) for e in els); y0 = min(e["y"] + min([0] + [p[1] for p in e.get("points", [])]) for e in els)
    x1 = max(e["x"] + e["width"] for e in els); y1 = max(e["y"] + e["height"] for e in els)
    k = min((W - 240) / max(1, x1 - x0), (H * .5) / max(1, y1 - y0)); ox = (W - (x1 - x0) * k) / 2; oy = H * .2 + (H * .5 - (y1 - y0) * k) / 2
    mp = {"rectangle": "caixa", "ellipse": "circulo", "diamond": "losango", "arrow": "seta", "line": "linha", "text": "texto"}
    conv = []
    for e in els:
        if e["type"] not in mp: continue
        d = {"tipo": mp[e["type"]], "x": ox + (e["x"] - x0) * k, "y": oy + (e["y"] - y0) * k, "l": e["width"] * k, "a": e["height"] * k,
             "traco": e.get("strokeColor"), "preenche": None if e.get("backgroundColor") in (None, "transparent") else e["backgroundColor"]}
        if e["type"] in ("arrow", "line"): p = e["points"][-1]; d["l"], d["a"] = p[0] * k, p[1] * k
        if e["type"] == "text": d["texto"] = e["text"]; d["tam"] = e["fontSize"] * k
        d["em"] = .3 + len(conv) * .45; conv.append(d)
    s = {"elementos": conv, "duracao": round(.3 + len(conv) * .45 + 2, 2), "fundo": s.get("appState", {}).get("viewBackgroundColor", "#FFFDF7")}
if not s.get("elementos"): sys.exit("faltam os elementos")
W, H = FM[s.get("formato", "9:16")]
os.makedirs(os.path.join(out, "assets"), exist_ok=True)
for f in ("rough.js", "gsap.min.js", "Excalifont.woff2"): shutil.copy(os.path.join(vend, f), os.path.join(out, "assets", f))
t = open(os.path.join(aqui, "modelo.html"), encoding="utf-8").read()
for k, v in {"__W__": W, "__H__": H, "__DUR__": s.get("duracao", 8), "__FUNDO__": s.get("fundo", "#FFFDF7")}.items(): t = t.replace(k, str(v))
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(t.replace("__SPEC__", json.dumps(s, ensure_ascii=False).replace("</", "<\\/")))
json.dump({"paths": {}}, open(os.path.join(out, "hyperframes.json"), "w"))
print("pronto:", out)
