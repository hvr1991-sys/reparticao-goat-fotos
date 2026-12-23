"""v5: rostos em duas camadas de luz (cor principal e contraluz azul) e a taça recortada em dourado. Uso: python3 prep_v5.py (a taça sai de base.mp4/frente.webm da v4)"""
import os, subprocess, numpy as np, sys
from PIL import Image, ImageFilter
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/'
def duo(nome, sai, meio, claro, k=1.25, larg=None):
    im = Image.open(A + 'img/' + nome).convert('RGBA')
    if larg: im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
    x = np.asarray(im).astype('f4') / 255; al = x[..., 3]; L = x[..., :3] @ np.array([.4, .45, .15])
    m = al > .5; lo, hi = np.percentile(L[m], [3, 99]); L = np.clip((L - lo) / (hi - lo), 0, 1) ** k
    P = np.array([[0, 0, 0], np.array(meio) * .42, meio, claro], 'f4') / 255
    o = np.stack([np.interp(L, [0, .33, .72, 1], P[:, c]) for c in range(3)] + [al], -1)
    Image.fromarray((o * 255).astype('u1')).save(A + 'img/' + sai, quality=90)
OURO = ((236, 164, 44), (255, 244, 214)); AZUL = ((52, 74, 214), (170, 190, 255)); VERDE = ((38, 176, 104), (226, 255, 236))
for n in ('cr7-face', 'toney-face'):
    duo(n + '.webp', n + '-a.webp', *(OURO if n[0] == 'c' else VERDE)); duo(n + '.webp', n + '-b.webp', *AZUL)
duo('toney.webp', 'toney-a.webp', *VERDE); duo('toney.webp', 'toney-b.webp', *AZUL)
T = '3.9'
f = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
if '--taca' in sys.argv:
    base, frente = sys.argv[-2:]
    f('-ss', T, '-i', base, '-frames:v', '1', '/tmp/w/tb.png'); f('-c:v', 'libvpx-vp9', '-ss', T, '-i', frente, '-frames:v', '1', '-pix_fmt', 'rgba', '/tmp/w/tf.png')
    b = np.asarray(Image.open('/tmp/w/tb.png').convert('RGB')).astype('f4') / 255; a = np.asarray(Image.open('/tmp/w/tf.png').resize((1080, 1920)))[..., 3]
    L = np.clip((b @ np.array([.35, .45, .2]) - .03) / .72, 0, 1) ** .8
    P = np.array([[4, 3, 2], [92, 54, 8], [232, 168, 40], [255, 246, 214]], 'f4') / 255
    o = np.stack([np.interp(L, [0, .3, .66, 1], P[:, c]) for c in range(3)] + [a / 255.], -1)
    im = Image.fromarray((o * 255).astype('u1')); print(im.getbbox()); im.crop(im.getbbox()).save(A + 'img/taca-ouro.png')
    # tira o reflexo do letreiro do evento e o ano gravado na base (taça de outra edição)
    im = Image.open(A + 'img/taca-ouro.png'); x = np.asarray(im).astype('f4').copy(); g = x[..., :3].max(2); h, w = g.shape
    m = np.zeros((h, w), 'f4'); m[195:300, 40:165] = g[195:300, 40:165] > 34
    m = np.asarray(Image.fromarray((m * 255).astype('u1')).filter(ImageFilter.MaxFilter(13))) > 0
    r = x[..., :3].copy(); r[m] = 0
    for _ in range(400):
        v = (np.roll(r, 1, 0) + np.roll(r, -1, 0) + np.roll(r, 1, 1) + np.roll(r, -1, 1)) / 4; r[m] = v[m]
    p = Image.fromarray(r.astype('u1')); c = (165, 975, 405, 1095); q = p.crop(c).filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(10))
    k = Image.new('L', q.size, 0); k.paste(255, (14, 14, q.width - 14, q.height - 14)); p.paste(q, c[:2], k.filter(ImageFilter.GaussianBlur(6)))
    Image.fromarray(np.dstack([np.asarray(p), x[..., 3].astype('u1')])).save(A + 'img/taca-ouro.png')
