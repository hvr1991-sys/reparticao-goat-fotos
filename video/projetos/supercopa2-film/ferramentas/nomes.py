"""Grava CRISTIANO RONALDO (15,37 s) e IVAN TONEY (29,77 s) atrás dos jogadores no vídeo base.
Uso: python3 nomes.py <base-v1.mp4> <pasta mattes CR7> <pasta mattes Toney> <fonte.ttf> <saida.mp4> [--teste]
Mattes: recorte.py (RobustVideoMatting), um .npy por quadro."""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B, MC, MT, FT, OUT = sys.argv[1:6]; TESTE = '--teste' in sys.argv; W, H = 1080, 1920; AM = np.array([255, 211, 24], 'f4')
def palavra(t, larg):
    f = ImageFont.truetype(FT, 400); l = f.getbbox(t); f = ImageFont.truetype(FT, int(400 * larg / (l[2] - l[0]))); l = f.getbbox(t)
    m = Image.new('L', (l[2] - l[0] + 8, l[3] - l[1] + 8)); ImageDraw.Draw(m).text((4 - l[0], 4 - l[1]), t, 255, font=f); return m
def tela(m, cx, cy, s):
    m = m.resize((round(m.width * s), round(m.height * s)), Image.LANCZOS); c = Image.new('L', (W, H)); c.paste(m, (round(cx - m.width / 2), round(cy - m.height / 2))); return c
expo = lambda x: 1 if x >= 1 else 0 if x <= 0 else 1 - 2 ** (-10 * x)
cr, ro, iv, to = palavra('CRISTIANO', 990), palavra('RONALDO', 990), palavra('IVAN', 700), palavra('TONEY', 990)
Y = np.arange(H, dtype='f4')[:, None]
def matte(p, i): a = np.load(f'{p}/{i:03d}.npy').astype('f4') / 255; return np.clip((a - .25) / .55, 0, 1)
def compor(q, a, letras, esc):
    q = q.astype('f4'); L = np.zeros((H, W), 'f4')
    for l in letras: L = np.maximum(L, np.asarray(l, 'f4') / 255)
    s = np.asarray(Image.fromarray((L * 255).astype('u1')).resize((270, 480)).filter(ImageFilter.GaussianBlur(7)).resize((W, H)), 'f4') / 255
    f = q * (1 - esc)[..., None] * (1 - .55 * s)[..., None]; f = f * (1 - L[..., None]) + AM * L[..., None]
    return np.clip(q * a[..., None] + f * (1 - a[..., None]), 0, 255).astype('u1')
def cristiano(q, i):
    a = matte(MC, i); m = a[600:900].sum(0); c = np.average(np.arange(W), weights=a[640:800].sum(0) + 1e-3)
    fora = (np.abs(np.arange(W) - c) > 150)[None] & (Y < 800); a = np.where(fora, 0, a)
    e = .5 * min(1, (i + 1) / 3) * np.clip((980 - Y) / 260, 0, 1) * np.ones((1, W), 'f4')
    d = 1 + .02 * i / 28; k = expo(i / 7); j = expo((i - 3) / 7); l = [tela(cr, 540, 400, d * (1.2 - .2 * k))]
    if i >= 3: l.append(tela(ro, 540, 645, d * (1.2 - .2 * j)))
    return compor(q, a, l, e)
def toney(q, i):
    if i > 57: return q
    a = matte(MT, i); s = expo((i) / 9); u = expo((i - 5) / 9); z = max(0, (i - 50) / 7) ** 2.2
    d = i * .5; l = [tela(iv, 540 - 1000 * (1 - s) - 1100 * z - d + 12, 1115, 1), tela(to, 540 + 1100 * (1 - u) + 1100 * z + d - 12, 1435, 1)]
    return compor(q, a, l, .28 * min(1, (i + 1) / 5) * (1 - min(1, z)) * np.clip((Y - 500) / 500, 0, 1) * np.ones((1, W), 'f4'))
C0, T0 = 461, 893
def ler(ss=None, n=None):
    c = ['ffmpeg', '-v', 'error', *(['-ss', str(ss)] if ss else []), '-i', B, *(['-frames:v', str(n)] if n else []), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    p = subprocess.Popen(c, stdout=subprocess.PIPE)
    while len(x := p.stdout.read(W * H * 3)) == W * H * 3: yield np.frombuffer(x, 'u1').reshape(H, W, 3)
if TESTE:
    ims = [cristiano(q, i) for i, q in enumerate(ler((C0 - .5) / 30, 29)) if i in (0, 2, 5, 9, 15, 21, 27)] + [toney(q, i) for i, q in enumerate(ler((T0 - .5) / 30, 60)) if i in (1, 5, 9, 18, 24, 30, 40, 48, 53, 57)]
    g = Image.new('RGB', (9 * 270, 2 * 480)); [g.paste(Image.fromarray(x).resize((270, 480)), (k % 9 * 270, k // 9 * 480)) for k, x in enumerate(ims[:18])]; g.save(OUT)
else:
    def trecho(t0, n, f, o):
        e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'ffv1', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
        for i, q in enumerate(ler((t0 - .5) / 30, n)): e.stdin.write(f(q, i).tobytes())
        e.stdin.close(); e.wait()
    trecho(C0, 29, cristiano, OUT + '.a.mkv'); trecho(T0, 58, toney, OUT + '.b.mkv')
    cola = f"[0:v]split=3[x][y][z];[x]trim=end_frame={C0},setpts=PTS-STARTPTS[p];[y]trim=start_frame={C0 + 29}:end_frame={T0},setpts=PTS-STARTPTS[q];[z]trim=start_frame={T0 + 58},setpts=PTS-STARTPTS[r];[p][1:v][q][2:v][r]concat=n=5,setpts=N/30/TB"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', B, '-i', OUT + '.a.mkv', '-i', OUT + '.b.mkv', '-filter_complex', cola, '-c:v', 'libx264', '-preset', 'fast', '-crf', '14', '-r', '30', '-g', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], check=True)
