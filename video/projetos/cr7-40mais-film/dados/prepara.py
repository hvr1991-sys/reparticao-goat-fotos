from PIL import Image,ImageFilter,ImageEnhance
import os
O='/home/user/reparticao-goat-fotos/video/projetos/cr7-40mais-film/assets/img/'
for n,w in dict(corre=1100,capitao=1000,comemora=700,chute=1150,costas=1050,aquece=800,cabeca=950).items():
    p=f'cut/{n}.png'
    if not os.path.exists(p):print('falta',n);continue
    i=Image.open(p);i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) if i.width>w else i;i.save(O+n+'.webp',quality=92,method=5);print(n,i.size)
for k in 'abc':
    i=Image.open(f'cut/est-{k}.png');i=i.crop((0,0,i.width,min(i.height,1250)));i=i.resize((1000,round(i.height*1000/i.width)),Image.LANCZOS) if k=='a' else i;i.save(O+f'est-{k}.webp',quality=92,method=5)
def cob(im,w,h,cx=.5,cy=.5):
    s=max(w/im.width,h/im.height);im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS);x=round((im.width-w)*cx);y=round((im.height-h)*cy);return im.crop((x,y,x+w,y+h))
src={n:Image.open(f'src/{n}.jpg').convert('RGB') for n in ['corre','cabeca','costas','comemora','capitao','chute','aquece']}
# fotos de rajada em tela cheia (ampliadas)
u=lambda n:Image.open(f'up/{n}.png').convert('RGB')
cob(u('capitao'),1080,1920,.12,0).save(O+'foto-capitao.jpg',quality=88);cob(src['comemora'],1080,1920).save(O+'foto-comemora.jpg',quality=88);cob(u('corre'),1080,1920,.62,0).save(O+'foto-corre.jpg',quality=88)
# fundos desfocados e escuros (sem marca legível)
def fundo(im,n,b): ImageEnhance.Brightness(cob(im,600,1020).filter(ImageFilter.GaussianBlur(16))).enhance(b).save(O+n,quality=88)
fundo(src['capitao'].crop((300,0,682,650)),'fundo-capitao.jpg',.5);fundo(src['costas'].crop((0,0,1180,1500)),'fundo-costas.jpg',.42)
cr=dict(corre=(100,0,790,920),cabeca=(120,0,640,690),costas=(420,680,1000,1450),comemora=(330,360,960,1200),capitao=(60,20,560,687),chute=(350,60,800,600),aquece=(130,20,550,580))
for n,b in cr.items(): cob(src[n].crop(b),495,660,.5,.1).save(O+f'm-{n}.jpg',quality=86)
for k in 'ab':
    i=Image.open(f'cut/est-{k}.png').crop((0,0,630 if k=='b' else 781,1000));f=Image.new('RGB',i.size,(233,231,225));f.paste(i,(0,0),i);cob(f,495,660,.5,0).save(O+f'm-est-{k}.jpg',quality=86)
