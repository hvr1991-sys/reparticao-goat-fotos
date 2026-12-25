#!/usr/bin/env python3
"""Gera index.html. Tempos em batidas (128 BPM); a batida 26 é a virada da música, quando entra o Cristiano."""
B = dict(  # fotos cheias: id, imagem, início, fim, zoom de/para, giro de entrada
 S=[("bola", 0, .5, 1.5, 1.32, 90), ("torcedor", .5, 1, 1.05, 1.25, 0), ("taca", 1, 2, 1.3, 1.08, -8),
    ("s1", 2, 2.5, 1.0, 1.1, 0), ("s1b", 2.5, 3, 1.05, 1.18, 5), ("s2", 5, 5.5, 1.16, 1.03, 0), ("s3", 5.5, 5.75, 1.0, 1.08, -5), ("s4", 5.75, 6, 1.1, 1.02, 0),
    ("b1", 8, 8.5, 1.02, 1.12, 0), ("b2", 8.5, 9, 1.16, 1.04, 6), ("b3", 9, 9.5, 1.0, 1.1, 0), ("b4", 9.5, 10, 1.14, 1.03, -90),
    ("r1", 10, 10.5, 1.2, 1.04, 0), ("r2", 10.5, 11, 1.02, 1.16, 7), ("r3", 13, 13.5, 1.0, 1.1, 0), ("r4", 13.5, 14, 1.15, 1.03, -5),
    ("n1", 14, 14.5, 1.02, 1.14, 0), ("n2", 14.5, 15, 1.18, 1.04, 90), ("n3", 17, 17.5, 1.0, 1.1, 0), ("n4", 17.5, 18, 1.12, 1.02, 5),
    ("w1", 18, 18.5, 1.0, 1.12, 0), ("w3", 18.5, 19, 1.18, 1.04, -6), ("w2", 21, 21.5, 1.02, 1.12, 5), ("w4", 21.5, 22, 1.16, 1.03, 0),
    ("c1", 22, 22.5, 1.02, 1.14, 0), ("c2", 22.5, 23, 1.18, 1.04, -6), ("c3", 25, 25.25, 1.0, 1.06, 0), ("c4", 25.25, 25.5, 1.08, 1.02, 0), ("c5", 25.5, 25.75, 1.0, 1.06, 0), ("c6", 25.75, 26, 1.02, 1.2, 0)])["S"]
ETIQ = {"bola": "BOLA_SÉRIE_B", "torcedor": "TORCIDA_CONCACAF", "taca": "TAÇA_NWSL", "s1": "SAUDI_PRO_LEAGUE", "s2": "SAUDI_PRO_LEAGUE", "s3": "SAUDI_PRO_LEAGUE", "s4": "SAUDI_PRO_LEAGUE",
 "s1b": "SAUDI_PRO_LEAGUE", **{f"b{i}": "BUNDESLIGA" for i in (1, 2, 3, 4)}, **{f"r{i}": "SÉRIE_B" for i in (1, 2, 3, 4)}, **{f"n{i}": "NWSL" for i in (1, 2, 3, 4)}, **{f"w{i}": "WSL" for i in (1, 2, 3, 4)}, **{f"c{i}": "CONCACAF" for i in range(1, 7)}}
# final: o 7 é a camisa do Cristiano recortado, sempre no mesmo ponto da tela; termina no 17 (punho erguido)
SETE = ("61 n14 n1 24 n2 n13 n7 n3 " "n11 35 n6 n14 52 n9 n1 10 n13 n2 35 n7 " "n3 61 n14 24 n11 n6 n1 52 n13 35 n2 n9 n7 10 n3 n14 24 52 n11 n1 61 n2 n13 n7 17").split()
T7 = [26 + i * .5 for i in range(8)] + [30 + i / 3 for i in range(12)] + [34 + i * .25 for i in range(24)] + [40]  # timelapse que acelera; a foto final entra na 40
assert len(T7) == len(SETE) and all(a != b for a, b in zip(SETE, SETE[1:]))
fotos = "".join(f'<div class="cheia" id="f-{n}"><div class="gira"><img src="assets/img/{n}.jpg" alt=""></div>'
                f'<i class="cruz" style="left:60px;top:330px"></i><i class="cruz" style="left:1020px;top:330px"></i><i class="cruz" style="left:60px;top:1560px"></i><i class="cruz" style="left:1020px;top:1560px"></i>'
                f'<b class="etq" style="left:60px;top:1610px">{ETIQ[n]}</b></div>' for n, *_ in B)
sete = "".join(f'<img class="r7" id="p{i}" src="assets/img/r7-{i}.webp" alt="">' for i in sorted(set(SETE)))
def letras(t): return "".join(f'<span class="lt">{c}</span>' for c in t)
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
import os, json; os.chdir(os.path.dirname(os.path.abspath(__file__)))
FT = TTFont("assets/fonts/LeagueGothic.woff2"); GS, CM = FT.getGlyphSet(), FT.getBestCmap()
def glifo(c, alt, ref, cls):  # letra desenhada como traçado: altura exata em px, apoiada na mesma linha
    g = GS[CM[ord(c)]]; p, b, r = SVGPathPen(GS), BoundsPen(GS), BoundsPen(GS); g.draw(p); g.draw(b); GS[CM[ord(ref)]].draw(r)
    k = alt / (r.bounds[3] - r.bounds[1]); x0, x1 = b.bounds[0], b.bounds[2]
    return f'<svg class="{cls}" width="{(x1-x0)*k:.1f}" height="{alt}" viewBox="{x0} {-r.bounds[3]} {x1-x0} {r.bounds[3]-r.bounds[1]}" style="overflow:visible"><path fill="currentColor" transform="scale(1,-1)" d="{p.getCommands()}"/></svg>', (x1 - x0) * k
def palavra(t, alt, ref, cls, larg):  # larg: espaço entre letras calculado para a palavra ter essa largura
    G = [glifo(c, alt, ref, cls) for c in t]; return "".join(g for g, _ in G), (larg - sum(w for _, w in G)) / (len(t) - 1)
h202 = 520
while palavra("202", h202, "2", "dg", 432)[1] < 16: h202 -= 2
d202, gap202 = palavra("202", h202, "2", "dg", 432); print("202: altura", h202, "vão", round(gap202, 1))
grade = '<div class="grade"></div>'
quad = "".join(f'<div class="quad" id="k{i}" style="left:{x}px;top:{y}px"><img src="assets/img/q{i+1}.jpg" alt=""><img class="tr" src="assets/img/q{i+5}.jpg" alt=""><u></u><u></u><u></u><u></u></div>' for i, (x, y) in enumerate([(70, 560), (560, 640), (70, 1070), (560, 1150)]))
fat = [0, 33, 63, 81, 100]
fatias = "".join(f'<img class="fat" id="ft{i}" src="assets/img/curacao.webp" alt="" style="clip-path:inset({fat[i]}% 0 {100 - fat[i + 1]}% 0)">' for i in range(4))
linhas = "".join(f'<div class="lin" id="ln{i}" style="top:{280 + i * 330}px">' + "".join(f'<b class="{"meio" if j == 2 else ""}">WSL</b>' for j in range(5)) + '</div>' for i in range(4))
html = f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Feliz 2027</title><script src="assets/gsap.min.js"></script><link rel="stylesheet" href="estilo.css"></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="22.5" data-width="1080" data-height="1920">
{fotos}
<div class="cena" id="spl" style="background:#FFD318">{grade}<div class="giro preto" id="sa" style="top:300px;font-size:246px">SAUDI</div><img class="rec" id="spR" src="assets/img/martinelli.webp" alt=""><div class="giro amar" id="sb" style="top:1560px;font-size:116px">PRO LEAGUE</div><span class="mono preto" style="left:60px;top:180px">2026 / 01</span></div>
<div class="cena" id="bun" style="background:#f2f0ea">{grade}<div class="corre preto" id="bw">BUNDESLIGA</div><img class="rec" id="buR" src="assets/img/davies.webp" alt=""><span class="mono preto" style="left:60px;top:180px">2026 / 02</span></div>
<div class="cena" id="ser" style="background:#0b0b0b">{grade}<div class="giro amar" id="st" style="top:330px;font-size:176px">{letras("SÉRIE B")}</div>{quad}<span class="mono amar" style="left:60px;top:180px">2026 / 03</span></div>
<div class="cena" id="nws" style="background:#FFD318">{grade}<span class="esp" id="nN">N</span><span class="esp" id="nW">W</span><span class="esp" id="nS">S</span><span class="esp" id="nL">L</span><img class="rec" id="nwR" src="assets/img/nwsl.webp" alt=""><span class="mono preto" style="left:60px;top:180px">2026 / 04</span></div>
<div class="cena" id="wsl" style="background:#0b0b0b">{linhas}<img class="rec" id="wsR" src="assets/img/wsl.webp" alt=""><div class="giro" id="wb">INGLATERRA</div><span class="mono amar" style="left:60px;top:180px">2026 / 05</span></div>
<div class="cena" id="cur" style="background:#f2f0ea">{grade}<div class="giro preto" id="cw" style="top:290px;font-size:138px">{letras("CONCACAF")}</div>{fatias}<b class="etq cu" style="left:60px;top:800px">CONCACAF</b><b class="etq cu" style="right:60px;top:1010px">SELEÇÕES</b><b class="etq cu" style="left:60px;top:1330px">CAMISA_08</b><span class="mono preto" style="left:60px;top:180px">2026 / 06</span></div>
<div class="cena" id="fim"><div id="palco"><div id="feliz"><span>Feliz</span></div><i id="fio"></i><div id="n202" style="gap:{gap202:.1f}px;top:{1210-h202}px">{d202}</div>{sete}</div><img id="logo" src="assets/img/logo-amarelo.png" alt=""><span class="mono preto" id="arroba">@canalgoatbr</span></div>
<div id="abre">{letras("2026")}</div>
<canvas id="px" width="1080" height="1920"></canvas><div id="clarao"></div><img id="mosca" src="assets/img/mosca-goat.png" alt=""></div>
<script>const FOTOS={[list(b) for b in B]};const SETE={json.dumps(SETE)};const T7={[round(t, 3) for t in T7]};</script><script src="anima.js"></script></body></html>'''
open("index.html", "w").write(html)
