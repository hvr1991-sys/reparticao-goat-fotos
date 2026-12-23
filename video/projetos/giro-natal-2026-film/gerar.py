"""Giro GOAT especial de Natal, no modelo do giro-2212-film (atleta recortado no centro, palavra gigante atrás da cabeça, cartões e rabisco).
Entradas: dados.json (batidas), roteiro.json (narração), palavras.json (tempo de cada palavra, de tempos.py), assets/heroi/ (recortes),
n0 = abertura, falada sobre a vinheta. Sem apresentador.
Uso: python3 gerar.py  -> index.html (estilo em estilo.css, movimento em anima.js)"""
import html as H, json, math, random, re, subprocess
from PIL import Image, ImageFont

D, P = json.load(open("dados.json")), json.load(open("palavras.json"))
VOZ0, BASE = 0.2, 640  # BASE = linha de base da palavra gigante
DESCE = 130  # desce palavra e atleta juntos (igual ao .cam do css)
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
MUDO = P.get("mudo")  # versão sem narração (sem_voz.py): trilha cheia
VIN = round(max(3.0, VOZ0 + dur("assets/voz/n0.mp3") + .2), 2)
INI = [VIN]  # cada notícia dura a fala dela mais um respiro
for c in D["cenas"]: INI.append(round(INI[-1] + VOZ0 + dur(f"assets/voz/{c['voz']}.mp3") + .3, 2))
INI[-1] += 1; DUR = INI[-1]
rnd = random.Random(7)

audios, fim_faixa = [], []
def som(arq, t, vol):
    d, t = dur(f"assets/sfx-limpo/{arq}.wav"), max(t, 0)
    k = next((i for i, f in enumerate(fim_faixa) if f <= t), len(fim_faixa))  # faixa livre: nenhum efeito é cortado por outro
    fim_faixa[k:k + 1] = [t + d]
    if t + d <= DUR:
        audios.append(f'<audio id="s{len(audios):03d}" class="clip" src="assets/sfx-limpo/{arq}.wav" data-start="{t:.3f}" data-duration="{d:.3f}" data-track-index="{20 + k}" data-volume="{vol}"></audio>')

# ---------- palavra gigante ----------
FT = {n: ImageFont.truetype(f"assets/fonts/{n}.ttf", 1000) for n in ("GiroLarga", "GiroMedia")}
INTER = ImageFont.truetype("assets/fonts/inter-600.ttf", 1000)
def medir(txt, larg=950, teto=262):
    for n in FT:
        fs = min(teto, int(larg / (FT[n].getlength(txt) / 1000 - .03 * len(txt))))
        if fs >= 128: break
    a, d = FT[n].getmetrics()
    return n, fs, BASE - fs * ((1 - (a + d) / 1000) / 2 + a / 1000)
def palavra(kid, txt, cls=""):
    n, fs, top = medir(txt)
    letras = "".join(f'<i>{"&nbsp;" if c == " " else c}</i>' for c in txt)
    cap = fs * .69 * (1.27 if re.search("[ÃÁÉÊÍÓÇ]", txt.replace("Ç", "")) else 1)
    return f'<div class="key {cls}" id="{kid}" data-layout-allow-overlap data-layout-allow-occlusion style="font-family:{n};font-size:{fs}px;top:{top:.0f}px">{letras}</div>', cap, (FT[n].getlength(txt) / 1000 - .03 * len(txt)) * fs
def risco(rid, w, h, cy):
    """volta à mão em torno da palavra: uma volta e um quarto, com tremor"""
    a, b, p = min(w / 2 + 45, 520), h / 2 + 48, []
    for i in range(61):
        t = -2.2 + i / 60 * 2 * math.pi * 1.13
        k = 1 + .035 * math.sin(3 * t + 1) + .05 * i / 60
        p.append(f"{540 + a * k * math.cos(t):.1f} {cy + b * k * math.sin(t) - 10 * math.cos(t):.1f}")
    return f'<svg class="risco" id="{rid}" viewBox="0 0 1080 1920" data-layout-ignore><path pathLength="1" d="M{" L".join(p)}"/></svg>'

FORMAS = {"floco": '<path d="M20 2V38M4.4 11L35.6 29M35.6 11L4.4 29M15 5L20 10L25 5M15 35L20 30L25 35"/>', "anel": '<circle cx="20" cy="22" r="13"/><path d="M16 9V4H24V9"/>', "estrela": '<path class="ch" d="M20 3L25 15L38 16L28 24.500L31 37L20 30L9 37L12 24.500L2 16L15 15Z"/>',
          "brilho": '<path class="ch" d="M20 1C22 14 26 18 39 20C26 22 22 26 20 39C18 26 14 22 1 20C14 18 18 14 20 1Z"/>'}
def formas(bid, alto):
    lug = [(930, 330), (90, 300), (52, 1040), (985, 1080), (1010, 660)][2 if alto else 0:]  # cartão no alto ocupa o lugar das de cima
    tipos = list(FORMAS); rnd.shuffle(tipos); tipos.append(rnd.choice(["floco", "brilho"]))
    return "".join(f'<svg class="fm {"ac" if k % 2 else ""}" viewBox="0 0 40 40" style="left:{x + rnd.randint(-22, 22)}px;top:{y + rnd.randint(-30, 30)}px" data-layout-ignore>{FORMAS[t]}</svg>' for k, (t, (x, y)) in enumerate(zip(tipos, lug)))

# ---------- cartões ----------
CHECK = '<svg viewBox="0 0 40 40"><path pathLength="1" d="M9 21L17 29L31 12"/></svg>'
def cartao(tipo, dado, cid):
    if tipo == "placar": return "".join(f'<div class="pl"><span>{n}</span><b data-n="{v}">0</b></div>' for n, v in dado)
    if tipo == "tabela": return "".join(f'<div class="tb{" um" if k == 0 else ""}"><i>{p}</i><span>{n}</span><b>{v}</b></div>' for k, (p, n, v) in enumerate(dado))
    if tipo == "checks": return '<div class="ck">' + "".join(f'<i>{CHECK}</i>' for _ in range(dado)) + "</div>"
    if tipo == "linha": return f'<svg class="gr" viewBox="0 0 270 190"><path class="gd" d="M4 60H266M4 110H266M4 160H266"/><path class="gl" pathLength="1" d="M10 166L62 128L104 140L158 84L196 96L250 28"/><path class="gs" d="M218 24L254 22L250 58"/></svg>'
    if tipo == "calendario": return f'<div class="cal"><em>{dado[1]}</em><b>{dado[0]}</b></div>'
    if tipo == "relogio": return '<svg class="rl" viewBox="0 0 220 220"><circle cx="110" cy="110" r="98"/><path class="tk" d="M110 24V40M110 180V196M24 110H40M180 110H196"/><path class="ph" d="M110 110V62"/><path class="pm" d="M110 110V38"/></svg>'
    if tipo == "bola": return '<svg class="bl" viewBox="0 0 220 220"><g class="gb"><circle cx="110" cy="110" r="92"/><path class="pt" d="M110 72L146 98L132 140H88L74 98Z"/><path d="M110 72V20M146 98L195 82M132 140L163 184M88 140L57 184M74 98L25 82"/></g></svg>'
    if tipo == "troca":
        c = "M62 14L30 30L12 66L34 78L42 66V140H118V66L126 78L148 66L130 30L98 14C92 28 68 28 62 14Z"
        return f'<svg class="tc" viewBox="0 0 290 210"><path class="c1" d="{c}"/><path class="c2" transform="translate(130 0)" d="{c}"/><path class="sa" d="M60 176H226M204 158L228 176L204 194"/></svg>'
    if tipo == "imped": return ('<svg class="im" viewBox="0 0 290 220"><rect class="cp" x="4" y="4" width="282" height="212" rx="10"/><path class="cl" d="M4 60H70V160H4M145 4V216"/><circle class="cl" cx="145" cy="110" r="34"/>'
                                '<circle class="j1" cx="196" cy="74" r="13"/><circle class="j2" cx="222" cy="142" r="13"/><path class="li" d="M0 6V214"/></svg>')
    if tipo == "trofeu": return '<svg class="tf" viewBox="0 0 220 230"><path class="al" d="M58 44H22C22 92 40 112 66 116M162 44H198C198 92 180 112 154 116"/><path class="tp" d="M54 20H166V84C166 122 142 146 110 146C78 146 54 122 54 84Z"/><path class="tp" d="M98 146H122V180H98ZM68 180H152V208H68Z"/></svg>'
    if tipo == "clubes": return "".join(f'<div class="cb"><svg viewBox="0 0 40 40"><path d="M20 34V8M8 19L20 7L32 19"/></svg><span>{n}</span></div>' for n, _ in dado)

# ---------- cenas ----------
MIN = {"O", "A", "E", "Na", "Lá", "Olha"}
B, tras, frente, circ, falas, herois, apre = [], [], [], [], [], {}, []
barras, BR = [], []
falas.append(("n0", VOZ0))
ant = "d"  # a vinheta termina no preto
for i, c in enumerate(D["cenas"]):
    S = INI[i]; t0 = S + VOZ0; ws = P[c["voz"]]; falas.append((c["voz"], t0))
    n, cur = [norm(w[0]) for w in ws], 0
    ini = []
    for b in c["batidas"]:
        while n[cur] != norm(b["de"]): cur += 1
        ini.append(cur); cur += 1
    tx, w = c["barra"]; tb = t0 + next(x[1] for x in ws if norm(x[0]) == norm(w))
    barras.append(f'<div class="busca" id="ba{i}"><svg viewBox="0 0 40 40"><path d="M20 1C22 14 26 18 39 20C26 22 22 26 20 39C18 26 14 22 1 20C14 18 18 14 20 1Z"/></svg><p>{"".join(f"<s>{x}</s>" for x in tx)}</p><b><svg viewBox="0 0 40 40"><path d="M20 33V8M9 19L20 8L31 19"/></svg></b></div>')
    BR.append({"t": round(tb, 3), "f": INI[i + 1], "n": len(tx)}); som("tick", tb + .2, .12); som("click", tb + .3 + .035 * len(tx), .18)
    for k, b in enumerate(c["batidas"]):
        bid, a = f"b{i}{k}", ini[k]
        z = ini[k + 1] if k + 1 < len(ini) else len(ws)
        em = lambda w, de=a: next((t0 + ws[j][1] for j in range(de, len(ws)) if n[j] == norm(w)), None)
        t = S if k == 0 else t0 + ws[a][1] - .12
        fim = t0 + ws[z][1] - .12 if z < len(ws) else INI[i + 1]
        he = b.get("heroi") or (B[-1]["heroi"] if k else c["heroi"])
        r = {"id": bid, "t": t, "f": fim, "tema": b["tema"], "z": b["z"], "dx": b.get("dx", 0), "heroi": he, "nova": k == 0, "keys": []}
        T = F = ""
        # palavra(s) gigante(s)
        ks = b["keys"]; tk = []; pos = a
        for m, (txt, w) in enumerate(ks):
            j = next(j for j in range(pos, len(ws)) if n[j] == norm(w)); pos = j + 1; tk.append(t0 + ws[j][1]); jk = j if m == 0 else jk
        topo = BASE  # texto pequeno fica acima da palavra mais alta da batida
        for m, (txt, w) in enumerate(ks):
            kid = f"{bid}k{m}"
            if txt == "LOGO":
                T += f'<img class="klogo" id="{kid}" src="assets/img/logo-amarelo.png" alt="Canal GOAT" data-layout-allow-occlusion>'; topo, larg, alt, cy = min(topo, 290), 700, 420, 505
            else:
                h, alt, larg = palavra(kid, txt); T += h; topo = min(topo, BASE - alt); cy = BASE - alt * .47
            r["keys"].append({"id": kid, "t": max(tk[m] - .06, t + .02), "out": tk[m + 1] - .1 if m + 1 < len(ks) else 0, "logo": txt == "LOGO"})
        som("impacto", r["keys"][0]["t"] + .04, .16)
        if b.get("risco"):
            tr = r["keys"][0]["t"] + .42; r["risco"] = min(tr, fim - .55); T += risco(bid + "r", larg, alt, cy); som("lapis", r["risco"], .3)
        # texto pequeno: as palavras faladas até a gigante
        if b.get("rot") and jk > a:
            pal = [ws[j] for j in range(a, jk)]
            lt = [re.sub(r"[.,:;]$", "", w[0]) for w in pal]
            if pal[0][0] in MIN: lt[0] = lt[0].lower()
            sp = " ".join(f'<span class="w"><u>{H.escape(x)}</u></span>' for x in lt)
            lg = [68 + 52 * (INTER.getlength(" ".join(lt[:x + 1])) / 1000 - .02 * len(" ".join(lt[:x + 1]))) for x in range(len(lt))]
            r["pil"] = [round(100 * (1 - x / lg[-1]), 1) for x in lg] if b["rot"] == "pilula" else 0  # a pílula cresce junto com as palavras
            T += f'<div class="rot {b["rot"]}" id="{bid}l" style="top:{topo - 104:.0f}px">{sp}</div>'
            r["rot"] = [round(t0 + w[1], 3) for w in pal]
        # etiqueta, pílula, cartão e "ao vivo" ficam na frente do atleta
        if b.get("tag"):
            tx, w, l, *bx = b["tag"]; li = tx.split("|"); m = max(FT["GiroLarga"].getlength(x) for x in li) / 1000; fs = min(62, int(300 / m))
            F += f'<div class="tag {l} {"".join(bx)}" id="{bid}t" style="font-size:{fs}px"><p>{"<br>".join(li)}</p><svg viewBox="0 0 300 26" preserveAspectRatio="none"><path pathLength="1" d="M4 16C60 2 110 24 170 12C214 4 250 10 296 8"/></svg></div>'
            r["tag"] = min(max(em(w), t + .15), fim - .5); som("swipe", r["tag"] - .08, .14)
        if b.get("cartao"):
            tp, w, l, *dado = b["cartao"]; dado = dado[0] if dado else None
            F += f'<div class="card {l} {"alto" if b.get("alto") else ""} k-{tp}" id="{bid}c"><div class="cx">{cartao(tp, dado, bid)}</div></div>'
            r["card"] = {"tp": tp, "t": min(max(em(w) - .1, t + .1), fim - .6), "l": l}
            if tp == "clubes": r["card"]["ts"] = [em(x[1]) for x in dado]
            som("swipe", r["card"]["t"] - .05, .16)
            for q in (r["card"].get("ts") or []): som("click", q, .16)
            if tp == "checks": [som("click", r["card"]["t"] + .3 + q * .11, .11) for q in range(dado)]
        if b.get("vivo"):
            F += f'<div class="vivo" id="{bid}v"><i></i>AO VIVO</div>'; r["vivo"] = em(b["vivo"]); som("hud", r["vivo"], .16)
        if b["tema"] != ant: circ.append(f'<div class="circ {b["tema"]}" id="{bid}o" data-layout-ignore></div>'); r["circ"] = 1
        ant = b["tema"]
        tras.append(f'<div class="cam tras {b["tema"]}" id="{bid}a">{formas(bid, b.get("alto") or "alto" in b.get("tag", []))}{"" if b.get("cima") else T}</div>')
        frente.append(f'<div class="cam frente {b["tema"]}" id="{bid}b">{T if b.get("cima") else ""}{F}</div>')  # cima = palavra na frente do recorte, quando um braço cobriria uma letra
        som("whoosh" if k == 0 else ("fino" if k % 2 else "swipe"), t - (.35 if k == 0 else .22), .3 if k == 0 else .22)
        if he == "apre":  # batidas seguidas usam o mesmo trecho de vídeo
            if k and B[-1]["heroi"] == "apre": apre[-1][2] = fim
            else: apre.append([bid, t, fim, t - t0])
        herois.setdefault(he, 0); B.append(r)

# regra do dono: a base do recorte fica sempre na base do vídeo, nunca corta o atleta no meio da tela
for h, v in D["herois"].items():
    base = v["y"] + DESCE + ((1920 if h == "apre" else Image.open(f"assets/heroi/{h}.webp").height) - v["top"]) * v["s"]
    assert base >= 1932, (h, base)

# ---------- neve e bolas: enfeite que atravessa o vídeo todo ----------
def neve(n, cls):
    return f'<div class="neve {cls}" data-layout-ignore>' + "".join(f'<b data-y="{rnd.randint(0, 1980)}" data-v="{rnd.randint(110, 260)}" data-b="{rnd.randint(18, 60)}" style="left:{rnd.randint(-20, 1080)}px;width:{(d := rnd.choice([8, 11, 14, 19] if cls == "tras" else [16, 22, 30]))}px;height:{d}px"></b>' for _ in range(n)) + "</div>"
bola = lambda x, h, d, c: f'<g class="bn" data-x="{x}"><path d="M{x} -30V{h}"/><rect x="{x - d * .2:.0f}" y="{h - 4}" width="{d * .4:.0f}" height="16" rx="4" class="cap"/><circle cx="{x}" cy="{h + 10 + d / 2:.0f}" r="{d / 2:.0f}" class="{c}"/><path class="lz" d="M{x - d * .27:.0f} {h + 8 + d * .5:.0f}A{d * .28:.0f} {d * .28:.0f} 0 0 1 {x - d * .02:.0f} {h + 10 + d * .22:.0f}"/></g>'
bolas = f'<svg id="bolas" viewBox="0 0 1080 420" data-layout-ignore>{bola(82, 170, 84, "am")}{bola(182, 96, 62, "pr")}{bola(262, 40, 48, "am")}</svg>'

# ---------- vinheta ----------
vh = "".join(f'<div class="vq {tm}" id="vq{k}">{palavra(f"vq{k}g", "GIRO")[0]}<div class="hv" style="left:{D["herois"][h]["x"]}px;top:{D["herois"][h]["y"] + DESCE}px"><img src="assets/heroi/{h}.webp" alt="" style="left:{-D["herois"][h]["cx"]}px;top:{-D["herois"][h]["top"]}px" data-layout-ignore></div></div>' for k, (h, tm) in enumerate(D["vinheta"]))
vin = f'''<div id="vin">{vh}<div class="vq d" id="vfim"><div id="vcam">
  <svg id="vanel" viewBox="0 0 1000 1000" data-layout-ignore><defs><path id="arco" d="M500 500m-430 0a430 430 0 1 1 860 0a430 430 0 1 1 -860 0"/></defs><text><textPath href="#arco" textLength="2690">ESPECIAL DE NATAL ✦ DEZEMBRO 2026 ✦ ESPECIAL DE NATAL ✦ </textPath></text></svg>
  <div id="vg">{"".join(f"<i>{c}</i>" for c in "GIRO")}</div><img id="vlogo" src="assets/img/logo-amarelo.png" alt="Canal GOAT"><div id="vdia"><span>DE NATAL</span></div></div></div></div>'''
cq = 1 / 3  # colcheia da trilha (90 BPM)
for k in range(len(D["vinheta"])): som("foto", k * cq, .28)
T_LOCK = len(D["vinheta"]) * cq
som("impacto", .02, .3); som("whoosh", T_LOCK - .4, .3); som("impacto-epico", T_LOCK, .42); som("swipe", T_LOCK + .32, .26); som("click", T_LOCK + .55, .2)

def figura(h, v):
    pos = f'style="left:{-v["cx"]}px;top:{-v["top"]}px" data-layout-ignore'
    if h != "apre": return f'<img src="assets/heroi/{h}.webp" alt="" {pos}>'
    for x in apre:
        x[3] -= v["clipes"][x[0]]; z, a, b, m = x
        assert 0 <= m and m + b - a <= dur(f"assets/apresentador/{z}.webm") + .01, x
    return "".join(f'<video id="ap{k}" class="clip" src="assets/apresentador/{z}.webm" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-media-start="{m:.3f}" data-track-index="{40 + k}" muted playsinline {pos}></video>' for k, (z, a, b, m) in enumerate(apre))
hh = "".join(f'<div class="heroi" id="h-{h}" style="left:{v["x"]}px;top:{v["y"] + DESCE}px"><div class="hb">{figura(h, v)}</div></div>' for h, v in D["herois"].items() if h in herois)
vozes = "".join(f'<audio id="v{k}" class="clip" src="assets/voz/{v}.mp3" data-start="{t:.3f}" data-duration="{dur(f"assets/voz/{v}.mp3"):.3f}" data-track-index="5" data-volume="0.8"></audio>' for k, (v, t) in enumerate(falas) if not MUDO)
doc = f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script><style>
{open("estilo.css").read()}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<svg width="0" height="0" style="position:absolute"><filter id="borrao" x="-15%" y="-15%" width="130%" height="130%"><feGaussianBlur id="fb" stdDeviation="0 0"/></filter></svg>
<div id="palco"><div id="mundo">
<div id="fundo" class="d"></div>{"".join(circ)}
{neve(34, "tras")}
{"".join(tras)}
{hh}
{"".join(frente)}
{neve(9, "frente")}
{"".join(barras)}
{vin}
</div></div>
{bolas}
<img id="logoB" class="clip logo" data-layout-ignore src="assets/img/logo-branco.png" data-start="{VIN}" data-duration="{DUR - VIN}" data-track-index="3" alt="Canal GOAT" />
<img id="logoP" class="clip logo" data-layout-ignore src="assets/img/logo-preto.png" data-start="{VIN}" data-duration="{DUR - VIN}" data-track-index="7" alt="Canal GOAT" />
{vozes}
<audio id="mus1" class="clip" src="assets/music/trilha.mp3" data-start="0" data-duration="{VIN}" data-media-start="0" data-track-index="10" data-volume="{.6 if MUDO else .26}"></audio>
<audio id="mus2" class="clip" src="assets/music/trilha.mp3" data-start="{VIN}" data-duration="{DUR - VIN}" data-media-start="{VIN}" data-track-index="11" data-volume="{.6 if MUDO else .15}" data-fade-out="1.2"></audio>
{chr(10).join(audios)}
</div>
<script>
const B = {json.dumps(B, ensure_ascii=False)}, BR = {json.dumps(BR)}, HR = {json.dumps(D["herois"])}, VQ = {json.dumps(D["vinheta"])}, CQ = {cq}, TL = {T_LOCK}, VIN = {VIN}, DUR = {DUR};
{open("anima.js").read()}</script></body></html>
'''
open("index.html", "w").write(doc)
for b in B: print(b["id"], f'{b["t"]:.2f}-{b["f"]:.2f}', b["tema"], b["heroi"], [round(k["t"], 2) for k in b["keys"]])
assert all(b["f"] - b["t"] > .6 for b in B)
for x in apre: print("apresentador", x[0], [round(q, 2) for q in x[1:]])
print("ok", DUR, "s,", len(B), "batidas,", len(audios), "efeitos")
