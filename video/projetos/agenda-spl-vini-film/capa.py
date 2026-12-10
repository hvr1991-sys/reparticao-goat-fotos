"""Capa do Reel (1080x1920, legível também no corte 4:5 do feed: y 285–1635).
Uso: python3 capa.py quadro.png saida.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

F = "../../tools/fontes/BarlowCondensed-Bold.ttf"
FS = "../../tools/fontes/BarlowCondensed-SemiBold.ttf"
Y, K = (255, 211, 24), (11, 11, 11)

base = Image.open(sys.argv[1]).convert("RGB").resize((1080, 1920))
# leve zoom no rosto e escurecida no céu para o título
base = base.resize((1188, 2112)).crop((54, 120, 1134, 2040))
base = ImageEnhance.Brightness(base).enhance(0.92)
img = base.copy()
grad = Image.new("L", (1080, 1920), 0)
gd = ImageDraw.Draw(grad)
for y in range(1920):
    a = 205 if y < 700 else max(0, int(205 - (y - 700) * 0.6))
    if y > 1350:
        a = min(215, int((y - 1350) * 0.55))
    gd.line([(0, y), (1080, y)], fill=a)
img = Image.composite(Image.new("RGB", (1080, 1920), K), img, grad)
d = ImageDraw.Draw(img)


def center(text, y, font, fill, stroke=0):
    w = d.textlength(text, font=font)
    d.text(((1080 - w) / 2, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=K)


# chip
chip = "SAUDI PRO LEAGUE · 15ª RODADA"
f = ImageFont.truetype(F, 54)
w = d.textlength(chip, font=f)
d.rounded_rectangle(((1080 - w) / 2 - 26, 318, (1080 + w) / 2 + 26, 398), 14, fill=Y)
d.text(((1080 - w) / 2, 324), chip, font=f, fill=K)
center("SUPER", 410, ImageFont.truetype(F, 130), (255, 255, 255), 6)
center("SEXTA", 520, ImageFont.truetype(F, 290), Y, 10)
# jogos embaixo
fj, ft = ImageFont.truetype(F, 52), ImageFont.truetype(F, 52)
rows = [("08:40", "AL QADSIAH x AL FATEH"), ("11:50", "AL KHOLOOD x AL HILAL"), ("14:30", "AL ITTIHAD x AL AHLI")]
y0 = 1440
for i, (h, j) in enumerate(rows):
    y = y0 + i * 66
    d.rounded_rectangle((170, y, 300, y + 58), 10, fill=Y)
    tw = d.textlength(h, font=ft)
    d.text((235 - tw / 2, y - 2), h, font=ft, fill=K)
    d.text((322, y - 2), j, font=fj, fill=(255, 255, 255))
logo = Image.open("assets/img/mosca-goat.png").convert("RGBA")
logo = logo.resize((150, int(150 * logo.height / logo.width)))
img.paste(logo, (1080 - 56 - 150, 150), logo)
img.save(sys.argv[2], quality=90)
print("ok", sys.argv[2])
