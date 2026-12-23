"""Recorte do apresentador quadro a quadro (RobustVideoMatting ResNet50, onnx).
Uso: python3 matte.py bruto.mp4 rvm_resnet50_fp32.onnx matte.npy
Modelo: github.com/PeterL1n/RobustVideoMatting/releases/tag/v1.0.0 (~3 min em 4 núcleos)"""
import sys, cv2, numpy as np, onnxruntime as ort
src, modelo, saida = sys.argv[1:4]
o = ort.SessionOptions(); o.intra_op_num_threads = 4
s = ort.InferenceSession(modelo, o, providers=["CPUExecutionProvider"])
cap = cv2.VideoCapture(src); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
r = np.array([0.3], np.float32)
def run(f):
    global rec
    x = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255
    _, p, *rec = s.run(None, {"src": x, **{f"r{i+1}i": rec[i] for i in range(4)}, "downsample_ratio": r})
    return p[0, 0]
ok, f0 = cap.read(); cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
for _ in range(8): run(f0)  # aquece a memória do modelo no 1º quadro
out = np.lib.format.open_memmap(saida, mode="w+", dtype=np.uint8, shape=(N, 1080, 1920))
for n in range(N):
    ok, f = cap.read(); assert ok, n
    out[n] = (run(f) * 255 + .5).astype(np.uint8)
