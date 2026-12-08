"""Gera index.html do "Montando o narrador perfeito com Thauê Neves".
Tempos já no vídeo cortado (assets/presenter.mp4, ver cortar.py e cortes.json).
Foto de cada narrador em assets/img/<id>.jpg; sem foto, a bolinha mostra um microfone.
Uso: python3 gerar.py"""
import json, os

C = json.load(open("cortes.json"))
DUR = round(C["total"] - 0.02, 2)

# Gancho: uma palavra por vez, no instante em que é dita (atrás do recorte do apresentador)
GANCHO = [("g-o", "O", 0.0, 1.13), ("g-narrador", "Narrador", 1.13, 1.41), ("g-perfeito", "Perfeito", 1.41, 2.55),
          ("g-nome", "Thauê Neves", 2.57, 3.42)]
CUT_WIN = (0.0, 3.47)

# Perguntas do locutor: tarja por ~3 s (ou até a próxima pergunta)
PERG = [("emocao", "Emoção", "😭", 3.47, 5.40), ("carisma", "Carisma", "😎", 5.47, 8.47),
        ("improviso", "Improviso", "⚡", 11.52, 13.55), ("bordao", "Bordão", "📢", 13.62, 16.62),
        ("timbre", "Timbre de voz", "🎙️", 19.33, 22.33), ("grito", "Grito de gol", "⚽", 26.70, 29.70)]

# Respostas: bolinha com a foto do narrador citado, no tempo da resposta
RESP = [("galvao", "Galvão Bueno", 4.78, 6.25), ("danda", "Danda", 10.95, 12.45),
        ("silvio", "Silvio Luiz", 12.86, 14.35), ("jca", "José Carlos Araújo", 18.18, 19.95),
        ("lage", "Guilherme Lage", 21.42, 26.60), ("milton", "Milton Leite", 31.66, 32.30)]
RECAP = 32.32  # o time completo no fim

sfx, tracks = [], {}
def som(nome, t, dur, vol):
    for k in range(20, 40):  # primeira faixa livre
        if tracks.get(k, -1) <= t:
            tracks[k] = t + dur
            sfx.append(f'<audio id="sfx-{len(sfx):02d}" class="clip" src="assets/sfx-limpo/{nome}.wav" data-start="{t:.2f}" data-duration="{dur}" data-track-index="{k}" data-volume="{vol}"></audio>')
            return

js = []
# Câmera: aproxima e afasta suave (0,5 s) em cada corte, alternando, para a emenda não pular
nivel = [1.0, 1.12]
cur = 1.0
for i, t in enumerate(C["cortes"]):
    alvo = nivel[(i + 1) % 2] if t < 31.4 else 1.2
    js.append(f'tl.fromTo(["#cam","#cam-cut"], {{scale:{cur}}}, {{scale:{alvo}, duration:0.5, ease:"power2.out", immediateRender:false}}, {t});')
    cur = alvo
    som("whoosh-curto", max(0, t - 0.08), 0.6, 0.12)

# Recorte do apresentador só na janela do gancho
js.append(f'tl.set("#cam-cut", {{autoAlpha:1}}, {CUT_WIN[0]}); tl.set("#cam-cut", {{autoAlpha:0}}, {CUT_WIN[1]});')

shake = lambda t: js.append(f'tl.to(["#cam","#cam-cut"], {{keyframes:{{x:[0,-16,12,-7,3,0], rotation:[0,-0.4,0.3,-0.15,0,0]}}, duration:0.32, ease:"none"}}, {t});')
flash = lambda t, o=0.4: js.append(f'tl.fromTo("#flash", {{opacity:{o}}}, {{opacity:0, duration:0.2, ease:"power2.out", immediateRender:false}}, {t});')

gancho_html = []
for i, (gid, txt, a, b) in enumerate(GANCHO):
    cls = "gw nome" if gid == "g-nome" else "gw"
    gancho_html.append(f'<div id="{gid}" class="{cls}"><span>{txt}</span></div>')
    if i == 0:  # primeiro quadro já legível (capa), só assenta
        js.append(f'tl.fromTo("#{gid} span", {{opacity:1, scale:1.25}}, {{opacity:1, scale:1, duration:0.3, ease:"expo.out"}}, 0);')
    else:
        js.append(f'tl.fromTo("#{gid} span", {{opacity:0, scale:2.2, filter:"blur(18px)"}}, {{opacity:1, scale:1, filter:"blur(0px)", duration:0.22, ease:"expo.out"}}, {a});')
        flash(a + 0.02, 0.35)
    js.append(f'tl.set("#{gid} span", {{opacity:0}}, {b});')
    shake(a + 0.02)
som("impacto", 0.0, 1.6, 0.5)
som("whoosh-curto", 1.08, 0.6, 0.4)
som("impacto-grande", 1.41, 2.4, 0.45)
som("brilho", 2.5, 1.5, 0.3)
js.append('tl.fromTo("#scrim", {opacity:1}, {opacity:0, duration:0.15}, 3.3);')

# Tarjas das perguntas
perg_html = []
for n, (pid, txt, emo, a, b) in enumerate(PERG, 1):
    perg_html.append(f'<div id="p-{pid}" class="perg"><div class="chip">Pergunta {n} de {len(PERG)}</div>'
                     f'<div class="caixa"><span class="emo">{emo}</span><span class="txt">{txt}</span></div></div>')
    js.append(f'tl.fromTo("#p-{pid}", {{x:-1150, skewX:-14, opacity:1}}, {{x:0, skewX:0, duration:0.42, ease:"back.out(1.4)"}}, {a});')
    js.append(f'tl.fromTo("#p-{pid} .emo", {{scale:0, rotation:-40}}, {{scale:1, rotation:0, duration:0.35, ease:"back.out(2.5)"}}, {a + 0.18});')
    js.append(f'tl.to("#p-{pid}", {{x:1150, skewX:14, duration:0.3, ease:"power3.in"}}, {b - 0.3});')
    js.append(f'tl.set("#p-{pid}", {{opacity:0}}, {b});')
    som("whoosh", max(0, a - 0.1), 0.9, 0.4)
    som("click", a + 0.18, 0.7, 0.25)
    som("whoosh-curto", b - 0.35, 0.6, 0.25)

# Bolinhas das respostas
def foto(rid, cls="foto"):
    if os.path.exists(f"assets/img/{rid}.jpg"):
        return f'<img class="{cls}" src="assets/img/{rid}.jpg" alt="">'
    return f'<div class="{cls} sem"><span>🎙️</span></div>'

resp_html = []
for rid, nome, a, b in RESP:
    resp_html.append(f'<div id="r-{rid}" class="resp" data-layout-allow-overlap><div class="aro">{foto(rid)}</div><div class="placa">{nome}</div></div>')
    js.append(f'tl.fromTo("#r-{rid} .aro", {{opacity:1, scale:0, rotation:-25}}, {{scale:1, rotation:0, duration:0.45, ease:"back.out(1.8)"}}, {a});')
    js.append(f'tl.fromTo("#r-{rid} .placa", {{opacity:1, y:60, scaleX:0}}, {{y:0, scaleX:1, duration:0.3, ease:"back.out(1.6)"}}, {a + 0.12});')
    js.append(f'tl.to("#r-{rid} .placa", {{scaleX:0, duration:0.16, ease:"power2.in"}}, {b - 0.28});')
    js.append(f'tl.to("#r-{rid} .aro", {{scale:0, rotation:20, duration:0.24, ease:"back.in(1.6)"}}, {b - 0.24});')
    js.append(f'tl.set(["#r-{rid} .aro","#r-{rid} .placa"], {{opacity:0}}, {b});')
    som("bolinha", max(0, a - 0.05), 1.0, 0.45)
    som("whoosh-curto", b - 0.3, 0.6, 0.18)

# Suspense antes do último nome e impacto no "Milton Leite"
som("riser", 30.0, 1.75, 0.35)
som("impacto-grande", 31.68, 1.9, 0.45)
flash(31.70, 0.3)
shake(31.70)

# Fim: o narrador perfeito montado (as seis bolinhas)
recap_html = ['<div id="recap"><div id="recap-tit">O narrador perfeito</div><div id="recap-fila">']
for i, (rid, nome, *_ ) in enumerate(RESP):
    attr = PERG[i][1].replace(" de voz", "")
    recap_html.append(f'<div class="mini" id="m-{rid}">{foto(rid, "mfoto")}<div class="mattr">{attr}</div></div>')
recap_html.append('</div></div>')
js.append(f'tl.fromTo("#recap-tit", {{opacity:0, y:-40, scale:1.3}}, {{opacity:1, y:0, scale:1, duration:0.3, ease:"expo.out"}}, {RECAP});')
js.append(f'tl.fromTo("#recap .mini", {{opacity:0, scale:0}}, {{opacity:1, scale:1, duration:0.3, ease:"back.out(2)", stagger:0.07}}, {RECAP + 0.08});')
som("whoosh", RECAP - 0.1, 0.9, 0.35)
for i in range(6):
    som("click", RECAP + 0.08 + 0.07 * i, 0.7, 0.18)

doc = f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
      @font-face {{ font-family: "Noto Color Emoji"; src: local("Noto Color Emoji"), local("NotoColorEmoji"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Barlow Condensed", sans-serif; }}
      #cam, #cam-cut {{ position: absolute; inset: 0; transform-origin: 50% 30%; }}
      #cam-cut {{ z-index: 20; visibility: hidden; }}
      video.full {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #ganchos {{ position: absolute; inset: 0; z-index: 10; pointer-events: none; }}
      #scrim {{ position: absolute; left: 0; top: 0; width: 1080px; height: 900px; background: linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,.4) 55%, rgba(0,0,0,0) 100%); }}
      .gw {{ position: absolute; left: 0; top: 410px; width: 1080px; text-align: center; white-space: nowrap; }}
      .gw span {{ display: inline-block; opacity: 0; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 236px; line-height: 1; text-transform: uppercase; color: #ffd318; text-shadow: 0 10px 40px rgba(0,0,0,.45), 0 2px 6px rgba(0,0,0,.4); }}
      .gw.nome {{ top: 450px; }}
      .gw.nome span {{ font-size: 168px; color: #ffffff; }}
      #flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 35; pointer-events: none; }}
      .perg {{ position: absolute; left: 0; top: 330px; width: 1080px; text-align: center; z-index: 25; opacity: 0; }}
      .chip {{ display: inline-block; background: #0b0b0b; color: #ffd318; font-weight: 700; font-size: 40px; letter-spacing: .06em; text-transform: uppercase; padding: 4px 18px; transform: rotate(-2deg) translateY(10px); position: relative; z-index: 2; }}
      .caixa {{ display: block; width: max-content; margin: 0 auto; background: #ffd318; color: #0b0b0b; padding: 6px 40px 10px 30px; transform: rotate(-2deg); box-shadow: 0 14px 40px rgba(0,0,0,.45); white-space: nowrap; }}
      .caixa .emo {{ display: inline-block; font-size: 92px; vertical-align: middle; margin-right: 18px; font-family: "Noto Color Emoji", sans-serif; }}
      .caixa .txt {{ font-weight: 700; font-size: 128px; line-height: 1.05; text-transform: uppercase; vertical-align: middle; }}
      .resp {{ position: absolute; left: 0; top: 1230px; width: 1080px; height: 520px; z-index: 25; }}
      .aro {{ position: absolute; left: 345px; top: 0; width: 390px; height: 390px; border-radius: 50%; border: 12px solid #ffd318; overflow: hidden; background: #1a1a1a; box-shadow: 0 16px 50px rgba(0,0,0,.55); opacity: 0; }}
      .foto {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
      .sem, .mfoto.sem {{ display: flex; align-items: center; justify-content: center; background: radial-gradient(circle at 50% 40%, #2a2a2a, #0b0b0b); }}
      .sem span {{ font-size: 170px; font-family: "Noto Color Emoji", sans-serif; }}
      .placa {{ position: absolute; left: 0; right: 0; top: 362px; margin: 0 auto; width: max-content; background: #0b0b0b; color: #ffffff; border: 4px solid #ffd318; font-weight: 700; font-size: 70px; line-height: 1.1; text-transform: uppercase; padding: 2px 28px 6px; transform: rotate(-2deg); opacity: 0; white-space: nowrap; }}
      #recap {{ position: absolute; left: 0; top: 1250px; width: 1080px; z-index: 26; text-align: center; }}
      #recap-tit {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 96px; color: #ffd318; text-transform: uppercase; text-shadow: 0 6px 24px rgba(0,0,0,.6); opacity: 0; }}
      #recap-fila {{ display: flex; justify-content: center; gap: 14px; margin-top: 14px; }}
      .mini {{ width: 158px; opacity: 0; }}
      .mfoto {{ width: 158px; height: 158px; border-radius: 50%; border: 7px solid #ffd318; object-fit: cover; display: block; overflow: hidden; background: #1a1a1a; box-shadow: 0 8px 24px rgba(0,0,0,.5); }}
      .mfoto.sem span {{ font-size: 70px; font-family: "Noto Color Emoji", sans-serif; }}
      .mattr {{ margin-top: 6px; background: #0b0b0b; color: #ffd318; font-weight: 700; font-size: 30px; line-height: 1.15; text-transform: uppercase; padding: 2px 4px; white-space: nowrap; }}
      #mosca {{ position: absolute; top: 150px; right: 56px; width: 150px; z-index: 40; }}
      #mosca img {{ width: 150px; display: block; filter: drop-shadow(0 2px 8px rgba(0,0,0,.35)); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="presenter" class="clip full" src="assets/presenter.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
      </div>
      <div id="ganchos" data-layout-allow-overlap data-layout-allow-occlusion><div id="scrim"></div>
        {chr(10).join("        " + h for h in gancho_html).lstrip()}
      </div>
      <div id="cam-cut">
        <video id="cut-00" class="clip full" src="assets/cut/gancho-00.webm" data-start="0" data-media-start="0" data-duration="{CUT_WIN[1]}" data-track-index="6" data-layout-allow-occlusion muted playsinline></video>
      </div>
      {chr(10).join("      " + h for h in perg_html).lstrip()}
      {chr(10).join("      " + h for h in resp_html).lstrip()}
      {"".join(recap_html)}
      <div id="flash"></div>
      <div id="legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:30"></div>
      <div id="mosca"><img class="clip" src="assets/img/mosca-goat.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="GOAT" /></div>
      <!-- Trilha: "Hustle" — Kevin MacLeod (incompetech.com), CC BY 4.0 -->
      <audio id="trilha" class="clip" src="assets/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0" data-track-index="10" data-volume="0.11" data-fade-in="0.2" data-fade-out="0.8"></audio>
      {chr(10).join("      " + s for s in sfx).lstrip()}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      {chr(10).join("      " + j for j in js).lstrip()}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open("index.html", "w").write(doc)
print("index.html", DUR, "s,", len(sfx), "efeitos")
