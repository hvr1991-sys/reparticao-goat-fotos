import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R='/home/user/reparticao-goat-fotos/'; out=sys.argv[1]
W,H=1080,1920
cam=Image.open(R+'kit/artes-goat/tarjas/simples.png').convert('RGBA')
f=ImageFont.truetype(R+'video/tools/fontes/BarlowCondensed-Bold.ttf',82)
txt=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
x,y=167+373,1227+118; lh=82*0.98; ls=['GOL 989','DO ROBOZÃO']
for i,l in enumerate(ls):
    yy=y+(i-(len(ls)-1)/2)*lh
    ImageDraw.Draw(sh).text((x,yy+3),l,font=f,anchor='mm',fill=(0,0,0,115))
    ImageDraw.Draw(txt).text((x,yy),l,font=f,anchor='mm',fill=(255,255,255,255))
cam=Image.alpha_composite(cam,sh.filter(ImageFilter.GaussianBlur(5)));cam=Image.alpha_composite(cam,txt)
cam.save(out+'/camada.png')
m=Image.open(R+'kit/artes-goat/img/mosca-goat.png').convert('RGBA'); m=m.resize((150,round(150*m.height/m.width)),Image.LANCZOS)
fx=Image.new('RGBA',(W,H),(0,0,0,0)); fx.paste(m,(874,150),m); fx.save(out+'/fixo.png')
