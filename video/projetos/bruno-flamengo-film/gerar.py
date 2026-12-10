"""Gera index.html do vídeo "Bruno Pet - Flamengo" (técnico 2027).
Tempos já no vídeo editado (assets/presenter.mp4, sem pausas). Uso: python3 gerar.py"""
import json, os

DUR = 115.64
SEAMS = [4.419, 6.542, 8.434, 14.886, 19.648, 20.869, 24.997, 26.123, 28.251, 30.412, 33.862, 37.759, 38.498, 39.15,
         40.527, 47.597, 48.335, 50.848, 53.642, 56.728, 62.78, 63.302, 67.394, 68.559, 75.584, 78.433, 81.015, 82.308,
         82.9, 86.014, 89.885, 97.889, 100.236, 101.544, 102.409, 106.088, 112.947]
# Ganchos: (início do recorte, fim, deslocamento no gancho-NN.webm, [(palavra, instante), ...])
HOOKS = [
    (0.0, 3.1, 0.0, [("QUEM", 0.0), ("TÉCNICO", 0.84), ("2027?", 1.98)]),
    (34.25, 36.6, 0.0, [("PADRÃO", 34.40)]),
    (78.6, 79.5, 0.95, [("“BARATOS”", 78.70)]),
    (83.15, 84.55, 0.0, [("GESTÃO", 83.30)]),
    (109.8, 110.9, 0.05, [("CAMINHOS", 109.86), ("OPOSTOS", 110.24)]),
]
HOOK_SCALE = 0.80  # recorte encolhido pela base: a palavra cabe acima da cabeça (topo medido 180 px)


def img(nome):
    return f"assets/img/{nome}.jpg" if os.path.exists(f"assets/img/{nome}.jpg") else None


def avatar(nome, iniciais, cls="ph"):
    p = img(nome)
    if p:
        return f'<div class="{cls}" style="background-image:url({p})"></div>'
    return f'<div class="{cls} ini"><span>{iniciais}</span></div>'


html, js, sfx = [], [], []
n = [0]


def S(nome, t, vol=0.5, dur=None):
    """efeito sonoro já preparado em assets/sfx-limpo (nunca cortado: usa a duração do arquivo)"""
    import wave
    w = wave.open(f"assets/sfx-limpo/{nome}.wav")
    d = round(w.getnframes() / w.getframerate(), 3)
    n[0] += 1
    sfx.append(f'<audio id="s{n[0]}" class="clip" src="assets/sfx-limpo/{nome}.wav" data-start="{t:.3f}" data-duration="{d}" '
               f'data-track-index="{20 + n[0] % 4}" data-volume="{vol}"></audio>')


def card_in(sel, t, dy=60, som="swipe", vol=0.45):
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, y:{dy}, scale:.9, rotation:-2}}, {{autoAlpha:1, y:0, scale:1, rotation:0, duration:.45, ease:"back.out(1.6)"}}, {t:.3f});')
    if som:
        S(som, max(0, t - 0.05), vol)


def card_out(sel, t, som=None):
    js.append(f'tl.to("{sel}", {{autoAlpha:0, y:-30, scale:.94, duration:.22, ease:"power2.in"}}, {t - 0.22:.3f});')
    if som:
        S(som, t - 0.25, 0.3)


def floaty(sel, a, b, amp=8, rot=0.8, per=1.6):
    """flutuação leve (cards flutuantes da referência): valores absolutos, sem sobrepor entrada/saída"""
    reps = int((b - a - .9) / per)
    if reps < 1:
        return
    js.append(f'tl.fromTo("{sel}", {{y:0, rotation:0}}, {{y:{amp}, rotation:{rot}, duration:{per/2:.2f}, ease:"sine.inOut", yoyo:true, repeat:{reps*2-1}, immediateRender:false}}, {a + .5:.3f});')


def pop(sel, t, som="click", vol=0.4):
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, scale:.6, y:20}}, {{autoAlpha:1, scale:1, y:0, duration:.32, ease:"back.out(2.2)"}}, {t:.3f});')
    if som:
        S(som, max(0, t - 0.02), vol)


def stamp(sel, t, som="carimbo", vol=0.35):
    js.append(f'tl.fromTo("{sel}", {{autoAlpha:0, scale:2.4, rotation:-14}}, {{autoAlpha:1, scale:1, rotation:-8, duration:.22, ease:"expo.out"}}, {t:.3f});')
    if som:
        S(som, max(0, t - 0.02), vol)


def tela_cheia(id_, foto, a, b, conteudo, foco="50% 50%", filtro=""):
    """foto em tela cheia com cortina amarela (borda definida) na entrada e na saída"""
    bg = f'background-image:url({img(foto)});background-position:{foco};filter:{filtro or "none"}' if img(foto) else 'background:#1a0a0a'
    html.append(f'''<div id="{id_}" class="fs"><div class="fs-img" style="{bg}"></div><div class="fs-dim"></div>{conteudo}</div>
<div id="{id_}-bar" class="wipe"></div>''')
    js.append(f'tl.set("#{id_}", {{autoAlpha:1, clipPath:"inset(0 100% 0 0)"}}, {a:.3f});')
    js.append(f'tl.fromTo("#{id_}-bar", {{autoAlpha:1, x:-60}}, {{x:1080, duration:.38, ease:"power3.inOut"}}, {a:.3f});')
    js.append(f'tl.to("#{id_}", {{clipPath:"inset(0 0% 0 0)", duration:.38, ease:"power3.inOut"}}, {a:.3f});')
    js.append(f'tl.set("#{id_}-bar", {{autoAlpha:0}}, {a + .4:.3f});')
    js.append(f'tl.fromTo("#{id_} .fs-img", {{scale:1.04}}, {{scale:1.16, duration:{b - a:.2f}, ease:"none"}}, {a:.3f});')
    js.append(f'tl.set("#{id_}-bar", {{autoAlpha:1, x:-60}}, {b - .38:.3f});')
    js.append(f'tl.to("#{id_}-bar", {{x:1080, duration:.38, ease:"power3.inOut"}}, {b - .38:.3f});')
    js.append(f'tl.to("#{id_}", {{clipPath:"inset(0 0 0 100%)", duration:.38, ease:"power3.inOut"}}, {b - .38:.3f});')
    js.append(f'tl.set(["#{id_}", "#{id_}-bar"], {{autoAlpha:0}}, {b:.3f});')
    S("whoosh", a - .1, 0.5)
    S("whoosh", b - .45, 0.4)


# ---------------- cenas ----------------
# 1) A pergunta do momento: temporada 2026 acabou, 2027 começa (tela cheia do Maracanã)
tela_cheia("fs1", "torcida", 3.1, 8.5, '''
<div class="fs-title" id="t1">A PERGUNTA<br><b>DO MOMENTO</b></div>
<div class="temp" id="tp26"><small>TEMPORADA</small><span>2026</span><em>ENCERRADA</em></div>
<div class="seta" id="seta1"></div>
<div class="temp novo" id="tp27"><small>TEMPORADA</small><span>2027</span><em>NOVO TÉCNICO?</em></div>''', foco="40% 60%", filtro="blur(3px) saturate(1.15)")
pop("#t1", 3.3, "ui", .35)
pop("#tp26", 4.2, "click")
stamp("#tp26 em", 4.6, "carimbo", .3)
js.append('tl.fromTo("#seta1", {autoAlpha:0, scaleX:0}, {autoAlpha:1, scaleX:1, duration:.35, ease:"power3.out"}, 5.5);')
S("swipe", 5.45, .35)
pop("#tp27", 5.9, "click")
js.append('tl.to("#tp27", {scale:1.06, duration:.5, ease:"sine.inOut", yoyo:true, repeat:3}, 6.4);')

# 2) Apresentação
html.append('''<div id="nome" class="card wide"><div class="nm-l"><div class="nm">BRUNO PET</div><div class="nm-s">COMENTARISTA · CANAL GOAT</div></div>
<div id="siga" class="siga"><i>+</i> SEGUE AÍ</div></div>''')
card_in("#nome", 8.6)
floaty("#nome", 8.6, 14.0)
pop("#siga", 13.9, "ui", .4)
js.append('tl.to("#siga", {scale:.9, duration:.08, yoyo:true, repeat:1}, 14.6);')
js.append('tl.set("#siga", {backgroundColor:"#ffffff"}, 14.68);')
S("click", 14.58, .45)
card_out("#nome", 14.95)

# 3) Saída do Leonardo Jardim
html.append(f'''<div id="jardim" class="card wide">{avatar("jardim", "LJ")}<div class="nm-l"><div class="lab">TÉCNICO QUE SAIU</div><div class="nm">LEONARDO JARDIM</div></div>
<div class="selo vermelho" id="saiu">SAIU</div></div>''')
card_in("#jardim", 15.02)
stamp("#saiu", 15.5)
card_out("#jardim", 17.1)

# 4) Nomes na mídia (tela cheia da torcida)
tela_cheia("fs2", "torcida", 17.15, 20.55, '''
<div class="fs-title" id="t2">NOMES<br><b>NA MÍDIA</b></div>
<div class="chip" id="ch1" style="left:110px;top:760px">NOVO TÉCNICO?</div>
<div class="chip" id="ch2" style="left:470px;top:880px">SONDAGEM</div>
<div class="chip" id="ch3" style="left:200px;top:1240px">NEGOCIAÇÃO</div>''', foco="45% 50%")
pop("#t2", 17.3, "ui", .35)
for i, t in enumerate([17.76, 18.28, 18.78]):
    pop(f"#ch{i + 1}", t, "click", .35)
    floaty(f"#ch{i + 1}", t, 20.3, amp=10, rot=(-1) ** i)

# 5) Os nomes ventilados: cards flutuantes 2x2
NOMES = [("cj", "jardine", "AJ", "ANDRÉ", "JARDINE", "BRASILEIRO", 21.92),
         ("cc", "ceni", "RC", "ROGÉRIO", "CENI", "BRASILEIRO", 27.50),
         ("cg", "guanaes", "RG", "RAFAEL", "GUANAES", "BRASILEIRO", 29.34),
         ("cr", "castro", "RC", "RUI", "CASTRO", "PORTUGUÊS", 30.86)]
for i, (id_, f, ini, n1, n2, lab, t) in enumerate(NOMES):
    x, y = (40 if i % 2 == 0 else 556), (1135 if i < 2 else 1395)
    flag = '<b class="pt"></b>' if lab == "PORTUGUÊS" else ""
    html.append(f'''<div id="{id_}" class="card mini" style="left:{x}px;top:{y}px">{avatar(f, ini, "ph sm")}<div class="nm-l"><div class="lab">{flag}{lab}</div><div class="nm2">{n1}<br><b>{n2}</b></div></div></div>''')
    card_in(f"#{id_}", t, som="shutter" if i else "swipe", vol=.45)
    floaty(f"#{id_}", t, 34.0, amp=7 + i, rot=(-1) ** i * .7, per=1.4 + i * .15)
html.append('<div class="selo amarelo" id="perto" style="left:96px;top:1100px">O MAIS PERTO</div>')
stamp("#perto", 23.26, "carimbo", .3)
html.append('<div id="gelo" class="gelo" style="left:40px;top:1135px"><span>ESFRIOU</span></div>')
js.append('tl.fromTo("#gelo", {autoAlpha:0}, {autoAlpha:1, duration:.5, ease:"power2.out"}, 25.3);')
js.append('tl.to("#perto", {autoAlpha:0, duration:.2}, 25.3);')
S("gelo", 25.2, .35)
js.append('tl.to(["#gelo"], {autoAlpha:0, duration:.25}, 27.2);')
for id_ in ["cj", "cc", "cg", "cr"]:
    card_out(f"#{id_}", 34.2)

# 6) O padrão: custo baixo e aposta
html.append('''<div id="padrao" class="card lista"><div class="lab big">O PADRÃO DA BUSCA</div>
<div class="item" id="p1"><i class="ic">$</i><span>CUSTO MAIS <b>BAIXO</b></span></div>
<div class="item" id="p2"><i class="ic">?</i><span>AR DE <b>APOSTA</b></span></div></div>''')
card_in("#padrao", 36.7)
pop("#p1", 38.1)
pop("#p2", 41.7)
floaty("#padrao", 36.7, 42.8)
card_out("#padrao", 43.05)

# 7) Segundo ponto: forma de jogar
html.append('''<div id="ponto2" class="card lista"><div class="lab big">2º PONTO</div><div class="nm grande">FORMA DE JOGAR</div>
<div class="chip-in" id="p2b">CADA UM JOGA DE UM JEITO</div></div>''')
card_in("#ponto2", 43.15)
pop("#p2b", 46.74)
floaty("#ponto2", 43.15, 47.8)
card_out("#ponto2", 48.0)


def perfil(id_, foto, ini, nome, tags, a, b):
    tg = "".join(f'<div class="tag{" hi" if hi else ""}{" riscado" if rs else ""}" id="{id_}-t{i}">{tx}</div>' for i, (tx, t, hi, rs) in enumerate(tags))
    html.append(f'''<div id="{id_}" class="card perfil"><div class="ph-row">{avatar(foto, ini, "ph")}<div class="nm-l"><div class="lab">PERFIL</div><div class="nm">{nome}</div></div></div><div class="tags">{tg}</div></div>''')
    card_in(f"#{id_}", a)
    for i, (tx, t, hi, rs) in enumerate(tags):
        pop(f"#{id_}-t{i}", t)
    floaty(f"#{id_}", a, b - .3, amp=6)
    card_out(f"#{id_}", b)


# 8) Perfis
perfil("pj", "jardine", "AJ", "ANDRÉ JARDINE", [("PRAGMÁTICO", 51.0, False, False), ("VEIA OFENSIVA", 52.76, False, False),
                                                ("ÓTIMA SAÍDA DE BOLA", 55.24, False, False), ("DEFENDER MELHOR &gt; ATACAR MELHOR", 61.9, True, False)], 48.45, 64.35)
perfil("pc", "ceni", "RC", "ROGÉRIO CENI", [("OUTRO CAMINHO", 66.0, False, False), ("JOGO COM A BOLA", 70.4, True, False),
                                            ("JOGO SEM A BOLA", 71.98, False, True)], 64.45, 72.75)

# 9) Aspecto pouco considerado
html.append('''<div id="alerta" class="card lista"><div class="alerta-ic">!</div><div class="nm grande">POUCO<br>CONSIDERADO</div></div>''')
card_in("#alerta", 72.85, som="ui")
js.append('tl.fromTo("#alerta .alerta-ic", {scale:1}, {scale:1.15, duration:.35, yoyo:true, repeat:5, ease:"sine.inOut"}, 73.4);')
floaty("#alerta", 72.85, 78.3)
card_out("#alerta", 78.55)

# 10) Tática + gestão de grupo
html.append('''<div id="tat" class="card lista"><div class="lab big">TÉCNICO DE FUTEBOL</div>
<div class="item" id="ta1"><i class="ic ok">✓</i><span>TÁTICA</span></div></div>''')
card_in("#tat", 79.55)
pop("#ta1", 81.2)
card_out("#tat", 83.15)
html.append('''<div id="ges" class="card lista"><div class="lab big">TÉCNICO DE FUTEBOL</div>
<div class="item"><i class="ic ok">✓</i><span>TÁTICA</span></div>
<div class="item hi" id="ge1"><i class="ic ok">✓</i><span>GESTÃO DE GRUPO</span></div>
<div class="selo amarelo" id="fund" style="right:30px;top:-40px">FUNDAMENTAL</div></div>''')
card_in("#ges", 84.6, som=None)
pop("#ge1", 84.7, "ui")
stamp("#fund", 85.52)
floaty("#ges", 84.6, 87.6)
card_out("#ges", 87.95)

# 11) Elenco estrelado (tela cheia)
tela_cheia("fs3", "titulo", 87.95, 93.55, '''
<div class="fs-title" id="t3">O ELENCO<br><b>DO FLAMENGO</b></div>
<div class="selo grande" id="e1" style="top:560px">ESTRELADO</div>
<div class="selo grande" id="e2" style="top:760px">VENCEDOR</div>
<div class="selo grande" id="e3" style="top:1220px">VEM DE TÍTULO</div>''', foco="46% 50%")
pop("#t3", 88.2, "ui", .35)
stamp("#e1", 89.52, "impacto", .3)
stamp("#e2", 90.6, "impacto", .3)
stamp("#e3", 92.76, "impacto", .3)

# 12) O que o técnico precisa ter
html.append('''<div id="precisa" class="card lista"><div class="lab big">O TÉCNICO PRECISA TER</div>
<div class="item" id="pr1"><i class="ic">1</i><span>JOGO DE <b>CINTURA</b></span></div>
<div class="item" id="pr2"><i class="ic">2</i><span>PESO E <b>TAMANHO</b></span></div>
<div class="chip-in" id="pr3">PARA LIDAR COM JOGADORES DESTE PATAMAR</div></div>''')
card_in("#precisa", 93.7)
pop("#pr1", 96.82)
pop("#pr2", 99.6)
pop("#pr3", 101.3)
floaty("#precisa", 93.7, 103.3)
card_out("#precisa", 103.6)

# 13) Caminhos opostos
html.append('''<div id="opostos" class="card lista op"><div class="lab big">NORMALMENTE…</div>
<div class="op-row"><div class="op-l" id="op1"><span class="arrow">←</span>MAIS<br><b>BARATO</b></div>
<div class="op-r" id="op2">PESO E<br><b>TAMANHO</b><span class="arrow">→</span></div></div></div>''')
card_in("#opostos", 103.75)
pop("#op1", 105.58)
pop("#op2", 106.58)
js.append('tl.to("#op1", {x:-40, duration:.6, ease:"power3.out"}, 108.14);')
js.append('tl.to("#op2", {x:40, duration:.6, ease:"power3.out"}, 108.14);')
S("reverso", 107.6, .35)
card_out("#opostos", 109.8)

# 14) Chamada para comentar
av = "".join(avatar(f, ini, "ph xs") for _, f, ini, *_ in NOMES)
html.append(f'''<div id="cta" class="card lista"><div class="lab big">E PRA VOCÊ?</div><div class="nm grande">QUEM DEVE SER O PRÓXIMO TÉCNICO?</div>
<div class="cta-row"><div class="avs">{av}<div class="ph xs ini"><span>?</span></div></div><div class="coment" id="coment">COMENTA AQUI <span class="down">↓</span></div></div></div>''')
card_in("#cta", 110.95, som="ui")
pop("#coment", 112.0, "click")
js.append('tl.to("#coment .down", {y:12, duration:.3, yoyo:true, repeat:9, ease:"sine.inOut"}, 112.4);')
floaty("#cta", 110.95, 115.4)

# ---------------- ganchos ----------------
hk = []
for k, (a, b, off, ws) in enumerate(HOOKS):
    hk.append(f'<video id="cut-{k:02d}" class="clip cut" src="assets/cut/gancho-{k:02d}.webm" data-start="{a}" data-media-start="{off}" '
              f'data-duration="{round(b - a, 3)}" data-track-index="6" data-layout-allow-occlusion muted playsinline></video>')
    js.append(f'tl.set("#cam", {{filter:"brightness(0.3) blur(14px)"}}, {a:.3f});')
    js.append(f'tl.set("#cam", {{filter:"brightness(1) blur(0px)"}}, {b:.3f});')
    js.append(f'tl.set("#leg-host", {{y:140}}, {a:.3f});')
    js.append(f'tl.set("#leg-host", {{y:0}}, {b:.3f});')
    for j, (w, t) in enumerate(ws):
        fim = ws[j + 1][1] if j + 1 < len(ws) else b
        fs = min(230, int(860 / (len(w) * 0.56)))
        html.append(f'<div id="g{k}-{j}" class="gw" data-layout-allow-overlap><span style="font-size:{fs}px">{w}</span></div>')
        if t <= 0.01:  # quadro 0 é a capa: já legível
            js.append(f'tl.fromTo("#g{k}-{j}", {{autoAlpha:1, scale:1.15}}, {{scale:1, duration:.3, ease:"expo.out"}}, 0);')
        else:
            js.append(f'tl.fromTo("#g{k}-{j}", {{autoAlpha:0, scale:2.2, filter:"blur(18px)"}}, {{autoAlpha:1, scale:1, filter:"blur(0px)", duration:.24, ease:"expo.out"}}, {t:.3f});')
            js.append(f'tl.fromTo("#flash", {{opacity:.4}}, {{opacity:0, duration:.2, ease:"power2.out", immediateRender:false}}, {t + .02:.3f});')
        js.append(f'tl.to("#g{k}-{j}", {{autoAlpha:0, duration:.1}}, {fim - .1:.3f});')
        js.append(f'tl.to(["#cam", "#hook-cut"], {{keyframes:{{x:[0,-16,12,-7,3,0], rotation:[0,-.4,.3,-.15,0,0]}}, duration:.32, ease:"none"}}, {t + .02:.3f});')
        S("impacto", max(0, t - .02), .45)

# ---------------- câmera: zoom alternado nos cortes (emenda suave) ----------------
cam, z = [], 1.0
for t in SEAMS:
    z = 1.1 if z == 1.0 else 1.0
    cam.append(f'tl.to("#cam-z", {{scale:{z}, duration:.5, ease:"power3.out"}}, {t:.3f});')

LEG = f'<div id="legendas" data-composition-id="legendas" data-composition-src="compositions/legendas.html" data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>'
# ---------------- trilha ----------------
music = f'<audio id="trilha" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0" data-track-index="10" data-volume="0.008" data-fade-in="0.5" data-fade-out="1.2"></audio>'

doc = f'''<!doctype html>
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
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0b0b0b; }}
#root {{ position:relative; width:100%; height:100%; overflow:hidden; font-family:"Barlow Condensed", sans-serif; color:#fff; }}
#cam {{ position:absolute; inset:0; }}
#cam-z {{ position:absolute; inset:0; transform-origin:50% 28%; }}
#presenter {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
#hook-cut {{ position:absolute; inset:0; z-index:20; }}
.cut {{ position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }}
.gw {{ position:absolute; left:0; top:300px; width:1080px; height:240px; display:flex; align-items:flex-end; justify-content:center; z-index:12; opacity:0; visibility:hidden; }}
.gw span {{ font-family:"Barlow Semi Condensed", sans-serif; font-weight:800; line-height:1; color:#ffd318; text-transform:uppercase; white-space:nowrap; text-shadow:0 10px 40px rgba(0,0,0,.5); }}
#flash {{ position:absolute; inset:0; background:#fff; opacity:0; z-index:25; pointer-events:none; }}
#mosca {{ position:absolute; top:150px; right:56px; width:150px; z-index:60; }}
#leg-host {{ position:absolute; inset:0; z-index:40; }}
.fs {{ position:absolute; inset:0; z-index:15; overflow:hidden; opacity:0; visibility:hidden; }}
.fs-img {{ position:absolute; inset:0; background-size:cover; }}
.fs-dim {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(11,11,11,.55) 0%, rgba(11,11,11,.35) 45%, rgba(11,11,11,.75) 100%); }}
.wipe {{ position:absolute; top:0; left:-60px; width:60px; height:1920px; background:#ffd318; z-index:16; opacity:0; visibility:hidden; }}
.fs-title {{ position:absolute; left:70px; top:340px; font-weight:700; font-size:92px; line-height:.95; color:#fff; opacity:0; visibility:hidden; text-shadow:0 6px 30px rgba(0,0,0,.6); }}
.fs-title b {{ color:#ffd318; font-weight:700; }}
.card {{ position:absolute; background:#121212; border:2px solid rgba(255,255,255,.09); border-radius:32px; box-shadow:0 24px 60px rgba(0,0,0,.55); z-index:30; opacity:0; visibility:hidden; }}
.card.wide {{ left:60px; top:1160px; width:960px; height:220px; display:flex; align-items:center; gap:34px; padding:0 40px; }}
.card.mini {{ width:484px; height:230px; display:flex; align-items:center; gap:22px; padding:0 24px; }}
.card.lista {{ left:70px; top:1140px; width:940px; padding:40px 48px; }}
.card.perfil {{ left:70px; top:1130px; width:940px; padding:34px 40px 40px; }}
.ph {{ width:150px; height:150px; flex:none; border-radius:24px; background-size:cover; background-position:50% 25%; border:3px solid #ffd318; }}
.ph.sm {{ width:140px; height:140px; }}
.ph.xs {{ width:96px; height:96px; border-radius:50%; border-width:3px; margin-right:-18px; }}
.ph.ini {{ background:#1f1f1f; display:flex; align-items:center; justify-content:center; }}
.ph.ini span {{ font-weight:700; font-size:60px; color:#ffd318; }}
.ph.xs.ini span {{ font-size:44px; }}
.lab {{ font-weight:600; font-size:32px; letter-spacing:.08em; color:#ffd318; }}
.lab.big {{ font-size:40px; margin-bottom:18px; }}
.nm {{ font-weight:700; font-size:78px; line-height:1; text-transform:uppercase; }}
.nm.grande {{ font-size:88px; line-height:.98; }}
.nm-s {{ font-weight:600; font-size:38px; color:#ffd318; letter-spacing:.06em; margin-top:8px; }}
.nm2 {{ font-weight:600; font-size:46px; line-height:1; }}
.nm2 b {{ font-weight:700; font-size:60px; color:#fff; }}
.pt {{ display:inline-block; width:40px; height:26px; margin-right:10px; vertical-align:-3px; border-radius:4px; background:linear-gradient(90deg, #046a38 0 40%, #da291c 40% 100%); }}
.siga {{ margin-left:auto; background:#ffd318; color:#0b0b0b; font-weight:700; font-size:44px; padding:14px 28px; border-radius:999px; white-space:nowrap; opacity:0; visibility:hidden; }}
.siga i {{ font-style:normal; margin-right:6px; }}
.selo {{ position:absolute; font-family:"Barlow Semi Condensed", sans-serif; font-weight:800; font-size:54px; padding:6px 24px; border:6px solid; border-radius:12px; text-transform:uppercase; opacity:0; visibility:hidden; z-index:35; white-space:nowrap; }}
.selo.vermelho {{ right:40px; top:-36px; color:#ff2b3a; border-color:#ff2b3a; background:rgba(11,11,11,.9); }}
.selo.amarelo {{ color:#0b0b0b; background:#ffd318; border-color:#ffd318; font-size:44px; }}
.selo.grande {{ left:0; right:0; margin:auto; width:max-content; font-size:110px; color:#ffd318; border-color:#ffd318; background:rgba(11,11,11,.75); }}
.gelo {{ position:absolute; width:484px; height:230px; border-radius:32px; z-index:34; background:linear-gradient(135deg, rgba(170,225,255,.88), rgba(100,165,230,.82)); border:3px solid rgba(210,240,255,.9); display:flex; align-items:center; justify-content:center; opacity:0; visibility:hidden; }}
.gelo span {{ font-family:"Barlow Semi Condensed", sans-serif; font-weight:800; font-size:70px; color:#fff; text-shadow:0 4px 18px rgba(0,60,120,.7); transform:rotate(-6deg); }}
.chip {{ position:absolute; background:rgba(16,16,16,.93); border:2px solid #ffd318; border-radius:999px; padding:16px 34px; font-weight:700; font-size:52px; color:#fff; z-index:17; opacity:0; visibility:hidden; box-shadow:0 18px 40px rgba(0,0,0,.5); }}
.temp {{ position:absolute; left:110px; top:640px; width:360px; height:300px; border-radius:32px; background:rgba(16,16,16,.93); border:2px solid rgba(255,255,255,.12); display:flex; flex-direction:column; align-items:center; justify-content:center; opacity:0; visibility:hidden; }}
.temp.novo {{ left:610px; border:3px solid #ffd318; }}
.temp small {{ font-size:30px; font-weight:600; letter-spacing:.1em; color:#bbb; }}
.temp span {{ font-family:"Barlow Semi Condensed", sans-serif; font-weight:800; font-size:130px; line-height:1; }}
.temp.novo span {{ color:#ffd318; }}
.temp em {{ font-style:normal; font-weight:700; font-size:36px; margin-top:6px; color:#fff; }}
#tp26 em {{ color:#ff2b3a; border:4px solid #ff2b3a; padding:0 12px; border-radius:8px; }}
.seta {{ position:absolute; left:486px; top:770px; width:108px; height:40px; background:#ffd318; clip-path:polygon(0 30%, 65% 30%, 65% 0, 100% 50%, 65% 100%, 65% 70%, 0 70%); transform-origin:0 50%; opacity:0; visibility:hidden; }}
.item {{ display:flex; align-items:center; gap:26px; font-weight:700; font-size:72px; line-height:1; margin-top:22px; opacity:0; visibility:hidden; }}
#ges .item:not(#ge1) {{ opacity:1; visibility:visible; }}
.item b {{ color:#ffd318; }}
.item.hi span {{ color:#ffd318; }}
.ic {{ font-style:normal; flex:none; width:84px; height:84px; border-radius:50%; background:#ffd318; color:#0b0b0b; display:flex; align-items:center; justify-content:center; font-weight:700; font-size:56px; }}
.chip-in {{ display:inline-block; margin-top:26px; background:#ffd318; color:#0b0b0b; font-weight:700; font-size:44px; padding:10px 24px; border-radius:14px; opacity:0; visibility:hidden; }}
.ph-row {{ display:flex; align-items:center; gap:30px; }}
.tags {{ display:flex; flex-wrap:wrap; gap:16px; margin-top:28px; }}
.tag {{ background:#262626; border-radius:16px; padding:12px 24px; font-weight:700; font-size:50px; opacity:0; visibility:hidden; }}
.tag.hi {{ background:#ffd318; color:#0b0b0b; }}
.tag.riscado {{ color:#888; text-decoration:line-through; text-decoration-thickness:5px; }}
.alerta-ic {{ width:110px; height:96px; background:#ffd318; clip-path:polygon(50% 0, 100% 100%, 0 100%); color:#0b0b0b; font-weight:700; font-size:70px; display:flex; align-items:flex-end; justify-content:center; padding-bottom:2px; margin-bottom:18px; }}
.op-row {{ display:flex; justify-content:space-between; gap:20px; }}
.op-l, .op-r {{ font-weight:700; font-size:62px; line-height:1; opacity:0; visibility:hidden; }}
.op-r {{ text-align:right; }}
.op-l b, .op-r b {{ font-size:86px; color:#ffd318; }}
.arrow {{ display:block; font-size:80px; color:#ffd318; }}
.cta-row {{ display:flex; align-items:center; justify-content:space-between; margin-top:30px; }}
.avs {{ display:flex; }}
.coment {{ background:#ffd318; color:#0b0b0b; font-weight:700; font-size:46px; padding:12px 26px; border-radius:999px; opacity:0; visibility:hidden; }}
.coment .down {{ display:inline-block; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<div id="cam"><div id="cam-z">
<video id="presenter" class="clip" src="assets/presenter.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
</div></div>
{chr(10).join(html)}
<div id="hook-cut">
{chr(10).join(hk)}
</div>
<div id="flash"></div>
<div id="leg-host">{"" if os.environ.get("SEM") else LEG}</div>
<img id="mosca" class="clip" src="assets/img/mosca-goat.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="GOAT" />
{music}
{chr(10).join(sfx)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.set("#hook-cut", {{scale:{HOOK_SCALE}, transformOrigin:"50% 100%"}}, 0);
{chr(10).join(cam)}
{chr(10).join(js)}
window.__timelines["main"] = tl;
</script>
</body>
</html>
'''
open(os.environ.get("SAIDA", "index.html"), "w").write(doc)
print("index.html:", len(html), "blocos,", len(sfx), "efeitos")
