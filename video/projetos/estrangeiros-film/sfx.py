import subprocess, re, glob, sys
B='../../sfx'
def prep(nome, arq, dur):
    src=glob.glob(f'{B}/*/{arq}_byEditorPro.mp3')[0]
    out=subprocess.run(['ffmpeg','-i',src,'-af','silencedetect=n=-45dB:d=0.02','-f','null','-'],capture_output=True,text=True).stderr
    m=re.search(r'silence_start: ([\d.]+)',out); on=0.0
    if m and float(m.group(1))<0.01:
        e=re.search(r'silence_end: ([\d.]+)',out); on=float(e.group(1)) if e else 0
    fo=min(0.35,dur*0.4)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{max(0,on-0.005):.3f}','-i',src,'-t',str(dur),'-af',
      f'afade=t=in:d=0.006,afade=t=out:st={dur-fo:.3f}:d={fo:.3f}','-ar','48000','-ac','2',f'assets/sfx-limpo/{nome}.wav'],check=True)
    print(nome,'onset',on)
for a in [('impacto','Impacto Curto',1.4),('slam','Cinematic Impacto7',1.5),('whoosh','Whoosh Fino2',0.9),('whoosh2','Whoosh Fino5',0.9),
          ('click','Futurista Click',0.5),('tick','Futurista Click4',0.25),('shutter','Shutter Câmera',0.7),('ui','UI_Interface',0.9),
          ('ui2','UI_Interface3',0.9),('riser','Riser Ouro Curto',2.6),('zoom','Zoom Lente Camera9',0.5)]:
    prep(*a)
