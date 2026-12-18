"""Letreiros por cima da base + áudio mixado, master e entrega (<=45 MB)."""
import json, subprocess, sys
D = 69.834
L = json.load(open('legendas.json'))
ins = ['-i', 'work/base.mp4']
fc = []; idx = 1
def png(path):
    global idx
    ins.extend(['-loop', '1', '-framerate', '24', '-t', str(D), '-i', path]); idx += 1; return idx - 1
# escurecimento para o título
ins.extend(['-f', 'lavfi', '-t', str(D), '-i', 'color=black:s=1080x1920:r=24']); esc = idx; idx += 1
fc.append(f'[{esc}:v]format=rgba,colorchannelmixer=aa=0.7,fade=in:st=8.35:d=0.7:alpha=1[esc]')
cur = '[0:v]'
fc.append(f"{cur}[esc]overlay=enable='between(t,8.3,10.8)'[v0]"); cur = '[v0]'
def ov(path, a, b, fi=0.3, fo=0.3, xy='0:0', extra=''):
    global cur
    i = png(path); lab = f'o{i}'
    f = f'[{i}:v]format=rgba{extra}'
    if fi: f += f',fade=in:st={a}:d={fi}:alpha=1'
    if fo: f += f',fade=out:st={b - fo}:d={fo}:alpha=1'
    fc.append(f + f'[{lab}s]')
    fc.append(f"{cur}[{lab}s]overlay={xy}:enable='between(t,{a},{b})'[{lab}]"); cur = f'[{lab}]'
ov('assets/ov/titulo.png', 8.7, 10.75, fi=0.7, fo=0.25)
ov('assets/ov/aviso-ia.png', 1.0, 6.0, 0.5, 0.5)
ov('assets/ov/continua.png', 66.8, D, 0.7, 0)
ov('assets/ov/aviso-ia.png', 67.4, D, 0.5, 0)
semleg = '--sem-legenda' in sys.argv
if not semleg:
    for k, c in enumerate(L): ov(f'assets/ov/leg{k:02d}.png', c['a'], c['b'], 0.12, 0.12)
ov('assets/mosca-goat.png', 0, D, 0, 0, xy='874:150', extra=',scale=150:-1')
fc[-1] = fc[-1].replace(f'[{cur[1:-1]}]', '[vout]')
nome = sys.argv[1]
cmd = ['ffmpeg', '-v', 'error', '-y'] + ins + ['-i', 'work/mix-14.wav', '-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', f'{idx}:a',
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
       '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-t', str(D), nome]
subprocess.run(cmd, check=True); print('ok', nome)
