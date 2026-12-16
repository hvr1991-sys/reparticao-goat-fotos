"""Gera index.html do vídeo "Hugo Moura x Cristiano Ronaldo" (Henrique Veiga, Al-Fayha x Al-Nassr).
Tempos na linha do tempo do vídeo já sem pausas (assets/video/base.mp4, ver montar.py e dados/fala.words.json).
Estilo (ajuste 2, v3): referência nova do dono (Reel de motion "kinetic"): palavras pequenas digitadas uma a uma +
palavra-chave grande, explosão de pixels, traço à mão, câmera que se afasta e cartões flutuando com sombra,
trocas de tela por mosaico de pixels. Tudo nas cores e fontes do GOAT.
Rodar: python3 gerar.py"""
import json, random

D = 94.81
CUTS = [t for _, _, t in json.load(open("dados/mapa.json"))["seg"]][1:]
Z = [1.0, 1.08]  # zoom alternado a cada emenda (parece troca de câmera)

# Ganchos sobre o apresentador (uma palavra por vez, atrás do recorte, fundo do próprio vídeo desfocado)
# (janela a, b, [(t, texto, classe, tamanho)])
GANCHOS = [
    (0.0, 4.45, [(0.06, "HUGO", "w", 270, "slam"), (0.64, "MOURA", "w", 270, "slide"), (2.22, "PARAR", "w", 270, "drop"), (2.58, "CR7", "n", 470, "stretch")]),
    (50.85, 52.16, [(51.0, "ARTILHEIRO", "w", 205, "slide")]),
    (66.4, 68.4, [(66.66, "MISSÃO", "w", 260, "drop")]),
    (81.2, 82.85, [(81.38, "990", "n", 470, "stretch")]),
]

# palavras pequenas ditas junto do gancho: (gancho, top, [(t, palavra)])
KICK = [
    (0, 300, [(1.2, "SERÁ"), (1.5, "CAPAZ"), (2.0, "DE")]),
    (1, 650, [(51.4, "MESMO"), (51.7, "É")]),
    (2, 330, [(66.4, "TERÁ"), (66.55, "A")]),
    (3, 120, [(81.4, "GOL"), (81.55, "DE"), (81.7, "NÚMERO")]),
]
ANEL = {"g03": (150, 180, 780, 520), "g30": (150, 180, 780, 520)}  # traço à mão em volta da palavra (left, top, w, h)

sfx = []  # (t, arquivo, duração, volume)
DUR = {"pix1": 0.7, "pix2": 0.7, "pix3": 0.7, "fclick2": 0.35, "fclick4": 0.35, "fclick6": 0.35, "hud2": 0.6, "hud8": 0.6, "lente": 0.8, "hitA": 1.5, "hitB": 1.5, "swipe": 0.5, "swipe2": 0.7, "swipe3": 0.9, "click": 0.4, "ui": 0.45, "shutter": 0.35, "hud": 0.9, "zoom": 0.45}


def s(t, f, v=0.4):
    sfx.append((round(t, 2), f, DUR[f], v))


k = 0
for a, b, ws in GANCHOS:
    for t, *_ in ws:
        s(t, ["hitA", "hitB"][k % 2], 0.5); k += 1

# trocas de tela por mosaico de pixels (som digital, alternando) e câmera que se afasta (lente)
PIX = [19.45, 26.6, 36.35, 41.55, 48.9, 52.16, 61.1, 65.92, 78.9, 81.3]
for i, t in enumerate(PIX):
    s(t - 0.3, ["pix1", "pix2", "pix3"][i % 3], 0.8)
for t in (4.62, 32.7):
    s(t, "lente", 0.45)
for t in (7.9, 35.9):  # câmera volta
    s(t, "lente", 0.3)
# cartões flutuando (polaroids)
for t in (4.75, 5.6, 33.34, 33.7, 34.08):
    s(t, "shutter", 0.35)
# palavras pequenas digitadas (kickers) e títulos palavra a palavra
k2 = 0
for g, top, ws in KICK:
    for t, _ in ws:
        s(t, ["fclick2", "fclick4", "fclick6"][k2 % 3], 0.22); k2 += 1
for i, t in enumerate([6.9, 7.6, 10.0, 11.32, 13.26, 15.0, 21.38, 22.86, 28.8, 30.4, 34.84, 36.4, 37.44, 40.22, 41.66,
                       42.58, 53.32, 54.6, 56.94, 58.52, 61.92, 63.84, 68.7, 69.88, 72.98, 75.36, 76.96, 80.9,
                       82.9, 85.02, 85.5, 86.3, 88.84, 91.4]):
    s(t, ["fclick4", "ui", "fclick2", "click"][i % 4], 0.3)
for t in (29.64, 46.1, 52.6, 60.0, 74.2, 64.38):  # selos inclinados
    s(t, "zoom", 0.4)
for i, t in enumerate((15.3, 47.96, 61.54, 83.0)):  # contadores e barras
    s(t, ["hud2", "hud8"][i % 2], 0.3)
s(57.48, "swipe", 0.25)  # troca de foto do Hugo
s(45.82, "swipe2", 0.25)  # troca de foto do Lázaro
s(93.28, "hitB", 0.45)   # casa do futebol saudita

cut_tags = "\n".join(
    f'<video id="cut-{i:02d}" class="clip" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 2)}" data-track-index="{6 + i}" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:3"></video>'
    for i, (a, b, _) in enumerate(GANCHOS))
word_tags, word_js = [], []
for gi, (a, b, ws) in enumerate(GANCHOS):
    for wi, (t, txt, cls, fs, est) in enumerate(ws):
        wid = f"g{gi}{wi}"
        word_tags.append(f'<div class="gw {cls}" id="{wid}" style="font-size:{fs}px" data-layout-allow-occlusion>{txt}</div>')
        end = ws[wi + 1][0] if wi + 1 < len(ws) else b - 0.05
        word_js.append(f'gancho("#{wid}", {t}, {round(end, 2)}, "{est}", {(-1) ** wi});')
        word_js.append(f'burst("#bG", {t}, {565 if cls == "w" else 440});')
        if wid in ANEL:
            l, tp, w_, h_ = ANEL[wid]
            word_tags.append(f'<svg class="hand ring" id="r-{wid}" viewBox="0 0 780 520" style="left:{l}px;top:{tp}px;width:{w_}px;height:{h_}px;z-index:2" data-layout-allow-occlusion><path d="M120 120 C 260 30, 600 40, 700 170 C 790 300, 600 470, 360 480 C 120 490, 20 370, 60 240 C 90 150, 200 90, 330 80" /></svg>')
            word_js.append(f'tl.set("#r-{wid}", {{ opacity: 1 }}, {t + 0.12}); tl.fromTo("#r-{wid} path", {{ strokeDashoffset: 5000 }}, {{ strokeDashoffset: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, {t + 0.12}); tl.to("#r-{wid}", {{ opacity: 0, duration: 0.1 }}, {round(end, 2)});')
    word_js.append(f'retrato({a}, {b}, "#blur0", 0.5, 0.45);' if gi == 0 else f'retrato({a}, {b});')
for g, top, ws in KICK:
    a, b, _ = GANCHOS[g]
    end = 2.55 if g == 0 else round(b - 0.05, 2)
    spans = "".join(f'<span id="k{g}{i}">{w}</span> ' for i, (_, w) in enumerate(ws))
    word_tags.append(f'<div class="kk" id="kk{g}" style="top:{top}px" data-layout-allow-occlusion>{spans}</div>')
    word_js.append(f'tl.set("#kk{g}", {{ opacity: 1 }}, {ws[0][0]}); tl.to("#kk{g}", {{ opacity: 0, duration: 0.08 }}, {end});')
    for i, (t, _) in enumerate(ws):
        word_js.append(f'tipo("#k{g}{i}", {t});')
audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}-{f}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 5}" data-volume="{v}"></audio>'
    for i, (t, f, d, v) in enumerate(sorted(sfx)))

zoom_js = [f'tl.to("#cam", {{ scale: {Z[(i + 1) % 2]}, duration: 0.5, ease: "power2.out" }}, {c});' for i, c in enumerate(CUTS)]

R = random.Random(7)
MOS = "".join(f'<i class="{'k' if R.random() < 0.22 else ''}"></i>' for _ in range(12 * 22))
def estilhacos():
    out = []
    for i in range(18):  # só nas bordas de cima e de baixo da palavra, nunca sobre ela
        z = R.choice([26, 34, 44, 56])
        x = R.uniform(40, 1040 - z)
        y = R.uniform(-260, -150) if i % 2 else R.uniform(150, 260 - z)
        out.append(f'<i style="left:{x:.0f}px;top:{y:.0f}px;width:{z}px;height:{z}px"></i>')
    return "".join(out)
BG, BT = estilhacos(), estilhacos()

# traço à mão (SVG): sublinhado ondulado e seta curva
SUB = '<svg class="hand" viewBox="0 0 600 40" style="{st}"><path d="M6 26 C 120 8, 240 34, 360 18 S 540 12, 594 22" /></svg>'
SETA = '<svg class="hand" viewBox="0 0 220 160" style="{st}"><path d="M10 20 C 90 10, 170 50, 180 130" /><path d="M150 108 L 181 134 L 200 98" /></svg>'

html = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
@font-face {{ font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }}
@font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
@font-face {{ font-family: "Six Caps"; src: url("assets/fonts/SixCaps.woff2") format("woff2"); }}
@font-face {{ font-family: "Caveat"; font-weight: 700; src: url("assets/fonts/Caveat-700-latin.woff2") format("woff2"); }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
#cam {{ position: absolute; inset: 0; transform-origin: 50% 36%; }}
#pres {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }}
#blur {{ position: absolute; inset: -40px; z-index: 1; opacity: 0; backdrop-filter: blur(12px) brightness(.84); -webkit-backdrop-filter: blur(12px) brightness(.84); }}
#blur0 {{ position: absolute; inset: -40px; z-index: 1; opacity: 0; backdrop-filter: blur(6px) brightness(.92); -webkit-backdrop-filter: blur(6px) brightness(.92); }}
.gw {{ position: absolute; left: 0; width: 1080px; text-align: center; z-index: 2; opacity: 0; color: #ffd318; white-space: nowrap; line-height: 1;
  -webkit-text-stroke: 7px #0b0b0b; paint-order: stroke fill; text-shadow: 0 10px 34px rgba(0,0,0,.5); }}
.gw.w {{ top: 430px; letter-spacing: .01em; }}
.gw.n {{ top: 205px; font-family: "Six Caps"; font-weight: 400; -webkit-text-stroke: 9px #0b0b0b; }}
.kk {{ position: absolute; left: 0; width: 1080px; text-align: center; z-index: 2; opacity: 0; font-weight: 500; font-size: 82px; color: #fff; letter-spacing: .05em; white-space: nowrap;
  -webkit-text-stroke: 5px #0b0b0b; paint-order: stroke fill; text-shadow: 0 6px 20px rgba(0,0,0,.5); }}
.kk span {{ display: inline-block; opacity: 0; }}
svg.ring {{ position: absolute; stroke-width: 11; opacity: 0; }}
svg.ring path {{ stroke-dasharray: 5000; stroke-dashoffset: 5000; }}
#shell {{ position: absolute; inset: 0; transform-origin: 50% 100%; overflow: hidden; z-index: 0; }}
#mos {{ position: absolute; inset: 0; z-index: 44; pointer-events: none; display: grid; grid-template-columns: repeat(12, 90px); grid-auto-rows: 90px; }}
#mos i {{ display: block; width: 90px; height: 90px; background: #ffd318; transform: scale(0); }}
#mos i.k {{ background: #0b0b0b; }}
.burst {{ position: absolute; left: 0; top: 0; width: 1080px; height: 0; pointer-events: none; }}
.burst i {{ position: absolute; background: #ffd318; opacity: 0; box-shadow: 0 0 0 3px #0b0b0b; }}
.tela.zo {{ background: transparent; }}
#flash {{ position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; pointer-events: none; }}
#vig {{ position: absolute; inset: 0; z-index: 5; pointer-events: none; background: radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,.35) 100%); }}

/* telas cheias: entram e saem com cortina de borda marcada (friso amarelo) */
.tela {{ position: absolute; inset: 0; overflow: hidden; clip-path: inset(100% 0 0 0); background: #0b0b0b; }}
.tela .ph {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.tela .sh {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0) 42%, rgba(0,0,0,.88) 100%); }}
.tela .bgv {{ position: absolute; left: -60px; top: -60px; width: 1200px; height: 2040px; object-fit: cover; filter: blur(34px) brightness(.42) saturate(.9); }}
#frisoV {{ position: absolute; top: 0; height: 1920px; width: 18px; left: 0; transform: translateX(1080px); background: #ffd318; z-index: 45; box-shadow: 0 0 0 4px #0b0b0b; }}
#iris {{ position: absolute; left: 540px; top: 960px; width: 0; height: 0; border-radius: 50%; border: 18px solid #ffd318; box-shadow: 0 0 0 4px #0b0b0b, inset 0 0 0 4px #0b0b0b; transform: translate(-50%, -50%); z-index: 45; opacity: 0; }}
#friso {{ position: absolute; left: 0; width: 1080px; height: 18px; top: 0; transform: translateY(1920px); background: #ffd318; z-index: 45; box-shadow: 0 0 0 4px #0b0b0b; }}

/* títulos empilhados (linha branca + palavra-chave amarela) */
.l1, .l2, .l3 {{ position: absolute; left: 70px; white-space: nowrap; line-height: .92; opacity: 0; }}
.l1 {{ color: #fff; font-size: 96px; }}
.l2 {{ color: #ffd318; font-size: 190px; }}
.l3 {{ color: #fff; font-size: 66px; font-weight: 500; letter-spacing: .02em; }}
.stamp {{ position: absolute; font-size: 74px; color: #0b0b0b; background: #ffd318; padding: 12px 28px 4px; transform: rotate(-6deg); opacity: 0; box-shadow: 0 10px 30px rgba(0,0,0,.45); white-space: nowrap; }}
.chip {{ position: absolute; left: 70px; display: inline-block; background: rgba(11,11,11,.92); color: #fff; font-size: 60px; line-height: 1; padding: 14px 26px 8px; border-left: 10px solid #ffd318; opacity: 0; white-space: nowrap; }}
.chip b {{ color: #ffd318; }}
.hw {{ position: absolute; font-family: "Caveat"; font-weight: 700; text-transform: none; color: #fff; opacity: 0; white-space: nowrap; }}
svg.hand {{ position: absolute; fill: none; stroke: #ffd318; stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; overflow: visible; }}
svg.hand path {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; }}
svg.hand.w {{ stroke: #fff; }}

/* polaroids tremidas */
.pol {{ position: absolute; background: #f4f1ea; padding: 18px 18px 86px; box-shadow: 0 24px 50px rgba(0,0,0,.6); opacity: 0; }}
.pol img {{ display: block; object-fit: cover; }}
.pol .cap {{ position: absolute; left: 0; right: 0; bottom: 14px; text-align: center; font-family: "Caveat"; font-weight: 700; text-transform: none; color: #111; font-size: 58px; line-height: 1; }}
.vs {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: "Six Caps"; font-weight: 400; color: #ffd318; font-size: 330px; line-height: 1; opacity: 0; -webkit-text-stroke: 8px #0b0b0b; paint-order: stroke fill; }}

/* cartão de vídeo arredondado */
.vcard {{ position: absolute; left: 40px; width: 1000px; border-radius: 30px; overflow: hidden; border: 6px solid #fff; box-shadow: 0 30px 60px rgba(0,0,0,.6); opacity: 0; }}
.vcard video {{ display: block; width: 100%; height: 100%; object-fit: cover; }}

/* cartões na metade de baixo (abaixo do queixo) */
.card {{ position: absolute; left: 60px; width: 960px; z-index: 12; opacity: 0; }}
.ttl {{ display: inline-block; background: #ffd318; color: #0b0b0b; font-size: 58px; line-height: 1; padding: 12px 24px 6px; margin-bottom: 14px; }}
.row {{ display: flex; align-items: center; gap: 26px; background: rgba(11,11,11,.9); border-left: 10px solid #ffd318; margin-bottom: 12px; padding: 8px 28px; opacity: 0; }}
.row .num {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 84px; color: #ffd318; min-width: 70px; text-align: center; line-height: 1.05; }}
.row .lb {{ font-size: 62px; color: #fff; line-height: 1.05; }}
.live {{ display: inline-flex; align-items: center; gap: 18px; background: #0b0b0b; color: #fff; font-size: 60px; line-height: 1; padding: 14px 28px 8px; border: 4px solid #ffd318; opacity: 0; }}
.live i {{ width: 30px; height: 30px; border-radius: 50%; background: #ff3b30; display: inline-block; margin-top: -6px; }}
.bar {{ height: 46px; background: rgba(255,255,255,.18); margin-top: 10px; }}
.bar div {{ height: 100%; width: 0%; background: #ffd318; }}
.barlb {{ display: flex; justify-content: space-between; font-size: 68px; color: #fff; margin-top: 8px; text-shadow: 0 4px 16px rgba(0,0,0,.6); }}
.barlb b {{ color: #ffd318; }}
.fc {{ position: absolute; left: 60px; z-index: 12; opacity: 0; background: rgba(24,24,24,.94); border-radius: 22px; box-shadow: 0 16px 40px rgba(0,0,0,.45); padding: 14px 26px 16px; }}
.fc .lb {{ font-size: 32px; letter-spacing: .12em; color: rgba(255,255,255,.7); line-height: 1; }}
.fc .nm {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 120px; color: #fff; line-height: 1; margin-top: 4px; }}
.fc .tg {{ display: inline-block; font-size: 30px; color: #0b0b0b; background: #ffd318; border-radius: 8px; padding: 5px 10px 1px; }}
#q1, #q2 {{ -webkit-text-stroke: 8px #0b0b0b; paint-order: stroke fill; text-shadow: 0 6px 24px rgba(0,0,0,.6); }}
.barlb {{ -webkit-text-stroke: 6px #0b0b0b; paint-order: stroke fill; }}
#fim {{ position: absolute; left: 0; width: 1080px; top: 1290px; text-align: center; z-index: 12; opacity: 0; }}
#fim .a {{ display: inline-block; font-size: 64px; color: #fff; background: rgba(11,11,11,.92); padding: 12px 30px 6px; }}
#fim .b {{ display: block; margin: 12px auto 0; width: 900px; font-size: 120px; line-height: .95; color: #0b0b0b; background: #ffd318; padding: 20px 20px 10px; }}
#cta {{ position: absolute; left: 0; width: 1080px; top: 1270px; text-align: center; z-index: 12; opacity: 0; }}
#cta .a {{ display: inline-block; font-size: 66px; color: #fff; background: rgba(11,11,11,.92); padding: 12px 30px 6px; }}
#cta .h {{ display: block; margin: 14px auto 0; width: 860px; font-family: "Barlow Semi Condensed"; font-weight: 800; text-transform: none; font-size: 112px; line-height: 1; color: #0b0b0b; background: #ffd318; padding: 22px 10px 14px; border-radius: 18px; opacity: 0; }}
#cta .c {{ display: inline-block; margin-top: 16px; font-size: 54px; color: #fff; background: rgba(11,11,11,.92); padding: 10px 24px 4px; border-bottom: 6px solid #ffd318; opacity: 0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="shell">
  <div id="cam">
    <div class="burst" id="bG" style="z-index:2">{BG}</div>
    <video id="pres" class="clip" src="assets/video/base.mp4" data-start="0" data-duration="{D}" data-track-index="0" data-has-audio="true" playsinline></video>
    <div id="blur"></div><div id="blur0"></div>
    {''.join(word_tags)}
    {cut_tags}
  </div>
  <div id="vig"></div>
  </div>

  <!-- cartões sobre o apresentador -->
  <div class="card" id="c-live" style="top:1300px">
    <div class="ttl" id="lv-t">QUARTA-FEIRA</div>
    <div class="row" id="lv-r"><span class="lb">AL-NASSR <b style="color:#ffd318">x</b> AL-FAYHA</span></div>
    <div class="live" id="lv-c"><i id="lv-dot"></i>AO VIVO NO GOAT</div>
  </div>
  <div class="card" id="c-bar" style="top:1320px">
    <div class="ttl">RUMO AO MILÉSIMO</div>
    <div class="bar"><div id="bar1"></div></div>
    <div class="barlb"><span><b id="bar1n">0</b> GOLS</span><span>FALTAM <b>11</b></span></div>
  </div>
  <div class="card" id="c-missao" style="top:1290px">
    <div class="ttl">A MISSÃO DO HUGO</div>
    <div class="row" id="m1"><span class="num">1</span><span class="lb">MARCAÇÃO NO MEIO-CAMPO</span></div>
    <div class="row" id="m2"><span class="num">2</span><span class="lb">APARECER NO ATAQUE</span></div>
    <div class="stamp" id="m-gol" style="right:10px;top:330px;font-size:70px">E O GOLZINHO?</div>
  </div>
  <div class="card" id="c-q" style="top:1280px;height:420px">
    <div class="l1" id="q1" style="left:0;top:0">SERÁ QUE O VOLANTE</div>
    <div class="l2" id="q2" style="left:0;top:96px;font-size:170px">SE SAI BEM?</div>
    {SUB.format(st="left:0;top:262px;width:640px;height:44px").replace('class="hand"', 'class="hand" id="q-sub"')}
  </div>
  <div class="card" id="c-990" style="top:1320px">
    <div class="ttl">CONTAGEM REGRESSIVA</div>
    <div class="bar"><div id="bar2"></div></div>
    <div class="barlb"><span><b>990</b> GOLS</span><span>FALTAM <b>10</b></span></div>
  </div>
  <div id="cta">
    <span class="a">SIGA O GOAT</span>
    <span class="h" id="cta-h">@canalgoatbr</span>
    <span class="c" id="cta-c">EM TODAS AS REDES · TUDO SOBRE O <b style="color:#ffd318">CR7</b></span>
  </div>
  <div id="fim"><span class="a">O GOAT É A VERDADEIRA</span><span class="b">CASA DO FUTEBOL SAUDITA</span></div>

  <!-- T1: o confronto (polaroids) -->
  <div class="tela zo" id="t-vs" style="z-index:20">
    <div class="l1" id="vs1" style="top:300px">VOCÊ JÁ IMAGINOU</div>
    <div class="l2" id="vs2" style="top:395px;font-size:132px">ESSE CONFRONTO?</div>
    {SUB.format(st="left:70px;top:535px;width:760px;height:50px").replace('class="hand"', 'class="hand" id="vs-sub"')}
    <div class="pol" id="pol-h" style="left:40px;top:640px;transform:rotate(-7deg);padding:14px 14px 70px"><img src="assets/img/hugomoura1.jpg" alt="Hugo Moura comemora gol pelo Al-Fayha" style="width:320px;height:400px;object-position:50% 30%" /><div class="cap" style="font-size:50px">Hugo Moura</div></div>
    <div class="pol" id="pol-c" style="left:692px;top:680px;transform:rotate(6deg);padding:14px 14px 70px"><img src="assets/img/cr7.jpg" alt="Cristiano Ronaldo pelo Al-Nassr" style="width:320px;height:400px;object-position:50% 12%" /><div class="cap" style="font-size:50px">Cristiano Ronaldo</div></div>
    <div class="vs" id="vs-x" style="top:640px;font-size:300px">X</div>
  </div>

  <!-- T2: Al-Fayha (cartão de vídeo) -->
  <div class="tela" id="t-fayha" style="z-index:21">
    <video class="clip bgv" id="v-fayha-bg" src="assets/video/fayha.mp4" data-start="19.45" data-media-start="0" data-duration="7.15" data-track-index="12" muted playsinline></video>
    <div class="l1" id="fy1" style="top:330px">DO OUTRO LADO,</div>
    <div class="l2" id="fy2" style="top:420px;font-size:200px">AL-FAYHA</div>
    <div class="vcard" id="fy-card" style="top:660px;height:556px"><video class="clip" id="v-fayha" src="assets/video/fayha.mp4" data-start="19.45" data-media-start="0" data-duration="7.15" data-track-index="13" muted playsinline></video></div>
    <div class="l1" id="fy3" style="top:1290px">O TIME COM MAIS</div>
    <div class="l2" id="fy4" style="top:1385px;font-size:150px">BRASILEIROS</div>
    <div class="l3" id="fy5" style="top:1540px">NO ELENCO DA SAUDI PRO LEAGUE</div>
    {SETA.format(st="left:800px;top:1250px;width:200px;height:150px;transform:scaleY(-1)").replace('class="hand"', 'class="hand w" id="fy-seta"')}
  </div>

  <!-- T3: Carille -->
  <div class="tela" id="t-car" style="z-index:22">
    <img class="ph" id="car-img" src="assets/img/carille1.jpg" alt="Fábio Carille, técnico do Al-Fayha" style="object-position:38% 50%" /><div class="sh"></div>
    <div class="l1" id="car1" style="top:1330px;font-size:120px">FÁBIO</div>
    <div class="l2" id="car2" style="top:1440px;font-size:230px">CARILLE</div>
    <div class="stamp" id="car-st" style="left:600px;top:1300px">TÉCNICO</div>
  </div>

  <!-- T4: homens de confiança -->
  <div class="tela zo" id="t-trio" style="z-index:23">
    <div class="l1" id="tr1" style="top:300px">HOMENS DE</div>
    <div class="l2" id="tr2" style="top:390px">CONFIANÇA</div>
    <div class="hw" id="tr-hw" style="left:400px;top:600px;font-size:66px">os brasileiros do Carille</div>
    <div class="pol" id="pol-y" style="left:14px;top:930px;transform:rotate(-8deg);padding:12px 12px 62px"><img src="assets/img/yago.jpg" alt="Yago Souza" style="width:250px;height:320px;object-position:62% 40%" /><div class="cap" style="font-size:44px">Yago</div></div>
    <div class="pol" id="pol-l" style="left:90px;top:610px;transform:rotate(3deg);padding:12px 12px 62px"><img src="assets/img/lazaro4.jpg" alt="Lázaro" style="width:250px;height:320px;object-position:50% 35%" /><div class="cap" style="font-size:44px">Lázaro</div></div>
    <div class="pol" id="pol-m" style="left:790px;top:760px;transform:rotate(7deg);padding:12px 12px 62px"><img src="assets/img/hugomoura2.jpg" alt="Hugo Moura" style="width:250px;height:320px;object-position:52% 30%" /><div class="cap" style="font-size:44px">Hugo Moura</div></div>
  </div>

  <!-- T5: Yago -->
  <div class="tela" id="t-yago" style="z-index:24">
    <img class="ph" id="yago-img" src="assets/img/yago.jpg" alt="Yago Souza em campo pelo Al-Fayha" style="object-position:60% 50%" /><div class="sh"></div>
    <div class="l1" id="ya1" style="top:1180px;font-size:120px">YAGO</div>
    <div class="l2" id="ya2" style="top:1290px;font-size:220px">SOUZA</div>
    <div class="chip" id="ya-c1" style="top:1520px">MEIA · <b>20 ANOS</b></div>
    <div class="chip" id="ya-c2" style="top:1620px">SÉRIE B PELO <b>AMÉRICA-MG</b></div>
  </div>

  <!-- T6: Lázaro -->
  <div class="tela" id="t-laz" style="z-index:25">
    <img class="ph" id="laz-img" src="assets/img/lazaro4.jpg" alt="Lázaro comemora gol pelo Al-Fayha" style="object-position:50% 50%" />
    <img class="ph" id="laz-img2" src="assets/img/lazaromvp.jpg" alt="Lázaro com o prêmio de melhor da partida" style="object-position:50% 40%;opacity:0" /><div class="sh"></div>
    <div class="l2" id="lz1" style="top:1300px;font-size:240px">LÁZARO</div>
    <div class="chip" id="lz-c1" style="top:1540px">BASE DO <b>FLAMENGO</b></div>
    <div class="chip" id="lz-c2" style="top:1640px">REFERÊNCIA NO <b>ATAQUE</b></div>
    <div class="fc" id="lz-fc" style="top:330px"><div class="lb">GOLS NA TEMPORADA</div><div class="nm" id="lz-n">0</div><div class="tg">VICE-ARTILHEIRO</div></div>
  </div>

  <!-- T7: Hugo Moura -->
  <div class="tela" id="t-hugo" style="z-index:26">
    <img class="ph" id="hu-img" src="assets/img/hugomoura2.jpg" alt="Hugo Moura comemora gol pelo Al-Fayha" style="object-position:52% 50%" />
    <img class="ph" id="hu-img2" src="assets/img/hugomoura1.jpg" alt="Hugo Moura aponta para o céu" style="object-position:50% 50%;opacity:0" /><div class="sh"></div>
    <div class="l1" id="hu1" style="top:1210px;font-size:120px">HUGO</div>
    <div class="l2" id="hu2" style="top:1320px;font-size:230px">MOURA</div>
    <div class="stamp" id="hu-st" style="left:560px;top:1200px">ARTILHEIRO</div>
    <div class="chip" id="hu-c1" style="top:1560px">BASE DO <b>FLAMENGO</b></div>
    <div class="chip" id="hu-c2" style="top:1660px">VEIO DO <b>VASCO</b></div>
    <div class="stamp" id="hu-st2" style="left:110px;top:1300px;font-size:96px">VIDA DE ARTILHEIRO</div>
  </div>

  <!-- T8: 7 gols, muitos de fora da área -->
  <div class="tela" id="t-gols" style="z-index:27">
    <video class="clip bgv" id="v-gol-bg" src="assets/video/hugo-gol.mp4" data-start="61.1" data-media-start="0" data-duration="4.85" data-track-index="14" muted playsinline></video>
    <div class="vcard" id="gl-card" style="top:360px;height:562px"><video class="clip" id="v-gol" src="assets/video/hugo-gol.mp4" data-start="61.1" data-media-start="0" data-duration="4.85" data-track-index="15" muted playsinline></video></div>
    <div class="l2" id="gl-n" style="top:1080px;font-family:'Barlow Semi Condensed';font-weight:800;font-size:380px;line-height:1">0</div>
    <div class="l1" id="gl1" style="left:330px;top:1150px;font-size:110px">GOLS NA</div>
    <div class="l2" id="gl2" style="left:330px;top:1250px;font-size:150px">TEMPORADA</div>
    <div class="stamp" id="gl-st" style="left:110px;top:1500px;font-size:84px">MUITOS DE FORA DA ÁREA</div>
  </div>

  <!-- T9: Cristiano -->
  <div class="tela" id="t-cr7" style="z-index:28">
    <img class="ph" id="cr-img" src="assets/img/cr7.jpg" alt="Cristiano Ronaldo pelo Al-Nassr" style="object-position:40% 20%" /><div class="sh"></div>
    <div class="l1" id="cr1" style="top:1330px;font-size:110px">OU O CR7 MARCA</div>
    <div class="l2" id="cr2" style="top:1440px;font-size:200px">O GOL 990?</div>
  </div>

  <div class="burst" id="bT" style="z-index:41">{BT}</div>
  <div id="mos">{MOS}</div>
  <div id="friso"></div><div id="frisoV"></div><div id="iris"></div>
  <div id="flash"></div>
  <img id="logo" class="clip" data-layout-ignore src="assets/img/mosca-goat.png" data-start="0" data-duration="{D}" data-track-index="3" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:100" />
  <div id="grain" class="clip" data-start="0" data-duration="{D}" data-track-index="11" style="position:absolute;inset:0;overflow:hidden;z-index:50;pointer-events:none"><img id="grain-img" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.07;mix-blend-mode:overlay" /></div>
{audio_tags}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
tl.set("#cam", {{ scale: 1 }}, 0);
{chr(10).join(zoom_js)}
function shake(t, sel = "#cam", f = 1) {{
  tl.fromTo(sel, {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, -16 * f, 12 * f, -6 * f, 3 * f, 0], rotation: [0, -0.5 * f, 0.4 * f, -0.2 * f, 0, 0] }}, duration: 0.3, ease: "none", immediateRender: false }}, t + 0.02);
}}
function flash(t, o = 0.45) {{
  tl.fromTo("#flash", {{ opacity: o }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, t);
}}
function gancho(sel, a, b, est = "slam", lado = 1) {{
  if (est === "slide") tl.fromTo(sel, {{ opacity: 0, x: 760 * lado, skewX: -18 * lado }}, {{ opacity: 1, x: 0, skewX: 0, duration: 0.26, ease: "power4.out", immediateRender: false }}, a);
  else if (est === "drop") tl.fromTo(sel, {{ opacity: 0, y: -340 }}, {{ opacity: 1, y: 0, duration: 0.34, ease: "back.out(2.2)", immediateRender: false }}, a);
  else if (est === "stretch") tl.fromTo(sel, {{ opacity: 0, scaleX: 0.15, scaleY: 1.7 }}, {{ opacity: 1, scaleX: 1, scaleY: 1, duration: 0.28, ease: "elastic.out(1, 0.55)", immediateRender: false }}, a);
  else tl.fromTo(sel, {{ opacity: 0, scale: 1.45, y: -30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.22, ease: "power4.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, duration: 0.08 }}, b);
  shake(a); flash(a, 0.3);
}}
// fundo do próprio vídeo desfocado (efeito retrato) atrás da palavra e do recorte
function retrato(a, b, sel = "#blur", din = 0.25, dout = 0.25) {{
  tl.fromTo(sel, {{ opacity: 0 }}, {{ opacity: 1, duration: din, ease: "sine.inOut", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, duration: dout, ease: "sine.inOut" }}, b - dout);
}}
{chr(10).join(word_js)}
// referência nova: palavra pequena digitada, estilhaços de pixels, mosaico de troca, câmera que se afasta
function tipo(sel, t) {{
  tl.fromTo(sel, {{ opacity: 0, y: 26, scale: 0.7, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.18, ease: "power3.out", immediateRender: false }}, t);
}}
function burst(sel, t, y) {{
  tl.set(sel, {{ top: y }}, t);
  tl.fromTo(sel + " i", {{ opacity: 0, scale: 1.7 }}, {{ opacity: 1, scale: 1, duration: 0.07, stagger: {{ each: 0.005, from: "center" }}, ease: "power2.out", immediateRender: false }}, t);
  tl.fromTo(sel + " i", {{ opacity: 1, scale: 1 }}, {{ opacity: 0, scale: 0.3, duration: 0.16, stagger: {{ each: 0.005, from: "edges" }}, ease: "power2.in", immediateRender: false }}, t + 0.16);
}}
function mosaico(t, from) {{  // cobre a tela até t e descobre depois (pixels de borda marcada, sem fade)
  const g = {{ grid: [22, 12], from: from, amount: 0.2 }};
  tl.fromTo("#mos i", {{ scale: 0 }}, {{ scale: 1, duration: 0.12, ease: "power2.out", stagger: g, immediateRender: false }}, t - 0.33);
  tl.fromTo("#mos i", {{ scale: 1 }}, {{ scale: 0, duration: 0.12, ease: "power2.in", stagger: g, immediateRender: false }}, t + 0.01);
}}
const MF = {{ up: [0.5, 1], down: [0.5, 0], left: [1, 0.5], right: [0, 0.5], iris: "center", edges: "edges" }};
function afasta(sel, a, b, sc, volta = true) {{  // câmera se afasta: apresentador vira cartão e os cartões flutuam acima
  tl.set(sel, {{ clipPath: "inset(0% 0% 0% 0%)" }}, a);
  tl.fromTo("#shell", {{ scale: 1, borderRadius: 0, boxShadow: "0 0 0 0px #ffd318" }}, {{ scale: sc, borderRadius: 90, boxShadow: "0 0 0 14px #ffd318", duration: 0.55, ease: "power3.inOut", immediateRender: false }}, a);
  if (volta) {{
    tl.to(sel, {{ opacity: 0, y: -40, duration: 0.25, ease: "power2.in" }}, b - 0.45);
    tl.to("#shell", {{ scale: 1, borderRadius: 0, boxShadow: "0 0 0 0px #ffd318", duration: 0.45, ease: "power3.inOut" }}, b - 0.45);
  }} else {{
    tl.set("#shell", {{ scale: 1, borderRadius: 0, boxShadow: "0 0 0 0px #ffd318" }}, b);
  }}
  tl.set(sel, {{ clipPath: "inset(0% 0% 100% 0%)" }}, b);
}}
// cortina de borda marcada: a tela sobe de baixo para cima com o friso amarelo na borda
const CL = {{ up: "inset(100% 0% 0% 0%)", down: "inset(0% 0% 100% 0%)", left: "inset(0% 0% 0% 100%)", right: "inset(0% 100% 0% 0%)" }};
function borda(dir, t, d) {{
  const e = {{ duration: d, ease: "power3.inOut", immediateRender: false }};
  if (dir === "up") tl.fromTo("#friso", {{ y: 1920 }}, {{ y: -18, ...e }}, t);
  if (dir === "down") tl.fromTo("#friso", {{ y: -18 }}, {{ y: 1920, ...e }}, t);
  if (dir === "left") tl.fromTo("#frisoV", {{ x: 1080 }}, {{ x: -18, ...e }}, t);
  if (dir === "right") tl.fromTo("#frisoV", {{ x: -18 }}, {{ x: 1080, ...e }}, t);
}}
function entra(sel, t, d = 0.42, dir = "up") {{
  mosaico(t, MF[dir]);
  tl.set(sel, {{ clipPath: "inset(0% 0% 0% 0%)" }}, t);
}}
function sai(sel, t, d = 0.36, dir = "up") {{  // termina em t
  mosaico(t - 0.04, MF[dir]);
  tl.set(sel, {{ clipPath: "inset(0% 0% 100% 0%)" }}, t - 0.04);
}}
function some(sel, t) {{ tl.set(sel, {{ clipPath: "inset(0% 0% 100% 0%)" }}, t); }}  // já coberta pela tela seguinte
function kb(sel, a, b, s0 = 1.12, s1 = 1.0) {{
  tl.fromTo(sel, {{ scale: s0 }}, {{ scale: s1, duration: b - a, ease: "none", immediateRender: false }}, a);
}}
function up(sel, t, d = 0.3) {{
  tl.fromTo(sel, {{ opacity: 0, y: 50 }}, {{ opacity: 1, y: 0, duration: d, ease: "power3.out", immediateRender: false }}, t);
}}
function mask(sel, t, d = 0.4) {{  // palavra a palavra, cada uma entra com foco (como na referência)
  const el = document.querySelector(sel);
  if (!el.dataset.pal) {{
    el.dataset.pal = 1;
    [...el.childNodes].forEach(n => {{
      if (n.nodeType === 3) {{
        const f = document.createDocumentFragment();
        n.textContent.split(/(\\s+)/).forEach(p => {{
          if (!p) return;
          if (/^\\s+$/.test(p)) f.appendChild(document.createTextNode(p));
          else {{ const sp = document.createElement("span"); sp.className = "pw"; sp.style.display = "inline-block"; sp.textContent = p; f.appendChild(sp); }}
        }});
        n.replaceWith(f);
      }} else if (n.nodeType === 1) {{ n.classList.add("pw"); n.style.display = "inline-block"; }}
    }});
  }}
  tl.set(sel, {{ opacity: 1 }}, t);
  tl.fromTo(el.querySelectorAll(".pw"), {{ opacity: 0, y: 30, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.2, ease: "power3.out", stagger: 0.07, immediateRender: false }}, t);
}}
function swing(sel, t) {{  // gira de baixo para cima, como placa
  tl.fromTo(sel, {{ opacity: 0, rotationX: -95, transformPerspective: 900, transformOrigin: "50% 100%" }}, {{ opacity: 1, rotationX: 0, duration: 0.42, ease: "back.out(1.6)", immediateRender: false }}, t);
}}
function foco(sel, t) {{  // entra desfocado e ganha foco
  tl.fromTo(sel, {{ opacity: 0, scale: 1.12, filter: "blur(18px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.35, ease: "power2.out", immediateRender: false }}, t);
}}
function drop(sel, t) {{
  tl.fromTo(sel, {{ opacity: 0, y: -160 }}, {{ opacity: 1, y: 0, duration: 0.38, ease: "bounce.out", immediateRender: false }}, t);
}}
function slam(sel, t) {{
  tl.fromTo(sel, {{ opacity: 0, scale: 1.35 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, t);
}}
function pop(sel, t) {{
  tl.fromTo(sel, {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }}, t);
}}
function stamp(sel, t, rot = -6) {{
  tl.fromTo(sel, {{ opacity: 0, scale: 2.2, rotation: rot - 8 }}, {{ opacity: 1, scale: 1, rotation: rot, duration: 0.2, ease: "power4.out", immediateRender: false }}, t);
}}
function draw(sel, t, d = 0.45) {{
  tl.fromTo(sel + " path", {{ strokeDashoffset: 1000 }}, {{ strokeDashoffset: 0, duration: d, ease: "power2.out", stagger: 0.12, immediateRender: false }}, t);
}}
function polaroid(sel, t, rot) {{
  tl.fromTo(sel, {{ opacity: 0, y: -260, rotation: rot - 14, scale: 1.15 }}, {{ opacity: 1, y: 0, rotation: rot, scale: 1, duration: 0.42, ease: "back.out(1.4)", immediateRender: false }}, t);
  tl.to(sel, {{ keyframes: {{ rotation: [rot, rot + 1.2, rot - 0.8, rot + 0.5, rot] }}, duration: 2.4, ease: "none", repeat: 1 }}, t + 0.45);
}}
function card(sel, a, b, est = "up") {{
  if (est === "left") tl.fromTo(sel, {{ opacity: 0, x: -200, filter: "blur(12px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out", immediateRender: false }}, a);
  else if (est === "zoom") tl.fromTo(sel, {{ opacity: 0, scale: 0.7, rotation: -4, filter: "blur(12px)" }}, {{ opacity: 1, scale: 1, rotation: 0, filter: "blur(0px)", duration: 0.34, ease: "back.out(1.8)", immediateRender: false }}, a);
  else tl.fromTo(sel, {{ opacity: 0, y: 60, scale: 0.9, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, y: 40, duration: 0.2, ease: "power2.in" }}, b - 0.2);
}}
function conta(sel, t, n, d = 0.6) {{
  const o = {{ v: 0 }};
  tl.fromTo(o, {{ v: 0 }}, {{ v: n, duration: d, ease: "power2.out", immediateRender: false, onUpdate: () => {{ document.querySelector(sel).textContent = Math.round(o.v); }} }}, t);
}}

// T1 — o confronto
afasta("#t-vs", 4.62, 8.3, 0.5);
polaroid("#pol-h", 4.75, -6); polaroid("#pol-c", 5.6, 5);
slam("#vs-x", 6.2); shake(6.2, "#t-vs", 0.6); burst("#bT", 6.2, 790);
mask("#vs1", 6.9); slam("#vs2", 7.6); burst("#bT", 7.6, 460); draw("#vs-sub", 7.8);

// apresentador: quarta-feira ao vivo + rumo ao milésimo
card("#c-live", 9.95, 14.85);
pop("#lv-r", 11.32);
tl.fromTo("#lv-c", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2)", immediateRender: false }}, 13.26);
tl.fromTo("#lv-dot", {{ opacity: 1 }}, {{ opacity: 0.2, duration: 0.4, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }}, 13.6);
card("#c-bar", 15.0, 19.3, "left");
tl.fromTo("#bar1", {{ width: "0%" }}, {{ width: "98.9%", duration: 1.4, ease: "power3.out", immediateRender: false }}, 15.3);
conta("#bar1n", 15.3, 989, 1.4);

// T2 — Al-Fayha
entra("#t-fayha", 19.45, 0.42, "left");
mask("#fy1", 19.5);
tl.fromTo("#fy-card", {{ opacity: 0, y: 80, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out", immediateRender: false }}, 19.6);
slam("#fy2", 21.38); burst("#bT", 21.38, 520); shake(21.38, "#t-fayha", 0.5);
swing("#fy3", 22.86); drop("#fy4", 23.28); foco("#fy5", 25.2); draw("#fy-seta", 23.5);

// T3 — Carille (passa direto de uma tela cheia para a outra)
entra("#t-car", 26.6, 0.42, "iris"); some("#t-fayha", 27.1); kb("#car-img", 26.6, 32.7);
foco("#car1", 28.8); swing("#car2", 29.12); stamp("#car-st", 29.64, -6);

// T4 — homens de confiança
sai("#t-car", 32.7, 0.36, "edges"); afasta("#t-trio", 32.7, 36.35, 0.56, false);
polaroid("#pol-y", 33.34, -8); polaroid("#pol-l", 33.7, 2); polaroid("#pol-m", 34.08, 7);
mask("#tr1", 34.6); drop("#tr2", 34.84); burst("#bT", 34.9, 480);
tl.fromTo("#tr-hw", {{ opacity: 0, rotation: -4, filter: "blur(10px)" }}, {{ opacity: 1, rotation: -4, filter: "blur(0px)", duration: 0.3, immediateRender: false }}, 35.2);

// T5 — Yago
entra("#t-yago", 36.35, 0.42, "right"); some("#t-trio", 36.85); kb("#yago-img", 36.35, 41.55);
mask("#ya1", 36.4); mask("#ya2", 36.6, 0.45);
swing("#ya-c1", 37.44); swing("#ya-c2", 40.22);

// T6 — Lázaro
entra("#t-laz", 41.55); some("#t-yago", 42.05); kb("#laz-img", 41.55, 45.82);
foco("#lz1", 41.66); pop("#lz-c1", 42.58); pop("#lz-c2", 44.44);
tl.set("#laz-img2", {{ opacity: 1 }}, 45.82); kb("#laz-img2", 45.82, 48.9, 1.15, 1.03);
tl.to(["#lz-c1", "#lz-c2"], {{ opacity: 0, duration: 0.15 }}, 45.82);
tl.fromTo("#lz-fc", {{ opacity: 0, x: -60, scale: 0.85 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)", immediateRender: false }}, 46.1);
conta("#lz-n", 47.96, 4, 0.4);
sai("#t-laz", 48.9, 0.36, "left");

// T7 — Hugo Moura
entra("#t-hugo", 52.16, 0.3, "iris"); kb("#hu-img", 52.16, 57.48);
up("#hu1", 52.18); slam("#hu2", 52.6); burst("#bT", 52.6, 1430); stamp("#hu-st", 52.6, -7); flash(52.6, 0.3);
tl.to(["#hu1", "#hu2", "#hu-st"], {{ opacity: 0, duration: 0.15 }}, 57.33);
mask("#hu-c1", 54.6); mask("#hu-c2", 56.94);
tl.set("#hu-img2", {{ opacity: 1 }}, 57.48); kb("#hu-img2", 57.48, 61.1, 1.15, 1.02);
tl.to(["#hu-c1", "#hu-c2"], {{ opacity: 0, duration: 0.15 }}, 59.8);
stamp("#hu-st2", 60.0, -5);

// T8 — 7 gols
entra("#t-gols", 61.1, 0.42, "right"); some("#t-hugo", 61.6);
tl.fromTo("#gl-card", {{ opacity: 0, y: 80, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out", immediateRender: false }}, 61.2);
tl.set("#gl-n", {{ opacity: 1 }}, 61.54); conta("#gl-n", 61.54, 7, 0.5);
swing("#gl1", 61.92); drop("#gl2", 62.32);
stamp("#gl-st", 64.38, -5);
sai("#t-gols", 65.92, 0.3, "down");

// apresentador: a missão
card("#c-missao", 68.6, 75.25, "zoom");
swing("#m1", 69.88); swing("#m2", 72.98); stamp("#m-gol", 74.2, -6);
card("#c-q", 75.36, 78.85);
mask("#q1", 75.36); drop("#q2", 76.96); draw("#q-sub", 77.3);

// T9 — Cristiano
entra("#t-cr7", 78.9, 0.42, "down"); kb("#cr-img", 78.9, 81.2);
foco("#cr1", 78.95); slam("#cr2", 80.9); burst("#bT", 80.9, 1540);
sai("#t-cr7", 81.3, 0.3, "right");

card("#c-990", 82.9, 84.9, "left");
tl.fromTo("#bar2", {{ width: "98.9%" }}, {{ width: "99%", duration: 0.6, ease: "power3.out", immediateRender: false }}, 83.0);

// chamada e fechamento
tl.fromTo("#cta", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }}, 85.02);
swing("#cta-h", 85.5); foco("#cta-c", 86.3);
tl.to("#cta", {{ opacity: 0, y: 40, duration: 0.2 }}, 91.2);
tl.fromTo("#fim", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }}, 91.4);
tl.fromTo("#fim .b", {{ scale: 1.25, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, 93.28);
shake(93.28);

tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: Math.max(0, Math.floor({D} / 0.4) - 1) }}, 0);
tl.set({{}}, {{}}, {D});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos")
