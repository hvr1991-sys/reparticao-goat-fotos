"""Rastreia um quadrilátero plano (papel, placa) num vídeo.
uso: track.py video.mp4 ref_frame "x1,y1 x2,y2 x3,y3 x4,y4" f_ini f_fim saida.json [margem]"""
import sys, json, cv2, numpy as np
vid, ref, quad, fa, fb, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
marg = int(sys.argv[7]) if len(sys.argv) > 7 else 20
Q0 = np.array([[float(v) for v in p.split(',')] for p in quad.split()], np.float32)
cap = cv2.VideoCapture(vid); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY))
def mask_for(q, shape):
    m = np.zeros(shape, np.uint8); cv2.fillConvexPoly(m, q.astype(np.int32), 255)
    return cv2.dilate(m, np.ones((2*marg+1, 2*marg+1), np.uint8))
def step(a, b, q):
    pts = cv2.goodFeaturesToTrack(frames[a], 400, 0.005, 5, mask=mask_for(q, frames[a].shape), blockSize=7)
    if pts is None or len(pts) < 8: return np.eye(3)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(frames[a], frames[b], pts, None, winSize=(31, 31), maxLevel=4)
    p0r, st2, _ = cv2.calcOpticalFlowPyrLK(frames[b], frames[a], p1, None, winSize=(31, 31), maxLevel=4)
    good = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm(pts - p0r, axis=2)[:, 0] < 1.0)
    if good.sum() < 8: return np.eye(3)
    H, _ = cv2.findHomography(pts[good], p1[good], cv2.RANSAC, 2.0)
    return H if H is not None else np.eye(3)
quads = {ref: Q0}
for d, rng in ((1, range(ref + 1, fb + 1)), (-1, range(ref - 1, fa - 1, -1))):
    q = Q0.copy()
    for i in rng:
        H = step(i - d, i, q)
        q = cv2.perspectiveTransform(q[None], H)[0]
        quads[i] = q
json.dump({str(k): v.tolist() for k, v in sorted(quads.items())}, open(out, 'w'))
print('ok', len(quads))
