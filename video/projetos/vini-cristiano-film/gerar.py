"""Gera index.html do vídeo "Vini Cristiano" (rumo ao milésimo). Tempos na linha do tempo de assets/video/base.mp4
(montar.py: bruto sem pausas + trecho da entrevista do CR7 em 5,74–14,79). Rodar: python3 gerar.py"""
D = 48.99
CARD = (5.74, 14.79)  # trecho da entrevista (cartão 4:5 já queimado na base)
# zoom por trecho do apresentador (alterna a cada emenda, transição suave de 0,45 s)
ZOOM = [(0.0, 1.0), (CARD[0], 1.0), (CARD[1], 1.08), (21.77, 1.0), (26.45, 1.08), (28.91, 1.0)]
DESCE = 70  # nos ganchos o quadro desce para a palavra caber entre a mosca e a cabeça

GANCHOS = [
    (0.0, 3.6, [(0.15, "CR7"), (2.12, "OBCECADO?"), (2.88, "1000")]),
    (16.4, 18.3, [(16.5, "OBCECADOS")]),
    (33.7, 35.05, [(33.97, "12")]),
]

sfx = []
import subprocess
def _dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 f"assets/sfx-limpo/{f}.wav"], capture_output=True, text=True).stdout)
# paleta nova (ajuste 1: nada dos sons dos últimos vídeos) e alternada a cada uso
_rod = {"imp": ["impacto-a", "impacto-b", "impacto-c"], "sw": ["swipe-a", "swipe-b", "swipe-d", "swipe-c"],
        "foto": ["shutter-a", "shutter-b", "shutter-c", "lente"], "ui": ["ui-a", "hud-a", "ui-b", "hud-b"]}
_k = {k: 0 for k in _rod}
def s(t, f, v=0.4):
    if f in _rod:
        f, _k[f] = _rod[f][_k[f] % len(_rod[f])], _k[f] + 1
    sfx.append((round(t, 2), f, round(_dur(f), 3), v))

for a, b, ws in GANCHOS:
    for t, _ in ws:
        s(t, "imp", 0.42)
s(3.62, "sw", 0.3)                                           # cartão exclusiva
s(5.72, "swipe-d", 0.32); s(5.95, "ui", 0.26)                # entra a entrevista
for t in (8.35, 9.17, 10.61, 13.73): s(t, "ui", 0.24)        # frases do CR7
s(14.77, "sw", 0.3)                                          # volta ao apresentador
s(19.2, "sw", 0.28); s(20.71, "ui", 0.26)                    # Al-Awwal Park / casa do Al-Nassr
s(21.85, "sw", 0.26); s(22.3, "ui", 0.26)                    # Saudi Pro League
s(23.23, "foto", 0.4); s(25.63, "sw", 0.26)                  # foto 1 + tarja
s(26.43, "foto", 0.4); s(27.03, "sw", 0.24); s(28.19, "sw", 0.24)
s(28.89, "foto", 0.4); s(30.79, "impacto-c", 0.36)           # rumo ao gol 1000
s(32.68, "sw", 0.28)
s(35.07, "sw", 0.28); s(35.2, "rise-relogio", 0.3)           # barra 988
s(37.48, "foto", 0.4); s(37.97, "sw", 0.26)
s(39.98, "sw", 0.28); s(40.33, "ui", 0.24)
for t in (44.05, 45.37, 46.15): s(t, "ui", 0.26)
s(47.29 - 1.45, "reverso", 0.3); s(47.29, "impacto-fim", 0.4)

cut_tags = "\n".join(
    f'<video id="cut-{i:02d}" class="clip" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 2)}" data-track-index="6" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:3"></video>'
    for i, (a, b, _) in enumerate(GANCHOS))
# fundo do próprio vídeo desfocado atrás do recorte (efeito retrato), no lugar do degradê preto reprovado
desf_tags = "\n".join(
    f'<video id="desf-{i:02d}" class="clip desf" src="assets/video/base.mp4" data-start="{a}" data-media-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="5" data-layout-allow-occlusion muted playsinline></video>'
    for i, (a, b, _) in enumerate(GANCHOS))
word_tags, word_js = [], []
for gi, (a, b, ws) in enumerate(GANCHOS):
    for wi, (t, txt) in enumerate(ws):
        wid = f"g{gi}{wi}"
        word_tags.append(f'<div class="gw" id="{wid}" data-layout-allow-occlusion>{txt}</div>')
        end = ws[wi + 1][0] if wi + 1 < len(ws) else b - 0.05
        word_js.append(f'gancho("#{wid}", {t}, {round(end, 2)});')
audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}-{f}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 4}" data-volume="{v}"></audio>'
    for i, (t, f, d, v) in enumerate(sfx))

def zoom_em(t):
    z = 1.0
    for a, v in ZOOM:
        if t >= a: z = v
    return z
cam_js = ['tl.set("#cam", { scale: 1, y: 0 }, 0);']
for a, z in ZOOM[1:]:
    if a == CARD[0]: cam_js.append(f'tl.set("#cam", {{ scale: 1, y: 0 }}, {a});')
    else: cam_js.append(f'tl.fromTo("#cam", {{ scale: {zoom_em(a - 0.01)} }}, {{ scale: {z}, duration: 0.45, ease: "power2.out", immediateRender: false }}, {a});')
for a, b, _ in GANCHOS:
    cam_js.append(f'tl.set("#cam", {{ scale: 1.1, y: {DESCE} }}, {a}); tl.set("#cam", {{ scale: {zoom_em(b)}, y: 0 }}, {b});')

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
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
#cam {{ position: absolute; inset: 0; transform-origin: 50% 36%; }}
#pres {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }}
.desf {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; filter: blur(14px); }}
.gw {{ position: absolute; left: 0; top: 245px; width: 1080px; text-align: center; z-index: 2; opacity: 0; color: #ffd318; white-space: nowrap; font-family: "Barlow Condensed"; font-weight: 700; font-size: 205px; line-height: 1; -webkit-text-stroke: 10px #0b0b0b; paint-order: stroke fill; text-shadow: 0 6px 18px rgba(0,0,0,.28); }}
#flash {{ position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; pointer-events: none; }}
#vig {{ position: absolute; inset: 0; z-index: 5; pointer-events: none; background: radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,.4) 100%); }}
.foto {{ position: absolute; inset: 0; z-index: 10; overflow: hidden; clip-path: inset(0 0 100% 0); }}
.foto .bg {{ position: absolute; left: -120px; top: -120px; width: 1320px; height: 2160px; object-fit: cover; filter: blur(34px) brightness(.42) saturate(.9); }}
.foto .cd {{ position: absolute; left: 50%; overflow: hidden; border: 8px solid #ffd318; border-radius: 18px; box-shadow: 0 30px 70px rgba(0,0,0,.55); }}
.foto .cd img {{ display: block; width: 100%; height: 100%; object-fit: cover; }}
.foto .sh {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0) 55%, rgba(0,0,0,.6) 100%); }}
.foto::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 12px; background: #ffd318; }}
.tj {{ position: absolute; left: 50px; z-index: 3; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; line-height: 1; color: #0b0b0b; background: #ffd318; padding: 14px 30px 6px; transform: rotate(-4deg); opacity: 0; white-space: nowrap; }}
.card {{ position: absolute; left: 60px; width: 960px; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
.ttl {{ display: inline-block; background: #ffd318; color: #0b0b0b; font-size: 58px; line-height: 1; padding: 12px 24px 6px; margin-bottom: 14px; }}
.chip {{ display: inline-block; background: rgba(11,11,11,.9); color: #fff; font-size: 70px; line-height: 1; padding: 16px 30px 10px; margin: 0 10px 14px 0; border-bottom: 8px solid #ffd318; opacity: 0; }}
.chip b {{ color: #ffd318; }}
#bar {{ height: 46px; background: rgba(255,255,255,.18); margin-top: 10px; }}
#barfill {{ height: 100%; width: 0%; background: #ffd318; }}
#barlb {{ display: flex; justify-content: space-between; font-size: 70px; color: #fff; margin-top: 8px; text-shadow: 0 3px 12px rgba(0,0,0,.6); }}
#barlb b {{ color: #ffd318; }}
.fc {{ position: absolute; left: 60px; z-index: 12; opacity: 0; background: rgba(24,24,24,.94); border-radius: 22px; box-shadow: 0 16px 40px rgba(0,0,0,.45); padding: 16px 28px 12px; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; white-space: nowrap; }}
.fc .lb {{ font-size: 34px; letter-spacing: .12em; color: rgba(255,255,255,.7); line-height: 1; }}
.fc .nm {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 76px; color: #fff; line-height: 1.05; margin-top: 6px; }}
.fc .nm b {{ color: #ffd318; }}
#frame {{ position: absolute; left: 34px; top: 324px; width: 1012px; height: 1262px; border: 6px solid #ffd318; border-radius: 4px; z-index: 11; opacity: 0; }}
#exc {{ position: absolute; left: 34px; top: 262px; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; font-size: 44px; line-height: 1; color: #0b0b0b; background: #ffd318; padding: 10px 20px 4px; text-transform: uppercase; }}
#nome {{ position: absolute; left: 34px; top: 1612px; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
#nome .a {{ display: block; font-size: 96px; color: #fff; line-height: 1; }}
#nome .b {{ display: inline-block; font-size: 46px; color: #0b0b0b; background: #ffd318; padding: 8px 18px 2px; margin-top: 10px; }}
.q {{ position: absolute; left: 0; width: 1080px; top: 1640px; text-align: center; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; font-size: 96px; line-height: 1; color: #ffd318; text-transform: uppercase; text-shadow: 0 6px 24px rgba(0,0,0,.7); white-space: nowrap; }}
#arroba {{ position: absolute; left: 0; width: 1080px; top: 1640px; text-align: center; z-index: 12; opacity: 0; }}
#arroba span {{ display: inline-block; font-family: "Barlow Condensed"; font-weight: 700; font-size: 124px; line-height: 1; color: #0b0b0b; background: #ffd318; padding: 18px 36px 8px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="cam">
    <video id="pres" class="clip" src="assets/video/base.mp4" data-start="0" data-duration="{D}" data-track-index="0" data-has-audio="true" playsinline></video>
    {desf_tags}
    {''.join(word_tags)}
    {cut_tags}
  </div>
  <div id="vig"></div>

  <div id="frame"></div>
  <div id="exc">Entrevista exclusiva · Canal GOAT</div>
  <div id="nome"><span class="a">Cristiano Ronaldo</span><span class="b">Al-Nassr</span></div>
  <div class="q" id="q1">"Chegar a mil gols"</div>
  <div class="q" id="q2">"Mas não com obsessão"</div>
  <div class="q" id="q3">"Com naturalidade"</div>
  <div class="q" id="q4">"Vai acontecer"</div>

  <div class="fc" id="fc-ex" style="top:1440px"><div class="lb">Entrevista exclusiva</div><div class="nm">NO CANAL <b>GOAT</b></div></div>

  <div class="fc" id="fc-park" style="top:1440px"><div class="lb">📍 Riyadh · Arábia Saudita</div><div class="nm">AL-AWWAL <b>PARK</b></div></div>
  <div class="fc" id="fc-casa" style="top:1640px"><div class="nm" style="font-size:60px;margin:0">CASA DO <b>AL-NASSR</b></div></div>

  <div class="card" id="c-spl" style="top:1450px">
    <div class="chip" id="sp1">TODA <b>RODADA</b></div><br>
    <div class="chip" id="sp2">SAUDI PRO LEAGUE</div>
  </div>

  <div class="foto" id="f1"><img class="bg" src="assets/img/cr7-aquecimento.jpg" alt="" /><div class="cd" style="width:840px;height:1050px;top:330px;margin-left:-420px;transform:rotate(-2deg)"><img src="assets/img/cr7-aquecimento.jpg" alt="Cristiano Ronaldo no aquecimento do Al-Nassr" /></div><div class="sh"></div>
    <div class="tj" id="t-beira" style="top:1440px;font-size:108px">À BEIRA DO GRAMADO</div></div>
  <div class="foto" id="f2"><img class="bg" src="assets/img/cr7-capitao.jpg" alt="" /><div class="cd" style="width:840px;height:1050px;top:300px;margin-left:-420px;transform:rotate(2deg)"><img src="assets/img/cr7-capitao.jpg" alt="Cristiano Ronaldo de braçadeira de capitão do Al-Nassr" /></div><div class="sh"></div>
    <div class="tj" id="t-perto" style="top:1380px;font-size:120px">DE PERTO</div>
    <div class="tj" id="t-det" style="top:1540px;font-size:96px;background:#fff">COM TODOS OS DETALHES</div></div>
  <div class="foto" id="f3"><img class="bg" src="assets/img/cr7-chute.jpg" alt="" /><div class="cd" style="width:1000px;height:469px;top:640px;margin-left:-500px;transform:rotate(-1.5deg)"><img src="assets/img/cr7-chute.jpg" alt="Cristiano Ronaldo finaliza pelo Al-Nassr" /></div><div class="sh"></div>
    <div class="tj" id="t-rumo" style="top:1440px;font-size:124px">RUMO AO GOL 1000</div></div>
  <div class="foto" id="f4"><img class="bg" src="assets/img/cr7-cabecada.jpg" alt="" /><div class="cd" style="width:840px;height:862px;top:420px;margin-left:-420px;transform:rotate(1.5deg)"><img src="assets/img/cr7-cabecada.jpg" alt="Cristiano Ronaldo cabeceia pelo Al-Nassr" /></div><div class="sh"></div>
    <div class="tj" id="t-nada" style="top:1440px;font-size:108px">NADA PASSA BATIDO</div></div>

  <div class="card" id="c-bar" style="top:1440px">
    <div class="ttl">RUMO AO MILÉSIMO</div>
    <div id="bar"><div id="barfill"></div></div>
    <div id="barlb"><span><b>988</b> GOLS</span><span>FALTAM <b>12</b></span></div>
  </div>

  <div class="fc" id="fc-rod" style="top:1440px"><div class="lb">📍 Al-Awwal Park</div><div class="nm">PRESENÇA EM <b>TODA RODADA</b></div></div>

  <div class="card" id="c-cta" style="top:1430px;text-align:center">
    <div class="chip" id="k1">ACOMPANHE</div>
    <div class="chip" id="k2">A JORNADA</div><br>
    <div class="chip" id="k3">RUMO AO <b>1000</b></div>
  </div>
  <div id="arroba"><span>@CANALGOATBR</span></div>

  <div id="flash"></div>
  <img id="logo" class="clip" data-layout-ignore src="assets/img/mosca-goat.png" data-start="0" data-duration="{D}" data-track-index="3" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:100" />
  <div id="grain" class="clip" data-start="0" data-duration="{D}" data-track-index="11" style="position:absolute;inset:0;overflow:hidden;z-index:50;pointer-events:none"><img id="grain-img" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.06;mix-blend-mode:overlay" /></div>

  <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{D}" data-media-start="0" data-track-index="10" data-volume="0.02" data-fade-in="0.5" data-fade-out="1.5"></audio>
{audio_tags}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam_js)}
function shake(t) {{
  tl.fromTo("#cam", {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, -16, 12, -6, 3, 0], rotation: [0, -0.5, 0.4, -0.2, 0, 0] }}, duration: 0.3, ease: "none", immediateRender: false }}, t + 0.02);
  tl.fromTo("#flash", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, t);
}}
function gancho(sel, a, b) {{
  tl.fromTo(sel, {{ opacity: 0, scale: 1.45, y: -30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.22, ease: "power4.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, duration: 0.08 }}, b);
  shake(a);
}}
{chr(10).join(word_js)}
// cortina de foto (borda definida + friso amarelo); de uma foto para a outra a nova cobre a anterior
function foto(sel, a, b, sai = true) {{
  tl.fromTo(sel, {{ clipPath: "inset(0 0 100% 0)" }}, {{ clipPath: "inset(0 0 0% 0)", duration: 0.35, ease: "power3.inOut", immediateRender: false }}, a);
  tl.fromTo(sel + " .bg", {{ scale: 1.1 }}, {{ scale: 1.0, duration: b - a, ease: "none", immediateRender: false }}, a);
  tl.fromTo(sel + " .cd img", {{ scale: 1.0 }}, {{ scale: 1.07, duration: b - a, ease: "none", immediateRender: false }}, a);
  tl.fromTo(sel + " .cd", {{ y: 90, scale: 0.92 }}, {{ y: 0, scale: 1, duration: 0.5, ease: "back.out(1.4)", immediateRender: false }}, a + 0.05);
  tl.fromTo(sel + " .cd", {{ y: 0 }}, {{ y: -10, duration: 1.0, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((b - a - 0.55) / 1.0) - 1), immediateRender: false }}, a + 0.55);
  if (sai) tl.to(sel, {{ clipPath: "inset(100% 0 0% 0)", duration: 0.3, ease: "power3.in" }}, b - 0.3);
  else tl.set(sel, {{ clipPath: "inset(100% 0 0% 0)" }}, b);
}}
function pop(sel, t, from) {{
  tl.fromTo(sel, from || {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }}, t);
}}
function out(sel, t) {{ tl.to(sel, {{ opacity: 0, duration: 0.15 }}, t - 0.15); }}
function card(sel, a, b) {{
  tl.fromTo(sel, {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, y: 40, duration: 0.2, ease: "power2.in" }}, b - 0.2);
}}
// floating card: entra flutuando, balança de leve
function fcard(sel, t, end) {{
  tl.fromTo(sel, {{ opacity: 0, x: -60, scale: 0.85 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)", immediateRender: false }}, t);
  tl.fromTo(sel, {{ y: 0 }}, {{ y: -8, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((end - t - 0.4) / 0.9) - 1), immediateRender: false }}, t + 0.4);
  tl.to(sel, {{ opacity: 0, x: -60, duration: 0.2, ease: "power2.in" }}, end - 0.2);
}}
fcard("#fc-ex", 3.62, 5.74);
// entrevista
tl.set(["#frame", "#exc"], {{ opacity: 1 }}, {CARD[0]}); tl.set(["#frame", "#exc"], {{ opacity: 0 }}, {CARD[1]});
tl.fromTo("#frame", {{ scale: 1.04 }}, {{ scale: 1, duration: 0.3, ease: "power3.out", immediateRender: false }}, {CARD[0]});
tl.fromTo("#nome", {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }}, 5.95);
out("#nome", 8.35);
[["#q1", 8.35, 9.17], ["#q2", 9.17, 10.61], ["#q3", 10.61, 13.73], ["#q4", 13.73, {CARD[1]}]].forEach(([q, a, b]) => {{
  tl.fromTo(q, {{ opacity: 0, scale: 1.3 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "power4.out", immediateRender: false }}, a);
  tl.set(q, {{ opacity: 0 }}, b);
}});
fcard("#fc-park", 19.2, 21.77);
fcard("#fc-casa", 20.71, 21.77);
card("#c-spl", 21.85, 23.3);
pop("#sp1", 21.87, {{ opacity: 0, y: 40 }}); pop("#sp2", 22.3, {{ opacity: 0, y: 40 }});
foto("#f1", 23.25, 26.8, false);
pop("#t-beira", 25.63, {{ opacity: 0, x: -80 }});
foto("#f2", 26.45, 29.25, false);
pop("#t-perto", 27.03, {{ opacity: 0, x: -80 }}); pop("#t-det", 28.19, {{ opacity: 0, x: -80 }});
foto("#f3", 28.91, 32.7);
tl.fromTo("#t-rumo", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, 30.79);
card("#c-bar", 35.07, 37.75);
tl.fromTo("#barfill", {{ width: "0%" }}, {{ width: "98.8%", duration: 1.2, ease: "power3.out", immediateRender: false }}, 35.2);
foto("#f4", 37.48, 40.0);
pop("#t-nada", 37.97, {{ opacity: 0, x: -80 }});
fcard("#fc-rod", 40.05, 42.93);
card("#c-cta", 43.0, 47.29);
pop("#k1", 44.05, {{ opacity: 0, y: 40 }}); pop("#k2", 45.37, {{ opacity: 0, y: 40 }}); pop("#k3", 46.15, {{ opacity: 0, y: 40 }});
tl.fromTo("#arroba", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, 47.29);
shake(47.29);
tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: Math.max(0, Math.floor({D} / 0.4) - 1) }}, 0);
tl.set({{}}, {{}}, {D});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos")
