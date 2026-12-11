"""Gera index.html do vídeo "Mari grupos" (sorteio dos grupos da Copa do Mundo Feminina 2027).
Tempos já na linha do tempo cortada (sem pausas). Rodar: python3 gerar.py"""
import json

D = 127.93
CUTS = [m[2] for m in json.load(open("dados/mapa.json"))][1:]
Z = [1.0, 1.08]  # zoom alternado a cada emenda (parece troca de câmera)

# Ganchos sobre a apresentadora (uma palavra por vez, atrás do recorte): janela do recorte, palavras [t, texto]
GANCHOS = [
    (0.0, 8.3, [(1.80, "GRUPOS"), (3.45, "2027"), (5.24, "BRASIL")]),
    (24.6, 30.9, [(25.00, "TRANQUILO"), (27.66, "PEDREIRA"), (30.30, "MATA-MATA")]),
    (84.3, 86.5, [(85.00, "MORTE")]),
    (125.5, 127.9, [(125.95, "ESTRELA")]),
]

sfx = []  # (t, arquivo, duração, volume)
DUR = {"hit": 1.6, "whoosh-fino": 0.9, "tick": 0.5, "erro": 1.0, "acerto": 0.8, "whoosh-curto": 1.0, "sparkle": 1.2, "impact-bass-1-curto": 1.6}
def s(t, f, v=0.35):
    sfx.append((round(t, 2), f, DUR[f], v))

for a, b, ws in GANCHOS:
    for t, _ in ws:
        s(t, "hit", 0.5)

def flag(c):
    return f'<img class="fl" src="assets/flags/{c}.svg" alt="" />'

# cartões de grupo (floating cards da referência, na identidade GOAT)
def grupo(gid, letra, rows, top, extra=""):
    h = [f'<div class="gc" id="{gid}" style="top:{top}px">',
         f'<div class="gh"><span class="gl">GRUPO</span><span class="gx">{letra}</span>{extra}</div>']
    for i, (fl, nome, tag) in enumerate(rows):
        fls = "".join(flag(c) for c in fl.split("+"))
        cls = "fl2" if "+" in fl else ""
        h.append(f'<div class="gr" id="{gid}r{i}"><span class="fw {cls}">{fls}</span><span class="nm">{nome}</span>'
                 f'<span class="tg" id="{gid}t{i}">{tag}</span></div>')
    h.append("</div>")
    return "\n".join(h)

def mini(gid, letra, rows, left, top):
    h = [f'<div class="gc mini" id="{gid}" style="top:{top}px;left:{left}px">',
         f'<div class="gh"><span class="gl">GRUPO</span><span class="gx">{letra}</span></div>']
    for i, (fl, nome, tag) in enumerate(rows):
        fls = "".join(flag(c) for c in fl.split("+"))
        cls = "fl2" if "+" in fl else ""
        h.append(f'<div class="gr" id="{gid}r{i}"><span class="fw {cls}">{fls}</span><span class="nm">{nome}</span></div>'
                 + (f'<div class="tgm" id="{gid}t{i}">{tag}</div>' if tag else ""))
    h.append("</div>")
    return "\n".join(h)

CARDS = "\n".join([
    grupo("gA", "A", [("br", "BRASIL", "SEDE"), ("nz", "NOVA ZELÂNDIA", "MARACANÃ"),
                      ("kp", "COREIA DO NORTE", "NEO QUÍMICA ARENA"), ("at+sv", "ÁUSTRIA / EL SALVADOR", "REPESCAGEM")], 1215),
    grupo("gB", "B", [("gb-eng", "INGLATERRA", "CANDIDATA AO TÍTULO"), ("ma", "MARROCOS", ""),
                      ("co", "COLÔMBIA", ""), ("dk", "DINAMARCA", "BOA GERAÇÃO")], 1215),
    grupo("gE", "E", [("de", "ALEMANHA", "BRIGA POR SEMI"), ("kr", "COREIA DO SUL", ""),
                      ("no", "NORUEGA", "BRIGA POR SEMI"), ("ht+gh", "HAITI / GANA", "REPESCAGEM")], 1215,
          '<span class="stp" id="gEst">DIFICÍLIMO</span>'),
    grupo("gH", "H", [("us", "ESTADOS UNIDOS", ""), ("ph", "FILIPINAS", ""),
                      ("ie", "IRLANDA", ""), ("se", "SUÉCIA", "")], 1215,
          '<span class="stp" id="gHst">RIVAIS</span>'),
    grupo("gH2", "H", [("us", "ESTADOS UNIDOS", "✔ FAVORITA"), ("ph", "FILIPINAS", ""),
                       ("ie", "IRLANDA", ""), ("se", "SUÉCIA", "✔ FAVORITA")], 1215),
    mini("gG", "G", [("jp", "JAPÃO", ""), ("mx", "MÉXICO", ""), ("nl", "HOLANDA", ""), ("dz", "ARGÉLIA", "")], 50, 1215),
    mini("gD", "D", [("ca", "CANADÁ", "CABEÇA DE CHAVE ✔"), ("cn", "CHINA", ""), ("it", "ITÁLIA", ""),
                     ("ve+za", "VEN. / ÁFR. DO SUL", "")], 555, 1215),
])

cut_tags = "\n".join(
    f'<video id="cut-{i:02d}" class="clip" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 2)}" data-track-index="6" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:3"></video>'
    for i, (a, b, _) in enumerate(GANCHOS))
word_tags, word_js = [], []
for gi, (a, b, ws) in enumerate(GANCHOS):
    for wi, (t, txt) in enumerate(ws):
        wid = f"g{gi}{wi}"
        fs = min(250, int(940 / (0.47 * len(txt))))
        word_tags.append(f'<div class="gw" id="{wid}" style="font-size:{fs}px;top:{560 - int(fs * 0.86)}px" data-layout-allow-occlusion>{txt}</div>')
        end = ws[wi + 1][0] if wi + 1 < len(ws) else b - 0.05
        word_js.append(f'gancho("#{wid}", {t}, {round(end, 2)});')
    word_js.append(f'scrim({a}, {b});')

# efeitos dos cartões e fotos
s(8.40, "whoosh-curto", 0.35); s(9.50, "tick", 0.3); s(11.36, "tick", 0.3)
s(11.95, "whoosh-fino", 0.3); s(12.10, "tick", 0.28); s(12.40, "tick", 0.28); s(13.26, "tick", 0.3); s(14.22, "tick", 0.25); s(17.52, "tick", 0.3); s(18.52, "tick", 0.25)
s(23.15, "whoosh-fino", 0.22)
s(33.70, "whoosh-fino", 0.25)
s(38.00, "whoosh-fino", 0.3)
for t in (38.6, 39.2, 39.8, 40.4, 41.0): s(t, "tick", 0.25)
s(42.76, "whoosh-fino", 0.3); s(43.40, "tick", 0.3); s(44.04, "tick", 0.3); s(45.02, "tick", 0.25); s(48.14, "tick", 0.28); s(51.12, "acerto", 0.25)
s(54.40, "whoosh-fino", 0.3); s(55.32, "tick", 0.3); s(55.72, "tick", 0.3); s(56.30, "tick", 0.22); s(57.42, "hit", 0.35); s(62.80, "acerto", 0.25)
s(67.80, "whoosh-fino", 0.3); s(68.88, "tick", 0.3); s(69.10, "tick", 0.3); s(69.6, "tick", 0.22); s(67.98, "hit", 0.3)
s(75.50, "whoosh-fino", 0.3); s(79.40, "hit", 0.35)
s(86.55, "whoosh-fino", 0.3); s(90.46, "acerto", 0.3)
s(94.76, "whoosh-fino", 0.3); s(96.48, "tick", 0.3); s(98.30, "tick", 0.3); s(98.84, "tick", 0.25); s(101.18, "acerto", 0.25)
s(104.84, "whoosh-fino", 0.3); s(107.96, "tick", 0.3); s(111.54, "tick", 0.3)
s(117.45, "whoosh-curto", 0.35); s(118.04, "tick", 0.28); s(123.70, "tick", 0.28); s(124.60, "tick", 0.28)
s(125.95, "sparkle", 0.3)

audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}-{f}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 4}" data-volume="{v}"></audio>'
    for i, (t, f, d, v) in enumerate(sorted(sfx)))

zoom_js = [f'tl.to("#cam", {{ scale: {Z[(i + 1) % 2]}, duration: 0.45, ease: "power2.out" }}, {c});' for i, c in enumerate(CUTS)]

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
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
#cam {{ position: absolute; inset: 0; transform-origin: 50% 36%; }}
#pres {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }}
#scrim {{ position: absolute; inset: 0; z-index: 1; opacity: 0; background: linear-gradient(180deg, rgba(8,8,8,.88) 0%, rgba(8,8,8,.72) 30%, rgba(8,8,8,0) 50%); }}
.gw {{ position: absolute; left: 0; width: 1080px; text-align: center; z-index: 2; opacity: 0; color: #ffd318; white-space: nowrap; font-family: "Barlow Condensed"; font-weight: 700; line-height: 1; letter-spacing: .01em; text-shadow: 0 8px 30px rgba(0,0,0,.55); }}
#flash {{ position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; pointer-events: none; }}
#vig {{ position: absolute; inset: 0; z-index: 5; pointer-events: none; background: radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,.4) 100%); }}
/* cena de foto: fundo escuro + foto em cartão flutuante (foto inteira, sem ampliar demais) */
.foto {{ position: absolute; inset: 0; z-index: 10; overflow: hidden; clip-path: inset(0 0 100% 0); background: #0b0b0b; }}
.foto::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: #ffd318; }}
.foto .bg {{ position: absolute; left: -60px; top: -60px; width: 1200px; height: 2040px; object-fit: cover; filter: blur(26px) brightness(.38) saturate(1.1); }}
.foto .pc {{ position: absolute; left: 40px; top: 420px; width: 1000px; height: 666px; border-radius: 30px; overflow: hidden; box-shadow: 0 30px 80px rgba(0,0,0,.6); border: 6px solid rgba(255,255,255,.95); }}
.foto .pc img {{ width: 100%; height: 100%; object-fit: cover; }}
.tag {{ position: absolute; left: 70px; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; line-height: 1; opacity: 0; }}
.tag.big {{ font-size: 130px; color: #0b0b0b; background: #ffd318; padding: 14px 30px 6px; }}
.tag.sm {{ font-size: 80px; color: #fff; }}
.tag.sm b {{ color: #ffd318; }}
/* cartão de grupo */
.gc {{ position: absolute; left: 60px; width: 960px; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; background: rgba(22,22,22,.93); border-radius: 30px; box-shadow: 0 20px 50px rgba(0,0,0,.5); padding: 20px 28px 14px; }}
.gh {{ display: flex; align-items: baseline; gap: 14px; margin-bottom: 8px; position: relative; }}
.gl {{ font-size: 40px; letter-spacing: .14em; color: rgba(255,255,255,.7); }}
.gx {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 76px; line-height: .9; color: #ffd318; }}
.stp {{ position: absolute; right: 0; top: -2px; font-size: 52px; color: #0b0b0b; background: #ffd318; border-radius: 12px; padding: 8px 18px 2px; transform: rotate(-4deg); opacity: 0; }}
.gr {{ display: flex; align-items: center; gap: 22px; height: 104px; border-top: 2px solid rgba(255,255,255,.08); opacity: 0; }}
.fw {{ width: 100px; height: 75px; position: relative; flex: none; }}
.fl {{ width: 100px; height: 75px; border-radius: 10px; object-fit: cover; box-shadow: 0 0 0 2px rgba(255,255,255,.25); }}
.fw.fl2 .fl {{ position: absolute; width: 66px; height: 50px; border-radius: 8px; }}
.fw.fl2 .fl:first-child {{ left: 0; top: 0; }}
.fw.fl2 .fl:last-child {{ right: 0; bottom: 0; }}
.gr .nm {{ font-size: 62px; color: #fff; line-height: 1; white-space: nowrap; }}
.gr .tg {{ margin-left: auto; font-size: 34px; color: #0b0b0b; background: #ffd318; border-radius: 10px; padding: 7px 14px 2px; opacity: 0; white-space: nowrap; }}
.gr.hl .nm {{ color: #ffd318; }}
.gr.dim {{ filter: grayscale(.6); }}
.gc.mini {{ width: 475px; padding: 18px 22px 12px; }}
.gc.mini .gr {{ height: 92px; gap: 16px; }}
.gc.mini .fw, .gc.mini .fl {{ width: 76px; height: 57px; }}
.gc.mini .fw.fl2 .fl {{ width: 50px; height: 38px; }}
.gc.mini .gr .nm {{ font-size: 50px; }}
.tgm {{ font-size: 30px; color: #0b0b0b; background: #ffd318; border-radius: 8px; padding: 5px 12px 1px; display: inline-block; margin: -4px 0 10px 92px; opacity: 0; }}
/* chip / floating cards da direita */
.fc {{ position: absolute; left: 768px; width: 270px; z-index: 12; opacity: 0; background: rgba(22,22,22,.94); border-radius: 24px; box-shadow: 0 16px 40px rgba(0,0,0,.45); padding: 16px 20px 18px; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
.fc .lb {{ font-size: 28px; letter-spacing: .1em; color: rgba(255,255,255,.7); line-height: 1.05; }}
.fc .nm {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 74px; color: #fff; line-height: 1; margin-top: 6px; }}
.fc .tg {{ display: inline-block; margin-top: 8px; font-size: 28px; color: #0b0b0b; background: #ffd318; border-radius: 8px; padding: 4px 10px 1px; }}
#eu {{ position: absolute; left: 60px; width: 960px; top: 1290px; z-index: 12; opacity: 0; background: rgba(22,22,22,.93); border-radius: 30px; box-shadow: 0 20px 50px rgba(0,0,0,.5); padding: 24px 28px 30px; text-align: center; font-family: "Barlow Condensed"; font-weight: 700; }}
#eu .t {{ font-size: 76px; color: #ffd318; line-height: 1; margin-bottom: 22px; }}
#eu .f {{ display: inline-block; margin: 0 9px; opacity: 0; }}
#eu .f img {{ width: 150px; height: 112px; border-radius: 14px; object-fit: cover; box-shadow: 0 0 0 3px rgba(255,255,255,.25); }}
#fato {{ position: absolute; left: 60px; width: 960px; top: 1240px; z-index: 12; opacity: 0; background: rgba(22,22,22,.93); border-radius: 30px; box-shadow: 0 20px 50px rgba(0,0,0,.5); padding: 24px 30px 28px; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; text-align: center; }}
#fato .t {{ display: inline-block; font-size: 46px; color: #0b0b0b; background: #ffd318; border-radius: 12px; padding: 8px 20px 2px; }}
#fato .pl {{ display: flex; align-items: center; justify-content: center; gap: 26px; margin-top: 26px; }}
#fato .pl img {{ width: 140px; height: 105px; border-radius: 14px; object-fit: cover; }}
#fato .sc {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 110px; color: #fff; line-height: 1; }}
#fato .pn {{ font-size: 50px; color: #ffd318; margin-top: 16px; opacity: 0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="cam">
    <video id="pres" class="clip" src="assets/video/apresentador.mp4" data-start="0" data-duration="{D}" data-track-index="0" data-has-audio="true" playsinline></video>
    <div id="scrim"></div>
    {''.join(word_tags)}
    {cut_tags}
  </div>
  <div id="vig"></div>

  <div class="foto" id="f-marta"><img class="bg" src="assets/img/maracana.jpg" alt="" />
    <div class="pc"><img src="assets/img/marta-maracana.jpg" alt="Marta comemora no Maracanã" /></div>
    <div class="tag big" id="t-estreia" style="top:1200px">ESTREIA</div>
    <div class="tag sm" id="t-mara" style="top:1370px">NO <b>MARACANÃ</b></div>
  </div>

  <div class="foto" id="f-time"><img class="bg" src="assets/img/selecao-arena.jpg" alt="" />
    <div class="pc"><img src="assets/img/selecao-arena.jpg" alt="Seleção brasileira feminina perfilada" /></div>
    <div class="tag big" id="t-torcida" style="top:1200px;font-size:110px">NA TORCIDA</div>
    <div class="tag sm" id="t-foco" style="top:1355px">FOCO NA SELEÇÃO</div>
    <div class="tag sm" id="t-arthur" style="top:1450px">DE <b>ARTHUR ELIAS</b></div>
  </div>

{CARDS}

  <div class="fc" id="fc-fase" style="top:330px"><div class="lb">SAIU HOJE</div><div class="nm">1ª FASE</div><div class="tg">MATA-MATA DEPOIS</div></div>

  <div id="eu"><div class="t">DUELOS EUROPEUS</div>
    <span class="f" id="eu0">{flag("gb-eng")}</span><span class="f" id="eu1">{flag("dk")}</span><span class="f" id="eu2">{flag("de")}</span><span class="f" id="eu3">{flag("no")}</span><span class="f" id="eu4">{flag("se")}</span></div>

  <div id="fato"><div class="t">COPA DE 2023 · OITAVAS</div>
    <div class="pl">{flag("se")}<span class="sc">0 x 0</span>{flag("us")}</div>
    <div class="pn" id="fato-pn">SUÉCIA ELIMINOU OS EUA NOS PÊNALTIS</div></div>

  <div class="fc" id="fc0" style="top:330px"><div class="lb">COPA DO MUNDO</div><div class="nm">2027</div><div class="tg">NO BRASIL</div></div>
  <div class="fc" id="fc1" style="top:540px"><div class="lb">INGRESSOS FIFA</div><div class="nm">DIA 14</div><div class="tg">VOLTAM À VENDA</div></div>
  <div class="fc" id="fc2" style="top:750px"><div class="lb">TODOS OS</div><div class="nm"><span id="fcn2">0</span> JOGOS</div></div>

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
function shake(t) {{
  tl.fromTo("#cam", {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, -16, 12, -6, 3, 0], rotation: [0, -0.5, 0.4, -0.2, 0, 0] }}, duration: 0.3, ease: "none", immediateRender: false }}, t + 0.02);
  tl.fromTo("#flash", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, t);
}}
function gancho(sel, a, b) {{
  tl.fromTo(sel, {{ opacity: 0, scale: 1.45, y: -30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.22, ease: "power4.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, duration: 0.08 }}, b);
  shake(a);
}}
function scrim(a, b) {{
  tl.fromTo("#scrim", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15, immediateRender: false }}, a);
  tl.to("#scrim", {{ opacity: 0, duration: 0.12 }}, b - 0.12);
}}
{chr(10).join(word_js)}
// cortina de foto (borda definida com friso amarelo, sem fade)
function foto(sel, a, b) {{
  tl.fromTo(sel, {{ clipPath: "inset(0 0 100% 0)" }}, {{ clipPath: "inset(0 0 0% 0)", duration: 0.35, ease: "power3.inOut", immediateRender: false }}, a);
  tl.fromTo(sel + " .pc", {{ y: 80, rotation: -4, scale: 0.9 }}, {{ y: 0, rotation: -1.5, scale: 1, duration: 0.6, ease: "back.out(1.4)", immediateRender: false }}, a + 0.1);
  tl.fromTo(sel + " .pc img", {{ scale: 1.0 }}, {{ scale: 1.1, duration: b - a, ease: "none", immediateRender: false }}, a);
  tl.fromTo(sel + " .pc", {{ y: 0 }}, {{ y: -12, duration: 1.4, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((b - a - 0.7) / 1.4) - 1), immediateRender: false }}, a + 0.7);
  tl.to(sel, {{ clipPath: "inset(100% 0 0% 0)", duration: 0.3, ease: "power3.in" }}, b - 0.3);
}}
function pop(sel, t, from) {{
  tl.fromTo(sel, from || {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }}, t);
}}
// cartão flutuante: entra subindo, flutua de leve, sai descendo
function card(sel, a, b) {{
  tl.fromTo(sel, {{ opacity: 0, y: 90, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.5)", immediateRender: false }}, a);
  tl.fromTo(sel, {{ rotation: 0 }}, {{ rotation: 0.6, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((b - a - 0.6) / 1.6) - 1), immediateRender: false }}, a + 0.4);
  tl.to(sel, {{ opacity: 0, y: 60, duration: 0.2, ease: "power2.in" }}, b - 0.2);
}}
function fcard(sel, t, end) {{
  tl.fromTo(sel, {{ opacity: 0, x: 60, scale: 0.85 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)", immediateRender: false }}, t);
  tl.fromTo(sel, {{ y: 0 }}, {{ y: -8, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((end - t - 0.4) / 1.2) - 1), immediateRender: false }}, t + 0.4);
  tl.to(sel, {{ opacity: 0, x: 60, duration: 0.2, ease: "power2.in" }}, end - 0.2);
}}
function row(g, i, t) {{ pop("#" + g + "r" + i, t); }}
function tag(g, i, t) {{ tl.fromTo("#" + g + "t" + i, {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, t); }}
function hl(g, i, t) {{ tl.set("#" + g + "r" + i, {{ className: "gr hl" }}, t); }}
function dim(g, i, t) {{ tl.to("#" + g + "r" + i + " .nm", {{ color: "rgba(255,255,255,.5)", duration: 0.25 }}, t); }}
function stamp(sel, t) {{ tl.fromTo(sel, {{ opacity: 0, scale: 2 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "power4.out", immediateRender: false }}, t); }}

// estreia no Maracanã
foto("#f-marta", 8.40, 11.98);
pop("#t-estreia", 9.50); pop("#t-mara", 11.36);
// grupo A
card("#gA", 11.95, 23.25);
row("gA", 0, 12.10); row("gA", 1, 12.40); tag("gA", 1, 12.70); tag("gA", 0, 12.20);
row("gA", 2, 13.26); tag("gA", 2, 14.22);
row("gA", 3, 18.52); tag("gA", 3, 17.60 + 1.0);
// só a 1ª fase
fcard("#fc-fase", 33.70, 35.90);
// duelos europeus
card("#eu", 38.00, 42.72);
[38.6, 39.2, 39.8, 40.4, 41.0].forEach((t, i) => pop("#eu" + i, t, {{ opacity: 0, y: 40, scale: 0.6 }}));
// grupo B
card("#gB", 42.76, 54.36);
row("gB", 0, 43.40); hl("gB", 0, 43.40); row("gB", 3, 44.04); hl("gB", 3, 44.04);
row("gB", 1, 45.02); row("gB", 2, 45.12); dim("gB", 1, 45.4); dim("gB", 2, 45.4);
tag("gB", 3, 48.14); tag("gB", 0, 51.12);
// grupo E
card("#gE", 54.40, 64.82);
row("gE", 0, 55.32); hl("gE", 0, 55.32); row("gE", 2, 55.72); hl("gE", 2, 55.72);
row("gE", 1, 56.30); row("gE", 3, 56.40); dim("gE", 1, 56.6); dim("gE", 3, 56.6);
stamp("#gEst", 57.42); tag("gE", 0, 62.80); tag("gE", 2, 62.95);
// grupo H (rivais)
card("#gH", 67.80, 75.48);
row("gH", 3, 68.88); hl("gH", 3, 68.88); row("gH", 0, 69.10); hl("gH", 0, 69.10);
row("gH", 1, 69.60); row("gH", 2, 69.70); dim("gH", 1, 69.9); dim("gH", 2, 69.9);
stamp("#gHst", 67.98);
// Copa de 2023
card("#fato", 75.50, 84.25);
tl.fromTo("#fato-pn", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, 79.40);
// grupo H: as duas devem passar
card("#gH2", 86.55, 94.72);
[0, 1, 2, 3].forEach(i => row("gH2", i, 86.7 + i * 0.12));
hl("gH2", 0, 90.46); hl("gH2", 3, 90.46); tag("gH2", 0, 90.46); tag("gH2", 3, 90.6); dim("gH2", 1, 90.5); dim("gH2", 2, 90.5);
// Japão e Canadá
card("#gG", 94.76, 104.80);
card("#gD", 97.90, 104.80);
[0, 1, 2, 3].forEach(i => row("gG", i, 96.48 + i * 0.1));
hl("gG", 0, 96.48);
[0, 1, 2, 3].forEach(i => row("gD", i, 98.30 + i * 0.1));
hl("gD", 0, 98.30); tag("gD", 0, 98.84);
// ingressos
fcard("#fc0", 104.84, 117.40);
fcard("#fc1", 107.96, 117.40);
fcard("#fc2", 111.54, 117.40);
{{ const o = {{ v: 0 }}; tl.fromTo(o, {{ v: 0 }}, {{ v: 64, duration: 0.7, ease: "power2.out", immediateRender: false, onUpdate: () => {{ document.querySelector("#fcn2").textContent = Math.round(o.v); }} }}, 111.6); }}
// torcida + Arthur Elias
foto("#f-time", 117.45, 125.50);
pop("#t-torcida", 118.04); pop("#t-foco", 123.70); pop("#t-arthur", 124.60);
tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: Math.floor({D} / 0.4) - 1 }}, 0);
tl.set({{}}, {{}}, {D});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos")
