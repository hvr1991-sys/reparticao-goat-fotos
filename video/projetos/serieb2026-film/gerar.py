"""Gera index.html (HyperFrames 9:16) da classificação da Série B 2026 rodada a rodada, com destaque para o Fortaleza.
Dados em dados.json (posição de cada clube em cada rodada + pontos finais). Uso: python3 gerar.py"""
import json

D = json.load(open("dados.json"))
TIMES = D["times"]
DEST = "FOR"
PASSO = 0.62                                   # tempo de cada rodada na tela
PAUSA = {1: ("LANTERNA", 1.4), 7: ("LÍDER", 1.4), 38: ("4º · PLAYOFF", 3.0)}  # rodadas com pausa e palavra
T0 = 2.9                                       # tabela entra (depois do gancho)

# Agenda: início de cada rodada
t, inicio = T0, {}
for r in range(1, 39):
    inicio[r] = round(t, 3)
    t += PASSO + PAUSA.get(r, ("", 0))[1]
TP = round(t, 3)                               # cortina para o playoff
TF = round(TP + 7.4, 3)                        # cortina para o final
DUR = round(TF + 5.2, 2)

TOP, PITCH, ALT = 552, 48, 43
Y = lambda p: TOP + (p - 1) * PITCH
fort = next(x for x in TIMES if x["sigla"] == DEST)

sfx = []
def som(arq, t, vol, dur):
    sfx.append(f'<audio id="sfx{len(sfx):02d}-{arq}" class="clip" src="assets/sfx-limpo/{arq}.wav" data-start="{t:.3f}" data-duration="{dur}" '
               f'data-track-index="{20 + len(sfx) % 6}" data-volume="{vol}"></audio>')

# gancho
som("impacto", 0.15, 0.55, 2.0); som("whoosh", 0.95 - 0.53, 0.35, 1.2); som("impacto", 1.55, 0.4, 2.0)
som("whoosh", 2.62 - 0.53, 0.45, 1.2)                  # cortina para a tabela
for r in range(2, 39):
    som("tick", inicio[r] - 0.05, 0.22, 0.35)          # tabela se reordena
for r, (pal, _) in PAUSA.items():
    som("impacto", inicio[r] + PASSO * 0.6 - 0.05, 0.5, 2.0)  # faixa com a palavra bate
    som("whoosh", inicio[r] + PASSO * 0.6 + 1.15 - 0.53 + (0.6 if r == 38 else 0), 0.3, 1.2)  # faixa sai
som("riser", inicio[38] + 2.0, 0.3, 2.78)              # pontos finais aparecem
som("whoosh", TP - 0.53, 0.45, 1.2)                    # cortina playoff
for k, dt in enumerate((0.7, 2.0, 3.4)):
    som("whoosh", TP + dt - 0.53, 0.3, 1.2)
som("impacto", TP + 4.9, 0.5, 2.0)                     # agregado
som("whoosh", TF - 0.53, 0.45, 1.2)                    # cortina final
som("impacto-epico", TF + 0.75 - 0.6, 0.6, 3.5)        # SÉRIE A

linhas = "\n".join(
    f'<div class="row{" dest" if x["sigla"] == DEST else ""}" data-layout-allow-overlap id="r-{x["sigla"]}" style="top:0;transform:translateY({Y(x["pos"][0])}px)">'
    f'<span class="nm">{x["nome"].upper()}</span><span class="pts">{x["pts"]} PTS</span></div>' for x in TIMES)
posicoes = "\n".join(f'<div class="pn" style="top:{Y(p)}px"><i class="z{1 if p <= 2 else 2 if p <= 6 else 3 if p >= 17 else 0}"></i>{p}</div>' for p in range(1, 21))
nums = "".join(f'<span class="cn" id="n{r}">{r}ª</span>' for r in range(1, 39))
fpos = "".join(f'<span class="cn" id="fp{r}">{p}º</span>' for r, p in enumerate(fort["pos"], 1))
faixas = "".join(f'<div class="band" data-layout-allow-occlusion id="b{r}"><span>{pal}</span></div>' for r, (pal, _) in PAUSA.items())

html = f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0b0b0b; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Barlow Condensed", sans-serif; color: #fff; }}
      #cam {{ position: absolute; inset: 0; }}
      #bg {{ position: absolute; inset: -40px; background: url("assets/img/torcida.jpg") 30% 14%/auto 150%; filter: blur(2px); transform-origin: 40% 25%; }}
      #dim {{ position: absolute; inset: 0; background: #0b0b0b; opacity: .45; }}
      .big {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; text-transform: uppercase; line-height: .9; }}
      .scene {{ position: absolute; inset: 0; }}
      /* gancho */
      #h1 {{ position: absolute; left: 0; width: 1080px; top: 640px; text-align: center; font-size: 200px; color: #FFD318; opacity: 0; }}
      #h2, #h3 {{ position: absolute; left: 0; width: 1080px; text-align: center; font-size: 104px; opacity: 0; }}
      #h2 {{ top: 860px; }} #h3 {{ top: 970px; color: #FFD318; }}
      /* tabela */
      #tab {{ opacity: 0; }}
      #tit {{ position: absolute; left: 90px; top: 168px; font-weight: 600; font-size: 40px; letter-spacing: .1em; }}
      #tit b {{ color: #FFD318; font-weight: 700; }}
      #rlab {{ position: absolute; left: 92px; top: 300px; font-weight: 600; font-size: 44px; letter-spacing: .3em; }}
      #num {{ position: absolute; left: 86px; top: 352px; width: 340px; height: 160px; }}
      #num .cn {{ font-size: 170px; color: #FFD318; }}
      #badge {{ position: absolute; right: 90px; top: 300px; width: 410px; height: 212px; background: #FFD318; color: #0b0b0b; border-radius: 10px; }}
      #badge .lb {{ position: absolute; left: 0; width: 100%; top: 16px; text-align: center; font-weight: 700; font-size: 46px; letter-spacing: .16em; }}
      #fpos {{ position: absolute; left: 0; width: 100%; top: 72px; height: 130px; }}
      #fpos .cn {{ width: 100%; text-align: center; font-size: 130px; }}
      .cn {{ position: absolute; left: 0; top: 0; opacity: 0; font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; line-height: 1; }}
      .pn {{ position: absolute; left: 90px; width: 66px; height: {ALT}px; line-height: {ALT}px; text-align: center; font-weight: 700; font-size: 31px; background: rgba(11,11,11,.82); border-radius: 6px 0 0 6px; }}
      .pn i {{ position: absolute; left: 0; top: 0; bottom: 0; width: 7px; border-radius: 6px 0 0 6px; }}
      .z1 {{ background: #36d07a; }} .z2 {{ background: #4aa3ff; }} .z3 {{ background: #ff4d4d; }}
      .row {{ position: absolute; left: 160px; width: 790px; height: {ALT}px; line-height: {ALT}px; background: rgba(11,11,11,.82); border-radius: 0 6px 6px 0; padding: 0 22px; font-weight: 600; font-size: 31px; letter-spacing: .03em; }}
      .row.dest {{ background: #FFD318; color: #0b0b0b; font-weight: 700; z-index: 5; }}
      .row .pts {{ position: absolute; right: 22px; top: 0; opacity: 0; font-weight: 700; }}
      #leg {{ position: absolute; left: 90px; top: {Y(20) + ALT + 26}px; font-weight: 500; font-size: 30px; display: flex; gap: 34px; }}
      #leg i {{ display: inline-block; width: 18px; height: 18px; border-radius: 3px; margin-right: 10px; }}
      .band {{ position: absolute; left: 0; top: 290px; width: 1080px; height: 232px; background: #FFD318; color: #0b0b0b; display: flex; align-items: center; justify-content: center; transform: scaleX(0); z-index: 8; }}
      .band span {{ font-family: "Barlow Semi Condensed", sans-serif; font-weight: 800; font-size: 170px; line-height: 1; padding-top: 10px; }}
      /* playoff */
      #po {{ opacity: 0; }}
      #poT {{ position: absolute; left: 0; width: 1080px; top: 430px; text-align: center; font-weight: 700; font-size: 58px; letter-spacing: .24em; color: #FFD318; }}
      .jogo {{ position: absolute; left: 70px; width: 940px; height: 220px; background: rgba(11,11,11,.85); border-radius: 12px; border-left: 10px solid #FFD318; opacity: 0; }}
      .jogo .q {{ position: absolute; left: 40px; top: 24px; font-weight: 600; font-size: 38px; letter-spacing: .14em; color: #bbb; }}
      .jogo .p {{ position: absolute; left: 40px; top: 92px; font-size: 80px; white-space: nowrap; }}
      .jogo .p b {{ color: #FFD318; }}
      #j1 {{ top: 560px; }} #j2 {{ top: 820px; }}
      #agg {{ position: absolute; left: 70px; width: 940px; top: 1090px; height: 150px; background: #FFD318; color: #0b0b0b; border-radius: 12px; text-align: center; font-size: 112px; line-height: 160px; opacity: 0; }}
      #pub {{ position: absolute; left: 0; width: 1080px; top: 1280px; text-align: center; font-weight: 600; font-size: 44px; letter-spacing: .08em; opacity: 0; }}
      /* final */
      #fim {{ opacity: 0; }}
      #f1 {{ position: absolute; left: 0; width: 1080px; top: 640px; text-align: center; font-weight: 700; font-size: 84px; letter-spacing: .12em; opacity: 0; }}
      #f2 {{ position: absolute; left: 0; width: 1080px; top: 740px; text-align: center; font-size: 290px; color: #FFD318; opacity: 0; }}
      #f3 {{ position: absolute; left: 0; width: 1080px; top: 1030px; text-align: center; font-weight: 600; font-size: 54px; letter-spacing: .2em; opacity: 0; }}
      #cort {{ position: absolute; inset: 0; background: #FFD318; z-index: 30; }}
      #flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; z-index: 31; }}
      #cred {{ position: absolute; left: 0; width: 1080px; top: 1606px; text-align: center; font-weight: 500; font-size: 28px; color: rgba(255,255,255,.75); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0">
        <div id="bg"></div><div id="dim"></div>
        <div class="scene" id="gancho">
          <div id="h1" class="big">FORTALEZA</div>
          <div id="h2" class="big">DA LANTERNA</div>
          <div id="h3" class="big">AO ACESSO</div>
        </div>
        <div class="scene" id="tab">
          <div id="tit">SÉRIE B <b>2026</b> · RODADA A RODADA</div>
          <div id="rlab">RODADA</div>
          <div id="num" data-layout-allow-overlap>{nums}</div>
          <div id="badge" data-layout-allow-overlap><div class="lb">FORTALEZA</div><div id="fpos">{fpos}</div></div>
          {posicoes}
          {linhas}
          <div id="leg"><span><i class="z1"></i>Acesso</span><span><i class="z2"></i>Playoff</span><span><i class="z3"></i>Rebaixamento</span></div>
          {faixas}
        </div>
        <div class="scene" id="po">
          <div id="poT">PLAYOFF DO ACESSO</div>
          <div class="jogo" id="j1"><div class="q">IDA · 22/11 · CRICIÚMA</div><div class="p big">CRICIÚMA 1 × 0 <b>FORTALEZA</b></div></div>
          <div class="jogo" id="j2"><div class="q">VOLTA · 28/11 · CASTELÃO</div><div class="p big"><b>FORTALEZA</b> 2 × 0 CRICIÚMA</div></div>
          <div id="agg" class="big">AGREGADO 2 × 1</div>
          <div id="pub">54.734 TORCEDORES NO CASTELÃO</div>
        </div>
        <div class="scene" id="fim">
          <div id="f1">DE VOLTA À</div>
          <div id="f2" class="big">SÉRIE A</div>
          <div id="f3">FORTALEZA · 2027</div>
        </div>
        <div id="cred">Foto: A. M. B. Berwanger / Wikimedia (CC BY-SA 4.0)</div>
      </div>
      <div id="cort"></div><div id="flash"></div>
      <img id="logo" data-layout-ignore class="clip" src="assets/img/logo-branco.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="Canal GOAT" style="position:absolute;top:150px;right:56px;width:150px;z-index:40;filter:drop-shadow(0 2px 8px rgba(0,0,0,.35))" />
      <!-- Trilha: "Movement Proposition" — Kevin MacLeod (incompetech.com), CC BY 4.0 -->
      <audio id="music" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0" data-track-index="10" data-volume="0.35" data-fade-in="0.3" data-fade-out="1.5"></audio>
      {chr(10).join(sfx)}
    </div>
    <script>
      const D = {json.dumps({"times": [{"s": x["sigla"], "pos": x["pos"]} for x in TIMES], "ini": inicio, "pausa": {r: p[1] for r, p in PAUSA.items()}})};
      const T0 = {T0}, TP = {TP}, TF = {TF}, DUR = {DUR}, PASSO = {PASSO}, TOP = {TOP}, PITCH = {PITCH};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cort", {{ xPercent: 100 }}, 0);
      const Y = (p) => TOP + (p - 1) * PITCH;
      const shake = (t) => tl.to("#cam", {{ keyframes: {{ x: [0, -16, 12, -7, 3, 0], y: [0, 8, -6, 3, 0, 0] }}, duration: 0.32, ease: "none" }}, t);
      const flash = (t, o = 0.75) => tl.fromTo("#flash", {{ opacity: o }}, {{ opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }}, t);
      const cortina = (t, sai, entra) => {{
        tl.fromTo("#cort", {{ xPercent: 100 }}, {{ xPercent: 0, duration: 0.3, ease: "power3.in", immediateRender: false }}, t);
        tl.set(sai, {{ opacity: 0 }}, t + 0.3); tl.set(entra, {{ opacity: 1 }}, t + 0.3);
        tl.to("#cort", {{ xPercent: -100, duration: 0.32, ease: "power3.out" }}, t + 0.32);
      }};
      // Fundo: torcida com zoom lento contínuo
      tl.fromTo("#bg", {{ scale: 1.0 }}, {{ scale: 1.14, duration: DUR, ease: "none" }}, 0);
      // GANCHO: FORTALEZA bate em 0,2 s
      tl.fromTo("#h1", {{ opacity: 0, scale: 1.8 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "power4.in" }}, 0.02); flash(0.2); shake(0.2);
      tl.fromTo("#h2", {{ opacity: 0, x: -140 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, 0.95);
      tl.fromTo("#h3", {{ opacity: 0, scale: 1.6 }}, {{ opacity: 1, scale: 1, duration: 0.16, ease: "power4.in" }}, 1.45); flash(1.6, 0.5); shake(1.6);
      // TABELA
      cortina(2.62, "#gancho", "#tab");
      tl.to("#dim", {{ opacity: 0.6, duration: 0.01 }}, 2.92);
      for (let r = 1; r <= 38; r++) {{
        const t = D.ini[r];
        tl.set("#n" + r, {{ opacity: 1 }}, t); tl.set("#fp" + r, {{ opacity: 1 }}, t);
        if (r < 38) {{ tl.set("#n" + r, {{ opacity: 0 }}, D.ini[r + 1]); tl.set("#fp" + r, {{ opacity: 0 }}, D.ini[r + 1]); }}
        if (r > 1) {{
          D.times.forEach((x) => {{ if (x.pos[r - 1] !== x.pos[r - 2]) tl.to("#r-" + x.s, {{ y: Y(x.pos[r - 1]), duration: 0.42, ease: "power2.inOut" }}, t - 0.05); }});
          tl.fromTo("#num", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.25, ease: "expo.out", transformOrigin: "0% 50%", immediateRender: false }}, t);
        }}
        if (D.pausa[r]) {{
          const tb = t + PASSO * 0.6, out = tb + 1.15 + (r === 38 ? 0.6 : 0);
          tl.fromTo("#b" + r, {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.14, ease: "power4.in" }}, tb - 0.14);
          tl.fromTo("#b" + r + " span", {{ scale: 1.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.14, ease: "power4.in" }}, tb - 0.14);
          flash(tb, 0.55); shake(tb);
          tl.to("#b" + r, {{ clipPath: "inset(0 0 0 100%)", duration: 0.3, ease: "power3.in" }}, out);
        }}
      }}
      tl.fromTo([...D.times].sort((a, b) => a.pos[37] - b.pos[37]).map((x) => "#r-" + x.s + " .pts"), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.3, stagger: 0.03, ease: "expo.out" }}, D.ini[38] + 2.0);
      // PLAYOFF
      cortina(TP, "#tab", "#po");
      tl.fromTo("#poT", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, TP + 0.4);
      tl.fromTo("#j1", {{ opacity: 0, x: 200 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, TP + 0.7);
      tl.fromTo("#j2", {{ opacity: 0, x: 200 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "expo.out" }}, TP + 2.0);
      tl.fromTo("#pub", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, TP + 3.4);
      tl.fromTo("#agg", {{ opacity: 0, scale: 1.5 }}, {{ opacity: 1, scale: 1, duration: 0.16, ease: "power4.in" }}, TP + 4.9 - 0.16); flash(TP + 4.9, 0.5); shake(TP + 4.9);
      // FINAL: SÉRIE A trava no centro até o fim
      cortina(TF, "#po", "#fim");
      tl.to("#dim", {{ opacity: 0.5, duration: 0.01 }}, TF + 0.3);
      tl.fromTo("#f1", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "expo.out" }}, TF + 0.4);
      tl.fromTo("#f2", {{ opacity: 0, scale: 2 }}, {{ opacity: 1, scale: 1, duration: 0.2, ease: "power4.in" }}, TF + 0.55); flash(TF + 0.75, 0.85); shake(TF + 0.75);
      tl.fromTo("#f3", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, TF + 1.3);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("index.html", "w").write(html)
print(f"duração {DUR}s · playoff {TP}s · final {TF}s · {len(sfx)} efeitos")
