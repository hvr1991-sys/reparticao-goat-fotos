import sys, json, cv2, numpy as np
vid, qf, out = sys.argv[1:4]; Q = json.load(open(qf)); ks = sorted(int(k) for k in Q)
sel = ks[::max(1, len(ks)//8)][:8]; cap = cv2.VideoCapture(vid); tiles = []
for i in sel:
    cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
    cv2.polylines(f, [np.array(Q[str(i)], np.int32)], True, (0, 0, 255), 2)
    cv2.putText(f, str(i), (20, 60), 0, 2, (0, 255, 0), 3); tiles.append(cv2.resize(f, (270, 480)))
cv2.imwrite(out, np.hstack(tiles))
