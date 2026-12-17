# Rastreia a bola (YOLO) em cada trecho de cortes.json e grava o centro x por tempo.
import json, subprocess, sys, numpy as np
from ultralytics import YOLO
bruto, cortes, saida = sys.argv[1:4]
FPS = 4
m = YOLO(sys.argv[4] if len(sys.argv) > 4 else 'yolov8m.pt')
c = json.load(open(cortes))
out = []
W, H = 1920, 1080
for gi, g in enumerate(c):
    for a, b in g['seg']:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', bruto,
                              '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
        pts = []
        k = 0
        while True:
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            r = m.predict(f, imgsz=1280, classes=[0, 32], conf=0.08, verbose=False)[0]
            balls = []; pes = []
            for bx in r.boxes:
                x1, y1, x2, y2 = [float(v) for v in bx.xyxy[0]]
                cl = int(bx.cls); cf = float(bx.conf)
                if cl == 32 and (x2 - x1) < 80 and y1 > 120: balls.append((cf, (x1 + x2) / 2, (y1 + y2) / 2))
                if cl == 0 and cf > 0.3: pes.append(((x1 + x2) / 2, (y2 - y1)))
            pts.append({'t': a + k / FPS, 'balls': balls, 'pes': pes})
            k += 1
        out.append({'g': gi, 'a': a, 'b': b, 'pts': pts})
        print(gi, a, b, len(pts), sum(1 for q in pts if q['balls']), flush=True)
json.dump(out, open(saida, 'w'))
