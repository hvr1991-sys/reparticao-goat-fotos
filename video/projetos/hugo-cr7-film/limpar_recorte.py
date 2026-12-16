"""Limpa o recorte dos ganchos: o modelo (u2net_human_seg) junta as camisas penduradas atrás do Henrique ao corpo.
Mantém só cabeça (elipse achada pela cor da pele do rosto, quadro a quadro, suavizada) + pescoço + tronco abaixo do ombro,
e suaviza a borda (desfoque leve no alfa). Rodar depois do recorte_ganchos.py:
python3 limpar_recorte.py base.mp4 a-b ... (mesmas janelas)"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

W, H = 1080, 1920
src, wins = sys.argv[1], [tuple(map(float, w.split("-"))) for w in sys.argv[2:]]


def frames(cmd, ch):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, ch)


def skin(rgb):
    f = rgb.astype(np.float32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Y = .299 * R + .587 * G + .114 * B
    Cr, Cb = (R - Y) * .713 + 128, (B - Y) * .564 + 128
    return (Cr > 138) & (Cr < 175) & (Cb > 80) & (Cb < 125) & (Y > 60)


def face(rgb):
    s = skin(rgb[600:1150, 200:880])
    col = s[160:400].sum(0).astype(float)          # faixa do meio do rosto (y 760-1000)
    c = int(np.argmax(np.convolve(col, np.ones(41) / 41, "same")))
    thr = col.max() * 0.3
    l = c
    while l > 0 and col[l - 1] > thr: l -= 1
    r = c
    while r < len(col) - 1 and col[r + 1] > thr: r += 1
    rows = s[:, l:r + 1].sum(1) > (r - l) * 0.3
    top = int(np.argmax(rows))
    return 200 + (l + r) / 2, (r - l), 600 + top        # centro x, largura do rosto, topo da testa


yy, xx = np.mgrid[0:H, 0:W]
for i, (a, b) in enumerate(wins):
    cut = f"assets/cut/gancho-{i:02d}.webm"
    n = int(round((b - a) * 30))
    base = list(frames(["ffmpeg", "-v", "error", "-i", src, "-ss", f"{a}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], 3))
    F = np.array([face(f) for f in base])
    k = np.ones(7) / 7
    F = np.stack([np.convolve(np.pad(F[:, j], 3, mode="edge"), k, "valid") for j in range(3)], 1)
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-deadline", "good",
                            "-cpu-used", "4", f"assets/cut/gancho-{i:02d}-limpo.webm"], stdin=subprocess.PIPE)
    alphas = frames(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", cut, "-frames:v", str(n), "-vf", "alphaextract", "-f", "rawvideo", "-pix_fmt", "gray", "-"], 1)
    for j, (rgb, al) in enumerate(zip(base, alphas)):
        cx, fw, top = F[j]
        cx -= fw * 0.03
        hw = fw * 0.57                                   # meia largura da cabeça (cabelo e orelhas)
        ht = top - fw * 0.42                             # topo do cabelo
        cy = ht + fw * 0.95
        head = ((xx - cx) / hw) ** 2 + ((yy - cy) / (fw * 0.95)) ** 2 <= 1
        neck = (np.abs(xx - cx) < fw * 0.5) & (yy > cy)
        body = np.abs(xx - cx) < fw * 0.5 + np.clip(yy - 1165, 0, None) * 3.2   # ombros em trapézio
        m = (head | (neck & body) | (body & (yy > 1165))).astype(np.uint8) * 255
        m = np.asarray(Image.fromarray(m).filter(ImageFilter.GaussianBlur(4)))
        a2 = (al[..., 0].astype(np.uint16) * m // 255).astype(np.uint8)
        a2 = np.asarray(Image.fromarray(a2).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(2.2)))
        out.stdin.write(np.dstack([rgb, a2]).tobytes())
    out.stdin.close(); out.wait()
    print(cut, "limpo:", n, "quadros; rosto x≈%.0f larg≈%.0f topo≈%.0f" % tuple(F.mean(0)))
