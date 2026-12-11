"""Vinheta "Central do Robozão" (16:9, 10 s) a partir dos quadros desenhados que o dono mandou.

Uso: python3 gerar.py [--so-quadros 0.3,2.8,...]  -> render/video.mp4 (sem áudio) ou snapshots em render/snap/
Áudio: ver audio.py.  Recorte do logo: recortar_logo.py.
"""
import math, subprocess, sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

W, H, FPS, DUR = 1920, 1080, 30, 12.0
# ajuste 2: glitch do chute mais curto (0,85 s) -> tudo depois adianta 0,25 s; quadro final com o logo fica ~3,5 s
CORTE_G1, ADIANTA = 3.55, 0.25
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
REPO = os.path.abspath(os.path.join(A, '..', '..', '..', '..'))

_cache = {}
def img(n):
    if n not in _cache:
        _cache[n] = Image.open(f'{A}/frames/{n}.jpg').convert('RGB')
    return _cache[n]

LOGO = Image.open(f'{A}/logo.png').convert('RGBA')
# ajuste 1: sem mosca; glitch só no personagem (máscaras de mascaras.py, em coordenadas do quadro inteiro)
MASK = {k: Image.open(f'{A}/mask_{k}.png').convert('L') for k in ('f06', 'f09')}

def ease_out(p): return 1 - (1 - p) ** 3
def ease_io(p): return p * p * (3 - 2 * p)
def lerp(a, b, p): return a + (b - a) * p
def clamp(x, a, b): return max(a, min(b, x))

# ---------------------------------------------------------------- câmera
def view(im, cx, cy, z, rot=0.0, dx=0.0, dy=0.0):
    """Recorte de câmera: (cx,cy) centro normalizado na imagem; z=1 cobre o quadro; rot em graus; dx,dy tremor em px."""
    sw, sh = im.size
    s = max(W / sw, H / sh) * z
    th = math.radians(rot)
    # meia janela visível em px da fonte (com folga de rotação/tremor) -> centro sempre dentro, sem borda preta
    hw = (W / 2 * math.cos(abs(th)) + H / 2 * math.sin(abs(th)) + abs(dx)) / s
    hh = (H / 2 * math.cos(abs(th)) + W / 2 * math.sin(abs(th)) + abs(dy)) / s
    Cx = clamp(cx * sw, hw, sw - hw) if hw < sw / 2 else sw / 2
    Cy = clamp(cy * sh, hh, sh - hh) if hh < sh / 2 else sh / 2
    a, b = math.cos(th) / s, -math.sin(th) / s
    d, e = math.sin(th) / s, math.cos(th) / s
    ox, oy = W / 2 + dx, H / 2 + dy
    c = Cx - a * ox - b * oy
    f = Cy - d * ox - e * oy
    out = im.transform((W, H), Image.AFFINE, (a, b, c, d, e, f), resample=Image.BICUBIC)
    # posição de um ponto da fonte (normalizado) no quadro de saída (para a rede do gol)
    def to_out(px, py):
        X, Y = px * sw - Cx, py * sh - Cy
        # inversa da rotação
        u = (math.cos(th) * X + math.sin(th) * Y) * s + ox
        v = (-math.sin(th) * X + math.cos(th) * Y) * s + oy
        return u, v
    return out, to_out

# impactos: (tempo, força px, duração s)
IMPACTOS = [(0.0, 26, .35), (0.42, 14, .2), (0.84, 14, .2), (1.26, 14, .2), (1.68, 14, .2), (2.10, 34, .45),
            (2.70, 12, .2), (3.80, 40, .6), (5.20, 22, .35), (6.00, 12, .2), (7.40, 14, .25), (8.70, 46, .55)]
def tremor(t):
    rng = np.random.default_rng(int(round(t * FPS)) + 7)
    dx = dy = rot = 0.0
    for t0, amp, du in IMPACTOS:
        if 0 <= t - t0 < du:
            k = (1 - (t - t0) / du) ** 2 * amp
            jx, jy, jr = rng.uniform(-1, 1, 3)
            dx += jx * k; dy += jy * k; rot += jr * k * 0.03
    return dx, dy, rot

# ---------------------------------------------------------------- efeitos
def glitch(arr, g, t, outro=None, mask=None):
    """arr uint8 HxWx3. g 0..1. outro: quadro da outra versão (faixas dele aparecem no meio)."""
    if g <= 0.01:
        return arr
    rng = np.random.default_rng(int(t * FPS * 13) + 3)
    out = arr.copy()
    # faixas deslocadas (e algumas trazendo o outro quadro)
    linhas = np.where(mask.max(1) > 60)[0] if mask is not None else None
    cols = np.where(mask.max(0) > 60)[0] if mask is not None else None
    ylo, yhi = (int(linhas[0]), int(linhas[-1])) if linhas is not None and len(linhas) else (0, H - 8)
    xlo, xhi = (int(cols[0]), int(cols[-1])) if cols is not None and len(cols) else (0, W)
    for _ in range(int(4 + g * 14)):
        y0 = int(rng.integers(ylo, max(ylo + 1, yhi - 8))); hgt = int(rng.integers(6, int(20 + g * 110)))
        y1 = min(H, y0 + hgt)
        sh = int(rng.normal(0, 30 + g * (160 if mask is None else 70)))
        src = outro if (outro is not None and rng.random() < 0.45) else arr
        out[y0:y1] = np.roll(src[y0:y1], sh, axis=1)
    # aberração cromática
    k = int(4 + g * 30)
    out[..., 0] = np.roll(out[..., 0], k, axis=1)
    out[..., 2] = np.roll(out[..., 2], -k, axis=1)
    # blocos ciano/amarelo digitais
    for _ in range(int(g * 10)):
        bw, bh = int(rng.integers(30, 260)), int(rng.integers(6, 40))
        x0 = int(rng.integers(xlo, max(xlo + 1, min(W - bw, xhi - bw // 2))))
        y0 = int(rng.integers(ylo, max(ylo + 1, min(H - bh, yhi - bh))))
        cor = np.array([0, 240, 255] if rng.random() < .6 else [255, 211, 24], np.float32)
        blk = out[y0:y0 + bh, x0:x0 + bw].astype(np.float32)
        out[y0:y0 + bh, x0:x0 + bw] = (blk * .45 + cor * .55).astype(np.uint8)
    # linhas de varredura
    out[::3] = (out[::3].astype(np.float32) * (1 - .35 * g)).astype(np.uint8)
    return out

def rede(arr, bx, by, tau):
    """Rede do gol balançando: onda radial a partir da bola (bx,by em px), tau = s desde o impacto."""
    if tau < 0 or tau > 1.3:
        return arr
    R = 700
    x0, x1 = int(max(0, bx - R)), int(min(W, bx + R))
    y0, y1 = int(max(0, by - R)), int(min(H, by + R))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dxv, dyv = xx - bx, yy - by
    r = np.sqrt(dxv * dxv + dyv * dyv) + 1e-3
    amp = 34 * math.exp(-tau * 3.2)
    onda = np.sin(r / 55.0 - tau * 26.0) * np.exp(-r / 380.0)
    # empurrão para dentro (a bola estufa a rede) + onda
    bojo = 26 * math.exp(-tau * 5) * np.exp(-(r / 260.0) ** 2)
    disp = amp * onda + bojo
    sx = np.clip(xx - dxv / r * disp, 0, W - 1.001)
    sy = np.clip(yy - dyv / r * disp, 0, H - 1.001)
    ix, iy = sx.astype(np.int32), sy.astype(np.int32)
    fx, fy = (sx - ix)[..., None], (sy - iy)[..., None]
    src = arr.astype(np.float32)
    p = (src[iy, ix] * (1 - fx) * (1 - fy) + src[iy, ix + 1] * fx * (1 - fy)
         + src[iy + 1, ix] * (1 - fx) * fy + src[iy + 1, ix + 1] * fx * fy)
    out = arr.copy()
    out[y0:y1, x0:x1] = p.astype(np.uint8)
    return out

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VINH = (1 - 0.32 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2, 0, 1))[..., None]
GRAOS = [np.random.default_rng(i).normal(0, 5, (H, W, 1)).astype(np.float32) for i in range(6)]

def acabamento(arr, t, flash=0.0):
    f = arr.astype(np.float32)
    f = (f - 128) * 1.06 + 128                      # um pouco mais de contraste (cara de HQ)
    f = f * VINH + GRAOS[int(t * FPS) % 6]
    if flash > 0:
        f = f * (1 - flash) + 255 * flash
    return np.clip(f, 0, 255).astype(np.uint8)

# logo por cima da imagem final, na parte de cima (como a referência do dono)
# ajuste 2: logo menor e no alto, acima da cabeça do jogador (topo da cabeça ~y 635)
LOGO_ESC, LOGO_CY = .53, 302

# ---------------------------------------------------------------- roteiro
# troca de uniformes: (início, fim, quadro, centro/zoom/rotação no início, no fim)
TROCAS = [
    (0.00, 0.42, 'f01', (.50, .47, 1.12, -1.0), (.47, .47, 1.06, 0.0)),
    (0.42, 0.84, 'f02', (.44, .47, 1.06, 1.0), (.52, .47, 1.10, 0.0)),
    (0.84, 1.26, 'f03', (.54, .48, 1.13, 0.0), (.50, .47, 1.06, -1.0)),
    (1.26, 1.68, 'f04', (.47, .47, 1.06, -1.0), (.53, .47, 1.11, 1.0)),
    (1.68, 2.10, 'f05', (.52, .48, 1.12, 1.0), (.48, .47, 1.06, 0.0)),
    (2.10, 2.70, 'f06_chute', (.48, .48, 1.16, 0.0), (.47, .48, 1.07, 0.0)),
]
# glitch chute <-> robô e salto 09 <-> 10: (quadro, duração)
# ajuste 2: trocas mais rápidas e termina humano (chute)
G1 = (2.70, [('f06_robo', .07), ('f06_chute', .05), ('f06_robo', .07), ('f06_chute', .05), ('f06_robo', .06),
             ('f06_chute', .04), ('f06_robo', .05), ('f06_chute', .04), ('f06_robo', .05), ('f06_chute', .37)])
G2 = (6.00, [('f09', .34), ('f10', .12), ('f09', .08), ('f10', .2), ('f09', .07), ('f10', .1), ('f09', .06),
             ('f10', .43)])
PAR = {'f06_robo': 'f06_chute', 'f06_chute': 'f06_robo', 'f09': 'f10', 'f10': 'f09'}
BOLA07 = (.665, .335)

def seq_em(seq, t):
    t0, itens = seq
    acc = t0
    for i, (n, d) in enumerate(itens):
        if t < acc + d or i == len(itens) - 1:
            return n, t - acc, acc, i
        acc += d

def quadro(t):
    if t >= CORTE_G1:
        t += ADIANTA
    dx, dy, rj = tremor(t)
    flash = 0.0
    # 1) trocas de uniforme
    for t0, t1, n, a, b in TROCAS:
        if t0 <= t < t1:
            p = ease_out((t - t0) / (t1 - t0))
            cx, cy, z, r = (lerp(a[i], b[i], p) for i in range(4))
            im, _ = view(img(n), cx, cy, z, r + rj, dx, dy)
            arr = np.asarray(im)
            k = (t - t0) * FPS
            flash = .75 if k < 1 else (.3 if k < 2 else 0)
            if n == 'f06_chute' and k < 4:
                flash = [1, .7, .4, .15][int(k)]
            return acabamento(arr, t, flash)
    # 2) glitch chute/robô e salto 09/10: o fundo fica parado, só o personagem falha
    for seq, t1, cam, fundo, mk in ((G1, 3.80, lambda p: (.48, .48, lerp(1.07, 1.14, p)), 'f06_chute', 'f06'),
                                    (G2, 7.40, lambda p: (.45, .47, lerp(1.06, 1.13, p)), 'f10', 'f09')):
        if seq[0] <= t < t1:
            n, tl, ts, i = seq_em(seq, t)
            p = ease_io((t - seq[0]) / (t1 - seq[0]))
            cx, cy, z = cam(p)
            im, _ = view(img(n), cx, cy, z, rj, dx, dy)
            imo, _ = view(img(PAR[n]), cx, cy, z, rj, dx, dy)
            bg, _ = view(img(fundo), cx, cy, z, rj, dx, dy)
            m, _ = view(MASK[mk].convert('RGB'), cx, cy, z, rj, dx, dy)
            k = tl * FPS
            g = 1.0 if k < 1 else (.65 if k < 2 else (.3 if k < 3 else .06))
            if i == 0 and k >= 3:
                g = .04
            if seq is G1 and i == len(seq[1]) - 1 and k >= 3:
                g = 0.0   # termina limpo, humano
            pers = glitch(np.asarray(im), g, t, np.asarray(imo), np.asarray(m)[..., 0])
            a = np.asarray(m)[..., :1].astype(np.float32) / 255
            # nos quadros de falha a máscara também treme um pouco (borda digital)
            arr = (pers * a + np.asarray(bg) * (1 - a)).astype(np.uint8)
            return acabamento(arr, t, .2 if (i == 0 and k < 1) else 0)
    # 3) gol: zoom batendo na bola, tremor e rede balançando
    if 3.80 <= t < 5.20:
        tl = t - 3.80
        p1 = ease_out(min(1, tl / .16))
        z = lerp(1.06, 1.30, p1) + tl * .07
        cx, cy = lerp(.55, BOLA07[0] - .03, p1), lerp(.48, BOLA07[1] + .06, p1)
        im, to_out = view(img('f07'), cx, cy, z, rj, dx, dy)
        bx, by = to_out(*BOLA07)
        arr = rede(np.asarray(im), bx, by, tl - .04)
        k = tl * FPS
        return acabamento(arr, t, [1, .75, .45, .2][int(k)] if k < 4 else 0)
    # 4) comemoração
    if 5.20 <= t < 6.00:
        p = ease_out((t - 5.20) / .8)
        im, _ = view(img('f08'), lerp(.48, .48, p), .47, lerp(1.14, 1.06, p), rj, dx, dy)
        k = (t - 5.20) * FPS
        return acabamento(np.asarray(im), t, .6 if k < 1 else (.25 if k < 2 else 0))
    # 5) frame 11 -> 13 com zoom out
    if 7.40 <= t < 8.05:
        p = ease_out((t - 7.40) / .65)
        im, _ = view(img('f11'), .5, lerp(.42, .48, p), lerp(1.55, 1.08, p), rj, dx, dy)
        k = (t - 7.40) * FPS
        return acabamento(np.asarray(im), t, .5 if k < 1 else 0)
    if 8.05 <= t < 8.70:
        p = ease_io((t - 8.05) / .65)
        im, _ = view(img('f13'), .5, lerp(.66, .5, p), lerp(1.7, 1.06, p), rj, dx, dy)
        # o clarão do estádio vira tela branca
        wf = clamp((t - 8.45) / .25, 0, 1) ** 2
        return acabamento(np.asarray(im), t, wf)
    # 6) logo com impacto
    tl = t - 8.70
    # camera shake bem sutil e contínuo no quadro final (logo mais, fundo menos)
    sx = 2.6 * math.sin(tl * 7.1) + 1.4 * math.sin(tl * 13.3 + 1.1)
    sy = 2.2 * math.sin(tl * 8.3 + .7) + 1.2 * math.sin(tl * 15.7 + 2.3)
    bg, _ = view(img('f13'), .5, .5, 1.06 + tl * .006, rj * .5, dx * .5 + sx * .4, dy * .5 + sy * .4)
    # escala: entra grande e bate (com leve repique), depois aproxima devagar
    if tl < .12:
        s = lerp(1.9, .93, ease_out(tl / .12))
    elif tl < .32:
        s = lerp(.93, 1.0, ease_io((tl - .12) / .2))
    else:
        s = 1.0 + (tl - .32) * .012
    s *= LOGO_ESC
    lw, lh = int(LOGO.width * s), int(LOGO.height * s)
    lg = LOGO.resize((lw, lh), Image.LANCZOS).rotate(.25 * math.sin(tl * 5.3), Image.BICUBIC)
    # brilho passando no cromado
    if .55 < tl < 1.05:
        q = (tl - .55) / .5
        la = np.asarray(lg).astype(np.float32)
        yv, xv = np.mgrid[0:lh, 0:lw].astype(np.float32)
        pos = lerp(-.3, 1.3, q) * (lw + lh)
        band = np.exp(-((xv + yv * .6 - pos) / 70) ** 2)[..., None]
        claro = (la[..., :3].mean(2, keepdims=True) > 120)
        la[..., :3] = np.clip(la[..., :3] + band * claro * 140, 0, 255)
        lg = Image.fromarray(la.astype(np.uint8), 'RGBA')
    fr = bg.convert('RGBA')
    fr.alpha_composite(lg, (int(W / 2 - lw / 2 + dx + sx), int(LOGO_CY - lh / 2 + dy + sy)))
    arr = np.asarray(fr.convert('RGB'))
    k = tl * FPS
    flash = [1, .8, .55, .3, .12][int(k)] if k < 5 else 0
    if tl < .1:  # aberração no impacto
        arr = glitch(arr, .5, t)
    return acabamento(arr, t, flash)

def com_mosca(arr):
    return Image.fromarray(arr)  # ajuste 1: sem mosca

if __name__ == '__main__':
    os.makedirs('render/snap', exist_ok=True)
    if '--so-quadros' in sys.argv:
        for ts in sys.argv[sys.argv.index('--so-quadros') + 1].split(','):
            com_mosca(quadro(float(ts))).save(f'render/snap/{float(ts):05.2f}.jpg', quality=88)
        sys.exit()
    n = int(DUR * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-tune', 'animation', '-pix_fmt', 'yuv420p',
                           'render/video.mp4'], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(np.asarray(com_mosca(quadro(i / FPS))).tobytes())
        if i % 30 == 0:
            print(i, flush=True)
    ff.stdin.close(); ff.wait()
