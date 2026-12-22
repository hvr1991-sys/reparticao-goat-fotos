"""Giro GOAT do dia: vinheta de 3 s + 8 s por notícia, cada notícia em 3 tomadas cortadas na palavra falada.
Entradas: dados.json (tomadas), roteiro.json (narração), palavras.json (tempo de cada palavra, de tempos.py).
Uso: python3 gerar.py  -> index.html"""
import json, re, subprocess

D, P = json.load(open("dados.json")), json.load(open("palavras.json"))
VIN, CENA, VOZ0 = 3.0, 8.0, 0.2
N = len(D["cenas"])
DUR = VIN + CENA * N
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

audios = []
def som(arq, t, vol):
    d = round(dur(f"assets/sfx-limpo/{arq}.wav"), 3)
    audios.append(f'<audio id="s{len(audios):02d}" class="clip" src="assets/sfx-limpo/{arq}.wav" data-start="{t:.3f}" data-duration="{d}" data-track-index="{20 + len(audios) % 6}" data-volume="{vol}"></audio>')

js, shots_html = [], []
J = js.append
logo_at = []  # (t, "b"|"p"|"0") troca do logo do canto conforme o fundo

BASE = {"h1": (150, .56), "h2": (112, .47), "rot": (96, .47), "tt": (64, .5), "lab": (84, .47), "lv1": (100, .56), "lv2": (100, .56)}
def ln(cls, txt, top, extra=""):
    # shortcut: largura estimada por letra (Barlow maiúscula); conferir nos snapshots se trocar a fonte
    base, f = BASE[cls.split()[0]]
    fs = min(base, int(900 / (len(txt) * f)))
    return f'<div class="m {cls}" style="top:{top}px;font-size:{fs}px{extra}"><span>{txt}</span></div>'

def shot(sid, s, t, d):
    """HTML da tomada + animação a partir de t (duração d)."""
    bg = s.get("bg", "b")
    h = ""
    if bg in "yb": h += f'<div class="mq {"mqY" if bg == "y" else ""}"><span>{(s.get("tag") or LIGA + " · ") * 6}</span></div>'
    if s["t"] == "foto":
        h += f'<div class="ph" style="background-image:url(assets/img/{s["img"]});background-position:{s["pos"]}"></div><div class="grad"></div>'
        h += f'<div class="tag"><span>{s["tag"]}</span></div>' + ln("h1", s["l1"], 1010) + ln("h2 am", s["l2"], 1150)
        J(f'tl.fromTo("#{sid} .ph",{{scale:1.22,x:30}},{{scale:1.04,x:-30,duration:{d:.2f},ease:"none",immediateRender:false}},{t:.2f});')
        J(f'tl.fromTo("#{sid} .tag",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"expo.out",immediateRender:false}},{t + .15:.2f});')
        J(f'tl.fromTo("#{sid} .m span",{{yPercent:110}},{{yPercent:0,duration:.5,stagger:.12,ease:"expo.out",immediateRender:false}},{t + .25:.2f});')
    elif s["t"] == "num":
        h += f'<div class="big">{s["num"]}</div>' + ln("rot", s["rot"], 1040) + f'<div class="sub"><span>{s["sub"]}</span></div>'
        J(f'tl.fromTo("#{sid} .big",{{scale:2.4,opacity:0}},{{scale:1,opacity:1,duration:.16,ease:"power4.in",immediateRender:false}},{t + .05:.2f});flash({t + .21:.2f},.5);shake({t + .21:.2f});')
        J(f'tl.fromTo("#{sid} .big",{{x:0}},{{x:-40,duration:{d - .3:.2f},ease:"none",immediateRender:false}},{t + .3:.2f});')
        J(f'tl.fromTo("#{sid} .rot span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .35:.2f});')
        J(f'tl.fromTo("#{sid} .sub",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"expo.out",immediateRender:false}},{t + .6:.2f});')
        som("impacto", t + .19, .32)
    elif s["t"] == "tabela":
        h += ln("tt", s["tit"], 420)
        for k, (p, n, pts, dest) in enumerate(s["rows"]):
            h += f'<div class="row{" dest" if dest else ""}" style="top:{560 + k * 190}px"><i>{p}</i><b>{n}</b><em>{pts}</em></div>'
        J(f'tl.fromTo("#{sid} .tt span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .1:.2f});')
        J(f'tl.fromTo("#{sid} .row",{{xPercent:110}},{{xPercent:0,duration:.5,stagger:.25,ease:"expo.out",immediateRender:false}},{t + .3:.2f});')
        for k in range(len(s["rows"])): som("click", t + .3 + k * .25, .2)
    elif s["t"] == "rodadas":
        h += ln("tt", s["tit"], 400)
        for k in range(s["n"]):
            h += f'<div class="rd" style="left:{90 + (k % 3) * 310}px;top:{560 + (k // 3) * 310}px"><i>{k + 1}ª</i><b>GOL</b></div>'
        h += ln("lab", s["lab"], 1200)
        J(f'tl.fromTo("#{sid} .tt span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .1:.2f});')
        J(f'tl.fromTo("#{sid} .rd",{{scale:0}},{{scale:1,duration:.3,stagger:.2,ease:"back.out(2)",immediateRender:false}},{t + .3:.2f});')
        J(f'tl.fromTo("#{sid} .rd",{{backgroundColor:"#e8e8e8"}},{{backgroundColor:"#FFD318",duration:.05,stagger:.2,immediateRender:false}},{t + .45:.2f});')
        J(f'tl.fromTo("#{sid} .lab span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + 1.7:.2f});')
        for k in range(s["n"]): som("click", t + .45 + k * .2, .16)
    elif s["t"] == "duelo":
        h += f'<div class="dA" style="background-image:url(assets/img/{s["a"]});background-position:{s["apos"]}"></div>'
        h += f'<div class="dB" style="background-image:url(assets/img/{s["b"]});background-position:{s["bpos"]}"></div>'
        h += f'<div class="nA">{s["na"]}</div><div class="nB">{s["nb"]}</div><div class="fx"><span>{s["faixa"]}</span></div>'
        J(f'tl.fromTo("#{sid} .dA",{{xPercent:-100}},{{xPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t:.2f});')
        J(f'tl.fromTo("#{sid} .dB",{{xPercent:100}},{{xPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .08:.2f});')
        J(f'tl.fromTo(["#{sid} .dA","#{sid} .dB"],{{scale:1.12}},{{scale:1,duration:{d:.2f},ease:"none",immediateRender:false}},{t:.2f});')
        J(f'tl.fromTo("#{sid} .fx",{{scaleX:0}},{{scaleX:1,duration:.16,ease:"power4.in",immediateRender:false}},{t + .45:.2f});flash({t + .61:.2f},.45);shake({t + .61:.2f});')
        J(f'tl.fromTo("#{sid} .nA",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:.4,ease:"expo.out",immediateRender:false}},{t + .9:.2f});')
        J(f'tl.fromTo("#{sid} .nB",{{opacity:0,x:60}},{{opacity:1,x:0,duration:.4,ease:"expo.out",immediateRender:false}},{t + 1.05:.2f});')
        som("swipe", t, .4); som("impacto", t + .59, .32)
    elif s["t"] == "live":
        h += '<img class="lvLogo" src="assets/img/logo-amarelo.png" alt="Canal GOAT">'
        h += f'<div class="aov"><i></i>AO VIVO</div>' + ln("lv1", s["l1"], 1080) + ln("lv2 am", s["l2"], 1190)
        J(f'tl.fromTo("#{sid} .lvLogo",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:.18,ease:"power4.in",immediateRender:false}},{t + .05:.2f});flash({t + .23:.2f},.5);shake({t + .23:.2f});')
        J(f'tl.fromTo("#{sid} .lvLogo",{{y:0}},{{y:-30,duration:{d - .3:.2f},ease:"none",immediateRender:false}},{t + .3:.2f});')
        J(f'tl.fromTo("#{sid} .aov",{{scaleX:0}},{{scaleX:1,duration:.3,ease:"expo.out",immediateRender:false}},{t + .45:.2f});')
        J(f'tl.to("#{sid} .aov i",{{keyframes:{{opacity:[1,.15,1]}},duration:.8,repeat:{int(d / .8)},ease:"none"}},{t + .5:.2f});')
        J(f'tl.fromTo("#{sid} .m span",{{yPercent:110}},{{yPercent:0,duration:.5,stagger:.12,ease:"expo.out",immediateRender:false}},{t + .6:.2f});')
        som("impacto", t + .21, .32); som("hud", t + .45, .18)
    elif s["t"] == "capa":
        h += f'<div class="big bigW">{s["big"]}</div><div class="barra"></div>' + ln("h1 pr", s["l1"], 1040) + ln("h2 pr", s["l2"], 1170)
        J(f'tl.fromTo("#{sid} .big",{{yPercent:60,opacity:0}},{{yPercent:0,opacity:1,duration:.4,ease:"expo.out",immediateRender:false}},{t + .02:.2f});')
        J(f'tl.fromTo("#{sid} .big",{{scale:1}},{{scale:1.06,duration:{d:.2f},ease:"none",immediateRender:false}},{t:.2f});')
        J(f'tl.fromTo("#{sid} .barra",{{scaleX:0}},{{scaleX:1,duration:.4,ease:"expo.out",immediateRender:false}},{t + .25:.2f});')
        J(f'tl.fromTo("#{sid} .m span",{{yPercent:110}},{{yPercent:0,duration:.45,stagger:.1,ease:"expo.out",immediateRender:false}},{t + .3:.2f});')
    elif s["t"] == "troca":
        h += ('<svg class="tr" viewBox="0 0 900 360"><g class="a1"><rect x="60" y="70" width="640" height="34"/><polygon points="700,30 800,87 700,144"/></g>'
              '<g class="a2"><rect x="200" y="256" width="640" height="34"/><polygon points="200,216 100,273 200,330"/></g></svg>')
        h += ln("h1 pr", s["l1"], 1000) + ln("h2 pr", s["l2"], 1130)
        J(f'tl.fromTo("#{sid} .a1",{{x:-500}},{{x:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .05:.2f});')
        J(f'tl.fromTo("#{sid} .a2",{{x:500}},{{x:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .15:.2f});')
        J(f'tl.to("#{sid} .a1",{{keyframes:{{x:[0,40,0]}},duration:1.2,repeat:{int(d / 1.2)},ease:"sine.inOut"}},{t + .6:.2f});')
        J(f'tl.to("#{sid} .a2",{{keyframes:{{x:[0,-40,0]}},duration:1.2,repeat:{int(d / 1.2)},ease:"sine.inOut"}},{t + .6:.2f});')
        J(f'tl.fromTo("#{sid} .m span",{{yPercent:110}},{{yPercent:0,duration:.45,stagger:.1,ease:"expo.out",immediateRender:false}},{t + .25:.2f});')
        som("swipe", t + .02, .35)
    elif s["t"] == "imped":
        h += ('<svg class="cp" viewBox="0 0 900 520"><rect x="4" y="4" width="892" height="512" fill="none" stroke="#3a3a3a" stroke-width="6"/>'
              '<line x1="450" y1="4" x2="450" y2="516" stroke="#3a3a3a" stroke-width="6"/><circle cx="450" cy="260" r="80" fill="none" stroke="#3a3a3a" stroke-width="6"/>'
              '<circle class="pd" cx="640" cy="200" r="26" fill="#fff"/><circle class="pa" cx="676" cy="330" r="26" fill="#8a8a8a"/>'
              '<line class="lim" x1="0" y1="0" x2="0" y2="520" stroke="#FFD318" stroke-width="10"/></svg>')
        h += ln("h1", s["l1"], 1000) + ln("h2 am", s["l2"], 1120) + f'<div class="sub sb2"><span>{s["l3"]}</span></div>'
        J(f'tl.fromTo("#{sid} .cp",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.4,ease:"expo.out",immediateRender:false}},{t:.2f});')
        J(f'tl.fromTo("#{sid} .lim",{{x:120}},{{x:640,duration:.9,ease:"power3.inOut",immediateRender:false}},{t + .35:.2f});')
        J(f'tl.fromTo("#{sid} .m span",{{yPercent:110}},{{yPercent:0,duration:.45,stagger:.1,ease:"expo.out",immediateRender:false}},{t + .3:.2f});')
        J(f'tl.fromTo("#{sid} .sub",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"expo.out",immediateRender:false}},{t + 1.2:.2f});')
        som("hud", t + .35, .16); som("click", t + 1.25, .2)
    elif s["t"] == "lista":
        h += ln("tt", s["tit"], 420)
        for k, n in enumerate(s["itens"]):
            h += f'<div class="row" style="top:{560 + k * 170}px"><i class="up"></i><b>{n}</b></div>'
        h += ln("lab am", "RUMO À SÉRIE A", 1110)
        J(f'tl.fromTo("#{sid} .tt span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + .05:.2f});')
        J(f'tl.fromTo("#{sid} .row",{{xPercent:110}},{{xPercent:0,duration:.45,stagger:.3,ease:"expo.out",immediateRender:false}},{t + .2:.2f});')
        J(f'tl.fromTo("#{sid} .lab span",{{yPercent:110}},{{yPercent:0,duration:.45,ease:"expo.out",immediateRender:false}},{t + 1.3:.2f});')
        for k in range(len(s["itens"])): som("click", t + .2 + k * .3, .2)
    J(f'tl.to("#{sid} .mq span",{{xPercent:-30,duration:{d:.2f},ease:"none"}},{t:.2f});')
    logo_at.append((t, {"y": "p", "w": "p"}.get(bg, "0" if s["t"] == "live" else "b")))
    return f'<div class="sh bg{bg} {s["t"]}" id="{sid}" style="opacity:0">{h}</div>'

# ---------- cenas: tempos de corte pela palavra falada ----------
falas = []
for i, c in enumerate(D["cenas"]):
    LIGA = c["liga"]
    S = VIN + CENA * i
    t0 = S + VOZ0
    falas.append((c["voz"], t0))
    ws, ini, k = P[c["voz"]], [S], 0
    for alvo in c["cortes"]:
        while norm(ws[k][0]) != norm(alvo): k += 1
        ini.append(t0 + ws[k][1] - 0.06); k += 1
    ini.append(S + CENA)
    assert all(b - a > 1.2 for a, b in zip(ini, ini[1:])), (c["voz"], ini)
    for k2, s in enumerate(c["shots"]):
        sid = f"c{i}s{k2}"
        shots_html.append(shot(sid, s, ini[k2], ini[k2 + 1] - ini[k2]))
        if k2 == 0:
            J(f'diag({S - 0.3:.2f},"{"#vin" if i == 0 else f"#c{i - 1}s2"}","#{sid}");')
            som("fino", S - 0.45, .3)
        else:
            prev = f"#c{i}s{k2 - 1}"
            if k2 == 1:  # empurra para o lado
                J(f'tl.set("#{sid}",{{opacity:1,xPercent:100}},{ini[k2] - .2:.2f});tl.to("#{sid}",{{xPercent:0,duration:.2,ease:"power3.in"}},{ini[k2] - .2:.2f});tl.to("{prev}",{{xPercent:-100,duration:.2,ease:"power3.in"}},{ini[k2] - .2:.2f});tl.set("{prev}",{{opacity:0}},{ini[k2]:.2f});')
            else:  # corte seco com soco de zoom
                J(f'tl.set("{prev}",{{opacity:0}},{ini[k2]:.2f});tl.set("#{sid}",{{opacity:1}},{ini[k2]:.2f});tl.fromTo("#{sid}",{{scale:1.15}},{{scale:1,duration:.35,ease:"expo.out",immediateRender:false}},{ini[k2]:.2f});')
            som("swipe", ini[k2] - .25, .3)

# ---------- legenda: até 3 palavras numa caixa preta, destaque amarelo na palavra dita ----------
leg, legjs = [], []
for vid, t0 in falas:
    ws, g, grupos = P[vid], [], []
    for w in ws:
        g.append(w)
        if len(g) == 3 or re.search(r"[.,:;!?]$", w[0]): grupos.append(g); g = []
    if g: grupos.append(g)
    fim = t0 + ws[-1][2] + 0.25
    for k, gr in enumerate(grupos):
        gid = f"g{len(leg)}"
        leg.append(f'<div class="lg" id="{gid}"><b>' + " ".join(f'<span id="{gid}w{j}">{re.sub(r"[.,:;!?]$", "", w[0])}</span>' for j, w in enumerate(gr)) + "</b></div>")
        sai = t0 + grupos[k + 1][0][1] if k + 1 < len(grupos) else fim
        legjs.append(f'tl.set("#{gid}",{{opacity:1}},{t0 + gr[0][1]:.3f});tl.set("#{gid}",{{opacity:0}},{sai:.3f});')
        for j, w in enumerate(gr):
            legjs.append(f'tl.set("#{gid}w{j}",{{color:"#FFD318"}},{t0 + w[1]:.3f});')
            if j + 1 < len(gr): legjs.append(f'tl.set("#{gid}w{j}",{{color:"#fff"}},{t0 + gr[j + 1][1]:.3f});')
vozes = "\n".join(f'<audio id="v{k}" class="clip" src="assets/voz/{vid}.mp3" data-start="{t0:.3f}" data-duration="{dur(f"assets/voz/{vid}.mp3"):.3f}" data-track-index="5" data-volume="1"></audio>' for k, (vid, t0) in enumerate(falas))

# logo do canto: branco no escuro, preto no amarelo/branco, some na tomada do logo grande
logojs = 'tl.set(["#logoB","#logoP"],{opacity:0},0);' + "".join(f'tl.set("#logoB",{{opacity:{1 if m == "b" else 0}}},{t:.2f});tl.set("#logoP",{{opacity:{1 if m == "p" else 0}}},{t:.2f});' for t, m in logo_at)

# ---------- vinheta: GIRO GOAT DO DIA ----------
for a, t, v in [("swipe", 0.0, .4), ("impacto", .17, .5), ("fino", .62, .3), ("impacto-epico", .93, .45), ("swipe", 1.42, .35), ("click", 1.75, .2)]:
    som(a, t, v)
VINJS = """
tl.fromTo("#vin .vb",{xPercent:-160},{xPercent:160,duration:.32,stagger:.04,ease:"power2.inOut"},0);
tl.set("#vY",{opacity:1},.19);
tl.fromTo("#vGiro",{scale:2.2,opacity:0},{scale:1,opacity:1,duration:.16,ease:"power4.in",immediateRender:false},.03);flash(.19,.6);shake(.19);
tl.to("#vGiro",{scale:1.08,duration:.75,ease:"none"},.2);
tl.to("#vin .vmq span",{xPercent:-25,duration:1,ease:"none"},0);
tl.set("#vY",{opacity:0},.95);tl.set("#vK",{opacity:1},.95);
tl.fromTo("#vLogo",{scale:1.9},{scale:1.25,duration:.25,ease:"expo.out",immediateRender:false},.95);flash(.95,.8);shake(.95);
tl.to("#vLogo",{scale:1,y:30,duration:.4,ease:"expo.inOut"},1.45);
tl.fromTo("#vG2 span",{yPercent:110},{yPercent:0,duration:.4,ease:"expo.out",immediateRender:false},1.55);
tl.fromTo("#vDia",{scaleX:0},{scaleX:1,duration:.3,ease:"expo.out",immediateRender:false},1.7);
tl.fromTo("#vDia span",{opacity:0},{opacity:1,duration:.2,immediateRender:false},1.8);
tl.fromTo("#vin .fio",{scaleX:0},{scaleX:1,duration:.5,ease:"expo.out",immediateRender:false},1.75);
tl.fromTo("#vData",{opacity:0,y:20},{opacity:1,y:0,duration:.4,ease:"expo.out",immediateRender:false},1.95);
tl.to("#vK",{scale:1.05,duration:1.1,ease:"none"},1.9);
"""
VIN_HTML = f"""<div id="vin" class="sh">
  <div id="vY"><div class="vmq"><span>GOAT DO DIA · GOAT DO DIA · GOAT DO DIA · GOAT DO DIA · </span></div><div id="vGiro">GIRO</div></div>
  <div id="vK"><div id="vG2" class="m" style="top:500px"><span>GIRO</span></div><img id="vLogo" src="assets/img/logo-amarelo.png" alt="Canal GOAT"/>
    <div id="vDia"><span>DO DIA</span></div><i class="fio f1"></i><i class="fio f2"></i><div id="vData">{D["data"]}</div></div>
  <i class="vb" style="top:300px"></i><i class="vb" style="top:820px"></i><i class="vb" style="top:1340px"></i>
</div>"""

CSS = open("estilo.css").read()
html = f'''<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
{CSS}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="cam" class="clip" data-start="0" data-duration="{DUR}" data-track-index="0">
        {VIN_HTML}
        {"".join(shots_html)}
        {"".join(leg)}
      </div>
      <img id="logoB" class="clip logo" data-layout-ignore src="assets/img/logo-branco.png" data-start="0" data-duration="{DUR}" data-track-index="3" alt="Canal GOAT" />
      <img id="logoP" class="clip logo" data-layout-ignore src="assets/img/logo-preto.png" data-start="0" data-duration="{DUR}" data-track-index="7" alt="Canal GOAT" />
      <div id="cort" class="clip" data-layout-ignore data-start="0" data-duration="{DUR}" data-track-index="4"><i></i></div>
      <div id="flash" class="clip" data-layout-ignore data-start="0" data-duration="{DUR}" data-track-index="6"></div>
      {vozes}
      <audio id="mus1" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{VIN}" data-media-start="0" data-track-index="10" data-volume="0.5" data-fade-in="0.05"></audio>
      <audio id="mus2" class="clip" src="assets/music/trilha.mp3" data-start="{VIN}" data-duration="{DUR - VIN}" data-media-start="{VIN}" data-track-index="11" data-volume="0.14" data-fade-out="1.5"></audio>
      {chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cort", {{ xPercent: 130 }}, 0);
      const shake = (t) => tl.to("#cam", {{ keyframes: {{ x: [0, -14, 10, -6, 3, 0], y: [0, 7, -5, 3, 0, 0] }}, duration: 0.3, ease: "none" }}, t);
      const flash = (t, o = 0.7) => tl.fromTo("#flash", {{ opacity: o }}, {{ opacity: 0, duration: 0.22, ease: "power2.out", immediateRender: false }}, t);
      // troca de notícia: faixa diagonal amarela com miolo preto cruza a tela
      const diag = (t, sai, entra) => {{
        tl.fromTo("#cort", {{ xPercent: 130 }}, {{ xPercent: 0, duration: 0.3, ease: "power3.in", immediateRender: false }}, t);
        tl.set(sai, {{ opacity: 0 }}, t + 0.3); tl.set(entra, {{ opacity: 1 }}, t + 0.3);
        tl.to("#cort", {{ xPercent: -130, duration: 0.34, ease: "power3.out" }}, t + 0.3);
      }};
      tl.set("#vin", {{ opacity: 1 }}, 0);
      {VINJS}
      {chr(10).join(js)}
      {logojs}
      {"".join(legjs)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open("index.html", "w").write(html)
print("ok", DUR, "s,", len(shots_html), "tomadas,", len(leg), "legendas,", len(audios), "efeitos")
