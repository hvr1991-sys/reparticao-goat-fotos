"""rostos da arte final: Cristiano (quadro do vídeo do gol 990) e Watkins (banco fotos/); devolve (rgba com cor já multiplicada, x, y, escala)
arte.py <pasta> prepara: extrai, amplia (Real-ESRGAN) e recorta -> mt/cris.png e mt/watk.png"""
import sys, os, subprocess, numpy as np, cv2
def _prep(T):
    import onnxruntime as ort; AQ = os.path.dirname(os.path.abspath(__file__)); F = AQ + '/../../../fotos/ec381e49-a954-48b3-ae85-88935c63eae8-j83/1.png'
    import render as R; L = [R.quadro('g990', 97.8, .7, 97.8 + k / 50)[:1500, :, ::-1] for k in range(5, 24)]; im = max(L, key=lambda x: cv2.Laplacian(cv2.cvtColor(x[200:800, 350:1000], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())   # quadro mais nítido, já sem o escudo gravado no canto
    o = ort.InferenceSession(T + '/m/esr.onnx', providers=['CPUExecutionProvider']); q = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255
    z = np.clip(o.run(None, {'in': q.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0) * 255, 0, 255).astype(np.uint8)[..., ::-1]; cris = cv2.addWeighted(cv2.resize(z, (1296, 1500), interpolation=cv2.INTER_AREA), .3, im, .7, 0)
    s = ort.InferenceSession(T + '/m/rvm.onnx', providers=['CPUExecutionProvider'])
    for n, im in (('cris', cris), ('watk', cv2.imread(F))):
        rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4; x = (im[..., ::-1].astype(np.float32) / 255).transpose(2, 0, 1)[None]
        for _ in range(8): _, a, *rec = s.run(None, {'src': x, **{f'r{k + 1}i': rec[k] for k in range(4)}, 'downsample_ratio': np.array([.27], np.float32)})
        a = (a[0, 0] * 255).astype(np.uint8); cv2.imwrite(f'{T}/mt/{n}.png', np.dstack([im, a])); print(n, a.shape)
def _um(T, n):
    q = cv2.imread(f'{T}/mt/{n}.png', -1).astype(np.float32); im, a = q[..., 2::-1], q[..., 3]
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 1).astype(np.float32); k, l, st, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8)); g = 1 + int(np.argmax(st[1:, 4])); a = a * cv2.dilate((l == g).astype(np.uint8), np.ones((5, 5)))
    im = np.clip(im + (im - cv2.GaussianBlur(im, (0, 0), 2)) * .5, 0, 255); return np.dstack([im * a[..., None] / 255, a])
def lugar(s, fx, fy, x, y, e): return s, x + (s.shape[1] / 2 - fx) * e, y + (s.shape[0] / 2 - fy) * e, e     # ponto (fx, fy) da foto cai em (x, y)
def rostos():
    import render as R; return lugar(_um(R.T, 'cris'), 660, 440, 530, 335, .86), lugar(_um(R.T, 'watk'), 1060, 290, 575, 1575, 1.16)
if __name__ == '__main__': _prep(sys.argv[1])
