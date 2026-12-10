"""Gera index.html do vídeo "CR7 x Al-Shabab" (Henrique Veiga). Tempos já na linha do tempo cortada (sem pausas).
Rodar: python3 gerar.py"""
D = 115.49
CUTS = [12.5, 19.08, 38.4, 51.24, 55.82, 69.2, 75.14, 89.78, 93.96, 96.74, 99.52, 111.48]
Z = [1.0, 1.08]  # zoom alternado a cada emenda (parece troca de câmera)

# Ganchos sobre o apresentador (uma palavra por vez, atrás do recorte): janela do recorte, palavras [t, texto, classe]
GANCHOS = [
    (0.0, 3.4, [(0.12, "FALTAM", "w"), (1.06, "12", "n")]),
    (16.9, 19.0, [(17.78, "CLÁSSICO", "w")]),
    (26.7, 28.7, [(27.18, "DÉRBI", "w")]),
    (75.2, 78.6, [(75.9, "988", "n")]),
    (88.0, 89.7, [(88.78, "MILÉSIMO", "w")]),
]

sfx = []  # (t, arquivo, duração, volume)
def s(t, f, v=0.4):
    dur = {"hit": 1.6, "whoosh-fino": 0.9, "tick": 0.5, "erro": 1.0, "acerto": 0.8, "whoosh-curto": 1.0}[f]
    sfx.append((round(t, 2), f, dur, v))

for a, b, ws in GANCHOS:
    for t, _, _ in ws:
        s(t, "hit", 0.55)

# cartões e fotos
s(3.3, "whoosh-curto", 0.35); s(7.5, "tick", 0.3); s(9.1, "whoosh-fino", 0.3); s(10.85, "tick", 0.3)
s(12.4, "whoosh-fino", 0.3); s(12.74, "tick", 0.3); s(15.3, "whoosh-fino", 0.25)
s(80.2, "whoosh-curto", 0.35); s(84.7, "tick", 0.3)
s(21.9, "whoosh-curto", 0.35); s(22.44, "tick", 0.3); s(24.3, "tick", 0.3); s(26.55, "whoosh-fino", 0.3)
for t in (28.8, 30.12, 32.04): s(t, "tick", 0.35)
s(41.2, "whoosh-fino", 0.3)
for t in (43.3, 45.54, 46.96, 48.7, 49.92): s(t, "tick", 0.38)
s(52.5, "acerto", 0.35)
s(57.55, "whoosh-curto", 0.4); s(61.26, "hit", 0.45)
s(62.3, "whoosh-fino", 0.3); s(62.6, "acerto", 0.3); s(63.2, "acerto", 0.3)
s(68.3, "hit", 0.4); s(69.72, "tick", 0.35); s(71.98, "tick", 0.35); s(73.86, "erro", 0.4)
s(85.9, "whoosh-fino", 0.3)
s(90.6, "whoosh-curto", 0.35)
for t in (92.82, 94.06, 96.84): s(t, "tick", 0.35)
for t in (99.62, 101.52, 102.2): s(t, "tick", 0.35)
s(112.6, "hit", 0.45)

cut_tags = "\n".join(
    f'<video id="cut-{i:02d}" class="clip" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 2)}" data-track-index="6" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:3"></video>'
    for i, (a, b, _) in enumerate(GANCHOS))
word_tags, word_js = [], []
for gi, (a, b, ws) in enumerate(GANCHOS):
    for wi, (t, txt, cls) in enumerate(ws):
        wid = f"g{gi}{wi}"
        word_tags.append(f'<div class="gw {cls}" id="{wid}" data-layout-allow-occlusion>{txt}</div>')
        end = ws[wi + 1][0] if wi + 1 < len(ws) else b - 0.05
        word_js.append(f'gancho("#{wid}", {t}, {round(end, 2)});')
    word_js.append(f'scrim({a}, {b});')
audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}-{f}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 4}" data-volume="{v}"></audio>'
    for i, (t, f, d, v) in enumerate(sfx))

zoom_js = []
for i, c in enumerate(CUTS):
    zoom_js.append(f'tl.to("#cam", {{ scale: {Z[(i + 1) % 2]}, duration: 0.45, ease: "power2.out" }}, {c});')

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
#scrim {{ position: absolute; inset: 0; z-index: 1; opacity: 0; background: linear-gradient(180deg, rgba(8,8,8,.88) 0%, rgba(8,8,8,.72) 38%, rgba(8,8,8,0) 58%); }}
.gw {{ position: absolute; left: 0; width: 1080px; text-align: center; z-index: 2; opacity: 0; color: #ffd318; white-space: nowrap; text-shadow: 0 8px 30px rgba(0,0,0,.55); }}
.gw.w {{ top: 465px; font-family: "Barlow Condensed"; font-weight: 700; font-size: 250px; line-height: 1; letter-spacing: .01em; }}
.gw.n {{ top: 255px; font-family: "Six Caps"; font-size: 480px; line-height: 1; }}
#flash {{ position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; pointer-events: none; }}
#vig {{ position: absolute; inset: 0; z-index: 5; pointer-events: none; background: radial-gradient(ellipse 85% 70% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,.4) 100%); }}
/* fotos de tela cheia */
.foto {{ position: absolute; inset: 0; z-index: 10; overflow: hidden; clip-path: inset(0 0 100% 0); }}
.foto img {{ position: absolute; left: -50px; top: -90px; width: 1180px; height: 2100px; object-fit: cover; }}
.foto .sh {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(0,0,0,.85) 100%); }}
.tag {{ position: absolute; left: 70px; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; line-height: 1; opacity: 0; }}
.tag.big {{ font-size: 150px; color: #0b0b0b; background: #ffd318; padding: 14px 30px 6px; }}
.tag.sm {{ font-size: 82px; color: #fff; }}
/* cartões na metade de baixo (abaixo do queixo) */
.card {{ position: absolute; left: 60px; width: 960px; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
.ttl {{ display: inline-block; background: #ffd318; color: #0b0b0b; font-size: 58px; line-height: 1; padding: 12px 24px 6px; margin-bottom: 14px; }}
.row {{ display: flex; align-items: center; gap: 26px; background: rgba(11,11,11,.9); border-left: 10px solid #ffd318; margin-bottom: 12px; padding: 8px 28px; opacity: 0; }}
.row .num {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 92px; color: #ffd318; min-width: 90px; text-align: center; line-height: 1.05; }}
.row .lb {{ font-size: 64px; color: #fff; line-height: 1.05; }}
.row .min {{ margin-left: auto; font-size: 54px; color: #ffd318; }}
.row .x {{ margin-left: auto; font-size: 54px; color: #ff4d4d; opacity: 0; }}
.chip {{ display: inline-block; background: rgba(11,11,11,.9); color: #fff; font-size: 70px; line-height: 1; padding: 16px 30px 10px; margin: 0 10px 14px 0; border-bottom: 8px solid #ffd318; opacity: 0; }}
.chip b {{ color: #ffd318; }}
#stamp {{ position: absolute; right: 0px; top: -118px; font-size: 92px; color: #0b0b0b; background: #ffd318; padding: 10px 26px 2px; transform: rotate(-7deg); opacity: 0; }}
#bar {{ height: 46px; background: rgba(255,255,255,.18); margin-top: 10px; }}
#barfill {{ height: 100%; width: 0%; background: #ffd318; }}
#barlb {{ display: flex; justify-content: space-between; font-size: 70px; color: #fff; margin-top: 8px; }}
#barlb b {{ color: #ffd318; }}
.fc {{ position: absolute; left: 772px; width: 262px; height: 150px; z-index: 12; opacity: 0; background: rgba(24,24,24,.94); border-radius: 22px; box-shadow: 0 16px 40px rgba(0,0,0,.45); padding: 14px 20px 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
.fc .lb {{ font-size: 30px; letter-spacing: .12em; color: rgba(255,255,255,.7); line-height: 1; }}
.fc .nm {{ font-family: "Barlow Semi Condensed"; font-weight: 800; font-size: 80px; color: #fff; line-height: 1; margin-top: 4px; }}
.fc .tg {{ position: absolute; right: 18px; bottom: 16px; font-size: 24px; color: #0b0b0b; background: #ffd318; border-radius: 8px; padding: 4px 9px 1px; }}
#fc-h {{ left: 46px; width: auto; height: auto; padding: 16px 24px 12px; white-space: nowrap; }}
#fc-h .nm {{ font-family: "Barlow Condensed"; font-weight: 700; font-size: 46px; color: #ffd318; }}
.bw img {{ filter: grayscale(1) contrast(1.15) brightness(.92); }}
.tj {{ position: absolute; left: 50px; z-index: 3; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; line-height: 1; color: #0b0b0b; background: #ffd318; padding: 14px 30px 6px; transform: rotate(-4deg); opacity: 0; }}
.dt {{ position: absolute; left: 60px; font-family: "EB Garamond", "DejaVu Serif", serif; font-style: italic; font-size: 64px; color: rgba(255,255,255,.92); opacity: 0; }}
#fim {{ position: absolute; left: 0; width: 1080px; top: 1280px; text-align: center; z-index: 12; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }}
#fim .a {{ display: inline-block; font-size: 64px; color: #fff; background: rgba(11,11,11,.9); padding: 12px 30px 6px; }}
#fim .b {{ display: block; margin: 12px auto 0; width: 900px; font-size: 120px; line-height: .95; color: #0b0b0b; background: #ffd318; padding: 20px 20px 10px; }}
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

  <div class="foto" id="b-sorri"><video id="v-sorri" class="clip" src="assets/video/x-cr7-sorri.mp4" data-start="3.3" data-media-start="0" data-duration="6.1" data-track-index="5" muted playsinline style="position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover"></video><div class="sh"></div>
    <div class="tj" id="t-fav" style="top:1420px;font-size:112px">ADVERSÁRIO FAVORITO</div></div>
  <div class="foto" id="b-foto1"><img src="assets/img/x-cr7-1.jpg" alt="Cristiano Ronaldo comemora gol contra o Al-Shabab" /><div class="sh"></div>
    <div class="tj" id="t-arabia" style="top:1440px;font-size:96px">NA ARÁBIA DESDE 2023</div></div>
  <div class="foto" id="b-corre"><video id="v-corre" class="clip" src="assets/video/x-cr7-corre.mp4" data-start="12.4" data-media-start="0" data-duration="3.0" data-track-index="5" muted playsinline style="position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover"></video><div class="sh"></div>
    <div class="tj" id="t-ingr" style="top:1440px;font-size:104px">1º INGREDIENTE</div></div>
  <div class="foto" id="b-foto2"><img src="assets/img/x-cr7-2.jpg" alt="Cristiano Ronaldo comemora com companheiro" /><div class="sh"></div>
    <div class="tj" id="t-grande" style="top:1440px;font-size:104px">MAIS UM JOGO GRANDE</div></div>

  <div class="foto" id="f-shabab">
    <img src="assets/img/shabab.jpg" alt="Jogador do Al-Shabab segurando figurinha rasgada do Al-Hilal" />
    <div class="sh"></div>
    <div class="tag big" id="t-shabab" style="top:1380px">AL-SHABAB</div>
    <div class="tag sm" id="t-riyadh" style="top:1560px">TAMBÉM É DE <span style="color:#ffd318">RIYADH</span></div>
  </div>

  <div class="foto bw" id="f-cr7">
    <img src="assets/img/cr7-comemora.jpg" alt="Cristiano Ronaldo comemora contra o Al-Shabab" />
    <div class="sh"></div>
    <div class="dt" id="t-raro" style="top:1300px">um raro…</div>
    <div class="tj" id="t-hat" style="top:1400px;font-size:122px">HAT-TRICK DE PÊNALTI</div>
  </div>

  <div class="card" id="c-ingr" style="top:1330px">
    <div class="chip" id="ch1"><b>✔</b> HISTÓRIA</div>
    <div class="chip" id="ch2"><b>✔</b> RIVALIDADE</div>
    <div class="chip" id="ch3"><b>✔</b> GRANDEZA</div>
  </div>

  <div class="fc" id="fc-h" style="top:330px"><div class="lb">NA SAUDI PRO LEAGUE</div><div class="nm">CR7 x AL-SHABAB</div></div>
  <div class="fc" id="fc0" style="top:330px"><div class="lb">JOGOS</div><div class="nm" id="fcn0">0</div><div class="tg">SPL</div></div>
  <div class="fc" id="fc1" style="top:500px"><div class="lb">DERROTAS</div><div class="nm" id="fcn1">0</div><div class="tg">INVICTO</div></div>
  <div class="fc" id="fc2" style="top:670px"><div class="lb">VITÓRIAS</div><div class="nm" id="fcn2">0</div></div>
  <div class="fc" id="fc3" style="top:840px"><div class="lb">GOLS</div><div class="nm" id="fcn3">0</div><div class="tg">ARTILHEIRO</div></div>
  <div class="fc" id="fc4" style="top:1010px"><div class="lb">ASSISTÊNCIA</div><div class="nm" id="fcn4">0</div></div>
  <div class="card" id="c-art" style="top:1330px">
    <div class="ttl">NA ERA SAUDI PRO LEAGUE</div>
    <div class="row" style="opacity:1"><span class="num">⚽</span><span class="lb">MAIOR ARTILHEIRO<br>DO CONFRONTO</span></div>
  </div>

  <div class="card" id="c-pen" style="top:1250px">
    <div class="dt" id="pen-dt" style="position:relative;left:0;font-size:56px;opacity:1">agosto de 2023</div><div class="ttl" style="transform:rotate(-2deg)">AL-NASSR x AL-SHABAB</div>
    <div id="stamp">PENALDO?</div>
    <div class="row" id="p1"><span class="num">1º</span><span class="lb">CR7 · GOL ✔</span><span class="min">13'</span></div>
    <div class="row" id="p2"><span class="num">2º</span><span class="lb">CR7 · GOL ✔</span><span class="min">38'</span></div>
    <div class="row" id="p3"><span class="num">3º</span><span class="lb" id="p3lb">CR7 DÁ A BOLA</span><span class="x" id="p3x">GHAREEB PERDEU ✘</span></div>
  </div>

  <div class="card" id="c-bar" style="top:1330px">
    <div class="ttl">RUMO AO MILÉSIMO</div>
    <div id="bar"><div id="barfill"></div></div>
    <div id="barlb"><span><b>988</b> GOLS</span><span>FALTAM <b>12</b></span></div>
  </div>

  <div class="card" id="c-poll" style="top:1250px">
    <div class="ttl">QUANDO SAI O MILÉSIMO?</div>
    <div class="row" id="o1"><span class="num">A</span><span class="lb">AINDA EM 2026</span></div>
    <div class="row" id="o2"><span class="num">B</span><span class="lb">PERTO DO ANIVERSÁRIO (FEV)</span></div>
    <div class="row" id="o3"><span class="num">C</span><span class="lb">NO FIM DA TEMPORADA</span></div>
  </div>

  <div class="card" id="c-cta" style="top:1350px;text-align:center">
    <div class="chip" id="k1">💬 COMENTA</div>
    <div class="chip" id="k2">👍 CURTE</div>
    <div class="chip" id="k3">SEGUE O <b>GOAT</b></div>
  </div>

  <div id="fim"><span class="a">O GOAT É A VERDADEIRA</span><span class="b">CASA DO FUTEBOL SAUDITA</span></div>

  <div id="flash"></div>
  <img id="logo" class="clip" data-layout-ignore src="assets/img/mosca-goat.png" data-start="0" data-duration="{D}" data-track-index="3" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:100" />
  <div id="grain" class="clip" data-start="0" data-duration="{D}" data-track-index="11" style="position:absolute;inset:0;overflow:hidden;z-index:50;pointer-events:none"><img id="grain-img" src="assets/img/grain.png" alt="" style="position:absolute;left:-180px;top:-320px;width:1440px;height:2560px;opacity:.07;mix-blend-mode:overlay" /></div>

  <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{D}" data-media-start="0" data-track-index="10" data-volume="0.035" data-fade-in="0.5" data-fade-out="2"></audio>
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
// cortina de foto (borda definida, sem fade)
function foto(sel, a, b, sai = true) {{
  tl.fromTo(sel, {{ clipPath: "inset(0 0 100% 0)" }}, {{ clipPath: "inset(0 0 0% 0)", duration: 0.35, ease: "power3.inOut", immediateRender: false }}, a);
  tl.fromTo(sel + " img", {{ scale: 1.12 }}, {{ scale: 1.0, duration: b - a, ease: "none", immediateRender: false }}, a);
  if (sai) tl.to(sel, {{ clipPath: "inset(100% 0 0% 0)", duration: 0.3, ease: "power3.in" }}, b - 0.3);
  else tl.set(sel, {{ clipPath: "inset(100% 0 0% 0)" }}, b);
}}
function pop(sel, t, from) {{
  tl.fromTo(sel, from || {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }}, t);
}}
function card(sel, a, b) {{
  tl.fromTo(sel, {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }}, a);
  tl.to(sel, {{ opacity: 0, y: 40, duration: 0.2, ease: "power2.in" }}, b - 0.2);
}}
foto("#b-sorri", 3.3, 9.4, false);
tl.fromTo("#t-fav", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }}, 7.5);
foto("#b-foto1", 9.1, 12.5, false);
tl.fromTo("#t-arabia", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }}, 10.85);
foto("#b-corre", 12.4, 15.4);
tl.fromTo("#t-ingr", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }}, 12.74);
foto("#b-foto2", 80.2, 85.9);
tl.fromTo("#t-grande", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "back.out(1.6)", immediateRender: false }}, 84.7);
foto("#f-shabab", 21.95, 26.75);
pop("#t-shabab", 22.4); pop("#t-riyadh", 24.25);
card("#c-ingr", 28.7, 38.35);
pop("#ch1", 28.75, {{ opacity: 0, y: 40 }}); pop("#ch2", 30.07, {{ opacity: 0, y: 40 }}); pop("#ch3", 31.99, {{ opacity: 0, y: 40 }});
// floating cards (referência do dono): entram flutuando, número conta até o valor, balançam de leve
function fcard(sel, t, end) {{
  tl.fromTo(sel, {{ opacity: 0, x: 60, scale: 0.85 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "back.out(1.7)", immediateRender: false }}, t);
  tl.fromTo(sel, {{ y: 0 }}, {{ y: -8, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((end - t - 0.4) / 1.2) - 1), immediateRender: false }}, t + 0.4);
  tl.to(sel, {{ opacity: 0, x: 60, duration: 0.2, ease: "power2.in" }}, end - 0.2);
}}
fcard("#fc-h", 41.3, 51.2);
[[43.25, 7], [45.5, 0], [46.92, 6], [48.66, 7], [49.88, 1]].forEach(([t, n], i) => {{
  fcard("#fc" + i, t, 51.2);
  const o = {{ v: 0 }};
  tl.fromTo(o, {{ v: 0 }}, {{ v: n, duration: 0.5, ease: "power2.out", immediateRender: false, onUpdate: () => {{ document.querySelector("#fcn" + i).textContent = Math.round(o.v); }} }}, t + 0.05);
}});
card("#c-art", 52.45, 55.8);
foto("#f-cr7", 57.6, 62.45);
tl.fromTo("#t-raro", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, 61.0); tl.fromTo("#t-hat", {{ opacity: 0, scale: 1.4 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, 61.26);
card("#c-pen", 62.3, 75.1);
pop("#p1", 62.55); pop("#p2", 63.15);
tl.fromTo("#stamp", {{ opacity: 0, scale: 2 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "power4.out", immediateRender: false }}, 68.3);
pop("#p3", 69.68);
tl.to("#p3lb", {{ opacity: 0, duration: 0.15 }}, 73.7);
tl.fromTo("#p3x", {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.25, ease: "back.out(2)", immediateRender: false }}, 73.82);
tl.fromTo("#p3x", {{ x: 0 }}, {{ keyframes: {{ x: [0, -10, 8, -5, 0] }}, duration: 0.3, immediateRender: false }}, 74.1);
card("#c-bar", 85.95, 89.75);
tl.fromTo("#barfill", {{ width: "0%" }}, {{ width: "98.8%", duration: 1.4, ease: "power3.out", immediateRender: false }}, 86.1);
card("#c-poll", 90.6, 99.5);
pop("#o1", 92.78); pop("#o2", 94.02); pop("#o3", 96.8);
card("#c-cta", 99.55, 109.6);
pop("#k1", 99.58, {{ opacity: 0, y: 40 }}); pop("#k2", 101.48, {{ opacity: 0, y: 40 }}); pop("#k3", 102.16, {{ opacity: 0, y: 40 }});
tl.fromTo("#fim", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power3.out", immediateRender: false }}, 111.55);
tl.fromTo("#fim .b", {{ scale: 1.25, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.22, ease: "power4.out", immediateRender: false }}, 112.6);
tl.fromTo("#grain-img", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: Math.floor({D} / 0.4) - 1 }}, 0);
tl.set({{}}, {{}}, {D});
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos")
