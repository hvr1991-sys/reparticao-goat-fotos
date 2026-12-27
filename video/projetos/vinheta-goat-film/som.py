"""Som da vinheta: trilha própria de trap épico: 808 que escorrega, caixa no 3, rolos de chimbal, metais graves, coro masculino em golpes e tambores; nada de cordas nem nota aguda sustentada (sintetizada aqui, 128,6 BPM: 1 batida = 14 quadros, 1 semicolcheia = 3,5) + efeitos do banco video/sfx.
Toda pancada da trilha cai num movimento da imagem. Uso: som.py saida.wav [--so-trilha]"""
import glob, os, subprocess, sys, wave
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); SR = 48000; DUR = 252 / 30; N = int(DUR * SR); MEL = 1.0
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
    for f in np.arange(a, b - 13, 28):
        fim = b if f + 41 >= b else f + 26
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
        else: H(f, .32 if (f - a) % 14 < 1 else .24, 1., (-.12, .12)[int(f / 7) % 2]); f += 7
def frase(f, notas, v=.42):                                                # o tema em trompas curtas, duas oitavas abaixo; o sino só pontua
    for i, (q, n) in enumerate(notas):
        prox = notas[i + 1][0] if i + 1 < len(notas) else q + 2
        metal(f + q * S16, n - 24, f + (q + min(prox - q, 2) * .92) * S16, v * .95, (-.15, .15)[i % 2], 1.3)
        sino(f + q * S16, n - 12, v * .5, (-.3, .3)[i % 2], .8)
Am, F_, G_, Dm, E_ = (45, 52, 57, 60, 64), (41, 53, 57, 60), (43, 50, 55, 59), (50, 57, 62, 65), (40, 52, 56, 59, 64)
# Compasso arrastado (meio tempo): bumbo no 1, caixa no 3 (28, 84, 140, 196). Lá menor escuro, do começo ao fim.
# 0-28 voo pelo chifre: 808 e o tema já na primeira batida
B(0); g808(0, 33, 10.5); B(10.5, .8); g808(10.5, 33, 13.6, .5); B(14); g808(14, 33, 28, .6, 36); chimb(0, 28, [(21, 28, 6, .14, .34, 1., 1.25)]); coro(Am, 0, 42, .3)
frase(0, [(0, 81), (1, 76), (2, 72), (3, 76), (4, 77), (6, 76), (7, 72)])
# 28-42 rajada: caixa + uma nota por ângulo
C(28, 1.); g808(28, 33, 42, .6, 45, .5)
for k in range(4): f = 28 + k * S16; sino(f, (57, 60, 64, 68)[k], .3, (-.4, .4)[k % 2], .6); [metal(f, m + (0, 3, 7, 11)[k], f + 3.2, .36, 0, 1.4) for m in (45, 57)]; tambor(f, .5 + .1 * k, 1 + .1 * k); H(f, .34, 1 + .08 * k); k and C(f, .3 + .1 * k)
# 42-84 logo cravado: queda do 808, tema
poe(tam, estouro(), t(42), .5); B(42); g808(42, 29, 56, .7); B(52.5, .7); B(56); g808(56, 29, 70, .64, 31, .7); B(66.5, .7); B(70); g808(70, 31, 84, .64, 43, .55)
C(63, .28); C(70, .55); chimb(42, 84, [(49, 56, 3, .2, .3), (63, 70, 6, .14, .34, 1.2, .95), (77, 84, 8, .12, .38, 1., 1.35)]); aberto(59.5)
coro(F_, 42, 70); coro(G_, 70, 84)
frase(42, [(0, 81), (1, 77), (2, 72), (3, 77), (4, 84), (6, 83), (7, 81), (8, 79), (9, 74), (10, 71), (11, 74)])
# 84-98 mergulho no preto: tudo abafado; só o 808 longo e o tema
C(84); B(84); g808(84, 26, 98, .72, 28, .75); coro(Dm, 84, 98, .34); frase(84, [(0, 77), (1, 74), (2, 69), (3, 74)], .5); H(91, .3)
# 98-112 chicote: abre, e a caixa rufa até a segunda rajada
B(98); poe(tam, estouro(1.), t(98), .4); g808(98, 28, 112, .64, 40, .5); aberto(98); chimb(98, 112, [(105, 112, 6, .16, .36, 1., 1.3)]); coro(E_, 98, 112); frase(98, [(0, 76), (1, 71), (2, 68), (3, 71)]); rufo(105, 112, 4, .25, .6)
# 112-126 segunda rajada, 126-140 arranque para trás
B(112); g808(112, 33, 126, .66, 45, .6); coro(Am, 112, 140)
for k in range(4): f = 112 + k * S16; sino(f, (60, 64, 69, 72)[k], .3, (.4, -.4)[k % 2], .6); [metal(f, m + (3, 7, 12, 15)[k], f + 3.2, .36, 0, 1.4) for m in (45, 57)]; tambor(f, .5 + .1 * k, 1 + .1 * k); H(f, .34, 1 + .08 * k); k and C(f, .3 + .1 * k)
B(126); g808(126, 33, 140, .6, 29, .65); aberto(129.5); chimb(126, 140, [(133, 140, 8, .12, .38, 1.35, .9)]); frase(126, [(0, 84), (1, 81), (2, 80), (3, 76)])
# 140-168 escudo cravado em cima da caixa
C(140, 1.1); B(140); poe(tam, estouro(), t(140), .55); g808(140, 29, 154, .72); B(150.5, .7); B(154); g808(154, 28, 166.5, .66, 40, .5); C(154, .5)
chimb(140, 168, [(147, 154, 3, .2, .32), (161, 168, 6, .16, .36, 1., 1.4)]); coro(F_, 140, 154); coro(E_, 154, 168); rufo(161, 168, 4, .3, .75)
frase(140, [(0, 81), (1, 77), (2, 72), (3, 77), (4, 80), (5, 76), (6, 71), (7, 76)])
# 168-210 logo final: o tema da abertura volta inteiro, dobrado pela voz sustentada
poe(tam, estouro(2.), t(168), .65); B(168); g808(168, 33, 178.5, .74); B(178.5, .8); g808(178.5, 33, 181.6, .6); B(182); g808(182, 33, 189, .68, 36, .5); B(189, .7); g808(189, 29, 196, .62)
C(196, 1.1); B(196, .6); g808(196, 29, 210, .68, 41, .55); B(206.5, .7); chimb(168, 210, [(175, 182, 3, .2, .32), (189, 196, 6, .14, .36, 1.25, .95), (203, 210, 8, .12, .4, 1., 1.4)]); aberto(185.5); aberto(199.5, .22)
coro(Am, 168, 196, .34); coro(F_, 196, 210, .34)
frase(168, [(0, 81), (1, 76), (2, 72), (3, 76), (4, 77), (6, 76), (7, 72), (8, 77), (9, 72), (10, 69), (11, 72)], .46)
# 210 última pancada: 808 longo, sino agudo e o acorde se apagando
B(210); C(210, 1.); poe(tam, estouro(1.4), t(210), .5); g808(210, 33, 251, .76, 21, .8); coro(Am, 210, 250, .36)
for k, n in enumerate((69, 64, 60, 57)): sino(210 + k * 2 * S16, n, .26 * .8 ** k, (-.3, .3)[k % 2])
for f in (203, 205.33, 207.67): tambor(f, .6, 1.2)
metal(210, 57, 244, .3, 0, 1.2)
# espaço: eco em colcheia pontuada cruzado entre os lados + sala
def sala(x, d=1.1):
    e = eixo(d); ir = np.column_stack([filtra(r.randn(len(e)), 300, 6500) * np.exp(-5.2 * e) for _ in 'ab']); ir /= np.sqrt((ir ** 2).sum(0)); n = N + len(e)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:N]
at = int(t(3 * S16) * SR); eco = np.zeros((N, 2)); eco[at:] = mel[:-at, ::-1] * .22; eco[2 * at:] += mel[:-2 * at] * .09
mel = mel + eco + sala(mel, 1.5) * .3; tam += cxa + sala(filtra(cxa, 500, 20000), .7) * .22
duck = np.ones(N)                                                          # o 808 e a melodia cedem lugar ao estalo de cada bumbo
for f in batidas: i = int(t(f) * SR); e = eixo(.12); j = min(N - i, len(e)); duck[i:i + j] = np.minimum(duck[i:i + j], (.35 + .65 * (e / .12) ** 1.3)[:j])
vao = np.ones(N)                                                           # respiro de 2 quadros antes das grandes quedas: a pancada seguinte cresce
for f in (42, 84, 112, 140, 168, 210): a, b = int(t(f - 2.2) * SR), int(t(f) * SR); vao[a:b] = np.minimum(vao[a:b], 1 - .85 * np.minimum(1, np.arange(b - a) / 700))
gra *= vao[:, None]; mel *= vao[:, None]
bat = tam * 1.15 + gra * duck[:, None] * .78; mel *= (.4 + .6 * duck)[:, None] * MEL
i0, i1 = int(t(84) * SR) + 1200, int(t(98) * SR); m0 = np.zeros(N); m0[i0:i1] = 1; n = 600; m0 = np.convolve(m0, np.ones(n) / n, 'same')[:, None]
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
m = np.tanh((bat * .85 + fx * (0 if '--so-trilha' in sys.argv else 1)) * .62); q = int(.7 * SR); m[-q:] *= (np.linspace(1, 0, q) ** 1.3)[:, None]
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m / np.abs(m).max() * .89 * 32767).astype('<i2').tobytes()); w.close()
