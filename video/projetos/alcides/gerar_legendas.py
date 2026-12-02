"""Gera compositions/legendas.html a partir da transcrição retimada (corte sem silêncios)."""
import json, html, sys
words = json.load(open(sys.argv[1]))["words"]
out = sys.argv[2]
fix = {"Sid's": "Alcides", "três.": "triz.", "nasci": "nascia", "Sport": "Sporting", "estivesse": "tivesse"}
W = []
for i, w in enumerate(words):
    t = fix.get(w["text"], w["text"])
    # "o Sid" falado = "Alcides": funde o artigo com o nome
    if w["text"] == "o" and i + 1 < len(words) and words[i + 1]["text"] == "Sid":
        continue
    if w["text"] == "Sid":
        t = "Alcides"; w = {**w, "start": words[i - 1]["start"]}
    W.append({"t": t, "s": w["start"], "e": w["end"]})
assert len(W) > 150

groups, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    nxt = W[i + 1] if i + 1 < len(W) else None
    end_sentence = w["t"][-1] in ".,!?"
    pause = nxt and nxt["s"] - w["e"] >= 0.15
    chars = sum(len(x["t"]) + 1 for x in cur) + (len(nxt["t"]) if nxt else 0)
    if len(cur) >= 3 or chars > 19 or end_sentence or pause or not nxt:
        groups.append(cur); cur = []

STRONG = {"Titanic.", "Titanic", "Alcides", "Ford", "Paris", "futebol", "Ceará.", "1918,", "Fortaleza", "Sporting", "aço.", "azul,", "branco", "vermelho", "França,", "corações.", "existir,", "tricolor", "história.", "triz.", "forte"}
rows, js = [], []
for gi, g in enumerate(groups):
    start = max(0.1, g[0]["s"] - 0.05)
    nxt_start = groups[gi + 1][0]["s"] - 0.05 if gi + 1 < len(groups) else g[-1]["e"] + 0.4
    end = min(nxt_start, g[-1]["e"] + 0.6)
    end = min(end, 61.15)
    spans = []
    for wi, w in enumerate(g):
        wid = f"lg-{gi}-{wi}"
        cls = "lg-w lg-strong" if w["t"] in STRONG else "lg-w"
        spans.append(f'<span id="{wid}" class="{cls}">{html.escape(w["t"].rstrip(","))}</span>')
        js.append(f'tl.set("#{wid}", {{ color: "{ "#ffd318" if w["t"] in STRONG else "#ffffff" }", opacity: 1 }}, {w["s"]:.2f});')
    rows.append(f'      <div id="lg-{gi}" class="lg-g">{" ".join(spans)}</div>')
    js.append(f'tl.fromTo("#lg-{gi}", {{ opacity: 0, y: 14, visibility: "visible" }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power3.out" }}, {start:.2f});')
    js.append(f'tl.to("#lg-{gi}", {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, {end - 0.1:.2f});')
    js.append(f'tl.set("#lg-{gi}", {{ opacity: 0, visibility: "hidden" }}, {end:.2f});')

doc = f'''<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .lg-g {{ position: absolute; left: 0; bottom: 676px; width: 1080px; text-align: center; visibility: hidden; opacity: 0; overflow: visible; }}
    .lg-w {{ display: inline-block; font-family: "Barlow Condensed", sans-serif; font-weight: 700; font-size: 74px; line-height: 1.12; text-transform: uppercase; color: #ffffff; opacity: .55; padding: 0 6px; background: rgba(11,11,11,.8); text-shadow: 0 2px 10px rgba(0,0,0,.5); }}
  </style>
  <div id="root" data-composition-id="legendas" data-width="1080" data-height="1920">
{chr(10).join(rows)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join("    " + j for j in js).lstrip()}
    window.__timelines["legendas"] = tl;
  </script>
</template>
'''
open(out, "w").write(doc)
print(len(groups), "grupos")
