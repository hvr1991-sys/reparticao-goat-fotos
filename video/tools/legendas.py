"""Gera compositions/legendas.html (karaokê: a palavra dita fica amarela no instante em que é falada).
Uso: python3 legendas.py <palavras.json> <saida.html> ["de=para" ...]
Correções extras por vídeo: "vozão=Vozão" ou várias palavras "da Costa.=Da Costa." (casam em sequência).
Aceita o .words.json do transcrever.py ([{w,start,end}]) ou {"words":[{text,start,end}]}."""
import json, html, re, sys

raw = json.load(open(sys.argv[1]))
raw = raw["words"] if isinstance(raw, dict) else raw
words = [{"t": w.get("w", w.get("text", "")).strip(), "s": w["start"], "e": w["end"]} for w in raw]
words = [w for w in words if w["t"]]

# Correções de nomes que o Whisper erra; "o Sid" falado é "Alcides"
FIX = {"três.": "triz.", "três": "triz", "nasci": "nascia", "Sport": "Sporting", "estivesse": "tivesse"}
W = []
for i, w in enumerate(words):
    t = FIX.get(w["t"], w["t"])
    if re.fullmatch(r"(?i)(sid(is)?('?s)?|alcides)[,.]?", t):
        punct = t[-1] if t[-1] in ",." else ""
        if W and W[-1]["t"].lower() == "o":  # funde o artigo com o nome
            w = {**w, "s": W.pop()["s"]}
        t = "Alcides" + punct
    W.append({**w, "t": t})
assert len(W) > 30, len(W)

for arg in sys.argv[3:]:
    de, para = (x.split() for x in arg.split("=", 1))
    for i in range(len(W) - len(de) + 1):
        if [x["t"] for x in W[i:i + len(de)]] == de:
            for k in range(len(de)):  # menos palavras no "para" junta as sobras na última (ex.: "na quela=naquela")
                W[i + k]["t"] = para[k] if k < len(para) else ""
            if len(para) < len(de):
                W[i + len(para) - 1]["e"] = W[i + len(de) - 1]["e"]
    W = [w for w in W if w["t"]]

groups, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    nxt = W[i + 1] if i + 1 < len(W) else None
    chars = sum(len(x["t"]) + 1 for x in cur) + (len(nxt["t"]) if nxt else 0)
    if not nxt or len(cur) >= 3 or chars > 19 or w["t"][-1] in ".,!?" or nxt["s"] - w["e"] >= 0.15:
        groups.append(cur)
        cur = []

YEL, WHITE = "#ffd318", "#ffffff"
rows, js = [], []
for gi, g in enumerate(groups):
    start = max(0.1, g[0]["s"] - 0.05)
    nxt_start = groups[gi + 1][0]["s"] - 0.05 if gi + 1 < len(groups) else g[-1]["e"] + 0.4
    end = min(nxt_start, g[-1]["e"] + 0.6, words[-1]["e"] + 0.8)
    spans = []
    for wi, w in enumerate(g):
        wid = f"lg-{gi}-{wi}"
        spans.append(f'<span id="{wid}" class="lg-w">{html.escape(w["t"].rstrip(","))}</span>')
        # acende exatamente no início da palavra e apaga quando a próxima começa (ou ao fim do grupo)
        off = g[wi + 1]["s"] if wi + 1 < len(g) else end
        js.append(f'tl.set("#{wid}", {{ color: "{YEL}", scale: 1.06 }}, {w["s"]:.3f});')
        js.append(f'tl.set("#{wid}", {{ color: "{WHITE}", scale: 1 }}, {max(off, w["s"] + 0.05):.3f});')
    rows.append(f'      <div id="lg-{gi}" class="lg-g">{" ".join(spans)}</div>')
    js.append(f'tl.fromTo("#lg-{gi}", {{ opacity: 0, y: 14, visibility: "visible" }}, {{ opacity: 1, y: 0, duration: 0.12, ease: "power3.out" }}, {start:.3f});')
    js.append(f'tl.to("#lg-{gi}", {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, {end - 0.1:.3f});')
    js.append(f'tl.set("#lg-{gi}", {{ opacity: 0, visibility: "hidden" }}, {end:.3f});')

doc = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .lg-g {{ position: absolute; left: 0; bottom: 540px; width: 1080px; text-align: center; visibility: hidden; opacity: 0; overflow: visible; }}
    .lg-w {{ display: inline-block; font-family: "Barlow Condensed", sans-serif; font-weight: 700; font-size: 74px; line-height: 1.12; text-transform: uppercase; color: #ffffff; padding: 0 6px; background: rgba(11,11,11,.8); text-shadow: 0 2px 10px rgba(0,0,0,.5); transform-origin: 50% 60%; }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="1080" data-height="1920" data-layout-allow-caption-zone>
{chr(10).join(rows)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).lstrip()}
    window.__timelines["legendas"] = tl;
  </script>
</template>
'''
open(sys.argv[2], "w").write(doc)
print(len(groups), "grupos")
