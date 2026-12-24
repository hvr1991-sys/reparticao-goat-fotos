"""Retrospectiva 2026 do Canal GOAT em colagem de papel rasgado. Tempos saem da narração (BL), das falas originais (FALA) e da batida da trilha.
Uso: python3 papel.py; ./trechos.sh; python3 gerar.py -> index.html + som.json (mix.py monta o som)"""
import json, math, random
R = random.Random(26); BT = 60 / 101
# blocos da narração (segundos em assets/voz/n.mp3) e a fala original que vem depois: (bruto, ini, fim)
BL = [(.03, 6.1), (6.35, 10.42), (10.7, 13.5), (13.76, 18.2), (18.41, 23.2), (23.4, 26.85), (27.1, 31.75), (31.97, 35.0), (35.24, 40.85), (41.02, 44.9), (45.1, 49.75), (50.0, 54.1), (54.4, 56.8), (57.18, 60.98),
      (65.0, 67.06), (67.68, 71.62), (71.95, 78.0), (78.18, 79.95)]  # ajuste 3: n2.mp3 colado aos 65 s (mix.py)
FALA = {3: ("03", 15.68, 18.7), 4: ("04", 14.42, 17.35), 7: ("09", 2.7, 4.75), 11: ("02", 32.15, 34.85), 12: ("01", 20.1, 22.4)}
PAUSA = {1: .45, 2: .45, 9: .3, 10: .45, 11: .85, 12: .95, 13: .3, 14: .2, 15: 1.2, 16: .1}  # tempo para ler a palavra que fecha a cena
# ordem no vídeo = data de publicação dos Reels (o id do Instagram traz a data); Supercopa (3, 4, 5) fecha, a pedido do dono (ajuste 2)
ORDEM = [0, 7, 1, 12, 11, 6, 10, 8, 2, 9, 3, 4, 5, 13, 14, 15, 16, 17]
FUNDO = {2: 11, 5: 7, 9: 12, 10: 9}  # cena -> papel de fundo, para vizinhas não repetirem a cor
S, V, F = [0] * len(BL), [0] * len(BL), {}
t = 0
for i in ORDEM:
    a, b = BL[i]
    s = 0 if i == 0 else math.ceil((t + .14) / BT) * BT
    S[i] = round(s, 3); v = s + (.12 if i == 0 else .02); V[i] = round(v, 3); t = v + b - a
    if i in FALA: F[i] = round(t + .1, 3); t = F[i] + FALA[i][2] - FALA[i][1]
    t += PAUSA.get(i, 0)
DUR = round((math.ceil((t + 4.6) / BT)) * BT, 2)
n = lambda i, x: round(V[i] + x - BL[i][0], 3)   # segundo da narração -> segundo do vídeo
f = lambda i, x: round(F[i] + x - FALA[i][1], 3)  # segundo do bruto -> segundo do vídeo
fim = lambda i: S[ORDEM[ORDEM.index(i) + 1]] if i != ORDEM[-1] else DUR

A, SOM, uid = [], [], [0]
def nid(p): uid[0] += 1; return f"{p}{uid[0]}"
def an(tipo, el, t, **k): A.append(dict(k, k=tipo, e=el, t=round(t, 3)))
def som(nome, t, vol=1): SOM.append((nome, round(t, 3), vol))

FONTES = [("slab", .0), ("play", -.02), ("slab", .0), ("playi", -.03), ("barl", .0)]
PARES = {"claro": [("amarelo", "#141414"), ("branco", "#141414"), ("preto", "#FFD318"), ("kraft", "#141414"), ("reticula", "#141414"), ("preto", "#f1ecdc")],
         "amarelo": [("preto", "#FFD318"), ("creme", "#141414"), ("kraft", "#141414"), ("branco", "#141414"), ("preto", "#f1ecdc"), ("reticula", "#141414")],
         "preto": [("amarelo", "#141414"), ("creme", "#141414"), ("kraft", "#141414"), ("branco", "#141414"), ("amarelo", "#141414"), ("reticula", "#141414")]}
def letras(txt, y, t, tema="claro", teto=230, x=540, larg=950, passo=.075, z=6):
    """palavra em letras recortadas de revista, caindo uma a uma"""
    LG = {"I": .52, "!": .5, "M": 1.05, "Ã": .92, " ": .3, "/": .5}
    u = sum(LG.get(c, .86) for c in txt); h = min(teto, (larg - 8 * len(txt)) / u); W = sum(LG.get(c, .86) * h + 8 for c in txt)
    e = nid("L"); q = x - W / 2; o = ""; p = PARES[tema]; k0 = R.randrange(len(p)); j = 0
    for c in txt:
        w = LG.get(c, .86) * h
        if c != " ":
            cor, tinta = p[(k0 + j) % len(p)]; ft = FONTES[(k0 + j) % 5][0] if not c.isdigit() else ('slab', 'barl')[j % 2]; r = R.uniform(2, 6) * (-1) ** j; dy = R.uniform(-.05, .05) * h
            o += f'<b class="lt" style="left:{q:.0f}px;top:{y + dy:.0f}px;width:{w:.0f}px;height:{h:.0f}px" data-r="{r:.1f}" data-y="{-110 if q + w < 770 or y > 700 else 130}"><i class="{ft}" style="background-image:url(assets/img/p-{cor}.jpg);color:{tinta};font-size:{h * (.86 if ft == "barl" else .74):.0f}px;line-height:{h:.0f}px">{c}</i></b>'
            som("letra", t + j * passo + .16, .5); j += 1
        q += w + 8
    an("letras", e, t, p=passo); return f'<div class="gr" id="{e}" style="z-index:{z}">{o}</div>'
def tira(txt, x, y, t, r=-2, fs=50, cl="", z=7):
    """tira preta inclinada com texto de máquina que se digita"""
    e = nid("T"); an("tira", e, t, n=len(txt) + 1); som("digita", t, .5)
    return f'<div class="tira {cl}" id="{e}" style="left:{x}px;top:{y}px;font-size:{fs}px;z-index:{z};--r:{r}deg"><p>{txt}</p></div>'
def rasg(w, h, amp, sd):
    r = random.Random(sd); P = []
    def lin(n): return [r.uniform(-1, 1) * amp * (1 if k % 3 else 1.6) for k in range(n)]
    nx, ny = max(6, w // 26), max(6, h // 26)
    P += [(k * w / nx, d + amp * 1.6) for k, d in enumerate(lin(nx))]; P += [(w - amp * 1.6 + d, k * h / ny) for k, d in enumerate(lin(ny))]
    P += [(w - k * w / nx, h - amp * 1.6 + d) for k, d in enumerate(lin(nx))]; P += [(d + amp * 1.6, h - k * h / ny) for k, d in enumerate(lin(ny))]
    return "polygon(" + ",".join(f"{a:.0f}px {b:.0f}px" for a, b in P) + ")"
def video(arq, t0, t1, m, w, h):
    e = nid("v"); return f'<video id="{e}" class="clip" src="assets/video/{arq}.mp4" data-start="{t0:.3f}" data-duration="{t1 - t0:.3f}" data-media-start="{m:.3f}" data-track-index="{2 + uid[0] % 9}" muted playsinline data-layout-allow-occlusion data-layout-allow-overlap style="width:{w}px;height:{h}px"></video>'
def janela(vs, x, y, w, h, t, r=-1.5, z=3, som_="cola"):
    """vídeo colado num pedaço de papel rasgado"""
    e = nid("J"); an("cola", e, t, r=r); som(som_, t + .1, .8)
    return (f'<div class="jan" id="{e}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}"><div class="viv"><div class="somb"><div class="pap" style="inset:-22px;clip-path:{rasg(w + 44, h + 44, 5, uid[0])}"></div></div>'
            f'<div class="vid" style="clip-path:{rasg(w, h, 4, uid[0] + 99)}">{"".join(video(*v, w, h) for v in vs)}</div></div></div>')
def polaroid(vs, x, y, w, h, t, r=3, z=3, fitas=((0, .36, -36, -3),), extra=""):
    e = nid("P"); an("cola", e, t, r=r); som("foto", t + .06, .7); fs = ""
    for k, (q, fx, fy, fr) in enumerate(fitas):
        g = nid("F"); an("fita", g, t + .35 + k * .22); som("fita", t + .37 + k * .22, .6)
        fs += f'<img class="fita" id="{g}" src="assets/img/fita{q}.webp" style="left:{fx * (w + 60):.0f}px;top:{fy}px;--r:{fr}deg" alt="">'
    return (f'<div class="jan" id="{e}" style="left:{x}px;top:{y}px;width:{w + 60}px;height:{h + 150}px;z-index:{z}"><div class="viv"><div class="pol"></div>'
            f'<div class="vid" style="left:30px;top:30px;width:{w}px;height:{h}px">{"".join(video(*v, w, h) for v in vs)}</div>{extra}{fs}</div></div>')
def adesivo(nome, x, y, w, t, r=0, de="baixo", z=4):
    e = nid("S"); an("adesivo", e, t, r=r, de=de); som("adesivo", t + .02, .8)
    return f'<div class="ade" id="{e}" style="left:{x}px;top:{y}px;width:{w}px;z-index:{z}"><img class="viv" src="assets/img/st-{nome}.webp" style="width:{w}px" alt=""></div>'
def faixa(nome, y, z=5): return f'<img class="faixa" src="assets/img/{nome}.webp" style="top:{y}px;z-index:{z}" alt="">'
def balao(x, y, w, cor, t, lado=1, z=6):
    e = nid("B"); an("balao", e, t); som("letra", t + .05, .6)
    return f'<svg class="bal" id="{e}" viewBox="0 0 200 150" style="left:{x}px;top:{y}px;width:{w}px;z-index:{z}"><g transform="{"" if lado > 0 else "translate(200 0) scale(-1 1)"}"><path d="M100 8C158 8 192 32 192 62C192 94 156 114 104 115C92 115 80 114 70 112L34 142L42 102C20 92 8 78 8 62C8 32 44 8 100 8Z" fill="{cor}" stroke="#faf8f0" stroke-width="8" stroke-linejoin="round"/></g></svg>'
def arcos(cx, cy, ab, t, z=2):
    """ondas de som dos dois lados"""
    e = nid("A"); an("arcos", e, t); o = ""
    for k in range(5):
        d = ab + k * 34; h = 130 + k * 42; c = ["#141414", "#FFD318", "#c4a070"][k % 3]
        for s in (-1, 1): o += f'<path data-k="{k}" stroke="{c}" d="M{cx + s * d} {cy - h}Q{cx + s * (d + 60)} {cy} {cx + s * d} {cy + h}"/>'
    return f'<svg class="arc" id="{e}" viewBox="0 0 1080 1920" style="z-index:{z}">{o}</svg>'
def jogo(a, b, hora, x, y, w, h, t, r=0, des=0, z=4):
    """bilhete rasgado com um jogo da agenda"""
    e = nid("G"); an("cola", e, t, r=r); som("cola", t + .1, .8)
    return (f'<div class="jan" id="{e}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;z-index:{z}"><div class="viv"><div class="somb"><div class="pap" style="inset:-14px;clip-path:{rasg(w + 28, h + 28, 4, uid[0])}"></div></div>'
            f'<div class="jogo{" des" if des else ""}" style="--h:{h}px"><p><span>{a}</span><span>× {b}</span></p><b>{hora}</b></div></div></div>')
EST = "M20 2L25.500 14L38 15.500L28.500 24L31.500 37L20 30L8.500 37L11.500 24L2 15.500L14.500 14Z"; ZIG = "M2 26L10 10L16 28L24 10L30 28L38 12"
def rab(lst, tema):
    c = {"claro": ["#141414", "#e9b900", "#a67c46"], "amarelo": ["#141414", "#faf8f0", "#141414"], "preto": ["#FFD318", "#f1ecdc", "#c4a070"]}[tema]; o = ""
    for k, (x, y, s, tp) in enumerate(lst):
        cc = c[k % 3]; o += f'<svg class="rab" viewBox="0 0 40 40" style="left:{x}px;top:{y}px;width:{s}px"><path d="{EST if tp == "e" else ZIG}" {f"""fill="{cc}" """ if tp == "e" else f"""fill="none" stroke="{cc}" stroke-width="5" stroke-linejoin="round" """}/></svg>'
    return o
C = {}
def cena(i, tema_logo, *p): C[i] = (tema_logo, "".join(p))
END = [fim(i) + .35 for i in range(len(S))]

# 0 abertura
cena(0, "p", rab([(40, 770, 62, "e"), (905, 700, 70, "e"), (90, 1180, 90, "z"), (930, 1010, 54, "e"), (520, 250, 50, "e")], "claro"),
     letras("2026", 330, .1, "claro", 290, passo=.09), tira("RETROSPECTIVA", 150, 660, n(0, 2.3), -3, 66), tira("CANAL GOAT", 420, 762, n(0, 3.2), -1.5, 66),
     adesivo("cr7grito", -54, 850, 1188, .32, -2), faixa("t0", 1490))
# 1 travessão
i = 1; hit = n(1, 8.62); j2 = n(1, 9.2)
cena(1, "p", rab([(80, 330, 60, "e"), (930, 330, 60, "e"), (900, 1560, 84, "z"), (110, 1540, 60, "e")], "claro"), arcos(540, 990, 400, hit),
     janela([("trav", S[1] - .1, j2, 3.05 - .55 - (hit - S[1] + .1)), ("travf", j2, END[1], 0)], 130, 620, 820, 768, S[1] + .13, -2),
     tira("NO TRAVESSÃO", 300, 1450, n(1, 8.42), -2, 58), letras("QUASE!", 330, n(1, 9.75), "claro", 200, passo=.05))
# 2 bandeirinha
i = 2
cena(2, "p", rab([(90, 1560, 64, "e"), (560, 1500, 54, "e"), (70, 300, 56, "e")], "claro"),
     janela([("anul", S[2] - .1, END[2], .15)], 70, 560, 700, 856, S[2] + .13, -3), adesivo("bandeira", 545, 765, 570, n(2, 11.95), 2), faixa("t2", 1690),
     letras("CALMA AÍ", 310, n(2, 12.4), "claro", 180, passo=.05), tira("BANDEIRINHA", 90, 1470, n(2, 12.95), -3, 60))
# 3 pênalti
tb = f(3, 17.2)
cena(3, "b", rab([(22, 700, 60, "e"), (1006, 640, 56, "e"), (930, 1580, 60, "e")], "preto"),
     tira("FINAL", 90, 330, n(3, 14.4), -3, 74, "am"), tira("SUPERCOPA SAUDITA", 90, 436, n(3, 14.9), -1.5, 62, "am"),
     janela([("pen", S[3] - .1, END[3], (14.63 - 9.8 - (F[3] - S[3] + .1)))], 110, 620, 860, 876, S[3] + .13, 1.5),
     adesivo("cr7salto", 660, 655, 400, tb + .25, 3, "lado"), letras("CRAVOU!", 1545, tb, "preto", 170, larg=880, passo=.045))
# 4 Mané
tb = f(4, 16.2)
cena(4, "p", rab([(22, 560, 60, "e"), (1006, 560, 56, "e"), (60, 1500, 84, "z")], "claro"),
     janela([("mane", S[4] - .1, END[4], 14.42 - 9.3 - (F[4] - S[4] + .1))], 90, 590, 880, 896, S[4] + .13, -1.5),
     tira("O GOLPE FINAL", 90, 1525, n(4, 20.2), -2, 60), letras("MANÉ!", 310, n(4, 22.7), "claro", 230, passo=.07), adesivo("mane", 600, 880, 500, tb, 2, "lado"), faixa("t4", 1690))
# 5 tchê tcherererê
b = V[5]
cena(5, "b", rab([(80, 330, 60, "e"), (960, 1330, 54, "e"), (90, 1400, 84, "z")], "preto"),
     polaroid([("tche", S[5] - .1, END[5], .2)], 130, 560, 760, 855, S[5] + .13, -3, fitas=((0, .33, -40, 2), (1, -.06, 880, -38))),
     balao(20, 700, 210, "#141414", n(5, 24.9), 1), balao(870, 600, 190, "#f1ecdc", n(5, 25.3), -1), balao(855, 1160, 200, "#c4a070", n(5, 25.7), -1),
     letras("TCHÊ TCHÊ", 320, n(5, 25.95), "preto", 170, passo=.05), tira("TAÇA NA MÃO", 230, 1500, n(5, 24.05), 2, 62, "am"))
# 6 Galeno
j2 = n(6, 30.62)
cena(6, "p", rab([(22, 600, 60, "e"), (930, 1500, 60, "e"), (900, 560, 80, "z")], "claro"),
     letras("GALENO", 320, n(6, 28.8), "claro", 200, passo=.06), janela([("gal", S[6] - .1, END[6], 7.0 - 3.7 - (n(6, 30.14) - S[6] + .1))], 80, 590, 900, 800, S[6] + .13, 1.5),
     polaroid([("gal2", j2 - .1, END[6], 0)], 330, 940, 620, 660, j2, 4, 4, ((0, .32, -38, -4),)), tira("GOL BRASILEIRO", 70, 1450, n(6, 27.5), -3, 54), tira("NA ARÁBIA", 70, 1536, n(6, 28.3), -1.5, 54))
# 7 Juventude
cena(7, "b", rab([(22, 560, 60, "e"), (1006, 570, 56, "e"), (930, 1540, 60, "e")], "preto"),
     janela([("juv1", S[7] - .1, F[7] - .02, 0), ("juv2", F[7] - .02, END[7], 1.62 - 1.45)], 100, 590, 880, 900, S[7] + .13, -1.5),
     tira("SÉRIE B", 90, 1520, n(7, 32.1), -2, 60, "am"), tira("JUVENTUDE", 440, 1530, n(7, 32.9), 1, 60, "am"), letras("NA TRAVE!", 320, f(7, 3.6), "preto", 180, passo=.05))
# 8 Hamburgo x Elversberg
g1, g2 = n(8, 37.1), n(8, 38.1)
cena(8, "p", rab([(80, 200, 60, "e"), (600, 200, 50, "e"), (70, 1000, 70, "z"), (960, 1010, 54, "e")], "amarelo"),
     janela([("ham1", S[8] - .1, g2, 7.75 - 5.7 - (n(8, 36.9) - S[8] + .1)), ("ham2", g2, END[8], .9)], 80, 310, 860, 560, S[8] + .13, -2),
     janela([("elv1", g1 - .1, g2 + .5, .3), ("elv2", g2 + .5, END[8], .5)], 140, 1070, 860, 560, g1, 2), tira("HAMBURGO", 110, 905, n(8, 38.1), -2, 62), tira("ELVERSBERG", 540, 965, n(8, 38.6), -2, 62))
# 9 Freiburg
cena(9, "p", rab([(22, 560, 60, "e"), (1006, 580, 56, "e"), (900, 1540, 84, "z")], "amarelo"),
     janela([("frei", S[9] - .1, END[9], 0)], 90, 590, 880, 940, S[9] + .13, 1.5), tira("FREIBURG", 110, 1560, n(9, 41.3), -2, 70), letras("FESTA!", 310, n(9, 43.85), "amarelo", 215, passo=.05))
# 10 mini goleiro
j2 = n(10, 47.75)
cena(10, "b", rab([(70, 580, 60, "e"), (1006, 640, 56, "e"), (930, 1420, 80, "z")], "preto"),
     polaroid([("mini1", S[10] - .1, j2, .2), ("mini2", j2, END[10], 10.45 - 9 - (n(10, 49.2) - j2))], 90, 570, 830, 830, S[10] + .13, 2, fitas=((1, -.05, 20, -40), (1, .87, 10, 38))),
     tira("MINI GOLEIRO", 130, 1450, n(10, 45.35), -2, 60, "am"), tira("DO FRANKFURT", 330, 1540, n(10, 45.95), -1, 60, "am"), letras("GUARDOU!", 320, n(10, 49.1), "preto", 180, passo=.04))
# 11 filho
cena(11, "p", rab([(80, 330, 60, "e"), (930, 700, 54, "e"), (80, 1340, 84, "z")], "claro"),
     polaroid([("filho", S[11] - .1, END[11], 32.15 - 28 - (F[11] - S[11] + .1))], 80, 440, 860, 593, S[11] + .13, -2, fitas=((0, .36, -38, -2),)),
     tira("SOBRE O FILHO", 330, 1090, n(11, 51.55), -3, 62), balao(840, 345, 180, "#FFD318", n(11, 51.8), -1), letras("SEM", 1265, f(11, 33.95), "claro", 175, x=300, larg=440, passo=.05), letras("PRESSÃO", 1445, f(11, 34.12), "claro", 175, larg=900, passo=.05))
# 12 país irmão
cena(12, "p", rab([(70, 330, 60, "e"), (950, 1260, 54, "e"), (70, 1360, 60, "e")], "amarelo"),
     polaroid([("irmao", S[12] - .1, END[12], 20.1 - 17 - (F[12] - S[12] + .1))], 130, 290, 760, 924, S[12] + .13, 1.5, fitas=((1, -.07, 30, -40),), extra='<img class="fita fixa" src="assets/img/fita2.webp" style="left:560px;top:78px;--r:24deg" alt="">'),
     tira("RECADO PRO BRASIL", 180, 1250, n(12, 55.2), 0.5, 62), letras("PAÍS", 1392, f(12, 22.0), "amarelo", 170, x=330, larg=520, passo=.04), letras("IRMÃO", 1552, f(12, 22.14), "amarelo", 170, x=600, larg=700, passo=.04))
# 13 fechamento
i = 13
cena(13, "p", rab([(90, 330, 70, "e"), (560, 260, 54, "e"), (90, 1040, 60, "e"), (930, 1100, 70, "e"), (910, 1330, 84, "z")], "amarelo"),
     tira("QUE ANO!", 350, 360, n(13, 57.3), -2, 78), letras("OBRIGADO", 545, n(13, 58.75), "claro", 200, passo=.05),
     polaroid([("tche", n(13, 59.2) - .1, END[13], 1.2)], 40, 800, 400, 430, n(13, 59.2), -7, 2, ()), polaroid([("gal2", n(13, 59.6) - .1, END[13], .3)], 560, 790, 420, 430, n(13, 59.6), 6, 2, ()),
     polaroid([("frei", n(13, 59.9) - .1, END[13], 1)], 60, 1270, 420, 380, n(13, 59.9), 5, 2, ()), polaroid([("ham2", n(13, 60.1) - .1, END[13], .6)], 550, 1290, 400, 360, n(13, 60.1), -5, 2, ()),
     adesivo("cr7pe", 306, 720, 468, n(13, 60.35), 0, "cima", 5))

# 14 calma aí (volta o bandeirinha)
cena(14, "b", rab([(80, 330, 60, "e"), (120, 1130, 84, "z"), (940, 760, 56, "e")], "preto"),
     letras("CALMA AÍ!", 340, n(14, 65.3), "preto", 200, passo=.04), adesivo("bandeira", 250, 660, 640, S[14] + .1, 2), faixa("t14", 1430), tira("AINDA NÃO ACABOU", 130, 1550, n(14, 66.1), -2, 76))
# 15 dia 31
q15 = lambda x: n(15, x)
cena(15, "p", rab([(70, 600, 56, "e"), (950, 640, 60, "e"), (900, 1540, 84, "z")], "claro"),
     letras("31/12", 310, q15(67.75), "claro", 250, passo=.06), tira("QUINTA-FEIRA", 270, 600, q15(68.3), -2, 70),
     jogo("AL ETTIFAQ", "AL FAYHA", "10H10", 90, 760, 900, 260, q15(68.75), -1.5), jogo("AL ITTIHAD", "AL TAAWOUN", "14H", 90, 1090, 900, 260, q15(69.5), 1.2),
     tira("NA TELA DO BODINHO", 116, 1450, q15(70.45), -2, 72))
# 16 clássico
q16 = lambda x: n(16, x)
cena(16, "b", rab([(60, 760, 56, "e"), (510, 790, 60, "e"), (980, 720, 56, "e")], "preto"),
     letras("2027", 290, q16(72.05), "preto", 210, x=400, larg=700, passo=.07), letras("CLÁSSICO!", 540, q16(73.95), "preto", 170, passo=.045),
     adesivo("cr7taca", -30, 935, 660, q16(74.7), -2, z=4), adesivo("hilal", 480, 830, 640, q16(75.5), 2, "lado", 3), faixa("t16", 1390),
     tira("AL NASSR", 90, 1370, q16(74.85), -2, 70, z=7), tira("AL HILAL", 590, 1370, q16(75.6), 2, 70, z=7), tira("SEXTA 01/01", 60, 1570, q16(76.2), -2, 50), letras("13H30", 1510, q16(77.05), "amarelo", 170, x=760, larg=560, passo=.04, z=8))
# 17 agenda completa
q17 = lambda x: n(17, x)
cena(17, "p", rab([(40, 560, 54, "e"), (970, 560, 54, "e"), (950, 1010, 54, "e")], "amarelo"),
     letras("AO VIVO", 290, q17(78.2), "amarelo", 170, x=430, larg=760, passo=.04), tira("NA TELA DO BODINHO", 116, 480, q17(78.65), -1.5, 66),
     tira("QUINTA 31/12", 90, 610, q17(79.0), -1, 50, "am2"), jogo("AL ETTIFAQ", "AL FAYHA", "10H10", 90, 700, 900, 160, q17(79.1), -.8), jogo("AL ITTIHAD", "AL TAAWOUN", "14H", 90, 890, 900, 160, q17(79.3), .8),
     tira("SEXTA 01/01", 90, 1085, q17(79.6), -1, 50, "am2"), jogo("NEOM", "AL AHLI", "11H", 90, 1175, 900, 160, q17(79.7), -.8), jogo("AL NASSR", "AL HILAL", "13H30", 90, 1365, 900, 160, q17(79.95), .8, 1),
     tira("SEGUE @canalgoatbr", 116, 1580, q17(80.6), -1.5, 66))

# ---------- rasgo de papel entre as cenas ----------
N = 48
def poli(tp, sd, rim=0):
    r = random.Random(sd); c = 930 + r.uniform(-120, 160); inc = r.uniform(-70, 70); fase = r.uniform(0, 6)
    jt = [r.uniform(-1, 1) for _ in range(2 * N + 2)]; T, B = [], []
    for k in range(N + 1):
        x = k * 1080 / N; m = c + inc * (k / N - .5) * 2 + 26 * math.sin(k / 6 + fase) + 9 * math.sin(k / 1.9 + fase)
        if tp in "ab": e = 24 + rim * 13; X = x if tp == "b" else x * .02 - 30; T.append((X, m - e - 7 * jt[k])); B.append((X, m + e + 7 * jt[k + N]))
        else: o = 170 * math.sin(k / 3.1 + fase); T.append((x, -230 + o - rim * 30 - 9 * jt[k])); B.append((x, 2150 + o + rim * 30 + 9 * jt[k + N]))
    return "polygon(" + ",".join(f"{a:.1f}px {b:.1f}px" for a, b in T + B[::-1]) + ")"
CEN = ""
for i, k in enumerate(ORDEM):
    h = C[k][1]; z = 10 + i * 2
    if i: CEN += f'<div class="rim" id="r{i}" style="z-index:{z}"></div>'; som(f"rasgo{i % 3}", S[k] - .42, 1)
    CEN += f'<div class="cena" id="c{i}" style="z-index:{z + 1};background-image:url(assets/img/f{FUNDO.get(k, k)}.jpg)" data-layout-allow-overlap data-layout-allow-occlusion>{h}</div>'
D = dict(S=[S[k] for k in ORDEM], DUR=DUR, A=A, L=[C[k][0] for k in ORDEM], P=[[poli(x, 100 + i, r) for x in "abc"] + [poli(x, 100 + i, 1) for x in "abc"] if i else 0 for i in range(len(C)) for r in [0]])
html = open("modelo.txt").read().replace("%CENAS%", CEN).replace("%DADOS%", json.dumps(D)).replace("%DUR%", str(DUR))
open("index.html", "w").write(html)
json.dump(dict(DUR=DUR, voz=[[V[i], *BL[i]] for i in range(len(BL))], fala=[[F[i], *FALA[i]] for i in sorted(F)], som=sorted(SOM, key=lambda x: x[1]), S=S), open("som.json", "w"))
print("dur", DUR, "cenas", [(k, S[k]) for k in ORDEM])
