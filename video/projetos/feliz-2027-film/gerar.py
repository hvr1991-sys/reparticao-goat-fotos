#!/usr/bin/env python3
"""Gera index.html (v9: gol 990 = faltam 10, 991 = faltam 9, 992 = faltam 8, 5 s cada; 7 a 1 = gols que faltam + dois cartazes no fim). Tempos em segundos; 1 número por segundo; aos 22 s entra o cartaz 20/27 e aos 25 s o do Milésimo."""
import os, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# o 7 é a camisa do Cristiano recortado, sempre no mesmo ponto da tela
SETE = ("61 n14 n1 24 n2 n13 n7 n3 n11 35 n6 n14 52 n9 n1 10 n13 n2 35 n7 n3 61 n14 24 n11 n6 n1 52 n13 35 n2 n9 n7 10 n3 n14 24 52 n11 n1").split()
T7 = [3 + i * .25 for i in range(12)] + [6 + i / 6 for i in range(12)] + [8 + i * .125 for i in range(16)]
assert len(T7) == len(SETE) and all(a != b for a, b in zip(SETE, SETE[1:]))
FONTES = {n: TTFont(f"assets/fonts/{n}.woff2") for n in ("LeagueGothic", "GiroLarga")}
def glifo(c, alt, ref, cls, fonte="LeagueGothic"):  # letra desenhada como traçado: altura exata em px, apoiada na mesma linha
    GS, CM = FONTES[fonte].getGlyphSet(), FONTES[fonte].getBestCmap(); g = GS[CM[ord(c)]]; p, b, r = SVGPathPen(GS), BoundsPen(GS), BoundsPen(GS); g.draw(p); g.draw(b); GS[CM[ord(ref)]].draw(r)
    k = alt / (r.bounds[3] - r.bounds[1]); x0, x1 = b.bounds[0], b.bounds[2]
    return f'<svg class="{cls}" width="{(x1-x0)*k:.1f}" height="{alt}" viewBox="{x0} {-r.bounds[3]} {x1-x0} {r.bounds[3]-r.bounds[1]}" style="overflow:visible"><path fill="currentColor" transform="scale(1,-1)" d="{p.getCommands()}"/></svg>', (x1 - x0) * k
def larga(c, alt, cls): return glifo(c, alt, "2", cls, "GiroLarga")
CARTAZ = "n14 n11 52 n2 n3 61".split()  # fotos que fecham o 2027 (o 7 na segunda coluna, embaixo do 0)
sete = "".join(f'<img class="r7" id="p{i}" src="assets/img/r7-{i}.webp" alt="">' for i in sorted(set(SETE)))
cart = "".join(f'<img class="r7" id="k{i}" src="assets/img/p7-{i}.webp" alt="">' for i in CARTAZ)
# 20 em cima, 2 embaixo: colunas centradas em 290 e 790
HD = 420
def digito(c, cx, topo): g, w = larga(c, HD, "alg"); return f'<div class="dg" style="left:{cx-w/2:.1f}px;top:{topo}px">{g}</div>'
grade = digito("2", 290, 560) + digito("0", 790, 560) + digito("2", 290, 1040)
def linha(t, larg, esp=10):  # número numa linha só, com a largura pedida
    k = (larg - esp * (len(t) - 1)) / sum(larga(c, 100, "")[1] for c in t); return "".join(larga(c, 100 * k, "alg")[0] for c in t), 100 * k
mil, HM = linha("1000", 968); print("1000: altura", round(HM), "| 2:", round(larga("2", HD, "")[1]))
conta = "".join(f'<div class="gc meio" id="m{n}">{"".join(larga(c, HM, "alg")[0] for c in str(n))}</div>' for n in range(992, 1000))
gols = "".join(f'<div class="cont gol" id="c{n}"><span class="falta">FALTAM</span>{"".join(glifo(c, 620, "8", "alg")[0] for c in str(n))}</div><div class="placa" id="g{n}"><span>GOL</span><b>{g}</b></div>' for n, g in ((10, 990), (9, 991), (8, 992)))
nums = "".join(f'<div class="cont num" id="c{n}">{larga(str(n), 740, "alg")[0]}</div>' for n in range(7, 0, -1))
html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Feliz 2027</title><script src="assets/gsap.min.js"></script><link rel="stylesheet" href="estilo.css"></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="29.5" data-width="1080" data-height="1920">
<div class="cena" id="gols"><canvas id="filme" width="1080" height="1920"></canvas>{gols}</div>
<div class="cena marfim" id="fim"><div class="palco">{nums}<span class="mono" id="de">2026</span><span class="mono" id="pct"></span><span class="mono" id="ate">2027</span><div id="barra"><i></i></div>{sete}</div></div>
<div class="cena marfim" id="c2027"><div class="palco" id="zoom"><div id="feliz"><span>Feliz</span></div>{grade}{cart}</div></div>
<div class="cena marfim" id="c1000"><div class="palco" id="recuo"><div id="ano"><span class="a">2027, o ano do</span><span class="b">Milésimo</span></div><div id="mil">{conta}<div class="gc" id="m1000">{mil}</div></div><img class="r7" id="p1000" src="assets/img/p1000.webp" alt=""></div><span class="mono" id="arroba">@canalgoatbr</span></div>
<canvas id="px" width="1080" height="1920"></canvas><div id="clarao"></div><img id="mosca" src="assets/img/mosca-goat.png" alt=""></div>
<script>const SETE={json.dumps(SETE)},CARTAZ={json.dumps(CARTAZ)};const T7={[round(t, 4) for t in T7]};</script><script src="anima.js"></script></body></html>'''
open("index.html", "w").write(html)
