"""Escreve as tags <audio> dos efeitos (estáticas, para o render mixar) no index.html, entre os marcadores SFX."""
import re
C = [(16.81, 17.59), (18.91, 19.77), (21.59, 22.67), (24.55, 25.43), (27.45, 33.95), (35.05, 39.35), (40.75, 44.2), (45.95, 46.99)]
S = [("impact-bass-1-curto", 0, 1.6, .5), ("impact-bass-2", 2.57, 1.8, .5), ("impact-bass-1-curto", 6.43, 1.6, .5), ("impact-bass-2", 6.81, 1.8, .5), ("impact-bass-2", 49.75, 1.8, .5),
     ("whoosh-short", 16.28, .57, .35), ("sparkle", 49.8, 1.2, .3), ("whoosh-short", 50.76, .57, .3)]
for i, (t, n) in enumerate(C):
    nxt = C[i + 1][0] if i + 1 < len(C) else 49.0
    out = min(nxt - .3, n + 1.5)
    S += [("whoosh-short", t - .05, .57, .3), ("acerto", n, .75, .55), ("blip", out + .28, .25, .4)]
S.sort(key=lambda s: s[1])
tags = "\n".join(f'      <audio id="sfx-{k:02d}" class="clip" src="assets/sfx-limpo/{s}.wav" data-start="{t:.3f}" data-duration="{d}" data-track-index="{20 + k % 4}" data-volume="{v}"></audio>'
                 for k, (s, t, d, v) in enumerate(S))
h = open("index.html").read()
h = re.sub(r'<div id="sfx">.*?</div>', f'<div id="sfx">\n{tags}\n      </div>', h, flags=re.S)
open("index.html", "w").write(h)
print(len(S), "efeitos")
