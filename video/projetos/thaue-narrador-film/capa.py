"""Capa do Reel (1080x1920): quadro do vídeo + título em Barlow amarelo sobre preto, mosca no canto. Uso: python3 capa.py quadro.png saida.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
fonte = ImageFont.truetype  # o FreeType do Pillow lê woff2
bg = Image.open(sys.argv[1]).convert("RGB").resize((1080, 1920))
grad = Image.new("L", (1, 1920))
for y in range(1920):
    grad.putpixel((0, y), int(max(0, min(1, (y - 930) / 380)) * 235))
bg.paste(Image.new("RGB", (1080, 1920), (11, 11, 11)), (0, 0), grad.resize((1080, 1920)))
d = ImageDraw.Draw(bg)
f1 = fonte("assets/fonts/BarlowSemiCondensed-800.woff2", 190)
f2 = fonte("assets/fonts/BarlowCondensed-Bold.woff2", 84)
def centro(txt, y, f, cor):
    w = d.textlength(txt, font=f); d.text(((1080 - w) / 2, y), txt, font=f, fill=cor)
centro("O NARRADOR", 1110, f1, "#ffd318")
centro("PERFEITO", 1295, f1, "#ffd318")
# faixa preta com o nome
txt = "COM THAUÊ NEVES"; w = d.textlength(txt, font=f2)
d.rectangle(((1080 - w) / 2 - 24, 1502, (1080 + w) / 2 + 24, 1602), fill="#ffd318")
centro(txt, 1504, f2, "#0b0b0b")
m = Image.open("assets/img/mosca-goat.png").convert("RGBA"); m = m.resize((150, round(150 * m.height / m.width)))
bg.paste(m, (1080 - 56 - 150, 150), m)
bg.save(sys.argv[2], quality=90)
