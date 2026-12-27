#!/usr/bin/env python3
"""Versão 3 (ajuste 2): só a arte final muda. Rostos saindo do preto, letra fina e pouca coisa na tela.
premium.py <pasta> quadro 0,20,120 saida.jpg | capa capa.jpg | emenda <v2.mp4> saida.mp4
A emenda copia o vídeo aprovado sem recomprimir até o quadro CHAVE e refaz só o resto; o som é o mesmo do v2, intacto."""
import sys, functools, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor
import epico as E
T = E.T
from epico import R, W, H, FPS, FIM0, NTOT, OURO, AZUL, yy, xx, eo, ss, fumaca, faiscas, raio, brilho, tela
MARFIM, OUR = (244, 238, 226), (222, 186, 104)
SER, SAN, SAM = (R.AQ + '/assets/fonts/' + f + '.ttf' for f in ('CormorantGaramond-Medium', 'Jost-Regular', 'Jost-Medium'))
def sv(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
@functools.lru_cache(None)
def linha(txt, arq, tam, esp, cor):
    """cada letra num pedaço próprio (x do centro relativo ao meio da linha), com a mesma linha de base"""
    f = ImageFont.truetype(arq, tam); larg = sum(f.getlength(c) for c in txt) + esp * (len(txt) - 1); x = -larg / 2; o = []; m = 40
    for c in txt:
        a = f.getlength(c)
        if c != ' ':
            im = Image.new('L', (int(a) + 2 * m, int(tam * 1.5) + 2 * m), 0); ImageDraw.Draw(im).text((m, m + tam * 1.1), c, font=f, fill=255, anchor='ls'); o.append((np.array(im, np.float32) / 255, x - m, -(m + tam * 1.1)))
        x += a + esp
    return o, cor, larg
def escreve(cam, L, y, i, k0, passo, dur=20, op=1., abre=.10, foco=9.):
    """as letras entram em foco do meio para fora, enquanto o espaço entre elas assenta"""
    ls, cor, larg = L; meio = (len(ls) - 1) / 2
    for j, (g, x, dy) in enumerate(ls):
        u = eo((i - k0 - abs(j - meio) * passo) / dur)
        if u <= 0: continue
        if u < .985: g = cv2.GaussianBlur(g, (0, 0), max(.05, foco * (1 - u)))
        xc = W / 2 + x + (x + g.shape[1] / 2) * abre * (1 - eo((i - k0) / 34)); M = np.float32([[1, 0, xc], [0, 1, y + dy]]); y0, y1 = int(y + dy) - 2, int(y + dy) + g.shape[0] + 3; M[1, 2] -= y0
        a = cv2.warpAffine(g, M, (W, y1 - y0), flags=cv2.INTER_LINEAR) * u * op; r = cam[y0:y1]; r[..., :3] = r[..., :3] * (1 - a[..., None]) + np.float32(cor) * a[..., None]; r[..., 3] = r[..., 3] * (1 - a) + a
def selo(cam, s, h, x, y, u, op=1.):
    if u <= 0: return
    s = cv2.resize(s, (round(s.shape[1] * h / s.shape[0]), h), interpolation=cv2.INTER_AREA); s = cv2.copyMakeBorder(s, 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255, 0)); a = s[..., 3].astype(np.float32) / 255
    if u < .985: a = cv2.GaussianBlur(a, (0, 0), 6 * (1 - u) + .05)
    a = a * u * op; hh, ww = a.shape; y0, x0 = int(y - hh / 2), int(x - ww / 2); r = cam[y0:y0 + hh, x0:x0 + ww]; r[..., :3] = r[..., :3] * (1 - a[..., None]) + np.float32(MARFIM) * a[..., None]; r[..., 3] = r[..., 3] * (1 - a) + a
def texto(i):
    c = np.zeros((H, W, 4), np.float32); n, h, g = R.marcas(); p = lambda k, d=20: eo((i - k) / d)
    selo(c, n, 84, 540 - 78, 768, p(6)); selo(c, h, 84, 540 + 78, 768, p(6)); f = p(10, 24); m = int(30 * f); c[768 - m:768 + m, 540:542] = (*OUR, 1)
    escreve(c, linha('CLÁSSICO', SER, 178, 10, MARFIM), 962, i, 8, 1.6)
    escreve(c, linha('AL NASSR  ×  AL HILAL', SAN, 38, 11, MARFIM), 1040, i, 17, .35, op=.92)
    f = p(24, 26); m = int(70 * f); c[1088:1090, 540 - m:540 + m] = (*OUR, 1)
    escreve(c, linha('SEXTA  01/01  ·  13H30', SAM, 50, 7, OUR), 1158, i, 26, .4); escreve(c, linha('HORÁRIO DE BRASÍLIA', SAN, 27, 8, MARFIM), 1208, i, 34, .3, op=.85)
    selo(c, g, 92, 540, 1300, p(42, 24)); return c
def final(i):
    n = FIM0 + i; t = i / FPS; c, w = E.rostos(); dx, dy, dr = R.mao(t, .45); tx, ty, tr = E.tremor(i, .8)
    def poe(s, x, y, e, r):
        M = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), r, e); M[0, 2] += x - s.shape[1] / 2; M[1, 2] += y - s.shape[0] / 2; return cv2.warpAffine(s, M, (W, H), flags=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC).astype(np.float32)
    z = 1 + .07 * eo(t / 5) + .14 * np.exp(-i / 3); a = poe(c[0], c[1] + dx + tx - 8 * t, c[2] - 12 + dy + ty, c[3] * .96 * z, dr + tr); b = poe(w[0], w[1] - dx - tx + 8 * t, w[2] + 88 - dy + ty, w[3] * .93 * z, -dr - tr)
    a = a * (1 - sv((yy - 430) / 110) * sv((np.abs(xx - 480) - 240) / 170))[..., None]              # ombros somem antes da borda da foto
    f1 = fumaca(n, 95) * OURO * np.array([1.1, .9, .45]) + np.array([14, 9, 2]); f1 = f1 * (1 - sv((yy - 200) / 500))[..., None]; f2 = fumaca(n + 200, 105) * AZUL * np.array([.35, .7, 1.2]) + np.array([2, 5, 15]); f2 = f2 * sv((yy - 1330) / 480)[..., None]
    A = f1 * (1 - a[..., 3:] / 255) + a[..., :3] * OURO * (.62 + .62 * raio('n', .25 + t * .09, 1)); C = f2 * (1 - b[..., 3:] / 255) + b[..., :3] * AZUL * (.56 + .62 * raio('h', .25 + t * .09, -1))
    ma = (1 - sv((yy - 470) / 235))[..., None]; mb = sv((yy - 1335) / 190)[..., None]                                    # cada rosto se apaga no preto, sem faixa nem friso
    q = A * ma + C * mb + np.array([5, 5, 7], np.float32); q = brilho(q, 'n', .55); q = tela(q, faiscas(n, (1, .72, .36), .5) * .55)
    tt = texto(i); M = cv2.getRotationMatrix2D((W / 2, 1000), 0, 1 + .022 * t / 5); tt = cv2.warpAffine(tt, M, (W, H), flags=cv2.INTER_CUBIC); al = np.clip(tt[..., 3:], 0, 1)
    bx = np.exp(-((xx + yy * .3 - (-200 + (t - 1.7) * 620)) / 150) ** 2)[..., None]; q = q * (1 - al) + np.clip(tt[..., :3] * (.93 + .16 * bx), 0, 255) * al; q = R.aberra(q, (6 - i) * 3) if i < 6 else q
    return q + 255 * (1 - i / 8) ** 1.5 if i < 8 else q
E.final = final
CHAVE = 674                                                                       # quadro-chave do v2 (22,467 s): daqui para trás é cópia exata
def grao(q, n):
    """mesma película do filme, sem poeira nem riscos: nada suja a letra"""
    q = q * R.VIN; l = np.clip(q.max(2, keepdims=True) / 255, 0, 1); ox, oy = (n * 37) % 79, (n * 53) % 79; q = q + R.GRAO[n % 4][oy:oy + H, ox:ox + W, None] * (7 - 3 * l); return np.clip(q * .985 + 3, 0, 255)
def novo(n): return np.clip(grao(final(n - FIM0), n) * min(1, (NTOT - n) / 8), 0, 255).astype(np.uint8)
def mini(i): return cv2.resize(novo(FIM0 + i), (540, 960), interpolation=cv2.INTER_AREA)
def capa(f):
    q = grao(final(119), 882); cv2.imwrite(f, np.clip(q, 0, 255).astype(np.uint8)[..., ::-1], [1, 92])
if __name__ == '__main__':
    m = sys.argv[2]
    if m == 'quadro':
        with ProcessPoolExecutor(4) as ex: r = list(ex.map(mini, [int(x) for x in sys.argv[3].split(',')]))
        cv2.imwrite(sys.argv[4], np.hstack(r)[..., ::-1], [1, 92])
    elif m == 'cheio': cv2.imwrite(sys.argv[4], novo(FIM0 + int(sys.argv[3]))[..., ::-1])
    elif m == 'emenda':
        v2, sai = sys.argv[3:5]; mei = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', v2, '-vf', f'trim=start_frame={CHAVE}:end_frame={FIM0},scale=in_color_matrix=bt709:out_range=pc,format=rgb24', '-fps_mode', 'passthrough', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3); assert len(mei) == FIM0 - CHAVE, len(mei)
        # crf 29 deixa o cabeçalho (PPS) igual ao do v2, senão o fim quebra em player que só lê o cabeçalho do começo (iPhone); zones devolve a qualidade
        C = '-r 30 -c:v libx264 -preset slow -crf 29 -x264-params zones=0,400,b=3 -maxrate 10900k -bufsize 14M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709'.split()
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '0', T + '/cauda-pura.mkv'], stdin=subprocess.PIPE)
        [p.stdin.write(f.tobytes()) for f in mei]
        with ProcessPoolExecutor(4) as ex: [p.stdin.write(f.tobytes()) for f in ex.map(novo, range(FIM0, NTOT))]
        p.stdin.close(); assert p.wait() == 0
        r = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
        r('-i', T + '/cauda-pura.mkv', *C, '-an', T + '/cauda.mp4')
        r('-i', v2, '-an', '-c', 'copy', '-frames:v', str(CHAVE), T + '/cabeca.mp4')
        open(T + '/emenda.txt', 'w').write("file 'cabeca.mp4'\nfile 'cauda.mp4'\n"); r('-f', 'concat', '-i', T + '/emenda.txt', '-i', v2, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', sai)
    elif m == 'capa': capa(sys.argv[3])
