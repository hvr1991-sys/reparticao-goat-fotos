#!/usr/bin/env python3
"""Análise tática de um lance: toca, volta, congela e desenha por cima do vídeo.

  python3 lance.py quadro video.mp4 3.2 quadro.png          quadro com régua, para ler as coordenadas
  python3 lance.py seguir video.mp4 3.2 4.6 X Y [raio] [t,x,y ...]   segue o jogador (X Y = pés)
  python3 lance.py previa roteiro.json                      um quadro de cada parada, para aprovar antes
  python3 lance.py montar roteiro.json                      vídeo final com som

Coordenadas sempre em pixels do vídeo original. Guia completo: TATICA.md
"""
import json, math, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FPS, SR = 30, 48000
cv2.setNumThreads(2)


def erro(m): sys.exit("✗ " + m)
def hexbgr(c):
    c = c.lstrip("#")
    if len(c) != 6: erro(f"cor inválida: #{c}")
    return tuple(int(c[i:i + 2], 16) for i in (4, 2, 0))
def suave(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)
def sai(p): return 1 - (1 - min(1, max(0, p))) ** 3
def fonte(px, nome="Bold"):
    for d in (AQUI, os.path.join(AQUI, "fontes"), os.path.join(AQUI, "../../tools/fontes")):
        f = os.path.join(d, f"BarlowCondensed-{nome}.ttf")
        if os.path.exists(f): return ImageFont.truetype(f, int(px))
    erro("não achei a fonte Barlow Condensed (tools/fontes)")


# ---------- vídeo de origem ----------
def tamanho(v):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), 1) if r.stdout else None
    if im is None: erro(f"não consegui abrir o vídeo: {v}")
    return im.shape[1], im.shape[0]
def duracao(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout or 0)

class Origem:
    """Só o trecho usado, a 30 quadros por segundo constantes, guardado em JPEG na memória."""
    def __init__(s, v, de, ate):
        if not os.path.exists(v): erro(f"vídeo não encontrado: {v}")
        s.w, s.h = tamanho(v); d = duracao(v)
        if ate > d + .05: erro(f"o roteiro pede até {ate:.2f}s, mas o vídeo tem {d:.2f}s")
        if ate - de > 90: erro("use no máximo 90 s de vídeo original por roteiro")
        s.t0 = max(0, math.floor(max(0, de) * FPS) / FPS); s.q = []
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s.t0:.4f}", "-i", v, "-t", f"{ate - s.t0 + .1:.4f}", "-vf", f"fps={FPS}",
                              "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        n = s.w * s.h * 3
        while len(b := p.stdout.read(n)) == n:
            s.q.append(cv2.imencode(".jpg", np.frombuffer(b, np.uint8).reshape(s.h, s.w, 3), [1, 95])[1])
        p.wait(); s.c = {}
        if not s.q: erro("nenhum quadro lido nesse trecho")
    def _i(s, i):
        i = min(len(s.q) - 1, max(0, i))
        if i not in s.c:
            if len(s.c) > 6: s.c.clear()
            s.c[i] = cv2.imdecode(s.q[i], 1)
        return s.c[i]
    def em(s, t, mistura=False):
        x = (t - s.t0) * FPS; i = int(math.floor(x + 1e-6)); f = x - i
        if not mistura: return s._i(int(round(x)))
        return s._i(i) if f < .04 else cv2.addWeighted(s._i(i), 1 - f, s._i(i + 1), f, 0)


# ---------- quadro de saída ----------
class Tela:
    def __init__(s, R, o):
        s.R, s.o, s.fmt, s.modo = R, o, R.get("formato", "16:9"), R.get("enquadra", "faixa")
        if s.fmt not in ("16:9", "9:16"): erro('formato deve ser "16:9" ou "9:16"')
        s.W, s.H = (1920, 1080) if s.fmt == "16:9" else (1080, 1920)
        s.u = 1.0 if s.fmt == "16:9" else 1.12
        s.faixa = s.fmt == "9:16" and s.modo == "faixa"
        s.cx, s.cy, s.cw, s.ch = (0, 440, 1080, int(R.get("altura_faixa", 1060))) if s.faixa else (0, 0, s.W, s.H)
        s.zb = max(s.cw / o.w, s.ch / o.h) * float(R.get("zoom", 1))
        s.cor, s.rival, s.fundo = hexbgr(R.get("cor", "#FFD318")), hexbgr(R.get("rival", "#F5F5F2")), hexbgr(R.get("fundo", "#08080A"))
        s.cache = {}; s.base = np.full((s.H, s.W, 3), s.fundo, np.uint8)
        y, x = np.mgrid[0:s.ch // 4, 0:s.cw // 4].astype(np.float32)
        d = np.hypot((x / (s.cw / 4) - .5) * 1.15, (y / (s.ch / 4) - .5) * 1.15)
        s.vin = cv2.resize((255 * np.clip(1.12 - d * .75, .45, 1)).astype(np.uint8), (s.cw, s.ch))
        s.mt = None
        if s.faixa and R.get("titulo"):
            s.titulo(s.base, R["titulo"]); s.mt = np.any(s.base[:s.cy] != np.array(s.fundo, np.uint8), 2)[..., None]
        s.logo = None
        if R.get("logo"):
            if not os.path.exists(R["logo"]): erro(f"logo não encontrado: {R['logo']}")
            im = Image.open(R["logo"]).convert("RGBA"); im = im.crop(im.getbbox())
            lh = 64 if s.fmt == "16:9" else 84; s.logo = np.array(im.resize((round(im.width * lh / im.height), lh), Image.LANCZOS))
    def titulo(s, img, tt):
        """Até 2 linhas curtas; *palavra* sai na cor de destaque."""
        ls = tt.upper().split("\n")[:2]; px = 140
        limpo = [l.replace("*", "") for l in ls]
        while max(fonte(px).getlength(l) for l in limpo) > 860: px -= 4
        if px < 84: erro("título longo demais: use até 2 linhas de uns 18 caracteres")
        y = 412 - int(px * .98) * len(ls)
        im = Image.fromarray(img[..., ::-1]); d = ImageDraw.Draw(im); f = fonte(px)
        for l, lp in zip(ls, limpo):
            x = (s.W - f.getlength(lp)) / 2
            for i, p in enumerate(l.split("*")):
                d.text((x, y), p, font=f, fill=s.cor[::-1] if i % 2 else (245, 245, 242)); x += f.getlength(p)
            y += int(px * .98)
        img[:] = np.asarray(im)[..., ::-1]
    def camera(s, t, punch=1.0, foco=None):
        """Escala e deslocamento do original para a tela. O foco segue "camera": [[t,x,y],...]."""
        k = s.zb * punch; c = s.R.get("camera"); p = interp(c, t) if c else (foco or (s.o.w / 2, s.o.h / 2))
        hw, hh = s.cw / 2 / k, s.ch / 2 / k
        fx = min(s.o.w - hw, max(hw, p[0])); fy = min(s.o.h - hh, max(hh, p[1]))
        return k, s.cx + s.cw / 2 - fx * k, s.cy + s.ch / 2 - fy * k
    def compor(s, q, cam):
        k, ox, oy = cam
        M = np.float32([[k, 0, ox - s.cx], [0, k, oy - s.cy]])
        return cv2.warpAffine(q, M, (s.cw, s.ch), flags=cv2.INTER_CUBIC if k > 1.02 else cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def interp(pts, t):
    if t <= pts[0][0]: return pts[0][1:3]
    for a, b in zip(pts, pts[1:]):
        if t <= b[0]:
            f = (t - a[0]) / max(1e-6, b[0] - a[0]); return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
    return pts[-1][1:3]
def ponto(d, t, chave="em"):
    if d.get("pontos") and len(d["pontos"][0]) == 3: return interp(d["pontos"], t)
    if chave not in d: erro(f"faltou \"{chave}\" em {d.get('tipo')}")
    return d[chave]


# ---------- desenho ----------
SH = 4; F = 1 << SH
def P(ps): return np.round(np.array(ps, np.float64) * F).astype(np.int32).reshape(-1, 1, 2)

def grama(hsv):
    """Tom do gramado medido na própria imagem: camisa amarela ou verde-limão não vira grama."""
    h, sa = hsv[hsv.shape[0] // 3:, :, 0], hsv[hsv.shape[0] // 3:, :, 1]; v = h[(sa > 60) & (h > 33) & (h < 90)]
    m = float(np.median(v)) if v.size > .15 * h.size else 55.
    return max(33, m - 14), min(95, m + 26)

def mascara_chao(img, cx, cy, rx, ry):
    """Onde é gramado: o desenho fica no chão e passa por trás da perna do jogador."""
    h, w = img.shape[:2]; x0, x1 = max(0, int(cx - rx * 1.5)), min(w, int(cx + rx * 1.5)); y0, y1 = max(0, int(cy - ry * 2.2)), min(h, int(cy + ry * 2.2))
    if x1 - x0 < 8 or y1 - y0 < 8: return None
    a, b = grama(cv2.cvtColor(img[::4, ::4], cv2.COLOR_BGR2HSV)); hsv = cv2.cvtColor(img[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    v = (hsv[..., 0] > a) & (hsv[..., 0] < b) & (hsv[..., 1] > 45) | (hsv[..., 1] < 70) & (hsv[..., 2] > 170)
    if v.mean() < .45: return None
    m = cv2.GaussianBlur((v * 255).astype(np.uint8), (0, 0), 1.6)
    return x0, y0, x1, y1, m

def aplica(img, camada, alfa, chao=None):
    """camada e alfa em uint8; chao limita ao gramado."""
    x, y, w, h = cv2.boundingRect(alfa)
    if not w: return
    a = alfa[y:y + h, x:x + w]
    if chao is not None:
        g = chao[y:y + h, x:x + w]; a = cv2.multiply(a, g, scale=1 / 255)
    a3 = cv2.merge([a] * 3); r = img[y:y + h, x:x + w]
    img[y:y + h, x:x + w] = cv2.add(cv2.multiply(r, 255 - a3, scale=1 / 255), cv2.multiply(camada[y:y + h, x:x + w], a3, scale=1 / 255))

def traco(img, ps, cor, w, alfa=1.0, chao=None, tracejada=False):
    if len(ps) < 2: return
    h, wd = img.shape[:2]; segs = [ps]
    if tracejada:
        segs, at, ac, on = [], [ps[0]], 0, True; pas = (w * 3.2, w * 2.6)
        for a, b in zip(ps, ps[1:]):
            L = math.dist(a, b); n = max(1, int(L / 3))
            for i in range(1, n + 1):
                q = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); ac += L / n
                if on: at.append(q)
                if ac >= pas[0 if on else 1]:
                    if on and len(at) > 1: segs.append(at)
                    on = not on; ac = 0; at = [q]
        if on and len(at) > 1: segs.append(at)
    al = np.zeros((h, wd), np.uint8); cam = np.zeros((h, wd, 3), np.uint8); S = [P(s) for s in segs]
    cv2.polylines(al, S, False, int(150 * alfa), int(w + 6), cv2.LINE_AA, SH)
    nu = np.zeros((h, wd), np.uint8); cv2.polylines(nu, S, False, 255, max(1, int(w)), cv2.LINE_AA, SH)
    cv2.polylines(cam, S, False, cor, int(w + 2), cv2.LINE_AA, SH)
    aplica(img, np.zeros_like(cam), cv2.subtract(al, cv2.convertScaleAbs(nu, alpha=.6)), chao)
    aplica(img, np.full_like(cam, cor), cv2.convertScaleAbs(nu, alpha=alfa), chao)

def curva(a, b, c, n=60):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; L = math.dist(a, b) or 1
    q = (mx + (b[1] - a[1]) / L * L * c, my - (b[0] - a[0]) / L * L * c)
    return [((1 - s) ** 2 * a[0] + 2 * s * (1 - s) * q[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * s * (1 - s) * q[1] + s * s * b[1]) for s in (i / n for i in range(n + 1))]

def desenha(T, img, d, t, tl, cam, limpo):
    """d no tempo t do original; tl = segundos desde que o trecho começou."""
    k, ox, oy = cam[0], cam[1] - T.cx, cam[2] - T.cy; m = lambda p: (p[0] * k + ox, p[1] * k + oy)
    p = (tl - d.get("entra", 0)) / d.get("tempo", .45); tp = d["tipo"]
    if p <= 0 or t < d.get("de_t", -1) or t > d.get("ate_t", 1e9): return
    cor = hexbgr(d["cor"]) if d.get("cor") else (T.rival if d.get("lado") == "rival" else T.cor)
    w = d.get("grossura", 7) * T.u * (1 if T.fmt == "16:9" else .95)
    if tp == "circulo":
        x, y = m(ponto(d, t)); r = d.get("raio", 46) * k; ry = r * d.get("achatado", .36); g = mascara_chao(limpo, x, y, r, ry); ch = None
        if g: ch = np.full(img.shape[:2], 255, np.uint8); ch[g[1]:g[3], g[0]:g[2]] = g[4]
        n = max(3, int(64 * sai(p))); el = [(x + r * math.cos(a), y + ry * math.sin(a)) for a in (math.pi / 2 + 2 * math.pi * i / 64 for i in range(n + 1))]
        if p > .6:
            al = np.zeros(img.shape[:2], np.uint8); cv2.ellipse(al, (int(x * F), int(y * F)), (int(r * F), int(ry * F)), 0, 0, 360, int(70 * suave((p - .6) * 2)), -1, cv2.LINE_AA, SH)
            aplica(img, np.full_like(img, cor), al, ch)
        traco(img, el, cor, w * .8, 1, ch)
    elif tp in ("seta", "linha"):
        a, b = m(d["de"]), m(d["ate"]); ps = curva(a, b, d.get("curva", 0)); n = max(2, int(len(ps) * suave(p))); ps = ps[:n]
        tam = w * 3.4
        if tp == "seta" and p > .15 and len(ps) > 3:
            x1, y1 = ps[-1]; j = -2
            while -j < len(ps) and math.dist(ps[j], ps[-1]) < tam: j -= 1
            x0, y0 = ps[j]; L = math.dist((x0, y0), (x1, y1)) or 1; ux, uy = (x1 - x0) / L, (y1 - y0) / L
            traco(img, ps[:j + 2] if j < -2 else ps, cor, w, 1, None, d.get("tracejada"))
            q = [(x1 + ux * w, y1 + uy * w), (x1 - ux * tam - uy * tam * .62, y1 - uy * tam + ux * tam * .62), (x1 - ux * tam + uy * tam * .62, y1 - uy * tam - ux * tam * .62)]
            cv2.polylines(img, [P(q)], True, (8, 8, 8), 5, cv2.LINE_AA, SH); cv2.fillPoly(img, [P(q)], cor, cv2.LINE_AA, SH)
        else: traco(img, ps, cor, w, 1, None, d.get("tracejada"))
    elif tp == "area":
        q = [m(v) for v in d["pontos"]]; X = [v[0] for v in q]; Y = [v[1] for v in q]
        g = mascara_chao(limpo, (min(X) + max(X)) / 2, (min(Y) + max(Y)) / 2, (max(X) - min(X)) / 2 + 8, (max(Y) - min(Y)) / 2 + 8); ch = None
        if g: ch = np.full(img.shape[:2], 255, np.uint8); ch[g[1]:g[3], g[0]:g[2]] = g[4]
        al = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(al, [P(q)], int(82 * suave(p)), cv2.LINE_AA, SH); aplica(img, np.full_like(img, cor), al, ch)
        traco(img, q + [q[0]], cor, w * .6, suave(p), ch, True)
    elif tp == "rastro":
        ps = [m(interp(d["pontos"], t - i / 60)) for i in range(int(d.get("cauda", .4) * 60), -1, -1) if t - i / 60 >= d["pontos"][0][0]]
        for i in range(1, len(ps)):
            f = i / len(ps); traco(img, ps[i - 1:i + 1], cor, max(2, w * .9 * f), .25 + .65 * f)
        if t <= d["pontos"][-1][0] and ps: cv2.circle(img, (int(ps[-1][0] * F), int(ps[-1][1] * F)), int(max(9, w * 1.7) * F), cor, 3, cv2.LINE_AA, SH)
    elif tp in ("foco", "texto"): pass
    else: erro(f"desenho desconhecido: {tp}")

def cartao(T, d):
    """Texto pronto (RGBA), feito uma vez. Fundo escuro translúcido e filete na cor de quem ele nomeia."""
    ch = (d["texto"], d.get("apoio"), d.get("cor"), d.get("lado"))
    if ch in T.cache: return T.cache[ch]
    e = 1.0 if T.fmt == "16:9" else 1.25
    f1, f2 = fonte(54 * e), fonte(32 * e, "SemiBold"); a, b = d["texto"].upper(), (d.get("apoio") or "").upper()
    lw = max(f1.getlength(a), f2.getlength(b)); mx = 800 if T.fmt == "9:16" else 760
    if lw > mx: erro(f"texto longo demais para ler rápido: \"{d['texto']}\" (encurte)")
    W, H = int(lw + 58 * e), int((112 if b else 78) * e); im = Image.new("RGBA", (W, H), (8, 8, 10, 226)); g = ImageDraw.Draw(im)
    cor = hexbgr(d["cor"]) if d.get("cor") else (T.rival if d.get("lado") == "rival" else T.cor)
    g.rectangle([0, 0, int(8 * e), H], fill=cor[::-1] + (255,)); g.text((int(30 * e), 6 * e), a, font=f1, fill=(245, 245, 242, 255))
    if b: g.text((int(30 * e), 64 * e), b, font=f2, fill=T.cor[::-1] + (255,))
    T.cache[ch] = np.array(im); return T.cache[ch]

def cola(img, rg, x, y, alfa=1.0):
    h, w = rg.shape[:2]; x, y = int(x), int(y); x0, y0 = max(0, x), max(0, y); x1, y1 = min(img.shape[1], x + w), min(img.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = rg[y0 - y:y1 - y, x0 - x:x1 - x]; a = cv2.merge([cv2.convertScaleAbs(s[..., 3], alpha=alfa)] * 3); r = img[y0:y1, x0:x1]
    img[y0:y1, x0:x1] = cv2.add(cv2.multiply(r, 255 - a, scale=1 / 255), cv2.multiply(s[..., 2::-1], a, scale=1 / 255))

def lugar(T, d, tr, cam, w, h, usados, img):
    """Onde o texto não tapa jogador, traço nem outro texto. "em" manda; sem ele, escolhe sozinho."""
    k, ox, oy = cam; m = lambda p: (p[0] * k + ox, p[1] * k + oy); oc = list(usados); alvo = None
    for e in tr.get("desenhos", []):
        if e["tipo"] == "circulo":
            x, y = m(ponto(e, tr["em"])); r = e.get("raio", 46) * k; oc.append((x - r * 1.1, y - r * 4.2, x + r * 1.1, y + r * .5)); alvo = alvo or (x, y)
        elif e["tipo"] in ("seta", "linha"): oc += [(x - 16, y - 16, x + 16, y + 16) for x, y in curva(m(e["de"]), m(e["ate"]), e.get("curva", 0), 24)]
        elif e["tipo"] == "area":
            q = [m(v) for v in e["pontos"]]; oc.append((min(v[0] for v in q), min(v[1] for v in q), max(v[0] for v in q), max(v[1] for v in q)))
    for p in tr.get("proteger", []):
        x, y = m(p[:2]); r = (p[2] if len(p) > 2 else 60) * k; oc.append((x - r, y - r, x + r, y + r))
    bate = lambda x, y: sum(max(0, min(x + w, b[2]) - max(x, b[0])) * max(0, min(y + h, b[3]) - max(y, b[1])) for b in oc)
    if d.get("em"):
        x, y = m(d["em"])
        if bate(x, y): print(f"! \"{d['texto']}\" encosta num jogador ou traço: mude o \"em\" ou tire para o lugar automático")
        return x, y
    alvo = alvo or (T.W / 2, T.H / 2); mx, y0, y1 = (70, 60, T.H - 130) if T.fmt == "16:9" else (60, T.cy + 30 if T.faixa else 300, 1250)
    # gente = o que não é verde; linha branca fina some na abertura
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV); a, b = grama(hsv[max(0, T.cy):T.cy + T.ch:4, ::4]); g = ((hsv[..., 0] < a) | (hsv[..., 0] > b) | (hsv[..., 1] < 45)).astype(np.uint8)
    g = cv2.dilate(cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) * (g.mean(1) <= .6)[:, None].astype(np.uint8), np.ones((21, 21), np.uint8))
    n = int(46 * cam[0]); g = cv2.dilate(g, np.ones((n, 1), np.uint8), anchor=(0, 0))   # linhas de arquibancada ficam livres; folga para cima: a cabeça nunca fica coberta
    I = cv2.integral(g)
    gente = lambda x, y: int(I[y + h, x + w] - I[y, x + w] - I[y + h, x] + I[y, x])
    op = [(bate(x, y) * 10 + gente(x, y) * 3 + math.dist((x + w / 2, y + h / 2), alvo), x, y) for x in range(mx, int(T.W - mx - w) + 1, 30) for y in range(y0, int(y1 - h) + 1, 24)]
    x, y = min(op)[1:]
    if gente(x, y) > 40: print(f"! não há lugar limpo para \"{d['texto']}\": encurte o texto, mude câmera ou zoom e olhe a prévia")
    return x, y


# ---------- roteiro ----------
def ler(arq):
    try: R = json.load(open(arq, encoding="utf-8"))
    except (OSError, ValueError) as e: erro(f"roteiro inválido: {e}")
    b = os.path.dirname(os.path.abspath(arq)); 
    for c in ("video", "saida", "logo", "narracao"):
        if R.get(c): R[c] = os.path.join(b, R[c])
    if not R.get("video") or not R.get("trechos"): erro('o roteiro precisa de "video" e "trechos"')
    R.setdefault("saida", os.path.join(b, "analise.mp4")); ts = []
    for i, x in enumerate(R["trechos"], 1):
        tp = x.get("tipo"); n = f"trecho {i} ({tp})"
        for e in x.get("desenhos", []):
            if e.get("tipo") not in ("circulo", "seta", "linha", "area", "rastro", "foco", "texto"): erro(f"{n}: desenho desconhecido: {e.get('tipo')}")
            fal = [c for c in {"seta": ("de", "ate"), "linha": ("de", "ate"), "area": ("pontos",), "rastro": ("pontos",), "texto": ("texto",)}.get(e["tipo"], ()) if c not in e]
            if e["tipo"] in ("circulo", "foco") and not (e.get("em") or e.get("pontos")): fal = ["em"]
            if fal: erro(f"{n}: faltou \"{fal[0]}\" em {e['tipo']}")
        try:
            if tp == "toca":
                if x["ate"] <= x["de"]: erro(f"{n}: \"ate\" precisa ser depois de \"de\"")
                x["_d"] = (x["ate"] - x["de"]) / x.get("vel", 1); ts += [x["de"], x["ate"]]
            elif tp == "volta":
                if x["ate"] >= x["de"]: erro(f"{n}: a volta vai de um tempo maior para um menor")
                x["_d"] = x.get("dur", .6); ts += [x["de"], x["ate"]]
            elif tp == "congela": x["_d"] = x.get("dur", 2.2); ts.append(x["em"])
            else: erro(f"{n}: tipo deve ser toca, volta ou congela")
        except KeyError as e: erro(f"{n}: faltou {e}")
        x["_n"] = max(1, round(x["_d"] * FPS))
    R["_de"], R["_ate"] = min(ts), max(ts); return R

def quadro(T, x, i):
    """Quadro i do trecho x."""
    tl = i / FPS; tp = x["tipo"]; f = i / max(1, x["_n"] - 1)
    foc = next((ponto(e, x.get("em", 0)) for e in x.get("desenhos", []) if e["tipo"] in ("circulo", "foco")), None) if T.fmt == "9:16" else None
    if tp == "toca": t = x["de"] + tl * x.get("vel", 1); cam = T.camera(t, 1, foc); q = T.o.em(t, x.get("vel", 1) != 1)
    elif tp == "volta": t = x["de"] + (x["ate"] - x["de"]) * suave(f); cam = T.camera(t, 1, foc); q = T.o.em(t)
    else: t = x["em"]; cam = T.camera(t, 1 + .035 * (1 - sai(tl / .35)) + .012 * f, foc); q = T.o.em(t)
    v = T.compor(q, cam)
    if tp == "volta":
        v = np.roll(v, int(11 * math.sin(i * 2.3)), 1)
        for j in range(4):
            y = int((j * .27 + f * 1.6) % 1 * T.ch); v[y:y + 7] = cv2.addWeighted(v[y:y + 7], .5, np.full_like(v[y:y + 7], 235), .5, 0)
        c = (T.cw // 2, T.ch // 2); s = int(46 * T.u)
        for dx in (-s, s // 4): cv2.fillPoly(v, [P([(c[0] + dx, c[1]), (c[0] + dx + s, c[1] - s * .8), (c[0] + dx + s, c[1] + s * .8)])], (242, 245, 245), cv2.LINE_AA, SH)
    limpo = v
    if tp == "congela":
        a = suave(tl / .3); g = cv2.cvtColor(cv2.cvtColor(v, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); v = cv2.addWeighted(v, 1 - .4 * a, g, .4 * a, 0)
        fo = next((e for e in x.get("desenhos", []) if e["tipo"] == "foco"), None)
        if fo:
            k = cam[0]; p = ponto(fo, t); mk = np.zeros((T.ch // 4, T.cw // 4), np.uint8); r = fo.get("raio", 260) * k / 4
            cv2.ellipse(mk, (int((p[0] * k + cam[1] - T.cx) / 4), int((p[1] * k + cam[2] - T.cy) / 4)), (int(r), int(r * .8)), 0, 0, 360, 255, -1)
            mk = cv2.resize(cv2.GaussianBlur(mk, (0, 0), r * .22 + 1), (T.cw, T.ch)); mk = cv2.addWeighted(mk, .58, np.full_like(mk, 107), 1, 0)
            v = cv2.addWeighted(v, 1 - a, cv2.multiply(v, cv2.merge([mk] * 3), scale=1 / 255), a, 0)
        else: v = cv2.addWeighted(v, 1 - a, cv2.multiply(v, cv2.merge([T.vin] * 3), scale=1 / 255), a, 0)
    for o in ("area", "circulo", "linha", "seta", "rastro"):
        for e in x.get("desenhos", []):
            if e["tipo"] == o: desenha(T, v, e, t, tl, cam, limpo)
    if tp == "congela" and tl < .13: v = cv2.addWeighted(v, 1, np.full_like(v, 255), .5 * (1 - tl / .13), 0)
    if T.faixa:   # fundo: o próprio lance, desfocado e bem escuro
        p = cv2.resize(v, (320, round(320 * T.ch / T.cw)), interpolation=cv2.INTER_AREA); n = p.shape[0]; m = round(n * T.W / T.H); p = p[:, (320 - m) // 2:(320 + m) // 2]
        q = cv2.resize(cv2.convertScaleAbs(cv2.GaussianBlur(p, (0, 0), 14), alpha=.26), (T.W, T.H), interpolation=cv2.INTER_CUBIC)
        if T.mt is not None: q[:T.cy] = np.where(T.mt, np.maximum(T.base[:T.cy], q[:T.cy]), q[:T.cy])
        q[T.cy:T.cy + T.ch, T.cx:T.cx + T.cw] = v; q[T.cy - 5:T.cy] = T.cor
    else: q = v
    us = []; cq = None
    if any(e["tipo"] == "texto" for e in x.get("desenhos", [])): cq = np.zeros_like(q); cq[T.cy:T.cy + T.ch, T.cx:T.cx + T.cw] = limpo
    for e in x.get("desenhos", []):
        if e["tipo"] != "texto": continue
        if tp != "congela" and not e.get("em"): erro("texto fora do congelamento precisa de \"em\"")
        p = (tl - e.get("entra", .5)) / .28; c = cartao(T, e); h, w = c.shape[:2]
        ck = id(e)
        if ck not in T.cache:
            T.cache[ck] = lugar(T, e, {**x, "em": x.get("em", x.get("de"))}, T.camera(t, 1.012, foc), w, h, us, cq)
        px, py = T.cache[ck]
        us.append((px, py, px + w, py + h))
        if p > 0: n = max(1, int(w * sai(p))); cola(q, c[:, :n], px, py)
    if x.get("cronometro") is not None and tp != "volta":
        s = f"{max(0, min(t, x.get('para', 1e9)) - x['cronometro']):.2f}".replace(".", ",") + " s"
        ck = ("cr", s); f1 = fonte(76)
        if ck not in T.cache:
            im = Image.new("RGBA", (250, 96), (8, 8, 10, 226)); g = ImageDraw.Draw(im); g.text((125, 46), s, font=f1, fill=T.cor[::-1] + (255,), anchor="mm"); T.cache[ck] = np.array(im)
        cola(q, T.cache[ck], 60 if T.faixa else 70, T.cy + 30 if T.faixa else 60 if T.fmt == "16:9" else 300)
    if T.logo is not None: cola(q, T.logo, (T.W - T.logo.shape[1]) / 2 if T.fmt == "9:16" else T.W - T.logo.shape[1] - 60, T.cy + T.ch + 50 if T.faixa else 48 if T.fmt == "16:9" else 180)
    return q


# ---------- som ----------
def pcm(arq, de=None, d=None):
    c = ["ffmpeg", "-v", "error"] + (["-ss", f"{de:.4f}"] if de else []) + ["-i", arq] + (["-t", f"{d:.4f}"] if d else []) + ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def abafa(a, hz):
    n = len(a); X = np.fft.rfft(a, axis=0); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(X * (1 / np.sqrt(1 + (f / hz) ** 4))[:, None], n, axis=0).astype(np.float32)
def efeito(k):
    r = np.random.default_rng(7)
    def ruido(d, a, b):
        n = int(d * SR); X = np.fft.rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X[(f < a) | (f > b)] = 0; y = np.fft.irfft(X, n); return y / np.abs(y).max()
    if k == "para":
        t = np.arange(int(.42 * SR)) / SR; y = .75 * np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 22)))) * np.exp(-t * 9)
        c = ruido(.03, 1800, 9000) * np.hanning(int(.03 * SR)); y[:len(c)] += .35 * c; y[int(.055 * SR):int(.055 * SR) + len(c)] += .25 * c; return y
    if k == "volta": y = ruido(.6, 300, 5200); t = np.linspace(0, 1, len(y)); return .3 * y * np.sin(np.pi * t) ** 1.2 * (1 + .35 * np.sin(2 * np.pi * 34 * t))
    if k == "caneta": y = ruido(.4, 2200, 4600); t = np.linspace(0, 1, len(y)); return .11 * y * np.sin(np.pi * t) ** .6 * (.7 + .3 * np.sin(2 * np.pi * 21 * t))
    t = np.arange(int(.05 * SR)) / SR; return .16 * np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 110)

def volume(a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", a, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r[r.rindex("I:") + 2:].split()[0])

def som(R, dest):
    tot = sum(x["_n"] for x in R["trechos"]); N = round(tot / FPS * SR); y = np.zeros((N + SR, 2), np.float32)
    t0 = R["_de"]; a = pcm(R["video"], t0, R["_ate"] - t0 + .1); tem = len(a) > SR // 4
    if tem:
        baixo = abafa(a, 420); fd = int(.02 * SR)
    def poe(s, w, g=1.0): i = round(s * SR); w = np.asarray(w, np.float32); w = w[:, None] if w.ndim == 1 else w; n = min(len(w), len(y) - i); y[i:i + n] += g * w[:n]
    ini = 0
    for x in R["trechos"]:
        d = x["_n"] / FPS; n = round(d * SR)
        if tem:
            if x["tipo"] == "toca" and x.get("vel", 1) == 1: w = a[round((x["de"] - t0) * SR):][:n].copy()
            elif x["tipo"] == "volta": w = a[round((x["ate"] - t0) * SR):round((x["de"] - t0) * SR)][::-1]; w = w[::max(1, len(w) // n)][:n] * .3
            else:
                c = round((x.get("em", x.get("de")) - t0) * SR); b = baixo[max(0, c - SR):c + SR]; b = np.concatenate([b, b[::-1]]); w = np.tile(b, (n // max(1, len(b)) + 1, 1))[:n] * .55
            m = min(fd, len(w) // 2)
            if m: r = np.linspace(0, 1, m)[:, None]; w[:m] *= r; w[-m:] *= r[::-1]
            poe(ini, w)
        if x["tipo"] == "congela": poe(ini, efeito("para"))
        if x["tipo"] == "volta": poe(ini, efeito("volta"))
        for e in x.get("desenhos", []):
            q = ini + e.get("entra", .5 if e["tipo"] == "texto" else 0)
            if e["tipo"] in ("circulo", "seta", "linha", "area") and x["tipo"] == "congela": poe(q, efeito("caneta"))
            if e["tipo"] == "texto": poe(q, efeito("tique"))
        ini += d
    if R.get("narracao"):
        if not os.path.exists(R["narracao"]): erro(f"narração não encontrada: {R['narracao']}")
        v = pcm(R["narracao"]); s = R.get("narracao_em", 0)
        if s + len(v) / SR > tot / FPS + .05: erro(f"a narração termina em {s + len(v) / SR:.1f}s e o vídeo tem {tot / FPS:.1f}s: aumente os congelamentos")
        env = np.convolve(np.abs(v[:, 0]) > .01, np.ones(2400) / 2400, "same"); env = np.convolve(np.clip(env * 4, 0, 1), np.ones(4800) / 4800, "same"); i = round(s * SR); y[i:i + len(v)] *= (1 - .72 * env)[:, None]; poe(s, v)
    y = y[:N]; m = np.abs(y).max()
    if m < 1e-4: return None
    y *= .8 / m; wav = dest + ".wav"
    p = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "acompressor=threshold=-16dB:ratio=3:attack=6:release=160,alimiter=limit=0.9", wav], input=y.tobytes())
    g = -14 - volume(wav); fin = dest + ".m.wav"
    for _ in range(4):   # o limitador come um pouco do volume: mede de novo e compensa
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:level=false", "-ar", str(SR), fin], check=True)
        f = -14 - volume(fin)
        if abs(f) < .3: break
        g += f * 1.2
    os.remove(wav); return fin


# ---------- comandos ----------
def abre(arq):
    R = ler(arq); return R, Tela(R, Origem(R["video"], R["_de"], R["_ate"]))
def montar(arq):
    R, T = abre(arq); tot = sum(x["_n"] for x in R["trechos"]); s = R["saida"]
    if os.path.abspath(s) == os.path.abspath(R["video"]): erro("a saída não pode ser o próprio vídeo original")
    for x in R["trechos"]:
        if x["tipo"] == "congela" and any(e["tipo"] == "texto" for e in x.get("desenhos", [])) and x["_d"] < 1.8: print(f"! congelamento em {x['em']}s dura {x['_d']}s: pouco para ler (use 1,8 a 2,4)")
    a = som(R, s); c = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{T.W}x{T.H}", "-r", str(FPS), "-i", "-"] + (["-i", a, "-c:a", "aac", "-b:a", "192k"] if a else [])
    p = subprocess.Popen(c + ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", s], stdin=subprocess.PIPE)
    for x in R["trechos"]:
        for i in range(x["_n"]): p.stdin.write(quadro(T, x, i).tobytes())
    p.stdin.close()
    if p.wait(): erro("o ffmpeg falhou ao gravar")
    if a: os.remove(a)
    print(f"✓ {s} · {tot / FPS:.1f}s · {T.W}×{T.H}" + ("" if a else " · sem som (o original não tem áudio)"))
def previa(arq):
    R, T = abre(arq); q = [quadro(T, x, x["_n"] - 1 if x["tipo"] == "congela" else x["_n"] // 2) for x in R["trechos"]]
    e = 640 if T.fmt == "16:9" else 360; q = [cv2.resize(v, (e, round(e * T.H / T.W)), interpolation=cv2.INTER_AREA) for v in q]; col = 3 if T.fmt == "16:9" else 5
    while len(q) % col: q.append(np.zeros_like(q[0]))
    s = os.path.splitext(R["saida"])[0] + "-previa.jpg"; cv2.imwrite(s, np.vstack([np.hstack(q[i:i + col]) for i in range(0, len(q), col)]), [1, 90]); print("✓", s)
def regua(v, t, dest):
    o = Origem(v, t, t); q = o.em(t).copy(); p = 100
    for x in range(0, o.w, p): cv2.line(q, (x, 0), (x, o.h), (255, 255, 255) if x % 500 == 0 else (170, 170, 170), 1); cv2.putText(q, str(x), (x + 3, 16), 0, .5, (24, 211, 255), 1, cv2.LINE_AA)
    for y in range(0, o.h, p): cv2.line(q, (0, y), (o.w, y), (255, 255, 255) if y % 500 == 0 else (170, 170, 170), 1); cv2.putText(q, str(y), (3, y + 16), 0, .5, (24, 211, 255), 1, cv2.LINE_AA)
    cv2.imwrite(dest, q); print(f"✓ {dest} · {o.w}×{o.h}")
def anda(o, i0, i1, x, y, r):
    """Segue de i0 até i1 (para frente ou para trás). Devolve {quadro: (x, y, confiança)}."""
    H, W = o.h, o.w; bx = lambda px, py: (int(px - r), int(py - 2.6 * r), int(px + r), int(py + .3 * r)); a = bx(x, y); g = o._i(i0)
    if a[0] < 0 or a[1] < 0 or a[2] > W or a[3] > H: erro("jogador perto demais da borda: diminua o raio")
    m = g[a[1]:a[3], a[0]:a[2]].astype(np.float32); hh, ww = m.shape[:2]
    # camisa: miolo da caixa, em cor, para não trocar por outro time nem por gramado
    cam = lambda z: cv2.cvtColor(np.uint8([[np.median(z[int(hh * .38):int(hh * .58), int(ww * .36):int(ww * .64)].reshape(-1, 3), 0)]]), cv2.COLOR_BGR2LAB)[0, 0].astype(float)
    c0 = cam(m.astype(np.uint8)); px, py, vx, vy = x, y, 0., 0.; R = {i0: (x, y, 1.)}; per = 0; st = 1 if i1 >= i0 else -1
    for i in range(i0 + st, i1 + st, st):
        q = o._i(i); b = bx(px + vx, py + vy); j = int(max(18, r * .8) + per * 3); X0, Y0, X1, Y1 = max(0, b[0] - j), max(0, b[1] - j), min(W, b[2] + j), min(H, b[3] + j); z = q[Y0:Y1, X0:X1]
        if z.shape[0] < hh or z.shape[1] < ww: break
        c = cv2.matchTemplate(z, m.astype(np.uint8), cv2.TM_CCOEFF_NORMED); ok = False
        for _ in range(4):
            _, n, _, (mx, my) = cv2.minMaxLoc(c)
            if n < .5: break
            z2 = z[my:my + hh, mx:mx + ww]
            if np.linalg.norm(cam(z2)[1:] - c0[1:]) < 22: ok = True; break
            cv2.circle(c, (mx, my), max(4, int(r * .3)), -1, -1)
        if ok:
            nx, ny = X0 + mx + (px - int(px)) + r, Y0 + my + int(2.6 * r); f = 1 / (per + 1); vx, vy = .6 * vx + .4 * (nx - px) * f, .6 * vy + .4 * (ny - py) * f; px, py = nx, ny; per = 0
            if n > .72: m = .85 * m + .15 * z2
        else: per += 1; px += vx; py += vy
        R[i] = (px, py, n if ok else 0.)
    return R

def seguir(v, de, ate, x, y, r=40, *fixos):
    """fixos = "t,x,y" lidos na régua. Com eles o caminho é costurado dos dois lados e fica preso nesses pontos."""
    o = Origem(v, de, ate); q = lambda t: round((t - o.t0) * FPS); r = int(r); n = min(len(o.q) - 1, q(ate))
    K = [(q(de), x, y)] + sorted((min(n, q(a)), b, c) for a, b, c in fixos); C = {}
    for a, b in zip(K, K[1:]):
        f, t = anda(o, a[0], b[0], a[1], a[2], r), anda(o, b[0], a[0], b[1], b[2], r)
        for i in range(a[0], b[0] + 1):
            p = (i - a[0]) / max(1, b[0] - a[0]); A, B = f.get(i), t.get(i); ret = (a[1] + (b[1] - a[1]) * p, a[2] + (b[2] - a[2]) * p, .3)
            if A and B and math.dist(A[:2], B[:2]) < r * .8: C[i] = (A[0] * (1 - p) + B[0] * p, A[1] * (1 - p) + B[1] * p, max(A[2], B[2]))
            else:   # os dois lados discordam: fica com o que chega mais perto do outro ponto fixo
                ea = math.dist(f[b[0]][:2], b[1:]) if b[0] in f else 1e9; eb = math.dist(t[a[0]][:2], a[1:]) if a[0] in t else 1e9
                e = min(ea, eb); C[i] = ret if e > r * 1.5 or not (A if ea <= eb else B) else (A if ea <= eb else B)
    if K[-1][0] < n: C.update(anda(o, K[-1][0], n, K[-1][1], K[-1][2], r))
    I = sorted(C); X = np.array([C[i] for i in I]); kv = np.array([1, 2, 1]) / 4
    if len(I) > 4: X[1:-1, 0] = np.convolve(X[:, 0], kv, "valid"); X[1:-1, 1] = np.convolve(X[:, 1], kv, "valid")
    ps = [[round(o.t0 + i / FPS, 3), round(a), round(b)] for i, (a, b, _) in zip(I, X) if (i - I[0]) % 2 == 0 or i == I[-1]]
    fr = [i for i, c in zip(I, X[:, 2]) if c < .5]; pas = max(1, len(I) // 12); fol = []
    for i, (a, b, c) in list(zip(I, X))[::pas]:
        k = o._i(i).copy(); cv2.ellipse(k, (int(a), int(b)), (r, int(r * .36)), 0, 0, 360, (24, 211, 255) if c >= .5 else (60, 60, 255), 4, cv2.LINE_AA)
        cx, cy = int(min(o.w - 240, max(240, a))), int(min(o.h - 180, max(180, b - r))); k = k[cy - 180:cy + 180, cx - 240:cx + 240].copy(); cv2.putText(k, f"{o.t0 + i / FPS:.2f}s", (10, 30), 0, .9, (255, 255, 255), 2, cv2.LINE_AA); fol.append(k)
    while len(fol) % 4: fol.append(np.zeros((360, 480, 3), np.uint8))
    s = os.path.splitext(v)[0] + "-seguir.jpg"; cv2.imwrite(s, np.vstack([np.hstack(fol[i:i + 4]) for i in range(0, len(fol), 4)])); print(json.dumps({"pontos": ps}))
    print(f"confira: {s}", file=sys.stderr)
    if fr: print(f"! incerto entre {o.t0 + fr[0] / FPS:.2f}s e {o.t0 + fr[-1] / FPS:.2f}s ({len(fr)} quadros): leia a posição nesse intervalo com \"quadro\" e passe como \"t,x,y\" no fim do comando", file=sys.stderr)

if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[0] == "montar": montar(a[1])
        elif a[0] == "previa": previa(a[1])
        elif a[0] == "quadro": regua(a[1], float(a[2]), a[3])
        elif a[0] == "seguir": n = [c for c in a[2:] if "," not in c]; seguir(a[1], *map(float, n[:4]), float(n[4]) if len(n) > 4 else 40, *[tuple(map(float, c.split(","))) for c in a[2:] if "," in c])
        else: raise IndexError
    except IndexError: sys.exit(__doc__)
