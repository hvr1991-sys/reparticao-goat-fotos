"""Gera os PNG 1080x1920 transparentes: título, cartela final, aviso de IA e legendas."""
import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FT = 'assets/fonts/'; W, H = 1080, 1920
def fonte(n, s, w=None):
    f = ImageFont.truetype(FT + n, s)
    if w: f.set_variation_by_axes([w] if n != 'Inter.ttf' else [14 if s < 40 else 24, w])
    return f
def ouro(mask_im):
    # gradiente dourado vertical aplicado na máscara
    g = Image.new('RGB', (W, H)); d = ImageDraw.Draw(g)
    bb = mask_im.getbbox() or (0, 0, W, H)
    for y in range(H):
        t = min(max((y - bb[1]) / max(1, bb[3] - bb[1]), 0), 1)
        a, b, c = (246, 222, 160), (201, 154, 72), (240, 205, 130)
        col = tuple(int(a[i] + (b[i] - a[i]) * t * 2) if t < .5 else int(b[i] + (c[i] - b[i]) * (t - .5) * 2) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)
    out = Image.new('RGBA', (W, H)); out.paste(g, (0, 0), mask_im); return out
def texto_centro(d, y, s, f, fill=255, esp=0):
    if esp:
        larg = sum(d.textlength(c, font=f) for c in s) + esp * (len(s) - 1); x = (W - larg) / 2
        for c in s: d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + esp
    else:
        d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill)
def sombra(im, raio=10, alfa=170):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(raio)).point(lambda v: min(255, v * alfa // 255))
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(a); return Image.alpha_composite(s, im)
def salvar(im, n): im.save('assets/ov/' + n)

import os; os.makedirs('assets/ov', exist_ok=True)
# --- título
m_ouro = Image.new('L', (W, H)); d = ImageDraw.Draw(m_ouro)
texto_centro(d, 640, 'CR7', fonte('Cinzel.ttf', 250, 800))
texto_centro(d, 925, 'O ÚLTIMO CAPÍTULO', fonte('Cinzel.ttf', 66, 600), esp=6)
d.line([(430, 1052), (650, 1052)], fill=200, width=2)
m_bco = Image.new('L', (W, H)); d2 = ImageDraw.Draw(m_bco)
texto_centro(d2, 1085, 'EPISÓDIO 01', fonte('Cinzel.ttf', 36, 500), esp=10)
texto_centro(d2, 1140, 'A CAIXA MISTERIOSA', fonte('Cinzel.ttf', 58, 600), esp=4)
t = ouro(m_ouro); b = Image.new('RGBA', (W, H), (245, 240, 230, 0)); b.putalpha(m_bco)
salvar(sombra(Image.alpha_composite(t, b), 14, 200), 'titulo.png')
# --- cartela final
m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
texto_centro(d, 830, 'CONTINUA...', fonte('Cinzel.ttf', 104, 700), esp=4)
c1 = ouro(m)
m2 = Image.new('L', (W, H)); d = ImageDraw.Draw(m2)
texto_centro(d, 1000, 'O MISTÉRIO ESTÁ APENAS', fonte('Cinzel.ttf', 46, 500), esp=3)
texto_centro(d, 1062, 'A COMEÇAR.', fonte('Cinzel.ttf', 46, 500), esp=3)
c2 = Image.new('RGBA', (W, H), (240, 236, 228, 0)); c2.putalpha(m2)
salvar(Image.alpha_composite(c1, c2), 'continua.png')
# --- aviso de IA (discreto, legível)
im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
f = fonte('Inter.ttf', 27, 500); s = 'Obra de ficção produzida com inteligência artificial.'
d.text(((W - d.textlength(s, font=f)) / 2, 1700), s, font=f, fill=(255, 255, 255, 200))
salvar(sombra(im, 4, 220), 'aviso-ia.png')
# --- legendas (frase a frase, no máximo 2 linhas)
cues = json.load(open('legendas.json'))
f = fonte('Inter.ttf', 52, 600)
for k, c in enumerate(cues):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    linhas = c['t'].split('\n'); y = 1470 - (len(linhas) - 1) * 66
    for ln in linhas:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(255, 255, 255, 255)); y += 66
    salvar(sombra(im, 6, 210), f'leg{k:02d}.png')
print('ok', len(cues))
