#!/usr/bin/env python3
"""Pós: desfoque radial + leve separação de cor nas duas viradas (mergulho de câmera), trilha e efeitos, -14 LUFS.
uso: python3 post.py bruto.mp4 final.mp4"""
import subprocess as sp,sys,json,re,os
import numpy as np
from PIL import Image
ent,sai=sys.argv[1:3];B=60/140;W,H,FPS=1080,1920,30;DUR=10.4
def forca(t):
    f=0
    for v in (5*B,11*B):
        if v-.30<t<v: f=max(f,((t-v+.30)/.30)**2)
        elif v<=t<v+.20: f=max(f,.55*(1-(t-v)/.20)**2)
    for v in (15*B,18*B):
        if v<=t<v+.12: f=max(f,.22*(1-(t-v)/.12))
    return f
def radial(a,f):
    im=Image.fromarray(a);n=18;ac=np.zeros((H,W,3),np.float32);cx,cy=W/2,H*.48
    for i in range(n):
        k=1/(1+f*.42*i/n);ac+=np.asarray(im.transform((W,H),0,(k,0,cx*(1-k),0,k,cy*(1-k)),2),np.float32)
    ac/=n;d=int(round(f*14))
    if d: ac[:,:-d,0]=ac[:,d:,0].copy();ac[:,d:,2]=ac[:,:-d,2].copy()
    return ac.clip(0,255).astype(np.uint8)
mo=Image.open('assets/img/mosca-goat.png').convert('RGBA');mo=mo.resize((150,round(150*mo.height/mo.width)),1)
MA=np.asarray(mo.getchannel('A'),np.float32)[...,None]/255
def mosca(a,t):                       # branca no azul, preta no amarelo
    a=a.copy();y,x=150,W-56-150;h=MA.shape[0];p=a[y:y+h,x:x+150]
    p[:]=(p*(1-MA)+(255 if t<5*B-.01 else 11)*MA).astype(np.uint8);return a
r=sp.Popen(['ffmpeg','-v','error','-i',ent,'-f','rawvideo','-pix_fmt','rgb24','-r',str(FPS),'-'],stdout=sp.PIPE)
w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','/tmp/_v.mp4'],stdin=sp.PIPE)
i=0
while (q:=r.stdout.read(W*H*3)) and len(q)==W*H*3:
    f=forca(i/FPS)
    a=np.frombuffer(q,np.uint8).reshape(H,W,3);w.stdin.write(mosca(radial(a,f) if f>.01 else a,i/FPS).tobytes());i+=1
w.stdin.close();w.wait();print('quadros',i)
# efeito: (arquivo, momento do PICO no vídeo, pico dentro do arquivo, volume)
b=lambda n:n*B
S=[('abre',.60,.57,.8),('pano',b(1)+.04,.09,.45),('papel',b(1)+.45,.50,.8),('troca',b(2)+.05,.16,.6),('batida',b(2)+.3,.27,.35),('lente',b(2.8)+.1,.27,.6),
('nome',b(3)+.02,.39,.5),('rev',b(5)-.05,.46,.8),('vira',b(5)+.02,.10,.9),('troca',b(6)+.05,.16,.6),('lente',b(6.4),.27,.5),
('nome',b(8)-.05,.39,.6),('foto',b(8)+.12,.96,1.2),('batida',b(8)+.1,.27,.6),('sobe',b(9.5),.33,.35),('rev',b(11)-.05,.46,.8),
('vira',b(11)+.02,.10,.8),('batida',b(11.5)+.05,.27,.8),('batida',b(12)+.05,.27,.95),('pano',b(12.5)+.05,.09,.4),('sobe',b(13.5),.33,.7),
('grande',b(15)+.05,1.12,.95),('nome',b(17.6),.39,.45),('vira',b(18)+.02,.10,.6),('fecho',b(18)+.5,.86,.35)]
VIRADA=124*B+.01                      # virada de "Take the Lead"
ini=VIRADA-b(5);cmd=['ffmpeg','-v','error','-y','-ss',f'{ini:.3f}','-t',str(DUR),'-i','assets/music/trilha.mp3'];F=[f'[0:a]aresample=48000,volume=0.62,afade=t=in:d=0.05,afade=t=out:st={DUR-1.0:.2f}:d=1.0[m]']
for k,(n,t,p,v) in enumerate(S,1):
    at=t-p;cmd+=['-i',f'assets/sfx-limpo/{n}.wav'];cut=f'atrim=start={-at:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,' if at<0 else ''
    F.append(f'[{k}:a]{cut}adelay={max(0,int(at*1000))}:all=1,volume={v}[s{k}]')
F.append('[m]'+''.join(f'[s{k}]' for k in range(1,len(S)+1))+f'amix=inputs={len(S)+1}:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR-.4}:d=0.4[o]')
sp.run(cmd+['-filter_complex',';'.join(F),'-map','[o]','-c:a','pcm_f32le','/tmp/_a.wav'],check=True)
e=sp.run(['ffmpeg','-hide_banner','-i','/tmp/_a.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]);g=-14-I
for _ in range(4):                    # limitador + ganho até fechar em -14
    af=f'volume={g}dB,alimiter=limit=0.84:attack=2:release=60:level=0'
    e=sp.run(['ffmpeg','-hide_banner','-i','/tmp/_a.wav','-af',af+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]);g+=-14-I
print('LUFS',I,re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
sp.run(['ffmpeg','-v','error','-y','-i','/tmp/_v.mp4','-i','/tmp/_a.wav','-map','0:v','-map','1:a','-c:v','copy','-af',af,'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',sai],check=True)
