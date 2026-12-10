"""Gera o index.html do vídeo "Agenda SPL – Vini Pereira" (9:16, HyperFrames).

Tempos em segundos do apresentador já sem as pausas (assets/presenter.mp4, ver cortes.json).
Rodar: python3 gerar.py  (de dentro desta pasta)
"""
import json

DUR = 113.1
cortes = json.load(open("cortes.json"))["cuts"]

# ---------------------------------------------------------------- ganchos (palavra atrás do recorte)
# (início da janela do recorte, fim, quando a palavra é dita, linha pequena, palavra, tamanho)
GANCHOS = [
    (7.80, 10.40, 7.98, "", "15ª RODADA", 200),
    (23.95, 26.60, 24.16, "SUPER", "SEXTA", 300),
    (57.20, 59.70, 57.40, "O CLÁSSICO", "DÉRBI DO MAR", 178),
    (91.45, 94.00, 91.62, "", "CRISTIANO", 230),
    (110.85, DUR, 111.00, "RUMO AO", "1000", 330),
]
TOPO_CABECA = [728, 772, 716, 628, 824]

# ---------------------------------------------------------------- jogos
JOGOS = {
    "j1": ("SEXTA · 11/12", "AL QADSIAH", "AL FATEH", "08:40", "ESTREIA DO ARAMCO STADIUM"),
    "j2": ("SEXTA · 11/12", "AL KHOLOOD", "AL HILAL", "11:50", "VALE A LIDERANÇA"),
    "j3": ("SEXTA · 11/12", "AL ITTIHAD", "AL AHLI", "14:30", "DÉRBI DO MAR"),
    "j4": ("SÁBADO · 12/12", "AL NASSR", "AL SHABAB", "", '<span class="t1">DÉRBI DE RIAD</span><span class="t2" style="display:none">BRIGA PELA LIDERANÇA</span>'),
}
# (id do card, entra, sai)
CARDS = [
    ("loc1", 1.25, 6.95),
    ("bruno", 11.45, 16.15),
    ("j1", 26.15, 28.85),
    ("j1b", 37.70, 40.50),
    ("j2", 41.55, 47.50),
    ("j3", 69.25, 73.45),
    ("neom", 74.10, 81.10),
    ("loc2", 94.25, 97.95),
    ("j4", 98.05, 103.95),
]


# entrada das linhas do resumo: 3 da sexta, 2 do sábado
RT = [104.75, 105.07, 105.39, 106.15, 106.47]


def jogo_html(cid, dados, video=None):
    dia, a, b, hora, tag = dados
    hora_html = (f'<div class="g-hora">{hora}<span>HORÁRIO DE BRASÍLIA</span></div>' if hora
                 else '<div class="g-hora g-hora-s">SÁBADO<span>NA 15ª RODADA</span></div>')
    vid = ""
    if video:
        vid = (f'<div class="g-vid"><video id="{cid}-v" class="clip" src="{video[0]}" data-start="{video[1]}" '
               f'data-duration="{video[2]}" data-track-index="{video[3]}" muted playsinline></video></div>')
    return f"""
      <div id="{cid}" class="card gcard{' gcard-v' if video else ''}">
        <div class="g-acc"></div>
        {vid}
        <div class="g-top"><span class="pill">{dia}</span><span class="g-live"><i></i>AO VIVO NO CANAL GOAT</span></div>
        <div class="g-times"><span>{a}</span><em>x</em><span>{b}</span></div>
        <div class="g-bot">{hora_html}<div class="g-tag">{tag}</div></div>
      </div>"""


def html():
    tracks = 30
    parts = []
    # cards de jogo
    parts.append(jogo_html("j1", JOGOS["j1"]))
    parts.append(jogo_html("j1b", JOGOS["j1"]))
    parts.append(jogo_html("j2", JOGOS["j2"]))
    parts.append(jogo_html("j3", JOGOS["j3"]))
    parts.append(jogo_html("j4", JOGOS["j4"]))
    ganchos = []
    for i, (a, b, t, peq, pal, fs) in enumerate(GANCHOS):
        base = TOPO_CABECA[i] + 70  # a parte de baixo passa por trás da cabeça (lição do dono)
        ganchos.append(f"""
      <div id="hk{i}" class="hook" style="top:{base - fs * 0.86 - (96 if peq else 0)}px">
        {f'<div class="hk-s">{peq}</div>' if peq else ''}<div class="hk-w" style="font-size:{fs}px">{pal}</div>
      </div>""")
    cuts = "\n".join(
        f'        <video id="cut-{i:02d}" class="clip cutv" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" '
        f'data-duration="{round(b - a, 3)}" data-track-index="{6 + i}" data-layout-allow-occlusion muted playsinline></video>'
        for i, (a, b, *_r) in enumerate(GANCHOS))

    sfx = []

    def s(nome, t, vol, dur):
        dur = round(min(dur, DUR - t), 2)
        sfx.append(f'      <audio id="sfx-{len(sfx):02d}" class="clip" src="assets/sfx-limpo/{nome}.wav" data-start="{t:.2f}" data-duration="{dur}" '
                   f'data-track-index="{40 + len(sfx)}" data-volume="{vol}"></audio>')

    SFXD = {"whoosh-card": 1.38, "swipe": 0.97, "hit": 1.8, "hit-grande": 2.4, "click": 0.77, "riser": 2.79, "shutter": 0.56}
    S = lambda n, t, v: s(n, t, v, SFXD[n])
    # abertura
    S("hit", 0.12, 0.55)
    # cards: whoosh na entrada, swipe na saída
    for cid, a, b in CARDS:
        S("whoosh-card", max(0, a - 0.12), 0.5)
        S("swipe", b - 0.25, 0.35)
    S("click", 4.05, 0.45)          # "casa do Diriyah"
    S("shutter", 11.5, 0.5)          # foto Bruno Lage
    S("click", 12.62, 0.5)           # carimbo PRESSIONADO
    S("click", 43.5, 0.45)           # tag liderança
    S("click", 102.55, 0.45)         # tag liderança Nassr
    S("riser", 21.40, 0.38)          # sobe para a SUPER SEXTA
    for i, (a, b, t, *_r) in enumerate(GANCHOS):
        S("hit-grande" if i in (1, 4) else "hit", t - 0.02, 0.7 if i in (1, 4) else 0.6)
    # b-roll: Aramco, foto do dérbi, torcida, resumo
    S("whoosh-card", 28.80, 0.55); S("swipe", 32.95, 0.4); S("click", 33.35, 0.45); S("click", 36.12, 0.45)
    S("swipe", 37.55, 0.4)
    S("whoosh-card", 59.60, 0.55); S("swipe", 63.40, 0.45); S("swipe", 68.70, 0.45)
    S("click", 74.12, 0.45)
    S("whoosh-card", 104.20, 0.55)
    for t in RT:
        S("click", t, 0.4)
    S("whoosh-card", 105.75, 0.4)      # entra o sábado
    S("swipe", 110.62, 0.4)

    return f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 600; src: url("assets/fonts/BarlowCondensed-SemiBold.woff2") format("woff2"); }}
      @font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
      :root {{ --goat: #ffd318; --night: #0b0b0b; --glass: rgba(11, 11, 11, 0.84); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--night); }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; font-family: "Barlow Condensed", sans-serif; color: #fff; }}
      #stage {{ position: absolute; inset: 0; }}
      #cam, #cam-cut {{ position: absolute; inset: 0; transform-origin: 50% 38%; }}
      #cam {{ z-index: 0; }}
      #cam-cut {{ z-index: 12; pointer-events: none; }}
      #presenter, .cutv {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #vignette {{ position: absolute; inset: 0; z-index: 2; background: radial-gradient(ellipse 80% 70% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%); }}
      #dim {{ position: absolute; inset: 0; z-index: 3; background: #0b0b0b; opacity: 0; }}
      #flash {{ position: absolute; inset: 0; z-index: 60; background: #fff; opacity: 0; }}
      #logo-wrap {{ position: absolute; top: 150px; right: 56px; width: 150px; z-index: 80; }}
      #logo-wrap img {{ width: 150px; display: block; filter: drop-shadow(0 2px 8px rgba(0,0,0,0.35)); }}

      /* cabeçalho fixo, na linha da mosca */
      #head {{ position: absolute; top: 150px; left: 56px; height: 92px; z-index: 40; display: flex; align-items: stretch; opacity: 0;
              box-shadow: 0 16px 40px rgba(0,0,0,0.35); border-radius: 16px; overflow: hidden; }}
      #head .h-a {{ background: var(--goat); color: var(--night); font-weight: 700; font-size: 44px; line-height: 92px; padding: 0 22px; letter-spacing: 1px; }}
      #head .h-b {{ background: var(--glass); padding: 12px 22px 0; }}
      #head .h-b b {{ display: block; font-size: 38px; line-height: 40px; font-weight: 700; letter-spacing: 1px; }}
      #head .h-b span {{ display: block; font-size: 24px; line-height: 28px; color: var(--goat); font-weight: 600; letter-spacing: 3px; }}

      /* ganchos atrás do recorte */
      .hook {{ position: absolute; left: 0; width: 1080px; text-align: center; z-index: 10; opacity: 0; }}
      .hk-s {{ font-size: 84px; line-height: 96px; font-weight: 700; color: #fff; letter-spacing: 10px; -webkit-text-stroke: 8px #0b0b0b; paint-order: stroke fill; text-shadow: 0 6px 24px rgba(0,0,0,0.55); }}
      .hk-w {{ font-weight: 700; line-height: 0.86; color: var(--goat); letter-spacing: 2px; -webkit-text-stroke: 10px #0b0b0b; paint-order: stroke fill; text-shadow: 0 14px 40px rgba(0,0,0,0.55); white-space: nowrap; }}

      /* cards flutuantes */
      .card {{ position: absolute; z-index: 30; opacity: 0; }}
      .gcard {{ left: 56px; top: 290px; width: 968px; height: 372px; border-radius: 34px; background: var(--glass);
               border: 2px solid rgba(255, 211, 24, 0.38); box-shadow: 0 30px 80px rgba(0,0,0,0.5); overflow: hidden; padding: 30px 40px 0 58px; }}
      .g-acc {{ position: absolute; left: 0; top: 0; bottom: 0; width: 14px; background: var(--goat); }}
      .g-top {{ display: flex; justify-content: space-between; align-items: center; }}
      .pill {{ background: var(--goat); color: var(--night); font-weight: 700; font-size: 34px; line-height: 50px; padding: 0 20px; border-radius: 12px; letter-spacing: 1px; }}
      .g-live {{ font-size: 28px; font-weight: 600; letter-spacing: 3px; color: rgba(255,255,255,0.86); display: flex; align-items: center; }}
      .g-live i {{ width: 16px; height: 16px; border-radius: 50%; background: #ff3b30; margin-right: 12px; box-shadow: 0 0 14px #ff3b30; }}
      .g-times {{ margin-top: 22px; font-size: 92px; line-height: 100px; font-weight: 700; display: flex; align-items: baseline; gap: 26px; white-space: nowrap; }}
      .g-times em {{ font-style: normal; color: var(--goat); font-size: 64px; font-weight: 600; }}
      .g-bot {{ margin-top: 18px; display: flex; justify-content: space-between; align-items: flex-end; }}
      .g-hora {{ font-size: 112px; line-height: 100px; font-weight: 700; color: var(--goat); display: flex; align-items: flex-end; gap: 16px; }}
      .g-hora span {{ font-size: 24px; line-height: 30px; letter-spacing: 2px; color: rgba(255,255,255,0.75); width: 130px; font-weight: 600; margin-bottom: 8px; }}
      .g-hora-s {{ font-size: 84px; line-height: 92px; }}
      .g-tag {{ border: 3px solid var(--goat); color: var(--goat); font-weight: 700; font-size: 32px; line-height: 56px; padding: 0 20px; border-radius: 12px; letter-spacing: 1px; margin-bottom: 14px; white-space: nowrap; text-align: center; }}
      .gcard-v {{ top: 290px; height: 372px; }}
      .g-vid {{ position: absolute; inset: 0; opacity: 0.32; }}
      .g-vid video {{ width: 100%; height: 100%; object-fit: cover; }}

      .loc {{ left: 56px; top: 290px; display: flex; align-items: center; gap: 22px; padding: 20px 34px 20px 24px; border-radius: 28px;
             background: var(--glass); border: 2px solid rgba(255,211,24,0.38); box-shadow: 0 24px 60px rgba(0,0,0,0.45); }}
      .loc svg {{ width: 70px; height: 70px; flex: none; }}
      .loc b {{ display: block; font-size: 70px; line-height: 72px; font-weight: 700; letter-spacing: 1px; }}
      .loc .l-sub {{ position: relative; height: 40px; overflow: hidden; }}
      .loc .l-sub span {{ position: absolute; left: 0; top: 0; font-size: 34px; line-height: 40px; color: var(--goat); font-weight: 600; letter-spacing: 3px; white-space: nowrap; }}

      .pcard {{ left: 56px; top: 290px; width: 968px; height: 400px; display: flex; gap: 30px; align-items: center; }}
      .pcard .p-img {{ width: 330px; height: 400px; border-radius: 28px; overflow: hidden; border: 4px solid var(--goat); box-shadow: 0 30px 70px rgba(0,0,0,0.5); flex: none; transform: rotate(-3deg); }}
      .pcard .p-img img {{ width: 100%; height: 100%; object-fit: cover; }}
      .pcard .p-info {{ background: var(--glass); border-radius: 28px; padding: 26px 32px; border: 2px solid rgba(255,211,24,0.38); box-shadow: 0 24px 60px rgba(0,0,0,0.45); position: relative; }}
      .pcard .p-info b {{ display: block; font-size: 78px; line-height: 80px; font-weight: 700; white-space: nowrap; }}
      .pcard .p-info span {{ display: block; font-size: 32px; line-height: 40px; color: var(--goat); font-weight: 600; letter-spacing: 2px; }}
      .stamp {{ display: inline-block; margin-top: 16px; background: var(--goat); color: var(--night); font-weight: 700; font-size: 46px; line-height: 64px; padding: 0 22px; border-radius: 10px; letter-spacing: 2px; transform: rotate(-4deg); opacity: 0; }}
      #neom .p-img {{ width: 420px; height: 336px; }}

      /* b-roll em card grande (fundo do apresentador desfocado) */
      .bcard {{ left: 108px; top: 300px; width: 864px; height: 1080px; border-radius: 40px; overflow: hidden; border: 4px solid var(--goat); box-shadow: 0 40px 100px rgba(0,0,0,0.6); }}
      .bcard video, .bcard img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      .blabel {{ position: absolute; left: 108px; top: 1412px; z-index: 31; opacity: 0; }}
      .blabel b {{ display: inline-block; background: var(--goat); color: var(--night); font-size: 60px; line-height: 78px; padding: 0 24px; border-radius: 12px; font-weight: 700; letter-spacing: 1px; }}
      .blabel span {{ display: block; margin-top: 12px; font-size: 40px; line-height: 46px; font-weight: 600; letter-spacing: 2px; text-shadow: 0 4px 16px rgba(0,0,0,0.6); }}
      #derbi-card {{ left: 56px; top: 520px; width: 968px; height: 545px; }}
      #derbi-lab {{ left: 56px; top: 1100px; }}
      #tifo {{ position: absolute; inset: 0; z-index: 25; clip-path: inset(100% 0 0 0); }}
      #tifo video {{ width: 1080px; height: 1920px; object-fit: cover; }}
      #tifo-lab {{ left: 56px; top: 1290px; z-index: 32; }}

      /* resumo final da sexta */
      #recap {{ left: 56px; top: 300px; width: 968px; z-index: 30; }}
      #recap .r-h {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }}
      #recap .r-h b {{ font-size: 84px; line-height: 86px; font-weight: 700; }}
      #recap .r-h2 {{ margin-top: 22px; opacity: 0; }}
      #recap .r-h b em {{ font-style: normal; color: var(--goat); }}
      .rrow {{ display: flex; align-items: center; height: 150px; margin-bottom: 16px; border-radius: 30px; background: var(--glass); border: 2px solid rgba(255,211,24,0.38);
              box-shadow: 0 24px 60px rgba(0,0,0,0.45); overflow: hidden; opacity: 0; }}
      .rrow .r-t {{ width: 260px; height: 100%; background: var(--goat); color: var(--night); font-size: 80px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex: none; }}
      .rrow .r-t.r-sab {{ font-size: 58px; line-height: 58px; flex-direction: column; letter-spacing: 1px; }}
      .rrow .r-t.r-sab small {{ font-size: 28px; line-height: 32px; letter-spacing: 3px; }}
      .rrow .r-j {{ padding-left: 34px; font-size: 62px; line-height: 66px; font-weight: 700; white-space: nowrap; }}
      .rrow .r-j em {{ font-style: normal; color: var(--goat); font-weight: 600; font-size: 52px; padding: 0 10px; }}
      .rrow .r-j small {{ display: block; font-size: 30px; line-height: 38px; color: rgba(255,255,255,0.75); letter-spacing: 3px; font-weight: 600; }}
      #recap .r-f {{ margin-top: 10px; text-align: center; font-size: 44px; font-weight: 700; letter-spacing: 4px; color: var(--goat); opacity: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="stage">
        <div id="cam">
          <video id="presenter" class="clip" src="assets/presenter.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
        </div>
        <div id="vignette"></div>
        <div id="dim"></div>
{"".join(ganchos)}
        <div id="cam-cut">
{cuts}
        </div>
      </div>

      <div id="head"><div class="h-a">SAUDI PRO LEAGUE</div><div class="h-b"><b>AGENDA GOAT</b><span>15ª RODADA</span></div></div>

      <div id="loc1" class="card loc">
        <svg viewBox="0 0 24 24"><path fill="#ffd318" d="M12 2C8.1 2 5 5.1 5 9c0 5.2 7 13 7 13s7-7.8 7-13c0-3.9-3.1-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>
        <div><b>AL-AWWAL PARK</b><div class="l-sub"><span id="loc1-a">RIAD · ARÁBIA SAUDITA</span><span id="loc1-b" style="opacity:0">HOJE, CASA DO DIRIYAH</span></div></div>
      </div>
      <div id="loc2" class="card loc">
        <svg viewBox="0 0 24 24"><path fill="#ffd318" d="M12 2C8.1 2 5 5.1 5 9c0 5.2 7 13 7 13s7-7.8 7-13c0-3.9-3.1-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>
        <div><b>AL-AWWAL PARK</b><div class="l-sub"><span>ABRE E FECHA A 15ª RODADA</span></div></div>
      </div>

      <div id="bruno" class="card pcard">
        <div class="p-img"><img src="assets/img/bruno-lage.jpg" alt="" style="transform:scale(1.7);transform-origin:58% 42%" /></div>
        <div class="p-info"><b>BRUNO LAGE</b><span>TÉCNICO DO DIRIYAH</span><div id="bruno-st" class="stamp">PRESSIONADO</div></div>
      </div>
      <div id="neom" class="card pcard">
        <div class="p-img"><img src="assets/img/neom.jpg" alt="" /></div>
        <div class="p-info"><span>SÁBADO · 12/12</span><b>NEOM</b><b><em style="font-style:normal;color:#ffd318;font-size:56px">x</em> AL TAAWOUN</b></div>
      </div>
{"".join(parts)}

      <!-- Aramco Stadium -->
      <div id="aramco" class="card bcard">
        <video id="ar-a" class="clip" src="assets/broll/aramco-a.mp4" data-start="28.85" data-duration="4.15" data-track-index="20" muted playsinline></video>
        <video id="ar-c" class="clip" src="assets/broll/aramco-c.mp4" data-start="33.0" data-duration="3.5" data-track-index="21" muted playsinline></video>
        <video id="ar-q" class="clip" src="assets/broll/qadsiah.mp4" data-start="36.5" data-duration="1.25" data-media-start="0.5" data-track-index="22" muted playsinline style="object-fit:cover"></video>
      </div>
      <div id="aramco-lab" class="blabel"><b id="ar-l1">ARAMCO STADIUM</b><span id="ar-s1">INAUGURAÇÃO NA SEXTA · AL QADSIAH x AL FATEH</span></div>
      <div id="aramco-lab2" class="blabel"><b>COPA DO MUNDO 2034</b><span id="ar-s2">1º ESTÁDIO PRONTO · 8 ANOS ANTES DA COPA</span></div>

      <!-- Dérbi do Mar -->
      <div id="derbi-card" class="card bcard"><img src="assets/img/derbi.jpg" alt="" /></div>
      <div id="derbi-lab" class="blabel"><b>DÉRBI DO MAR</b><span>AL ITTIHAD x AL AHLI · SEXTA, 14:30</span></div>
      <div id="tifo"><video id="tifo-v" class="clip" src="assets/broll/tifo.mp4" data-start="63.45" data-duration="5.3" data-media-start="0.5" data-track-index="23" muted playsinline></video></div>
      <div id="tifo-lab" class="blabel"><b>AL ITTIHAD</b><span>EM LUA DE MEL COM A TORCIDA</span></div>

      <!-- resumo da sexta -->
      <div id="recap" class="card">
        <div class="r-h"><b>SUPER <em>SEXTA</em></b><span class="pill">11/12</span></div>
        <div class="rrow"><div class="r-t">08:40</div><div class="r-j"><small>ARAMCO STADIUM</small>AL QADSIAH<em>x</em>AL FATEH</div></div>
        <div class="rrow"><div class="r-t">11:50</div><div class="r-j"><small>VALE A LIDERANÇA</small>AL KHOLOOD<em>x</em>AL HILAL</div></div>
        <div class="rrow"><div class="r-t">14:30</div><div class="r-j"><small>DÉRBI DO MAR</small>AL ITTIHAD<em>x</em>AL AHLI</div></div>
        <div class="r-h r-h2"><b>E NO <em>SÁBADO</em></b><span class="pill">12/12</span></div>
        <div class="rrow"><div class="r-t r-sab">SÁB<small>12/12</small></div><div class="r-j"><small>NA 15ª RODADA</small>NEOM<em>x</em>AL TAAWOUN</div></div>
        <div class="rrow"><div class="r-t r-sab">SÁB<small>12/12</small></div><div class="r-j"><small>DÉRBI DE RIAD</small>AL NASSR<em>x</em>AL SHABAB</div></div>
        <div class="r-f">AO VIVO NO CANAL GOAT · HORÁRIO DE BRASÍLIA</div>
      </div>

      <div id="flash"></div>
      <div id="logo-wrap"><img src="assets/img/mosca-goat.png" alt="" /></div>

      <audio id="trilha" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-track-index="39" data-volume="0.13"></audio>
{chr(10).join(sfx)}
    </div>
    <script>
{script()}
    </script>
  </body>
</html>
"""


def script():
    L = []
    a = L.append
    a('window.__timelines = window.__timelines || {};')
    a('const tl = gsap.timeline({ paused: true });')
    a(f'const DUR = {DUR};')
    a(f'const RT = {json.dumps(RT)};')
    # zoom alternado nos cortes (suave, ~0,5 s), apresentador e recorte juntos
    a(f'const CUTS = {json.dumps(cortes)};')
    a('tl.set(["#cam", "#cam-cut"], { scale: 1.0 }, 0);')
    a('CUTS.forEach((c, i) => { tl.to(["#cam", "#cam-cut"], { scale: i % 2 ? 1.0 : 1.1, duration: 0.5, ease: "power2.out" }, c); });')
    # abertura: cabeçalho bate em 0,15 s
    a('tl.fromTo("#head", { opacity: 0, x: -60, scale: 1.15 }, { opacity: 1, x: 0, scale: 1, duration: 0.4, ease: "expo.out" }, 0.12);')
    a('tl.fromTo("#flash", { opacity: 0.5 }, { opacity: 0, duration: 0.2, ease: "power2.out", immediateRender: false }, 0.12);')
    a('tl.fromTo("#stage", { x: 0 }, { keyframes: { x: [0, -14, 10, -5, 2, 0] }, duration: 0.3, ease: "none", immediateRender: false }, 0.14);')

    # entrada/saída genérica dos cards (flutuam enquanto estão na tela)
    a('''function card(sel, t0, t1) {
  tl.fromTo(sel, { opacity: 0, y: 70, scale: 0.9, rotationX: 18, transformPerspective: 1200 },
    { opacity: 1, y: 0, scale: 1, rotationX: 0, duration: 0.55, ease: "back.out(1.6)" }, t0);
  tl.to(sel, { y: -10, rotation: 0.6, duration: (t1 - t0 - 0.8) / 2, ease: "sine.inOut", yoyo: true, repeat: 1 }, t0 + 0.55);
  tl.to(sel, { opacity: 0, y: -50, scale: 0.94, duration: 0.3, ease: "power2.in" }, t1 - 0.3);
}''')
    for cid, t0, t1 in CARDS:
        a(f'card("#{cid}", {t0}, {t1});')
    a('tl.to("#loc1-a", { opacity: 0, y: -30, duration: 0.25 }, 4.0); tl.fromTo("#loc1-b", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }, 4.05);')
    a('tl.fromTo("#bruno-st", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)" }, 12.6);')
    a('tl.fromTo("#j2 .g-tag", { scale: 1 }, { keyframes: { scale: [1, 1.18, 1] }, duration: 0.4 }, 43.5);')
    a('tl.fromTo("#j4 .g-tag", { scale: 1 }, { keyframes: { scale: [1, 1.18, 1] }, duration: 0.4 }, 102.55);')
    a('tl.set("#j4 .g-tag .t1", { display: "none" }, 102.55); tl.set("#j4 .g-tag .t2", { display: "inline" }, 102.55);')
    # ganchos: palavra bate quando é dita + clarão + tremor + som
    for i, (w0, w1, t, *_r) in enumerate(GANCHOS):
        fim = min(w1, DUR) - 0.12
        a(f'tl.fromTo("#hk{i}", {{ opacity: 0, scale: 1.7, filter: "blur(18px)" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.28, ease: "expo.out" }}, {t - 0.04});')
        a(f'tl.to("#hk{i}", {{ scale: 1.06, duration: {fim - t - 0.3:.2f}, ease: "none" }}, {t + 0.25});')
        if w1 < DUR:
            a(f'tl.to("#hk{i}", {{ opacity: 0, scale: 0.9, duration: 0.15, ease: "power2.in" }}, {fim - 0.05});')
        a(f'tl.fromTo("#flash", {{ opacity: 0.45 }}, {{ opacity: 0, duration: 0.18, ease: "power2.out", immediateRender: false }}, {t});')
        a(f'tl.fromTo("#stage", {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, -18, 13, -7, 3, 0], rotation: [0, -0.5, 0.4, -0.2, 0, 0] }}, duration: 0.32, ease: "none", immediateRender: false }}, {t + 0.02});')
        a(f'tl.fromTo("#head", {{ opacity: 1 }}, {{ opacity: 0, duration: 0.15 }}, {t - 0.1}); ')
        if w1 < DUR:
            a(f'tl.to("#head", {{ opacity: 1, duration: 0.25 }}, {w1});')

    # modo b-roll: apresentador desfocado e escurecido
    def foco(t0, t1):
        a(f'tl.to("#cam", {{ filter: "blur(16px) brightness(0.6)", duration: 0.35, ease: "power2.out" }}, {t0});')
        a(f'tl.to("#dim", {{ opacity: 0.35, duration: 0.35 }}, {t0});')
        a(f'tl.to("#cam", {{ filter: "blur(0px) brightness(1)", duration: 0.35, ease: "power2.inOut" }}, {t1 - 0.3});')
        a(f'tl.to("#dim", {{ opacity: 0, duration: 0.35 }}, {t1 - 0.3});')
        a(f'tl.to("#head", {{ opacity: 0, duration: 0.25 }}, {t0}); tl.to("#head", {{ opacity: 1, duration: 0.3 }}, {t1 - 0.2});')
    a('tl.set("#cam", { filter: "blur(0px) brightness(1)" }, 0);')
    foco(28.85, 37.75)
    a('card("#aramco", 28.85, 37.75);')
    a('tl.fromTo("#aramco-lab", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)" }, 29.15); tl.to("#aramco-lab", { opacity: 0, x: 40, duration: 0.2 }, 32.95);')
    a('tl.fromTo("#aramco-lab2", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)" }, 33.3); tl.to("#aramco-lab2", { opacity: 0, y: -30, duration: 0.25 }, 37.45);')
    a('tl.fromTo("#aramco", { scale: 1.0 }, { keyframes: { scale: [1, 1.04, 1] }, duration: 0.35, immediateRender: false }, 33.0);')
    foco(59.6, 63.6)
    a('card("#derbi-card", 59.6, 63.6);')
    a('tl.fromTo("#derbi-card img", { scale: 1.0 }, { scale: 1.12, duration: 4.0, ease: "none" }, 59.6);')
    a('tl.fromTo("#derbi-lab", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)" }, 59.9); tl.to("#derbi-lab", { opacity: 0, duration: 0.2 }, 63.35);')
    # torcida em tela cheia: cortina de baixo para cima, sai para cima (sem fade)
    a('tl.fromTo("#tifo", { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.45, ease: "power3.inOut" }, 63.45);')
    a('tl.fromTo("#tifo video", { scale: 1.12 }, { scale: 1.0, duration: 5.3, ease: "none" }, 63.45);')
    a('tl.to("#tifo", { clipPath: "inset(0% 0% 100% 0%)", duration: 0.45, ease: "power3.inOut" }, 68.3);')
    a('tl.fromTo("#tifo-lab", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.4, ease: "back.out(2)" }, 63.9); tl.to("#tifo-lab", { opacity: 0, duration: 0.2 }, 68.2);')
    a('tl.to("#head", { opacity: 0, duration: 0.2 }, 63.45); tl.to("#head", { opacity: 1, duration: 0.3 }, 68.75);')
    # resumo
    foco(104.2, 110.75)
    a('tl.fromTo("#recap", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.6)" }, 104.2);')
    a('gsap.utils.toArray("#recap .rrow").forEach((r, k) => { tl.fromTo(r, { opacity: 0, x: k % 2 ? 120 : -120, rotationY: k % 2 ? -25 : 25, transformPerspective: 1200 }, { opacity: 1, x: 0, rotationY: 0, duration: 0.5, ease: "back.out(1.5)" }, RT[k]); });')
    a('tl.fromTo("#recap .r-h2", { opacity: 0, y: 30, scale: 1.1 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2)" }, 105.85);')
    a('tl.fromTo("#recap .r-f", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 106.95);')
    a('tl.to("#recap", { y: -10, duration: 1.7, ease: "sine.inOut", yoyo: true, repeat: 1 }, 106.0);')
    a('tl.to("#recap", { opacity: 0, y: -60, scale: 0.95, duration: 0.3, ease: "power2.in" }, 110.45);')
    a('tl.set({}, {}, DUR);')
    a('window.__timelines["main"] = tl;')
    return "\n".join(L)


open("index.html", "w").write(html())
print("index.html gerado")
