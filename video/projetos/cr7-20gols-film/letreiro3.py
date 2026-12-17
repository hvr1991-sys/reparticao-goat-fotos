# Ajuste 3: o letreiro GOAT desce para o lugar da tarja de baixo do bruto e a cobre inteira (do início da
# entrada ao fim da saída dela). Bloco preto "GOL n" + barra amarela com o jogo, brilho passando pelas letras
# uma vez na entrada. Gera uma sequência única 1080x220 (y=1545 no vídeo) para o vídeo todo.
# Uso: python3 letreiro3.py <bruto.mp4> <pasta_quadros> [tarjas.json]
#   tarjas.json = [[ini, fim], ...] aparições da tarja original (medidas com medir_tarja() se não vier).
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(AQUI, '../../tools/fontes/')
AM = (255, 211, 24, 255); PR = (11, 11, 11, 255); BR = (255, 255, 255, 255)
W, H, Y0 = 1080, 220, 1545          # faixa coberta no vídeo: y 1545..1765
FPS = 24000 / 1001
X0, X1 = 0, 1060                    # tarja original + escudo: x 70..1040 (na entrada vai até x=0), y 1570..1745
BY, BH = 14, 192
NW = 184                            # bloco do número
ANTES, DEPOIS = 1.0, 0.75           # folga: o escudo da tarja original aparece ~0,6 s antes e encolhe depois
ABRE, FECHA = 0.32, 0.32


def ease(x):
    x = max(0, min(1, x)); return 1 - (1 - x) ** 3


def medir_tarja(bruto):
    """trechos em que o escudo da tarja original está na tela (comparação com molde de 5 quadros)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', bruto, '-vf', 'crop=1080:200:0:1560,scale=270:50',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 50, 270, 3).astype(np.float32)
    R = slice(210, 265)
    st = np.stack([a[int(t * FPS)][:, R] for t in (3, 56, 98, 135, 200)])
    M = (st.max(0) - st.min(0)).max(-1) < 25; T = st.mean(0)
    on = [np.abs(f[:, R] - T)[M].mean() < 22 for f in a]
    segs, s = [], None
    for i, v in enumerate(on + [False]):
        if v and s is None: s = i
        if not v and s is not None:
            if (i - s) / FPS > 1.5: segs.append([s / FPS, i / FPS])
            s = None
    return segs


def fonte(nome, tam):
    return ImageFont.truetype(F + nome, tam)


def desenha(num, texto, t, dur):
    """quadro do letreiro no tempo t (0..dur)."""
    fb = fonte('BarlowCondensed-Bold.ttf', 104)
    if texto:
        while fb.getbbox(texto)[2] > (X1 - X0 - NW) - 70:
            fb = fonte('BarlowCondensed-Bold.ttf', fb.size - 4)
    tot = (X1 - X0) if texto else NW
    nx, bx = X0, X0 + NW
    fundo = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fundo)
    letras = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(letras)
    fd.rectangle([nx, BY, nx + NW, BY + BH], fill=PR)
    fd.rectangle([nx, BY + BH - 10, nx + NW, BY + BH], fill=AM)
    if texto:
        fd.rectangle([bx, BY, X1, BY + BH], fill=AM)
        fd.rectangle([bx, BY, bx + 6, BY + BH], fill=PR)
    desl = 40 * (1 - ease((t - 0.1) / 0.4))
    ld.text((nx + NW / 2, BY + 38), 'GOL', font=fonte('BarlowCondensed-SemiBold.ttf', 40), fill=BR, anchor='mm')
    ld.text((nx + NW / 2 - desl * 0.3, BY + 116), str(num), font=fonte('BarlowCondensed-Bold.ttf', 124), fill=AM, anchor='mm')
    if texto:
        ld.text(((bx + X1) / 2 - desl, BY + BH / 2), texto, font=fb, fill=PR, anchor='mm')
    if t < dur - FECHA - 0.08:
        x0, x1 = nx, nx + tot * ease(t / ABRE)
    else:
        x0, x1 = nx + tot * ease((t - (dur - FECHA - 0.08)) / FECHA), nx + tot
    if x1 - x0 <= 1:
        return None
    im = Image.alpha_composite(fundo, letras)
    p = (t - 0.45) / 0.6                       # brilho: uma passada só, logo depois da entrada
    if 0 < p < 1:
        cx = nx - 120 + (tot + 240) * p
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = (xx - cx) + (yy - (BY + BH / 2)) * 0.35
        b = np.clip(np.exp(-0.5 * (d / 28) ** 2) + 0.35 * np.exp(-0.5 * (d / 74) ** 2), 0, 1)
        a = np.asarray(im).astype(np.float32)
        la = np.asarray(letras)[:, :, 3].astype(np.float32) / 255
        fa = np.asarray(fundo)[:, :, 3].astype(np.float32) / 255
        k = (b * (0.9 * la + 0.25 * fa * (1 - la)))[:, :, None]
        a[:, :, :3] = a[:, :, :3] * (1 - k) + 255 * k
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([x0, BY, x1, BY + BH], fill=255)
    return Image.composite(im, Image.new('RGBA', (W, H), (0, 0, 0, 0)), m)


def plano(gols, tarjas, total):
    """[(ini, fim, num, texto)]: gol com jogo cobre a tarja original inteira; gol sem jogo fica 3,6 s."""
    itens = []
    for n, g in enumerate(gols, 1):
        tg, jogo = g[0], g[1]
        ini = tg + 0.15
        if jogo:
            tj = [s for s in tarjas if s[0] - 3 < tg + 0.15 < s[1]] or [s for s in tarjas if 0 <= s[0] - tg < 3]
            if tj:
                ini = min(ini, tj[0][0] - ANTES); fim = tj[0][1] + DEPOIS
                if ini < 0.5: ini = 0.0           # 1º jogo: já entra no primeiro quadro
            else:
                fim = ini + 3.6
            ini = max(0.0, ini)
        else:
            fim = ini + 3.6
        if len(g) > 2: fim = min(fim, g[2])      # ajuste 4: nunca entra no replay
        itens.append([ini, min(fim, total), n, jogo])
    for a, b in zip(itens, itens[1:]):        # nunca dois ao mesmo tempo
        if a[1] > b[0] - 0.05: a[1] = b[0] - 0.05
    return itens


if __name__ == '__main__':
    bruto, pasta = sys.argv[1], sys.argv[2]
    tarjas = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else medir_tarja(bruto)
    total = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', bruto],
                                 capture_output=True, text=True).stdout)
    gols = json.load(open(os.path.join(AQUI, 'gols-v2.json')))
    itens = plano(gols, tarjas, total)
    json.dump({'tarjas': tarjas, 'letreiros': itens}, open(os.path.join(AQUI, 'plano-v3.json'), 'w'), ensure_ascii=False, indent=1)
    os.makedirs(pasta, exist_ok=True)
    vazio = os.path.join(pasta, 'vazio.png'); Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(vazio)
    n = int(round(total * FPS))
    with open(os.path.join(pasta, 'lista.txt'), 'w') as lst:
        for i in range(n):
            t = i / FPS
            it = next((x for x in itens if x[0] <= t < x[1]), None)
            im = desenha(it[2], it[3], t - it[0], it[1] - it[0]) if it else None
            if im is None:
                lst.write(f"file '{vazio}'\nduration {1/FPS:.6f}\n"); continue
            p = os.path.join(pasta, f'{i:05d}.png'); im.save(p)
            lst.write(f"file '{p}'\nduration {1/FPS:.6f}\n")
    for x in itens: print(f'{x[0]:7.2f}-{x[1]:7.2f}  GOL {x[2]:2d}  {x[3]}')
