#!/usr/bin/env python3
"""Baixa as fotos de fotos_ano.json que vêm do X (nome <id do post>-<n>.jpg; não ficam no git). Uso: baixa_fotos.py <pasta>; depois fotos_ano.py <pasta>."""
import json, os, sys, urllib.request
W = sys.argv[1]; os.makedirs(W, exist_ok=True); le = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
D = os.path.dirname(os.path.abspath(__file__))
for a, e in [x for n in ("fotos_ano.json", "fotos_ano_b.json") for x in json.load(open(f"{D}/{n}")).items()]:
    if e["arq"].startswith("f-"): continue
    i, n = e["arq"][:-4].split("-"); f = json.loads(le(f"https://api.fxtwitter.com/i/status/{i}"))["tweet"]["media"]["photos"][int(n)]
    open(f"{W}/{e['arq']}", "wb").write(le(f["url"].split("?")[0] + "?name=orig")); print(a, e["arq"])
