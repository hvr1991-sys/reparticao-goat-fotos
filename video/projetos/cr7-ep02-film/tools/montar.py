"""Monta a imagem do Ep. 02: cada take cortado, com cor da série e zoom lento discreto; concatena em work/base.mp4.
Cortes em tools/cortes.json: [take, início, duração, cor]. Fim: 2 s de preto (respiro da trilha)."""
import json, subprocess
VEST = "eq=contrast=1.08:saturation=1.04:gamma=0.97,colorbalance=rs=-0.03:gs=-0.01:bs=0.05:rh=0.05:gh=0.025:bh=-0.04,vignette=angle=PI/5"
MAD = "eq=contrast=1.04:saturation=1.03:gamma=1.0,colorbalance=rm=0.03:gm=0.01:bm=-0.03:rh=0.02:bh=-0.02,vignette=angle=PI/6"
# retrospectiva: P&B com contraste de cinema, sem esmagar o rosto, grão leve
PB = "hue=s=0,eq=contrast=1.18:brightness=0.03:gamma=1.08,curves=master='0/0.02 0.25/0.22 0.6/0.66 1/0.98',vignette=angle=PI/4.5,noise=alls=7:allf=t"
FIN = "eq=contrast=1.12:gamma=0.97,vignette=angle=PI/5"
COR = {'vest': VEST, 'mad': MAD, 'pb': PB, 'final': FIN}
ZOOM = {'ep01_take_06': 1.05, 'take_01': 1.06, 'take_02': 1.04, 'take_03': 1.05, 'take_04': 1.05, 'take_05': 1.04, 'take_06': 1.06, 'take_final': 1.07}
E = ['-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '24']
cortes = json.load(open('tools/cortes.json'))
lst = []
for i, (t, a, d, c) in enumerate(cortes):
    nq = round(d * 24); z = ZOOM[t]
    zp = f"scale=2160:3840:flags=lanczos,zoompan=z='1+({z}-1)*on/{nq}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24"
    vf = f"{zp},{COR[c]},unsharp=5:5:0.35"
    out = f'work/seg/{i}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(d), '-i', f'bruto/{t}.mp4', '-vf', vf] + E + [out], check=True)
    lst.append(f"file 'seg/{i}.mp4'")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=24', '-t', '2'] + E + ['work/seg/preto.mp4'], check=True)
lst.append("file 'seg/preto.mp4'")
open('work/lista.txt', 'w').write('\n'.join(lst) + '\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'work/lista.txt', '-c', 'copy', 'work/base.mp4'], check=True)
print(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'work/base.mp4'], capture_output=True, text=True).stdout)
