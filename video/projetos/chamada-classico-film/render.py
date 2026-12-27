#!/usr/bin/env python3
"""Chamada do clássico: render.py <pasta de trabalho> [--quadro n,n,... folha.jpg | --planos A,B]
Pasta de trabalho: v/*.mp4 (lances, ver CREDITOS.md) e mt/*.npy (recortes de matte.py)."""
import sys, os, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
AQ = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(AQ + '/../../..'); T = sys.argv[1]
W, H, FPS = 1080, 1920, 30
B = 60 / 161                                   # batida da trilha
AM, AZ, BR = (255, 211, 24), (45, 125, 255), (255, 255, 255)
FOTOS = RAIZ + '/fotos/'
FT = dict(neves='59d45235-d7f1-460f-a1fa-b72e50df8038-j127/1.png', heart='7d5fd9a3-6b76-4ead-bbc6-130b55d86e8f-j152/1.png',
          beijo='ec381e49-a954-48b3-ae85-88935c63eae8-j83/3.png', wat='ec381e49-a954-48b3-ae85-88935c63eae8-j83/1.png',
          poster='01737ba0-b68b-415a-b542-779f132a0f88-j44/1.png')
fr = lambda b: round(b * B * FPS)
def lerp(a, b, u): return a + (b - a) * u
def cl(u): return min(1., max(0., u))
def ss(u): u = cl(u); return u * u * (3 - 2 * u)
def eo(u): return 1 - (1 - cl(u)) ** 4
def kf(ks, t):
    """interpolação suave (Catmull-Rom monotônica simples) de [(t, a, b, ...)]"""
    t = min(max(t, ks[0][0]), ks[-1][0]); ts = np.array([k[0] for k in ks], float)
    from scipy.interpolate import PchipInterpolator
    return [float(PchipInterpolator(ts, [k[i] for k in ks])(t)) if len(ks) > 1 else k[i] for i in range(1, len(ks[0]))]

# ---------- fontes de imagem
@functools.lru_cache(1)
def clipe(n, a, d, sw=0):
    f = f'{T}/v/{n}.mp4'
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().split(','))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-ss', str(a), '-t', str(d), '-i', f, '-vf', 'fps=50,scale=out_color_matrix=bt601:out_range=tv', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h * 3 // 2, w)
WM = dict(g990=(1144, 372, 86), g991=(1144, 372, 86), dz=(951, 308, 72))
def quadro(n, a, d, t):
    c = clipe(n, a, d); i = min(c.shape[0] - 1, max(0, int(round((t - a) * 50)))); im = cv2.cvtColor(c[i], cv2.COLOR_YUV2RGB_I420)
    if n in WM:                                  # tira o escudo gravado pelo clube no canto (a mosca GOAT entra no lugar)
        x, y, r = WM[n]; im = im.copy(); q = im[y - 120:y + 120, x - 120:min(im.shape[1], x + 120)]
        p = cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); m = np.zeros(p.shape[:2], np.uint8); cv2.circle(m, (60, 60), r // 2 + 2, 255, -1)
        z = cv2.resize(cv2.inpaint(np.ascontiguousarray(p), m, 4, cv2.INPAINT_TELEA), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_CUBIC)
        a_ = np.zeros(q.shape[:2], np.float32); cv2.circle(a_, (120, 120), r + 3, 1., -1); a_ = cv2.GaussianBlur(a_, (0, 0), 2)[..., None]
        im[y - 120:y + 120, x - 120:min(im.shape[1], x + 120)] = (q * (1 - a_) + z * a_).astype(np.uint8)
    return im
@functools.lru_cache(8)
def foto(n): return cv2.cvtColor(cv2.imread(FOTOS + FT[n]), cv2.COLOR_BGR2RGB)
@functools.lru_cache(8)
def camadas(n):
    """foto -> (fundo sem a pessoa, desfocado; rgba da pessoa)"""
    if n == 'marti':                             # recorte já pronto sobre o fundo azul desfocado do estádio do Al Hilal
        c = np.array(Image.open(AQ + '/assets/img/marti.webp').convert('RGBA')); g = np.zeros((1080, 1920, 4), np.uint8); g[:, 430:430 + c.shape[1]] = c[:1080]; return camadas('wat')[0], g
    im = foto(n); a = np.load(f'{T}/mt/{n}.npy')[0]; m = cv2.dilate((a > 20).astype(np.uint8) * 255, np.ones((31, 31)))
    p = cv2.resize(im, None, fx=.2, fy=.2, interpolation=cv2.INTER_AREA); pm = cv2.resize(m, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_NEAREST)
    bg = cv2.resize(cv2.GaussianBlur(cv2.inpaint(p, pm, 5, cv2.INPAINT_TELEA), (0, 0), 3), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC)
    a = cv2.erode(a, np.ones((3, 3))); return bg, np.dstack([im, a])

# ---------- câmera
def mat(sh, cx, cy, z, rot=0, dx=0, dy=0):
    h, w = sh[:2]; s = max(W / w, H / h) * z
    M = cv2.getRotationMatrix2D((cx * w, cy * h), rot, s); M[0, 2] += W / 2 - cx * w + dx; M[1, 2] += H / 2 - cy * h + dy; return M
def prende(sh, cx, cy, z, rot=0):
    """não deixa a câmera sair da imagem"""
    h, w = sh[:2]; s = max(W / w, H / h) * z; r = abs(np.radians(rot)); mx = (W / 2 * np.cos(r) + H / 2 * np.sin(r)) / s / w; my = (H / 2 * np.cos(r) + W / 2 * np.sin(r)) / s / h
    return (min(max(cx, mx), 1 - mx) if mx < .5 else .5), (min(max(cy, my), 1 - my) if my < .5 else .5)
def mao(t, k=1., s=0):
    """câmera na mão: deslocamento e giro pequenos e contínuos"""
    return (k * (9 * np.sin(t * 5.1 + s) + 6 * np.sin(t * 8.7 + 1.3 + s)), k * (8 * np.sin(t * 4.3 + .7 + s) + 6 * np.sin(t * 9.9 + s)), k * .35 * np.sin(t * 3.7 + s))
def olha(im, cam, t, dt=1 / FPS, k=1., n=5, s=0):
    """cam(t)->(cx,cy,z,rot); borrão de movimento quando a câmera corre"""
    def M(tt):
        cx, cy, z, r = cam(tt); dx, dy, dr = mao(tt, k, s); z = max(z, 1.03); r += dr
        cx, cy = prende(im.shape, cx, cy, z, r); h, w = im.shape[:2]; e = max(W / w, H / h) * z
        cx, cy = prende(im.shape, cx - dx / e / w, cy - dy / e / h, z, r); return mat(im.shape, cx, cy, z, r)
    M0, M1 = M(t), M(t + dt * .5); v = np.abs(M1 @ [im.shape[1] / 2, im.shape[0] / 2, 1] - M0 @ [im.shape[1] / 2, im.shape[0] / 2, 1]).max()
    N = 1 if v < 5 else min(9, 2 + int(v / 9)); ac = np.zeros((H, W, 3), np.float32)
    for i in range(N): ac += cv2.warpAffine(im, M(t + dt * .5 * i / N), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return ac / N
def pessoa(n, t, cam, zf=1.06, k=1., luz=1., desce=0):
    """foto com profundidade: a pessoa anda mais que o fundo"""
    bg, fg = camadas(n); base = olha(bg, lambda u: (lambda c: (c[0], c[1], c[2], c[3]))(cam(u)), t, k=k * .5) * .8
    cx, cy, z, r = cam(t); dx, dy, dr = mao(t, k); cx, cy = prende(fg.shape, cx, cy, z, r)
    M = mat(fg.shape, cx, cy, z * zf, r + dr, dx, dy + H * (zf - 1) / 2 + desce)
    f = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); return base, f[..., :3].astype(np.float32) * luz, f[..., 3:].astype(np.float32) / 255

# ---------- texto
@functools.lru_cache(64)
def fonte(s): return ImageFont.truetype(AQ + '/assets/fonts/BarlowCondensed-Bold.ttf', s)
@functools.lru_cache(200)
def letra(txt, tam, cor=BR, esp=0):
    f = fonte(tam); a = f.getmetrics(); w = int(sum(f.getlength(c) + esp for c in txt) if esp else f.getlength(txt)) + 12
    im = Image.new('RGBA', (w, a[0] + a[1] + 8), cor + (0,)); d = ImageDraw.Draw(im); x = 6
    if esp:
        for c in txt: d.text((x, 4), c, font=f, fill=cor + (255,)); x += f.getlength(c) + esp
    else: d.text((x, 4), txt, font=f, fill=cor + (255,))
    b = im.getbbox(); return np.array(im.crop((0, b[1], w, b[3])))
def cabe(txt, larg, maxt=900):
    return min(maxt, int(200 * larg / fonte(200).getlength(txt)))
def cola(q, s, x, y, op=1., centro=True, esc=1., blur=0, mult=None):
    """cola rgba em q (float), centro em x,y"""
    if op <= 0: return q
    if esc != 1: s = cv2.resize(s, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC)
    if blur:
        p = int(blur * 2.5) + 2; s = cv2.copyMakeBorder(s, p if isinstance(blur, (int, float)) else 0, p, p, p, cv2.BORDER_CONSTANT, value=tuple(int(v) for v in s[..., :3].reshape(-1, 3).max(0)) + (0,)); s = cv2.GaussianBlur(s, (0, 0), blur)
    h, w = s.shape[:2]; x0, y0 = (int(round(x - w / 2)), int(round(y - h / 2))) if centro else (int(round(x)), int(round(y)))
    a0, b0, a1, b1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a1 <= a0 or b1 <= b0: return q
    c = s[b0 - y0:b1 - y0, a0 - x0:a1 - x0].astype(np.float32); al = c[..., 3:] / 255 * op
    if mult is not None: al = al * mult[b0:b1, a0:a1]
    q[b0:b1, a0:a1] = q[b0:b1, a0:a1] * (1 - al) + c[..., :3] * al; return q
def contador(q, n, uni, time, x, y, u, cor):
    """número que sobe perto da bola, como na referência"""
    v = str(int(round(n * eo(u / .6)))); op = cl(u * 8); esc = np.exp(-(((xx - x) / 470) ** 2 + ((yy - y + 85) / 230) ** 2) ** 1.5)[..., None]; q = q * (1 - .62 * op * esc); s = letra(v, 210); q = cola(q, letra(time, 84, cor, 3), x, y - 135, op)
    a = letra(uni, 112); tot = s.shape[1] + 18 + a.shape[1]; k = eo((u - .38) / .25); x0 = x - lerp(s.shape[1], tot, k) / 2
    sombra = letra(v, 210, (0, 0, 0)); q = cola(q, sombra, x0 + 4, y - 72 + 6, op * .5, False, blur=0)
    q = cola(q, s, x0, y - 72, op, False); return cola(q, a, x0 + s.shape[1] + 18 + (1 - k) * 260, y - 72 + s.shape[0] - a.shape[0] + 2, k, False) if k > 0 else q

# ---------- luz e transições
_g = np.random.default_rng(7); GRAO = [cv2.resize(_g.normal(0, 1, (H // 2 + 40, W // 2 + 40)).astype(np.float32), None, fx=2, fy=2) for _ in range(4)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIN = (1 - .42 * np.clip(((xx / W - .5) ** 2 * 1.5 + (yy / H - .5) ** 2 * 1.3) * 1.9, 0, 1) ** 1.2)[..., None]
def cor(q, frio=0., sat=.86, exp=1.):
    """cor de filme: verdes contidos, sombra levemente fria, luz quente, preto um pouco aberto"""
    q = np.clip(q * exp, 0, 255) / 255; l = q @ np.array([.299, .587, .114], np.float32); l = l[..., None]
    g = np.clip(q[..., 1:2] - np.maximum(q[..., 0:1], q[..., 2:3]), 0, 1); s = sat * (1 - np.clip(g * 2.2, 0, .55)); q = l + (q - l) * s
    q = q * (1 - np.clip(g * 1.1, 0, .32)); q = np.clip(q, 0, 1); q = q * q * (3 - 2 * q) * .55 + q * .45
    l = l * .9; q = q + (1 - l) * np.array([-.012, .0, .018 + .02 * frio], np.float32) + l * np.array([.022, .010, -.022], np.float32)
    return np.clip(q * .975 + .016, 0, 1) * 255
def fim(q, n):
    q = q * VIN; g = GRAO[n % 4]; ox, oy = (n * 37) % 79, (n * 53) % 79; return np.clip(q + g[oy:oy + H, ox:ox + W, None] * 4.2, 0, 255)
def clarao(q, u, c=(255, 255, 255)): u = cl(u); return q * (1 - u) + np.array(c, np.float32) * u
def _ruido(sem, k):
    r = np.random.default_rng(sem).random((k * 16 // 9 + 4, k + 4)).astype(np.float32); return cv2.resize(r, (W + 400, H + 400), interpolation=cv2.INTER_CUBIC)
R1, R2 = _ruido(3, 2), _ruido(5, 3)
def vaza(q, u, c, n=0, forca=1.):
    """vazamento de luz queimando o filme (tela)"""
    c = (255, 176, 20) if c == AM else (30, 110, 255)
    if u <= 0: return q
    x = int(200 + 190 * np.sin(n * .21)); y = int(200 + 190 * np.cos(n * .17)); m = R1[y:y + H, x:x + W] * .65 + R2[400 - y:400 - y + H, 400 - x:400 - x + W] * .35
    m = np.clip((m - (1 - u * 1.25)) * 1.7, 0, 1)[..., None] * forca; c = np.array(c, np.float32); luz = m * c + np.clip(m - .7, 0, 1) * 1.6 * (255 - c)
    return 255 - (255 - np.clip(q, 0, 255)) * (255 - np.clip(luz, 0, 255)) / 255
def fatias(a, b, u, n=4, sem=0):
    """b entra em faixas horizontais que correm em sentidos alternados"""
    o = a.copy(); r = np.random.default_rng(sem); h = H // n + 1
    for i in range(n):
        k = eo((u - r.random() * .35) / .65); d = int((1 - k) * W * (1 if i % 2 else -1)); y0, y1 = i * h, min(H, (i + 1) * h); f = np.roll(b[y0:y1], d, axis=1)
        if k <= 0: continue
        if d > 0: o[y0:y1, d:] = f[:, d:]
        elif d < 0: o[y0:y1, :W + d] = f[:, :W + d]
        else: o[y0:y1] = b[y0:y1]
    return o
def chicote(q, v):
    """borrão horizontal de chicote"""
    v = int(abs(v)); return q if v < 3 else cv2.blur(q, (v, 1))
def aberra(q, d):
    d = int(d)
    if d < 1: return q
    o = q.copy(); o[:, d:, 0] = q[:, :-d, 0]; o[:, :-d, 2] = q[:, d:, 2]; return o

# ---------- PLANOS: função(i quadro local, N total) -> imagem float
def A(i, N):   # Cristiano grita; ecos lado a lado; AL NASSR varre a tela
    t = i / FPS; src = quadro('g990', 97.0, 1.6, 97.30 + t * .95); q = cor(olha(src, lambda s: (.60, .46, 1.10 + .10 * s, 1.5 - 3 * s), t, k=1.4), exp=1.08)
    e = ss((i - 3) / 4) * (1 - ss((i - 13) / 5) * .3); o = q.copy()
    if e > 0:
        for k, x in ((1, -430), (-1, 430)):
            M = np.float32([[1, 0, x * e], [0, 1, 0]]); c = cv2.warpAffine(q, M, (W, H), borderMode=cv2.BORDER_REPLICATE); m = np.clip((xx - (W * .5 + k * -230 * e * 1.0)) / 60 * -k + .5, 0, 1)[..., None]; o = o * (1 - m * .9) + c * m * .9
    s = letra('AL NASSR', 560, AM); x = lerp(W + s.shape[1] * .5 - 200, -s.shape[1] * .5 + 760, cl((i - 2) / 17)); o = cola(o, s, x, 1130, cl((i - 1) / 2))
    if i > 13:
        u = (i - 13) / (N - 13); d = u * 60; mx = (xx + d * np.sin(yy / 46 + i)).astype(np.float32); my = (yy + d * np.cos(xx / 60 + i * .7)).astype(np.float32); o = cv2.remap(o, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o = vaza(o, .35 + u * .6, AZ, i)
    return clarao(clarao(o, .45 - i * .15), (i - (N - 4)) / 3)
def Bp(i, N, limpo=False):  # Neves; AL HILAL letra a letra
    t = i / FPS; bg, f, a = pessoa('neves', t, lambda s: (.398, .50, 1.05 + .10 * s, -1 + 2 * s), 1.05, luz=1.12); q = cor(bg * (1 - a) + f * a, .6, .95, 1.1)
    n = int(cl((i - 4) / 11) * 8 + .001); s = 'AL HILAL'
    if n:
        tam = cabe(s, 960); L = letra(s, tam, BR); w = int(fonte(tam).getlength(s[:n])) + 8; q = cola(q, L[:, :w], 60, 1130, 1, False)
    return q if limpo else clarao(q, 1 - i / 6)
def muro(q, i, frente, u):
    ls = [(y, k) for k, y in enumerate(range(400, 1900, 214))]
    for y, k in ls:
        if (y > 1250) != frente: continue
        am = (k + (i // 11)) % 2 == 0; s = letra('AL NASSR   AL HILAL   ' * 2, 262, AM if am else BR); per = s.shape[1] / 2
        x = -((i * 7 + k * 330) % per) if k % 2 else -per + ((i * 7 + k * 210) % per); q = cola(q, s, x, y - 93, cl((i - k * .7) / 2) * (1 if am else .92), False)
    return q
def C(i, N):   # muro de nomes atrás e na frente do Cristiano
    t = i / FPS; ts = 21.92 + t * .5; src = quadro('g991', 21.6, 1.0, ts); al = np.load(T + '/mt/festa.npy', mmap_mode='r'); a = al[min(len(al) - 1, int(round((ts - 20.6) * 30)))]
    cam = lambda s: (.54, .40, 1.02 + .07 * s, 0); base = cor(olha(src, cam, t, k=.6), .3, .9, 1.05)
    ma = olha(cv2.resize(np.dstack([a] * 3), (src.shape[1], src.shape[0]), interpolation=cv2.INTER_CUBIC), cam, t, k=.6)[..., :1] / 255; ma = np.clip((ma - .12) / .76, 0, 1)
    q = muro(cv2.GaussianBlur(base, (0, 0), 14) * .30, i, False, 0); q = q * (1 - ma) + base * ma; q = muro(q, i, True, 0)
    if i < 8: q = fatias(Bp(22, 23, True), q, (i + 1) / 8, 3, 2)
    return q
@functools.lru_cache(1)
def camisa():
    """camisa com o nome apagado + máscara de cada letra (o nome volta letra a letra: é o da própria foto)"""
    im = quadro('g990', 104.2, .5, 104.4).copy(); h, w = im.shape[:2]; x0, x1, y0, y1 = int(.485 * w), int(.862 * w), int(.622 * h), int(.706 * h); q = im[y0:y1, x0:x1].astype(int)
    m = ((q[..., 0] + q[..., 1]) / 2 - q[..., 2] > -12).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3))); n, L, st, ce = cv2.connectedComponentsWithStats(m)
    ids = [j for j in range(1, n) if st[j, 4] > 350]; ids.sort(key=lambda j: ce[j, 0]); full = np.zeros((h, w), np.uint8); let = []
    for j in ids: z = np.zeros((h, w), np.uint8); z[y0:y1, x0:x1] = (L == j) * 255; full |= z; let.append(cv2.GaussianBlur(cv2.dilate(z, np.ones((9, 9))), (0, 0), 2.))
    limpa = im.copy(); c = np.ascontiguousarray(im[y0 - 20:y1 + 20, x0 - 20:x1 + 20]); limpa[y0 - 20:y1 + 20, x0 - 20:x1 + 20] = cv2.GaussianBlur(cv2.inpaint(c, cv2.dilate(full, np.ones((13, 13)))[y0 - 20:y1 + 20, x0 - 20:x1 + 20], 9, cv2.INPAINT_TELEA), (0, 0), 1.2)
    m2 = cv2.GaussianBlur(cv2.dilate(full, np.ones((15, 15))), (0, 0), 3)[..., None] / 255.; return im, (im * (1 - m2) + limpa * m2), let
def D(i, N):
    t = i / FPS; im, lp, let = camisa(); o = lp.copy(); n = len(let)
    for k, m in enumerate(let):
        u = cl((i - 11 - k * 4) / 2)
        if u: a = m[..., None] / 255. * u; o = o * (1 - a) + np.clip(im * (1 + .8 * cl(1 - (i - 11 - k * 4) / 7)), 0, 255) * a
    q = olha(np.clip(o, 0, 255).astype(np.uint8), lambda s: (.655, .60, 1.42 - .055 * s, -.8 + .5 * s), t, k=.5); l = np.clip(1 - np.abs(xx - (t * 900 - 300) + yy * .4) / 420, 0, 1)[..., None]; q = cor(q * (.80 + .45 * l), .5, .95, 1.12)
    if i < 9: q = fatias(C(32, 33), q, (i + 1) / 9, 5, 6)
    u = (i - (N - 11)) / 10; return clarao(vaza(q, u * .9, AM, i), (i - (N - 4)) / 3) if u > 0 else q
def lance(clip, a, b, cams, N, i, k=1., ritmo=None, **c):
    u = i / (N - 1); ts = lerp(a, b, ritmo(u) if ritmo else u); src = quadro(clip, a - .1, b - a + .3, ts); dts = (b - a) / N * FPS
    return cor(olha(src, lambda s: kf(cams, ts + (s - i / FPS) * dts), i / FPS, k=k), **c), ts
def E1(i, N):  # cobrança, bola no ar, cabeceio e gol: a câmera persegue a bola
    cams = [(38.1, .38, .60, 1.12, 0), (38.5, .55, .66, 1.18, -2), (39.0, .62, .60, 1.12, -4), (40.2, .5, .5, 1.12, -3), (41.2, .60, .44, 1.2, 2), (41.7, .42, .44, 1.28, 3), (42.0, .34, .47, 1.32, 2), (42.4, .33, .50, 1.32, 0), (42.8, .30, .54, 1.3, -2), (43.7, .52, .60, 1.12, -3)]
    q, ts = lance('g990', 38.12, 43.75, cams, N, i, 1.2, lambda u: lerp(u, ss(u), -.25), exp=1.03)
    u = (i - 40) / 45; q = contador(q, 40, 'PONTOS', 'AL NASSR', 520, 560, u, AM) if u > 0 and i < N - 9 else q
    if i >= N - 9: q = contador(q, 40, 'PONTOS', 'AL NASSR', 520, 560, 1, AM) if i < N - 6 else chicote(q, (i - N + 7) * 60)
    return clarao(q, 1 - i / 5)
def E2(i, N):  # gol do Al Hilal visto da arquibancada
    cams = [(4.4, .42, .46, 1.5, 3), (5.1, .55, .48, 1.62, 1), (5.7, .66, .50, 1.75, -1), (6.6, .72, .50, 1.85, -3), (7.6, .66, .50, 1.8, -2), (8.4, .62, .52, 1.62, 1), (9.4, .62, .50, 1.45, 3)]
    q, ts = lance('ain', 4.5, 9.3, cams, N, i, 1.3, frio=.4, exp=1.0); u = (i - 14) / 40
    q = contador(q, 43, 'PONTOS', 'AL HILAL', 520, 500, u, (150, 200, 255)) if u > 0 else q
    q = chicote(q, (6 - i) * 40) if i < 6 else q; u = (i - (N - 9)) / 8; return vaza(q, u, AZ, i) if u > 0 else q
def F(i, N):   # respiro: olhar do Cristiano
    cams = [(47.4, .53, .55, 1.10, 0), (50.2, .50, .52, 1.22, 1.5)]; q, ts = lance('g990', 47.5, 49.8, cams, N, i, .7, exp=1.0, sat=.8); q = cv2.GaussianBlur(q, (0, 0), max(.01, 9 * (1 - i / 8))) if i < 8 else q
    x = 56; u = (i - 10) / 26; v = str(max(3, int(round(lerp(43, 3, eo(u)))))) if u > 0 else ''
    if v:
        s = letra(v, 330, AM); op = cl((i - 10) / 4) * cl((N - 8 - i) / 4); y = 330 - (1 - op) * 30; q = cola(q, s, x, y, op, False); q = cola(q, letra('PONTOS', 118), x + 4, y + 262, op * cl((i - 16) / 5), False); q = cola(q, letra('DE DIFERENÇA', 72, AM), x + 5, y + 368, op * cl((i - 22) / 5), False)
    u = (i - (N - 8)) / 8; return vaza(clarao(q, 1 - i / 5, (0, 0, 0)), u * .8, AM, i) if u > 0 or i < 5 else q
def G(i, N):   # a bola sobe, sobra e entra; luz vazando com letras acesas
    cams = [(57.8, .62, .40, 1.25, -2), (58.4, .66, .38, 1.38, 0), (59.0, .66, .38, 1.38, 2), (59.6, .64, .46, 1.3, 1), (60.1, .62, .62, 1.2, -2), (60.7, .58, .68, 1.2, -3), (61.1, .40, .66, 1.2, -1), (61.6, .36, .66, 1.26, 1), (62.3, .52, .66, 1.3, 2)]
    q, ts = lance('g991', 57.85, 62.2, cams, N, i, 1.2, lambda u: lerp(u, ss(u), -.2)); u = 1 - i / 17
    if u > 0:
        for ch, x, j in (('G', 230, 3), ('O', 520, 6), ('L', 800, 9)): q = cola(q, letra(ch, 620, (255, 236, 160)), x + (i - j) * 10, 760, cl(1 - abs(i - j) / 4) * .85, blur=16)
        q = vaza(q, .35 + u * .6, AM, i * 2, .95)
    u = (i - (N - 9)) / 9; return clarao(vaza(q, u, AZ, i), (u - .6) * .8) if u > 0 else q
PAL = [(0, 'O ANO'), (11, 'COMEÇA'), (24, 'COM'), (33, 'CLÁSSICO')]
def Hh(i, N):  # palavras gigantes atrás do Cristiano correndo
    ts = 9.02 + i / FPS * .92; src = quadro('g991', 8.9, 2.6, ts); al = np.load(T + '/mt/corre.npy', mmap_mode='r'); a = al[min(len(al) - 1, max(0, int(round((ts - 8.85) * 30))))]
    ks = [(8.9, .50, .43, 1.22, -1), (9.4, .60, .44, 1.24, 0), (9.8, .55, .45, 1.2, 1), (10.2, .55, .47, 1.14, 1), (10.6, .45, .50, 1.08, 0), (11.2, .45, .50, 1.05, -1)]
    cam = lambda s: kf(ks, ts + (s - i / FPS)); base = cor(olha(src, cam, i / FPS, k=.8), exp=1.05); ma = olha(cv2.resize(np.dstack([a] * 3), (src.shape[1], src.shape[0]), interpolation=cv2.INTER_CUBIC), cam, i / FPS, k=.8)[..., :1] / 255; ma = np.clip((ma - .15) / .7, 0, 1)
    k, p = [x for x in PAL if x[0] <= i][-1]; s = letra(p, cabe(p, 1010, 560), AM if p == 'CLÁSSICO' else BR); e = 1 + .16 * (1 - eo((i - k) / 6)); q = cola(base * .82, s, W / 2, 610, 1, esc=e); q = q * (1 - ma) + base * ma
    q = clarao(q, .35 * (1 - (i - k) / 3)) if i - k < 3 else q
    if i < 6: q = vaza(q, 1 - i / 6, AZ, i)
    u = (i - (N - 7)) / 6; return clarao(vaza(q, u * .8, AM, i), u) if u > 0 else q
def entra(q, i, N, tipo=0, sai=True):
    """entrada e saída em chicote / tremor RGB, como nas jogadas da referência"""
    if i < 5: q = chicote(q, (5 - i) * 34) if tipo == 0 else aberra(q, (5 - i) * 6)
    return chicote(q, (i - N + 4) * 34) if sai and i > N - 4 else q
def I1(i, N): q, _ = lance('dz', 2.35, 5.35, [(2.3, .60, .50, 1.35, -3), (3.2, .58, .55, 1.5, -1), (3.9, .62, .60, 1.6, 1), (4.5, .66, .60, 1.5, 3), (4.85, .62, .56, 1.45, 4), (5.4, .60, .55, 1.6, 3)], N, i, 1.2, exp=1.25); return clarao(q, 1 - i / 6)
def foto_plano(n, i, N, ks, zf=1.07, exp=1.1, lado=1, desce=0):
    t = i / FPS; d = N / FPS
    def cam(s): u = s / d; c = kf(ks, u); w = (1 - eo(s / .28)); return c[0] + lado * .20 * w, c[1], c[2], c[3] + lado * 3 * w
    bg, f, a = pessoa(n, t, cam, zf + .05 * t / d, 1.3, desce=desce); q = cor(bg * (1 - a) + f * a, .5, .95, exp); v = (1 - eo(t / .28)); return chicote(q, 130 * v)
def I2(i, N): return entra(foto_plano('heart', i, N, [(0, .40, .5, 1.02, 2), (.5, .40, .46, 1.10, 0), (1, .41, .42, 1.20, -2)], 1.05, desce=230), 9, N)
def I3(i, N): q, _ = lance('g990', 83.72, 86.15, [(83.7, .40, .42, 1.12, 2), (84.0, .567, .484, 1.2, 0), (84.75, .575, .484, 1.2, -1), (85.0, .42, .66, 1.25, -3), (85.4, .35, .66, 1.3, -1), (86.2, .50, .5, 1.12, 2)], N, i, 1.1); return entra(q, i, N, 1)
def I4(i, N): q, _ = lance('ain', 28.2, 34.0, [(28, .45, .42, 1.25, 3), (30, .40, .44, 1.5, 1), (32, .42, .45, 1.8, -1), (34.2, .36, .46, 2.0, -2)], N, i, 1.6, frio=.4); return entra(q, i, N)
def I5(i, N): return entra(foto_plano('beijo', i, N, [(0, .50, .5, 1.02, -2), (.4, .52, .47, 1.12, 0), (1, .55, .42, 1.32, 2)], 1.05, 1.18, -1), 9, N)
def I6(i, N): q, _ = lance('qad', 18.45, 20.35, [(18.4, .68, .5, 1.04, 2), (18.7, .71, .5, 1.05, 1), (19.0, .56, .5, 1.04, -1), (19.35, .60, .5, 1.05, -1), (20.4, .60, .5, 1.10, 1)], N, i, 1.2, exp=1.02); return entra(q, i, N, 1)
def I7(i, N): return entra(foto_plano('marti', i, N, [(0, .55, .5, 1.02, 2), (1, .52, .42, 1.24, -1.5)], 1.03, 1.15, desce=120), 9, N)
def I8(i, N): q, _ = lance('falta', 8.15, 9.45, [(8.1, .55, .5, 1.05, -2), (8.8, .48, .5, 1.12, 0), (9.5, .48, .48, 1.2, 2)], N, i, 1.2, exp=1.45); return entra(q, i, N)
def I9(i, N): q, _ = lance('dz', 12.75, 14.75, [(12.7, .50, .45, 1.3, -2), (13.6, .52, .40, 1.45, 0), (14.2, .55, .42, 1.4, 2), (14.8, .55, .50, 1.35, 3)], N, i, 1.1, lambda u: lerp(u, ss(u), .6), exp=1.3); return clarao(entra(q, i, N, 1, False), (i - (N - 4)) / 4, (0, 0, 0))
@functools.lru_cache(1)
def rostos():
    p = foto('poster')[:, 1300:]; a = np.load(T + '/mt/poster.npy')[0][:, 1300:].astype(np.float32) / 255; w = foto('wat')[:620, 690:1330]; b = np.load(T + '/mt/wat.npy')[0][:620, 690:1330].astype(np.float32) / 255
    f = lambda x, m: np.dstack([x.astype(np.float32) * m[..., None], m * 255]).clip(0, 255).astype(np.uint8); return f(p, cv2.erode(a, np.ones((3, 3)))), f(w, cv2.erode(b, np.ones((3, 3))))
def J(i, N, yc=825, yw=1690):   # frente a frente saindo do preto
    t = i / FPS; c, w = rostos(); q = np.zeros((H, W, 3), np.float32)
    def poe(q, s, x, y, e, luz, rot):
        M = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), rot, e); M[0, 2] += x - s.shape[1] / 2; M[1, 2] += y - s.shape[0] / 2; z = cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32); return q * (1 - z[..., 3:] / 255) + z[..., :3] * luz
    dx, dy, dr = mao(t, .8); e = 1 + .07 * t; luz = np.clip(1.25 - np.abs(yy - yc + 20) / 720, 0, 1) ** 1.3 * np.clip((yy - yc + 690) / 330, 0, 1); luz2 = np.clip(1.25 - np.abs(yy - yw + 60) / 560, 0, 1) ** 1.3
    a = poe(np.zeros_like(q), c, 715 + dx - 12 * t, yc + dy, 1.32 * e, 1, dr); b = poe(np.zeros_like(q), w, 415 + dx + 20 * t, yw + dy, 1.28 * e, 1, dr)
    ga = a * luz[..., None] * np.array([1.08, 1.0, .72]); gb = b * luz2[..., None] * np.array([.62, .84, 1.28]); m = np.clip((yy - yc - 520) / 110 + .5, 0, 1)[..., None]
    q = cor(ga * (1 - m) * eo(i / 10) * 1.05 + gb * m * eo((i - 11) / 10) * 1.35, .2, .95) ; return clarao(q, (i - (N - 4)) / 3) if i > N - 4 else q
@functools.lru_cache(1)
def marcas():
    r = lambda p, h: (lambda s: cv2.resize(s, (round(s.shape[1] * h / s.shape[0]), h), interpolation=cv2.INTER_AREA))(np.array(Image.open(p).convert('RGBA')))
    n, h, g = r(AQ + '/assets/img/escudo-nassr.png', 250), r(AQ + '/assets/img/escudo-hilal.png', 250), r(RAIZ + '/kit/artes-goat/img/logo-branco.png', 210)
    for s in (n, h): s[..., :3] = 255
    return n, h, g
def K(i, N):   # cartela: preto, símbolos brancos, data
    q = np.zeros((H, W, 3), np.float32); n, h, g = marcas(); p = lambda k: eo((i - k) / 7); e = lambda k: 1 + .25 * (1 - p(k))
    q = cola(q, n, 300, 520, p(0), esc=e(0)); q = cola(q, h, 780, 520, p(0), esc=e(0)); q = cola(q, letra('X', 150, AM), 540, 520, p(0))
    q = cola(q, letra('AL NASSR X AL HILAL', cabe('AL NASSR X AL HILAL', 900)), 540, 760, p(6)); q = cola(q, letra('SEXTA 01/01', cabe('SEXTA 01/01', 900), AM), 540, 985, p(11), esc=e(11)); q = cola(q, letra('13H30', 250), 540, 1238, p(17), esc=e(17))
    q = cola(q, letra('HORÁRIO DE BRASÍLIA', 62, BR, 4), 540, 1378, p(20)); q = cola(q, letra('NA TELA DO', 58, AM, 5), 540, 1510, p(25)); q = cola(q, g, 540, 1650, p(25)); z = 1 + .035 * i / N; q = cv2.warpAffine(q, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC); return clarao(q, .9 * (1 - i / 5)) if i < 5 else q
ORD = [('A', A, 2), ('B', Bp, 4), ('C', C, 7), ('D', D, 12), ('E1', E1, 21), ('E2', E2, 28), ('F', F, 34), ('G', G, 41), ('H', Hh, 47), ('I1', I1, 52), ('I2', I2, 57), ('I3', I3, 62), ('I4', I4, 67), ('I5', I5, 70.5), ('I6', I6, 74.5), ('I7', I7, 78), ('I8', I8, 81), ('I9', I9, 85 - 2.2), ('J', J, 87.2), ('K', K, 98)]
def tabela():
    o, a = [], 0
    for n, f, b in ORD: o.append((n, f, a, fr(b))); a = fr(b)
    return o
@functools.lru_cache(1)
def mosca():
    s = Image.open(RAIZ + '/kit/artes-goat/img/mosca-goat.png').convert('RGBA'); return np.array(s.resize((150, round(s.height * 150 / s.width)), Image.LANCZOS))
def pinta(n, f, a, b, k):
    q = fim(np.asarray(f(k - a, b - a), np.float32), k)
    if n != 'K': q = cola(q, mosca(), 874, 150, 1, False)
    return np.clip(q, 0, 255).astype(np.uint8)
def plano(j):
    n, f, a, b = tabela()[j]; s = f'{T}/seg/{n}.mkv'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '2', s], stdin=subprocess.PIPE)
    for k in range(a, b): p.stdin.write(pinta(n, f, a, b, k).tobytes())
    p.stdin.close(); p.wait(); clipe.cache_clear(); return n, a, b
def folha(k):
    n, f, a, b = next(t for t in tabela() if t[2] <= k < t[3]); im = cv2.resize(pinta(n, f, a, b, k), (270, 480), interpolation=cv2.INTER_AREA).copy(); cv2.putText(im, f'{n} {k} {k / FPS:.2f}s', (4, 472), 0, .5, (0, 255, 0), 1); return im
def capa(saida):
    q = J(30, 200, 800, 1770); f_ = np.exp(-((yy - 1290) / 190) ** 4)[..., None]; q = q * (1 - .85 * f_)
    q = cola(q, letra('CLÁSSICO', cabe('CLÁSSICO', 940), AM), 540, 1235); q = cola(q, letra('AL NASSR X AL HILAL', cabe('AL NASSR X AL HILAL', 620)), 540, 1405); q = cola(fim(q, 1), mosca(), 874, 150, 1, False)
    Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).save(saida, quality=92)
if __name__ == '__main__':
    if '--capa' in sys.argv: capa(sys.argv[-1]); sys.exit()
    if '--tabela' in sys.argv: [print(n, a, b, round(a / FPS, 2), round((b - a) / FPS, 2)) for n, _, a, b in tabela()]
    elif '--quadro' in sys.argv:
        ks = [int(x) for x in sys.argv[sys.argv.index('--quadro') + 1].split(',')]
        with ProcessPoolExecutor(4) as ex: r = list(ex.map(folha, ks, chunksize=max(1, len(ks) // 8)))
        while len(r) % 8: r.append(r[0] * 0)
        cv2.imwrite(sys.argv[sys.argv.index('--quadro') + 2], cv2.cvtColor(np.vstack([np.hstack(r[j:j + 8]) for j in range(0, len(r), 8)]), cv2.COLOR_RGB2BGR), [1, 85])
    else:
        os.makedirs(T + '/seg', exist_ok=True); tb = tabela(); q = sys.argv[sys.argv.index('--planos') + 1].split(',') if '--planos' in sys.argv else [t[0] for t in tb]
        js = sorted((j for j, t in enumerate(tb) if t[0] in q), key=lambda j: tb[j][2] - tb[j][3])
        with ProcessPoolExecutor(4) as ex: [print(*r, flush=True) for r in ex.map(plano, js)]
        open(T + '/seg/l.txt', 'w').write(''.join(f"file '{t[0]}.mkv'\n" for t in tb)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', T + '/seg/l.txt', '-c', 'copy', T + '/mudo.mkv'], check=True)
