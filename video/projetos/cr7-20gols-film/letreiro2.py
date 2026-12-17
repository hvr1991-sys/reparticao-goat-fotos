# Ajuste 2: letreiro GOAT sem a aba "SAUDI PRO LEAGUE", com o número do gol num bloco preto à esquerda
# e um brilho que passa pelas letras uma vez, logo na entrada. Gera PNGs 1080x420 quadro a quadro.
# Uso: python3 letreiro2.py <pasta> <numero> ["NOME DO JOGO" | ""]   (sem nome = só o número do gol)
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/fontes/')
AM = (255, 211, 24, 255); PR = (11, 11, 11, 255); BR = (255, 255, 255, 255)
W, H = 1080, 420
FPS = 24000 / 1001
DUR = 3.6
BY, BH = 200, 156


def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def brilho(t, x0, x1, ini=0.45, dur=0.6):
    """faixa de brilho inclinada (máscara 0..1) que cruza de x0 a x1 entre ini e ini+dur."""
    p = (t - ini) / dur
    if p <= 0 or p >= 1:
        return None
    cx = x0 - 120 + (x1 - x0 + 240) * p
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = (xx - cx) + (yy - (BY + BH / 2)) * 0.35  # inclinada
    m = np.exp(-0.5 * (d / 26) ** 2) + 0.35 * np.exp(-0.5 * (d / 70) ** 2)
    return np.clip(m, 0, 1)


def quadros(pasta, num, texto=''):
    os.makedirs(pasta, exist_ok=True)
    fb = ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', 108)
    fn = ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', 112)
    fg = ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', 34)
    nw = 150  # bloco do número
    if texto:
        tw = fb.getbbox(texto)[2]
        while tw > W - 160 - nw:
            fb = ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', fb.size - 4); tw = fb.getbbox(texto)[2]
        bw = tw + 80
    else:
        bw = 0
    tot = nw + bw
    nx = (W - tot) // 2; bx = nx + nw
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        # camada de fundo (blocos) e camada de letras, recortadas pela cortina
        fundo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fundo)
        letras = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(letras)
        fd.rectangle([nx, BY, nx + nw, BY + BH], fill=PR)
        fd.rectangle([nx, BY + BH - 8, nx + nw, BY + BH], fill=AM)  # friso amarelo
        if bw:
            fd.rectangle([bx, BY, bx + bw, BY + BH], fill=AM)
        desl = 40 * (1 - ease((t - 0.1) / 0.4))
        ld.text((nx + nw / 2, BY + 30), 'GOL', font=fg, fill=BR, anchor='mm')
        ld.text((nx + nw / 2 - desl * 0.3, BY + 98), str(num), font=fn, fill=AM, anchor='mm')
        if bw:
            ld.text((bx + 40 - desl, BY + BH / 2), texto, font=fb, fill=PR, anchor='lm')
        # cortina: abre da esquerda, fecha para a direita
        if t < DUR - 0.4:
            x0 = nx; x1 = nx + tot * ease(t / 0.32)
        else:
            x0 = nx + tot * ease((t - (DUR - 0.4)) / 0.32); x1 = nx + tot
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if x1 - x0 > 1:
            im = Image.alpha_composite(fundo, letras)
            # brilho só nas letras (forte) e de leve nos blocos
            b = brilho(t, nx, nx + tot)
            if b is not None:
                a = np.asarray(im).astype(np.float32)
                la = np.asarray(letras)[:, :, 3].astype(np.float32) / 255
                fa = np.asarray(fundo)[:, :, 3].astype(np.float32) / 255
                k = (b * (0.9 * la + 0.25 * fa * (1 - la)))[:, :, None]
                a[:, :, :3] = a[:, :, :3] * (1 - k) + 255 * k
                im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([x0, BY, x1, BY + BH], fill=255)
            vazio = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            im = Image.composite(im, vazio, m)
        im.save(f'{pasta}/{i:04d}.png')
    return n


if __name__ == '__main__':
    quadros(sys.argv[1], int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else '')
