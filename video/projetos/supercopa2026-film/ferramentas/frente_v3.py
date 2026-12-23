"""Junta base.mp4 + máscaras (recorte_v3.py) em assets/video/frente.webm (VP9 com alfa, até o encerramento), em 4 partes paralelas.
Uso: python3 frente_v3.py <tmp>"""
import sys, os, json, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = sys.argv[1]; W, H = 1080, 1920
P = json.load(open(A + '/ferramentas/cortes.json')); FIM = round(P[-2][0] * 30); C = [round(p[0] * 30) for p in P[:-1]]
L = [0] + [min(C, key=lambda c: abs(c - FIM * k / 4)) for k in (1, 2, 3)] + [FIM]
def parte(k):
    a, b = L[k], L[k + 1]
    # cor puxada para dentro do recorte (tira o halo do fundo original) e borda ~1 px mais apertada
    fc = "[0:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p[c];[1:v]erosion,gblur=.8[m];[c][m]alphamerge,format=yuva420p[o]" % (a, b)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', A + '/assets/video/base.mp4', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-filter_complex', fc, '-map', '[o]',
        '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-crf', '20', '-b:v', '0', '-deadline', 'realtime', '-cpu-used', '5', '-g', '15', '-row-mt', '1', '-auto-alt-ref', '0', '-threads', '2', f'{TMP}/f{k}.webm'], stdin=subprocess.PIPE)
    for i, c in enumerate(C):
        if a <= c < b:
            n = (C + [FIM])[i + 1] - c; f = f'{TMP}/m_{c:04}.npy'
            m = np.load(f, mmap_mode='r') if os.path.exists(f) else np.zeros((n, H, W), 'u1')
            assert len(m) == n, (c, len(m), n)
            for x in m: p.stdin.write(x.tobytes())
    p.stdin.close(); assert p.wait() == 0
with ThreadPoolExecutor(4) as ex: list(ex.map(parte, range(4)))
open(f'{TMP}/fl.txt', 'w').write(''.join(f"file '{TMP}/f{k}.webm'\n" for k in range(4)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/fl.txt', '-c', 'copy', A + '/assets/video/frente.webm'], check=True)
