"""Escreve as tags <audio> dos efeitos (estáticas, para o render mixar) no index.html, dentro de <div id="sfx">."""
import re
# (t categoria, n nome ou None se o nome está a confirmar)
C = [(4.79, 5.53), (6.49, 7.58), (8.2, 10.25), (11.6, 11.87), (13.79, 15.89), (17.67, 18.97), (20.23, 21.31), (23.65, 27.39)]
OUT = {1: 7.92}  # saída fixa (Marta: nome no fim do trecho, antes de Velocidade)
FIM = 28.1
S = [("impact-bass-1-curto", 0, 1.6, .5), ("impact-bass-2", 1.05, 1.8, .4), ("whoosh-short", 1.15, .57, .3),
     ("impact-bass-1-curto", 2.1, 1.6, .4), ("impact-bass-2", 2.98, 1.8, .45), ("whoosh-short", 3.37, .57, .3),
     ("whoosh-short", 4.2, .57, .35), ("impact-bass-2-curto", FIM + .3, .8, .4), ("sparkle-curto", FIM + .34, .75, .3)]
for i, (t, n) in enumerate(C):
    nxt = C[i + 1][0] if i + 1 < len(C) else FIM + .2
    out = OUT.get(i) or (min(nxt - .3, (n if n else t) + 1.5) if n else nxt - .3)
    S += [("whoosh-short", t - .05, .57, .3), ("blip", out + .28, .25, .4)]
    if n: S.append(("acerto", n, .75, .55))
S.sort(key=lambda s: s[1])
tags = "\n".join(f'      <audio id="sfx-{k:02d}" class="clip" src="assets/sfx-limpo/{s}.wav" data-start="{t:.3f}" data-duration="{d}" data-track-index="{20 + k % 4}" data-volume="{v}"></audio>'
                 for k, (s, t, d, v) in enumerate(S))
h = open("index.html").read()
h = re.sub(r'<div id="sfx">.*?</div>', f'<div id="sfx">\n{tags}\n      </div>', h, flags=re.S)
open("index.html", "w").write(h)
print(len(S), "efeitos")
