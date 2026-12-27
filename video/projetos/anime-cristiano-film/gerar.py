"""Monta o "Anime Cristiano": quadros dos clipes (f/<clipe>/NNN.jpg, 24 q/s) + câmera, transições, textos e cartaz.
python3 gerar.py            -> imagem.mkv (4 processos)      python3 gerar.py t1 t2 ...  -> quadros q/*.jpg para conferir
python3 gerar.py --capa     -> capa.jpg"""
import math, os, random, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageChops
import mapa
W, H, FPS, DUR = 1080, 1920, 30, 64.5
ROXO, OURO, AMEIXA, BR, CI = (59, 0, 174), (255, 211, 24), (43, 4, 46), (255, 255, 255), (24, 200, 235)
KIT = '../../../kit/artes-goat/img/'
os.chdir(os.path.dirname(os.path.abspath(__file__)))
@lru_cache(None)
def fonte(t): return ImageFont.truetype('assets/BarlowCondensed-Bold.ttf', t)
cl = lambda x, a=0., b=1.: max(a, min(b, x))
def pr(t, a, b): return cl((t - a) / (b - a))
def sai(x): return 1 - (1 - x) ** 3
def entra(x): return x ** 3
def io(x): return x * x * (3 - 2 * x)
@lru_cache(24)
def q(c, i): return Image.open(f'f/{c}/{i:03d}.jpg').convert('RGB')
def clipe(c, s): return q(c, int(cl(round(s * 24) + 1, 1, 121)))
def cam3(im, z, cx, cy, ang=0., px=540, py=960):
    """câmera livre: o ponto (cx, cy) do quadro vai para (px, py) da tela, com zoom z e giro ang; nunca mostra a borda"""
    a = math.radians(ang); c, s = math.cos(a), math.sin(a); hw, hh = (W / 2 * abs(c) + H / 2 * abs(s)), (W / 2 * abs(s) + H / 2 * abs(c)); z = max(z, 2 * hw / W, 2 * hh / H)
    ix, iy = 540 - px, 960 - py; mx, my = cx + (ix * c + iy * s) / z, cy + (-ix * s + iy * c) / z      # ponto no meio da tela
    mx, my = cl(mx, hw / z, W - hw / z), cl(my, hh / z, H - hh / z)
    return im.transform((W, H), Image.AFFINE, (c / z, s / z, mx - (540 * c + 960 * s) / z, -s / z, c / z, my - (-540 * s + 960 * c) / z), Image.BICUBIC)
def cam(im, z=1., cx=540, cy=960, dx=0, dy=0, fim=None):
    """zoom z em torno de (cx, cy) do quadro; dx, dy deslocam; a borda repete quando a imagem desce"""
    if z == 1 and not dx and not dy: return im.copy()
    o = im.transform((W, H), Image.AFFINE, (1 / z, 0, cx - (cx + dx) / z, 0, 1 / z, cy - (cy + dy) / z), Image.BICUBIC)
    topo = cy + dy - cy * z
    if topo > 0: o.paste(im.crop((0, 0, W, 3)).resize((6, 1), Image.BOX).resize((W, math.ceil(topo) + 1)), (0, 0))
    return o
def cor(im, c, a):
    return Image.blend(im, Image.new('RGB', im.size, c), cl(a)) if a > 0 else im
def riscos(im, p, sem):
    """troca de camisa: lascas brancas horizontais que varrem a tela (as da referência)"""
    r = random.Random(sem); d = ImageDraw.Draw(im)
    for _ in range(34):
        y = r.uniform(-40, H + 40); h = r.uniform(30, 120) * math.sin(math.pi * cl(p)); L = r.uniform(900, 2200)
        x = W + 900 - p * (W + 2600) + r.uniform(-500, 500)
        d.polygon([(x, y), (x + L * .4, y - h / 2), (x + L, y - h * .2), (x + L * .8, y + h * .2), (x + L * .3, y + h / 2)], fill=BR)
    return im
def raios(fundo, t, cores, n=16, x0=540, y0=960):
    im = Image.new('RGB', (W, H), fundo); d = ImageDraw.Draw(im); r = random.Random(7)
    for i in range(n):
        a = i / n * 2 * math.pi + t * .12 + r.uniform(-.12, .12); l = r.uniform(.004, .012)
        d.polygon([(x0, y0), (x0 + 2300 * math.cos(a - l), y0 + 2300 * math.sin(a - l)), (x0 + 2300 * math.cos(a + l), y0 + 2300 * math.sin(a + l))], fill=cores[i % len(cores)])
    for i in range(40):      # lasquinhas que correm para fora
        a = r.uniform(0, 2 * math.pi); k = (r.random() + t * r.uniform(.6, 1.1)) % 1; R = 620 + k * 900; c = 70 + 90 * k
        d.line([(x0 + R * math.cos(a), y0 + R * math.sin(a)), (x0 + (R + c) * math.cos(a), y0 + (R + c) * math.sin(a))], fill=BR, width=4)
    return im
@lru_cache(None)
def palavra(tx, tam, fg, bg):
    f = fonte(tam); w = int(f.getlength(tx)); cap = int(tam * .70); px, py = (int(tam * .16), int(tam * .15)) if bg else (0, 0)
    im = Image.new('RGBA', (w + 2 * px + 4, cap + 2 * py + int(tam * (.16 if bg else .42))), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = int(tam * .16)
    if bg: d.rectangle([0, y, w + 2 * px, y + cap + 2 * py - 1], fill=bg)
    d.text((px, y + py + cap), tx, font=f, fill=fg, anchor='ls'); return im
def texto(im, t, a, b, linhas, x=64, y=170, passo=.09, centro=False):
    """linhas: [(texto, tamanho, letra, caixa)]; palavra por palavra, sai seco subindo"""
    if not a <= t < b: return
    n = 0; sa = entra(pr(t, b - .18, b))
    for tx, tam, fg, bg in linhas:
        ps = [palavra(p, tam, fg, bg) for p in (tx.split() if not bg else [tx])]; esp = int(tam * .2)
        X = x if not centro else (W - sum(p.width for p in ps) - esp * (len(ps) - 1)) // 2
        for p in ps:
            k = pr(t, a + n * passo, a + n * passo + .16); n += 1
            if k > 0:
                al = min(k * 1.6, 1) * (1 - sa); m = p.getchannel('A').point(lambda v: int(v * al))
                if bg and k < 1:      # caixa abre da esquerda
                    c = max(1, int(p.width * sai(k))); im.paste(p.crop((0, 0, c, p.height)), (X, int(y - 40 * sa)), m.crop((0, 0, c, p.height)))
                else: im.paste(p, (X, int(y + 34 * (1 - sai(k)) - 40 * sa)), m)
            X += p.width + esp
        y += int(tam * (.70 + (.30 if bg else 0) + .20))
@lru_cache(None)
def png(p, w): i = Image.open(p).convert('RGBA'); return i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)
@lru_cache(None)
def heroi():
    i = Image.open('assets/pose.png').convert('RGBA'); a = i.getchannel('A'); m = a.point(lambda v: 255 * (v > 30))
    ImageDraw.floodfill(m, (768, 1200), 128); i.putalpha(ImageChops.multiply(a, m.point(lambda v: 255 * (v == 128))))
    i = i.crop((140, 728, 1442, 2005)); s = 1030 / i.width; return i.resize((1030, int(i.height * s)), Image.LANCZOS)
def cola(im, p, cx, cy, z=1.):
    if z != 1: p = p.resize((max(1, int(p.width * z)), max(1, int(p.height * z))), Image.BICUBIC)
    im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
def treme(t, b, f=22, d=.45):
    k = t - b
    return (0, 0) if k < 0 or k > d else (f * (1 - k / d) ** 2 * math.sin(k * 71), f * (1 - k / d) ** 2 * math.cos(k * 57))
def iris(de, para, r, cx, cy, borda=BR):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    o = de.copy(); ImageDraw.Draw(o).ellipse([cx - r - 22, cy - r - 22, cx + r + 22, cy + r + 22], fill=borda); o.paste(para, (0, 0), m); return o
def desce(im, d):
    """empurra a cena para baixo; o céu dourado continua espelhado em cima e abre espaço para o texto"""
    o = Image.new('RGB', (W, H)); o.paste(im, (0, d)); o.paste(im.crop((0, 0, W, d)).transpose(Image.FLIP_TOP_BOTTOM), (0, 0)); return o
DESCE = {13.5: 300, 12: 210, 17.5: 250, 16: 120}
# corridas: início, fim, clipe, segundo inicial e final do clipe, ano, clube, câmera (t 0-1 -> zoom, cx, cy, giro)
COR = [(12, 13.5, 'mu2', 1.2, 2.7, '2003', 'MANCHESTER UNITED', lambda u: (1.08, 560, 1000, 3 - 6 * u)),
       (13.5, 16, 'rm2', .25, 2.75, '2009', 'REAL MADRID', lambda u: (1.02, 540, 960, 0)),
       (16, 17.5, 'juv', .3, 2.3, '2018', 'JUVENTUS', lambda u: (2.3 - 1.25 * io(min(1, u * 1.8)), 620, 1560 - 560 * io(min(1, u * 1.8)), -7 + 7 * io(min(1, u * 1.8)))),
       (17.5, 18.75, 'mu2', 2.3, 3.45, '2021', 'DE VOLTA AO UNITED', lambda u: (1.05, 540, 1000, -3 + 6 * u)),
       (18.75, 20.05, 'nassr2', .15, 1.831, '2023', 'AL-NASSR', lambda u: (lambda v: (1.12 - .12 * io(v), 540, 960, 4 * math.sin(math.pi * 2 * v) * (1 - v)))(u * 1.3 / 3.75))]
T_BAT, T_PE, T_REDE, T_GOL, T_FESTA = 23.05, 23.3, 23.55, 24.05, 24.6      # pênalti: corrida | perna | pé na bola | atrás do gol | bola na rede | comemoração
def ano(im, t, a, b, n, c): texto(im, t, a, b, [(n, 230, ROXO, None), (c, 84 if len(c) < 12 else 66, BR, ROXO)], y=118, passo=.1)
@lru_cache(None)
def tinta(tx, tam, fg, borda=None):
    """palavra cheia com sombra dura: aguenta por cima de qualquer cena"""
    f = fonte(tam); w = int(f.getlength(tx)); e = int(tam * .05); im = Image.new('RGBA', (w + 4 * e, int(tam * .72) + 4 * e), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((2 * e + e, int(tam * .7) + 2 * e + e), tx, font=f, fill=AMEIXA, anchor='ls'); d.text((2 * e, int(tam * .7) + 2 * e), tx, font=f, fill=fg, anchor='ls'); return im
def base(im, p, k, y=6, x=540):
    p = p.resize((int(p.width * k), int(p.height * k)), Image.BICUBIC); im.paste(p, (int(x - p.width / 2), H - p.height + y), p)
def confete(im, t, a, cores, n=90):
    if t < a: return
    r = random.Random(5); d = ImageDraw.Draw(im)
    for i in range(n):
        v = r.uniform(500, 1150); x = r.uniform(0, W) + 60 * math.sin(t * 3 + i); y0 = r.uniform(-1500, -40); y = (y0 + v * (t - a)); s = r.uniform(12, 26); g = t * r.uniform(4, 9) + i
        if y > H + 40: y = (y + 40) % (H + 80) - 40
        if -40 < y and not (50 < x < 1030 and 90 < y < 810): d.polygon([(x + s * math.cos(g), y + s * .6 * math.sin(g)), (x + s * .5 * math.cos(g + 1.6), y + s * math.sin(g + 1.6)), (x - s * math.cos(g), y - s * .6 * math.sin(g)), (x - s * .5 * math.cos(g + 1.6), y - s * math.sin(g + 1.6))], fill=cores[i % len(cores)])
# final (v4): a menina da abertura sai de casa | entram no campo de mãos dadas (992, faltam 8) | ele entrega a bola | as bolas viram os zeros do 1000 no céu da rua
T_PORTA, T_TUNEL, T8, T_BOLA, T_CEU, T1000 = 51, 54, 56, 58, 60.25, 61
def poster992(t=56):
    """só a capa"""
    im = raios(ROXO, t * 1.8, [OURO, CI, BR]); cola(im, palavra('992', 725, OURO, None), 540, 590, 1.018); base(im, heroi(), 1.075); cola(im, palavra('GOLS', 250, ROXO, OURO), 540, 1590); return im
def tunel(t):
    """o número mora na luz do arco e a câmera avança com eles"""
    s = (t - T_TUNEL) * .95; u = (t - T_TUNEL) / (T_BOLA - T_TUNEL); im = clipe('tunel', s); tr = T_TUNEL + 1
    if t < T8:
        k = pr(t, T_TUNEL + .1, tr); n = 992 if k >= 1 else int(1 + 990 * (1 - (1 - k) ** 2.2)); z = 1 + (.22 * (1 - sai(pr(t, tr, tr + .2))) if k >= 1 else .02 * math.sin(t * 50))
        cola(im, palavra(str(n), 480, ROXO, None), 540, 500, z); p = pr(t, tr + .05, tr + .2)
        if p > 0: cola(im, palavra('GOLS', 120, OURO, ROXO), 540, 745, 1 + .4 * (1 - sai(p)))
    else:
        z = 1 + .6 * (1 - sai(pr(t, T8, T8 + .18))); cola(im, palavra('FALTAM', 130, ROXO, None), 540, 325, z); cola(im, palavra('8', 400, ROXO, None), 540, 545, z)
        p = pr(t, T8 + .35, T8 + .5)
        if p > 0: cola(im, palavra('PARA O MILÉSIMO', 96, OURO, ROXO), 540, 765, 1 + .3 * (1 - sai(p)))
    return cam3(im, 1 + .10 * u, 540, 900 - 60 * u, .8 * math.sin(u * math.pi * 2))
@lru_cache(None)
def bola(d, g): return Image.open('assets/bola_ouro.png').convert('RGBA').rotate(g, Image.BICUBIC).resize((d, d), Image.LANCZOS)
@lru_cache(None)
def um(h):
    """o 1 na mesma altura das bolas, com contorno para ler no céu"""
    f = fonte(int(h / .70)); w = int(f.getlength('1')); im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); ImageDraw.Draw(im).text((20, 20 + h), '1', font=f, fill=OURO, anchor='ls', stroke_width=9, stroke_fill=AMEIXA); return im
YN, DB = 655, 240
XB = [156, 361, 615, 869]      # centros: 1, 0, 0, 0
CHEGA = [T_CEU + .25, T_CEU + .42, T_CEU + .59, T1000]
def ceu1000(t):
    s = clipe6('telhado', t - T_CEU + .1 if t < T1000 else 2.6 + (t - T1000) * .97); im = s      # o clarão esconde o salto até a comemoração
    k = pr(t, T1000, T1000 + .3)
    if k > 0:                                  # luz que nasce atrás do número, só no céu
        r = raios((92, 30, 205), t * 1.6, [OURO, CI, (150, 90, 240)], x0=540, y0=YN); im = Image.composite(Image.blend(s, r, .85 * k), s, VEU)
        confete(im, t, T1000 + .03, [OURO, CI, BR, (150, 60, 220)], 70)
    pul = 1 + .10 * (1 - sai(pr(t, T1000, T1000 + .35))) if t >= T1000 else 1
    pul *= 1 + .012 * math.sin((t - T1000) * math.pi * 2) if t > T1000 + .5 else 1      # respira na batida
    for i, (x, b) in enumerate(zip(XB, CHEGA)):
        x = 540 + (x - 540) * pul
        if i == 0:
            p = pr(t, b - .2, b)
            if p > 0: cola(im, um(DB), x, YN, (1 + 2.2 * (1 - p ** 2)) * pul)
        elif i < 3:
            p = pr(t, b - .3, b)
            if p > 0: cola(im, bola(DB, int(-220 * (1 - p)) - 24 * i), x, YN - 900 * (1 - p ** 2), pul)
        else:                                  # a bola da menina: enche a tela e voa até o último zero
            p = io(pr(t, T_CEU, b)); d = int(DB * pul + (2500 - DB) * (1 - p) ** 2.6); cola(im, bola_g(d, int(-300 * (1 - p) ** 2)), 540 + (x - 540) * p, 960 + (YN - 960) * p)
    if t >= T1000:
        k = pr(t, T1000 + .12, T1000 + .34)
        if k > 0: cola(im, png(KIT + 'logo-amarelo.png', 430), 540, 215 - 60 * (1 - sai(k)), .7 + .3 * sai(k))
        texto(im, t, T1000 + .5, 99, [('RUMO AO GOL', 150, BR, None)], y=350, passo=.12, centro=True)
    return im
def bola_g(d, g):
    if d <= 700: return bola(d, g) if d == DB else Image.open('assets/bola_ouro.png').convert('RGBA').rotate(g, Image.BICUBIC).resize((d, d), Image.BICUBIC)
    return Image.open('assets/bola_ouro.png').convert('RGBA').rotate(g, Image.BICUBIC).resize((d, d), Image.BILINEAR)
def clipe6(c, s): return q(c, int(cl(round(s * 24) + 1, 1, 144))).copy()
VEU = Image.new('L', (1, H)); VEU.putdata([int(255 * cl((960 - y) / 220)) for y in range(H)]); VEU = VEU.resize((W, H))
def cena(t):
    if t < 4:                                   # logo no céu -> desce até a rua -> entra pela janela da casa
        s = clipe('voo', max(0, t - .6) * 1.47); d = 1500 * (1 - io(pr(t, .5, 1.1)))
        im = cam(s, 1, 540, 960, 0, d)
        if d > 5: cola(im, png(KIT + 'logo-amarelo.png', 560), 540, 860 - 1500 + d, 1 + .25 * (1 - sai(pr(t, 0, .2))) + .03 * t)
        texto(im, t, 1.3, 3.9, [('TODA CRIANÇA', 134, BR, None), ('TEM UM HERÓI', 134, ROXO, OURO)], y=190)
        return im
    if t < 8:                                   # a câmera dá a volta na menina e ele sai da TV
        if t < 5.0:                             # mergulho no rosto dela, a luz da TV toma a tela
            u = io(pr(t, 4, 5.0)); im = cam3(clipe('tv2', .25 + (t - 4) * .75), 1 + 1.5 * u, 540, 960 + 190 * u, -5 * u); im = cor(im, OURO, .85 * entra(pr(t, 4.55, 5.0)))
        else:                                   # virada seca para trás dela: a tela abre e ele sai
            u = pr(t, 5.0, 5.7); z = 1.55 - .5 * sai(u) + .10 * io(pr(t, 5.7, 7.5)); im = cam3(clipe('tv2', 2.72 + (t - 5.0) * .92), z, 540 + 150 * (1 - sai(u)), 960, 9 * (1 - sai(u)))
            im = cor(im, OURO, .85 * (1 - pr(t, 5.0, 5.3))); im = cam(im, 1 + 7 * entra(pr(t, 7.5, 8)), TVX, TVY) if t > 7.5 else im
        texto(im, t, 6.2, 7.6, [('O DELA', 130, BR, None), ('SAIU DA TELA', 130, ROXO, OURO)], y=130); return cor(im, OURO, pr(t, 7.8, 8))
    if t < 12:                                  # Madeira -> Sporting
        d = 170 * (1 - io(pr(t, 9.55, 10.15))); im = cam(clipe('madeira', (t - 8) * 1.24), 1 + 1.2 * (1 - sai(pr(t, 8, 8.4))), 540, 700, 0, d)
        if t > 10.2: u = io(pr(t, 10.2, 12)); im = cam3(im, 1 + .28 * u, 560, 1000, -5 * u)
        texto(im, t, 8.25, 9.65, [('TUDO COMEÇOU', 120, ROXO, None), ('NA ILHA DA MADEIRA', 104, OURO, ROXO)], y=118)
        im = cor(im, BR, .75 * math.sin(math.pi * pr(t, 9.15, 9.65))); ano(im, t, 10.25, 12, '2002', 'SPORTING'); return cor(im, OURO, 1 - pr(t, 8, 8.25))
    if t < 20.05:
        for a, b, c, s0, s1, n, cb, f in COR:
            if a <= t < b:
                u = (t - a) / (b - a); z, cx, cy, g = f(u); im = cam3(clipe(c, s0 + (s1 - s0) * u), z + .12 * (1 - sai(pr(t, a, a + .3))), cx, cy, g); 
                d = DESCE.get(a, 0) * ((1 - io(pr(t, 13.95, 14.3)) + io(pr(t, 15.28, 15.55))) if c == 'rm2' else 1)
                if d >= 1: im = desce(im, int(d))
                for x, y in {'rm2': [(a + .1, a + .7), (a + 1.9, b)], 'juv': [(a + .55, b)], 'nassr2': [(a + .1, 20.95)]}.get(c, [(a + .1, b)]): ano(im, t, x, y, n, cb)
                return im
    if t < T_BAT:                               # pênalti do 992: respira, corre com peso e arma a perna; a câmera vai atrás dele
        s = (t - 20.05) * .6875 if t < 21.65 else 1.1 + (t - 21.65); u = io(pr(t, 22.35, T_BAT)); im = cam3(clipe('corrida40', s), 1.06 + .27 * u, 540 + 60 * u, 906 + 150 * u, 1.2 * math.sin((t - 20.05) * 2.1) * u)
        ano(im, t, 18.85, 20.95, '2023', 'AL-NASSR'); texto(im, t, 21.2, 22.7, [('SUPERCOPA', 130, ROXO, None), ('23.12.2026', 100, OURO, ROXO)], y=130); return im
    if t < T_REDE:                              # rente à grama: o pé pega na bola e ela some do quadro
        s = .33 + (t - T_BAT) if t < T_PE else .58 + (t - T_PE) * 2
        sx, sy = treme(t, T_PE, 26, .3); im = cam3(clipe('batida', s), 1.15 + .06 * pr(t, T_BAT, T_PE), 640, 1130, -2); im = cam(im, 1.04, 540, 960, sx, sy) if sx else im
        return cor(im, BR, .5 * (1 - pr(t, T_PE, T_PE + .1)) if t >= T_PE else 0)
    if t < T_FESTA:                             # de trás do gol: meio segundo de voo, goleiro no canto errado, rede estufa
        s = 1.45 + (t - T_REDE) * 1.94 if t < T_GOL else 2.42 + (t - T_GOL)
        sx, sy = treme(t, T_GOL, 34, .5); u = io(pr(t, T_REDE, T_GOL)); im = cam3(clipe('rede', s), 1.04 + .10 * u + .06 * pr(t, T_GOL, T_FESTA), 540 + 60 * u, 960 - 60 * u, 1.5 * u)
        im = cam(im, 1.04, 540, 960, sx, sy) if sx else im; return cor(im, BR, .6 * (1 - pr(t, T_GOL, T_GOL + .16)) if t >= T_GOL else 0)
    if t < 26:                                  # corre para a câmera e soca o ar
        u = pr(t, T_FESTA, 26); im = cam3(clipe('festa', 1.8 + (t - T_FESTA) * .83), 1.2 + .04 * (1 - u) + .08 * (1 - sai(pr(t, T_FESTA, T_FESTA + .25))), 560, 800, 1.5 * math.sin(math.pi * 2 * u))
        texto(im, t, 24.9, 26, [('GOL 992', 250, OURO, ROXO)], y=1500, centro=True); return im
    if t < 32:                                  # a foto vira capa de jornal, o jornal vira bola
        s = (t - 26) * .3 if t < 28 else .6 + (t - 28) * .74 if t < 30.3 else 2.3 + (t - 30.3) * 1.12
        sx, sy = treme(t, 28); z = 1 + 1.7 * (1 - io(pr(t, 26, 28)) ** .8); im = cam(clipe('jornal', s), max(z, 1.02 if sx else 1), 468, 1030, sx, sy)
        if t > 28.2: u = io(pr(t, 28.2, 30.3)); v = io(pr(t, 30.3, 32)); im = cam3(im, 1 + .16 * u + .45 * v, 540, 960 - 190 * u - 10 * v, 3 * u - 9 * v)
        return cor(im, BR, 1 - pr(t, 26, 26.25))
    if t < 36:
        z = 1 + 2.2 * entra(pr(t, 35.4, 36)); im = cam(clipe('praia', (t - 32) * 1.24), z, 540, 760); u = io(pr(t, 32, 35.4)); u *= 1 - pr(t, 35.4, 35.8)
        if u > 0: im = cam3(im, 1 + .2 * u, 540, 1100, 4 * math.sin(math.pi * u))
        texto(im, t, 32.5, 35, [('O GOL 992', 140, BR, None), ('VIROU BRINCADEIRA', 108, ROXO, OURO)], y=170); return im
    if t < 45.25:                               # a bola abre as fitas, a câmera recua e aparece o mapa-múndi; SIIIU em cada país
        if t < 37.05:
            im = cam(clipe('fitas', (t - 36) * 1.6), 1 + 1.6 * (1 - sai(pr(t, 36, 36.4))), 540, 960)
            if t >= 36.6: im = iris(im, mapa.quadro_mapa(t), 1250 * io(pr(t, 36.6, 37.05)), 540, 960)
        else: im = mapa.quadro_mapa(t)
        texto(im, t, 36.2, 38.05, [('EM TODO CANTO', 116, ROXO, BR), ('DO MUNDO', 116, ROXO, OURO)], y=190)
        for i, p in enumerate(mapa.P):
            f = mapa.P[i + 1][4] - .22 if i < 4 else 43.95
            texto(im, t, p[4] - .25, f, [(p[0], 104, ROXO, BR)], y=130); mapa.grito(im, t, p[4], 330, 480, 462, dur=f - p[4])
        mapa.grito(im, t, mapa.TODOS, 380, 540, 490, dur=.8)
        if t > 44.95: im = cor(cam(im, 1 + 3 * entra(pr(t, 44.9, 45.25)), 540, 960), OURO, pr(t, 45.05, 45.25))
        return im
    if t < 48:
        im = cam(clipe('criancas_v4', (t - 45.25) * 1.5), 1 + .7 * (1 - sai(pr(t, 45.25, 45.9))) + 6 * entra(pr(t, 47.5, 48)), 540, 640); im = cor(im, OURO, 1 - pr(t, 45.25, 45.5))
        texto(im, t, 45.6, 47.6, [('TEM UMA CRIANÇA', 110, ROXO, BR), ('SONHANDO COM O 7', 110, OURO, ROXO)], y=170); return cor(im, OURO, pr(t, 47.75, 48))
    if t < 51:                                  # o menino da Madeira e quem ele virou
        u = io(pr(t, 49.2, 50.2)); im = cam3(clipe('ceu', (t - 48) * 1.6), 1.8 - .1 * pr(t, 48, 49.2) - .5 * u, 520, 1480 - 700 * u, 3 * (1 - u)); z = 1 + 5 * entra(pr(t, 50.6, 51)); im = cam(im, z, 520, 520) if z > 1 else im
        texto(im, t, 48.2, 49.65, [('TODO HERÓI', 150, ROXO, BR), ('JÁ FOI CRIANÇA', 130, OURO, ROXO)], y=130); return cor(im, OURO, max(1 - pr(t, 48, 48.25), pr(t, 50.8, 51)))
    if t < T_TUNEL:                             # a menina da abertura sai de casa com a bola e a rua vai atrás
        u = (t - T_PORTA) / 3; im = cam3(clipe('porta', .1 + (t - T_PORTA) * 1.25), 1.45 - .35 * sai(pr(t, T_PORTA, T_PORTA + .6)) + .06 * u, 540, 1080 - 60 * u, 3 * math.sin(u * math.pi * 1.5 + .6))
        texto(im, t, T_PORTA + .3, T_TUNEL - .3, [('AGORA É A VEZ', 124, ROXO, BR), ('DE QUEM SONHOU', 124, ROXO, OURO)], y=130); return cor(im, OURO, 1 - pr(t, T_PORTA, T_PORTA + .2))
    if t < T_BOLA:
        b = T8 if t >= T8 else T_TUNEL + 1; sx, sy = treme(t, b); im = tunel(t); im = cam(im, 1.04, 540, 960, sx, sy) if sx else im
        im = cor(im, BR, .7 * (1 - pr(t, b, b + .2)) if t >= b else 0); m = entra(pr(t, T_BOLA - .4, T_BOLA)); im = cam(im, 1 + 5 * m, 540, 860) if m > 0 else im
        return cor(im, OURO, pr(t, T_BOLA - .15, T_BOLA))
    if t < T_CEU:                               # ele entrega a bola; a câmera mergulha nela
        s = .8 + (t - T_BOLA) * .78; m = entra(pr(t, T_CEU - .6, T_CEU)); im = cam3(clipe('entrega', s), 1.06 + .10 * io(pr(t, T_BOLA, T_CEU - .6)), 600, 880, -1.5 + 1.5 * pr(t, T_BOLA, T_CEU)); im = cam(im, 1 + 8 * m, 700, 1262) if m > 0 else im
        texto(im, t, T_BOLA + .25, T_CEU - .4, [('O SONHO PASSA', 116, ROXO, BR), ('DE MÃO EM MÃO', 116, ROXO, OURO)], y=118)
        return cor(cor(im, OURO, 1 - pr(t, T_BOLA, T_BOLA + .25)), (236, 180, 36), .9 * pr(t, T_CEU - .2, T_CEU))
    sx, sy = treme(t, T1000, 40, .6); im = ceu1000(t); im = cam(im, 1.05, 540, 960, sx, sy) if sx else im; return cor(im, BR, .8 * (1 - pr(t, T1000, T1000 + .22)) if t >= T1000 else 0)
TVX, TVY = 600, 700
TROCAS = [12, 13.5, 16, 17.5, 18.75, 20.05, 54]
def quadro(t):
    im = cena(t)
    for i, b in enumerate(TROCAS):
        if abs(t - b) < .17: riscos(im, (t - b + .17) / .34, i)
    if 1.1 <= t < T_CEU - .35 and not 14.2 <= t < 15.3 and not 26 <= t < 28 and not T_BAT <= t < T_REDE:    # no close da batida a bola subiria por cima dela; na virada do jornal a manchete passaria pela mosca 
        m = png(KIT + 'mosca-goat.png', 150)      # em fundo claro a mesma mosca vai em ameixa
        im.paste(AMEIXA if 8.1 <= t < 32 or 45.1 <= t < T_TUNEL or T_BOLA - .2 <= t else m, (W - 56 - 150, 150), m)
    return im
def pedaco(a):
    k, i, j = a; p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 8 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 p{k}.mkv'.split(), stdin=subprocess.PIPE)
    for n in range(i, j): p.stdin.write(quadro(n / FPS).tobytes())
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--capa':
        im = poster992(); m = png(KIT + 'mosca-goat.png', 150); im.paste(m, (W - 56 - 150, 150), m); im.save('capa.jpg', quality=92)
    elif len(sys.argv) > 1:
        os.makedirs('q', exist_ok=True)
        ts = [float(x) for x in sys.argv[1:]]; c = 8; o = Image.new('RGB', (c * 250, -(-len(ts) // c) * 444))
        with Pool(4) as p:
            for i, im in enumerate(p.map(quadro, ts)): o.paste(im.resize((250, 444)), (i % c * 250, i // c * 444))
        o.save('q/folha.jpg', quality=90)
    else:
        mapa.quadro_mapa(38)      # desenha f/mapa.png antes de dividir o trabalho
        N = int(DUR * FPS); K = 16; c = [N * i // K for i in range(K + 1)]
        with Pool(4) as p: p.map(pedaco, [(f'{i:02d}', c[i], c[i + 1]) for i in range(K)], chunksize=1)
        open('p.txt', 'w').write(''.join(f"file 'p{i:02d}.mkv'\n" for i in range(K)))
        subprocess.run('ffmpeg -v error -y -f concat -i p.txt -c copy imagem.mkv'.split(), check=True)
        for i in range(K): os.remove(f'p{i:02d}.mkv')
        os.remove('p.txt')
