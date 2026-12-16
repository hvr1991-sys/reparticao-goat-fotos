"""Gera index.html do vídeo "Hugo Moura x Cristiano Ronaldo" (Henrique Veiga, Al-Fayha x Al-Nassr).
Ajuste 3 (v4): edição refeita seguindo a referência nova do dono (Reel de "estúdio claro"): apresentador com recorte
refinado (RVM, ver ../../tools/matte_rvm.py) sobre fundo claro, palavra gigante atrás da cabeça entrando letra a letra
com desfoque, pílula preta e "kicker" digitado acima, elipse desenhada à mão, cartões brancos arredondados flutuando
com sombra suave, símbolos (+ × ○ □) espalhados, troca de cena por desfoque forte com leve zoom, caixa de comentário
digitando no fim. Tudo nas cores (amarelo #FFD318 + preto) e fontes do GOAT.
Tempos na linha do tempo de assets/video/base.mp4 (montar.py). Rodar: python3 gerar.py"""
import json, random

D = 94.81
CUTS = [t for _, _, t in json.load(open("dados/mapa.json"))["seg"]][1:]
Z = [1.0, 1.08]  # zoom alternado nas emendas (parece troca de câmera)

# recortes do apresentador (matte_rvm.py): janelas da base
PJ = [(0.0, 4.7), (9.8, 19.5), (48.8, 52.3), (65.8, 75.5), (81.2, 94.81)]
# modos: "p" = estúdio claro + apresentador recortado; "r" = cenário original; "c" = estúdio só com cartões
MODOS = [(0, "p"), (4.62, "c"), (8.3, "r"), (9.95, "p"), (19.45, "c"), (48.9, "p"), (52.16, "c"), (65.92, "p"),
         (75.36, "r"), (78.9, "c"), (81.3, "p")]
# trocas de cena com desfoque (pico do desfoque no instante)
BLUR = [1.16, 2.58, 4.62, 8.3, 9.95, 14.92, 19.45, 26.6, 32.7, 36.35, 41.55, 48.9, 52.16, 61.1, 65.92, 68.46, 75.36,
        78.9, 81.3, 82.82, 85.0, 91.4]

sfx = []
DUR = {"wf1": 0.85, "wf2": 1.0, "wf3": 1.0, "wf4": 1.0, "sw7": 0.8, "sw9": 0.6, "sw12": 0.37, "magic": 1.3, "mouse": 0.33,
       "tecla": 1.5, "impC": 1.6, "hitA": 1.5, "hitB": 1.5, "hud2": 0.6, "hud8": 0.6, "ui": 0.45, "click": 0.4, "zoom": 0.45}


def s(t, f, v=0.4, d=None):
    sfx.append((round(max(0, t), 2), f, d or DUR[f], v))


for i, t in enumerate(BLUR):
    s(t - 0.3, ["wf1", "wf2", "wf3", "wf4"][i % 4], 0.33)

R = random.Random(11)

# ---------------- elementos ----------------
els, js = [], []


def big(id_, txt, t, top, fs=240, cor="y", fim=None, left=None, al="center"):
    """palavra gigante; cor y = amarelo com contorno, k = preta"""
    pos = f"left:{left}px;" if left is not None else "left:0;width:1080px;"
    els.append(f'<div class="big {cor}" id="{id_}" style="{pos}top:{top}px;font-size:{fs}px;text-align:{al}" data-layout-allow-occlusion>{txt}</div>')
    js.append(f'letras("#{id_}", {t});')
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, filter: "blur(14px)", duration: 0.14 }}, {fim - 0.14});')


def pill(id_, txt, t, top, left=80, cls="", fim=None, rot=0):
    els.append(f'<div class="pill {cls}" id="{id_}" style="left:{left}px;top:{top}px;transform:rotate({rot}deg)">{txt}</div>')
    js.append(f'pilula("#{id_}", {t}, {rot});')
    s(t, "mouse", 0.45)
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, scale: 0.8, duration: 0.12 }}, {fim - 0.12});')


def kick(id_, palavras, top, left=80, fim=None):
    """| palavras digitadas uma a uma (lista de (t, palavra))"""
    sp = "".join(f'<span id="{id_}{i}">{w} </span>' for i, (_, w) in enumerate(palavras))
    els.append(f'<div class="kick" id="{id_}" style="left:{left}px;top:{top}px"><b></b>{sp}</div>')
    js.append(f'tl.set("#{id_}", {{ opacity: 1 }}, {palavras[0][0]}); tl.fromTo("#{id_} b", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.15, immediateRender: false }}, {palavras[0][0]});')
    for i, (t, _) in enumerate(palavras):
        js.append(f'tipo("#{id_}{i}", {t});')
    s(palavras[0][0], "tecla", 0.16, min(1.5, palavras[-1][0] - palavras[0][0] + 0.35))
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.1 }}, {fim - 0.1});')


def anel(id_, t, left, top, w, h, fim=None, cor="k"):
    els.append(f'<svg class="ring {cor}" id="{id_}" viewBox="0 0 800 300" preserveAspectRatio="none" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px" data-layout-allow-occlusion>'
               '<path d="M150 60 C 330 0, 690 10, 770 120 C 830 220, 560 290, 360 288 C 150 286, 20 230, 30 150 C 40 80, 170 38, 330 30" /></svg>')
    js.append(f'tl.set("#{id_}", {{ opacity: 1 }}, {t}); tl.fromTo("#{id_} path", {{ strokeDashoffset: 2600 }}, {{ strokeDashoffset: 0, duration: 0.4, ease: "power2.out", immediateRender: false }}, {t});')
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.1 }}, {fim - 0.1});')


def foto(id_, src, alt, t, left, top, w, h, rot=0, pos="50% 50%", dirx=0, fim=None, z=6, som=True):
    els.append(f'<div class="phc" id="{id_}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;z-index:{z}"><img src="{src}" alt="{alt}" style="object-position:{pos}" /></div>')
    js.append(f'cartao("#{id_}", {t}, {rot}, {dirx}); flutua("#{id_}", {t + 0.45}, {fim or t + 6}, {rot});')
    if som: s(t - 0.05, ["sw7", "sw9"][len(sfx) % 2], 0.3)
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, duration: 0.1 }}, {fim - 0.1});')


def ucard(id_, inner, t, left, top, w, rot=0, fim=None, dirx=0, z=7, som=True, cls=""):
    els.append(f'<div class="uc {cls}" id="{id_}" style="left:{left}px;top:{top}px;width:{w}px;z-index:{z}"><div class="dots"><i></i><i></i><i></i></div>{inner}</div>')
    js.append(f'cartao("#{id_}", {t}, {rot}, {dirx}); flutua("#{id_}", {t + 0.45}, {fim or t + 6}, {rot});')
    if som: s(t - 0.05, "sw12", 0.35)
    if fim: js.append(f'tl.to("#{id_}", {{ opacity: 0, y: 30, duration: 0.14 }}, {fim - 0.14});')


SIMB = ["+", "×", "○", "□", "✦"]


def simbolos(a, b, n=7, zona=(60, 300, 1020, 1750), evita=None):
    """símbolos pequenos espalhados (como na referência), entram em sequência e somem no fim da cena"""
    for i in range(n):
        for _ in range(40):
            x, y = R.uniform(zona[0], zona[2]), R.uniform(zona[1], zona[3])
            x = R.uniform(28, 120) if i % 2 else R.uniform(950, 1030)   # só nas margens, nunca sobre texto
            if x > 820 and y < 330: continue  # mosca
            if evita and evita[0] < x < evita[2] and evita[1] < y < evita[3]: continue
            if 270 < x < 810 and 760 < y < 1480: continue  # rosto do apresentador
            break
        c = R.choice(SIMB)
        cor = "y" if i % 3 == 0 else "k"
        id_ = f"sb{len(els)}"
        els.append(f'<div class="sb {cor}" data-layout-ignore id="{id_}" style="left:{x:.0f}px;top:{y:.0f}px;font-size:{R.choice([40, 48, 56])}px">{c}</div>')
        t = a + 0.15 + i * 0.09
        js.append(f'tl.fromTo("#{id_}", {{ opacity: 0, scale: 0, rotation: -90 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "back.out(2.5)", immediateRender: false }}, {t:.2f});'
                  f'tl.to("#{id_}", {{ y: {R.choice([-40, -26, 26, 40])}, rotation: {R.choice([-60, 45, 90])}, duration: {b - t:.2f}, ease: "none" }}, {t + 0.3:.2f});'
                  f'tl.set("#{id_}", {{ opacity: 0 }}, {b});')


# ================= CENAS =================
# P0 — abertura (0–4.62): câmera começa colada e desfocada e se afasta
big("w-hugo", "HUGO", 0.06, 610, 270, "k", fim=0.64)
big("w-moura", "MOURA", 0.64, 610, 270, "y", fim=1.16)
s(0.06, "impC", 0.4); s(0.64, "hitA", 0.4)
pill("p-capaz", "SERÁ CAPAZ DE", 1.16, 520, fim=2.58)
kick("k-parar", [(1.16, "Hugo"), (1.48, "Moura")], 446, fim=2.58)
big("w-parar", "PARAR", 2.22, 610, 270, "y", fim=2.58)
anel("a-parar", 2.32, 120, 590, 840, 300, fim=2.58)
s(2.22, "hitB", 0.42)
big("w-cr7", "CR7", 2.62, 440, 470, "y", fim=4.62)
s(2.62, "impC", 0.45)
foto("f0-hugo", "assets/img/hugomoura1.jpg", "Hugo Moura", 2.9, 40, 1060, 290, 370, -8, "45% 30%", -1, fim=4.62)
foto("f0-cr7", "assets/img/cr7.jpg", "Cristiano Ronaldo", 3.15, 750, 1000, 290, 370, 7, "50% 15%", 1, fim=4.62)
pill("p-duv", "EU DUVIDO…", 3.9, 1500, 640, "y", fim=4.62, rot=-4)
simbolos(2.58, 4.62, 7, (40, 300, 1040, 1700), (200, 420, 880, 1000))

# C1 — o confronto (4.62–8.3)
foto("f1-hugo", "assets/img/hugomoura1.jpg", "Hugo Moura comemora gol pelo Al-Fayha", 4.72, 50, 760, 470, 620, -6, "45% 30%", -1, fim=8.3)
foto("f1-cr7", "assets/img/cr7.jpg", "Cristiano Ronaldo pelo Al-Nassr", 5.6, 560, 820, 470, 620, 5, "50% 12%", 1, fim=8.3)
big("w-x", "X", 6.2, 900, 300, "y", fim=8.3); s(6.2, "hitA", 0.38)
els[-1] = els[-1].replace('class="big y"', 'class="big y fr"')
pill("p-imag", "VOCÊ JÁ IMAGINOU", 6.62, 360, fim=8.3)
big("w-conf", "CONFRONTO?", 7.6, 440, 200, "k", fim=8.3)
anel("a-conf", 7.75, 40, 410, 1000, 270, fim=8.3)
simbolos(4.62, 8.3, 6, (40, 300, 1040, 1800), (40, 420, 1040, 700))

# R1 — cenário original (8.3–9.95)
pill("p-cola", "COLA AQUI", 8.36, 1380, 80, fim=9.95)
kick("k-cola", [(8.96, "que"), (9.02, "eu"), (9.12, "vou"), (9.22, "te"), (9.42, "explicar")], 1480, 84, fim=9.95)
els[-1] = els[-1].replace('class="kick"', 'class="kick w"')

# P1 — quarta-feira ao vivo + milésimo (9.95–19.45)
pill("p-nassr", "AL-NASSR <i></i> EM CAMPO", 10.08, 520, fim=14.92)
big("w-quarta", "QUARTA-FEIRA", 11.32, 650, 150, "y", fim=14.92); s(11.32, "hitB", 0.38)
ucard("u-live", '<div class="live"><i id="lv-dot"></i>AO VIVO</div><div class="ul">transmissão no</div><div class="uh">CANAL GOAT</div>',
      12.46, 640, 1130, 390, 5, fim=14.92, dirx=1)
js.append('tl.fromTo("#lv-dot", { opacity: 1 }, { opacity: 0.2, duration: 0.4, yoyo: true, repeat: 4, ease: "sine.inOut", immediateRender: false }, 12.9);')
ucard("u-play", '<div class="play"></div>', 13.26, 70, 1220, 230, -6, fim=14.92, dirx=-1)
simbolos(9.95, 14.92, 6, (40, 330, 1040, 1700), (120, 500, 960, 860))
kick("k-mil", [(15.26, "mais"), (15.54, "uma"), (15.66, "oportunidade"), (16.32, "de")], 446, fim=19.45)
pill("p-cris", "CRISTIANO RONALDO", 16.68, 520, fim=19.45)
ucard("u-chart", '<div class="ul">GOLS NA CARREIRA</div><div class="cnt" id="u-n">980</div><svg class="chart" viewBox="0 0 300 110"><path d="M6 100 L 70 78 L 120 86 L 180 48 L 230 56 L 292 10" /><path class="ar" d="M262 10 L 292 10 L 292 40" /></svg>',
      17.4, 60, 1120, 360, -5, fim=19.45, dirx=-1)
js.append('conta("#u-n", 17.6, 980, 989, 0.9);')
s(17.6, "hud2", 0.3)
big("w-mil", "MILÉSIMO", 18.56, 620, 220, "y", fim=19.45); s(18.56, "impC", 0.4)
anel("a-mil", 18.7, 70, 590, 940, 300, fim=19.45)
simbolos(14.92, 19.45, 6, (40, 330, 1040, 1750), (120, 500, 960, 900))

# C2 — Al-Fayha (19.45–26.6)
pill("p-lado", "DO OUTRO LADO", 19.5, 250, fim=26.6)
els.append('<div class="vc" id="v-fy" style="left:40px;top:620px;width:1000px;height:556px"><video class="clip" id="v-fayha" src="assets/video/fayha.mp4" data-start="19.45" data-media-start="0" data-duration="7.15" data-track-index="13" muted playsinline></video></div>')
js.append('cartao("#v-fy", 19.55, -2, 0); flutua("#v-fy", 20.0, 26.6, -2); tl.to("#v-fy", { opacity: 0, duration: 0.1 }, 26.5);')
s(19.5, "sw7", 0.3)
big("w-fayha", "AL-FAYHA", 21.38, 360, 210, "y", fim=26.6); s(21.38, "hitA", 0.38)
ucard("u-bras", '<div class="ul">o time com mais</div><div class="uh big2">BRASILEIROS</div><div class="ul">no elenco da Saudi Pro League</div>',
      22.86, 120, 1250, 840, 2, fim=26.6, dirx=1)
anel("a-bras", 23.4, 130, 1300, 830, 190, fim=26.6, cor="y")
simbolos(19.45, 26.6, 7, (40, 300, 1040, 1800), (40, 380, 1040, 1700))

# C3 — Carille (26.6–32.7)
foto("f-car", "assets/img/carille1.jpg", "Fábio Carille, técnico do Al-Fayha", 26.7, 150, 380, 780, 860, 3, "40% 40%", 1, fim=32.7)
kick("k-car", [(27.24, "contratado"), (27.38, "no"), (27.38, "início"), (27.84, "da temporada")], 1268, fim=32.7)
big("w-carille", "CARILLE", 29.12, 1420, 250, "k", fim=32.7); s(29.12, "hitB", 0.38)
pill("p-tec", "TÉCNICO", 29.64, 1335, 700, "y", fim=32.7, rot=-6)
pill("p-fabio", "FÁBIO", 28.8, 1335, 80, fim=32.7)
simbolos(26.6, 32.7, 6, (40, 300, 1040, 1800), (150, 380, 930, 1700))

# C4 — homens de confiança (32.7–36.35)
foto("f-tr-y", "assets/img/yago.jpg", "Yago Souza", 33.34, 30, 820, 340, 450, -9, "62% 40%", -1, fim=36.35)
foto("f-tr-l", "assets/img/lazaro4.jpg", "Lázaro", 33.7, 370, 760, 340, 450, 1, "50% 35%", 0, fim=36.35, z=7)
foto("f-tr-h", "assets/img/hugomoura2.jpg", "Hugo Moura", 34.08, 710, 840, 340, 450, 8, "52% 30%", 1, fim=36.35)
pill("p-hom", "HOMENS DE", 34.84, 380, fim=36.35)
big("w-conf2", "CONFIANÇA", 35.06, 460, 205, "y", fim=36.35); s(35.06, "impC", 0.36)
anel("a-conf2", 35.25, 40, 430, 1000, 270, fim=36.35)
ucard("u-tr", '<div class="ul">os brasileiros do Carille</div>', 35.6, 260, 1400, 560, -3, fim=36.35)
simbolos(32.7, 36.35, 6, (40, 300, 1040, 1800), (30, 380, 1050, 1500))

# C5 — Yago (36.35–41.55)
foto("f-yago", "assets/img/yago.jpg", "Yago Souza em campo pelo Al-Fayha", 36.4, 140, 330, 800, 900, -3, "60% 45%", -1, fim=41.55)
big("w-yago", "YAGO SOUZA", 36.6, 1300, 190, "k", fim=41.55); s(36.6, "hitA", 0.36)
ucard("u-ya1", '<div class="chip"><b>MEIA</b> · 20 ANOS</div>', 37.44, 80, 1530, 520, -2, fim=41.55, dirx=-1)
ucard("u-ya2", '<div class="chip">SÉRIE B PELO <b>AMÉRICA-MG</b></div>', 40.22, 380, 1660, 640, 2, fim=41.55, dirx=1)
simbolos(36.35, 41.55, 5, (40, 300, 1040, 1800), (120, 300, 960, 1800))

# C6 — Lázaro (41.55–48.9)
foto("f-laz", "assets/img/lazaro4.jpg", "Lázaro comemora gol pelo Al-Fayha", 41.6, 140, 330, 800, 900, 3, "50% 40%", 1, fim=45.95)
foto("f-laz2", "assets/img/lazaromvp.jpg", "Lázaro com o prêmio de melhor da partida", 45.82, 160, 320, 760, 920, -4, "50% 35%", -1, fim=48.9, z=8)
big("w-laz", "LÁZARO", 41.66, 1300, 250, "k", fim=48.9); s(41.66, "hitB", 0.36)
ucard("u-lz1", '<div class="chip">BASE DO <b>FLAMENGO</b></div>', 42.58, 80, 1560, 560, -2, fim=45.82, dirx=-1)
ucard("u-lz2", '<div class="chip">REFERÊNCIA NO <b>ATAQUE</b></div>', 44.44, 360, 1680, 640, 2, fim=45.82, dirx=1)
ucard("u-lz3", '<div class="ul">gols na temporada</div><div class="cnt" id="lz-n">0</div><div class="tag">VICE-ARTILHEIRO</div>', 46.1, 620, 960, 400, 5, fim=48.9, dirx=1, z=9)
js.append('conta("#lz-n", 47.96, 0, 4, 0.4);'); s(47.96, "hud8", 0.3)
simbolos(41.55, 48.9, 6, (40, 300, 1040, 1800), (120, 300, 960, 1800))

# P2 — o artilheiro (48.9–52.16)
kick("k-art", [(48.96, "e"), (49.24, "vice-artilheiro"), (50.34, "porque"), (50.68, "o")], 500, fim=52.16)
foto("f-p2", "assets/img/lazaro2.jpg", "Lázaro, vice-artilheiro do Al-Fayha", 49.3, 40, 1080, 280, 360, -7, "50% 30%", -1, fim=51.0)
pill("p-vice", "VICE", 49.5, 1400, 120, "y", fim=51.0, rot=-8)
big("w-art", "ARTILHEIRO", 51.0, 620, 200, "y", fim=52.16); s(51.0, "impC", 0.42)
anel("a-art", 51.15, 40, 590, 1000, 290, fim=52.16)
simbolos(48.9, 52.16, 5, (40, 330, 1040, 1700), (120, 450, 960, 900))

# C7 — Hugo Moura (52.16–61.1)
foto("f-hugo", "assets/img/hugomoura2.jpg", "Hugo Moura comemora gol pelo Al-Fayha", 52.2, 70, 380, 940, 780, -2, "52% 40%", -1, fim=57.6)
foto("f-hugo2", "assets/img/hugomoura1.jpg", "Hugo Moura aponta para o céu", 57.48, 90, 360, 900, 800, 3, "50% 35%", 1, fim=61.1, z=8)
big("w-hugo2", "HUGO MOURA", 52.6, 1240, 190, "k", fim=57.48); s(52.6, "hitA", 0.4)
pill("p-art", "ARTILHEIRO", 52.9, 1120, 620, "y", fim=57.48, rot=-6)
ucard("u-hu1", '<div class="chip">BASE DO <b>FLAMENGO</b></div>', 54.6, 80, 1490, 560, -2, fim=57.48, dirx=-1)
ucard("u-hu2", '<div class="chip">VEIO DO <b>VASCO</b></div>', 56.94, 420, 1610, 520, 2, fim=57.48, dirx=1)
kick("k-vida", [(57.48, "sem"), (57.84, "saber"), (58.26, "que"), (58.52, "viveria"), (59.04, "uma")], 1270, fim=61.1)
pill("p-vida", "VIDA DE", 59.3, 1350, 80, fim=61.1)
big("w-vida", "ARTILHEIRO", 60.0, 1440, 200, "y", fim=61.1); s(60.0, "impC", 0.38)
simbolos(52.16, 61.1, 7, (40, 300, 1040, 1800), (60, 330, 1040, 1800))

# C8 — 7 gols (61.1–65.92)
els.append('<div class="vc" id="v-gl" style="left:40px;top:380px;width:1000px;height:562px"><video class="clip" id="v-gol" src="assets/video/hugo-gol.mp4" data-start="61.1" data-media-start="0" data-duration="4.85" data-track-index="15" muted playsinline></video></div>')
js.append('cartao("#v-gl", 61.15, 2, 0); flutua("#v-gl", 61.6, 65.92, 2); tl.to("#v-gl", { opacity: 0, duration: 0.1 }, 65.82);')
s(61.1, "sw9", 0.3)
els.append('<div class="big y" id="w-7" style="left:70px;top:1010px;font-size:420px">0</div>')
js.append('tl.fromTo("#w-7", { opacity: 0, scale: 1.6, filter: "blur(16px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.25, ease: "power4.out", immediateRender: false }, 61.54); conta("#w-7", 61.54, 0, 7, 0.45); tl.to("#w-7", { opacity: 0, duration: 0.1 }, 65.82);')
s(61.54, "hud2", 0.32)
big("w-gols", "GOLS NA", 61.92, 1080, 130, "k", left=340, al="left", fim=65.92)
big("w-temp", "TEMPORADA", 62.32, 1205, 130, "k", left=340, al="left", fim=65.92)
pill("p-fora", "MUITOS DE FORA DA ÁREA", 64.38, 1520, 200, "y", fim=65.92, rot=-3)
simbolos(61.1, 65.92, 5, (40, 300, 1040, 1800), (40, 350, 1040, 1700))

# P3 — a missão (65.92–75.36)
pill("p-hugo3", "HUGO TERÁ A", 66.02, 520, fim=68.46)
big("w-missao", "MISSÃO", 66.66, 620, 270, "y", fim=68.46); s(66.66, "impC", 0.42)
anel("a-missao", 66.85, 110, 590, 860, 300, fim=68.46)
kick("k-parar2", [(66.94, "de"), (67.14, "parar"), (67.46, "Cristiano"), (68.06, "Ronaldo")], 1500, fim=68.46)
simbolos(65.92, 68.46, 5, (40, 330, 1040, 1700), (100, 420, 980, 920))
ucard("u-missao", '<div class="ttl">A MISSÃO DO HUGO</div><div class="it" id="m1"><span class="ck">✓</span>MARCAÇÃO NO MEIO-CAMPO</div><div class="it" id="m2"><span class="ck">✓</span>APARECER NO ATAQUE</div>',
      68.6, 70, 1300, 940, -2, fim=75.36, dirx=-1)
js.append('item("#m1", 69.88); item("#m2", 72.98);'); s(69.88, "ui", 0.35); s(72.98, "ui", 0.35)
pill("p-gol", "E O GOLZINHO?", 74.2, 1090, 715, "y", fim=75.36, rot=-7)
kick("k-tanto", [(69.48, "tanto"), (69.68, "na")], 1215, fim=71.0)
simbolos(68.46, 75.36, 6, (40, 330, 1040, 1250), (150, 600, 930, 1300))

# R2 — pergunta sobre o cenário original (75.36–78.9)
ucard("u-q", '<div class="ul">será que o volante brasileiro</div><div class="uh big3" id="q2">SE SAI BEM?</div>', 75.4, 70, 1330, 940, -2, fim=78.9)
js.append('tl.fromTo("#q2", { opacity: 0, x: -60, filter: "blur(12px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }, 76.96);')
anel("a-q", 77.25, 100, 1420, 860, 220, fim=78.9, cor="y")
s(76.96, "hitB", 0.32)

# C9 — Cristiano (78.9–81.3)
foto("f-cr", "assets/img/cr7.jpg", "Cristiano Ronaldo pelo Al-Nassr", 78.95, 190, 330, 700, 900, 3, "45% 18%", 1, fim=81.3)
pill("p-cr", "OU O CR7 MARCA", 79.0, 1310, 80, fim=81.3)
big("w-990q", "O GOL 990?", 80.5, 1400, 180, "y", fim=81.3); s(80.5, "hitA", 0.36)
simbolos(78.9, 81.3, 5, (40, 300, 1040, 1800), (150, 300, 930, 1700))

# P4 — 990 + contagem (81.3–85.0)
kick("k-990", [(81.32, "gol"), (81.38, "de"), (81.42, "número")], 446, fim=82.82)
big("w-990", "990", 81.38, 520, 450, "y", fim=82.82); s(81.38, "impC", 0.45)
anel("a-990", 81.55, 150, 540, 780, 400, fim=82.82)
pill("p-cont", "CONTAGEM REGRESSIVA", 82.9, 520, fim=85.0)
ucard("u-cont", '<div class="ul">rumo ao milésimo</div><div class="bar"><div id="bar2"></div></div><div class="bl"><span><b>990</b> GOLS</span><span>FALTAM <b>10</b></span></div>',
      83.0, 70, 1300, 940, 2, fim=85.0, dirx=1)
js.append('tl.fromTo("#bar2", { width: "0%" }, { width: "99%", duration: 0.9, ease: "power3.out", immediateRender: false }, 83.2);'); s(83.2, "hud8", 0.3)
simbolos(81.3, 85.0, 6, (40, 330, 1040, 1250), (100, 420, 980, 920))

# P5 — chamada (85.0–91.4): como o "COMMENT PROJECT" da referência, com caixa de comentário digitando
big("w-siga", "SIGA O", 85.02, 380, 190, "k", fim=91.4); s(85.02, "hitB", 0.36)
big("w-goat", "CANAL GOAT", 85.48, 570, 168, "y", fim=91.4); s(85.48, "impC", 0.36)
anel("a-goat", 85.7, 30, 530, 1020, 260, fim=91.4)
els.append('<div class="cbox" id="cbox"><img src="assets/img/mosca-goat.png" alt="" class="av" /><span id="ctx"></span><i class="cur"></i><div class="send">➤</div></div>')
js.append('tl.fromTo("#cbox", { opacity: 0, y: 80, scale: 0.9, filter: "blur(10px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.32, ease: "back.out(1.6)", immediateRender: false }, 85.76);'
          'digita("#ctx", "@canalgoatbr", 86.1, 1.0); tl.to("#cbox", { opacity: 0, y: 40, duration: 0.14 }, 91.26);'
          'tl.fromTo("#cbox .send", { scale: 1 }, { scale: 0.8, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, 87.3);')
s(85.7, "sw12", 0.35); s(86.1, "tecla", 0.2, 1.1); s(87.3, "mouse", 0.5)
els.append('<div class="bub" id="bub1">em todas as redes sociais <span class="ok">✓</span></div>')
js.append('tl.fromTo("#bub1", { opacity: 0, y: 30, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "back.out(2)", immediateRender: false }, 87.4); tl.to("#bub1", { opacity: 0, duration: 0.12 }, 91.26);')
s(87.4, "ui", 0.35)
pill("p-tudo", "TUDO SOBRE O CR7", 88.84, 1380, 600, "y", fim=91.4, rot=-5)
simbolos(85.0, 91.4, 7, (40, 330, 1040, 1700), (20, 380, 1060, 820))

# P6 — fechamento (91.4–94.81)
kick("k-fim", [(91.4, "o"), (91.58, "GOAT"), (91.94, "é"), (92.32, "a"), (92.6, "verdadeira")], 446)
big("w-casa", "CASA", 93.28, 560, 330, "y"); s(93.28, "impC", 0.45)
pill("p-saud", "DO FUTEBOL SAUDITA", 93.64, 1520, 240, "", rot=-3)
anel("a-casa", 93.45, 170, 560, 740, 360)
simbolos(91.4, 94.81, 7, (40, 330, 1040, 1750), (150, 450, 930, 960))

# ---------------- montagem ----------------
cut_tags = "\n".join(
    f'<video id="pc{i}" class="clip pc" src="assets/cut/p{i}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 3)}" data-track-index="{6 + i}" data-layout-allow-occlusion muted playsinline></video>'
    for i, (a, b) in enumerate(PJ))
audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}-{f}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 6}" data-volume="{v}"></audio>'
    for i, (t, f, d, v) in enumerate(sorted(sfx)))
zoom_js = "\n".join(f'tl.to("#cam", {{ scale: {Z[(i + 1) % 2]}, duration: 0.5, ease: "power2.out" }}, {c});' for i, c in enumerate(CUTS))
modo_js = []
for i, (t, m) in enumerate(MODOS):
    modo_js.append(f'tl.set("#pres", {{ opacity: {1 if m == "r" else 0} }}, {t}); tl.set("#pg", {{ opacity: {1 if m == "p" else 0} }}, {t}); '
                   f'tl.set("#studio", {{ opacity: {0 if m == "r" else 1} }}, {t}); tl.set("#logo2", {{ opacity: {0 if m == "r" else 1} }}, {t}); tl.set("#disc", {{ opacity: {1 if m == "p" else 0} }}, {t});')
blur_js = "\n".join(f'troca({t});' for t in BLUR)

CSS = open("estilo.css", encoding="utf-8").read()
JS = open("anim.js", encoding="utf-8").read()
html = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="world">
    <div id="studio"></div>
    <div id="disc"></div>
    <div id="cam">
      <video id="pres" class="clip" src="assets/video/base.mp4" data-start="0" data-duration="{D}" data-track-index="0" data-has-audio="true" playsinline></video>
      <div id="words">{''.join(e for e in els if ('class="big' in e or 'class="ring' in e) and ' fr"' not in e)}</div>
      <div id="pg">
{cut_tags}
      </div>
    </div>
    <div id="front">{''.join(e for e in els if not ('class="big' in e or 'class="ring' in e) or ' fr"' in e)}</div>
  </div>
  <img id="logo" class="clip" data-layout-ignore src="assets/img/mosca-goat.png" data-start="0" data-duration="{D}" data-track-index="3" alt="Canal GOAT" />
  <img id="logo2" class="clip" data-layout-ignore src="assets/img/mosca-goat-preta.png" data-start="0" data-duration="{D}" data-track-index="4" alt="Canal GOAT" />
  <div id="grain" class="clip" data-start="0" data-duration="{D}" data-track-index="11"><img id="grain-img" src="assets/img/grain.png" alt="" /></div>
{audio_tags}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{JS}
tl.set("#cam", {{ scale: 1 }}, 0);
{zoom_js}
{chr(10).join(modo_js)}
// abertura: câmera colada e desfocada que se afasta (como a referência)
tl.fromTo("#world", {{ scale: 1.45, filter: "blur(22px)" }}, {{ scale: 1, filter: "blur(0px)", duration: 0.5, ease: "power3.out", immediateRender: false }}, 0);
{blur_js}
{chr(10).join(js)}
tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: Math.max(0, Math.floor({D} / 0.4) - 1) }}, 0);
tl.set({{}}, {{}}, {D});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos,", len(els), "elementos")
