"""Campanha NATAL (16:9, 29,97 fps). Três camadas alinhadas pixel a pixel:
letra amarela cheia no fundo > apresentador recortado > a mesma letra só em contorno por cima dele.
Uso: python3 compor.py bruto.mp4 matte.npy master.mp4            (vídeo inteiro, 4 processos)
     python3 compor.py bruto.mp4 matte.npy --quadros 0.5,4.3 dir (confere quadros)"""
import sys, os, subprocess, cv2, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
W, H, FPS, N = 1920, 1080, 30000 / 1001, 457
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.join(AQUI, "assets/Anton-Regular.ttf")
AMARELO = np.array([5, 195, 252], np.float32)  # BGR de #FCC305
SKEW, TRACO = 0.17, 4.0  # inclinação do itálico; espessura do contorno (px)
cv2.setNumThreads(1)

# ---- letras -------------------------------------------------------------
def sprite(txt, larg, alt):
    """máscaras (cheia, contorno) já inclinadas, cabendo exatas em larg x alt (alt = altura da maiúscula)"""
    f = ImageFont.truetype(FONTE, 1000)
    xb = f.getbbox(txt); base = f.getbbox("H")
    im = Image.new("L", (xb[2] - xb[0] + 40, xb[3] - xb[1] + 40))
    ImageDraw.Draw(im).text((20 - xb[0], 20 - xb[1]), txt, font=f, fill=255)
    g = np.array(im); S = 2
    k = alt * S / (base[3] - base[1])
    topo = (base[1] - xb[1]) * k  # acento/overshoot acima da maiúscula
    h2 = int(g.shape[0] * k + 8)
    lw = larg * S - SKEW * alt * S
    kx = lw / (xb[2] - xb[0])
    A = np.array([[kx, -SKEW * k, SKEW * (topo + alt * S + 20 * k) - 20 * kx + 8], [0, k, 4]], np.float32)
    w2 = int(larg * S + 40 + SKEW * h2)
    m = cv2.warpAffine(g, A, (w2, h2), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR)
    d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5)
    o = np.where((d > 0) & (d <= TRACO * S), 255, 0).astype(np.uint8)
    red = lambda a: cv2.resize(a, (w2 // S, h2 // S), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return red(m), red(o), topo / S + 20 * k / S + 2, kx / k

E3 = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 4  # saída suave (ease-out)
I3 = lambda p: min(max(p, 0), 1) ** 3
# (texto, x, y da maiúscula, largura, altura, entra, dur, (dx,dy) de entrada, sai, dur, (dx,dy) de saída, escala inicial)
L, R, U, D = (-2000, 0), (2000, 0), (0, -1200), (0, 1200)
f3 = 3 / FPS
CENA = []
def p(*a, esc=1.0, emp=False): CENA.append(dict(zip("t x y w h a da va b db vb".split(), a), esc=esc, emp=emp))
# JINGLE BELL x3: uma linha por frase cantada, JINGLE e BELL na sílaba de cada um
for i, (j, b) in enumerate(((.20, .67), (1.08, 1.53), (2.13, 2.82))):
    y = 30 + i * 348; s = L if i % 2 == 0 else R; o = R if i % 2 == 0 else L
    p("JINGLE", 40, y, 1085, 324, j, .24, s, 3.17 + i * .03, .16, o)
    p("BELL", 1130, y, 750, 324, b, .24, o if i % 2 == 0 else s, 3.17 + i * .03, .16, o)
p("CHEGOU O", 90, 50, 1740, 400, 3.32, .16, (0, 0), 5.70, .18, L, esc=1.35)
p("NATAL", 90, 474, 1740, 560, 4.02, .16, (0, 0), 5.76, .18, R, esc=1.35)
for i in range(3):
    p("FELIZ NATAL", 40, 30 + i * 348, 1840, 324, 5.92 + i * f3, .30, L if i % 2 == 0 else R, 7.30 + i * f3 / 2, .16, R if i % 2 == 0 else L)
p("PAZ", 90, 60, 1740, 960, 7.55, .24, L, 8.10, .26, L, emp=True)  # empurrada pela SAÚDE: mesmo movimento, sem sobrepor
p("SAÚDE", 40, 230, 1840, 800, 8.10, .26, R, 9.02, .20, L)
p("ANO", 40, 36, 1150, 506, 10.46, .42, D, 11.32, .26, U)
p("NOVO", 480, 566, 1400, 478, 10.80, .42, D, 11.36, .26, U)
p("BRILHAR", 40, 470, 1840, 570, 13.32, .26, (0, 0), 14.44, .12, (0, 0), esc=1.18)
BRILHO = (13.42, 14.12)
for c in CENA: c["m"], c["o"], c["oy"], c["est"] = sprite(c["t"], c["w"], c["h"])

def estado(c, t):
    """(dx, dy, escala, opacidade) no instante t"""
    if t < c["a"] or t >= c["b"] + c["db"]: return None
    e = E3((t - c["a"]) / c["da"]); s = (E3 if c["emp"] else I3)((t - c["b"]) / c["db"])
    dx, dy = ((1 - e) * v + s * w for v, w in zip(c["va"], c["vb"]))
    op = 1.0
    if c["esc"] != 1: op = min(1, (t - c["a"]) / .05)
    if c["vb"] == (0, 0): op *= 1 - s
    return dx, dy, c["esc"] + (1 - c["esc"]) * e, op

def camera(t):
    """batida de câmera de 105% no NATAL, voltando antes do FELIZ NATAL"""
    z = .05 * E3((t - 4.04) / .20) if t < 5.55 else .05 * (1 - (lambda q: q * q * (3 - 2 * q))(min(1, (t - 5.55) / .4)))
    return 1 + max(z, 0)

def letras(t):
    """soma as linhas com desfoque de movimento (obturador de 180 graus)"""
    M = np.zeros((H, W), np.float32); O = np.zeros((H, W), np.float32)
    for c in CENA:
        e0, e1 = estado(c, t), estado(c, t + .5 / FPS)
        if e0 is None: continue
        mov = 0 if e1 is None else abs(e1[0] - e0[0]) + abs(e1[1] - e0[1]) + abs(e1[2] - e0[2]) * 900
        n = int(min(max(mov / 3, 1), 64))
        for k in range(n):
            e = estado(c, t + .5 / FPS * k / n) or e0
            dx, dy, z, op = e
            cx, cy = c["x"] + c["w"] / 2, c["y"] + c["h"] / 2
            A = np.array([[z, 0, (c["x"] - 4 + dx - cx) * z + cx], [0, z, (c["y"] - c["oy"] + dy - cy) * z + cy]], np.float32)
            for dst, sp in ((M, c["m"]), (O, c["o"])):
                dst += cv2.warpAffine(sp, A, (W, H), flags=cv2.INTER_LINEAR) * (op / n)
    return np.minimum(M, 1), np.minimum(O, 1)

def cor(t):
    """amarelo chapado; no BRILHAR passa um feixe branco-dourado inclinado"""
    C = np.empty((H, W, 3), np.float32); C[:] = AMARELO
    a, b = BRILHO
    if a <= t <= b:
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        q = (t - a) / (b - a); pos = -350 + (W + 700) * (q * q * (3 - 2 * q))
        d = X + .35 * (Y - 755) - pos
        C += (np.array([120, 226, 255], np.float32) - C) * (.75 * np.exp(-(d / 260) ** 2))[..., None]
        C += (np.array([255, 255, 255], np.float32) - C) * (.95 * np.exp(-(d / 70) ** 2))[..., None]
    return C

def frente(I, a):
    """cor real da borda do cabelo (tira o fundo antigo que vaza na franja): blur fusion"""
    a3 = a[..., None]
    def bf(F, B, r):
        bl = lambda x: cv2.blur(x, (r, r))
        ba = bl(a)[..., None]
        Fb = bl(F * a3) / (ba + 1e-5); Bb = bl(B * (1 - a3)) / (1 - ba + 1e-5)
        return np.clip(Fb + a3 * (I - a3 * Fb - (1 - a3) * Bb), 0, 255), Bb
    F, B = bf(I, I, 91)
    return bf(F, B, 7)[0]

def rosto(a):
    """centro do rosto (x, y) a partir do recorte da cabeça"""
    lin = np.where((a[:, 600:1400] > .6).sum(1) > 40)[0]
    top = int(lin[0]); faixa = a[top + 60:top + 260]
    return float((faixa.sum(0) * np.arange(W)).sum() / faixa.sum()), top + 200.0

def solido(a):
    """do pescoço para baixo o miolo do corpo é 100% opaco (o recorte falhava nas tatuagens e o amarelo vazava);
    o cabelo fica como veio, fio a fio"""
    k = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m = cv2.erode(cv2.morphologyEx((a > .5).astype(np.uint8), cv2.MORPH_CLOSE, k(3)), k(5)).astype(np.float32)
    c = np.maximum(np.clip((a - .1) / .72, 0, 1), cv2.blur(m, (7, 7)))
    r = np.clip((np.arange(H, dtype=np.float32) - 480) / 60, 0, 1)[:, None]
    return a * (1 - r) + c * r

def quadro(I, a, t, fc):
    I = I.astype(np.float32); a = a.astype(np.float32) / 255
    a = solido(np.clip((a - .03) / .94, 0, 1))
    cz = I @ np.array([.114, .587, .299], np.float32)
    fundo = (I * .62 + cz[..., None] * .38) * .72   # fundo mais escuro e menos saturado
    M, O = letras(t); a3 = a[..., None]
    if M.max() > 0:
        C = cor(t); M3 = M[..., None]
        tras = fundo * (1 - M3) + C * M3
        F = frente(I, a)
        base = I * a3 + fundo * (1 - a3)          # onde não há letra, imagem original
        img = base * (1 - M3) + (F * a3 + tras * (1 - a3)) * M3
        X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
        r = np.sqrt(((X - fc[0]) / 125) ** 2 + ((Y - fc[1]) / 175) ** 2)
        livre = np.clip((r - .85) / .35, 0, 1)     # olhos, boca e expressão sempre limpos
        o = (O * a * livre)[..., None]
        img = img * (1 - o) + C * o
    else:
        img = I * a3 + fundo * (1 - a3)
    z = camera(t)
    if z > 1.0001:
        A = np.array([[z, 0, (1 - z) * 960], [0, z, (1 - z) * 420]], np.float32)
        img = cv2.warpAffine(img, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(img + .5, 0, 255).astype(np.uint8)

def faces(mt):
    P = np.array([rosto(mt[i].astype(np.float32) / 255) for i in range(N)])
    k = np.hanning(13); k /= k.sum()
    return np.stack([np.convolve(np.pad(P[:, j], 6, "edge"), k, "valid") for j in (0, 1)], 1)

LER = "scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int,format=bgr24"
def ler(src, i, n):
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"trim=start_frame={i}:end_frame={i+n},setpts=PTS-STARTPTS,{LER}",
                           "-fps_mode", "passthrough", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    for _ in range(n): yield np.frombuffer(pr.stdout.read(W * H * 3), np.uint8).reshape(H, W, 3)
    pr.stdout.close(); pr.wait()

def parte(arg):
    src, mat, i, n, fc, saida = arg
    mt = np.load(mat, mmap_mode="r")
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-threads", "1", saida], stdin=subprocess.PIPE)
    for k, I in enumerate(ler(src, i, n)): e.stdin.write(quadro(I, mt[i + k], (i + k) / FPS, fc[i + k]).tobytes())
    e.stdin.close(); assert e.wait() == 0
    return saida

if __name__ == "__main__":
    src, mat, dst = sys.argv[1:4]
    mt = np.load(mat, mmap_mode="r"); fc = faces(mt)
    if dst == "--quadros":
        os.makedirs(sys.argv[5], exist_ok=True)
        print({c["t"]: round(c["est"], 2) for c in CENA})
        for t in map(float, sys.argv[4].split(",")):
            i = round(t * FPS); I = next(ler(src, i, 1))
            cv2.imwrite(f"{sys.argv[5]}/q-{t:05.2f}.png", quadro(I, mt[i], i / FPS, fc[i]))
        sys.exit()
    T = 12; ini = [N * k // T for k in range(T + 1)]
    with Pool(4) as P:
        ps = P.map(parte, [(src, mat, ini[k], ini[k + 1] - ini[k], fc, f"{dst}.p{k:02d}.mkv") for k in range(T)], 1)
    open(dst + ".txt", "w").writelines(f"file '{os.path.abspath(x)}'\n" for x in ps)
    # duração curta: qualidade alta cabe no limite de 45 MB; áudio copiado sem tocar
    V = min(int(43 * 8 * 1024 * 1024 / (N / FPS) / 1000 - 330), 20000)
    base = ["ffmpeg", "-v", "error", "-y", "-r", "30000/1001", "-f", "concat", "-safe", "0", "-i", dst + ".txt", "-i", src, "-map", "0:v", "-c:v", "libx264",
            "-preset", "slow", "-b:v", f"{V}k", "-maxrate", "26M", "-bufsize", "30M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-passlogfile", dst + ".log"]
    subprocess.run(base + ["-pass", "1", "-f", "null", "-"], check=True)
    subprocess.run(base + ["-map", "1:a", "-c:a", "copy", "-pass", "2", "-movflags", "+faststart", dst], check=True)
    for x in ps + [dst + ".txt"]: os.remove(x)
