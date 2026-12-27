"""Recortes extras da v3: contagem (corpo inteiro), perfil e comemoração. uso: python3 dados/fotos_v3.py"""
from PIL import Image,ImageFilter,ImageEnhance
B='../cr7-988-film/assets/img/'
def amplia(im,k):
    p=im.convert('RGBa').resize((round(im.width*k),round(im.height*k)),1).convert('RGBA');al=p.getchannel('A')
    c=ImageEnhance.Contrast(p.convert('RGB').filter(ImageFilter.UnsharpMask(3,70,2))).enhance(1.1);c.putalpha(al.point(lambda v:int(max(0,min(255,(v-40)*1.25)))));return c
for l in 'abc': amplia(Image.open(B+f'cr7-{l}.png').convert('RGBA'),1.25).save(f'assets/img/corpo-{l}.webp',quality=90)
b=Image.open(B+'cr7-b.png').convert('RGBA');amplia(b.crop((0,0,b.width,800)),2.4).save('assets/img/perfil.webp',quality=92)
Image.open('../giro-2212-film/assets/heroi/cr7.webp').convert('RGBA').save('assets/img/festa.webp',quality=92)
