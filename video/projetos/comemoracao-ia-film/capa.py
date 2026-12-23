"""Capa do Reel: python3 capa.py (usa o master já renderizado)"""
import subprocess
from PIL import Image, ImageDraw, ImageFont
T = 20.4
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(T),"-i","saida/master.mkv","-frames:v","1","saida/capa.png"], check=True)
im = Image.open("saida/capa.png").convert("RGB"); d = ImageDraw.Draw(im)
F = lambda s: ImageFont.truetype("../../tools/fontes/BarlowCondensed-Bold.ttf", s)
y = 1235
for t, s, cor, fundo in (("O VESTIÁRIO SOB", 92, (255,211,24), (11,11,11)), ("PRESSÃO DO CR7", 158, (11,11,11), (255,211,24))):
    f = F(s); w = d.textlength(t, font=f); h = int(s*1.12)
    d.rectangle(((1080-w)/2-28, y, (1080+w)/2+28, y+h), fill=fundo)
    d.text((540, y+h/2+s*.05), t, font=f, fill=cor, anchor="mm"); y += h
im.save("saida/comemoracao-com-ia-capa.jpg", quality=90)
