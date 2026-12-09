"""Limpa o recorte (webm com alfa): mantém só a maior mancha (o apresentador) em cada quadro,
apagando pedaços soltos do fundo que o remove-background às vezes deixa (ex.: um globo do papel de parede).
Uso: python3 limpar_alpha.py assets/cut/gancho-01.webm [...]"""
import subprocess, sys, os
import numpy as np
from scipy import ndimage

W, H = 1080, 1920
for f in sys.argv[1:]:
    fps = "30"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", f, "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    tmp = f + ".tmp.webm"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "18", "-b:v", "0", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4", tmp],
                           stdin=subprocess.PIPE)
    # 1ª passada: topo da máscara em cada quadro; o normal é o topo da cabeça
    tops = []
    d0 = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", f, "-vf", "alphaextract,scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    for i in range(len(d0) // (270 * 480)):
        a = np.frombuffer(d0[i * 270 * 480:(i + 1) * 270 * 480], np.uint8).reshape(480, 270) > 100
        r = np.where(a.any(axis=1))[0]
        tops.append(int(r[0]) * 4 if len(r) else H)
    ref = int(np.percentile(tops, 60))
    n = tiradas = 0
    while True:
        buf = dec.stdout.read(W * H * 4)
        if len(buf) < W * H * 4:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 4).copy()
        small = fr[::4, ::4, 3] > 40
        lab, k = ndimage.label(small)
        if k > 1:
            sizes = ndimage.sum(small, lab, range(1, k + 1))
            keep = lab == (1 + int(np.argmax(sizes)))
            keep = ndimage.binary_dilation(keep, iterations=3)
            full = np.repeat(np.repeat(keep, 4, 0), 4, 1)[:H, :W]
            if (fr[..., 3][~full] > 40).sum() > 200:
                tiradas += 1
            fr[..., 3][~full] = 0
        # topo bem acima do normal = pedaço do fundo grudado na cabeça: corta acima do topo normal
        if n < len(tops) and tops[n] < ref - 50:
            fr[: max(0, ref - 25), :, 3] = 0
            tiradas += 1
        enc.stdin.write(fr.tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    os.replace(tmp, f)
    print(f, n, "quadros,", tiradas, "com pedaço solto removido")
