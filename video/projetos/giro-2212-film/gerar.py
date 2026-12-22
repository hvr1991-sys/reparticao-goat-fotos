"""Giro GOAT: vinheta de 3 s + uma cena de 8 s por notícia, com narração e legenda palavra a palavra.
Entradas: dados.json (textos da tela), roteiro.json (narração), palavras.json (tempo de cada palavra, de tempos.py).
Uso: python3 gerar.py  -> index.html"""
import json, re, subprocess

D, P = json.load(open("dados.json")), json.load(open("palavras.json"))
VIN, CENA = 3.0, 8.0
N = len(D["cenas"])
DUR = VIN + CENA * N
S = [VIN + CENA * i for i in range(N)]  # início de cada cena
VOZ0 = 0.2  # a voz entra logo depois da cortina abrir
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

audios, trilhas = [], iter(range(20, 10_000))
def som(arq, t, vol, d):
    audios.append(f'<audio id="s{len(audios):02d}" class="clip" src="assets/sfx-limpo/{arq}.wav" data-start="{t:.3f}" data-duration="{d}" data-track-index="{20 + len(audios) % 6}" data-volume="{vol}"></audio>')

# ---------- cenas ----------
cenas = []
for i, c in enumerate(D["cenas"]):
    tit = "".join(f'<div class="ln"><span>{l}</span></div>' for l in c["tit"])
    corpo = ""
    if "num" in c:
        corpo += f'<div class="num">{c["num"]}</div><div class="rot">{c["rot"]}</div>'
    if "duelo" in c:
        a, b = c["duelo"]
        corpo += f'<div class="pl pa">{a}</div><div class="vs">×</div><div class="pl pb">{b}</div>'
    if "itens" in c:
        corpo += "".join(f'<div class="it" style="top:{860 + k * 200}px"><i>{k + 1:02d}</i><span>{t}</span></div>' for k, t in enumerate(c["itens"]))
    if "chips" in c:
        corpo += f'<div class="chT">{c["chipsT"]}</div><div class="chs">' + "".join(f'<span class="ch">{t}</span>' for t in c["chips"]) + "</div>"
    fatos = "".join(f'<div class="ft">{t}</div>' for t in c.get("fatos", []))
    cenas.append(f'''<div class="scene" id="c{i}" style="opacity:0">
          <div class="hdr"><span class="liga">{c["liga"]}</span><span class="cont">{i + 1:02d} <em>/ {N:02d}</em></span></div>
          <div class="tit">{tit}</div>{corpo}<div class="fts">{fatos}</div>
        </div>''')

# ---------- legenda: grupos de até 3 palavras, quebra na pontuação ----------
leg, legjs = [], []
falas = [("n0", 0.75)] + [(c["voz"], S[i] + VOZ0) for i, c in enumerate(D["cenas"])]
for vid, t0 in falas:
    ws, g = P[vid], []
    grupos = []
    for w in ws:
        g.append(w)
        if len(g) == 3 or re.search(r"[.,:;!?]$", w[0]): grupos.append(g); g = []
    if g: grupos.append(g)
    fim_fala = t0 + ws[-1][2] + 0.25
    for k, gr in enumerate(grupos):
        gid = f"g{len(leg)}"
        leg.append(f'<div class="lg" id="{gid}">' + " ".join(f'<span id="{gid}w{j}">{re.sub(r"[.,:;!?]$", "", w[0])}</span>' for j, w in enumerate(gr)) + "</div>")
        ini = t0 + gr[0][1]
        sai = t0 + grupos[k + 1][0][1] if k + 1 < len(grupos) else fim_fala
        legjs.append(f'tl.set("#{gid}",{{opacity:1}},{ini:.3f});tl.set("#{gid}",{{opacity:0}},{sai:.3f});')
        for j, w in enumerate(gr):
            legjs.append(f'tl.set("#{gid}w{j}",{{color:"#FFD318"}},{t0 + w[1]:.3f});')
            if j + 1 < len(gr): legjs.append(f'tl.set("#{gid}w{j}",{{color:"#fff"}},{t0 + gr[j + 1][1]:.3f});')

vozes = "\n".join(f'<audio id="v{k}" class="clip" src="assets/voz/{vid}.mp3" data-start="{t0:.3f}" data-duration="{dur(f"assets/voz/{vid}.mp3"):.3f}" data-track-index="5" data-volume="1"></audio>' for k, (vid, t0) in enumerate(falas))

# ---------- sons ----------
som("impacto", 0.18, 0.5, 2.0)
for i, c in enumerate(D["cenas"]):
    t = S[i]
    som("whoosh", t - 0.45, 0.35, 1.2)
    if "num" in c or "duelo" in c: som("impacto", t + 1.6, 0.28, 2.0)
    for k in range(len(c.get("itens", [])) + len(c.get("chips", []))): som("tick", t + 2.0 + k * 0.5, 0.25, 0.35)

# ---------- animação ----------
js = [f"const S={json.dumps(S)},DUR={DUR};"]
for i, c in enumerate(D["cenas"]):
    t = S[i]
    js.append(f'cortina({t - 0.3:.2f},"{"#vin" if i == 0 else f"#c{i - 1}"}","#c{i}");')
    js.append(f'tl.fromTo("#c{i} .hdr",{{opacity:0,x:-40}},{{opacity:1,x:0,duration:.35,ease:"expo.out",immediateRender:false}},{t + 0.1:.2f});')
    js.append(f'tl.fromTo("#c{i} .ln span",{{yPercent:105}},{{yPercent:0,duration:.5,stagger:.09,ease:"expo.out",immediateRender:false}},{t + 0.25:.2f});')
    js.append(f'tl.fromTo("#pg{i}",{{scaleX:0}},{{scaleX:1,duration:{CENA},ease:"none",immediateRender:false}},{t:.2f});')
    js.append(f'tl.fromTo("#c{i}",{{scale:1}},{{scale:1.035,duration:{CENA},ease:"none",immediateRender:false}},{t:.2f});')
    if "num" in c:
        js.append(f'tl.fromTo("#c{i} .num",{{opacity:0,scale:1.7}},{{opacity:1,scale:1,duration:.18,ease:"power4.in",immediateRender:false}},{t + 1.42:.2f});flash({t + 1.6:.2f},.45);shake({t + 1.6:.2f});')
        js.append(f'tl.fromTo("#c{i} .rot",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:.35,ease:"expo.out",immediateRender:false}},{t + 1.75:.2f});')
    if "duelo" in c:
        js.append(f'tl.fromTo("#c{i} .pa",{{xPercent:-120}},{{xPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + 0.9:.2f});')
        js.append(f'tl.fromTo("#c{i} .pb",{{xPercent:120}},{{xPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + 1.1:.2f});')
        js.append(f'tl.fromTo("#c{i} .vs",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:.18,ease:"power4.in",immediateRender:false}},{t + 1.42:.2f});flash({t + 1.6:.2f},.45);shake({t + 1.6:.2f});')
    if "itens" in c:
        js.append(f'tl.fromTo("#c{i} .it",{{opacity:0,x:80}},{{opacity:1,x:0,duration:.4,stagger:.5,ease:"expo.out",immediateRender:false}},{t + 2.0:.2f});')
    if "chips" in c:
        js.append(f'tl.fromTo("#c{i} .chT",{{opacity:0}},{{opacity:1,duration:.3,immediateRender:false}},{t + 1.9:.2f});')
        js.append(f'tl.fromTo("#c{i} .ch",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.35,stagger:.5,ease:"expo.out",immediateRender:false}},{t + 2.0:.2f});')
    if c.get("fatos"):
        js.append(f'tl.fromTo("#c{i} .ft",{{opacity:0,y:24}},{{opacity:1,y:0,duration:.4,stagger:.35,ease:"expo.out",immediateRender:false}},{t + 2.6:.2f});')

prog = "".join(f'<i><b id="pg{i}"></b></i>' for i in range(N))
html = f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Barlow Condensed", sans-serif; color: #fff; background: #0b0b0b; }}
      #cam {{ position: absolute; inset: 0; }}
      .scene {{ position: absolute; inset: 0; transform-origin: 50% 40%; }}
      .x8 {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; text-transform: uppercase; }}
      /* vinheta */
      #band {{ position: absolute; left: 0; top: 720px; width: 1080px; height: 270px; background: #FFD318; transform: scaleX(0); display: grid; place-items: center; }}
      #band span {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 210px; line-height: 1; color: #0b0b0b; padding-top: 14px; }}
      #vsub {{ position: absolute; left: 0; width: 1080px; top: 1030px; text-align: center; font-weight: 700; font-size: 54px; letter-spacing: .14em; opacity: 0; }}
      #vsub b {{ color: #FFD318; }}
      /* cabeçalho e progresso */
      .hdr {{ position: absolute; left: 90px; top: 170px; display: flex; align-items: center; gap: 22px; opacity: 0; }}
      .liga {{ background: #FFD318; color: #0b0b0b; font-weight: 700; font-size: 40px; letter-spacing: .08em; padding: 8px 18px 4px; }}
      .cont {{ font-weight: 700; font-size: 40px; letter-spacing: .06em; }} .cont em {{ font-style: normal; color: #8a8a8a; }}
      #prog {{ position: absolute; left: 90px; top: 268px; width: 700px; display: flex; gap: 10px; opacity: 0; }}
      #prog i {{ flex: 1; height: 6px; background: rgba(255,255,255,.18); }}
      #prog b {{ display: block; height: 100%; background: #FFD318; transform: scaleX(0); transform-origin: 0 50%; }}
      /* conteúdo */
      .tit {{ position: absolute; left: 90px; top: 380px; width: 900px; }}
      .ln {{ overflow: hidden; height: 138px; }}
      .ln span {{ display: block; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 132px; line-height: 1.02; text-transform: uppercase; white-space: nowrap; }}
      .ln b {{ color: #FFD318; font-weight: 800; }}
      .num {{ position: absolute; left: 80px; top: 800px; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 340px; line-height: 1; color: #FFD318; transform-origin: 0 60%; opacity: 0; }}
      .rot {{ position: absolute; left: 92px; top: 1150px; font-weight: 700; font-size: 58px; letter-spacing: .12em; opacity: 0; }}
      .pl {{ position: absolute; left: 90px; width: 900px; height: 150px; background: #fff; color: #0b0b0b; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 112px; line-height: 160px; padding-left: 36px; }}
      .pa {{ top: 820px; }} .pb {{ top: 1060px; text-align: right; padding: 0 36px 0 0; }}
      .vs {{ position: absolute; left: 0; width: 1080px; top: 965px; text-align: center; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 110px; line-height: 100px; color: #FFD318; opacity: 0; }}
      .it {{ position: absolute; left: 90px; width: 900px; display: flex; gap: 32px; align-items: center; opacity: 0; }}
      .it i {{ flex: none; width: 130px; height: 130px; background: #FFD318; color: #0b0b0b; font-style: normal; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 72px; display: grid; place-items: center; padding-top: 8px; }}
      .it span {{ font-weight: 700; font-size: 62px; line-height: 1.02; }}
      .chT {{ position: absolute; left: 92px; top: 1250px; font-weight: 700; font-size: 44px; letter-spacing: .12em; color: #9a9a9a; opacity: 0; }}
      .chs {{ position: absolute; left: 90px; top: 1312px; display: flex; gap: 18px; }}
      .ch {{ border: 3px solid #FFD318; color: #fff; font-weight: 700; font-size: 46px; letter-spacing: .04em; padding: 10px 22px 6px; opacity: 0; }}
      .fts {{ position: absolute; left: 92px; top: 1250px; }}
      .ft {{ font-weight: 600; font-size: 48px; letter-spacing: .05em; color: #cfcfcf; line-height: 66px; opacity: 0; }}
      /* legenda palavra a palavra */
      .lg {{ position: absolute; left: 60px; width: 960px; top: 1470px; text-align: center; font-weight: 700; font-size: 80px; line-height: 1; text-transform: uppercase; opacity: 0; z-index: 20; text-shadow: 0 4px 18px rgba(0,0,0,.8); }}
      #logo {{ position: absolute; top: 150px; right: 56px; width: 150px; z-index: 25; }}
      #cort {{ position: absolute; inset: 0; background: #FFD318; z-index: 30; }}
      #flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 31; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0">
        <div class="scene" id="vin"><div id="band" data-layout-allow-overlap><span>GIRO GOAT</span></div><div id="vsub">{D["data"]} · <b>{N} NOTÍCIAS</b></div></div>
        {"".join(cenas)}
        <div id="prog">{prog}</div>
        {"".join(leg)}
      </div>
      <img id="logo" data-layout-ignore class="clip" src="assets/img/logo-branco.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="Canal GOAT" />
      <div id="cort" class="clip" data-layout-ignore data-start="0" data-duration="{DUR}" data-track-index="4"></div>
      <div id="flash" class="clip" data-layout-ignore data-start="0" data-duration="{DUR}" data-track-index="6"></div>
      {vozes}
      <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0" data-track-index="10" data-volume="0.14" data-fade-in="0.2" data-fade-out="1.5"></audio>
      {chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cort", {{ xPercent: 100 }}, 0);
      const shake = (t) => tl.to("#cam", {{ keyframes: {{ x: [0, -14, 10, -6, 3, 0], y: [0, 7, -5, 3, 0, 0] }}, duration: 0.3, ease: "none" }}, t);
      const flash = (t, o = 0.7) => tl.fromTo("#flash", {{ opacity: o }}, {{ opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }}, t);
      const cortina = (t, sai, entra) => {{
        tl.fromTo("#cort", {{ xPercent: 100 }}, {{ xPercent: 0, duration: 0.3, ease: "power3.in", immediateRender: false }}, t);
        tl.set(sai, {{ opacity: 0 }}, t + 0.3); tl.set(entra, {{ opacity: 1 }}, t + 0.3);
        tl.to("#cort", {{ xPercent: -100, duration: 0.32, ease: "power3.out" }}, t + 0.32);
      }};
      // VINHETA: a faixa bate em 0,2 s
      tl.fromTo("#band", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.16, ease: "power4.in" }}, 0.04);
      tl.fromTo("#band span", {{ scale: 1.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.16, ease: "power4.in" }}, 0.04); flash(0.2); shake(0.2);
      tl.fromTo("#vsub", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, 0.6);
      tl.set("#prog", {{ opacity: 1 }}, {VIN});
      {chr(10).join(js)}
      {"".join(legjs)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open("index.html", "w").write(html)
assert html.count('id="c') >= N and "{{" not in html
print("ok", DUR, "s,", len(leg), "grupos de legenda,", len(audios), "efeitos")
