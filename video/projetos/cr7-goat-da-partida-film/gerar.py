#!/usr/bin/env python3
"""Camada fixa "GOAT DA PARTIDA" (tarja simples padrão do kit, sem animação) + mosca GOAT no canto, acima do selo RSL do vídeo.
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
# v4 (ajuste 3, igual à referência "gol 989 do Robozão"): logos do vídeo (spl.sa e selo RSL) ficam;
# mosca GOAT na posição padrão do canto (top 150, right 56, largura 150), logo acima do selo RSL (y 267-372)
MOSCA_W, MOSCA_X, MOSCA_Y = 150, 1080 - 56 - 150, 150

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
im.alpha_composite(m, (MOSCA_X, MOSCA_Y))
im.save(sys.argv[1])
