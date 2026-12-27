#!/usr/bin/env python3
"""Pós v2: desfoque radial, clarões estourados, inversão rápida, separação de cor, mosca, trilha e efeitos, -14 LUFS.
uso: python3 post.py bruto.mp4 final.mp4"""
import subprocess as sp,sys,re,os
import numpy as np
from PIL import Image
from multiprocessing import Pool
ent,sai=sys.argv[1:3];W,H,FPS=1080,1920,30;DUR=7.6
def faixa(t,a,b): return a-1e-3<=t<b-1e-3
def desf(t):                                  # força do desfoque radial
    for a,b,f0,f1 in ((1.16,1.26,.6,.8),(1.26,1.42,.4,.15),(3.53,3.60,.05,.15),(3.60,3.72,.25,.5),(3.72,3.84,.75,.35)):
        if faixa(t,a,b): return f0+(f1-f0)*(t-a)/(b-a)
    return 0
def radial(a,f):
    im=Image.fromarray(a);n=20;ac=np.zeros((H,W,3),np.float32);cx,cy=W/2,H*.49
    for i in range(n):
        k=1/(1+f*.40*(i/n));ac+=np.asarray(im.transform((W,H),0,(k,0,cx*(1-k),0,k,cy*(1-k)),2),np.float32)
    return ac/n
def zoom(a,s):
    k=1/s;return np.asarray(Image.fromarray(a.clip(0,255).astype(np.uint8)).transform((W,H),0,(k,0,W/2*(1-k),0,k,H*.55*(1-k)),2),np.float32)
def rgbsep(a,d):
    b=a.copy();b[:,:-d,0]=a[:,d:,0];b[:,d:,2]=a[:,:-d,2];return b
mo=Image.open('assets/img/mosca-goat.png').convert('RGBA');mo=mo.resize((150,round(150*mo.height/mo.width)),1)
MA=np.asarray(mo.getchannel('A'),np.float32)[...,None]/255
def quadro(x):
    q,i,ant=x;t=i/FPS;a=np.frombuffer(q,np.uint8).reshape(H,W,3);f=desf(t);a=radial(a,f) if f else a.astype(np.float32)
    if faixa(t,1.0,1.12) or faixa(t,2.66,2.74) or faixa(t,5.6,5.74): a=rgbsep(a,4)
    if faixa(t,.24,.33): a=rgbsep(a,6)
    if faixa(t,3.72,3.80) and ant: a=a*.55+radial(np.frombuffer(ant,np.uint8).reshape(H,W,3),.8)*.45   # fusão do mergulho
    if faixa(t,1.46,1.60): a=a*2.2+170                              # papel estourado
    if faixa(t,4.59,4.66): a=a*2.6+(255-a)*.0+np.clip(a.max(2,keepdims=True)-90,0,255)*.9
    elif faixa(t,4.66,4.79): a=a*.58+107*(1-(t-4.66)*2)
    elif faixa(t,5.33,5.43): a=.55*a+.45*zoom(a,1.16);l=a.mean(2,keepdims=True);a=(a+(l-a)*.25+(255-2*l)*.18)*.62+122                                                 # solarizado
    elif faixa(t,5.43,5.50): a=a*.86+36
    a=a.clip(0,255);y,z=150,W-206;h=MA.shape[0];p=a[y:y+h,z:z+150];p[:]=p*(1-MA)+(255 if t<1.39 else 11)*MA
    return a.astype(np.uint8).tobytes()
def fonte():
    r=sp.Popen(['ffmpeg','-v','error','-i',ent,'-f','rawvideo','-pix_fmt','rgb24','-r',str(FPS),'-'],stdout=sp.PIPE);i=0;L=[]
    while len(q:=r.stdout.read(W*H*3))==W*H*3: L.append(q);L=L[-4:];yield q,i,(L[0] if 3.71<i/FPS<3.81 else None);i+=1
def video():
    w=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','/tmp/_v.mp4'],stdin=sp.PIPE)
    n=0
    with Pool(4) as P:
        for b in P.imap(quadro,fonte(),chunksize=2): w.stdin.write(b);n+=1
    w.stdin.close();w.wait();print('quadros',n)
def som():
    # (arquivo, momento do PICO no vídeo, pico dentro do arquivo, volume)
    S=[('papel',.10,.12,.5),('troca',.21,.16,.45),('pano',.33,.09,.5),('batida',.34,.27,.55),('troca',.61,.16,.4),('batida',.70,.27,.4),('nome',.88,.39,.6),
       ('rev',1.36,.46,.7),('vira',1.42,.10,1.0),('abre',1.62,.57,.35),('troca',1.86,.16,.6),('papel',2.24,.45,.55),('lente',2.12,.27,.5),
       ('vira',2.53,.10,.9),('sobe',2.50,.33,.5),('pano',2.78,.09,.35),('nome',3.62,.39,.6),('batida',3.76,.27,.8),
       ('foto',4.60,.96,.9),('grande',4.62,1.12,.9),('troca',4.90,.16,.6),('lente',5.20,.27,.5),('abre',5.36,.57,.6),('vira',5.53,.10,.9),('fecho',5.75,.86,.3)]
    ini=124*60/140+.01-2.53                    # a virada da música cai em 2,53 s, como na referência
    cmd=['ffmpeg','-v','error','-y','-ss',f'{ini:.3f}','-t',str(DUR),'-i','assets/music/trilha.mp3']
    F=[f"[0:a]aresample=48000,volume='if(lt(t,1.4),.7,if(lt(t,2.5),.75,if(between(t,5.22,5.5),.4,if(lt(t,5.5),1.25,1.6))))':eval=frame,afade=t=in:d=0.04,afade=t=out:st={DUR-.7:.2f}:d=0.7[m]"]
    for k,(n,t,p,v) in enumerate(S,1):
        at=t-p;cmd+=['-i',f'assets/sfx-limpo/{n}.wav'];cut=f'atrim=start={-at:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,' if at<0 else ''
        F.append(f'[{k}:a]{cut}adelay={max(0,int(at*1000))}:all=1,volume={v}[s{k}]')
    F.append('[m]'+''.join(f'[s{k}]' for k in range(1,len(S)+1))+f'amix=inputs={len(S)+1}:normalize=0:duration=first,atrim=0:{DUR},afade=t=out:st={DUR-.5}:d=0.5[o]')
    sp.run(cmd+['-filter_complex',';'.join(F),'-map','[o]','-c:a','pcm_f32le','/tmp/_a.wav'],check=True)
    med=lambda af:sp.run(['ffmpeg','-hide_banner','-i','/tmp/_a.wav','-af',af+'ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    lufs=lambda e:float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
    g=-14-lufs(med(''))
    for _ in range(4): af=f'volume={g}dB,alimiter=limit=0.84:attack=2:release=60:level=0';e=med(af+',');g+=-14-lufs(e)
    print('LUFS',lufs(e),'pico',re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1])
    sp.run(['ffmpeg','-v','error','-y','-i','/tmp/_v.mp4','-i','/tmp/_a.wav','-map','0:v','-map','1:a','-c:v','copy','-af',af,'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',sai],check=True)
if __name__=='__main__':
    if '--som' not in sys.argv: video()
    som()
