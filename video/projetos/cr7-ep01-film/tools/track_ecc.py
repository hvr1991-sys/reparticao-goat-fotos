"""Refina rastreio de quadrilátero com ECC (homografia direta para o quadro de referência, sem deriva).
uso: track_ecc.py video.mp4 entrada.json ref saida.json [margem]"""
import sys, json, cv2, numpy as np
vid, qin, ref, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
marg = int(sys.argv[5]) if len(sys.argv) > 5 else 10
Q = {int(k): np.array(v, np.float32) for k, v in json.load(open(qin)).items()}
cap = cv2.VideoCapture(vid); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32))
Q0 = Q[ref]; m = np.zeros(F[0].shape, np.uint8); cv2.fillConvexPoly(m, Q0.astype(np.int32), 255)
m = cv2.dilate(m, np.ones((2*marg+1,)*2, np.uint8))
res = {}
for i in sorted(Q):
    H = cv2.getPerspectiveTransform(Q0, Q[i]).astype(np.float32)
    # ECC: warp maps template coords -> input coords
    try:
        _, H = cv2.findTransformECC(F[ref], F[i], H, cv2.MOTION_HOMOGRAPHY,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
    except cv2.error as e:
        print('ecc falhou', i)
    res[i] = cv2.perspectiveTransform(Q0[None], H.astype(np.float64))[0].tolist()
json.dump({str(k): v for k, v in res.items()}, open(out, 'w')); print('ok')
