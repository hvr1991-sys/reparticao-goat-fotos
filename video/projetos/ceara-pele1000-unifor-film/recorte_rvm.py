"""Recorte com matting de vídeo (RobustVideoMatting resnet50) - cabelo fio a fio.
uso: rvm_cut.py src.mp4 out.webm a b [warm]"""
import sys, subprocess, numpy as np, onnxruntime as ort
src, out, a, b = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
warm = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
W, H = 1080, 1920
s0 = max(0.0, a - warm)
so = ort.SessionOptions(); so.intra_op_num_threads = 4
sess = ort.InferenceSession(sys.argv[6] if len(sys.argv) > 6 else "/root/models/rvm_resnet50_fp32.onnx", so, providers=["CPUExecutionProvider"])
rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-ss", f"{s0}", "-t", f"{b - s0}", "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
wr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                       "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-deadline", "good", "-cpu-used", "2", "-auto-alt-ref", "0", out], stdin=subprocess.PIPE)
rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
dr = np.array([0.4], np.float32)
skip = int(round((a - s0) * 30)); nmax = int(round((b - a) * 30)); i = 0; n = 0
while n < nmax:
    buf = rd.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    x = (img.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    fgr, pha, *rec = sess.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
    i += 1
    if i <= skip: continue
    al = pha[0, 0]
    al = np.clip((al - 0.04) / 0.92, 0, 1)  # limpa véu do fundo e fecha o corpo
    fg = fgr[0].transpose(1, 2, 0)
    m = al[..., None]
    # miolo sólido: cor original; borda (cabelo): cor de frente estimada (sem cor do fundo)
    w = np.clip((m - 0.85) / 0.15, 0, 1)
    col = img.astype(np.float32) / 255 * w + fg * (1 - w)
    rgba = np.concatenate([np.clip(col, 0, 1) * 255, al[..., None] * 255], 2).astype(np.uint8)
    wr.stdin.write(rgba.tobytes()); n += 1
wr.stdin.close(); wr.wait(); rd.kill()
print(out, n, "quadros")
