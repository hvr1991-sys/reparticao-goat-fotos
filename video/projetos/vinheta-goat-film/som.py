"""Som da vinheta: batida própria (sintetizada aqui, 128,6 BPM = 14 quadros) + efeitos do banco video/sfx. Uso: som.py saida.wav"""
import glob, os, subprocess, sys, wave
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 240 / 30; N = int(DUR * SR)
t = lambda f: f / 30
bat, fx = np.zeros((N, 2)), np.zeros((N, 2)); r = np.random.RandomState(7)
def poe(b, x, seg, v=1., pan=0.):
    i = int(round(seg * SR)); x = x if x.ndim == 2 else np.column_stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))])
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; b[i:i + len(x)] += x * v
def eixo(d): return np.arange(int(d * SR)) / SR
def bumbo():
    e = eixo(.32); return np.sin(2 * np.pi * (48 * e + 95 / 28 * (1 - np.exp(-28 * e)))) * np.exp(-9 * e) * np.minimum(1, (.32 - e) / .03)
def chimbal(d=.05):
    e = eixo(d); x = np.diff(r.randn(len(e) + 2), 2); return x / 4 * np.exp(-e * 70) * np.minimum(1, (d - e) / .008)
def palma():
    e = eixo(.2); x = np.diff(r.randn(len(e) + 1)); return x / 3 * (np.exp(-22 * e) + .8 * (np.exp(-300 * e) + np.exp(-300 * np.abs(e - .012)))) * np.minimum(1, (.2 - e) / .02)
def baixo(fq, d):
    e = eixo(d); x = np.sin(2 * np.pi * fq * e) + .45 * np.sin(4 * np.pi * fq * e) + .2 * np.sin(6 * np.pi * fq * e)
    return np.tanh(1.6 * x) * np.minimum(1, e / .006) * np.minimum(1, (d - e) / .04)
P = 14 / 30
# batida: grade de 14 quadros; para no mergulho (84) e volta no chicote (98); no fim a grade anda com o logo (161 + 14k)
for k, f in enumerate([*range(0, 84, 14), 98, 112, 126, 161, 175, 189, 203]):
    poe(bat, bumbo(), t(f), .85)
    for j, v in ((.25, .10), (.5, .22), (.75, .12)): poe(bat, chimbal(), t(f) + j * P, v, .25 if j != .5 else -.15)
    if f in (28, 56, 98, 126, 175, 203): poe(bat, palma(), t(f), .36)
    poe(bat, baixo([55, 55, 65.4, 55, 49, 49, 55, 65.4, 49, 55, 65.4, 49, 55][k], P * .42), t(f) + P * .5, .18)
def sfx(nome, d, sai=.12, tom=1.):
    c = [p for p in glob.glob(A + '/../../sfx/**/*.mp3', recursive=True) if os.path.basename(p) == nome + '_byEditorPro.mp3']
    assert c, nome
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', c[0], '-ac', '2', '-ar', str(int(SR / tom)), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).reshape(-1, 2) / 32768.
    m = np.abs(x).max(1); w = SR // 200; e = m[:len(m) // w * w].reshape(-1, w).max(1); pk = e[:SR * 3 // w].max()
    ini = max(0, int(np.argmax(e > pk * .45)) * w - int(.004 * SR))          # começa no ataque
    x = x[ini:ini + int(d * SR)].copy(); x /= np.abs(x).max()
    q = min(int(sai * SR), len(x)); x[-q:] *= np.cos(np.linspace(0, np.pi / 2, q))[:, None] ** 2; a = int(.003 * SR); x[:a] *= np.linspace(0, 1, a)[:, None]
    return x
def sopro(d):                                                               # subida de ar até a batida
    e = eixo(d); x = r.randn(len(e)); y = np.zeros(len(e)); c = 0.
    k = .03 + .35 * (e / d) ** 2
    for i in range(len(e)): c += k[i] * (x[i] - c); y[i] = c
    return y * (e / d) ** 1.6 * np.minimum(1, (d - e) / .015)
cl = [sfx('Shutter Câmera6', .11, .05), sfx('Futurista Click7', .12, .06), sfx('Shutter Câmera12', .12, .05), sfx('Futurista Click4', .14, .07)]
wh = [sfx('Whoosh Fino%s' % n, .55, .35) for n in ('3', '5', '7', '')]
poe(fx, sfx('Impacto Hit4', 1.0, .7), t(0), .7); poe(fx, wh[0], t(3), .3, -.3)                            # abertura no chifre
for i, f in enumerate((28, 30, 33, 36, 39)): poe(fx, cl[i % 2 * 2], t(f), .38 + .03 * i, (-.4, .4)[i % 2])       # rajada
poe(fx, sopro(.3), t(42) - .3, .7); poe(fx, sfx('Impacto Grave', 1.5, 1.0), t(42), .8); poe(fx, sfx('Impacto Hit', .9, .6), t(42), .5)   # logo crava
for i, f in enumerate((47, 50, 53)): poe(fx, cl[1], t(f), .14, (-.6, .6)[i % 2])
poe(fx, wh[1], t(57), .28, -.4); poe(fx, wh[2], t(64), .3, .4)                                            # volta da câmera
poe(fx, sopro(.45), t(84) - .45, .85); poe(fx, sfx('Impacto Grave', 1.0, .7, .8), t(84), .6)               # mergulho no preto
poe(fx, wh[3], t(87), .3, -.6); poe(fx, wh[0], t(92), .35, .6); poe(fx, sfx('Impacto Hit4', .8, .5), t(98), .6)   # rasante e chicote
poe(fx, sopro(.3), t(111) - .3, .7); poe(fx, sfx('Impacto Hit', .8, .5), t(112), .5)                       # escudo engole a tela
for i, f in enumerate((112, 115, 118, 122)): poe(fx, cl[i % 2 * 2], t(f), .42, (-.4, .4)[i % 2])
poe(fx, wh[1], t(126), .34); poe(fx, sopro(.5), t(140) - .5, .85)
poe(fx, sfx('Cinematic Impacto5', 2.4, 1.6), t(140), .95); poe(fx, bumbo(), t(140), .9)                    # escudo crava
poe(fx, wh[2], t(152), .3); poe(fx, sopro(.25), t(161) - .25, .7); poe(fx, sfx('Impacto Grave', 2.4, 1.9), t(161), .85); poe(fx, sfx('Cinematic Impacto3', 2.62, 1.3), t(161), .5); poe(fx, palma(), t(161), .35)   # logo crava
for i, f in enumerate((175, 189, 203)): poe(fx, wh[(i + 3) % 4], t(f), .22, (-.4, .4)[i % 2])
poe(fx, sfx('Cinematic Impacto5', 1.22, .9), t(203), .35)
m = np.tanh((bat * .75 + fx) * .9); q = int(.5 * SR); m[-q:] *= np.linspace(1, 0, q)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / np.abs(m).max() * .89 * 32767).astype('<i2').tobytes()); w.close()
