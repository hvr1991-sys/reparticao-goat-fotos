#!/usr/bin/env python3
"""Versão 2 da chamada (ajuste 1): só vídeo, sem texto até a arte final, tratamento de cinema.
epico.py <pasta> prep [--rapido] [ids]   quadros de cada plano (landscape ampliado com Real-ESRGAN) + recorte da pessoa
epico.py <pasta> folha saida.jpg [ids]   confere (3 quadros por plano)
epico.py <pasta> quadro 10,200 saida.jpg confere quadros exatos do vídeo
epico.py <pasta> render                  -> mudo2.mkv
epico.py <pasta> capa capa.jpg"""
import sys, os, subprocess, functools, json
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from render import W, H, FPS, AM, BR, ss, eo, cl, kf, lerp, xx, yy, cola, letra, cabe
T = sys.argv[1]; B = .52973; fr = lambda b: round(b * B * FPS)
OURO, AZUL = np.array([1.13, 1.0, .74], np.float32), np.array([.74, .95, 1.28], np.float32)
# id, clipe, batida ini, fim, tempo de origem ini, fim, ritmo, câmera [(u, cx, cy, zoom, giro)], opções
S = [
 ('i1', 'g990', 0, 3, 47.75, 48.6, None, [(0, .63, .47, 1.62, -1.5), (.6, .66, .46, 1.5, -.5), (1, .69, .45, 1.4, .5)], dict(t='n', luz=1, imp=1)),
 ('i2', 'ahli', 3, 5, 16.98, 17.70, None, [(0, .30, .50, 1.18, 1), (.45, .37, .50, 1.12, 0), (1, .46, .52, 1.08, -1)], dict(t='h', luz=1)),
 ('i3', 'g990', 5, 6.5, 103.75, 104.6, None, [(0, .66, .44, 1.35, 2), (1, .66, .52, 1.15, 0)], dict(t='n', luz=1)),
 ('i4', 'hazem', 6.5, 8, 17.02, 17.62, None, [(0, .54, .46, 1.35, -1), (1, .54, .44, 1.62, .5)], dict(t='h', luz=1)),
 ('i5', 'derby', 8, 9, 37.4, 38.2, None, [(0, .50, .5, 1.02, 2), (1, .30, .5, 1.2, -1)], dict(t='n', imp=.7)),
 ('i6', 'qad', 9, 9.5, 25.0, 25.35, None, [(0, .55, .5, 1.05, 0), (1, .55, .5, 1.2, 2)], dict(t='n')),
 ('i7', 'ahli', 9.5, 10, 19.4, 19.8, None, [(0, .5, .6, 1.2, 0), (1, .5, .6, 1.05, -2)], dict(t='h')),
 ('i8', 'khol2', 10, 10.75, 62.15, 62.62, None, [(0, .32, .55, 1.12, -2), (1, .42, .55, 1.25, 1)], dict(t='h')),
 ('i9', 'ittihad', 10.75, 12, 57.05, 57.70, None, [(0, .42, .55, 1.5, 0), (1, .41, .68, 1.85, -3)], dict(t='h', luz=.45)),
 ('m1', 'ittihad', 12, 15, 57.70, 60.55, 'freia', [(0, .37, .55, 1.6, -3), (.12, .53, .45, 1.2, -1), (.30, .55, .42, 1.1, 3), (.55, .53, .40, 1.15, 2), (.8, .60, .45, 1.2, -2), (1, .40, .50, 1.3, -3)], dict(t='h', imp=1.2)),
 ('m2', 'khol2', 15, 16.5, 66.95, 68.35, None, [(0, .54, .5, 1.4, 2), (.2, .52, .5, 1.32, 0), (.5, .70, .5, 1.2, -2), (1, .62, .5, 1.12, -3)], dict(t='h', imp=.6)),
 ('m3', 'hazem', 16.5, 18.5, 9.12, 10.30, None, [(0, .46, .42, 1.2, 2), (.5, .52, .40, 1.3, 0), (1, .57, .42, 1.42, -2)], dict(t='h', luz=.7, imp=1, eco=1)),
 ('m4', 'g990', 18.5, 20, 97.05, 98.3, None, [(0, .56, .46, 1.05, 2), (1, .58, .36, 1.32, -2)], dict(t='n', luz=.8, imp=1, eco=1)),
 ('m5', 'g990', 20, 23, 41.15, 43.45, None, [(0, .60, .44, 1.25, 4), (.25, .42, .44, 1.3, 1), (.52, .34, .48, 1.35, 0), (.75, .33, .54, 1.3, -3), (1, .52, .60, 1.1, -4)], dict(t='n', chic=1)),
 ('m6', 'g990', 23, 24, 54.85, 55.75, None, [(0, .62, .45, 1.40, -3), (1, .60, .43, 1.28, 2)], dict(t='n', luz=.6)),
 ('m7', 'cls', 24, 26, 12.4, 14.1, None, [(0, .55, .50, 1.22, 3), (.3, .48, .48, 1.12, 0), (.65, .45, .46, 1.12, -1), (1, .44, .44, 1.3, -3)], dict(t='n', luz=.7, imp=.9)),
 ('m8', 'ahli', 26, 27.5, 83.95, 84.7, None, [(0, .54, .44, 1.12, 3), (1, .49, .50, 1.3, -1)], dict(t='h', luz=.7, imp=1)),
 ('m9', 'derby', 27.5, 29, 34.35, 35.75, None, [(0, .30, .5, 1.12, -2), (.6, .30, .5, 1.12, 0), (1, .38, .5, 1.22, 2)], dict(t='x', chic=-1)),
 ('m10', 'g991', 29, 31, 58.25, 61.5, None, [(0, .66, .38, 1.35, -2), (.35, .66, .42, 1.35, 2), (.6, .60, .60, 1.2, -1), (.85, .42, .64, 1.15, -3), (1, .40, .66, 1.25, 1)], dict(t='n', chic=1)),
 ('m11', 'ahli', 31, 32, 42.0, 42.62, None, [(0, .66, .46, 1.0, -2), (1, .55, .42, 1.25, 1)], dict(t='h', luz=.8, imp=1)),
 ('m12', 'dz', 32, 33, 12.75, 13.75, 'pulo', [(0, .50, .42, 1.35, 4), (1, .55, .38, 1.55, -3)], dict(t='n', chic=1, luz=.5)),
 ('m13', 'hazem', 33, 34.5, 36.75, 38.55, None, [(0, .60, .5, 1.1, -3), (.3, .60, .48, 1.15, 0), (.55, .30, .5, 1.1, 2), (1, .42, .52, 1.3, 3)], dict(t='h', chic=-1)),
 ('m14', 'khol2', 34.5, 35.5, 79.05, 79.75, None, [(0, .36, .46, 1.05, 2), (1, .36, .42, 1.25, -1)], dict(t='h', luz=.8, imp=.8)),
 ('m15', 'shab', 35.5, 36.75, 19.92, 20.62, None, [(0, .60, .5, 1.15, -3), (1, .56, .42, 1.35, 2)], dict(t='n', imp=.8)),
 ('m16', 'ittihad', 36.75, 37.75, 11.72, 12.5, None, [(0, .64, .46, 1.05, 2), (1, .62, .42, 1.25, -1)], dict(t='h', luz=.8, chic=1)),
 ('m17', 'g991', 37.75, 38.75, 21.7, 22.6, None, [(0, .56, .42, 1.05, -2), (1, .54, .32, 1.4, 1)], dict(t='n', luz=.9, imp=.9)),
 ('m18', 'ahli', 38.75, 39.5, 85.75, 86.25, None, [(0, .62, .46, 1.1, 2), (1, .62, .46, 1.32, 0)], dict(t='h', luz=.5)),
 ('m19', 'g990', 39.5, 40.25, 114.1, 114.6, None, [(0, .80, .36, 1.35, -1), (1, .82, .32, 1.6, 1)], dict(t='n')),
 ('r1', 'hazem', 40.25, 40.75, 11.25, 11.6, None, [(0, .36, .56, 1.5, 2), (1, .40, .56, 1.65, 0)], dict(t='h')),
 ('r2', 'g991', 40.75, 41.25, 9.1, 9.5, None, [(0, .55, .43, 1.3, -2), (1, .60, .43, 1.45, 0)], dict(t='n')),
 ('r3', 'ahli', 41.25, 41.75, 43.05, 43.4, None, [(0, .56, .46, 1.15, 2), (1, .54, .44, 1.35, 0)], dict(t='h')),
 ('r4', 'g990', 41.75, 42.25, 20.0, 20.4, None, [(0, .56, .34, 1.35, -2), (1, .56, .28, 1.6, 0)], dict(t='n')),
 ('r5', 'khol2', 42.25, 42.6, 41.5, 41.9, None, [(0, .55, .5, 1.05, 2), (1, .60, .45, 1.2, 0)], dict(t='h')),
 ('r6', 'qad', 42.6, 43, 38.0, 38.3, None, [(0, .72, .5, 1.05, -2), (1, .72, .5, 1.2, 0)], dict(t='n')),
 ('r7', 'ahli', 43, 43.5, 73.1, 73.45, None, [(0, .52, .42, 1.3, 2), (1, .45, .42, 1.45, -1)], dict(t='h')),
 ('r8', 'g990', 43.5, 44, 97.6, 97.95, None, [(0, .60, .32, 1.6, 0), (1, .62, .28, 1.9, 2)], dict(t='n')),
 ('f1', 'g990', 44, 46.25, 118.1, 119.7, None, [(0, .55, .42, 1.12, -1), (1, .57, .36, 1.42, .5)], dict(t='n', luz=1, imp=.8)),
 ('f2', 'ahli', 46.25, 48, 16.05, 16.95, None, [(0, .36, .48, 1.12, 1), (1, .28, .44, 1.35, 0)], dict(t='h', luz=1)),
]
FIM0, NTOT = fr(48), fr(48) + round(5.2 * FPS)
IDX = {s[0]: s for s in S}
def ritmo(n, u):
    if n == 'freia': return u ** .8                                   # sai voando do chute e assenta
    if n == 'pulo': return float(np.interp(u, [0, .3, .72, 1], [0, .36, .62, 1]))   # câmera lenta no ar
    return u
def dims(c): return tuple(map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f'{T}/v/{c}.mp4'], capture_output=True, text=True).stdout.strip().split(',')[:2]))
JAN = 760
def mistura(esr, im):
    """só 30% do ampliador: puro, ele deixa a pele com cara de videogame"""
    return np.clip(esr * .30 + cv2.resize(im, (esr.shape[1], esr.shape[0]), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) * .70, 0, 255).astype(np.uint8)
def prep(arg):
    id_, rap = arg; import onnxruntime as ort; _, c, b0, b1, t0, t1, rit, cams, op = IDX[id_]; N = fr(b1) - fr(b0); d = f'{T}/q/{id_}'; os.makedirs(d, exist_ok=True); w, h = dims(c); deit = w > h; xs = []
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; sr = ort.InferenceSession(T + '/m/esr.onnx', o, providers=['CPUExecutionProvider']) if deit and not rap else None
    ims = []; cap = R.clipe(c, max(0, t0 - .1), t1 - t0 + .3)
    for i in range(N):
        u = i / max(1, N - 1); im = R.quadro(c, max(0, t0 - .1), t1 - t0 + .3, lerp(t0, t1, ritmo(rit, u))); x0 = 0
        if deit:
            x0 = int(min(max(kf(cams, u)[0] * w - JAN / 2, 0), w - JAN)); im = im[:, x0:x0 + JAN]
            if sr: p = cv2.resize(im, (JAN // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; o_ = sr.run(None, {'in': p.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0); im = mistura(o_ * 255, im)
            else: im = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        xs.append((x0, w, h, deit)); cv2.imwrite(f'{d}/{i:03d}.jpg', im[..., ::-1], [1, 95]); ims.append(im)
    json.dump(xs, open(d + '/x.json', 'w')); R.clipe.cache_clear()
    if op.get('luz'):
        s = ort.InferenceSession(T + '/m/rvm.onnx', o, providers=['CPUExecutionProvider']); rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
        sm = [cv2.resize(im, (720, round(720 * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA) for im in ims]; al = []
        for f in [sm[0]] * 6 + sm:
            _, a, *rec = s.run(None, {'src': (f.astype(np.float32) / 255).transpose(2, 0, 1)[None], **{f'r{k + 1}i': rec[k] for k in range(4)}, 'downsample_ratio': np.array([.4], np.float32)}); al.append((a[0, 0] * 255).astype(np.uint8))
        np.save(d + '/a.npy', np.array(al[6:]))
    return id_, N, deit

# ---------- olhar de cinema
LX, LY = np.meshgrid(np.linspace(-1, 1, W // 4), np.linspace(-1, 1, H // 4)); LX, LY = LX.astype(np.float32), LY.astype(np.float32)
_r = np.random.default_rng(11)
def _fbm(sem):
    r = np.random.default_rng(sem); o = np.zeros((900, 900), np.float32)
    for k, a in ((3, 1.), (6, .6), (13, .35), (27, .2)): q = r.random((k + 3, k + 3)).astype(np.float32); o += a * cv2.resize(q, (1000, 1000), interpolation=cv2.INTER_CUBIC)[50:950, 50:950]
    o -= o.min(); return o / o.max()
FU = [_fbm(1), _fbm(2)]
P = _r.random((150, 6))
def fumaca(n, f=1.):
    x, y = int((n * 1.3) % 400), int((n * .8) % 380); a = FU[0][420 - y:420 - y + H // 4, x:x + W // 4]; b = FU[1][y:y + H // 4, 420 - x:420 - x + W // 4]; m = np.clip(a * b * 2.6 - .55, 0, 1) * (.45 + .55 * (LY * .5 + .5)); return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * f
def faiscas(n, c, k=1.):
    """brasas e poeira subindo: três profundidades"""
    q = np.zeros((H, W, 3), np.float32)
    for px, py, s, v, f, z in P[:int(150 * k)]:
        y = (py * H * 1.2 - n * (4 + 16 * v)) % (H * 1.2) - H * .1; x = px * W + 60 * np.sin(n * .04 * (1 + f) + f * 9) + n * 1.5 * (z - .3); x = (x + 60) % (W + 120) - 60; r = 1 + 2.6 * s ** 4 + (z > .93) * 7; b = (.45 + .55 * np.sin(n * .3 * (1 + f) + f * 20)) * (.35 if z > .93 else 1)
        cv2.line(q, (int(x), int(y)), (int(x + 2 * np.sin(n * .1 + f * 9)), int(y + 6 + 12 * v)), tuple(float(e * b * 255) for e in c), max(1, int(r)), cv2.LINE_AA)
    return cv2.GaussianBlur(q, (0, 0), 1.3) + cv2.GaussianBlur(cv2.resize(q, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 4).repeat(4, 0).repeat(4, 1) * 1.4
tela = lambda a, b: 255 - (255 - np.clip(a, 0, 255)) * (255 - np.clip(b, 0, 255)) / 255
def grade(q, t):
    q = np.clip(q, 0, 255) / 255; r, g, b = q[..., 0:1], q[..., 1:2], q[..., 2:3]; l = .3 * r + .55 * g + .15 * b
    v = np.clip((g - np.maximum(r, b)) * 4.5, 0, 1)                                  # gramado: escuro e quase sem verde
    q = q * (1 - v) + (l * np.array([.52, .74, .70], np.float32) * .62 + q * .10) * v
    l = q @ np.array([.3, .55, .15], np.float32); l = l[..., None]; q = l + (q - l) * 1.02
    q = np.clip(q * 1.06, 0, 1); q = q * q * (3 - 2 * q) * .72 + q * .28; l = np.clip(l * 1.15, 0, 1)
    c = {'n': OURO, 'h': AZUL, 'x': np.ones(3, np.float32)}[t]
    am = np.clip((np.minimum(q[..., 0:1], q[..., 1:2]) - q[..., 2:3]) * 1.6 - .25, 0, 1); q = q * (1 - am * np.array([.10, .20, 0], np.float32)) + am * l * np.array([0, 0, .05], np.float32); q = q * (1 - l * .5) + q * c * l * .5 + (1 - l) ** 2 * np.array([-.012, .008, .030], np.float32); return np.clip(q, 0, 1) * 255
def brilho(q, t, f=1.):
    """halação e risco anamórfico nas luzes"""
    p = cv2.resize(q, (W // 6, H // 6), interpolation=cv2.INTER_AREA); l = p.max(2, keepdims=True); hi = p * np.clip((l - 196) / 55, 0, 1); a = cv2.GaussianBlur(hi, (0, 0), 7) * .38 + cv2.GaussianBlur(hi, (0, 0), 24) * .5
    hx = p * np.clip((p.min(2, keepdims=True) - 205) / 40, 0, 1); st = cv2.blur(cv2.blur(hx, (121, 1)), (61, 2)) * 1.5; c = np.array([1.1, .62, .34], np.float32) if t == 'n' else np.array([.5, .75, 1.2], np.float32)
    return tela(q, cv2.resize(a * (.55 + .45 * c) * f + np.clip(st, 0, 120) * c * f, (W, H), interpolation=cv2.INTER_LINEAR))
def raio(t, u, lado):
    """feixe de luz que atravessa o quadro (planos de rosto)"""
    x = lerp(-1.5, 1.35, u) * lado; m = np.exp(-((LX + LY * .35 * lado - x) / .55) ** 2); return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
_c = {}
def carrega(id_):
    if _c.get('id') != id_:
        d = f'{T}/q/{id_}'; _c.clear(); _c.update(id=id_, x=json.load(open(d + '/x.json')), a=np.load(d + '/a.npy') if os.path.exists(d + '/a.npy') else None)
    return _c
def tremor(k, f):
    e = f * np.exp(-k / 4.2); return e * 46 * np.sin(k * 2.4 + 1), e * 58 * np.cos(k * 2.9), e * 1.6 * np.sin(k * 2.1)
def plano(id_, i):
    _, c, b0, b1, t0, t1, rit, cams, op = IDX[id_]; N = fr(b1) - fr(b0); n = fr(b0) + i; D = carrega(id_); im = cv2.imread(f'{T}/q/{id_}/{i:03d}.jpg')[..., ::-1]; x0, w, h, deit = D['x'][i]; t = op['t']; imp = op.get('imp', 0); ih, iw = im.shape[:2]
    def M(ii, fx=0, fy=0):
        cx, cy, z, r = kf(cams, ii / max(1, N - 1)); e = 1 + (.20 * imp + .07) * np.exp(-ii / 2.6); dx, dy, dr = R.mao(n / FPS + (ii - i) / FPS, 1.15); tx, ty, tr = tremor(ii, imp); z = max(z, 1.05) * e; r += dr + tr
        s = max(W / w, H / h) * z; k = ih / h; cxp = (cx * w - x0) * k; cyp = cy * ih; sp = s / k; a = abs(np.radians(r)); mx = (W / 2 * np.cos(a) + H / 2 * np.sin(a)) / sp; my = (H / 2 * np.cos(a) + W / 2 * np.sin(a)) / sp
        cxp -= (dx + tx) / sp; cyp -= (dy + ty) / sp; cxp = min(max(cxp, mx), iw - mx) if 2 * mx < iw else iw / 2; cyp = min(max(cyp, my), ih - my) if 2 * my < ih else ih / 2
        m = cv2.getRotationMatrix2D((cxp, cyp), r, sp); m[0, 2] += W / 2 - cxp; m[1, 2] += H / 2 - cyp; return m
    q = cv2.warpAffine(im, M(i), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    q = q + (q - cv2.GaussianBlur(q, (0, 0), 1.6)) * .55                              # nitidez
    luz = op.get('luz', 0); u = i / max(1, N - 1); q = grade(q, t); a = None
    if luz and D['a'] is not None:
        a = cv2.resize(D['a'][i], (iw, ih), interpolation=cv2.INTER_LINEAR); a = cv2.GaussianBlur(cv2.warpAffine(a, M(i), (W, H)), (0, 0), 2.2).astype(np.float32)[..., None] / 255; intro = id_[0] in 'if'
        esc = 1 - luz * (.86 if intro else .42); f = q * esc; f = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 3, H // 3)), (0, 0), 3.2 * luz), (W, H)) if luz > .4 else f
        halo = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // 8, H // 8)), (0, 0), 14), (W, H))[..., None] * (np.array([255, 178, 60]) if t == 'n' else np.array([40, 110, 255])).astype(np.float32) * .30 * luz; f = tela(f, halo + fumaca(n, 130 * luz) * (OURO if t == 'n' else AZUL))
        p = q * 1.08
        if intro: rl = raio(t, eo(u * 1.1) * .62 + .10, 1 if t == 'n' else -1); p = p * (.30 + (.80 if t == 'n' else 1.05) * rl) * (.5 + .5 * (OURO if t == 'n' else AZUL))
        q = f * (1 - a) + p * a
    if op.get('eco') and i < 13:                                                      # ecos da pessoa abrindo para os lados (referência)
        e = eo(i / 6) * (1 - ss((i - 6) / 7))
        for k in (-1, 1): z = cv2.warpAffine(np.dstack([q, a * 255]), np.float32([[1, 0, k * 330 * e], [0, 1, 0]]), (W, H)); al = z[..., 3:] / 255 * .55 * (1 - a) * min(1, e * 3); q = q * (1 - al) + z[..., :3] * al * (OURO if t == 'n' else AZUL)
    q = brilho(q, t, 1.); q = tela(q, fumaca(n, 34) * (OURO if t == 'n' else AZUL)); q = tela(q, faiscas(n, (1, .62, .2) if t == 'n' else (.45, .72, 1) if t == 'h' else (1, .9, .75), .55 if id_[0] in 'mr' else 1.) * .8)
    ch = op.get('chic', 0); k = 0                                                     # chicote na entrada; todo plano sai acelerando um pouco
    if ch and i < 6: k = (6 - i) * 42
    if N - i <= 3 and id_[0] == 'm': k = max(k, (4 - (N - i)) * 34)
    if k:
        q = cv2.blur(cv2.blur(q, (int(k), 1)), (int(k) // 2 + 1, 1))
    ab = 0 if id_[0] == 'i' and not imp else (7 - i) * 3 * max(imp, .4); q = R.aberra(q, ab) if ab >= 1 else q
    if imp and i < 6: q = tela(q, (np.array([255, 236, 190], np.float32) if t == 'n' else np.array([190, 222, 255], np.float32)) * .80 * min(1, imp) * (1 - i / 6) ** 1.6)
    if imp >= .8 and id_[0] != 'i' and i < 11: q = R.vaza(q, .62 * (1 - i / 11), AM if t == 'n' else (0, 0, 255), n, .9 if t == 'n' else .6)
    if id_ in ('i2', 'i3', 'i4', 'f2') and i < 5: q = q * (.25 + .15 * i)            # nasce do preto
    if N - i <= 4 and id_ in ('i1', 'i2', 'i3', 'i4', 'f1'): q = q * (.2 * (N - i))
    if id_ == 'f2' and N - i <= 6: q = q * (N - i - 1) / 6
    return q
POL = _r.random((40, 5))
def filme(q, n):
    """película: vinheta, respiro de luz, grão, poeira e riscos"""
    q = q * R.VIN * (1 + .022 * np.sin(n * 2.3) * np.sin(n * .7)); l = np.clip(q.max(2, keepdims=True) / 255, 0, 1); g = R.GRAO[n % 4]; ox, oy = (n * 37) % 79, (n * 53) % 79; q = q + g[oy:oy + H, ox:ox + W, None] * (9.5 - 5 * l)
    for a, b, c, d, e in POL[(n * 3) % 37:(n * 3) % 37 + 3]: x, y = int((a * 7919 + n * .377) % 1 * W), int((b * 6007 + n * .619) % 1 * H); cv2.ellipse(q, (x, y), (1 + int(3 * c), 1 + int(9 * d)), 180 * e, 0, 360, (205, 200, 190), -1, cv2.LINE_AA)
    if (n // 9) % 4 == 1: x = int((np.sin((n // 9) * 91.7) * .5 + .5) * W) + (n % 3); q[:, x:x + 1] = q[:, x:x + 1] * .8 + 38
    return np.clip(q * .985 + 3, 0, 255)

# ---------- arte final
@functools.lru_cache(1)
def rostos():
    from arte import rostos as r; return r()
def final(i):
    n = FIM0 + i; t = i / FPS; c, w = rostos(); dx, dy, dr = R.mao(t, .8); tx, ty, tr = tremor(i, 1.1); q = np.zeros((H, W, 3), np.float32)
    def poe(s, x, y, e, r):
        M = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), r, e); M[0, 2] += x - s.shape[1] / 2; M[1, 2] += y - s.shape[0] / 2; return cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC).astype(np.float32)
    z = 1 + .10 * eo(t / 5) + .16 * np.exp(-i / 3); a = poe(c[0], c[1] + dx + tx - 10 * t, c[2] + dy + ty, c[3] * z, dr + tr); b = poe(w[0], w[1] - dx - tx + 10 * t, w[2] - dy + ty, w[3] * z, -dr - tr)
    lin = 960 - (xx - W / 2) * .14; k = eo(i / 12); m = np.clip((yy - lin) / 3 + .5, 0, 1)[..., None]                          # corte diagonal entre os dois
    f1 = fumaca(n, 120) * OURO * np.array([1.1, .9, .45]) + np.array([26, 17, 4]); f2 = fumaca(n + 200, 130) * AZUL * np.array([.35, .7, 1.2]) + np.array([3, 10, 30])
    A = f1 * (1 - a[..., 3:] / 255) + a[..., :3] * OURO * (.80 + .5 * raio('n', .25 + t * .09, 1)); C = f2 * (1 - b[..., 3:] / 255) + b[..., :3] * AZUL * (.70 + .5 * raio('h', .25 + t * .09, -1))
    q = A * (1 - m) + C * m; q = brilho(q, 'n', .7); dist = np.abs(yy - lin); fx = 316 * k
    fa = np.clip((fx - dist) / 2 + .5, 0, 1)[..., None]; som = np.exp(-np.clip(dist - fx, 0, None) / 90)[..., None]; q = q * (1 - .55 * som * (1 - fa)); q = q * (1 - fa) + (np.array([9, 9, 11], np.float32) + fumaca(n, 26)) * fa   # faixa preta com friso amarelo
    fr_ = np.clip(4 - np.abs(dist - fx), 0, 1)[..., None]; bx = np.exp(-((xx - (t * 700 % 1900 - 300)) / 150) ** 2)[..., None]; q = q * (1 - fr_) + np.array(AM, np.float32) * fr_; q = q + np.array([255, 190, 60], np.float32) * np.exp(-(np.abs(dist - fx) / 16) ** 1.3)[..., None] * (.25 + .75 * bx)
    tx_ = np.zeros((H, W, 4), np.float32); nas, hil, g = R.marcas(); p = lambda k_: eo((i - k_) / 8)
    def pc(s, x, y, k_, e=0.): 
        nonlocal tx_
        o = p(k_)
        if o > 0:
            e_ = 1 + e * (1 - o); s2 = cv2.resize(s, None, fx=e_, fy=e_, interpolation=cv2.INTER_AREA) if e_ != 1 else s; hh, ww = s2.shape[:2]; x_, y_ = int(x - ww / 2), int(y - hh / 2); x1, y1 = max(0, x_), max(0, y_); s2 = s2[y1 - y_:H - y_, x1 - x_:W - x_]; al = s2[..., 3:] / 255. * o; r_ = tx_[y1:y1 + s2.shape[0], x1:x1 + s2.shape[1]]; r_[..., :3] = r_[..., :3] * (1 - al) + s2[..., :3] * al; r_[..., 3:] = r_[..., 3:] * (1 - al) + al
    rz = lambda s, h_: cv2.resize(s, (round(s.shape[1] * h_ / s.shape[0]), h_), interpolation=cv2.INTER_AREA)
    pc(rz(nas, 132), 138, 762, 2, .5); pc(rz(hil, 132), 942, 762, 2, .5); pc(letra('CLÁSSICO', 168, BR), 540, 762, 4, .35)
    pc(letra('AL NASSR X AL HILAL', 56, BR, 6), 540, 880, 7); pc(letra('SEXTA 01/01', 208, AM), 540, 996, 9, .3)
    pc(letra('13H30', 118, BR), 262, 1136, 14); pc(letra('HORÁRIO DE BRASÍLIA', 32, BR, 2), 262, 1206, 16); fio = np.zeros((118, 4, 4), np.uint8); fio[:] = (*AM, 255); pc(fio, 540, 1160, 16)
    pc(letra('NA TELA DO', 36, AM, 4), 815, 1104, 18); pc(rz(g, 104), 815, 1176, 18)
    M = cv2.getRotationMatrix2D((W / 2, 960), np.degrees(np.arctan(.14)), 1 + .02 * t / 5); tt = cv2.warpAffine(tx_, M, (W, H), flags=cv2.INTER_CUBIC); al = np.clip(tt[..., 3:], 0, 1); br = np.exp(-((xx + yy * .4 - (t * 1500 - 700)) / 120) ** 2)[..., None]; q = q * (1 - al) + np.clip(tt[..., :3] + 120 * br * al, 0, 255)
    q = tela(q, faiscas(n, (1, .68, .28), 1.) * .8);
    q = R.aberra(q, (8 - i) * 3); return q + 255 * (1 - i / 8) ** 1.5 if i < 8 else q
def onde(n): return next(((s[0], n - fr(s[2])) for s in S if fr(s[2]) <= n < fr(s[3])), None)
def quadro(n):
    if n >= FIM0: q = filme(final(n - FIM0), n); return np.clip(q * min(1, (NTOT - n) / 8), 0, 255).astype(np.uint8)
    return np.clip(cola(filme(plano(*onde(n)), n), R.mosca(), 874, 150, 1, False), 0, 255).astype(np.uint8)
def mini(n): im = cv2.resize(quadro(n), (270, 480), interpolation=cv2.INTER_AREA).copy(); w = onde(n); cv2.putText(im, f'{w[0] if w else "fim"} {n}', (4, 472), 0, .5, (0, 255, 0), 1); return im
def folha(ns, saida, col=9):
    with ProcessPoolExecutor(4) as ex: r = list(ex.map(mini, ns, chunksize=max(1, min(3, len(ns) // 4))))
    while len(r) % col: r.append(r[0] * 0)
    cv2.imwrite(saida, np.vstack([np.hstack(r[j:j + col]) for j in range(0, len(r), col)])[..., ::-1], [1, 86])
def bloco(a):
    j, n0, n1 = a; s = f'{T}/seg/e{j:02d}.mkv'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '1', s], stdin=subprocess.PIPE)
    for n in range(n0, n1): p.stdin.write(quadro(n).tobytes())
    p.stdin.close(); p.wait(); return j
if __name__ == '__main__':
    m = sys.argv[2]
    if m == 'prep':
        ids = [a for a in sys.argv[3:] if a in IDX] or list(IDX)
        with ProcessPoolExecutor(4) as ex: [print(*r, flush=True) for r in ex.map(prep, [(i, '--rapido' in sys.argv) for i in ids])]
    elif m == 'folha': ids = sys.argv[4:] or list(IDX); folha([fr(IDX[i][2]) + int((fr(IDX[i][3]) - fr(IDX[i][2]) - 1) * u) for i in ids for u in (.12, .5, .85)], sys.argv[3])
    elif m == 'quadro': folha([int(x) for x in sys.argv[3].split(',')], sys.argv[4])
    elif m == 'capa': cv2.imwrite(sys.argv[3], np.clip(cola(filme(final(119), 882), R.mosca(), 874, 150, 1, False), 0, 255).astype(np.uint8)[..., ::-1], [1, 92])
    elif m == 'render':
        os.makedirs(T + '/seg', exist_ok=True); L = list(range(0, NTOT, 24)); js = [(j, a, min(a + 24, NTOT)) for j, a in enumerate(L)]
        with ProcessPoolExecutor(4) as ex: [print(r, end=' ', flush=True) for r in ex.map(bloco, js)]
        open(T + '/seg/e.txt', 'w').write(''.join(f"file 'e{j:02d}.mkv'\n" for j, *_ in js)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', T + '/seg/e.txt', '-c', 'copy', T + '/mudo2.mkv'], check=True); print('ok', NTOT)
