"""Som da vinheta: trilha de batidas própria (sintetizada aqui, 128,6 BPM: 1 batida = 14 quadros, 1 semicolcheia = 3,5) + efeitos do banco video/sfx.
Toda pancada da trilha cai num movimento da imagem. Uso: som.py saida.wav [--so-trilha]"""
import glob, os, subprocess, sys, wave
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 252 / 30; N = int(DUR * SR)
t = lambda f: f / 30
bat, fx = np.zeros((N, 2)), np.zeros((N, 2)); r = np.random.RandomState(7)
def poe(b, x, seg, v=1., pan=0.):
    i = int(round(seg * SR)); x = x if x.ndim == 2 else np.column_stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))])
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; b[i:i + len(x)] += x * v
def eixo(d): return np.arange(int(d * SR)) / SR
P = 14 / 30; S16 = 3.5                                                     # batida em segundos; semicolcheia em quadros
def sai(x, d): n = min(len(x), int(d * SR)); x[-n:] *= np.linspace(1, 0, n) ** 2; return x
def filtra(x, a, b):                                                       # passa-faixa por FFT (a..b Hz, bordas suaves)
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); h = 1 / (1 + (f / b) ** 6) * (1 - 1 / (1 + (f / a) ** 6) if a else 1)
    return np.fft.irfft(X * (h if x.ndim == 1 else h[:, None]), len(x), axis=0)
def bumbao(d=.36):                                                         # bumbo de pista: estalo + corpo saturado
    e = eixo(d); x = np.sin(2 * np.pi * (47 * e + 150 / 34 * (1 - np.exp(-34 * e)))) * np.exp(-6.5 * e)
    x = np.tanh(2.2 * x) * .9; x[:240] += filtra(r.randn(240), 1500, 9000) * np.linspace(1, 0, 240) ** 2 * .5; return sai(x, .06)
def caixa(d=.24):                                                          # caixa + palma
    e = eixo(d); n = filtra(r.randn(len(e)), 900, 11000); x = n * (np.exp(-20 * e) + .5 * np.exp(-260 * np.abs(e - .011))) * .75 + np.sin(2 * np.pi * (185 * e + 1.2 * (1 - np.exp(-60 * e)))) * np.exp(-26 * e) * .8
    return sai(np.tanh(1.5 * x), .04)
def prato(d, q): e = eixo(d); return sai(filtra(r.randn(len(e)), 7000, 17000) * np.exp(-q * e), min(.02, d / 3))
def estouro(d=1.6): e = eixo(d); x = np.column_stack([filtra(r.randn(len(e)), 3500, 15000) for _ in 'ab']); return x * (.5 * np.exp(-4 * e) * np.minimum(1, (d - e) / .3))[:, None]
def tom(fq, d=.2): e = eixo(d); return sai(np.tanh(2 * np.sin(2 * np.pi * (fq * e + fq / 40 * (1 - np.exp(-30 * e)))) * np.exp(-13 * e)), .04)
def grave(fq, d):                                                          # 808
    e = eixo(d); x = np.sin(2 * np.pi * (fq * e + .5 * (1 - np.exp(-30 * e)))); return np.tanh(2.6 * x) * np.exp(-1.6 * e) * np.minimum(1, e / .004) * np.minimum(1, (d - e) / .03)
def metal(notas, d, br=2600):                                              # ataque de metais em bloco, aberto no estéreo
    e = eixo(d); o = np.zeros((len(e), 2))
    for i, n in enumerate(notas):
        for k, dt in enumerate((-.006, 0, .006)):
            fq = 440 * 2 ** ((n - 69) / 12) * (1 + dt); x = 2 * ((fq * e + acaso[i * 3 + k]) % 1) - 1; o[:, 0] += x * (1 - .3 * (k == 2)); o[:, 1] += x * (1 - .3 * (k == 0))
    o /= len(notas) * 3; return np.tanh(2.2 * filtra(o, 140, br)) * (np.exp(-4.5 * e / d) * np.minimum(1, e / .005) * np.minimum(1, (d - e) / .05))[:, None]
acaso = r.rand(32); tam, gra = np.zeros((N, 2)), np.zeros((N, 2)); batidas = []
def B(f, v=1.): poe(tam, bumbao(), t(f), .95 * v); batidas.append(f)
def C(f, v=1.): poe(tam, caixa(), t(f), .62 * v)
def chimb(a, b, v=1.):                                                     # chimbal em semicolcheias, aberto no contratempo
    for k in range(int(round((b - a) / S16))): f = a + k * S16; poe(tam, prato(.17, 14) if k % 4 == 2 else prato(.05, 75), t(f), v * (.3, .13, .32, .17)[k % 4], (-.2, .2)[k % 2])
def rufo(a, b, passo, v0, v1):
    n = int(round((b - a) / passo))
    for k in range(n): C(a + k * passo, v0 + (v1 - v0) * k / max(1, n - 1))
Am, F_, G_, Em = (57, 64, 69, 72), (53, 60, 65, 69), (55, 62, 67, 71), (52, 59, 64, 67)
A1, F1, G1, E1 = 55., 43.65, 49., 41.2
# 0-28 voo pelo chifre: entra batendo
B(0); B(14); C(14, .8); chimb(0, 28, .8); poe(gra, metal(Am, .5), 0, .5); poe(gra, grave(A1, .42), t(0), .5); B(24.5, .6); poe(gra, grave(A1, .4), t(14), .42)
# 28-42 rajada: uma pancada por ângulo (28 / 31,5 / 35 / 38,5), subindo
for k in range(4): f = 28 + k * S16; (B if k == 0 else C)(f, .75 + .08 * k); poe(tam, tom((110, 138, 165, 220)[k]), t(f), .5, (-.4, .4)[k % 2]); poe(gra, metal([n + (0, 3, 7, 10)[k] for n in Am], .11, 3600), t(f), .4)
# 42-84 logo cravado: levada cheia; cada virada da câmera (56, 70) leva bumbo + metais
poe(tam, estouro(), t(42), .55); chimb(42, 84)
for f, g, ac, pal in ((42, A1, Am, 0), (56, F1, F_, 1), (70, G1, G_, 0)):
    B(f); poe(gra, metal(ac, .34), t(f), .58); poe(gra, grave(g, .34), t(f), .5); poe(gra, grave(g * 2, .14), t(f + 10.5), .3); poe(gra, metal(ac, .12), t(f + 10.5), .3)
    if pal: C(f)
B(52.5, .6); B(63, .6); C(70, .9); rufo(77, 84, 1.75, .35, .8)
# 84-98 mergulho no preto: a levada fica abafada (embaixo d'água) e abre no chicote
abaf = len(batidas); B(84); B(91, .8); chimb(84, 98, .7); poe(gra, grave(E1, .9), t(84), .6); poe(gra, metal(Em, .9), t(84), .5)
# 98-112 chicote: volta aberta; o escudo cresce em cima do rufo
B(98); C(98); poe(tam, estouro(1.), t(98), .45); chimb(98, 112); poe(gra, metal(Em, .3), t(98), .58); poe(gra, grave(E1, .4), t(98), .5); rufo(105, 112, 1.75, .4, .95)
# 112-126 segunda rajada
for k in range(4): f = 112 + k * S16; (B if k == 0 else C)(f, .8 + .07 * k); poe(tam, tom((220, 165, 138, 110)[k]), t(f), .55, (.4, -.4)[k % 2]); poe(gra, metal([n + (12, 7, 3, 0)[k] for n in Am], .11, 3600), t(f), .42)
# 126-140 arranque para trás: bumbo e rufo acelerando até o escudo
B(126); C(126); poe(gra, metal(G_, .4), t(126), .5); poe(gra, grave(G1, .4), t(126), .5); chimb(126, 140); rufo(133, 140, 1.75, .45, 1.)
# 140-168 escudo cravado: meia levada, respira e sobe para o logo
B(140); poe(tam, estouro(), t(140), .6); poe(gra, metal(F_, .7), t(140), .62); poe(gra, grave(F1, .8), t(140), .6); chimb(140, 161, .8); B(150.5, .6); C(154, .9); B(154, .8); poe(gra, metal(G_, .3), t(154), .5); poe(gra, grave(G1, .4), t(154), .5); rufo(161, 168, 1.75, .45, 1.)
# 168-210 logo final na cabeça do compasso; um empurrão da câmera por batida; última pancada em 210 e a cauda apaga com o quadro parado
poe(tam, estouro(2.), t(168), .7); chimb(168, 210)
for f, g, ac, pal in ((168, A1, Am, 0), (182, F1, F_, 1), (196, G1, G_, 0)):
    B(f); poe(gra, metal(ac, .36), t(f), .62); poe(gra, grave(g, .36), t(f), .52); poe(gra, grave(g * 2, .14), t(f + 10.5), .3); poe(gra, metal(ac, .12), t(f + 10.5), .3)
    if pal: C(f)
B(178.5, .6); B(189, .6); C(196, .9); rufo(203, 210, 1.75, .4, .9)
B(210); C(210, .9); poe(tam, estouro(1.4), t(210), .6); poe(gra, metal((45,) + Am, 1.3), t(210), .7); poe(gra, grave(A1, 1.2), t(210), .6)
duck = np.ones(N)                                                          # o grave e os metais cedem lugar a cada bumbo
for f in batidas: i = int(t(f) * SR); e = eixo(.16); j = min(N - i, len(e)); duck[i:i + j] = np.minimum(duck[i:i + j], (.45 + .55 * (e / .16) ** 1.5)[:j])
bat = tam + gra * duck[:, None]
i0, i1 = int(t(84) * SR) + 1200, int(t(98) * SR); m0 = np.zeros(N); m0[i0:i1] = 1; n = 600; m0 = np.convolve(m0, np.ones(n) / n, 'same')[:, None]
bat = bat * (1 - m0) + filtra(bat, 0, 420) * m0 * 1.25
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
cl = [sfx('Shutter Câmera6', .11, .05), sfx('Shutter Câmera12', .12, .05)]
wh = [sfx('Whoosh Fino%s' % n, .55, .35) for n in ('3', '5', '7', '')]
# efeitos: só tempero, abaixo da trilha, cada um colado num movimento
poe(fx, sfx('Impacto Hit4', 1.0, .7), t(0), .45); poe(fx, wh[0], t(3), .25, -.3)
for i in range(4): poe(fx, cl[i % 2], t(28 + i * S16), .26, (-.4, .4)[i % 2]); poe(fx, cl[i % 2], t(112 + i * S16), .28, (.4, -.4)[i % 2])
poe(fx, sopro(.3), t(42) - .3, .5); poe(fx, sfx('Impacto Grave', 1.2, .9), t(42), .45)
poe(fx, wh[1], t(56), .2, -.4); poe(fx, wh[2], t(70), .2, .4)
poe(fx, sopro(.45), t(84) - .45, .6); poe(fx, sfx('Impacto Grave', 1.0, .7, .8), t(84), .4)
poe(fx, wh[3], t(87), .28, -.6); poe(fx, wh[0], t(92), .3, .6); poe(fx, sfx('Impacto Hit4', .8, .5), t(98), .35)
poe(fx, sopro(.3), t(112) - .3, .5); poe(fx, wh[1], t(126), .26); poe(fx, sopro(.45), t(140) - .45, .6); poe(fx, sfx('Cinematic Impacto5', 2.0, 1.4), t(140), .5)
poe(fx, wh[2], t(154), .28); poe(fx, sopro(.4), t(168) - .4, .6); poe(fx, sfx('Cinematic Impacto3', 2.6, 1.3), t(168), .4); poe(fx, sfx('Impacto Grave', 1.6, 1.2), t(168), .45)
for i, f in enumerate((182, 196, 210)): poe(fx, wh[(i + 3) % 4], t(f), .16, (-.4, .4)[i % 2])
poe(fx, sfx('Cinematic Impacto5', 1.38, 1.1), t(210), .4)
m = np.tanh((bat * .85 + fx * (0 if '--so-trilha' in sys.argv else 1)) * .8); q = int(.7 * SR); m[-q:] *= (np.linspace(1, 0, q) ** 1.3)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / np.abs(m).max() * .89 * 32767).astype('<i2').tobytes()); w.close()
