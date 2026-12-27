#!/usr/bin/env python3
"""dados.json + fotos.json -> dados.js. FINAL = foto do 992; BOLA = bola usada quando a foto do ano não tem bola."""
import json
d = json.load(open("dados.json")); f = json.load(open("fotos.json"))
ano, k = d.get("final", ["2026", 0]); b = d.get("bola", ["2026", 0])
open("dados.js", "w").write(f"const D={json.dumps(d, ensure_ascii=False)},F={json.dumps(f)},FINAL=F['{ano}'][{k}],BOLA=F['{b[0]}'][{b[1]}];")
