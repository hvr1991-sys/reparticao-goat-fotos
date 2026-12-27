"""Som da vinheta: trilha própria de trap épico: 808 que escorrega, caixa no 3, rolos de chimbal, metais graves, coro masculino em golpes e tambores; nada de cordas nem nota aguda sustentada (sintetizada aqui, 150 BPM: 1 batida = 12 quadros, 1 semicolcheia = 3) + efeitos do banco video/sfx.
Toda pancada da trilha cai num movimento da imagem. Uso: som.py saida.wav [--so-trilha]"""
import glob, os, subprocess, sys, wave
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 180 / 30; N = int(DUR * SR); MEL = 1.4
t = lambda f: f / 30
bat, fx = np.zeros((N, 2)), np.zeros((N, 2)); r = np.random.RandomState(7)
def poe(b, x, seg, v=1., pan=0.):
    i = int(round(seg * SR)); x = x if x.ndim == 2 else np.column_stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))])
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; b[i:i + len(x)] += x * v
def eixo(d): return np.arange(int(d * SR)) / SR
P = 12 / 30; S16 = 3                                                     # batida em segundos; semicolcheia em quadros
def sai(x, d): n = min(len(x), int(d * SR)); x[-n:] *= np.linspace(1, 0, n) ** 2; return x
def filtra(x, a, b):                                                       # passa-faixa por FFT (a..b Hz, bordas suaves)
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR); h = 1 / (1 + (f / b) ** 6) * (1 - 1 / (1 + (f / a) ** 6) if a else 1)
    return np.fft.irfft(X * (h if x.ndim == 1 else h[:, None]), len(x), axis=0)
tam, gra, mel, cxa = (np.zeros((N, 2)) for _ in range(4)); batidas = []
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
# --- instrumentos de trap ---
def bumbo(d=.22):                                                          # curto e seco: quem segura o grave é o 808
    e = eixo(d); x = np.sin(2 * np.pi * (52 * e + 170 / 42 * (1 - np.exp(-42 * e)))) * np.exp(-13 * e)
    x = np.tanh(2.4 * x) * .9; x[:200] += filtra(r.randn(200), 1800, 9000) * np.linspace(1, 0, 200) ** 2 * .5; return sai(x, .05)
def caixa(d=.26):                                                          # caixa estalada + palma em três toques
    e = eixo(d); n = filtra(r.randn(len(e)), 1100, 13000); palma = sum(np.exp(-190 * np.abs(e - a)) for a in (.0, .010, .021)) * .7 + np.exp(-19 * e) * .75
    x = n * palma + np.sin(2 * np.pi * (205 * e + 1.6 * (1 - np.exp(-55 * e)))) * np.exp(-24 * e) * .8; return sai(np.tanh(1.8 * x), .05)
def prato(d, q, tom=1.):                                                   # chimbal metálico (seis ondas quadradas, como na 808)
    e = eixo(d); x = sum(np.sign(np.sin(2 * np.pi * fq * tom * 8.1 * e + i)) for i, fq in enumerate((205.3, 304.4, 369.6, 522.7, 540, 800))) / 6 + .55 * r.randn(len(e))
    return sai(filtra(x, 6800, 16500) * np.exp(-q * e), min(.02, d / 3))
def estouro(d=1.6): e = eixo(d); x = np.column_stack([filtra(r.randn(len(e)), 3500, 15000) for _ in 'ab']); return x * (.5 * np.exp(-4 * e) * np.minimum(1, (d - e) / .3))[:, None]
def g808(f, n, ate, v=.62, vai=None, em=.55):                              # 808 distorcido, longo; 'vai' = nota para onde escorrega
    d = t(ate - f); e = eixo(d); fq = np.full(len(e), hz(n))
    if vai is not None: fq = hz(n + (vai - n) * np.clip((e / d - em) / .22, 0, 1) ** .8)
    fq = fq * (1 + 1.6 * np.exp(-48 * e)); x = np.sin(2 * np.pi * np.cumsum(fq) / SR)
    x = (np.tanh(3.4 * x + .35) - np.tanh(.35)) * np.exp(-2.1 * e); x = filtra(x, 24, 2600)
    poe(gra, x * np.minimum(1, e / .003) * np.minimum(1, (d - e) / .02), t(f), v)
def sino(f, n, v=.42, pan=0., d=1.5):                                      # sino escuro (FM), a voz da melodia
    e = eixo(d); f0 = hz(n); o = np.zeros((len(e), 2))
    for c, dt in enumerate((.9985, 1.0015)):
        w = 2 * np.pi * f0 * dt * e
        o[:, c] = np.sin(w + 1.9 * np.exp(-9 * e) * np.sin(3 * w) + .5 * np.exp(-4 * e) * np.sin(w)) * np.exp(-3.4 * e) + .4 * np.sin(2 * w) * np.exp(-6 * e) + .3 * np.sin(w / 2) * np.exp(-3 * e)
    o *= (np.minimum(1, e / .002) * np.minimum(1, (d - e) / .1))[:, None] * np.array([1 - max(pan, 0), 1 + min(pan, 0)]); poe(mel, o, t(f), v)
def metal(f, n, ate, v=.3, pan=0., brilho=1.):                               # metal grave (trompa/trombone): o brilho abre no ataque e fecha; sem vibrato
    d = t(ate - f); e = eixo(d); f0 = hz(n); env = np.minimum(1, e / .014) * (.42 + .58 * np.exp(-7 * e)) * np.minimum(1, (d - e) / min(.07, d / 3))
    corte = 420 + 4200 * brilho * env ** 1.5; o = np.zeros((len(e), 2)); g = 2 ** (-.7 * np.exp(-60 * e) / 12)
    for c, dt in enumerate((.9975, 1.0025)):
        w = 2 * np.pi * np.cumsum(f0 * dt * g) / SR
        for k in range(1, int(min(28, 5200 / f0)) + 1): o[:, c] += np.sin(k * w) * k ** -.45 * np.exp(-k * f0 / corte)
    o = filtra(np.tanh(1.1 * o), 110, 6000) * env[:, None] * np.array([1 - max(pan, 0), 1 + min(pan, 0)]); poe(mel, o, t(f), v)
def vozes(f, notas, ate, v=.3):                                            # coro masculino em golpe ("ô!"): formantes, ataque com ar, decai logo
    d = t(ate - f); e = eixo(d); o = np.zeros((len(e), 2))
    for n in notas:
        for k in range(6):
            fq = hz(n) * (1 + .007 * r.randn()) * (1 + .004 * np.interp(e, np.linspace(0, d, 8), r.randn(8)))
            x = 2 * ((np.cumsum(fq) / SR + r.rand()) % 1) - 1; p = r.rand(); o += np.column_stack([x * (1 - .6 * p), x * (.4 + .6 * p)])
    o = o / np.sqrt(6 * len(notas)) + np.column_stack([r.randn(len(e)) for _ in 'ab']) * (.12 + .5 * np.exp(-40 * e))[:, None]
    o = filtra(o, 380, 620) + .7 * filtra(o, 780, 1000) + .16 * filtra(o, 2400, 2900) + .35 * filtra(o, 90, 260)
    poe(mel, o * (np.minimum(1, e / .02) * np.exp(-2.6 * e) * np.minimum(1, (d - e) / .1))[:, None], t(f), v)
def tambor(f, v=.7, tom=1.):                                               # tambor de guerra
    e = eixo(.6); x = np.sin(2 * np.pi * tom * (68 * e + 1.5 * (1 - np.exp(-30 * e)))) * np.exp(-6.5 * e) + filtra(r.randn(len(e)), 150, 900) * np.exp(-28 * e) * 1.3
    poe(cxa, sai(np.tanh(1.6 * x), .1), t(f), v * .7, .2 * (1 - tom))
def coro(notas, a, b, v=.3):                                               # acorde = golpe de metais em quinta e oitava + vozes, a cada compasso
    n0 = notas[0]; n0 = n0 - 12 if n0 > 47 else n0
    for f in np.arange(a, b - 11, 24):
        fim = b if f + 35 >= b else f + 22
        for n, p in ((n0, 0), (n0 + 7, -.3), (n0 + 12, .3)): metal(f, n, fim, v * 1.15, p, 1.15)
        vozes(f, (n0 + 12, n0 + 19, n0 + 24), fim, v * 1.9); tambor(f, .8)
def B(f, v=1.): poe(tam, bumbo(), t(f), .95 * v); batidas.append(f)
def C(f, v=1.): poe(cxa, caixa(), t(f), .8 * v)
def H(f, v=.3, tom=1., pan=0.): poe(tam, prato(.055, 70, tom), t(f), v * 1.5, pan)
def aberto(f, v=.26): poe(tam, prato(.26, 11), t(f), v * 1.4, .15)
def rolo(f, ate, n, v0=.16, v1=.34, tom0=1., tom1=1.):                     # rufo de chimbal: n toques entre f e ate
    for k in range(n): q = k / max(1, n - 1); H(f + (ate - f) * k / n, v0 + (v1 - v0) * q, tom0 + (tom1 - tom0) * q, .35 * (1 - 2 * q))
def rufo(a, b, n, v0, v1):
    for k in range(n): C(a + (b - a) * k / n, v0 + (v1 - v0) * k / max(1, n - 1))
def chimb(a, b, rolos=()):                                                 # colcheias, com os rolos entrando no lugar
    f = a
    while f < b - .01:
        ro = [x for x in rolos if x[0] == f]
        if ro: rolo(*ro[0]); f = ro[0][1]
        else: H(f, .32 if (f - a) % 12 < 1 else .24, 1., (-.12, .12)[int(f / 6) % 2]); f += 6
def frase(f, notas, v=.42):                                                # o tema em trompas curtas, duas oitavas abaixo; o sino só pontua
    for i, (q, n) in enumerate(notas):
        prox = notas[i + 1][0] if i + 1 < len(notas) else q + 2
        metal(f + q * S16, n - 24, f + (q + min(prox - q, 2) * .92) * S16, v * .95, (-.15, .15)[i % 2], 1.3)
        sino(f + q * S16, n - 12, v * .5, (-.3, .3)[i % 2], .8)
Am, F_, G_, Dm, E_ = (45, 52, 57, 60, 64), (41, 53, 57, 60), (43, 50, 55, 59), (50, 57, 62, 65), (40, 52, 56, 59, 64)
def braam(f, n, ate, v=.5):                                                # parede de metais graves de trailer: ataque rasgado, cresce e despenca
    d = t(ate - f); e = eixo(d); o = np.zeros((len(e), 2)); env = np.minimum(1, e / .02) * np.exp(-1.7 * e) * np.minimum(1, (d - e) / min(.25, d / 3))
    for m, g in ((n, 1.), (n + 7, .55), (n + 12, .8)):
        for c in range(6):
            w = 2 * np.pi * hz(m) * (1 + .0028 * (c - 2.5)) * e + r.rand() * 6.28; b = 260 + 3000 * env ** 1.4
            for k in range(1, int(min(30, 4200 / hz(m)))): o[:, c % 2] += g * np.sin(k * w) * k ** -.6 * np.exp(-k * hz(m) / b)
    o /= np.abs(o).max(); poe(mel, filtra(np.tanh(2.6 * o), 45, 5000) * env[:, None], t(f), v)
def guerra(f, v=1.):                                                       # tambores em conjunto, três tamanhos quase juntos
    for a, tom, g in ((0, .8, 1.), (.25, 1., .8), (.45, 1.3, .55)): tambor(f + a, v * g, tom)
def rufa(a, b, n, v0=.2, v1=.8):                                           # rufo de tambores crescendo até a pancada
    for k in range(n): q = k / max(1, n - 1); tambor(a + (b - a) * k / n, v0 + (v1 - v0) * q, 1.35 - .35 * q)
# Compasso de 48 quadros em meio tempo: as quedas são em 24, 72 e 120, a caixa em 48, 96 e 144. Lá menor escuro.
# 0-24 levada: pancada seca, tema, e a rajada sobe em tambores até a queda
B(0); g808(0, 33, 12, .66); braam(0, 33, 12, .42); guerra(0, .9); vozes(0, (57, 64, 69), 11, .6); frase(0, [(0, 81), (1, 76), (2, 72), (3, 76)], .46); chimb(0, 12, [(6, 12, 4, .16, .3, 1., 1.2)])
B(12); g808(12, 33, 24, .6, 45, .4); C(12, .5)
for k in range(4): f = 12 + 3 * k; [metal(f, m + (0, 3, 7, 11)[k], f + 2.8, .4, 0, 1.4) for m in (45, 57)]; tambor(f, .6 + .12 * k, 1 + .1 * k); H(f, .32, 1 + .08 * k); k and C(f, .25 + .12 * k)
# 24-48 logo cravado, 3-3-2: pancadas em 24, 33, 42
poe(tam, estouro(), t(24), .55); braam(24, 29, 46, .6); vozes(24, (53, 60, 65, 69), 33, .62)
for f, n, a in ((24, 29, 33), (33, 29, 42), (42, 31, 48)): B(f); g808(f, n, a, .74, 43 if f == 42 else None, .4); guerra(f, 1.)
vozes(33, (53, 60, 65), 42, .5); vozes(42, (55, 62, 67), 48, .56)
chimb(24, 48, [(30, 36, 4, .18, .32), (36, 42, 3, .2, .3), (42, 48, 6, .14, .38, 1., 1.3)])
frase(24, [(0, 81), (1, 77), (2, 72), (3, 84), (5, 81), (6, 83), (7, 79)], .48)
# 48-60 mergulho no preto (abafado), 60-72 chicote e subida
C(48, 1.1); B(48); g808(48, 26, 60, .78, 28, .7); coro(Dm, 48, 60, .36); frase(48, [(0, 77), (1, 74), (2, 69), (3, 74)], .52)
B(60); poe(tam, estouro(1.), t(60), .45); g808(60, 28, 72, .68, 40, .45); braam(60, 28, 71, .42); guerra(60, .9); vozes(60, (52, 59, 64, 68), 71, .55); frase(60, [(0, 76), (1, 71), (2, 68), (3, 71)], .46)
H(60); H(63); rolo(66, 72, 6, .16, .38, 1., 1.35); rufo(66, 72, 4, .3, .7); rufa(63, 72, 6, .3, .8)
# 72-96 segunda queda: rajada e arranque para trás
poe(tam, estouro(1.2), t(72), .5); B(72); g808(72, 33, 84, .72, 45, .55); braam(72, 33, 84, .46); vozes(72, (57, 64, 69, 72), 84, .6); guerra(72, 1.)
for k in range(4): f = 72 + 3 * k; [metal(f, m + (3, 7, 12, 15)[k], f + 2.8, .4, 0, 1.4) for m in (45, 57)]; H(f, .34, 1 + .08 * k); k and (C(f, .25 + .1 * k), tambor(f, .6 + .12 * k, 1 + .1 * k))
B(84); g808(84, 33, 96, .68, 29, .6); guerra(84, .9); vozes(84, (57, 64, 69), 95, .5); H(84); H(87); rolo(90, 96, 8, .12, .4, 1.35, .9); frase(84, [(0, 84), (1, 81), (2, 80), (3, 76)], .48); rufa(90, 96, 4, .4, .8)
# 96-120 escudo cravado em cima da caixa; 108 é arremessado e tudo sobe para o logo
C(96, 1.2); B(96); poe(tam, estouro(), t(96), .6); g808(96, 29, 108, .78); braam(96, 29, 108, .62); guerra(96, 1.1); vozes(96, (53, 60, 65, 69), 108, .64); frase(96, [(0, 81), (1, 77), (2, 72), (3, 77)], .48); chimb(96, 108, [(102, 108, 3, .2, .32)])
B(105, .7); B(108); g808(108, 28, 118, .7, 40, .5); braam(108, 28, 118, .46); guerra(108, .9); vozes(108, (52, 59, 64, 68), 118, .6); frase(108, [(0, 80), (1, 76), (2, 71)], .48)
rolo(108, 118, 9, .14, .38, 1., 1.45); rufo(111, 118, 6, .25, .8); rufa(108, 118, 9, .3, 1.)
# 120-144 logo final: o tema inteiro na cadência Fá, Sol, Lá menor (132, 138, 144)
poe(tam, estouro(2.), t(120), .7); B(120); g808(120, 33, 129, .8); B(129, .8); g808(129, 33, 132, .6); braam(120, 33, 132, .68); guerra(120, 1.2); vozes(120, (57, 60, 64, 69), 132, .72)
B(132); g808(132, 29, 138, .76); braam(132, 29, 138, .56); guerra(132, 1.); vozes(132, (53, 60, 65, 69), 138, .66)
B(138); g808(138, 31, 143.5, .76); braam(138, 31, 143.5, .58); guerra(138, 1.); vozes(138, (55, 62, 67, 71), 143.5, .7)
chimb(120, 144, [(126, 132, 4, .18, .32), (138, 143.5, 6, .16, .42, 1., 1.4)]); C(141, .5); C(142.2, .7); tambor(141, .8, 1.2); tambor(142.2, .9, 1.1)
frase(120, [(0, 81), (1, 76), (2, 72), (3, 76), (4, 77), (5, 81), (6, 79), (7, 83)], .52)
# 144 última pancada: tudo junto, 808 que despenca e a cauda se apagando
B(144); C(144, 1.2); poe(tam, estouro(1.2), t(144), .7); g808(144, 33, 179, .84, 21, .6); braam(144, 33, 178, .8); guerra(144, 1.3); vozes(144, (45, 57, 60, 64, 69), 176, .9)
frase(144, [(0, 81), (2, 76), (3, 72), (4, 69)], .42); guerra(156, .7); guerra(162, .45)
# espaço: eco em colcheia pontuada cruzado entre os lados + sala
def sala(x, d=1.1):
    e = eixo(d); ir = np.column_stack([filtra(r.randn(len(e)), 300, 6500) * np.exp(-5.2 * e) for _ in 'ab']); ir /= np.sqrt((ir ** 2).sum(0)); n = N + len(e)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:N]
at = int(t(3 * S16) * SR); eco = np.zeros((N, 2)); eco[at:] = mel[:-at, ::-1] * .22; eco[2 * at:] += mel[:-2 * at] * .09
mel = mel + eco + sala(mel, 1.5) * .3; tam += cxa + sala(filtra(cxa, 500, 20000), .7) * .22
duck = np.ones(N)                                                          # o 808 e a melodia cedem lugar ao estalo de cada bumbo
for f in batidas: i = int(t(f) * SR); e = eixo(.12); j = min(N - i, len(e)); duck[i:i + j] = np.minimum(duck[i:i + j], (.35 + .65 * (e / .12) ** 1.3)[:j])
vao = np.ones(N)                                                           # respiro de 2 quadros antes das grandes quedas: a pancada seguinte cresce
for f in (24, 48, 72, 96, 120, 144): a, b = int(t(f - 1.8) * SR), int(t(f) * SR); vao[a:b] = np.minimum(vao[a:b], 1 - .85 * np.minimum(1, np.arange(b - a) / 700))
gra *= vao[:, None]; mel *= vao[:, None]
bat = tam * 1.15 + gra * duck[:, None] * .78; mel *= (.4 + .6 * duck)[:, None] * MEL
i0, i1 = int(t(48) * SR) + 1200, int(t(60) * SR); m0 = np.zeros(N); m0[i0:i1] = 1; n = 600; m0 = np.convolve(m0, np.ones(n) / n, 'same')[:, None]
bat = bat * (1 - m0) + filtra(bat, 0, 420) * m0 * 1.25
mel = mel * (1 - m0) + filtra(mel, 0, 1300) * m0 * 1.15                     # a melodia continua audível no mergulho
if '--mede' in sys.argv: rms = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean())); print('batidas %.1f dB, melodia %.1f dB' % (rms(bat), rms(mel)))
bat = bat + mel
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
poe(fx, sfx('Impacto Hit4', .7, .5), t(0), .45); poe(fx, wh[0], t(1), .28, -.3)
for i in range(4): poe(fx, cl[i % 2], t(12 + i * 3), .24, (-.4, .4)[i % 2]); poe(fx, cl[i % 2], t(72 + i * 3), .26, (.4, -.4)[i % 2])
def antes(d, f, v): poe(fx, sopro(d), t(f) - d, v)
antes(.35, 24, .55); poe(fx, sfx('Cinematic Impacto5', 1.2, .9), t(24), .5); poe(fx, wh[1], t(33), .22, -.4); poe(fx, wh[2], t(42), .22, .4)
antes(.2, 48, .5); poe(fx, sfx('Impacto Grave', .8, .6, .8), t(48), .45); poe(fx, wh[3], t(50), .28, -.6); poe(fx, wh[0], t(55), .3, .6); poe(fx, sfx('Impacto Hit4', .6, .4), t(60), .38)
antes(.3, 72, .55); poe(fx, sfx('Impacto Grave', .8, .6), t(72), .4); poe(fx, wh[1], t(84), .28); antes(.35, 96, .6)
poe(fx, sfx('Cinematic Impacto5', 1.6, 1.2), t(96), .55); poe(fx, wh[2], t(108), .32); antes(.4, 120, .7)
poe(fx, sfx('Cinematic Impacto3', 2., 1.3), t(120), .5); poe(fx, sfx('Impacto Grave', 1.2, .9), t(120), .5); poe(fx, wh[3], t(132), .2, -.4); poe(fx, wh[0], t(138), .2, .4)
poe(fx, sfx('Cinematic Impacto5', 1.19, 1.), t(144), .6); poe(fx, sfx('Impacto Grave', 1.15, .9, .7), t(144), .55); poe(fx, wh[2], t(149), .12, .2)
# dinâmica de trailer: trechos mais baixos entre as quedas e um vazio curto (só o ar subindo) antes das maiores
K_ = [(0, .8), (12, .62), (22, .8), (24, 1.), (33, .9), (46, .85), (48, .72), (59.9, .66), (60, .85), (62, .6), (71, .85), (72, .95), (84, .85), (90, .7), (95.9, .85), (96, 1.05), (104, .8), (108, .72), (117, .95), (120, 1.15), (131.9, .85), (132, .98), (143, 1.), (144, 1.3), (180, 1.3)]
aut = np.interp(np.arange(N) / SR * 30, [k[0] for k in K_], [k[1] for k in K_])
for f, d in ((24, 1.5), (72, 1.2), (96, 1.5), (120, 2.4), (144, 1.2)): a, b = int(t(f - d) * SR), int((t(f) - .002) * SR); aut[a:b] *= 1 - .9 * np.minimum(1, np.arange(b - a) / 500)
m = np.tanh((bat * .85 * aut[:, None] + fx * (0 if '--so-trilha' in sys.argv else 1)) * .36); q = int(.7 * SR); m[-q:] *= (np.linspace(1, 0, q) ** 1.3)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / np.abs(m).max() * .89 * 32767).astype('<i2').tobytes()); w.close()
