#!/usr/bin/env python3
"""Gera index.html (v4: contagem regressiva). Tempos em segundos; 1 número por segundo; o 2027 trava aos 10 s, na virada da música."""
import os, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# o 7 é a camisa do Cristiano recortado, sempre no mesmo ponto da tela; a foto 17 (punho erguido) fecha no segundo 10
SETE = ("61 n14 n1 24 n2 n13 n7 n3 n11 35 n6 n14 52 n9 n1 10 n13 n2 35 n7 n3 61 n14 24 n11 n6 n1 52 n13 35 n2 n9 n7 10 n3 n14 24 52 n11 n1 17").split()
T7 = [3 + i * .25 for i in range(12)] + [6 + i / 6 for i in range(12)] + [8 + i * .125 for i in range(16)] + [10]
assert len(T7) == len(SETE) and all(a != b for a, b in zip(SETE, SETE[1:]))
FT = TTFont("assets/fonts/LeagueGothic.woff2"); GS, CM = FT.getGlyphSet(), FT.getBestCmap()
def glifo(c, alt, ref, cls):  # letra desenhada como traçado: altura exata em px, apoiada na mesma linha
    g = GS[CM[ord(c)]]; p, b, r = SVGPathPen(GS), BoundsPen(GS), BoundsPen(GS); g.draw(p); g.draw(b); GS[CM[ord(ref)]].draw(r)
    k = alt / (r.bounds[3] - r.bounds[1]); x0, x1 = b.bounds[0], b.bounds[2]
    return f'<svg class="{cls}" width="{(x1-x0)*k:.1f}" height="{alt}" viewBox="{x0} {-r.bounds[3]} {x1-x0} {r.bounds[3]-r.bounds[1]}" style="overflow:visible"><path fill="currentColor" transform="scale(1,-1)" d="{p.getCommands()}"/></svg>', (x1 - x0) * k
def palavra(t, alt, ref, cls, larg):  # larg: espaço entre letras calculado para a palavra ter essa largura
    G = [glifo(c, alt, ref, cls) for c in t]; return "".join(g for g, _ in G), (larg - sum(w for _, w in G)) / (len(t) - 1)
h202 = 520
while palavra("202", h202, "2", "dg", 432)[1] < 16: h202 -= 2
d202, gap202 = palavra("202", h202, "2", "dg", 432)
sete = "".join(f'<img class="r7" id="p{i}" src="assets/img/r7-{i}.webp" alt="">' for i in sorted(set(SETE)))
gols = "".join(f'<div class="cont gol" id="c{n}">{"".join(glifo(c, 620, "8", "alg")[0] for c in str(n))}</div><div class="placa" id="g{n}"><span>GOL</span><b>{g}</b></div>' for n, g in ((10, 990), (9, 991), (8, 992)))
nums = "".join(f'<div class="cont num" id="c{n}">{glifo(str(n), 900, "8", "alg")[0]}</div>' for n in range(7, 0, -1))
html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Feliz 2027</title><script src="assets/gsap.min.js"></script><link rel="stylesheet" href="estilo.css"></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="16" data-width="1080" data-height="1920">
<div class="cena" id="gols"><canvas id="filme" width="1080" height="1920"></canvas>{gols}</div>
<div class="cena" id="fim"><div id="palco">{nums}<div id="feliz"><span>Feliz</span></div><div id="n202" style="gap:{gap202:.1f}px;top:{1210-h202}px">{d202}</div>{sete}</div>
<div id="ano"><span>o ano do <b>Milésimo</b></span></div>
<span class="mono" id="de">2026</span><span class="mono" id="pct">0%</span><span class="mono" id="ate">2027</span><div id="barra"><i></i></div>
<span class="mono preto" id="arroba">@canalgoatbr</span></div>
<canvas id="px" width="1080" height="1920"></canvas><div id="clarao"></div><img id="mosca" src="assets/img/mosca-goat.png" alt=""></div>
<script>const SETE={json.dumps(SETE)};const T7={[round(t, 4) for t in T7]};</script><script src="anima.js"></script></body></html>'''
open("index.html", "w").write(html); print("202: altura", h202)
