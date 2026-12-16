"""Recorte refinado do apresentador com Robust Video Matting (RVM, ONNX, CPU), coerente no tempo (sem tremer a borda).
Modelo: rvm_resnet50_fp32.onnx (github.com/PeterL1n/RobustVideoMatting, releases v1.0.0, GPL-3.0 só para a ferramenta).
Uso: python3 matte_rvm.py modelo.onnx video.mp4 saida.webm [--ss A --t DUR] [--dr 0.375] [--warm 1.0]
--warm: segundos antes de A que rodam só para aquecer o estado recorrente (borda estável já no 1º quadro).
Saída: WebM VP9 com alfa (cor do próprio vídeo; alfa do RVM, levemente fechado e suavizado)."""
import argparse, subprocess, sys
import numpy as np
import onnxruntime as ort

ap = argparse.ArgumentParser()
ap.add_argument("model"); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--ss", type=float, default=0); ap.add_argument("--t", type=float, default=None)
ap.add_argument("--dr", type=float, default=0.375); ap.add_argument("--warm", type=float, default=1.0)
ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
ap.add_argument("--alpha-png", default=None, help="opcional: salva alfa cinza bruto (raw) para depuração")
a = ap.parse_args()
W, H = a.w, a.h
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(a.model, so, providers=["CPUExecutionProvider"])
warm = min(a.warm, a.ss)
start = a.ss - warm
dur = (a.t if a.t else 1e9) + warm
cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", a.src, "-t", f"{dur:.3f}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                        "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-deadline", "good",
                        "-cpu-used", "5", "-auto-alt-ref", "0", a.out], stdin=subprocess.PIPE)
from PIL import Image, ImageFilter


def limpa(al, rgb, fg):
    """Tira pedaços claros do fundo (camisas brancas penduradas) grudados na borda acima dos ombros.
    Só mexe numa faixa de ~44 px junto da borda (dentes e olhos ficam longe dela) e acima da linha dos ombros."""
    h2 = al[::2, ::2]
    m = (h2 > 0.5).astype(np.uint8) * 255
    im = Image.fromarray(m)
    for _ in range(3):
        im = im.filter(ImageFilter.MinFilter(15))       # erosão ~22 px (meia resolução) = 44 px
    inner = np.asarray(im) > 0
    band = (h2 > 0.02) & ~inner
    wid = (h2 > 0.5).sum(1)
    rows = np.where(wid > 0)[0]
    if not len(rows): return al
    top = rows[0]
    hw = np.median(wid[top + 40:top + 110]) if len(rows) > 120 else wid.max()
    sh = np.where((np.arange(len(wid)) > top + 100) & (wid > hw * 1.7))[0]
    ysh = sh[0] if len(sh) else len(wid)
    f = rgb[::2, ::2].astype(np.float32)
    mx, mn = f.max(2), f.min(2)
    white = (mx > 175) & ((mx - mn) < 38)
    # véu: alfa parcial com cor clara (não é cabelo escuro) junto da borda, acima dos ombros
    g = fg[::2, ::2]
    lum = (.299 * g[..., 0] + .587 * g[..., 1] + .114 * g[..., 2]) * 255
    solid = Image.fromarray(((h2 > 0.9) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    perto = np.asarray(solid) > 0                       # até ~8 px do miolo sólido (fios de cabelo)
    veu = band & (h2 < 0.8) & ((lum > 62) | ~perto)
    kill = band & white
    kill[ysh - 6:] = False
    veu[ysh - 6:] = False
    kill = np.asarray(Image.fromarray(kill.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))) / 255.0
    k = np.repeat(np.repeat(kill, 2, 0), 2, 1)[:al.shape[0], :al.shape[1]]
    v = np.repeat(np.repeat(veu, 2, 0), 2, 1)[:al.shape[0], :al.shape[1]]
    sm = np.clip((al - 0.5) / 0.35, 0, 1); sm = sm * sm * (3 - 2 * sm)
    longe = np.repeat(np.repeat(veu & ~perto, 2, 0), 2, 1)[:al.shape[0], :al.shape[1]]
    al = np.where(longe, 0, np.where(v, al * sm, al))
    return al * (1 - k)


rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
dr = np.array([a.dr], np.float32)
nwarm = int(round(warm * 30)); i = 0; n = W * H * 3
while True:
    b = p.stdout.read(n)
    if len(b) < n: break
    rgb = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    src = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
    i += 1
    if i <= nwarm: continue
    al = pha[0, 0]
    al = np.clip((al - 0.04) / 0.92, 0, 1)            # tira véu residual e fecha o miolo
    fgf = fgr[0].transpose(1, 2, 0)
    al = limpa(al, rgb, fgf)
    A = (al * 255 + 0.5).astype(np.uint8)
    # borda sem cor do fundo: onde o alfa é parcial usa a cor de primeiro plano estimada pelo RVM
    fg = (np.clip(fgr[0].transpose(1, 2, 0), 0, 1) * 255 + 0.5).astype(np.uint8)
    m = (al < 0.985)[..., None]
    col = np.where(m, fg, rgb)
    out.stdin.write(np.dstack([col, A]).tobytes())
    if i % 30 == 0: print(f"  {(i - nwarm) / 30:.1f}s", file=sys.stderr, flush=True)
out.stdin.close(); out.wait()
print("ok", a.out, i - nwarm, "quadros")
