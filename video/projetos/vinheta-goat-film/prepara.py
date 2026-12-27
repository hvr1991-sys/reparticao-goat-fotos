"""Gera formas.js: escudo e logo do GOAT em vetor (nítidos em qualquer zoom) e as linhas topográficas do fundo.
Precisa de: numpy pillow scipy potracer contourpy."""
import json, os
import numpy as np, potrace, contourpy
from PIL import Image
from scipy import ndimage as nd
A = os.path.dirname(os.path.abspath(__file__)); IMG = A + '/../../../kit/artes-goat/img/'
K = 4

def traca(m, tol=.5):
    c = potrace.Bitmap(~m).trace(turdsize=60, alphamax=1.0, opttolerance=tol)
    f = lambda p: f"{p.x/K:.1f} {p.y/K:.1f}"
    out = []
    for cv in c:
        s = "M" + f(cv.start_point)
        for g in cv.segments:
            s += f"L{f(g.c)}L{f(g.end_point)}" if g.is_corner else f"C{f(g.c1)} {f(g.c2)} {f(g.end_point)}"
        out.append(s + "Z")
    return "".join(out)

def carrega(n):
    im = Image.open(IMG + n).convert('RGBA')
    pre = np.asarray(im).astype(float); al = pre[..., 3:] / 255
    pm = Image.fromarray(np.dstack([pre[..., :3] * al, pre[..., 3]]).round().astype(np.uint8), 'RGBA').resize((im.width * K, im.height * K), Image.BICUBIC)
    a = np.asarray(pm).astype(float); al = a[..., 3]
    rgb = np.where(al[..., None] > 8, a[..., :3] / np.maximum(al[..., None] / 255, .03), 0).clip(0, 255)
    return rgb, al, im.size

rgb, al, tam = carrega('escudo-cor.png')
dentro = al > 128
amar = (rgb[..., 0] - rgb[..., 2]) > 90
pal = np.array([0, 105, 155, 178, 208, 255.])      # preto, cinzas, branco
h = np.histogram(rgb[..., 0][dentro & ~amar], bins=52, range=(0, 260))[0]
print('cinzas', [(i * 5, int(v)) for i, v in enumerate(h) if v > 15000])
idx = np.abs(rgb.mean(2)[..., None] - pal).argmin(2)
preto = dentro & ~amar & (rgb.max(2) < 52)
cam = [("#ffffff", traca(dentro))]
naobranco = dentro & (amar | (idx < 5))
cam.append(("#0b0b0b", traca(nd.binary_opening(naobranco, iterations=2))))
for i, c in ((1, "#696969"), (2, "#9b9b9b"), (3, "#b2b2b2"), (4, "#d0d0d0")):
    # cada tom inclui os mais claros vizinhos por baixo, para não abrir fresta
    m = nd.binary_opening(dentro & ~amar & (idx == i), iterations=3)
    cam.append((c, traca(m)))
cam.append(("#FFD318", traca(nd.binary_opening(dentro & amar, iterations=2))))
bord = traca(nd.binary_opening(dentro & ~amar & (idx == 5), iterations=2)); cam.append(("#ffffff", bord))
l, n = nd.label(preto); sz = nd.sum(preto, l, range(1, n + 1)); cab = l == (1 + int(np.argmax(sz)))
ys, xs = np.where(cab); print('cabeca', xs.min() / K, xs.max() / K, ys.min() / K, ys.max() / K)
rgb, al, tl = carrega('logo-preto.png')
topo = []
def linhas(sem, W, H, n, passo, esc):
    r = np.random.RandomState(sem); g = nd.gaussian_filter(r.randn(H // passo + 60, W // passo + 60), esc)[30:-30, 30:-30]
    g += nd.gaussian_filter(r.randn(H // passo + 60, W // passo + 60), esc * 2.2)[30:-30, 30:-30] * 2
    g = (g - g.min()) / np.ptp(g); fino, forte = "", ""
    cg = contourpy.contour_generator(z=g)
    for i, v in enumerate(np.linspace(.04, .96, n)):
        for ln in cg.lines(v):
            if len(ln) < 25: continue
            q = np.vstack([ln[::3], ln[-1:]]) * passo
            s = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in q)
            if i % 7 == 3: forte += s
            else: fino += s
    return [fino, forte]
dados = dict(escudo=cam, tamEscudo=tam, cabeca=traca(cab), logo=traca(al > 128), tamLogo=tl,
             topo=[linhas(11, 1500, 2300, 42, 10, 17), linhas(29, 1500, 2300, 36, 10, 15)])
open(A + '/formas.js', 'w').write('window.F=' + json.dumps(dados) + ';\n'); print(os.path.getsize(A + '/formas.js'))
