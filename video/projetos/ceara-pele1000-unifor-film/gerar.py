"""Gera index.html do vídeo "Ceará estraga a festa do jogo mil de Pelé" (Branded Content Unifor 10).
Referências: (1) apresentadora clean com textos e interface; (2) colagem editorial com recortes e papel.
Tempos já na linha do tempo cortada (sem pausas). Rodar: python3 gerar.py"""
import json, random

D = 58.33
EMENDAS = [6.09, 7.67, 13.68, 16.98, 19.86, 25.14, 27.58, 36.55, 44.12, 49.01, 51.89]
# janelas do recorte (assets/cut/gancho-NN.webm), na ordem em que recorte_ganchos.py foi chamado
CUTS = [(0.0, 5.6), (13.8, 16.95), (17.0, 19.95), (25.2, 27.75), (30.9, 34.35), (37.1, 38.5), (50.4, 51.85)]

random.seed(7)


def rasgo(lados="tb", n=26, amp=2.2):
    """clip-path de papel rasgado (bordas irregulares em cima/embaixo)"""
    top = [(i * 100 / n, random.uniform(0, amp)) for i in range(n + 1)] if "t" in lados else [(0, 0), (100, 0)]
    bot = [(100 - i * 100 / n, 100 - random.uniform(0, amp)) for i in range(n + 1)] if "b" in lados else [(100, 100), (0, 100)]
    return "polygon(" + ",".join(f"{x:.1f}% {y:.1f}%" for x, y in top + bot) + ")"


sfx = []


def s(t, f, v=0.45):
    sfx.append((round(t, 2), f, v))


# ---------- efeitos sonoros (todo movimento com causa na tela) ----------
s(0.1, "hit-b", 0.5)            # pílula "você sabia?"
s(1.22, "hit-a", 0.55)          # CEARÁ
s(2.62, "sw-d", 0.4); s(2.85, "mouse", 0.35)  # ESTRAGAR + elipse
s(3.3, "blur", 0.35)            # desfoque de transição
s(3.92, "hit-c", 0.45); s(4.1, "click", 0.3); s(4.3, "click", 0.3)  # FESTA + cartões
s(6.18, "sw-b", 0.35)           # texto em arco
s(7.62, "sw-a", 0.45)           # cortina para a colagem da data
s(8.14, "shutter-v", 0.35); s(9.1, "hit-b", 0.5)
s(9.8, "blur", 0.35)
s(10.05, "click", 0.3); s(11.95, "sw-e", 0.4); s(12.68, "click", 0.3)
s(13.78, "zoom", 0.4); s(13.92, "hit-c", 0.5)   # 1000
s(15.12, "sw-c", 0.4); s(15.72, "papel", 0.4)   # tiras do Pelé
s(16.95, "sw-a", 0.45); s(17.2, "sw-b", 0.3); s(19.08, "hit-a", 0.5)  # estádio / ABARROTADO
s(19.95, "sw-d", 0.3)
for t in (20.1, 20.32, 20.55, 20.78, 21.0):
    s(t, "shutter", 0.3)        # polaroides caindo
s(20.7, "sw-e", 0.35); s(21.48, "click", 0.3)
s(21.98, "papel", 0.45); s(22.15, "sw-c", 0.3)  # recortes de jornal
s(25.05, "sw-d", 0.3)
s(25.22, "hit-neg", 0.45)       # negativo
s(25.35, "riser", 0.4)
s(27.16, "hit-a", 0.6)          # CEARÁ (troca de trilha)
s(27.7, "shutter-v", 0.35); s(28.2, "shutter-v", 0.3); s(28.9, "click", 0.3)  # painéis
s(29.55, "blur", 0.35)
s(29.95, "hit-b", 0.5)          # VOZÃO
s(31.08, "hit-c", 0.45)         # ALMA
s(31.68, "click", 0.3)
s(33.2, "hit-a", 0.5); s(33.3, "torcida", 0.22)  # VIRADA
s(33.82, "sw-a", 0.4); s(33.88, "hit-b", 0.5)    # placar
s(35.22, "click", 0.35); s(35.98, "click", 0.35)
s(36.55, "sw-d", 0.35)
s(37.15, "hit-c", 0.5); s(37.5, "zoom", 0.35)
s(38.9, "shutter-v", 0.35); s(40.15, "click", 0.3)
s(41.15, "sw-a", 0.4); s(41.5, "mouse", 0.35)    # jornal + elipse
s(42.42, "shutter", 0.35); s(42.75, "sw-b", 0.3)
s(44.05, "blur", 0.35)
s(45.7, "ui", 0.35); s(46.3, "click", 0.3); s(47.25, "click", 0.3)
s(49.08, "sw-b", 0.35)
s(50.85, "hit-a", 0.5); s(51.36, "click", 0.3)
s(53.7, "hit-b", 0.45); s(54.12, "sw-e", 0.35); s(54.88, "zoom", 0.35)
s(56.7, "hit-c", 0.4); s(57.0, "tecla", 0.35); s(57.62, "mouse", 0.4); s(57.85, "ui", 0.3)

import subprocess
DUR = {f: float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"assets/sfx-limpo/{f}.wav"],capture_output=True,text=True).stdout) for f in {x[1] for x in sfx}}
cut_tags = "\n    ".join(
    f'<video id="cut-{i:02d}" class="clip" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 2)}" data-track-index="{6 + i % 2}" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover;z-index:3"></video>'
    for i, (a, b) in enumerate(CUTS))
audio_tags = "\n".join(
    f'<audio id="sfx-{i:02d}" class="clip" src="assets/sfx-limpo/{f}.wav" data-start="{t}" data-duration="{DUR[f]}" data-track-index="{20 + i % 5}" data-volume="{v}"></audio>'
    for i, (t, f, v) in enumerate(sfx))
zoom_js = "\n".join(f'tl.to("#cam", {{ scale: {[1.08, 1.0][i % 2]}, duration: 0.45, ease: "power2.inOut" }}, {c - 0.05});' for i, c in enumerate(EMENDAS))

RASGO1, RASGO2, RASGO3 = rasgo(), rasgo("b"), rasgo("t")

HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face { font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }
@font-face { font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }
@font-face { font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }
@font-face { font-family: "Caveat"; font-weight: 700; src: url("assets/fonts/Caveat-700-latin.woff2") format("woff2"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; }
#stage { position: absolute; inset: 0; overflow: hidden; }
#cam { position: absolute; inset: 0; transform-origin: 50% 30%; }
#pres { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 0; }
/* fundos trocados atrás do recorte (referência 2) */
.plate { position: absolute; inset: -60px; z-index: 1; opacity: 0; }
.ht-y { background: radial-gradient(circle, rgba(11,11,11,.22) 2.4px, transparent 2.8px) 0 0/16px 16px, #ffd318; }
.ht-k { background: radial-gradient(circle, rgba(255,211,24,.22) 2.4px, transparent 2.8px) 0 0/16px 16px, #0b0b0b; }
.plate img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; filter: grayscale(1) contrast(1.1) brightness(.7) blur(3px); }
.plate .dots { position: absolute; inset: 0; background: radial-gradient(circle, rgba(0,0,0,.35) 2px, transparent 2.6px) 0 0/12px 12px; mix-blend-mode: multiply; }
/* palavras atrás da cabeça */
.gw { position: absolute; left: 0; width: 1080px; text-align: center; z-index: 2; opacity: 0; white-space: nowrap; line-height: .9; }
.heavy { font-family: "Barlow Semi Condensed"; font-weight: 800; text-transform: uppercase; letter-spacing: -.01em; }
.cond { font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; }
.scr { font-family: "Caveat"; font-weight: 700; }
.yel { color: #ffd318; -webkit-text-stroke: 5px #0b0b0b; paint-order: stroke fill; }
.blk { color: #0b0b0b; }
.wht { color: #fff; }
/* pílula preta (etiqueta da referência 1) */
.pill { position: absolute; z-index: 12; opacity: 0; background: #0b0b0b; color: #fff; border-radius: 999px; padding: 10px 30px 8px; font-family: "Barlow Condensed"; font-weight: 700; font-size: 50px; line-height: 1; white-space: nowrap; box-shadow: 0 10px 26px rgba(0,0,0,.25); }
.pill b { color: #ffd318; }
.pill.y { background: #ffd318; color: #0b0b0b; }
/* cartões flutuantes de interface */
.card { position: absolute; z-index: 12; opacity: 0; background: #fff; border-radius: 26px; padding: 14px; box-shadow: 0 24px 50px rgba(0,0,0,.28); }
.card img { display: block; width: 100%; border-radius: 16px; object-fit: cover; filter: grayscale(1) contrast(1.1); }
.card .lb { font-family: "Barlow Condensed"; font-weight: 700; font-size: 40px; color: #0b0b0b; padding: 10px 6px 2px; text-transform: uppercase; line-height: 1; }
.card .lb b { color: #0b0b0b; background: #ffd318; padding: 2px 8px 0; border-radius: 6px; }
.deco { position: absolute; z-index: 11; opacity: 0; font-family: "Barlow Condensed"; font-weight: 700; color: #0b0b0b; font-size: 54px; line-height: 1; }
.ring { position: absolute; z-index: 11; opacity: 0; width: 34px; height: 34px; border: 5px solid #ffd318; border-radius: 50%; }
/* polaroides */
.pol { position: absolute; z-index: 12; opacity: 0; background: #f6f1e6; padding: 16px 16px 56px; box-shadow: 0 18px 40px rgba(0,0,0,.35); }
.pol img { display: block; object-fit: cover; filter: grayscale(1) contrast(1.15); }
/* telas cheias de colagem (referência 2) */
.full { position: absolute; inset: 0; z-index: 20; overflow: hidden; clip-path: inset(0 100% 0 0); }
.paper { background: radial-gradient(circle, rgba(11,11,11,.09) 2px, transparent 2.5px) 0 0/14px 14px, #efe7d4; }
.edge { position: absolute; left: 0; top: 0; bottom: 0; width: 14px; background: #ffd318; z-index: 30; opacity: 0; }
.film { position: absolute; top: -40px; width: 170px; background: #141414; padding: 0 26px; }
.film::before, .film::after { content: ""; position: absolute; top: 0; bottom: 0; width: 14px; background: repeating-linear-gradient(180deg, transparent 0 14px, #efe7d4 14px 28px); }
.film::before { left: 6px; } .film::after { right: 6px; }
.film img { display: block; width: 118px; height: 150px; object-fit: cover; margin: 12px 0; filter: grayscale(1) contrast(1.2); }
.panel { position: absolute; left: 60px; width: 960px; border-radius: 34px; overflow: hidden; border: 6px solid #0b0b0b; background: #fff; opacity: 0; }
.panel img { width: 100%; height: 100%; object-fit: cover; filter: grayscale(1); }
.torn { position: absolute; z-index: 13; opacity: 0; box-shadow: 0 16px 34px rgba(0,0,0,.35); }
.torn img { display: block; object-fit: cover; }
.strip { position: absolute; top: 340px; height: 1150px; overflow: hidden; border: 5px solid #0b0b0b; background: #222; }
.strip img { position: absolute; height: 1300px; width: auto; filter: grayscale(1) contrast(1.15); }
.tape { position: absolute; z-index: 14; opacity: 0; white-space: nowrap; font-family: "Barlow Condensed"; font-weight: 700; text-transform: uppercase; line-height: 1; padding: 14px 30px 6px; }
.tape.y { background: #ffd318; color: #0b0b0b; }
.tape.k { background: #0b0b0b; color: #fff; }
svg.el { position: absolute; z-index: 13; overflow: visible; }
svg.el path { fill: none; stroke: #ffd318; stroke-width: 11; stroke-linecap: round; }
svg.arc { position: absolute; left: 0; top: 0; z-index: 4; overflow: visible; opacity: 0; }
svg.arc text { font-family: "Barlow Condensed"; font-weight: 700; font-size: 76px; letter-spacing: .04em; text-transform: uppercase; }
#flash { position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; pointer-events: none; }
/* comentário final (referência 1) */
#cbox { position: absolute; left: 70px; top: 1540px; width: 940px; height: 120px; z-index: 15; opacity: 0; background: #fff; border-radius: 999px; box-shadow: 0 18px 40px rgba(0,0,0,.3); display: flex; align-items: center; padding: 0 22px; gap: 20px; }
#cbox .av { width: 76px; height: 76px; border-radius: 50%; background: #0b0b0b; display: flex; align-items: center; justify-content: center; }
#cbox .av i { width: 26px; height: 26px; border-radius: 50%; background: #ffd318; display: block; }
#ctext { flex: 1; font-family: "Barlow Condensed"; font-weight: 700; font-size: 60px; color: #0b0b0b; letter-spacing: .02em; }
#ctext::after { content: "|"; color: #ffd318; margin-left: 4px; }
#send { width: 84px; height: 84px; border-radius: 50%; background: #ffd318; display: flex; align-items: center; justify-content: center; font-size: 44px; color: #0b0b0b; font-family: "Barlow Condensed"; font-weight: 700; }
#reply { position: absolute; left: 170px; top: 1420px; z-index: 15; opacity: 0; background: #fff; border-radius: 999px; padding: 14px 34px 10px; font-family: "Barlow Condensed"; font-weight: 700; font-size: 46px; color: #0b0b0b; box-shadow: 0 12px 28px rgba(0,0,0,.25); white-space: nowrap; }
#reply b { background: #ffd318; border-radius: 50%; display: inline-block; width: 50px; height: 50px; text-align: center; line-height: 54px; margin-left: 12px; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__D__" data-width="1080" data-height="1920">
<div id="stage">
  <div id="cam">
    <video id="pres" class="clip" src="assets/video/apresentador.mp4" data-start="0" data-duration="__D__" data-track-index="0" data-has-audio="true" playsinline></video>
    <div class="plate ht-y" id="pl-1000"></div>
    <div class="plate" id="pl-torcida"><img src="assets/img/torcida.jpg" alt="Torcida no Presidente Vargas" /><div class="dots"></div></div>
    <div class="plate ht-k" id="pl-neg"></div>
    <div class="plate ht-y" id="pl-virada"></div>
    <svg class="arc" id="fita" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-allow-occlusion><path id="fita-p" d="M -60 1500 C 200 1300, 120 700, 420 420 S 1000 260, 1140 700" style="fill:none;stroke:#ffd318;stroke-width:46;stroke-linecap:round" /></svg>
    <div class="gw heavy yel" id="w-ceara" style="top:370px;font-size:250px" data-layout-allow-occlusion>CEARÁ</div>
    <div class="gw heavy blk" id="w-estragar" style="top:400px;font-size:190px" data-layout-allow-occlusion>ESTRAGAR</div>
    <div class="gw heavy yel" id="w-festa" style="top:380px;font-size:240px" data-layout-allow-occlusion>FESTA</div>
    <div class="gw cond blk" id="w-1000" style="top:380px;font-size:600px;line-height:.85;letter-spacing:-.02em" data-layout-allow-occlusion>1000</div>
    <div class="gw scr wht" id="w-milesimo" style="top:250px;left:-150px;font-size:105px;transform:rotate(-6deg);text-shadow:0 6px 20px rgba(0,0,0,.5)" data-layout-allow-occlusion>o milésimo jogo</div>
    <div class="gw cond yel" id="w-abarrotado" style="top:420px;font-size:200px" data-layout-allow-occlusion>ABARROTADO</div>
    <div class="gw scr wht" id="w-esqueceram" style="top:460px;font-size:120px;transform:rotate(-5deg)" data-layout-allow-occlusion>esqueceram de combinar…</div>
    <div class="gw cond yel" id="w-ceara2" style="top:360px;font-size:330px" data-layout-allow-occlusion>CEARÁ</div>
    <div class="gw heavy blk" id="w-alma" style="top:380px;font-size:270px" data-layout-allow-occlusion>ALMA</div>
    <div class="gw cond blk" id="w-virada" style="top:370px;font-size:290px" data-layout-allow-occlusion>VIRADA</div>
    <div class="gw heavy yel" id="w-vitoria" style="top:400px;font-size:200px" data-layout-allow-occlusion>VITÓRIA</div>
    <div class="gw heavy blk" id="w-gigante" style="top:450px;font-size:150px" data-layout-allow-occlusion>GIGANTESCA</div>
    <div class="gw heavy yel" id="w-epica" style="top:370px;font-size:250px" data-layout-allow-occlusion>ÉPICA</div>
    <svg class="el" id="el-1" width="1000" height="300" style="left:40px;top:370px;opacity:0;z-index:2" viewBox="0 0 1000 300" data-layout-allow-occlusion><path d="M 520 30 C 180 20, 30 90, 50 160 C 70 250, 420 285, 640 262 C 880 238, 985 170, 940 100 C 895 30, 660 8, 400 40" /></svg>
    <svg class="el" id="el-2" width="1000" height="360" style="left:40px;top:340px;opacity:0;z-index:2" viewBox="0 0 1000 360" data-layout-allow-occlusion><path d="M 520 30 C 180 20, 20 110, 40 190 C 60 300, 420 345, 640 320 C 890 292, 990 200, 945 115 C 900 30, 660 8, 400 40" /></svg>
    __CUTS__
  </div>

  <!-- etiquetas, cartões e elipses sobre o apresentador -->
  <div class="pill" id="p-sabia" style="left:150px;top:330px">você sabia?</div>
  <div class="pill" id="p-hist" style="left:600px;top:1360px">da <b>história</b></div>
  <div class="card" id="c-pele" style="left:24px;top:760px;width:250px;transform:rotate(-6deg)"><img src="assets/img/pele.jpg" style="height:250px" alt="Pelé" /><div class="lb">o <b>rei</b></div></div>
  <div class="card" id="c-torc" style="left:840px;top:900px;width:220px;transform:rotate(5deg)"><img src="assets/img/torcida.jpg" style="height:170px" alt="Torcida" /><div class="lb" style="font-size:34px">35.752 <b>pagantes</b></div></div>
  <div class="deco" id="d-x1" style="left:250px;top:700px">×</div>
  <div class="deco" id="d-p1" style="left:880px;top:820px">+</div>
  <div class="ring" id="d-o1" style="left:110px;top:1110px"></div>
  <svg class="arc" id="arc-vem" width="1080" height="1920" viewBox="0 0 1080 1920"><path id="arc-vem-p" d="M 120 760 A 420 420 0 0 1 960 760" fill="none" /><text class="blk" fill="#0b0b0b"><textPath href="#arc-vem-p" startOffset="50%" text-anchor="middle">VEM COMIGO QUE EU TE CONTO</textPath></text></svg>
  <div class="card" id="c-santos" style="left:20px;top:720px;width:260px;transform:rotate(-5deg)"><img src="assets/img/gol-pele.jpg" style="height:190px" alt="Santos em campo" /><div class="lb">o <b>santos</b> chega</div></div>
  <div class="gw cond yel" id="t-lendaria" style="top:1380px;font-size:210px;transform:rotate(-9deg);z-index:12">LENDÁRIA</div>
  <div class="pill y" id="p-fortaleza" style="left:330px;top:1640px">FORTALEZA · CE</div>
  <svg class="arc" id="arc-pv" width="1080" height="1920" viewBox="0 0 1080 1920"><path id="arc-pv-p" d="M 100 800 A 440 440 0 0 1 980 800" fill="none" /><text fill="#fff" style="paint-order:stroke;stroke:#0b0b0b;stroke-width:10px"><textPath href="#arc-pv-p" startOffset="50%" text-anchor="middle">ESTÁDIO PRESIDENTE VARGAS</textPath></text></svg>
  <div class="pol" id="pol1" style="left:20px;top:560px;transform:rotate(-12deg)"><img src="assets/img/estadio.jpg" style="width:230px;height:210px" alt="Estádio" /></div>
  <div class="pol" id="pol2" style="left:850px;top:560px;transform:rotate(10deg)"><img src="assets/img/torcida.jpg" style="width:190px;height:180px" alt="Torcida" /></div>
  <div class="pol" id="pol3" style="left:10px;top:980px;transform:rotate(8deg)"><img src="assets/img/pele.jpg" style="width:210px;height:230px" alt="Pelé" /></div>
  <div class="pol" id="pol4" style="left:850px;top:1000px;transform:rotate(-9deg)"><img src="assets/img/gol-pele.jpg" style="width:190px;height:180px" alt="Lance do jogo" /></div>
  <div class="pol" id="pol5" style="left:380px;top:1560px;transform:rotate(-4deg)"><img src="assets/img/estadio.jpg" style="width:300px;height:170px;object-position:50% 80%" alt="Arquibancada" /></div>
  <div class="tape y" id="t-festa" style="left:90px;top:1440px;font-size:120px;transform:rotate(-6deg)">FESTA ARMADA</div>
  <div class="pill" id="p-rei" style="left:600px;top:1600px">pro <b>REI</b></div>
  <div class="torn" id="tn1" style="left:-20px;top:1420px;transform:rotate(-5deg);clip-path:__R1__"><img src="assets/img/jornal-dono.jpg" style="width:620px;height:300px;object-position:0% 0%" alt="Manchete" /></div>
  <div class="torn" id="tn2" style="left:470px;top:1580px;transform:rotate(4deg);clip-path:__R1__"><img src="assets/img/jornal-dono.jpg" style="width:640px;height:280px;object-position:100% 100%" alt="Recorte de jornal" /></div>
  <div class="pill" id="p-imprensa" style="left:150px;top:1300px;font-size:56px">a imprensa do <b>BRASIL INTEIRO</b></div>
  <div class="gw cond yel" id="t-vozao" style="top:1390px;font-size:250px;transform:rotate(-8deg);z-index:12">VOZÃO</div>
  <div class="pill y" id="p-cima" style="left:600px;top:1350px">pra cima! ⚡</div>
  <div class="pill" id="p-marca" style="left:250px;top:1350px">deixou <b>UMA MARCA</b></div>
  <div class="film" id="film" style="left:10px;z-index:14;opacity:0"><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /><img src="assets/img/gol-dacosta.jpg" alt="" /><img src="assets/img/pele.jpg" alt="" /><img src="assets/img/gol-pele.jpg" alt="" /><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /><img src="assets/img/gol-dacosta.jpg" alt="" /><img src="assets/img/pele.jpg" alt="" /><img src="assets/img/gol-pele.jpg" alt="" /><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /><img src="assets/img/jornal.jpg" alt="" /></div>
  <div class="card" id="c-graf" style="left:770px;top:1360px;width:280px;transform:rotate(4deg)"><svg width="252" height="190" viewBox="0 0 252 190"><rect x="0" y="0" width="252" height="190" rx="16" fill="#f3f3f3"/><path id="graf-l" d="M 20 160 L 80 120 L 120 135 L 175 70 L 228 30" fill="none" stroke="#0b0b0b" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M 200 26 L 232 26 L 232 58" fill="none" stroke="#0b0b0b" stroke-width="10" stroke-linecap="round"/></svg><div class="lb">patamar <b>mais alto</b></div></div>
  <div class="deco" id="d-x2" style="left:900px;top:1280px">×</div>
  <div class="ring" id="d-o2" style="left:90px;top:1500px"></div>
  <div class="pill" id="p-panteao" style="left:90px;top:1690px;font-size:54px">o panteão do <b>FUTEBOL MUNDIAL</b></div>
  <svg class="arc" id="arc-conh" width="1080" height="1920" viewBox="0 0 1080 1920"><path id="arc-conh-p" d="M 120 780 A 420 420 0 0 1 960 780" fill="none" /><text fill="#0b0b0b"><textPath href="#arc-conh-p" startOffset="50%" text-anchor="middle">VOCÊ CONHECIA?</textPath></text></svg>
  <div class="pill" id="p-vozao" style="left:620px;top:1350px">do <b>VOZÃO</b></div>
  <div class="tape y" id="t-agua" style="left:80px;top:1400px;font-size:150px;transform:rotate(-7deg)">ÁGUA</div>
  <div class="tape k" id="t-chope" style="left:300px;top:1570px;font-size:130px;transform:rotate(5deg)">NO CHOPE 🍺</div>
  <div class="gw heavy blk" id="t-coment" style="top:345px;font-size:140px;z-index:12">COMENTA AÍ</div>
  <div id="reply">conta pra gente <b>✓</b></div>
  <div id="cbox"><div class="av"><i></i></div><div id="ctext"></div><div id="send">➤</div></div>

  <!-- TELA: data (colagem de papel) -->
  <div class="full paper" id="f-data">
    <div class="film" style="left:-30px"><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /><img src="assets/img/pele.jpg" alt="" /><img src="assets/img/gol-pele.jpg" alt="" /><img src="assets/img/gol-dacosta.jpg" alt="" /><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /><img src="assets/img/pele.jpg" alt="" /><img src="assets/img/gol-pele.jpg" alt="" /><img src="assets/img/gol-dacosta.jpg" alt="" /><img src="assets/img/estadio.jpg" alt="" /><img src="assets/img/torcida.jpg" alt="" /></div>
    <div class="torn" id="dt-foto" style="left:230px;top:330px;opacity:1;transform:rotate(-3deg);clip-path:__R1__"><img src="assets/img/estadio.jpg" style="width:800px;height:560px;filter:grayscale(1) contrast(1.2)" alt="Estádio Presidente Vargas" /></div>
    <div class="scr" id="dt-no" style="position:absolute;left:250px;top:900px;font-size:120px;color:#0b0b0b;transform:rotate(-6deg);opacity:0">no dia</div>
    <div class="cond" id="dt-dia" style="position:absolute;left:150px;width:930px;text-align:center;top:1030px;font-size:230px;line-height:.85;color:#0b0b0b;opacity:0">3 DE DEZ.</div>
    <div class="tape y" id="dt-ano" style="left:330px;top:1290px;font-size:270px;transform:rotate(-4deg)">1972</div>
    <div class="scr" style="position:absolute;left:560px;top:1610px;font-size:80px;color:#0b0b0b;transform:rotate(-4deg)">Fortaleza, CE</div>
  </div>

  <!-- TELA: Pelé em tiras verticais -->
  <div class="full paper" id="f-tiras">
    <div class="strip" id="st1" style="left:70px;width:290px;transform:rotate(-3deg)"><img src="assets/img/pele.jpg" style="left:-110px" alt="Pelé" /></div>
    <div class="strip" id="st2" style="left:385px;width:290px;top:400px"><img src="assets/img/pele.jpg" style="left:-395px;top:-70px" alt="" /></div>
    <div class="strip" id="st3" style="left:700px;width:290px;transform:rotate(3deg)"><img src="assets/img/pele.jpg" style="left:-640px;top:60px" alt="" /></div>
    <div class="scr" id="ti-rei" style="position:absolute;left:660px;top:1560px;font-size:110px;color:#0b0b0b;transform:rotate(-6deg);opacity:0">o rei</div>
    <div class="tape k" id="ti-pele" style="left:110px;top:1560px;font-size:230px">PELÉ</div>
    <div class="scr" id="ti-peixe" style="position:absolute;left:300px;top:1770px;white-space:nowrap;font-size:80px;color:#0b0b0b;opacity:0">com a camisa do Peixe</div>
  </div>

  <!-- TELA: painéis de quadrinho (gol do Pelé) -->
  <div class="full paper" id="f-gol">
    <div class="panel" id="pn1" style="top:350px;height:300px;background:#0b0b0b;display:flex;align-items:center;justify-content:center"><span class="cond" style="font-size:250px;color:#ffd318;line-height:1">1 × 0</span></div>
    <div class="panel" id="pn2" style="top:690px;height:720px"><img src="assets/img/gol-pele.jpg" alt="Gol de Pelé no jogo mil" /></div>
    <div class="panel" id="pn3" style="top:1450px;height:250px;display:flex;align-items:center;justify-content:center;background:#ffd318"><span class="cond" style="font-size:150px;color:#0b0b0b">PELÉ MARCOU</span></div>
    <div class="scr" id="gl-ate" style="position:absolute;left:560px;top:1700px;font-size:100px;color:#0b0b0b;transform:rotate(-5deg);opacity:0">mas…</div>
  </div>

  <!-- TELA: placar da virada -->
  <div class="full ht-k" id="f-placar">
    <div class="panel" id="pl-foto" style="top:340px;height:640px;border-color:#ffd318"><img src="assets/img/gol-dacosta.jpg" alt="Gol de Da Costa" /></div>
    <div class="cond" id="pl-placar" style="position:absolute;left:0;width:1080px;text-align:center;top:930px;font-size:420px;line-height:.9;color:#ffd318;opacity:0">2 × 1</div>
    <div class="scr" style="position:absolute;left:0;width:1080px;text-align:center;top:1300px;font-size:90px;color:#fff">Ceará x Santos</div>
    <div class="tape y" id="pl-samuel" style="left:110px;top:1440px;font-size:130px;transform:rotate(-5deg)">SAMUEL</div>
    <div class="tape k" id="pl-dacosta" style="left:470px;top:1610px;font-size:130px;transform:rotate(4deg);border:5px solid #ffd318">DA COSTA</div>
  </div>

  <!-- TELA: jornal enviado pelo dono -->
  <div class="full paper" id="f-jornal">
    <div class="torn" id="jn" style="left:50px;top:420px;opacity:1;transform:rotate(-3deg);clip-path:__R1__"><img src="assets/img/jornal-dono.jpg" style="width:980px;height:634px" alt="Ceará vence o Santos no jogo mil de Pelé" /></div>
    <svg class="el" id="el-3" width="1060" height="420" style="left:0px;top:380px;opacity:0" viewBox="0 0 1060 420"><path d="M 560 60 C 200 40, 10 130, 30 230 C 50 350, 440 395, 680 372 C 930 345, 1050 250, 1010 160 C 965 70, 720 30, 420 70" /></svg>
    <div class="pol" id="jn-pol" style="left:600px;top:1120px;transform:rotate(7deg)"><img src="assets/img/pele.jpg" style="width:330px;height:390px" alt="Pelé" /></div>
    <div class="scr" id="jn-maior" style="position:absolute;left:60px;top:1240px;font-size:104px;line-height:1;color:#0b0b0b;transform:rotate(-5deg);opacity:0">o maior<br>de todos<br>os tempos</div>
  </div>
  <div class="edge" id="edge"></div>
  <div id="flash"></div>
</div>
  <img id="logo" class="clip" data-layout-ignore src="assets/img/mosca-goat-unifor.png" data-start="0" data-duration="__D__" data-track-index="3" alt="Canal GOAT e Unifor" style="position:absolute;top:150px;right:56px;width:150px;z-index:100;filter:drop-shadow(0 2px 8px rgba(0,0,0,.55))" />
  <audio id="music" class="clip" src="assets/music/trilha.wav" data-start="0" data-duration="__D__" data-media-start="0" data-track-index="10" data-volume="0.05"></audio>
__AUDIO__
</div>
<script>
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const D = __D__;
tl.set("#cam", { scale: 1 }, 0);
__ZOOM__
const LOGO_W = "drop-shadow(0 2px 8px rgba(0,0,0,.55))", LOGO_K = "brightness(0)";
function logo(t, f) { tl.set("#logo", { filter: f }, t); }
function shake(t, k = 1) {
  tl.fromTo("#cam", { x: 0, rotation: 0 }, { keyframes: { x: [0, -16 * k, 12 * k, -6 * k, 3 * k, 0], rotation: [0, -0.5 * k, 0.4 * k, -0.2 * k, 0, 0] }, duration: 0.3, ease: "none", immediateRender: false }, t + 0.02);
}
function flash(t, o = 0.45) { tl.fromTo("#flash", { opacity: o }, { opacity: 0, duration: 0.18, ease: "power2.out", immediateRender: false }, t); }
// entrada da referência 1: desfoque + escala
function word(sel, a, b, k = 1) {
  tl.fromTo(sel, { opacity: 0, scale: 1.35, filter: "blur(22px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.28, ease: "power3.out", immediateRender: false }, a);
  if (b) tl.to(sel, { opacity: 0, scale: 0.9, filter: "blur(14px)", duration: 0.12, ease: "power2.in" }, b - 0.12);
  shake(a, k);
}
function slam(sel, a, b) {
  tl.fromTo(sel, { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.2, ease: "power4.out", immediateRender: false }, a);
  if (b) tl.to(sel, { opacity: 0, duration: 0.08 }, b - 0.08);
  shake(a); flash(a, 0.35);
}
function show(sel, a, b, from) {
  tl.fromTo(sel, Object.assign({ opacity: 0, y: 40, scale: 0.85 }, from || {}), { opacity: 1, x: 0, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }, a);
  if (b) tl.to(sel, { opacity: 0, scale: 0.9, duration: 0.15, ease: "power2.in" }, b - 0.15);
}
function float(sel, a, b) {
  show(sel, a, b, { x: 80, y: 0 });
  tl.fromTo(sel, { y: 0 }, { y: -12, duration: 1.1, ease: "sine.inOut", yoyo: true, repeat: Math.max(0, Math.floor((b - a - 0.5) / 1.1) - 1), immediateRender: false }, a + 0.3);
}
function plate(sel, a, b) { tl.set(sel, { opacity: 1 }, a); tl.set(sel, { opacity: 0 }, b); }
function ellipse(sel, a, b) {
  const p = document.querySelector(sel + " path"); const L = p.getTotalLength();
  tl.set(p, { strokeDasharray: L, strokeDashoffset: L }, 0);
  tl.set(sel, { opacity: 1 }, a);
  tl.to(p, { strokeDashoffset: 0, duration: 0.45, ease: "power2.inOut" }, a);
  if (b) tl.to(sel, { opacity: 0, duration: 0.12 }, b - 0.12);
}
function arc(sel, a, b) {
  tl.fromTo(sel, { opacity: 0, rotation: -25, transformOrigin: "540px 820px" }, { opacity: 1, rotation: 0, duration: 0.45, ease: "back.out(1.4)", immediateRender: false }, a);
  if (b) tl.to(sel, { opacity: 0, rotation: 20, duration: 0.2, ease: "power2.in" }, b - 0.2);
}
// desfoque total do quadro entre frases (as duas referências)
function blurT(t) {
  tl.to("#stage", { filter: "blur(28px)", duration: 0.14, ease: "power2.in" }, t - 0.14);
  tl.to("#stage", { filter: "blur(0px)", duration: 0.22, ease: "power2.out" }, t);
}
// cortina com borda amarela (tela cheia entra/sai sem mostrar vídeo por baixo)
function cortina(sel, a, b, sai) {
  tl.fromTo(sel, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.32, ease: "power3.inOut", immediateRender: false }, a);
  tl.fromTo("#edge", { x: 1080, opacity: 1 }, { x: -14, duration: 0.32, ease: "power3.inOut", immediateRender: false }, a);
  tl.set("#edge", { opacity: 0 }, a + 0.33);
  if (sai === "blur") { tl.set(sel, { clipPath: "inset(0 0 0 100%)" }, b); blurT(b); }
  else if (sai === "seco") tl.set(sel, { clipPath: "inset(0 0 0 100%)" }, b);
  else {
    tl.to(sel, { clipPath: "inset(0 0 0 100%)", duration: 0.3, ease: "power3.inOut" }, b - 0.3);
    tl.fromTo("#edge", { x: -14, opacity: 1 }, { x: 1080, duration: 0.3, ease: "power3.inOut", immediateRender: false }, b - 0.3);
    tl.set("#edge", { opacity: 0 }, b);
  }
}

// ===== 1. gancho de abertura (0–5,6) =====
tl.fromTo("#stage", { filter: "blur(26px)" }, { filter: "blur(0px)", duration: 0.35, ease: "power2.out", immediateRender: false }, 0);
show("#p-sabia", 0.1, 1.22, { scale: 0.6, y: 0 }); flash(0.1, 0.3);
word("#w-ceara", 1.25, 2.68);
word("#w-estragar", 2.7, 3.45); ellipse("#el-1", 2.85, 3.45);
blurT(3.44);
word("#w-festa", 3.98, 5.55);
show("#p-hist", 4.58, 5.55, { scale: 0.6, y: 0 });
float("#c-pele", 4.1, 5.6); float("#c-torc", 4.3, 5.6);
show("#d-x1", 4.2, 5.6, { rotation: -90 }); show("#d-p1", 4.4, 5.6, { rotation: 90 }); show("#d-o1", 4.5, 5.6);
// ===== 2. vem comigo =====
arc("#arc-vem", 6.24, 7.68);
// ===== 3. data (colagem) =====
cortina("#f-data", 7.7, 9.9, "blur"); logo(7.9, LOGO_K); logo(9.9, LOGO_W);
tl.fromTo("#f-data .film", { y: 0 }, { y: -500, duration: 2.3, ease: "none", immediateRender: false }, 7.7);
tl.fromTo("#dt-foto", { scale: 1.15 }, { scale: 1, duration: 2.2, ease: "power1.out", immediateRender: false }, 7.7);
show("#dt-no", 7.8, 0, { x: -60, y: 0 });
slam("#dt-dia", 8.18);
tl.fromTo("#dt-ano", { opacity: 0, scale: 2.2, rotation: -20 }, { opacity: 1, scale: 1, rotation: -4, duration: 0.22, ease: "power4.out", immediateRender: false }, 9.16);
// ===== 4. Santos / lendária / Fortaleza =====
float("#c-santos", 10.1, 13.75);
word("#t-lendaria", 12.0, 13.75, 0.6);
show("#p-fortaleza", 12.72, 13.75);
// ===== 5. 1000 (recorte na frente do número gigante) =====
plate("#pl-1000", 13.84, 15.2);
tl.fromTo("#cam", { rotation: -2 }, { rotation: 0, duration: 0.6, ease: "power2.out", immediateRender: false }, 13.84);
slam("#w-1000", 13.98, 15.2);
show("#w-milesimo", 14.2, 15.2, { rotation: -20 });
logo(13.84, LOGO_K); logo(15.2, LOGO_W);
// tiras verticais (Pelé)
cortina("#f-tiras", 15.15, 17.0, "seco"); logo(15.2, LOGO_K); logo(17.0, LOGO_W);
tl.fromTo("#st1", { y: -1500 }, { y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, 15.15);
tl.fromTo("#st2", { y: 1700 }, { y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, 15.22);
tl.fromTo("#st3", { y: -1500 }, { y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, 15.29);
show("#ti-rei", 15.2, 0, { rotation: -20 });
slam("#ti-pele", 15.4);
show("#ti-peixe", 16.08, 0, { x: 60, y: 0 });
tl.fromTo("#f-tiras .strip img", { scale: 1 }, { scale: 1.08, duration: 1.8, ease: "none", immediateRender: false }, 15.2);
// ===== 6. estádio: recorte sobre a torcida com fita amarela =====
plate("#pl-torcida", 17.0, 19.95);
tl.fromTo("#pl-torcida img", { scale: 1.2 }, { scale: 1, duration: 3, ease: "power1.out", immediateRender: false }, 17.0);
tl.set("#fita", { opacity: 1 }, 17.0); tl.set("#fita", { opacity: 0 }, 19.95);
(function () { const p = document.querySelector("#fita-p"); const L = p.getTotalLength();
  tl.fromTo(p, { strokeDasharray: L, strokeDashoffset: L }, { strokeDashoffset: 0, duration: 0.9, ease: "power2.out", immediateRender: false }, 17.05); })();
arc("#arc-pv", 17.26, 19.1);
slam("#w-abarrotado", 19.14, 19.95);
// ===== 7. festa armada: polaroides + jornal =====
[["#pol1", 20.1], ["#pol2", 20.32], ["#pol3", 20.55], ["#pol4", 20.78], ["#pol5", 21.0]].forEach(([p, t]) => {
  tl.fromTo(p, { opacity: 0, y: p === "#pol5" ? 700 : -900, rotation: "-=30" }, { opacity: 1, y: 0, rotation: "+=30", duration: 0.5, ease: "power3.out", immediateRender: false }, t);
  tl.to(p, { opacity: 0, y: 300, duration: 0.25, ease: "power2.in" }, 21.95);
});
show("#t-festa", 20.72, 21.95, { scale: 1.5, y: 0 });
show("#p-rei", 21.52, 21.95);
show("#tn1", 22.04, 25.1, { x: -500, y: 0, scale: 1 });
show("#tn2", 22.2, 25.1, { x: 500, y: 0, scale: 1 });
show("#p-imprensa", 22.3, 25.1, { scale: 0.6, y: 0 });
// ===== 8. "mas esqueceram de combinar com o CEARÁ" =====
tl.set("#stage", { filter: "invert(1)" }, 25.24); tl.set("#stage", { filter: "invert(0)" }, 25.5);
plate("#pl-neg", 25.24, 27.75);
show("#w-esqueceram", 25.44, 27.1, { rotation: -15 });
slam("#w-ceara2", 27.2, 27.75); ellipse("#el-2", 27.25, 27.75);
// ===== 9. gol do Pelé (painéis) =====
cortina("#f-gol", 27.75, 29.62, "blur"); logo(27.8, LOGO_K); logo(29.62, LOGO_W);
show("#pn1", 27.78, 0, { y: -200, scale: 1 }); show("#pn2", 28.2, 0, { x: 600, y: 0, scale: 1 }); show("#pn3", 28.9, 0, { y: 200, scale: 1 });
tl.fromTo("#pn2 img", { scale: 1.2 }, { scale: 1, duration: 1.6, ease: "power1.out", immediateRender: false }, 28.2);
show("#gl-ate", 29.3, 0, { rotation: -15 });
// ===== 10. vozão / alma / virada =====
word("#t-vozao", 30.0, 31.1, 0.7);
word("#w-alma", 31.14, 33.2);
show("#p-cima", 31.7, 33.2);
plate("#pl-virada", 33.26, 34.35); slam("#w-virada", 33.26, 34.35); logo(33.26, LOGO_K); logo(33.85, LOGO_W);
// ===== 11. placar 2x1 =====
cortina("#f-placar", 33.85, 36.6);
tl.fromTo("#pl-foto", { opacity: 0, scale: 1.2 }, { opacity: 1, scale: 1, duration: 0.4, ease: "power3.out", immediateRender: false }, 33.85);
slam("#pl-placar", 33.9);
show("#pl-samuel", 35.26, 0, { scale: 1.6, y: 0 });
show("#pl-dacosta", 36.02, 0, { scale: 1.6, y: 0 });
// ===== 12. vitória gigantesca / história do clube =====
word("#w-vitoria", 37.19, 37.53);
word("#w-gigante", 37.53, 38.5, 1.3);
tl.fromTo("#film", { opacity: 0, x: -300 }, { opacity: 1, x: 0, duration: 0.35, ease: "power3.out", immediateRender: false }, 38.95);
tl.fromTo("#film", { y: 0 }, { y: -700, duration: 2.3, ease: "none", immediateRender: false }, 38.95);
tl.to("#film", { opacity: 0, x: -300, duration: 0.2 }, 41.0);
show("#p-marca", 40.19, 41.2, { x: -60, y: 0 });
// ===== 13. jornal do jogo mil =====
cortina("#f-jornal", 41.2, 44.1, "blur"); logo(41.3, LOGO_K); logo(44.1, LOGO_W);
tl.fromTo("#jn", { scale: 1.12 }, { scale: 1, duration: 2.9, ease: "power1.out", immediateRender: false }, 41.2);
ellipse("#el-3", 41.45, 0);
tl.fromTo("#jn-pol", { opacity: 0, y: -900, rotation: -30 }, { opacity: 1, y: 0, rotation: 7, duration: 0.45, ease: "power3.out", immediateRender: false }, 42.45);
show("#jn-maior", 42.79, 0, { rotation: -15 });
// ===== 14. patamar / panteão =====
float("#c-graf", 45.76, 48.95);
(function () { const p = document.querySelector("#graf-l"); const L = p.getTotalLength();
  tl.fromTo(p, { strokeDasharray: L, strokeDashoffset: L }, { strokeDashoffset: 0, duration: 0.6, ease: "power2.out", immediateRender: false }, 45.9); })();
show("#d-x2", 46.0, 48.95, { rotation: -90 }); show("#d-o2", 46.2, 48.95);
show("#p-panteao", 47.3, 48.95, { scale: 0.6, y: 0 });
// ===== 15. você conhecia? ÉPICA =====
arc("#arc-conh", 49.12, 50.5);
word("#w-epica", 50.92, 51.85);
show("#p-vozao", 51.4, 51.85);
// ===== 16. água no chope =====
show("#t-agua", 53.75, 56.6, { scale: 1.8, y: 0, rotation: -25 });
show("#t-chope", 54.17, 56.6, { scale: 1.8, y: 0, rotation: 20 });
tl.to("#cam", { scale: 1.16, duration: 0.5, ease: "power2.out" }, 54.91);
tl.to("#cam", { scale: 1.0, duration: 0.4, ease: "power2.inOut" }, 56.6);
// ===== 17. comenta aí (caixa de comentário) =====
word("#t-coment", 56.77, 0, 0.6);
tl.fromTo("#cbox", { opacity: 0, y: 120 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, 56.8);
(function () { const txt = "VOZÃO 🖤🤍"; const o = { n: 0 };
  tl.fromTo(o, { n: 0 }, { n: txt.length, duration: 0.6, ease: "none", immediateRender: false, onUpdate: () => { document.querySelector("#ctext").textContent = Array.from(txt).slice(0, Math.round(o.n)).join(""); } }, 57.0); })();
tl.fromTo("#send", { scale: 1 }, { keyframes: { scale: [1, 0.8, 1.1, 1] }, duration: 0.3, immediateRender: false }, 57.62);
tl.fromTo("#reply", { opacity: 0, y: 40, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, 57.85);
tl.set({}, {}, D);
window.__timelines["main"] = tl;
</script>
</body>
</html>
"""
html = (HTML.replace("__D__", str(D)).replace("__CUTS__", cut_tags).replace("__AUDIO__", audio_tags)
        .replace("__ZOOM__", zoom_js).replace("__R1__", RASGO1))
open("index.html", "w", encoding="utf-8").write(html)
print("index.html gerado,", len(sfx), "efeitos")
