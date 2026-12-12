#!/usr/bin/env python3
"""Camada fixa "GOAT DA PARTIDA" (tarja simples padrão do kit, sem animação) + mosca GOAT cobrindo o selo RSL (canto direito).
Uso: python3 gerar.py <saida.png>  -> PNG 1080x1920 transparente, sobreposto ao vídeo do início ao fim."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
FONTE = os.path.join(RAIZ, "video/tools/fontes/BarlowCondensed-Bold.ttf")
TARJA = os.path.join(RAIZ, "kit/artes-goat/tarjas/simples.png")
MOSCA = os.path.join(RAIZ, "kit/artes-goat/img/mosca-goat.png")
W, H = 1080, 1920
AMARELO, BRANCO = (255, 211, 24), (255, 255, 255)

# tarja simples na posição original do PNG (x 167-911, y 1227-1458; faixa amarela ~20 px no topo)
BX0, BX1, BY0, BY1, FAIXA = 167, 911, 1227, 1458, 20
# v3 (ajuste 2): mosca em cima do selo RSL da direita, cobrindo-o (o selo é apagado no vídeo com
# delogo=x=576:y=170:w=96:h=88 no bruto 720x1280 antes de escalar); centro (935, 320) em 1080x1920
MOSCA_W, MOSCA_CX, MOSCA_CY = 150, 935, 320

im = Image.open(TARJA).convert("RGBA")
fonte = ImageFont.truetype(FONTE, 104)
p1, p2 = "GOAT ", "DA PARTIDA"
w1, w2 = fonte.getlength(p1), fonte.getlength(p2)
bb = fonte.getbbox(p1 + p2)
x = (BX0 + BX1) / 2 - (w1 + w2) / 2
y = (BY0 + FAIXA + BY1) / 2 - (bb[1] + bb[3]) / 2
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(txt)
d.text((x, y), p1, font=fonte, fill=AMARELO); d.text((x + w1, y), p2, font=fonte, fill=BRANCO)
sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sombra.putalpha(txt.getchannel("A").point(lambda v: v * 115 // 255))
sombra = sombra.filter(ImageFilter.GaussianBlur(6))
im.alpha_composite(sombra, (0, 4)); im.alpha_composite(txt)

m = Image.open(MOSCA).convert("RGBA")
m = m.resize((MOSCA_W, round(MOSCA_W * m.height / m.width)), Image.LANCZOS)
im.alpha_composite(m, (MOSCA_CX - MOSCA_W // 2, MOSCA_CY - m.height // 2))
im.save(sys.argv[1])
