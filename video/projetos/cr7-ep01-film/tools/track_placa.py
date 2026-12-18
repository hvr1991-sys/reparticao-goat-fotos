"""Acha a placa de latão (clara sobre madeira escura) em cada quadro, guiado pelo rastreio prévio."""
import sys, json, cv2, numpy as np
vid, qin, out = sys.argv[1:4]
Q = {int(k): np.array(v, np.float32) for k, v in json.load(open(qin)).items()}
cap = cv2.VideoCapture(vid); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
res = {}; prev = None
for i in sorted(Q):
    q = Q[i] if prev is None else prev
    m = np.zeros(F[i].shape[:2], np.uint8); cv2.fillConvexPoly(m, q.astype(np.int32), 255)
    m = cv2.dilate(m, np.ones((41, 41), np.uint8))
    hsv = cv2.cvtColor(F[i], cv2.COLOR_BGR2HSV)
    b = ((hsv[..., 2] > 95) & (hsv[..., 0] < 35) & (hsv[..., 1] > 40)).astype(np.uint8) * 255
    b = cv2.morphologyEx(b & m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea) if cs else None
    quad = None
    if c is not None and cv2.contourArea(c) > 0.5 * cv2.contourArea(q):
        hull = cv2.convexHull(c); per = cv2.arcLength(hull, True)
        for e in np.linspace(0.01, 0.1, 30):
            a = cv2.approxPolyDP(hull, e * per, True)
            if len(a) == 4: quad = a[:, 0].astype(np.float32); break
    if quad is None: quad = q
    else:  # ordena como q (cantos mais próximos)
        quad = np.array([quad[np.argmin(np.linalg.norm(quad - p, axis=1))] for p in q], np.float32)
    res[i] = quad; prev = quad
# suaviza no tempo
ks = sorted(res); A = np.array([res[k] for k in ks]); S = A.copy()
for j in range(len(ks)):
    lo, hi = max(0, j - 2), min(len(ks), j + 3); S[j] = A[lo:hi].mean(0)
json.dump({str(k): S[j].tolist() for j, k in enumerate(ks)}, open(out, 'w')); print('ok')
