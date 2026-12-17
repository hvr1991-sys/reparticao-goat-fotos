# Gera o letreiro animado GOAT de cada jogo (PNG com transparência, 1080x420) quadro a quadro.
import sys, os, math
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(__file__), '../../tools/fontes/')
AM = (255, 211, 24, 255); PR = (11, 11, 11, 255); BR = (255, 255, 255, 255)
W, H = 1080, 420
FPS = 24000 / 1001
DUR = 3.6

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def quadros(texto, pasta, rotulo='SAUDI PRO LEAGUE'):
    os.makedirs(pasta, exist_ok=True)
    fb = ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', 108)
    fs = ImageFont.truetype(F + 'BarlowCondensed-SemiBold.ttf', 40)
    tw = fb.getbbox(texto)[2]
    while tw > W - 160:
        fb = ImageFont.truetype(F + 'BarlowCondensed-Bold.ttf', fb.size - 4); tw = fb.getbbox(texto)[2]
    bw = tw + 90; bh = 156
    bx = (W - bw) // 2; by = 200
    lw = fs.getbbox(rotulo)[2] + 40; lh = 58
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        # entrada: barra amarela abre da esquerda; saída: fecha para a direita
        if t < DUR - 0.4:
            p = ease(t / 0.32); x0 = bx; x1 = bx + bw * p
        else:
            p = ease((t - (DUR - 0.4)) / 0.32); x0 = bx + bw * p; x1 = bx + bw
        if x1 - x0 > 1:
            d.rectangle([x0, by, x1, by + bh], fill=AM)
            # texto preto, revelado dentro da barra e deslizando um pouco
            tx = bx + 45 - 40 * (1 - ease((t - 0.1) / 0.4))
            ti = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(ti)
            td.text((tx, by + bh / 2), texto, font=fb, fill=PR, anchor='lm')
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([x0, by, x1, by + bh], fill=255)
            im.paste(ti, (0, 0), Image.composite(ti, Image.new('RGBA', (W, H)), m).split()[3])
        # aba preta com o rótulo, sobe de trás da barra
        if 0.18 < t < DUR - 0.25:
            q = ease((t - 0.18) / 0.3) if t < DUR - 0.5 else 1 - ease((t - (DUR - 0.5)) / 0.25)
            ly = by - lh * q
            ab = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ad = ImageDraw.Draw(ab)
            ad.rectangle([bx, ly, bx + lw, ly + lh], fill=PR)
            ad.text((bx + 20, ly + lh / 2), rotulo, font=fs, fill=AM, anchor='lm')
            cm = Image.new('L', (W, H), 0); ImageDraw.Draw(cm).rectangle([0, 0, W, by], fill=255)
            im.paste(ab, (0, 0), Image.composite(ab, Image.new('RGBA', (W, H)), cm).split()[3])
            if 'x1' in dir() and x1 - x0 > 1: d.rectangle([x0, by, x1, by + bh], outline=None)
        im.save(f'{pasta}/{i:04d}.png')
    return n

if __name__ == '__main__':
    quadros(sys.argv[1], sys.argv[2])
