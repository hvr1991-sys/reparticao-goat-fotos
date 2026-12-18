"""Escreve texto rastreado (carta, bilhete, placa 1000) sobre o vídeo e sobe para 1080x1920.
uso: compor.py take quads.json modo saida.mp4"""
import sys, json, subprocess, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
take, qf, modo, out = sys.argv[1:5]
FT = 'assets/fonts/'
Q = {int(k): np.array(v, np.float32) * 1.5 for k, v in json.load(open(qf)).items()}

def canvas_texto(W, H, linhas, fonte, tam, cor, inclina=0, entre=1.0, marg=(0.1, 0.12)):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(fonte, tam)
    y = int(H * marg[1]); rng = np.random.default_rng(7)
    for ln in linhas:
        x = int(W * marg[0] + rng.uniform(-0.01, 0.02) * W)
        d.text((x, y), ln, font=f, fill=255); y += int(tam * entre)
    a = np.array(im, np.float32) / 255
    return a

if modo == 'carta':      # take 03: painel de cima do papel dobrado
    W, H = 1330, 850
    A = canvas_texto(W, H, ['Nove envelopes.', 'Nove golos.', 'Abre um de cada vez.', 'O último só depois', 'do milésimo.'],
                     FT + 'HomemadeApple.ttf', 84, 0, entre=1.42, marg=(0.08, 0.06))
    tinta = np.array([38, 30, 28], np.float32)  # BGR, preto-azulado de caneta
    forca, f_in = 0.86, (110, 116)
elif modo == 'bilhete':  # take 06: folha na mesa
    W, H = 1500, 1000
    A = canvas_texto(W, H, ['Depois do próximo', 'golo, às 7.', 'Vais perceber porquê.'],
                     FT + 'HomemadeApple.ttf', 100, 0, entre=1.55, marg=(0.11, 0.18))
    tinta = np.array([40, 30, 26], np.float32)
    forca, f_in = 0.9, None
else:                    # abertura: "1000" gravado na placa
    W, H = 1200, 260
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(FT + 'Cinzel.ttf', 190)
    f.set_variation_by_axes([700])
    bb = d.textbbox((0, 0), '1000', font=f); d.text(((W - bb[2] - bb[0]) / 2, (H - bb[3] - bb[1]) / 2 - 4), '1000', font=f, fill=255)
    A = np.array(im, np.float32) / 255
    tinta = None; forca, f_in = 1.0, None
src = np.float32([[0, 0], [W, 0], [W, H], [0, H]])

cap = cv2.VideoCapture(f'bruto/{take}.mp4')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '24',
                      '-i', '-', '-c:v', 'libx264', '-crf', '10', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    fr = cv2.resize(fr, (1080, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    if i in Q:
        M = cv2.getPerspectiveTransform(src, Q[i])
        a = cv2.warpPerspective(A, M, (1080, 1920), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR)
        esc = np.sqrt(abs(np.linalg.det(M[:2, :2])))  # quanto o texto foi reduzido
        a = cv2.GaussianBlur(a, (0, 0), 0.6 + 0.4 / max(esc, 0.2) * 0.3)
        k = forca
        if f_in: k *= np.clip((i - f_in[0]) / (f_in[1] - f_in[0]), 0, 1)
        if tinta is not None:   # tinta: escurece o papel mantendo textura (multiplicação)
            fr = fr * (1 - a[..., None] * k) + (fr * tinta / 255.0 * 1.6) * a[..., None] * k
        else:                   # gravação: sulco escuro + brilho deslocado embaixo
            sh = np.float32([[1, 0, 0], [0, 1, max(1.0, esc * 3)]])
            luz = cv2.warpAffine(a, sh, (1080, 1920)) * (1 - a)
            fr = fr * (1 - 0.62 * a[..., None]) + fr * 0.25 * a[..., None]
            fr = fr + luz[..., None] * 55
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes()); i += 1
p.stdin.close(); p.wait(); print('ok', out, i)
