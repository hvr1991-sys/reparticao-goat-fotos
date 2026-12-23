"""Recorte (fundo transparente) dos jogadores de assets/video/base.mp4 com RobustVideoMatting, plano por plano -> assets/video/frente.webm (VP9 com alfa).
Uso: python3 recorte_v3.py rvm_resnet50_fp32.onnx <tmp>   (a taça vem de <tmp>/taca/*.png se existir: máscaras do BiRefNet a cada 8 quadros)"""
import sys, os, json, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD, TMP = sys.argv[1:3]; W, H = 1080, 1920
P = json.load(open(A + '/ferramentas/cortes.json')); FIM = P.pop()[0]; q = lambda t: round(t * 30)
J = [(q(p[0]), q(P[i+1][0] if i+1 < len(P) else FIM), p[1]) for i, p in enumerate(P)]
PULA = {'estadio', 'verde', 'amarela', 'gol_canto', 'cr_olho', None}
LONGE = {'pen_bate', 'cr_arranca', 'falta_bola', 'toney_gol2'}
def faz(j):
    a, b, n = j; o = f'{TMP}/m_{a:04}.npy'
    if n in PULA: return
    import cv2, onnxruntime as ort
    f = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', A + '/assets/video/base.mp4', '-vf', f'trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, 'u1').reshape(-1, H, W, 3)
    if n == 'taca':
        ks = sorted(int(x[:-4]) for x in os.listdir(f'{TMP}/taca') if int(x[:-4]) >= a and int(x[:-4]) < b)
        M = {k: cv2.imread(f'{TMP}/taca/{k}.png', -1)[..., 3].astype('f4') for k in ks}; out = []
        for k in range(a, b):
            l = max(x for x in ks if x <= k); r = min([x for x in ks if x >= k] or [l]); w = (k - l) / max(1, r - l); out.append((M[l] * (1 - w) + M[r] * w).astype('u1'))
        return np.save(o, np.stack(out))
    so = ort.SessionOptions(); so.intra_op_num_threads = 1; s = ort.InferenceSession(MOD, so, providers=['CPUExecutionProvider'])
    ds = np.array([.6 if n in LONGE else .28], 'f4'); r = [np.zeros((1, 1, 1, 1), 'f4')] * 4; out = []
    seq = list(range(min(6, len(f)) - 1, 0, -1)) + list(range(len(f)))   # aquece a memória do modelo
    for i in seq:
        x = (f[i].astype('f4') / 255).transpose(2, 0, 1)[None]
        _, p, *r = s.run(None, {'src': x, 'r1i': r[0], 'r2i': r[1], 'r3i': r[2], 'r4i': r[3], 'downsample_ratio': ds}); out.append(p[0, 0])
    m = np.stack(out[-len(f):]); np.save(o, (np.clip((m - .08) / .84, 0, 1) * 255).astype('u1'))
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(faz, [j for j in J if not os.path.exists(f'{TMP}/m_{j[0]:04}.npy')]))
