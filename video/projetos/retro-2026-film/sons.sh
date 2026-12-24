#!/bin/bash
# efeitos do banco do dono já no tamanho usado, com fade nas pontas -> assets/sfx-limpo/
B=../../sfx; O=assets/sfx-limpo
c(){ python3 - "$@" "$B" "$O" <<'P'
import sys,subprocess,glob,wave,numpy as np
nome,busca,dur,fi,fo,pico,B,O=sys.argv[1:]; dur,fi,fo,pico=map(float,(dur,fi,fo,pico))
f=glob.glob(f'{B}/**/{busca}_byEditorPro.mp3',recursive=True)[0]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
n=int(dur*48000); e=np.convolve(x**2,np.ones(2400)/2400,'same'); k=int(e.argmax()); a=max(0,min(k-int(pico*48000),len(x)-n)); y=x[a:a+n].copy(); y/=abs(y).max()*1.05
i,j=int(fi*48000),int(fo*48000); y[:i]*=np.linspace(0,1,i); y[-j:]*=np.linspace(1,0,j)**1.5
w=wave.open(f'{O}/{nome}.wav','wb'); w.setparams((1,2,48000,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
P
}
c rasgo0 "Papel Amassado Forte" .75 .06 .3 .3; c rasgo1 "Papel Amassado2" .75 .06 .3 .3; c rasgo2 "Papel Amassado3" .75 .06 .3 .3
c vento "Whoosh Swipe10" .75 .05 .3 .35; c letra "Passos Madeira" .22 .005 .12 .03; c digita "Teclado Digitando2" .55 .02 .2 .05
c cola "Toque tecido" .4 .03 .2 .12; c foto "Digital Camera3" .8 .01 .3 .2; c fita "Papel Amassado" .3 .03 .15 .1; c batida "Passos Fortes Graves" .5 .01 .3 .05
c torcida "Gritos Comemorando" 5 .4 1.8 1.2
