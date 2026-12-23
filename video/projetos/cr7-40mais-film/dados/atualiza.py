"""v4: troca na narração só as frases com número que mudou, no mesmo lugar e volume (o resto da voz e dos tempos fica igual).
Uso: python3 dados/atualiza.py narracao-antiga.wav pasta-das-tomadas   (tomadas: <frase>.wav de voz.py)"""
import subprocess,sys,json,numpy as np
SR=48000;velha,P=sys.argv[1:]
def le(f,af="anull"): return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",f,"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32).copy()
v=le(velha);J=json.load(open("dados/falas.json"))
rms=lambda a:np.sqrt((a[np.abs(a)>.02]**2).mean())
# frase: [(início na tomada, fim na tomada, atraso dentro da janela)]
M={4:[(0,9,0)],6:[(0,2.78,.12),(2.78,9,.30)],7:[(0,9,.2)],8:[(0,9,0)]}
for i,ps in M.items():
    a0,a1=[int(x*SR) for x in J[i]];alvo=rms(v[a0:a1])
    n=le(f"{P}/{i}.wav","highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2");n*=alvo/rms(n)
    v[a0-int(.05*SR):a1+int(.1*SR)]=0
    for a,b,d in ps:
        c=n[int(a*SR):int(b*SR)].copy();f=int(.012*SR);c[:f]*=np.linspace(0,1,f);c[-f*2:]*=np.linspace(1,0,f*2)
        p=a0+int((a+d)*SR);v[p:p+len(c)]+=c;print(i,round(p/SR,3),round((p+len(c))/SR,3),J[i])
print("pico",np.abs(v).max());v=np.clip(v,-.89,.89)
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-c:a","pcm_s16le","assets/audio/narracao.wav"],input=v.tobytes(),check=True)
