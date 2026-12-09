#!/usr/bin/env python3
"""Gera index.html da vinheta "Central do Robozão" (16:9) a partir da lista de cenas.
Fotos em assets/img/<chave>.jpg (já com textura anime: tools/anime.py). Foto ausente é pulada."""
import os, json

AQUI = os.path.dirname(os.path.abspath(__file__))
def tem(k): return os.path.exists(os.path.join(AQUI, "assets/img", k + ".jpg"))

W, H = 1920, 1080
# lado: L = painel à esquerda (texto à direita), R = espelhado, F = foto em tela cheia
# foco: object-position da foto no painel
CENAS = json.load(open(os.path.join(AQUI, "cenas.json")))
ABRE = CENAS["abertura"]; LISTA = CENAS["clubes"]; RAJADA = CENAS["rajada"]

T_ABRE = 1.45          # abertura até o 1º clube
DUR_CENA = CENAS.get("dur_cena", 1.75)
DUR_RAJ = 0.15
T_LOGO_PRE = 0.0

html_shots, js, audios = [], [], []
def audio(id_, src, t, dur, vol):
    audios.append(f'<audio id="{id_}" class="clip" src="assets/sfx-limpo/{src}.wav" data-start="{t:.3f}" data-duration="{dur}" data-track-index="{20 + len(audios)}" data-volume="{vol}"></audio>')

HITS = ["hit-cine5", "hit-curto", "hit-cine2", "hit3", "hit-orq", "hit-cine5", "hit-curto", "hit-cine2"]
PICO = {"hit-epico": 0.30, "hit-orq": 0.18, "hit-cine2": 0.36, "hit-cine5": 0.10, "hit-curto": 0.38, "hit3": 0.26,
        "swipe7": 0.13, "swipe9": 0.17, "whoosh-hit": 0.37, "metal": 1.22, "grave": 0.31}
DURA = {"hit-epico": 3.2, "hit-orq": 3.4, "hit-cine2": 2.4, "hit-cine5": 2.0, "hit-curto": 2.2, "hit3": 2.4,
        "swipe7": 0.9, "swipe9": 0.6, "whoosh-hit": 2.6, "metal": 2.8, "grave": 5.8, "riser": 4.9, "vozes": 2.2}
def sfx(nome, t_batida, vol):
    audio(f"s{len(audios)}", nome, max(0, t_batida - PICO.get(nome, 0)), DURA[nome], vol)

def shot_html(sid, k, lado, foco, extra=""):
    img = f"assets/img/{k}.jpg"
    if lado == "F":
        return f'''<div class="shot" id="{sid}"><div class="full"><img class="kb" src="{img}" style="object-position:{foco}" alt="Cristiano Ronaldo"></div>
<img class="lin" src="assets/img/linhas-rad-{sum(map(ord, sid)) % 3}.png" alt="">{extra}</div>'''
    return f'''<div class="shot" id="{sid}"><div class="bg"><img src="{img}" alt=""></div>
<img class="lin" src="assets/img/linhas-rad-{sum(map(ord, sid)) % 3}.png" alt="">
<div class="pan pan-{lado}"><div class="pin"><img class="kb" src="{img}" style="object-position:{foco}" alt="Cristiano Ronaldo"></div></div>{extra}</div>'''

def entra_shot(sid, t, dur, lado, forte):
    js.append(f'tl.set("#{sid}",{{opacity:1}},{t:.3f}); tl.set("#{sid}",{{opacity:0}},{t+dur:.3f});')
    js.append(f'tl.fromTo("#{sid} .kb",{{scale:1.04}},{{scale:1.16,duration:{dur:.3f},ease:"none"}},{t:.3f});')
    js.append(f'tl.fromTo("#{sid} .lin",{{rotation:0,scale:1.0}},{{keyframes:{{rotation:[0,4,-3,2,-4,1],scale:[1,1.04,.98,1.03,1]}},duration:{dur:.3f},ease:"steps(12)"}},{t:.3f});')
    if lado in "LR":
        dx = -260 if lado == "L" else 260
        js.append(f'tl.fromTo("#{sid} .pan",{{x:{dx},scale:1.08}},{{x:0,scale:1,duration:.24,ease:"power4.out"}},{t:.3f});')
        js.append(f'tl.fromTo("#{sid} .pan",{{x:0}},{{x:{-dx*0.08:.0f},duration:{dur-0.24:.3f},ease:"none",immediateRender:false}},{t+0.24:.3f});')
        js.append(f'tl.fromTo("#{sid} .bg img",{{scale:1.25,x:0}},{{scale:1.35,x:{dx*0.15:.0f},duration:{dur:.3f},ease:"none"}},{t:.3f});')
    js.append(f'tl.fromTo("#flash",{{opacity:{0.9 if forte else 0.55}}},{{opacity:0,duration:.16,ease:"power2.out",immediateRender:false}},{t:.3f});')
    js.append(f'tl.fromTo("#stage",{{x:0,y:0}},{{keyframes:{{x:[0,-22,16,-9,4,0],y:[0,12,-10,6,-2,0]}},duration:.3,ease:"none",immediateRender:false}},{t+0.02:.3f});')
    if forte:  # quadro de impacto (negativo) de 2 quadros
        js.append(f'tl.set("#stage",{{filter:"invert(1) contrast(1.4)"}},{t:.3f}); tl.set("#stage",{{filter:"none"}},{t+0.067:.3f});')

t = 0.0
# ---------- abertura ----------
html_shots.append(f'''<div class="cena" id="abre">{shot_html("ab0", ABRE["foto"], "F", ABRE["foco"])}
<div class="cr7" id="cr7">CR7</div></div>''')
js.append('tl.set("#abre",{opacity:1},0); tl.set("#abre",{opacity:0},%.3f);' % T_ABRE)
entra_shot("ab0", 0.12, T_ABRE - 0.12, "F", True)
js.append('tl.set("#ab0",{opacity:0},0); tl.set("#ab0",{opacity:1},0.12);')
js.append('tl.fromTo("#ab0 .kb",{scale:1.3,xPercent:-14},{scale:1.12,xPercent:-14,duration:%.3f,ease:"expo.out"},0.12);' % (T_ABRE - 0.12))
js.append('tl.fromTo("#cr7",{opacity:0,scale:2.6},{opacity:1,scale:1,duration:.2,ease:"expo.out"},0.12);')
js.append('tl.to("#cr7",{scale:1.08,duration:%.3f,ease:"none"},0.32);' % (T_ABRE - 0.32))
sfx("hit-epico", 0.12, 0.9); sfx("swipe7", 0.12, 0.5)
t = T_ABRE

# ---------- clubes ----------
for ci, c in enumerate(LISTA):
    shots = [s for s in c["fotos"] if tem(s[0])]
    if not shots: continue
    lado0 = shots[0][1]  # texto fica de um lado só: todos os painéis da cena do mesmo lado
    shots = [(k, lado0 if l != "F" and lado0 != "F" else l, f) for k, l, f in shots]
    dur = c.get("dur", DUR_CENA)
    cid = f"c{ci}"
    lado_txt = "dir" if shots[0][1] == "L" else ("esq" if shots[0][1] == "R" else "baixo")
    nome = c["nome"].replace("|", "<br>")
    inner = "".join(shot_html(f"{cid}s{j}", k, lado, foco) for j, (k, lado, foco) in enumerate(shots))
    html_shots.append(f'''<div class="cena" id="{cid}">{inner}
<div class="tit tit-{lado_txt}" id="{cid}t"><div class="clube">{nome}</div><div class="anos"><span>{c["anos"]}</span></div></div></div>''')
    js.append(f'tl.set("#{cid}",{{opacity:1}},{t:.3f}); tl.set("#{cid}",{{opacity:0}},{t+dur:.3f});')
    each = dur / len(shots)
    for j, (k, lado, foco) in enumerate(shots):
        entra_shot(f"{cid}s{j}", t + j * each, each, lado, j == 0)
        if j > 0: sfx("swipe9", t + j * each, 0.45); sfx("hit-cine5", t + j * each, 0.4)
    js.append(f'tl.fromTo("#{cid}t .clube",{{opacity:0,scale:1.9,skewX:-10}},{{opacity:1,scale:1,skewX:-10,duration:.2,ease:"expo.out"}},{t+0.06:.3f});')
    js.append(f'tl.fromTo("#{cid}t .anos",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.25,ease:"power4.out"}},{t+0.2:.3f});')
    js.append(f'tl.to("#{cid}t",{{scale:1.05,duration:{dur-0.2:.3f},ease:"none"}},{t+0.2:.3f});')
    sfx(HITS[ci % len(HITS)], t, 0.85); sfx("swipe7", t + 0.2, 0.35)
    t += dur

# ---------- rajada ----------
T_RISER = t - 3.4
audio("riser", "riser", max(0, T_RISER), 4.9, 0.55)
html_shots.append('<div class="cena" id="raj">' + "".join(shot_html(f"r{j}", k, "F", foco) for j, (k, foco) in enumerate(r for r in RAJADA if tem(r[0]))) + "</div>")
nraj = sum(1 for r in RAJADA if tem(r[0]))
js.append(f'tl.set("#raj",{{opacity:1}},{t:.3f}); tl.set("#raj",{{opacity:0}},{t+nraj*DUR_RAJ:.3f});')
for j in range(nraj):
    tj = t + j * DUR_RAJ
    entra_shot(f"r{j}", tj, DUR_RAJ, "F", j % 2 == 0)
    sfx("swipe9", tj, 0.3)
t += nraj * DUR_RAJ
T_LOGO = t

# ---------- logo ----------
T_GOAT = T_LOGO + 2.4
T_FIM = T_LOGO + 5.9
js.append(f'tl.set("#logo",{{opacity:1}},{T_LOGO:.3f});')
js.append(f'tl.set("#stage",{{filter:"invert(1) contrast(1.4)"}},{T_LOGO:.3f}); tl.set("#stage",{{filter:"none"}},{T_LOGO+0.067:.3f});')
js.append(f'tl.fromTo("#flash",{{opacity:1}},{{opacity:0,duration:.35,ease:"power2.out",immediateRender:false}},{T_LOGO:.3f});')
js.append(f'tl.fromTo("#llin",{{rotation:0,scale:1.25}},{{rotation:14,scale:1,duration:{T_FIM-T_LOGO:.3f},ease:"power2.out"}},{T_LOGO:.3f});')
js.append(f'tl.fromTo("#emb",{{opacity:0,scale:3,rotation:-25}},{{opacity:1,scale:1,rotation:0,duration:.3,ease:"back.out(1.6)"}},{T_LOGO+0.02:.3f});')
js.append(f'tl.fromTo("#central",{{opacity:0,scaleX:1.8}},{{opacity:1,scaleX:1,duration:.4,ease:"expo.out"}},{T_LOGO+0.3:.3f});')
js.append(f'tl.fromTo("#roboz",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:.22,ease:"expo.out"}},{T_LOGO+0.55:.3f});')
js.append(f'tl.fromTo("#stage",{{x:0,y:0}},{{keyframes:{{x:[0,-30,22,-12,6,0],y:[0,16,-12,8,-3,0]}},duration:.36,ease:"none",immediateRender:false}},{T_LOGO+0.57:.3f});')
js.append(f'tl.fromTo("#flash",{{opacity:.6}},{{opacity:0,duration:.2,ease:"power2.out",immediateRender:false}},{T_LOGO+0.55:.3f});')
js.append(f'tl.fromTo("#brilho",{{xPercent:-120,opacity:1}},{{xPercent:900,opacity:1,duration:.7,ease:"power2.inOut"}},{T_LOGO+1.2:.3f}); tl.set("#brilho",{{opacity:0}},{T_LOGO+1.95:.3f});')
js.append(f'tl.fromTo("#olho",{{opacity:.25}},{{keyframes:{{opacity:[.25,1,.4,1]}},duration:.5,ease:"steps(4)"}},{T_LOGO+0.1:.3f});')
js.append(f'tl.fromTo("#marca",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.35,ease:"power3.out"}},{T_GOAT:.3f});')
js.append(f'tl.to("#lbox",{{scale:1.04,duration:{T_FIM-T_LOGO-0.8:.3f},ease:"none"}},{T_LOGO+0.8:.3f});')
# fim: íris fechando com borda definida
js.append(f'tl.fromTo("#iris",{{"--r":"120%"}},{{"--r":"0%",duration:.45,ease:"power3.in"}},{T_FIM-0.5:.3f});')
sfx("grave", T_LOGO, 0.9); sfx("hit-epico", T_LOGO, 0.6); sfx("metal", T_LOGO + 0.02, 0.4)
sfx("hit-orq", T_LOGO + 0.55, 0.8); 
sfx("swipe7", T_LOGO + 1.2, 0.3); sfx("hit-cine5", T_GOAT, 0.55); sfx("swipe9", T_FIM - 0.5, 0.3)
DUR_TOTAL = round(T_FIM + 0.05, 2)

MUS = CENAS["musica"]
musica = (f'<audio id="music" class="clip" src="assets/music/{MUS["arquivo"]}" data-start="0" data-duration="{DUR_TOTAL}" '
          f'data-media-start="{MUS["inicio"]}" data-track-index="10" data-volume="{MUS["vol"]}" data-fade-in="0.05" data-fade-out="0.9"></audio>')

ROBO = '''<svg data-layout-allow-occlusion id="emb" viewBox="0 0 300 260" width="270" height="234" aria-label="Robô">
 <line x1="150" y1="40" x2="150" y2="8" stroke="#ffd318" stroke-width="10"/><circle cx="150" cy="10" r="12" fill="#ffd318" stroke="#0b0b0b" stroke-width="5"/>
 <rect x="18" y="96" width="30" height="80" rx="8" fill="#ffd318" stroke="#0b0b0b" stroke-width="7"/><rect x="252" y="96" width="30" height="80" rx="8" fill="#ffd318" stroke="#0b0b0b" stroke-width="7"/>
 <path d="M60 40 H240 L262 70 V214 L236 246 H64 L38 214 V70 Z" fill="#ffd318" stroke="#0b0b0b" stroke-width="10" stroke-linejoin="round"/>
 <path d="M70 52 H230 L248 74 V100 H52 V74 Z" fill="#fff3a8" opacity=".55"/>
 <rect x="62" y="112" width="176" height="56" rx="12" fill="#0b0b0b"/>
 <g id="olho"><rect x="84" y="128" width="50" height="24" rx="6" fill="#fff"/><rect x="166" y="128" width="50" height="24" rx="6" fill="#fff"/></g>
 <path d="M112 196 H188" stroke="#0b0b0b" stroke-width="10" stroke-linecap="round"/><path d="M128 214 H172" stroke="#0b0b0b" stroke-width="8" stroke-linecap="round"/>
 <text x="150" y="96" text-anchor="middle" font-family="Barlow Semi Condensed" font-weight="800" font-size="46" fill="#0b0b0b">CR7</text>
</svg>'''

HTML = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<script src="assets/gsap.min.js"></script>
<style>
@font-face {{ font-family: "Barlow Semi Condensed"; font-weight: 800; src: url("assets/fonts/BarlowSemiCondensed-800.woff2") format("woff2"); }}
@font-face {{ font-family: "Barlow Condensed"; font-weight: 700; src: url("assets/fonts/BarlowCondensed-Bold.woff2") format("woff2"); }}
@font-face {{ font-family: "Barlow Condensed"; font-weight: 500; src: url("assets/fonts/BarlowCondensed-Medium.woff2") format("woff2"); }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#0b0b0b; }}
#root {{ position:relative; width:100%; height:100%; overflow:hidden; background:#0b0b0b; }}
#stage {{ position:absolute; inset:0; }}
.cena, .shot {{ position:absolute; inset:0; opacity:0; overflow:hidden; }}
.full {{ position:absolute; inset:0; overflow:hidden; }}
.full img, .pin img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.bg {{ position:absolute; inset:0; overflow:hidden; }}
.bg img {{ width:100%; height:100%; object-fit:cover; filter:brightness(.3) saturate(1.3) blur(5px); }}
.lin {{ position:absolute; left:-10%; top:-10%; width:120%; height:120%; opacity:.32; mix-blend-mode:screen; pointer-events:none; }}
.full + .lin {{ opacity:.2; }}
.pan {{ position:absolute; top:-30px; width:930px; height:1140px; background:#0b0b0b; }}
.pan-L {{ left:40px; clip-path:polygon(16% 0,100% 0,84% 100%,0 100%); }}
.pan-R {{ right:40px; clip-path:polygon(0 0,84% 0,100% 100%,16% 100%); }}
.pin {{ position:absolute; inset:0 16px; overflow:hidden; }}
.pan-L .pin {{ clip-path:polygon(calc(16% - 3px) 0,calc(100% - 14px) 0,calc(84% - 11px) 100%,0 100%); }}
.pan-R .pin {{ clip-path:polygon(14px 0,calc(84% + 3px) 0,100% 100%,calc(16% + 11px) 100%); }}
.tit {{ position:absolute; top:0; bottom:0; width:880px; display:flex; flex-direction:column; justify-content:center; z-index:5; }}
.tit-dir {{ right:70px; align-items:flex-end; text-align:right; }}
.tit-esq {{ left:70px; align-items:flex-start; text-align:left; }}
.tit-baixo {{ left:80px; bottom:90px; top:auto; align-items:flex-start; text-align:left; }}
.clube {{ font-family:"Barlow Semi Condensed",sans-serif; font-weight:800; font-size:168px; line-height:.9; letter-spacing:.01em; text-transform:uppercase;
  color:#ffd318; -webkit-text-stroke:12px #0b0b0b; paint-order:stroke fill; text-shadow:12px 12px 0 #0b0b0b; transform:skewX(-10deg); }}
.anos {{ margin-top:22px; }}
.tit-esq .clube, .tit-baixo .clube {{ transform-origin:0 50%; }} .tit-dir .clube {{ transform-origin:100% 50%; }}
.anos span {{ display:inline-block; background:#0b0b0b; color:#fff; font-family:"Barlow Condensed",sans-serif; font-weight:700; font-size:62px; letter-spacing:.12em;
  padding:6px 26px 4px; transform:skewX(-10deg); border-left:10px solid #ffd318; }}
.cr7 {{ position:absolute; left:0; right:110px; bottom:30px; text-align:right; z-index:5; font-family:"Barlow Semi Condensed",sans-serif; font-weight:800; font-size:400px; line-height:.85;
  color:#ffd318; -webkit-text-stroke:20px #0b0b0b; paint-order:stroke fill; text-shadow:18px 18px 0 #0b0b0b; transform-origin:50% 70%; }}
#logo {{ position:absolute; inset:0; opacity:0; background:radial-gradient(ellipse 60% 60% at 50% 45%, #1d1a08 0%, #0b0b0b 70%); overflow:hidden; }}
#llin {{ position:absolute; left:-15%; top:-30%; width:130%; height:160%; opacity:.22; }}
#lbox {{ position:absolute; left:0; right:0; top:70px; display:flex; flex-direction:column; align-items:center; }}
#central {{ margin-top:6px; font-family:"Barlow Condensed",sans-serif; font-weight:700; font-size:74px; color:#fff; letter-spacing:.34em; padding-left:.34em; line-height:1; }}
#rwrap {{ position:relative; overflow:hidden; padding:0 40px 20px; margin-top:-4px; }}
#roboz {{ font-family:"Barlow Semi Condensed",sans-serif; font-weight:800; font-size:270px; line-height:.92; color:#ffd318; -webkit-text-stroke:14px #0b0b0b; paint-order:stroke fill;
  text-shadow:0 0 0 #0b0b0b, 14px 14px 0 #0b0b0b, 20px 20px 0 #ffd318; transform:skewX(-10deg); letter-spacing:.01em; }}
#brilho {{ opacity:0; position:absolute; top:0; bottom:0; left:0; width:160px; background:linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,.55) 50%, rgba(255,255,255,0) 100%); mix-blend-mode:overlay; transform:skewX(-18deg); }}
#marca {{ position:absolute; left:0; right:0; bottom:40px; display:flex; align-items:center; justify-content:center; gap:28px; opacity:0; }}
#marca span {{ font-family:"Barlow Condensed",sans-serif; font-weight:500; font-size:46px; letter-spacing:.3em; color:#e6e6e6; }}
#marca img {{ width:270px; display:block; }}
#vig {{ position:absolute; inset:0; z-index:25; pointer-events:none; background:radial-gradient(ellipse 85% 75% at 50% 50%, rgba(0,0,0,0) 58%, rgba(0,0,0,.55) 100%); }}
#flash {{ position:absolute; inset:0; z-index:27; background:#fff; opacity:0; pointer-events:none; }}
#iris {{ --r:120%; position:absolute; inset:0; z-index:40; pointer-events:none; background:radial-gradient(circle at 50% 50%, rgba(0,0,0,0) var(--r), #0b0b0b calc(var(--r) + 1px)); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR_TOTAL}" data-width="{W}" data-height="{H}">
<div id="stage">
{chr(10).join(html_shots)}
<div id="logo"><img id="llin" src="assets/img/linhas-rad-am-0.png" alt="">
 <div id="lbox">{ROBO}<div data-layout-allow-occlusion id="central">CENTRAL DO</div><div id="rwrap"><div data-layout-allow-occlusion id="roboz">ROBOZÃO</div><div id="brilho"></div></div></div>
 <div data-layout-allow-occlusion id="marca"><span>UM PROGRAMA DO</span><img src="assets/img/logo-branco.png" alt="Canal GOAT"></div>
</div>
</div>
<div id="vig"></div>
<div id="flash"></div>
<div id="grain" class="clip" data-start="0" data-duration="{DUR_TOTAL}" data-track-index="11" style="position:absolute;inset:0;overflow:hidden;z-index:26;pointer-events:none"><img id="grain-img" src="assets/img/grain.png" alt="" style="position:absolute;left:-200px;top:-200px;width:2400px;height:1500px;opacity:.12;mix-blend-mode:overlay" /></div>
<div id="iris"></div>
{musica}
{chr(10).join(audios)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
tl.fromTo("#grain-img",{{x:0,y:0}},{{keyframes:{{x:[0,-90,60,-140,110,-30,80,-120,20,0],y:[0,70,-110,40,-60,130,-20,90,-140,0]}},duration:.42,ease:"steps(10)",repeat:{int(DUR_TOTAL/0.42)}}},0);
tl.set({{}},{{}},{DUR_TOTAL});
window.__timelines["main"] = tl;
</script>
</body>
</html>'''
open(os.path.join(AQUI, "index.html"), "w").write(HTML)
print("ok", DUR_TOTAL, "logo em", round(T_LOGO, 2), "riser", round(T_RISER, 2))
