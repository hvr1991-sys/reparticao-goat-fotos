"""Som da vinheta: trilha própria, melódica e com batidas (sintetizada aqui, 128,6 BPM: 1 batida = 14 quadros, 1 semicolcheia = 3,5) + efeitos do banco video/sfx.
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
# --- harmonia e melodia (lá menor -> dó maior): um acorde por batida nas frases, a mesma melodia volta maior no logo final ---
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
AC = dict(Am=(57, 60, 64, 69), F=(53, 57, 60, 65), C=(55, 60, 64, 67), G=(55, 59, 62, 67), Em=(52, 55, 59, 64))
BX = dict(Am=33, F=29, C=36, G=31, Em=28)
mel = np.zeros((N, 2))
def cama(ac, a, b, v=.3):                                                   # cordas: acorde sustentado de a até b
    d = t(b - a) + .12; e = eixo(d); o = np.zeros((len(e), 2))
    for n in AC[ac] + (AC[ac][1] + 12,):
        for k, dt in enumerate((-.005, .004, -.002, .006)): o[:, k % 2] += 2 * ((hz(n) * (1 + dt) * e + r.rand()) % 1) - 1
    poe(mel, np.tanh(filtra(o / 6, 180, 2400)) * (np.minimum(1, e / .03) * np.minimum(1, (d - e) / .12))[:, None], t(a), v)
def dedo(n, v=.3, pan=0., d=.42):                                            # pluck do arpejo
    e = eixo(d); f0 = hz(n); x = sum(np.sin(2 * np.pi * f0 * h * e) * np.exp(-(7 + 5 * h) * e) / h for h in range(1, 7)); return sai(x * np.minimum(1, e / .002), .05) * v, pan
def arpejo(ac, a, b, v=.3):
    n = AC[ac]; seq = (n[0] + 12, n[2] + 12, n[1] + 12, n[3] + 12)
    for k in range(int(round((b - a) / S16))): x, q = dedo(seq[k % 4], v, (-.35, .35)[k % 2]); poe(mel, x, t(a + k * S16))
def canta(f, n, semis, v=.5, oit=True):                                      # voz principal: serras largas + sino uma oitava acima
    d = t(semis * S16) * .96 + .05; e = eixo(d); o = np.zeros((len(e), 2)); vib = .004 * np.sin(2 * np.pi * 5.6 * e) * np.clip((e - .16) / .2, 0, 1)
    for k, dt in enumerate((-.007, .007, -.0025, .0025, 0, 0)): o[:, k % 2] += 2 * ((hz(n) * (1 + dt) * (e + np.cumsum(vib) / SR) + r.rand()) % 1) - 1
    o = np.tanh(1.3 * filtra(o / 3, 220, 4200)) * (np.minimum(1, e / .006) * (.6 + .4 * np.exp(-6 * e)) * np.minimum(1, (d - e) / .05))[:, None]
    if oit: o += (np.sin(2 * np.pi * hz(n + 12) * e) * np.exp(-6 * e) * np.minimum(1, (d - e) / .05) * .35)[:, None]
    poe(mel, o, t(f), v)
def frase(f, notas, v=.5):                                                   # [(semicolcheia, nota, duração)]
    for q, n, d in notas: canta(f + q * S16, n, d, v)
def baixo(ac, f, v=.5, semis=4): poe(gra, grave(hz(BX[ac]), t(semis * S16) * .92), t(f), v)
def pancada(ac, f, v=.4, d=.34): poe(gra, metal(AC[ac], d), t(f), v)          # metais marcam a batida, agora dentro do acorde
# 0-28 voo pelo chifre: entra batendo, com o arpejo já cantando
B(0); B(14); C(14, .8); chimb(0, 28, .7); cama('Am', 0, 28); arpejo('Am', 0, 28, .42); pancada('Am', 0, .4, .5); baixo('Am', 0); B(24.5, .6); baixo('Am', 14); frase(0, [(0, 69, 3), (3, 71, 1), (4, 72, 2), (6, 71, 2)], .4)
# 28-42 rajada: uma nota por ângulo, subindo até a melodia do logo
for k in range(4): f = 28 + k * S16; (B if k == 0 else C)(f, .7 + .08 * k); poe(tam, tom((110, 123.5, 130.8, 146.8)[k]), t(f), .4, (-.4, .4)[k % 2]); canta(f, (69, 71, 72, 74)[k], 1, .5)
cama('G', 28, 42); baixo('G', 28)
# 42-84 logo cravado: melodia, primeira vez
poe(tam, estouro(), t(42), .5); chimb(42, 84, .85)
for f, ac, pal in ((42, 'C', 0), (56, 'G', 1), (70, 'Am', 0)):
    B(f); cama(ac, f, f + 14); arpejo(ac, f, f + 14); pancada(ac, f); baixo(ac, f)
    if pal: C(f)
frase(42, [(0, 76, 3), (3, 74, 1), (4, 74, 2), (6, 79, 2), (8, 81, 3), (11, 79, 1)])
B(52.5, .6); B(63, .6); C(70, .9); rufo(77, 84, 1.75, .3, .7)
# 84-98 mergulho no preto: tudo abafado (embaixo d'água) e abre no chicote
B(84); B(91, .8); chimb(84, 98, .7); cama('F', 84, 98, .4); arpejo('F', 84, 98, .45); baixo('F', 84, .55); frase(84, [(0, 77, 3), (3, 76, 1)], .55)
# 98-112 chicote: volta aberta; o escudo cresce em cima do rufo
B(98); C(98); poe(tam, estouro(1.), t(98), .4); chimb(98, 112, .85); cama('G', 98, 112); arpejo('G', 98, 112); pancada('G', 98); baixo('G', 98); frase(98, [(0, 74, 2), (2, 71, 2)]); rufo(105, 112, 1.75, .35, .8)
# 112-126 segunda rajada, subindo de novo
for k in range(4): f = 112 + k * S16; (B if k == 0 else C)(f, .75 + .07 * k); poe(tam, tom((130.8, 146.8, 164.8, 196)[k]), t(f), .45, (.4, -.4)[k % 2]); canta(f, (72, 74, 76, 79)[k], 1, .5)
cama('Am', 112, 126); baixo('Am', 112)
# 126-140 arranque para trás
B(126); C(126); cama('Em', 126, 140); arpejo('Em', 126, 140); pancada('Em', 126); baixo('Em', 126); chimb(126, 140, .85); frase(126, [(0, 79, 3), (3, 76, 1)]); rufo(133, 140, 1.75, .4, .85)
# 140-168 escudo cravado: nota longa, e a melodia sobe para o logo
B(140); poe(tam, estouro(), t(140), .55); chimb(140, 161, .75); B(150.5, .6); C(154, .9); B(154, .8)
for f, ac in ((140, 'F'), (154, 'G')): cama(ac, f, f + 14, .34); arpejo(ac, f, f + 14); pancada(ac, f, .45, .5); baixo(ac, f)
frase(140, [(0, 81, 3), (3, 79, 1), (4, 79, 2), (6, 74, 1), (7, 79, 1)]); rufo(161, 168, 1.75, .35, .85)
# 168-210 logo final: a melodia inteira, dobrada em terças/sextas embaixo; resolve em dó maior na última pancada
poe(tam, estouro(2.), t(168), .65); chimb(168, 210, .85)
for f, ac, pal in ((168, 'Am', 0), (182, 'F', 1), (196, 'G', 0)):
    B(f); cama(ac, f, f + 14, .36); arpejo(ac, f, f + 14, .34); pancada(ac, f, .42); baixo(ac, f, .52)
    if pal: C(f)
frase(168, [(0, 81, 3), (3, 79, 1), (4, 81, 2), (6, 84, 2), (8, 83, 2), (10, 86, 2)], .55); frase(168, [(0, 72, 4), (4, 77, 2), (6, 81, 2), (8, 79, 2), (10, 79, 2)], .24)
B(178.5, .6); B(189, .6); C(196, .9); rufo(203, 210, 1.75, .35, .75)
B(210); C(210, .9); poe(tam, estouro(1.4), t(210), .55); cama('C', 210, 252, .42); pancada('C', 210, .5, 1.); baixo('C', 210, .55, 11); canta(210, 84, 11, .55); canta(210, 76, 11, .26)
for k, n in enumerate((72, 76, 79, 84, 88, 84, 79, 76)): x, q = dedo(n, .3 * .9 ** k, (-.35, .35)[k % 2]); poe(mel, x, t(210 + k * S16))
# espaço: eco em colcheia pontuada cruzado entre os lados + sala
def sala(x, d=1.1):
    e = eixo(d); ir = np.column_stack([filtra(r.randn(len(e)), 300, 6500) * np.exp(-5.2 * e) for _ in 'ab']); ir /= np.sqrt((ir ** 2).sum(0)); n = N + len(e)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(ir, n, axis=0), n, axis=0)[:N]
at = int(t(3 * S16) * SR); eco = np.zeros((N, 2)); eco[at:] = mel[:-at, ::-1] * .22; eco[2 * at:] += mel[:-2 * at] * .09
mel = mel + eco + sala(mel) * .22
duck = np.ones(N)                                                          # o grave e os metais cedem lugar a cada bumbo
for f in batidas: i = int(t(f) * SR); e = eixo(.16); j = min(N - i, len(e)); duck[i:i + j] = np.minimum(duck[i:i + j], (.45 + .55 * (e / .16) ** 1.5)[:j])
bat = tam * .8 + gra * duck[:, None]; mel *= (.45 + .55 * duck)[:, None] * 1.45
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
