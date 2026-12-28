#!/usr/bin/env python3
"""Recorta o assunto de uma foto real em PNG com alfa. Não gera nem redesenha pixels do assunto.
uso: recortar.py foto saida.png [auto|ia|grabcut|cor] [x,y,w,h em pixels] [#RRGGBB]
     recortar.py foto saida.png contorno contorno.json   (contorno à mão + borda achada na foto)
contorno.json: {"poligonos":[[[x,y],...]], "furos":[...], "furos_firmes":[...], "faixa":14, "caixa":[x,y,w,h]}  em pixels da foto"""
import json, os, sys
import numpy as np
from PIL import Image

def refina(rgb, a, r=12, eps=1e-3):
    """filtro guiado: a borda do alfa segue o detalhe da foto (cabelo, tecido)"""
    import cv2
    g = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255; p = a.astype(np.float32) / 255; k = (2 * r + 1,) * 2; m = lambda x: cv2.blur(x, k)
    mg, mp = m(g), m(p); A = (m(g * p) - mg * mp) / (m(g * g) - mg * mg + eps); q = m(A) * g + m(mp - A * mg)
    faixa = cv2.dilate(a, np.ones((9, 9))) - cv2.erode(a, np.ones((9, 9)))
    q = np.clip((q - .12) / .76, 0, 1) * 255
    return np.where(faixa > 0, q, a).astype(np.uint8)

MODELO = ('https://huggingface.co/onnx-community/BiRefNet_lite-ONNX/resolve/de15b22ba131738a16dff04aab8bdf8dc32e3ac1/onnx/model.onnx', 224005088)  # pesos MIT, versão fixa
def ia(rgb, caixa=None):
    """pessoa ou objeto principal dentro da caixa. Só separa do fundo: nenhum pixel do assunto é gerado"""
    import cv2, subprocess
    try: import onnxruntime as o
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'onnxruntime'], check=True, stdout=subprocess.DEVNULL); import onnxruntime as o
    f = os.path.expanduser('~/.cache/estudio-modelos/birefnet-lite.onnx')
    if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); subprocess.run(['curl', '-sSfL', '--retry', '3', '--max-time', '240', '-o', f + '.baixando', MODELO[0]], check=True); os.path.getsize(f + '.baixando') == MODELO[1] or sys.exit('modelo veio incompleto'); os.replace(f + '.baixando', f)
    H, W = rgb.shape[:2]; x, y, w, h = caixa or (0, 0, W, H); t = rgb[max(0, y):y + h, max(0, x):x + w]; v = cv2.resize(t, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; v = ((v - [.485, .456, .406]) / [.229, .224, .225]).astype(np.float32).transpose(2, 0, 1)[None]
    c = o.InferenceSession(f, providers=['CPUExecutionProvider']); q = c.run(None, {c.get_inputs()[0].name: v})[-1].squeeze(); q = 1 / (1 + np.exp(-q)) if q.min() < 0 or q.max() > 1 else q
    q = (cv2.resize(q.astype(np.float32), (t.shape[1], t.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1) * 255).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats((q > 100).astype(np.uint8))
    if n > 1: solto = np.isin(lab, [i for i in range(1, n) if st[i, 4] < st[1:, 4].max() * (.35 if caixa else .03)]); q[cv2.dilate(solto.astype(np.uint8), np.ones((9, 9))) > 0] = 0
    a = np.zeros((H, W), np.uint8); a[max(0, y):y + h, max(0, x):x + w] = q; return a

def limpa(e, s):
    """foto que já veio recortada: tira o degrau da borda e o resto de fundo, sem mexer no miolo"""
    import cv2
    im = np.array(Image.open(e).convert('RGBA')); a = im[..., 3]; h, w = a.shape; k = max(1.6, max(h, w) / 700)
    b = cv2.copyMakeBorder(a, 40, 40, 40, 40, cv2.BORDER_REPLICATE).astype(np.float32); q = cv2.GaussianBlur(b, (0, 0), k)[40:-40, 40:-40]; q = np.clip((q - 140) * 3.2, 0, 255); perto = cv2.dilate((np.abs(cv2.Laplacian(a, cv2.CV_32F)) > 8).astype(np.uint8), np.ones((int(k * 6) | 1,) * 2)); n = np.where(perto > 0, np.minimum(q, 255), a).astype(np.uint8)
    firme = cv2.erode((a > 250).astype(np.uint8), np.ones((int(k * 3) | 1,) * 2)); borda = ((firme == 0) & (n > 0)).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels((1 - firme).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(firme > 0); mapa = np.zeros((lab.max() + 1, 3), np.uint8); mapa[lab[ys, xs]] = im[ys, xs, :3]; cor = cv2.GaussianBlur(mapa[lab], (0, 0), 1); rgb = np.where(borda[..., None] > 0, cor, im[..., :3]); os.makedirs(os.path.dirname(os.path.abspath(s)), exist_ok=True); Image.fromarray(np.dstack([rgb, n]).astype(np.uint8)).save(s); print(f'{s} · recorte recebido, borda limpa · {w}x{h} · abra sobre branco e sobre a cor da arte: resto de fundo grudado no cabelo não sai sozinho')

def main():
    e, s = sys.argv[1:3]; met = sys.argv[3] if len(sys.argv) > 3 else 'auto'; cx = sys.argv[4] if len(sys.argv) > 4 else ''; cor = sys.argv[5] if len(sys.argv) > 5 else ''
    im0 = Image.open(e)
    if met in ('auto', 'limpar') and im0.mode in ('RGBA', 'LA', 'P') and (np.array(im0.convert('RGBA'))[..., 3] < 10).mean() > .03: return limpa(e, s)
    if met == 'limpar': sys.exit('Esta imagem não tem fundo transparente: use auto, grabcut ou contorno')
    rgb = np.array(im0.convert('RGB')); h, w = rgb.shape[:2]; usado = met
    if met == 'contorno':
        import cv2
        j = json.load(open(cx)); f = int(j.get('faixa', 14)); base = np.zeros((h, w), np.uint8)
        for P in j['poligonos']: cv2.fillPoly(base, [np.array(P, np.int32)], 255)
        for P in j.get('furos', []): cv2.fillPoly(base, [np.array(P, np.int32)], 0)
        x, y, W, H = j.get('caixa', [0, 0, w, h]); x2, y2 = min(w, x + W), min(h, y + H); b = base[y:y2, x:x2]; t = rgb[y:y2, x:x2]
        k = min(1, 1400 / max(t.shape[:2])); bt = cv2.resize(b, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); tt = cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); r = max(2, int(f * k)); K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)
        den, fora = cv2.erode(bt, K, borderValue=255), cv2.dilate(bt, K); m = np.where(bt > 127, 3, 2).astype(np.uint8); m[den > 250] = 1; m[fora < 5] = 0
        cv2.grabCut(cv2.cvtColor(tt, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        q = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8); q = cv2.medianBlur(q, 5); n, lab, st, _ = cv2.connectedComponentsWithStats(q); q = np.where(np.isin(lab, [i for i in range(1, n) if st[i, 4] > st[1:, 4].max() * .05]), 255, 0).astype(np.uint8); q = cv2.GaussianBlur(cv2.resize(q, (t.shape[1], t.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 1.2 / k)
        q = np.clip((q.astype(float) - 110) * 2.2, 0, 255).astype(np.uint8); a = np.zeros((h, w), np.uint8); a[y:y2, x:x2] = q
        if j.get('furos_firmes'):
            fm = np.zeros((h, w), np.uint8); [cv2.fillPoly(fm, [np.array(P, np.int32)], 255) for P in j['furos_firmes']]; a = (a * (1 - cv2.GaussianBlur(fm, (0, 0), 2) / 255.)).astype(np.uint8)
        usado = 'contorno à mão + grabcut na borda'
    if met in ('auto', 'ia'):
        try:
            a = ia(rgb, [int(v) for v in cx.split(',')] if cx else None); usado = 'ia (BiRefNet, roda aqui)'
        except BaseException as x:
            if met == 'ia': sys.exit(f'Modelo de recorte indisponível: {x}')
            print(f'aviso: sem o modelo de recorte ({x}), usando grabcut', file=sys.stderr); met = 'cor' if cor else 'grabcut'
    if met == 'cor':
        c = np.array([int(cor.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] if cor else rgb[2, 2], float); d = np.linalg.norm(rgb - c, axis=2); a = (np.clip((d - 18) / 30, 0, 1) * 255).astype(np.uint8); usado = 'cor'
    elif met == 'grabcut':
        try: import cv2
        except ImportError: sys.exit('Falta o OpenCV: pip install opencv-python-headless')
        x, y, W, H = map(int, cx.split(',')) if cx else (int(w * .06), int(h * .03), int(w * .88), int(h * .96)); k = min(1, 900 / max(w, h)); t = cv2.resize(rgb, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        m = np.zeros(t.shape[:2], np.uint8); cv2.grabCut(cv2.cvtColor(t, cv2.COLOR_RGB2BGR), m, tuple(int(v * k) for v in (x, y, W, H)), np.zeros((1, 65)), np.zeros((1, 65)), 7, cv2.GC_INIT_WITH_RECT)
        a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(a)
        if n > 1: g = st[1:, 4].max(); a = np.where(np.isin(lab, [i for i in range(1, n) if st[i, 4] > g * .08]), 255, 0).astype(np.uint8)
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); a = refina(rgb, a); usado = 'grabcut'
    os.makedirs(os.path.dirname(os.path.abspath(s)), exist_ok=True); Image.fromarray(np.dstack([rgb, a])).save(s)
    print(f'{s} · método {usado} · {w}x{h} · assunto ocupa {(a > 127).mean() * 100:.0f}% · confira a borda a 100% antes de usar')

if __name__ == "__main__": main()
