"""Mosca GOAT (mesma posição/tamanho do Ep. 01: x 874, y 150, 150 px) + áudio -14 LUFS; entrega H.264 2 passadas <= 45 MB."""
import subprocess, sys, os
D = 49.25; out = sys.argv[1] if len(sys.argv) > 1 else 'entrega/cr7-ep02.mp4'
os.makedirs(os.path.dirname(out), exist_ok=True)
V = int(45 * 8 * 1024 * 1024 / D / 1000 - 192); V = min(V, 6000)
base = ['ffmpeg', '-v', 'error', '-y', '-i', 'work/base.mp4', '-i', 'assets/mosca-goat.png', '-i', 'work/mix-14.wav',
        '-filter_complex', '[1:v]scale=150:-1[m];[0:v][m]overlay=874:150[v]', '-map', '[v]', '-map', '2:a',
        '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{V}k', '-maxrate', '9M', '-bufsize', '12M', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-t', str(D)]
subprocess.run(base + ['-pass', '1', '-passlogfile', 'work/p2', '-an', '-f', 'null', '/dev/null'], check=True)
subprocess.run(base + ['-pass', '2', '-passlogfile', 'work/p2', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
print('ok', out, os.path.getsize(out) / 1e6, 'MB', V, 'kbps')
