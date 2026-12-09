#!/usr/bin/env python3
"""Textura anime (cel shading + traço de nanquim + retícula) para fotos.
uso: anime.py entrada.jpg saida.jpg [--k 10] [--largura 2200]"""
import sys, argparse, cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("ent"); ap.add_argument("sai")
ap.add_argument("--k", type=int, default=12)
ap.add_argument("--largura", type=int, default=2200)
ap.add_argument("--traco", type=float, default=1.0)
ap.add_argument("--suave", type=float, default=0.0, help="0 = efeito cheio; 0.3 = alivia um pouco (traço, retícula, saturação e mistura com a foto)")
a = ap.parse_args()

img = cv2.imread(a.ent)
h, w = img.shape[:2]
s = a.largura / max(w, h) if max(w, h) > a.largura else a.largura / max(w, h)
img = cv2.resize(img, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
h, w = img.shape[:2]

# cor: suaviza mantendo bordas (cel) e quantiza
cel = img.copy()
for _ in range(4):
    cel = cv2.bilateralFilter(cel, 9, 40, 9)
Z = cel.reshape(-1, 3).astype(np.float32)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0)
samp = Z[np.random.default_rng(1).choice(len(Z), min(len(Z), 60000), replace=False)]
_, _, centers = cv2.kmeans(samp, a.k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
lab = np.concatenate([np.argmin(((Z[i:i+500000, None, :] - centers[None]) ** 2).sum(-1), 1) for i in range(0, len(Z), 500000)])
q = centers[lab].reshape(h, w, 3).astype(np.uint8)
q = cv2.medianBlur(q, 5)
# saturação e contraste "anime"
hsv = cv2.cvtColor(q, cv2.COLOR_BGR2HSV).astype(np.float32)
hsv[..., 1] = np.clip(hsv[..., 1] * (1.35 - 0.4 * a.suave), 0, 255)
hsv[..., 2] = np.clip((hsv[..., 2] - 128) * 1.12 + 136, 0, 255)
q = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

# traço: bordas com espessura de pincel
g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
g = cv2.medianBlur(g, 7)
ed = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 5)
can = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(cel, cv2.COLOR_BGR2GRAY), (5, 5), 0), 40, 110)
can = cv2.dilate(can, np.ones((2, 2), np.uint8))
m = (np.minimum(ed, 255 - can) < 128).astype(np.uint8)
# tira respingos: componentes pequenos e compactos somem, traços longos ficam
n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
area = st[:, cv2.CC_STAT_AREA]; ext = np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT])
lim = max(18, int(w * h / 90000))
keep = (area >= lim) & (ext >= lim // 2); keep[0] = False
m = keep[lbl].astype(np.uint8)
ink = 1 - cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0)
ink = 1 - (1 - ink) * a.traco * (1 - a.suave)

# retícula (screentone) nas sombras
lum = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
yy, xx = np.mgrid[0:h, 0:w]
per = 7.0
cx = (xx + yy) / np.sqrt(2); cy = (xx - yy) / np.sqrt(2)
dist = np.sqrt(((cx % per) - per / 2) ** 2 + ((cy % per) - per / 2) ** 2) / (per / 2)
rad = np.clip((0.42 - lum) / 0.42, 0, 1) * 0.9
dots = (dist < rad).astype(np.float32)
tone = 1 - dots * 0.55 * (1 - a.suave)

out = q.astype(np.float32) * ink[..., None] * tone[..., None]
out = out * (1 - 0.6 * a.suave) + img.astype(np.float32) * (0.6 * a.suave)  # devolve um pouco da foto
cv2.imwrite(a.sai, np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(a.sai, w, h)
