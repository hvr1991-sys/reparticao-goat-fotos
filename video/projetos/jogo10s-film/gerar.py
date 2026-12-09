"""Gera index.html do "Jogo dos 10 segundos" (HyperFrames 9:16).

Tempos já no vídeo cortado (assets/video.mp4, feito a partir de cortes.json).
Rodar: python3 gerar.py
"""
import random

DUR = 60.1
CORTES = [5.8, 7.5, 11.5, 15.3, 19.0, 35.6, 41.5]           # emendas (jump cuts)
ESCALA = [1.0, 1.1, 1.0, 1.1, 1.0, 1.1, 1.0, 1.06]          # quadro de cada trecho
HOOK = [(0.28, "JOGO"), (0.92, "DOS"), (1.12, "10"), (1.30, "SEGUNDOS")]
# (tempo da fala, quem respondeu, nome do atleta; None = acerto sem nome confirmado)
ACERTOS = [
    (6.49, "THAUÊ", "SADIO MANÉ"),
    (8.09, "GUI", "GARETH BALE"),
    (10.55, "MATHEUS", "MARCELO"),
    (13.02, "THAUÊ", "ÂNGELO"),
    (14.48, "GUI", "CASILLAS"),
    (16.70, "MATHEUS", "KAKÁ"),
    (34.36, "GUI", "NACHO"),
    (36.86, "MATHEUS", "ÖZIL"),
]
ERROS = [(22.30, "THAUÊ", "ELIMINADO"), (46.35, "GUI", "ELIMINADO"), (57.90, "MATHEUS", "ELIMINADO TAMBÉM")]
FESTA = 47.25      # sobrou só o Matheus
PB = 51.4          # bastidores em preto e branco
MUSICA_FIM = PB + 0.15

CHECK = '<svg viewBox="0 0 100 100"><path class="tr" d="M24 53 L43 71 L77 32" /></svg>'
XIS = '<svg viewBox="0 0 100 100"><path class="tr" d="M30 30 L70 70" /><path class="tr" d="M70 30 L30 70" /></svg>'

h, js, au = [], [], []
tr = [30]


def sfx(nome, t, dur, vol):
    tr[0] += 1
    au.append(f'<audio id="s{len(au)}" class="clip" src="assets/sfx-limpo/{nome}.wav" data-start="{t:.3f}" '
              f'data-duration="{dur}" data-track-index="{tr[0]}" data-volume="{vol}"></audio>')


# ---- câmera: ampliar/diminuir suave em cada emenda (sem "quicar")
js.append(f'tl.set("#cam", {{ scale: {ESCALA[0]} }}, 0);')
for i, t in enumerate(CORTES):
    a, b = ESCALA[i], ESCALA[i + 1]
    js.append(f'tl.fromTo("#cam", {{ scale: {a} }}, {{ scale: {b}, duration: 0.5, ease: "power2.out", immediateRender: false }}, {t});')
    sfx("zoom", t - 0.05, 0.6, 0.16)

# ---- gancho: JOGO DOS 10 SEGUNDOS, palavra por palavra
for i, (t, w) in enumerate(HOOK):
    h.append(f'<div class="hk" id="hk{i}"><span>{w}</span></div>')
    fim = HOOK[i + 1][0] if i + 1 < len(HOOK) else 2.0
    js.append(f'tl.fromTo("#hk{i}", {{ opacity: 1, scale: 1.6 }}, {{ scale: 1, duration: 0.16, ease: "power4.out", immediateRender: false }}, {t});')
    js.append(f'tl.set("#hk{i}", {{ opacity: 0 }}, {fim});')
    js.append(f'tl.fromTo("#cam", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -16, 12, -6, 0], y: [0, 8, -6, 3, 0] }}, duration: 0.24, ease: "none", immediateRender: false }}, {t + 0.01});')
    sfx("impacto" if i in (0, 3) else "whoosh", t - (0.0 if i in (0, 3) else 0.12), 1.6 if i in (0, 3) else 0.45, 0.55 if i in (0, 3) else 0.35)
js.append(f'tl.fromTo("#flash", {{ opacity: 0.7 }}, {{ opacity: 0, duration: 0.2, immediateRender: false }}, {HOOK[0][0]});')
js.append(f'tl.fromTo("#flash", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.18, immediateRender: false }}, {HOOK[3][0]});')
js.append('tl.to("#hk3", { scale: 0.6, yPercent: -40, duration: 0.18, ease: "power3.in" }, 1.82);')

# ---- participantes (esquerda → direita), tamanho médio, sobre as cabeças
PART = [("GUI LAGE", "left:40px;top:585px"), ("THAUÊ NEVES", "left:556px;top:450px;transform:translateX(-50%)"), ("MATHEUS VIEIRA", "right:40px;top:535px")]
SETA = ["left:110px", "left:50%;margin-left:-14px", "right:90px"]
for i, (n, pos) in enumerate(PART):
    h.append(f'<div class="pp" style="{pos}"><div class="pt" id="pt{i}">{n}<i style="{SETA[i]}"></i></div></div>')
    t = 2.05 + i * 0.22
    js.append(f'tl.fromTo("#pt{i}", {{ opacity: 0, y: 40, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2.2)" }}, {t:.2f});')
    js.append(f'tl.to("#pt{i}", {{ opacity: 0, y: -30, duration: 0.25, ease: "power2.in" }}, {5.45 + i * 0.05:.2f});')
    sfx("whoosh", t - 0.1, 0.45, 0.3)

# ---- acertos: letreiro com o nome + CHECK
for i, (t, quem, nome) in enumerate(ACERTOS):
    prox = ACERTOS[i + 1][0] if i + 1 < len(ACERTOS) else 99
    for e in ERROS:
        if e[0] > t:
            prox = min(prox, e[0])
    fim = min(prox - 0.2, t + 2.3)
    txt = nome or "ACERTOU!"
    h.append(f'<div class="slot"><div class="card" id="c{i}"><div class="who">{quem}</div><div class="row">'
             f'<div class="ico ok" id="ci{i}">{CHECK}</div><div class="nm">{txt}</div></div></div></div>')
    js.append(f'tl.fromTo("#c{i}", {{ opacity: 0, scale: 0.4, rotation: -6 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.32, ease: "back.out(2.4)" }}, {t - 0.05:.2f});')
    js.append(f'tl.fromTo("#ci{i}", {{ scale: 0 }}, {{ scale: 1, duration: 0.3, ease: "back.out(3)" }}, {t + 0.15:.2f});')
    js.append(f'tl.fromTo("#ci{i} .tr", {{ strokeDashoffset: 100 }}, {{ strokeDashoffset: 0, duration: 0.22, ease: "power2.out" }}, {t + 0.22:.2f});')
    js.append(f'tl.to("#c{i}", {{ opacity: 0, y: -50, scale: 0.9, duration: 0.2, ease: "power2.in" }}, {fim - 0.2:.2f});')
    sfx("whoosh", t - 0.15, 0.45, 0.3)
    sfx("check0", t + 0.15, 0.6, 0.6)

# ---- erros: X + som de erro + tremor + clarão vermelho
for i, (t, quem, txt) in enumerate(ERROS):
    ultimo = i == len(ERROS) - 1
    fim = DUR if ultimo else min(t + 2.2, FESTA if t < FESTA else 99)
    h.append(f'<div class="slot"><div class="card bad" id="x{i}"><div class="who">{quem}</div><div class="row">'
             f'<div class="ico no" id="xi{i}">{XIS}</div><div class="nm">{txt}</div></div></div></div>')
    js.append(f'tl.fromTo("#x{i}", {{ opacity: 0, scale: 1.5 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "power4.out" }}, {t:.2f});')
    js.append(f'tl.fromTo("#xi{i} .tr", {{ strokeDashoffset: 100 }}, {{ strokeDashoffset: 0, duration: 0.14, stagger: 0.08, ease: "power2.out" }}, {t + 0.05:.2f});')
    js.append(f'tl.fromTo("#red", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, {t:.2f});')
    js.append(f'tl.fromTo("#shake", {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, -22, 18, -12, 7, -3, 0], rotation: [0, -0.8, 0.6, -0.3, 0.1, 0, 0] }}, duration: 0.4, ease: "none", immediateRender: false }}, {t + 0.01:.2f});')
    if not ultimo:
        js.append(f'tl.to("#x{i}", {{ opacity: 0, y: -50, duration: 0.2, ease: "power2.in" }}, {fim - 0.2:.2f});')
    sfx("erro", t, 0.9, 0.55)
    sfx("impacto", t, 1.6, 0.35)

# ---- comemoração: sobrou só um
h.append('<div class="slot"><div class="card win" id="win"><div class="who">SÓ SOBROU ELE</div><div class="row"><div class="nm">MATHEUS CAMPEÃO!</div></div></div></div>')
js.append(f'tl.fromTo("#win", {{ opacity: 0, scale: 0.3, rotation: 8 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.6)" }}, {FESTA});')
js.append(f'tl.to("#win", {{ scale: 1.06, duration: 0.3, yoyo: true, repeat: 5, ease: "sine.inOut" }}, {FESTA + 0.4});')
js.append(f'tl.to("#win", {{ opacity: 0, duration: 0.12 }}, {PB - 0.12});')
js.append(f'tl.fromTo("#flash", {{ opacity: 0.6 }}, {{ opacity: 0, duration: 0.25, immediateRender: false }}, {FESTA});')
random.seed(10)
cores = ["#FFD318", "#FFFFFF", "#FFD318", "#1FBF5B", "#FFD318"]
for k in range(70):
    x0 = random.uniform(80, 1000)
    h.append(f'<i class="cf" id="cf{k}" style="left:{x0:.0f}px;background:{random.choice(cores)};'
             f'width:{random.randint(14, 26)}px;height:{random.randint(26, 44)}px"></i>')
    t0 = FESTA + random.uniform(0, 0.9)
    dur = random.uniform(2.2, 3.4)
    dx, rot = random.uniform(-220, 220), random.uniform(-900, 900)
    js.append(f'tl.fromTo("#cf{k}", {{ y: {random.uniform(-260, -60):.0f}, x: 0, rotation: 0, opacity: 1 }}, {{ y: 2050, x: {dx:.0f}, rotation: {rot:.0f}, duration: {dur:.2f}, ease: "power1.in", immediateRender: false }}, {t0:.2f});')
    js.append(f'tl.set("#cf{k}", {{ opacity: 0 }}, {min(t0 + dur, PB):.2f});')
sfx("fogos", FESTA, 2.0, 0.45)
sfx("rojao", FESTA + 0.4, 3.0, 0.35)

# ---- bastidores em preto e branco: ele tenta sozinho e perde
js.append(f'tl.set("#shake", {{ filter: "grayscale(1) contrast(1.18) brightness(0.96)" }}, {PB});')
js.append(f'tl.fromTo("#flash", {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.22, immediateRender: false }}, {PB});')
js.append(f'tl.set("#grain-img", {{ opacity: 0.3 }}, {PB});')
js.append(f'tl.fromTo("#bt", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }}, {PB + 0.1});')
js.append(f'tl.fromTo("#rec", {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.45, repeat: 9, yoyo: true, ease: "steps(1)" }}, {PB + 0.1});')
js.append(f'tl.fromTo("#sz", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }}, {PB + 0.35});')
js.append(f'tl.to("#sz", {{ opacity: 0, y: -40, duration: 0.2 }}, {PB + 2.6});')
h.append('<div class="slot"><div class="card" id="sz"><div class="row"><div class="nm">AGORA SOZINHO...</div></div></div></div>')
sfx("tv", PB - 0.05, 2.0, 0.35)
sfx("fita", PB, 1.2, 0.3)
# tremor final e zoom no quadro congelado
js.append(f'tl.to("#cam", {{ scale: 1.16, duration: {DUR - ERROS[-1][0]:.2f}, ease: "power2.out" }}, {ERROS[-1][0]});')

# ---- grão animado o tempo todo (leve; mais forte no P&B)
js.append(f'tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, -30, 80, -120, 20, 0], y: [0, 70, -110, 40, -60, 130, -20, 90, -140, 0] }}, duration: 0.42, ease: "steps(10)", repeat: {int(DUR / 0.42)} }}, 0);')

HTML = f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #0b0b0b; }}
      #shake {{ position: absolute; inset: 0; }}
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 42%; }}
      #cam video {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #flash {{ position: absolute; inset: 0; z-index: 27; background: #fff; opacity: 0; }}
      #red {{ position: absolute; inset: 0; z-index: 27; background: radial-gradient(ellipse 70% 60% at 50% 50%, rgba(225,29,52,0) 30%, rgba(225,29,52,.9) 100%); opacity: 0; }}
      /* Gancho: uma palavra por vez, grande, no alto da parede (abaixo da mosca) */
      .hk {{ position: absolute; left: 0; width: 1080px; top: 380px; text-align: center; z-index: 30; opacity: 0; }}
      .hk span {{ display: inline-block; background: #0b0b0b; color: #FFD318; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 176px; line-height: 1; padding: 16px 40px 8px; border-radius: 22px; letter-spacing: .01em; box-shadow: 0 16px 50px rgba(0,0,0,.45); }}
      /* Participantes */
      .pp {{ position: absolute; z-index: 30; }}
      .pt {{ position: relative; opacity: 0; background: #0b0b0b; color: #FFD318; font-family: "Barlow Condensed", sans-serif; font-weight: 700; font-size: 54px; line-height: 1; padding: 13px 24px 9px; border-radius: 16px; white-space: nowrap; box-shadow: 0 10px 30px rgba(0,0,0,.35); }}
      .pt i {{ position: absolute; bottom: -14px; width: 0; height: 0; border-left: 14px solid transparent; border-right: 14px solid transparent; border-top: 15px solid #0b0b0b; }}
      /* Letreiro do atleta + check / X */
      .slot {{ position: absolute; left: 0; width: 1080px; top: 360px; display: flex; justify-content: center; z-index: 31; }}
      .card {{ opacity: 0; background: #0b0b0b; border-radius: 28px; padding: 18px 40px 22px 30px; box-shadow: 0 18px 50px rgba(0,0,0,.45); border: 4px solid #FFD318; max-width: 1000px; }}
      .card.bad {{ border-color: #E11D34; }}
      .who {{ font-family: "Barlow Condensed", sans-serif; font-weight: 600; font-size: 44px; letter-spacing: .08em; color: #fff; margin: 0 0 6px 6px; }}
      .row {{ display: flex; align-items: center; gap: 24px; }}
      .nm {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 112px; line-height: .95; color: #FFD318; white-space: nowrap; padding-top: 6px; }}
      .bad .nm {{ color: #fff; font-size: 96px; }}
      .win {{ text-align: center; padding: 18px 40px 22px; }} .win .nm {{ font-size: 96px; }} .win .who {{ color: #FFD318; }} .win .row {{ justify-content: center; }}
      .ico {{ width: 112px; height: 112px; flex: none; border-radius: 50%; display: flex; align-items: center; justify-content: center; }}
      .ico.ok {{ background: #1FBF5B; }} .ico.no {{ background: #E11D34; }}
      .ico svg {{ width: 84px; height: 84px; }}
      .tr {{ fill: none; stroke: #fff; stroke-width: 13; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 100; stroke-dashoffset: 100; }}
      .cf {{ position: absolute; top: 0; z-index: 29; border-radius: 3px; opacity: 0; }}
      #bt {{ position: absolute; left: 64px; top: 176px; z-index: 32; opacity: 0; display: flex; align-items: center; gap: 16px; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 60px; line-height: 1; letter-spacing: .05em; color: #FFD318; background: #0b0b0b; padding: 12px 22px 8px; border-radius: 12px; }}
      #rec {{ width: 26px; height: 26px; border-radius: 50%; background: #E11D34; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="shake">
        <div id="cam">
          <video id="base" class="clip" src="assets/video.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
        </div>
      </div>
      <div id="red"></div>
      <div id="flash"></div>
      {chr(10).join("      " + x for x in h).strip()}
      <div id="bt"><span id="rec"></span>BASTIDORES</div>
      <img id="logo" data-layout-ignore class="clip" src="assets/img/mosca-goat.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:40;filter:drop-shadow(0 2px 8px rgba(0,0,0,.35))" />
      <div id="grain" class="clip" data-start="0" data-duration="{DUR}" data-track-index="11" style="position:absolute;inset:0;overflow:hidden;z-index:26;pointer-events:none"><img id="grain-img" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.08;mix-blend-mode:overlay" /></div>
      <!-- Trilha: "Funk Game Loop" — Kevin MacLeod (incompetech.com), CC BY 4.0; para nos bastidores P&B -->
      <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{MUSICA_FIM:.2f}" data-media-start="0" data-track-index="10" data-volume="0.11" data-fade-in="0.2" data-fade-out="0.35"></audio>
      {chr(10).join("      " + x for x in au).strip()}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + x for x in js).strip()}
      tl.set({{}}, {{}}, {DUR});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open("index.html", "w").write(HTML)
print("ok", len(h), "elementos,", len(au), "sons")
