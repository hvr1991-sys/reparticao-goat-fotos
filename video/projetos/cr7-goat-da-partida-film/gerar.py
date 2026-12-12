#!/usr/bin/env python3
"""Camada animada "GOAT DA PARTIDA" (tarja simples do canal) + mosca GOAT, 1080x1920, 29.97 fps.
Uso: python3 gerar.py <duracao_s> <saida.mov>  -> MOV qtrle com alfa (sem som)."""
import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
FONTE = os.path.join(RAIZ, "video/tools/fontes/BarlowCondensed-Bold.ttf")
MOSCA = os.path.join(RAIZ, "kit/artes-goat/img/mosca-goat.png")
W, H, FPS = 1080, 1920, 30000 / 1001
AMARELO, BRANCO = (255, 211, 24), (255, 255, 255)

# tarja simples do kit (x 167-911), descida para não cobrir o troféu no fim do vídeo
BX0, BX1, BY0, BH, FAIXA, RAIO = 167, 911, 1440, 180, 20, 22
T0 = 0.15  # entra logo no começo

dur, saida = float(sys.argv[1]), sys.argv[2]
fonte = ImageFont.truetype(FONTE, 108)
mosca = Image.open(MOSCA).convert("RGBA")
mosca = mosca.resize((150, round(150 * mosca.height / mosca.width)), Image.LANCZOS)

def clamp(x): return max(0.0, min(1.0, x))
def out_back(x, s=1.7): x -= 1; return 1 + (s + 1) * x**3 + s * x**2
def out_cubic(x): return 1 - (1 - x) ** 3

# texto pronto: GOAT amarelo + DA PARTIDA branco, com sombra leve
p1, p2 = "GOAT ", "DA PARTIDA"
w1 = fonte.getlength(p1); w2 = fonte.getlength(p2)
asc, desc = fonte.getmetrics()
TW, TH = int(w1 + w2) + 20, asc + desc + 20
def camada_texto(parte):
    im = Image.new("RGBA", (TW, TH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if parte in (1, 0): d.text((10, 10), p1, font=fonte, fill=AMARELO)
    if parte in (2, 0): d.text((10 + w1, 10), p2, font=fonte, fill=BRANCO)
    return im
T_GOAT, T_RESTO = camada_texto(1), camada_texto(2)
TX = (BX0 + BX1) // 2 - TW // 2
bb = fonte.getbbox(p1 + p2)  # centra pela tinta real das letras
TY = BY0 + FAIXA + (BH - FAIXA) // 2 - (10 + (bb[1] + bb[3]) // 2)

def caixa(larg_frac, alt_frac):
    """tarja: faixa amarela abre do centro; corpo preto translúcido desce."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if larg_frac <= 0: return im
    cx = (BX0 + BX1) / 2; hw = (BX1 - BX0) / 2 * larg_frac
    x0, x1 = int(cx - hw), int(cx + hw)
    S = 2  # supersample p/ borda lisa
    m = Image.new("RGBA", ((x1 - x0) * S, BH * S), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    alt = max(FAIXA, int(BH * alt_frac))
    d.rounded_rectangle((0, 0, m.width - 1, alt * S - 1), radius=RAIO * S, fill=(14, 14, 14, 173))
    faixa = Image.new("RGBA", m.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(faixa)
    fd.rounded_rectangle((0, 0, m.width - 1, alt * S - 1), radius=RAIO * S, fill=AMARELO + (255,))
    mask = Image.new("L", m.size, 0); ImageDraw.Draw(mask).rectangle((0, 0, m.width, FAIXA * S), fill=255)
    m.paste(faixa, (0, 0), Image.composite(faixa.getchannel("A"), mask, mask))
    m = m.resize((x1 - x0, BH), Image.LANCZOS)
    im.alpha_composite(m, (x0, BY0)); return im

def brilho(im, f):
    """reflexo diagonal passando pelo texto (f 0..1)."""
    if not 0 < f < 1: return
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    x = BX0 - 200 + (BX1 - BX0 + 400) * f
    d.polygon([(x, BY0), (x + 70, BY0), (x + 10, BY0 + BH), (x - 60, BY0 + BH)], fill=120)
    g = g.filter(ImageFilter.GaussianBlur(14))
    reg = im.crop((0, 0, W, H)); a = reg.getchannel("A")
    from PIL import ImageChops
    luz = Image.new("RGBA", (W, H), (255, 255, 255, 0)); luz.putalpha(ImageChops.multiply(g, a))
    im.alpha_composite(luz)

def quadro(t):
    lt = t - T0
    im = caixa(out_back(clamp(lt / 0.30)) if lt > 0 else 0, out_cubic(clamp((lt - 0.18) / 0.22)))
    # GOAT: batida (escala 1.5 -> 1)
    g = clamp((lt - 0.32) / 0.22)
    if g > 0:
        s = 1 + 0.5 * (1 - out_back(g, 2.2)); tg = T_GOAT.copy()
        tg.putalpha(tg.getchannel("A").point(lambda v: int(v * min(1, g * 2.5))))
        nw, nh = int(TW * s), int(TH * s); tg = tg.resize((nw, nh), Image.LANCZOS)
        ax = 10 + w1 / 2  # escala em torno do centro do GOAT
        im.alpha_composite(tg, (int(TX + ax - ax * s), int(TY + TH / 2 - nh / 2)))
    # DA PARTIDA: sobe de dentro da tarja
    r = clamp((lt - 0.48) / 0.28)
    if r > 0:
        dy = int((1 - out_cubic(r)) * 90); tr = T_RESTO.crop((0, 0, TW, TH - dy)) if dy else T_RESTO
        lim = BY0 + BH - 8  # máscara: não sai da caixa
        camada = Image.new("RGBA", (W, H), (0, 0, 0, 0)); camada.alpha_composite(T_RESTO, (TX, TY + dy))
        corte = Image.new("L", (W, H), 0); ImageDraw.Draw(corte).rectangle((0, BY0 + FAIXA, W, lim), fill=255)
        from PIL import ImageChops
        camada.putalpha(ImageChops.multiply(camada.getchannel("A"), corte)); im.alpha_composite(camada)
    for ini in (1.05, 6.0, 11.0):
        brilho(im, (t - ini) / 0.55)
    im.alpha_composite(mosca, (56, 150))  # canto esquerdo: o vídeo já tem o selo RSL na direita
    return im

n = int(math.ceil(dur * FPS))
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                       "-r", "30000/1001", "-i", "-", "-c:v", "qtrle", saida], stdin=subprocess.PIPE)
cache = None
for i in range(n):
    t = i / FPS
    anim = t < T0 + 1.0 or any(ini <= t <= ini + 0.6 for ini in (1.05, 6.0, 11.0))
    if anim or cache is None: fr = quadro(t).tobytes(); cache = None if anim else fr
    else: fr = cache
    ff.stdin.write(fr)
ff.stdin.close(); sys.exit(ff.wait())
