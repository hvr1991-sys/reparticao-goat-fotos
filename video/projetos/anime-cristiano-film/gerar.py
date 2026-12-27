"""Monta o "Anime Cristiano": quadros dos clipes (f/<clipe>/NNN.jpg, 24 q/s) + câmera, transições, textos e cartaz.
python3 gerar.py            -> imagem.mkv (4 processos)      python3 gerar.py t1 t2 ...  -> quadros q/*.jpg para conferir
python3 gerar.py --capa     -> capa.jpg"""
import math, os, random, subprocess, sys
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageChops
W, H, FPS, DUR = 1080, 1920, 30, 50.0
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
# corridas: início, fim, clipe, ano, clube
COR = [(12, 13.5, 'mu', '2003', 'MANCHESTER UNITED'), (13.5, 16, 'rm', '2009', 'REAL MADRID'), (16, 17.5, 'juv', '2018', 'JUVENTUS'),
       (17.5, 18.75, 'mu', '2021', 'DE VOLTA AO UNITED'), (18.75, 22.5, 'nassr', '2023', 'AL-NASSR')]
def ano(im, t, a, b, n, c): texto(im, t, a, b, [(n, 230, ROXO, None), (c, 84 if len(c) < 12 else 66, BR, ROXO)], y=118, passo=.1)
def poster(t, capa=False):
    im = raios(ROXO, t, [OURO, CI, BR]); s1 = t < 44; b = 42 if s1 else 44
    z = 1 + .35 * (1 - sai(pr(t, b, b + .22))) + .015 * (t - b); 
    if s1 or capa: cola(im, palavra('992', 770, OURO, None), 540, 590, z)
    else:
        cola(im, palavra('FALTAM', 230, BR, None), 540, 250, z); cola(im, palavra('8', 760, OURO, None), 540, 690, z)
    h = heroi(); k = 1 + .02 * (t - 42); hh = int(h.height * k); im.paste(h.resize((int(h.width * k), hh)), (int(540 - h.width * k / 2), H - hh + 6), h.resize((int(h.width * k), hh)))
    p = pr(t, b + .3, b + .5)
    if p > 0:
        c = palavra('GOLS' if s1 or capa else 'PARA O MILÉSIMO', 250 if s1 or capa else 150, ROXO, OURO); cola(im, c, 540, 1590, 1 + .3 * (1 - sai(p)))
    return im
def fecho(t):
    im = raios(OURO, t, [BR]); z = 1 + .5 * (1 - sai(pr(t, 46, 46.25)))
    cola(im, png(KIT + 'logo-preto.png', 720), 540, 700, z)
    texto(im, t, 46.7, 99, [('992 GOLS', 170, ROXO, None), ('FALTAM 8', 170, OURO, ROXO)], y=1010, passo=.14, centro=True); return im
def cena(t):
    if t < 4:                                   # parede com o logo -> desce até o menino no sofá
        s = clipe('sofa', max(0, t - .45) * 1.15); d = 240 + 1500 * (1 - io(pr(t, .45, 1.05)))
        im = cam(s, 1 + .02 * t, 540, 900, 0, d)
        cola(im, png(KIT + 'logo-amarelo.png', 560), 540, 860 - 1740 + d, 1 + .25 * (1 - sai(pr(t, 0, .2)))) if d > 240 else 0
        texto(im, t, 1.35, 4, [('TODA CRIANÇA', 134, BR, None), ('TEM UM HERÓI', 134, ROXO, OURO)], y=190)
        return im
    if t < 8:                                   # ele sai da TV
        z = 1 + 8 * entra(pr(t, 7.5, 8)); im = cam(clipe('tv', .45 + (t - 4) * 1.22), z, 593, 850)
        texto(im, t, 6.35, 7.6, [('O DELE', 130, BR, None), ('SAIU DA TELA', 130, ROXO, OURO)], y=130); return cor(im, OURO, pr(t, 7.8, 8))
    if t < 12:                                  # Madeira -> Sporting
        d = 170 * (1 - io(pr(t, 9.55, 10.15))); im = cam(clipe('madeira', (t - 8) * 1.24), 1 + 1.2 * (1 - sai(pr(t, 8, 8.4))), 540, 700, 0, d)
        texto(im, t, 8.25, 9.65, [('TUDO COMEÇOU', 120, ROXO, None), ('NA ILHA DA MADEIRA', 104, OURO, ROXO)], y=118)
        im = cor(im, BR, .75 * math.sin(math.pi * pr(t, 9.15, 9.65))); ano(im, t, 10.25, 12, '2002', 'SPORTING'); return cor(im, OURO, 1 - pr(t, 8, 8.25))
    if t < 22.5:
        for i, (a, b, c, n, cb) in enumerate(COR):
            if a <= t < b:
                im = cam(clipe(c, (t - a) * 1.15 + .1), 1.06 - .05 * sai(pr(t, a, a + .3)), 540, 1000); ano(im, t, a + .1, b, n, cb); return im
    if t < 26:                                  # pênalti do 992
        s = .3 + (t - 22.5) * 1.12 if t < 24.1 else 2.1 + (t - 24.1) * .75
        sx, sy = treme(t, 24.05); z = 1 + .75 * io(pr(t, 23.1, 24.0)) - .75 * io(pr(t, 24.55, 25.2))
        im = cam(clipe('penalti', s), max(z, 1.03 if sx else 1), 900, 1200, sx, sy)
        texto(im, t, 22.6, 23.5, [('SUPERCOPA', 130, ROXO, None), ('23.12.2026', 100, OURO, ROXO)], y=130)
        texto(im, t, 24.9, 26, [('GOL 992', 200, OURO, ROXO)], y=100); return cor(im, BR, .8 * (1 - pr(t, 24.05, 24.3)) if t >= 24.05 else 0)
    if t < 32:                                  # a foto vira capa de jornal, o jornal vira bola
        s = (t - 26) * .3 if t < 28 else .6 + (t - 28) * .74 if t < 30.3 else 2.3 + (t - 30.3) * 1.12
        sx, sy = treme(t, 28); z = 1 + 1.7 * (1 - io(pr(t, 26, 28)) ** .8); im = cam(clipe('jornal', s), max(z, 1.02 if sx else 1), 468, 1030, sx, sy)
        return cor(im, BR, 1 - pr(t, 26, 26.25))
    if t < 36:
        z = 1 + 2.2 * entra(pr(t, 35.4, 36)); im = cam(clipe('praia', (t - 32) * 1.24), z, 540, 760)
        texto(im, t, 32.5, 35, [('O GOL 992', 140, BR, None), ('VIROU BRINCADEIRA', 108, ROXO, OURO)], y=170); return im
    def kids(): return cam(clipe('criancas', max(0, t - 38) * 1.1), 1 + .03 * max(0, t - 38) + 7 * entra(pr(t, 41.4, 42)), 540, 640)
    if t < 38.5:
        im = cam(clipe('fitas', (t - 36) * .95), 1 + 1.6 * (1 - sai(pr(t, 36, 36.4))), 540, 960)
        if t >= 38: im = iris(im, kids(), 1250 * io(pr(t, 38, 38.5)), 540, 960)
        else: texto(im, t, 36.25, 38, [('EM TODO CANTO', 116, ROXO, BR), ('DO MUNDO', 116, ROXO, OURO)], y=190)
        return im
    if t < 42:
        im = kids(); texto(im, t, 38.7, 41.4, [('TEM UMA CRIANÇA', 110, ROXO, BR), ('SONHANDO COM O 7', 110, OURO, ROXO)], y=170); return cor(im, ROXO, pr(t, 41.7, 41.97))
    if t < 46:
        b = 42 if t < 44 else 44; sx, sy = treme(t, b); im = poster(t); im = cam(im, 1.03, 540, 960, sx, sy) if sx else im
        im = cor(im, BR, .85 * (1 - pr(t, b, b + .2)))
        return im
    f = fecho(t); return iris(poster(45.99), f, 1250 * io(pr(t, 46, 46.3)), 540, 700) if t < 46.3 else f
TROCAS = [12, 13.5, 16, 17.5, 18.75, 22.5]
def quadro(t):
    im = cena(t)
    for i, b in enumerate(TROCAS):
        if abs(t - b) < .17: riscos(im, (t - b + .17) / .34, i)
    if 1.05 <= t < 42 and not 26 <= t < 28:    # na virada do jornal a manchete passaria pela mosca 
        m = png(KIT + 'mosca-goat.png', 150)      # em fundo claro a mesma mosca vai em ameixa
        im.paste(AMEIXA if 8.1 <= t < 32 or 38.3 <= t else m, (W - 56 - 150, 150), m)
    return im
def pedaco(a):
    k, i, j = a; p = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf 8 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709 p{k}.mkv'.split(), stdin=subprocess.PIPE)
    for n in range(i, j): p.stdin.write(quadro(n / FPS).tobytes())
    p.stdin.close(); p.wait()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--capa':
        im = poster(43.9); m = png(KIT + 'mosca-goat.png', 150); im.paste(m, (W - 56 - 150, 150), m); im.save('capa.jpg', quality=92)
    elif len(sys.argv) > 1:
        os.makedirs('q', exist_ok=True)
        ts = [float(x) for x in sys.argv[1:]]; c = 8; o = Image.new('RGB', (c * 250, -(-len(ts) // c) * 444))
        with Pool(4) as p:
            for i, im in enumerate(p.map(quadro, ts)): o.paste(im.resize((250, 444)), (i % c * 250, i // c * 444))
        o.save('q/folha.jpg', quality=90)
    else:
        N = int(DUR * FPS); K = 16; c = [N * i // K for i in range(K + 1)]
        with Pool(4) as p: p.map(pedaco, [(f'{i:02d}', c[i], c[i + 1]) for i in range(K)], chunksize=1)
        open('p.txt', 'w').write(''.join(f"file 'p{i:02d}.mkv'\n" for i in range(K)))
        subprocess.run('ffmpeg -v error -y -f concat -i p.txt -c copy imagem.mkv'.split(), check=True)
        for i in range(K): os.remove(f'p{i:02d}.mkv')
        os.remove('p.txt')
