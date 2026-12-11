"""Máscara do personagem (união das duas versões) para o glitch ficar só nele -> assets/mask_f06.png, assets/mask_f09.png (1920x1080, coordenadas do quadro inteiro)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 1920, 1080
def ld(n, w=960, h=540):
    return np.asarray(Image.open(f'assets/frames/{n}.jpg').convert('RGB').resize((w, h), Image.LANCZOS)
                      .filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
# f06 chute/robô: fundos diferentes (explosão) -> contorno desenhado à mão (em 960x540)
P6 = [(430,20),(500,12),(525,60),(565,78),(625,118),(672,165),(705,200),(690,228),(745,238),(768,268),(705,305),(685,345),
      (640,365),(560,372),(500,372),(462,385),(445,425),(428,480),(425,512),(380,525),(345,502),(378,470),(388,420),(398,360),
      (408,300),(425,262),(425,232),(398,205),(355,195),(318,182),(326,148),(378,128),(418,98),(428,60)]
m = Image.new('L', (960, 540), 0); d = ImageDraw.Draw(m)
d.polygon(P6, fill=255); d.ellipse((248, 412, 352, 516), fill=255)
m.resize((W, H), Image.BICUBIC).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10)).save('assets/mask_f06.png')
# f09/f10: mesmo fundo -> diferença entre as versões, maior região, preenchida e dilatada
dif = np.abs(ld('f09') - ld('f10')).mean(2)
caixa = np.zeros_like(dif, bool); caixa[5:480, 285:665] = True   # só a região do personagem
b = Image.fromarray(((dif > 28) & caixa).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MinFilter(13))
# preenche buracos: tudo que não é alcançado a partir da borda vira personagem
f = b.copy(); ImageDraw.floodfill(f, (0, 0), 128)
a = (np.asarray(f) != 128)
Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.MaxFilter(9)) \
    .filter(ImageFilter.GaussianBlur(10)).save('assets/mask_f09.png')
