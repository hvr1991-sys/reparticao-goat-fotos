"""Mapa-múndi desenhado (Natural Earth, domínio público) com câmera em perspectiva, crianças fazendo o SIIIU e bola de papel voando."""
import json, math, os, random
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
ROXO, OURO, AMEIXA, BR, CI = (59, 0, 174), (255, 211, 24), (43, 4, 46), (255, 255, 255), (24, 200, 235)
E = 24                                   # px por grau
LO0, LO1, LA0, LA1 = -172, 190, -58, 80
mil = lambda la: 1.25 * math.degrees(math.log(math.tan(math.pi / 4 + .4 * math.radians(la))))
TW, TH = int((LO1 - LO0) * E), int((mil(LA1) - mil(LA0)) * E)
def xy(lo, la): return ((lo - LO0) * E, (mil(LA1) - mil(la)) * E)
PAISES = {'Brazil', 'Portugal', 'Nigeria', 'Saudi Arabia', 'Japan'}
def desenha():
    im = Image.new('RGB', (TW, TH), (66, 10, 186)); d = ImageDraw.Draw(im); r = random.Random(3)
    for lo in range(-165, 190, 15): d.line([xy(lo, LA0), xy(lo, LA1)], fill=(92, 40, 214), width=4)
    for la in range(-45, 80, 15): d.line([xy(LO0, la), xy(LO1, la)], fill=(92, 40, 214), width=4)
    for _ in range(420):                 # ondinhas à mão
        x, y = r.uniform(0, TW), r.uniform(0, TH)
        for k in range(3): d.arc([x + k * 34, y, x + k * 34 + 36, y + 22], 200, 340, fill=CI if r.random() < .5 else (140, 90, 240), width=4)
    fs = json.load(open('assets/mundo.json'))['features']; an = []
    for f in fs:
        g = f['geometry']; ps = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        if f['properties']['ADMIN'] == 'Antarctica': continue
        for p in ps: an.append((f['properties']['ADMIN'], [xy(*c[:2]) for c in p[0]]))
    for _, p in an: d.polygon([(x + 16, y + 26) for x, y in p], fill=AMEIXA); d.line([(x + 16, y + 26) for x, y in p + p[:1]], fill=AMEIXA, width=12)
    for n, p in an: d.line(p + p[:1], fill=AMEIXA, width=14, joint='curve')
    for n, p in an:
        c = CI if n in PAISES else [(255, 205, 20), (250, 190, 16), (255, 216, 60)][len(n) % 3]
        d.polygon(p, fill=c); d.line(p + p[:1], fill=AMEIXA if n in PAISES else (176, 110, 20), width=8 if n in PAISES else 4, joint='curve')
    return im
MIP = []
def carrega():
    if not MIP:
        if not os.path.exists('f/mapa.png'): os.makedirs('f', exist_ok=True); desenha().save('f/mapa.png', compress_level=1)
        MIP.append(Image.open('f/mapa.png').convert('RGB'))
        for _ in range(3): MIP.append(MIP[-1].reduce(2))
    return MIP
F, CX, CY = 1900., 540., 1400.
class Cam:
    """olha para o ponto (x, y) do mapa a uma distância D; pitch = inclinação; yaw = giro (graus)"""
    def __init__(s, lo, la, D, pitch, yaw, cy=CY, dx=0, dy=0):
        s.t = xy(lo, la); s.D, s.dx, s.dy = D, dx, dy + cy - CY; s.p, s.y = math.radians(pitch), math.radians(yaw)
    def proj(s, x, y, z=0.):
        X, Y = x - s.t[0], y - s.t[1]; c, q = math.cos(s.y), math.sin(s.y); X, Y = X * c - Y * q, X * q + Y * c
        cp, sp = math.cos(s.p), math.sin(s.p); yc = Y * cp - z * sp; zc = s.D - Y * sp - z * cp
        zc = max(zc, 1.); return CX + s.dx + F * X / zc, CY + s.dy + F * yc / zc, zc
    def fundo(s):
        m = carrega(); esc = s.D / F; n = 0 if esc < 1.5 else 1 if esc < 3 else 2 if esc < 6 else 3; k = 2 ** n
        # homografia mapa->tela (h) e a inversa que o PIL pede
        c, q, cp, sp = math.cos(s.y), math.sin(s.y), math.cos(s.p), math.sin(s.p); u0, v0 = CX + s.dx, CY + s.dy
        A = [[F * c - u0 * q * sp, -F * q - u0 * c * sp, u0 * s.D], [F * q * cp - v0 * q * sp, F * c * cp - v0 * c * sp, v0 * s.D], [-q * sp, -c * sp, s.D]]
        (a, b, e), (f, g, h), (i, j, l) = A
        I = [[g * l - h * j, e * j - b * l, b * h - e * g], [h * i - f * l, a * l - e * i, e * f - a * h], [f * j - g * i, b * i - a * j, a * g - b * f]]
        t = s.t; r2 = I[2]; r0 = [(I[0][m_] + t[0] * r2[m_]) / k for m_ in range(3)]; r1 = [(I[1][m_] + t[1] * r2[m_]) / k for m_ in range(3)]
        w = r2[2]; co = [v / w for v in (*r0, *r1, r2[0], r2[1])]
        return m[n].transform((W, H), Image.PERSPECTIVE, co, Image.BICUBIC, fillcolor=(43, 4, 90))
sm = lambda x: (lambda x: x * x * x * (x * (6 * x - 15) + 10))(max(0., min(1., x)))
# paradas: nome, sprite, lon, lat, instante do pouso, giro da câmera
P = [('BRASIL', 'br', -52, -11, 38.5, -9), ('PORTUGAL', 'pt', -8, 39.5, 40., 10), ('NIGÉRIA', 'ng', 8, 9, 41., -8), ('ARÁBIA SAUDITA', 'sa', 45, 24, 42., 9), ('JAPÃO', 'jp', 138, 36.5, 43., -9)]
TODOS, FIM = 44.5, 45.25
# câmera: t, lon, lat, D, pitch, yaw, altura do alvo na tela
K = [(36.6, 10, 25, 15500, 4, -58, 960), (37.9, 0, 18, 8600, 30, -38, 1000)]
for i, (_, _, lo, la, t, y) in enumerate(P): K += [(t - .12, lo, la, 1350, 44, y, CY), (t + (.75 if i == 0 else .42), lo, la, 1230, 41, y * .45, CY)]
K += [(TODOS - .15, 42, 16, 11200, 24, 48, 1010), (TODOS + .35, 42, 16, 10700, 22, 44, 1010), (FIM + .1, 60, 20, 17000, 5, 75, 960)]
def camera(t):
    for a, b in zip(K, K[1:]):
        if t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0]); k = sm(u); v = [p + (q - p) * k for p, q in zip(a[1:], b[1:])]
            v[2] = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * k)
            if a[3] < 2000 and b[3] < 2000 and a[1] != b[1]: v[2] *= 1 + (.6 + abs(a[1] - b[1]) / 70) * math.sin(math.pi * k)      # voo: sobe e desce
            return v
    return list(K[-1][1:])
@lru_cache(None)
def kid(n, pose):
    im = Image.open(f'assets/kid_{n}_{pose}.png'); im.load(); return im
def cam_t(t):
    dx = dy = 0
    for b in [p[4] for p in P] + [TODOS]:
        k = t - b
        if 0 <= k < .4: a = 26 * (1 - k / .4) ** 2; dx, dy = a * math.sin(k * 71), a * math.cos(k * 57)
    return Cam(*camera(t), dx, dy)
def bola(t):
    """posição (x, y, z) da bola: sai de uma parada e cai na outra no pouso"""
    ps = [(-20, 40, 37.3)] + [(p[2], p[3], p[4]) for p in P]
    for a, b in zip(ps, ps[1:]):
        t0 = a[2] + (.45 if a[2] > 38 else 0)
        if a[2] <= t < t0: return None
        if t0 <= t <= b[2]:
            u = sm((t - t0) / (b[2] - t0)) * .5 + .5 * (t - t0) / (b[2] - t0); A, B = xy(*a[:2]), xy(*b[:2]); d = math.hypot(A[0] - B[0], A[1] - B[1])
            return A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, (150 + .32 * d) * math.sin(math.pi * u) + 20
    return None
def quadro_mapa(t):
    c = cam_t(t); im = c.fundo(); d = ImageDraw.Draw(im)
    for _, _, lo, la, tl, _ in P:         # onda de choque no chão
        for b in (tl, tl + .16, TODOS):
            k = (t - b) / .75
            if 0 < k < 1:
                R = (60 + 900 * (1 - (1 - k) ** 3)) * (1 if b != TODOS else 1.6); x, y = xy(lo, la)
                pts = [c.proj(x + R * math.cos(a / 24 * math.pi), y + R * math.sin(a / 24 * math.pi))[:2] for a in range(49)]
                d.line(pts, fill=BR if b != tl + .16 else OURO, width=max(2, int(34 * (1 - k))), joint='curve')
    for q, cor in ((-1, CI), (0, OURO), (1, BR)):      # fitas atrás da bola
        pts = []
        for i in range(16):
            b = bola(t - i * .022)
            if not b: break
            x, y, z = c.proj(b[0], b[1], b[2] + q * 26 * math.sin(i * .5 + t * 9)); pts.append((x, y + q * 12 * i / 5))
        for i in range(len(pts) - 1): d.line(pts[i:i + 2], fill=cor, width=max(2, 20 - i))
    b = bola(t)
    if b:
        x, y, z = c.proj(*b); s = max(56, min(420, 210 * F / z * .75)); p = Image.open('assets/bola.png').resize((int(s), int(s)), Image.BICUBIC).rotate(-t * 500, Image.BICUBIC); im.paste(p, (int(x - s / 2), int(y - s / 2)), p)
    for n, k, lo, la, tl, _ in sorted(P, key=lambda p: c.proj(*xy(p[2], p[3]))[1]):
        x, y, z = c.proj(*xy(lo, la)); hh = 830 * (1250 / z) ** .56
        if t > tl + .6: hh *= max(min(1, max(0, (c.D - 2200) / 3000)), 1 - (t - tl - .6) / .2, .001)      # de perto, só a criança do país da vez
        if hh < 12: continue
        salto = 0; pose = 'b'; sx = sy = 1.; mostra = t >= tl - .5
        if not mostra or not -400 < x < W + 400: continue
        for q in (tl, TODOS):
            if q - .5 <= t < q:
                u = (t - q + .5) / .5; salto = hh * .55 * 4 * u * (1 - u) if q == TODOS else hh * 1.5 * (1 - u ** 2); pose = 'a'; sx = math.cos(u * 2 * math.pi) if q == tl else 1
            elif 0 <= t - q < .22: e = math.sin((t - q) / .22 * math.pi); sy = 1 - .16 * e; sx = 1 + .12 * e
        if pose == 'b' and t - tl > .25: sy = 1 + .012 * math.sin(t * 40)      # grita tremendo
        s = kid(k, pose); g = hh / kid(k, 'b').height; w = max(3, int(s.width * g * abs(sx))); h = int(s.height * g * sy)
        o = hh * .42 * (1 - min(.7, salto / hh * .5)); d.ellipse([x - o, y - o * .3, x + o, y + o * .3], fill=AMEIXA)
        p = s.resize((w, h), Image.BICUBIC if h > s.height * .5 else Image.BOX)
        if sx < 0: p = p.transpose(Image.FLIP_LEFT_RIGHT)
        im.paste(p, (int(x - w / 2), int(y - h - salto + hh * .03)), p)
    return im
@lru_cache(None)
def siu(tam, cor=OURO, borda=ROXO):
    f = ImageFont.truetype('assets/BarlowCondensed-Bold.ttf', tam); w = int(f.getlength('SIIIU!')); b = int(tam * .09)
    im = Image.new('RGBA', (w + 4 * b, int(tam * .72) + 4 * b), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = int(tam * .70) + 2 * b
    d.text((2 * b + b * .6, y + b * .7), 'SIIIU!', font=f, fill=AMEIXA, anchor='ls', stroke_width=b, stroke_fill=AMEIXA)
    d.text((2 * b, y), 'SIIIU!', font=f, fill=cor, anchor='ls', stroke_width=b, stroke_fill=borda); return im
def grito(im, t, b, tam, cx, cy, ang=-6, dur=1.):
    k = t - b
    if not 0 <= k < dur: return
    z = 1 + .2 * max(0, 1 - k / .14) ** 2 + .05 * k + .012 * math.sin(k * 60); z *= 1 - max(0, (k - dur + .12) / .12)
    if z < .05: return
    s = siu(tam); p = s.resize((max(1, int(s.width * z)), max(1, int(s.height * z))), Image.BICUBIC).rotate(ang + 1.5 * math.sin(k * 38), Image.BICUBIC, expand=True)
    im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
