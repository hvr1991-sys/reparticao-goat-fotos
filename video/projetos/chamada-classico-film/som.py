#!/usr/bin/env python3
"""som.py <pasta de trabalho>: trilha emendada na batida + efeitos do banco do dono + torcida real -> mix.wav"""
import subprocess, sys, os, glob, numpy as np, wave
from scipy.signal import butter, sosfilt
T = sys.argv[1]; AQ = os.path.dirname(os.path.abspath(__file__)); BANCO = os.path.abspath(AQ + '/../../sfx'); SR = 48000; DUR = 1096 / 30; N = int(DUR * SR); B = 60 / 161
def le(f, a=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']; return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def fade(x, i, o):
    x = x.copy(); i, o = min(len(x), int(i * SR)), min(len(x), int(o * SR))
    if i: x[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None]
    if o: x[-o:] *= np.cos(np.linspace(0, np.pi / 2, o))[:, None]
    return x
def poe(m, x, t, g=1.):
    i = int(t * SR); a = max(0, -i); i = max(0, i); x = x[a:a + N - i]; m[i:i + len(x)] += x * g
f = lambda q: q / 30
mus = np.zeros((N, 2)); M = le(AQ + '/assets/music/ghostpocalypse-7-70a115s.mp3'); m0 = 74.79 - 70 - .03
tr = lambda a, b: M[int(a * SR):int(b * SR)]
volta = 24 * B; j = 34 * B; X = .03                 # 1a parte até a batida 34; volta 24 batidas e segue até o golpe final
poe(mus, fade(tr(m0, m0 + j + X), .004, X), 0); poe(mus, fade(tr(m0 + j - volta, 45), X, 1.2), j)
# respiro (batidas 28 a 34): trilha abafada e baixa
sos = butter(4, 420, 'low', fs=SR, output='sos'); a, b = int(28 * B * SR), int(34 * B * SR); ab = sosfilt(sos, mus, axis=0); k = np.zeros(N); r = int(.12 * SR); k[a:b] = 1; k[a:a + r] = np.linspace(0, 1, r); k[b - r // 3:b] = np.linspace(1, 0, r // 3); mus = mus * (1 - k[:, None]) + ab * k[:, None] * .8
ef = np.zeros((N, 2)); hits = []
def s(nome, t, g, fim=None, ini=None):
    """encaixa o pico do efeito em t; sempre com fade de entrada e saída"""
    c = [x for x in glob.glob(BANCO + '/**/*.*', recursive=True) if os.path.basename(x).startswith(nome + '_')]; assert c, nome
    x = le(c[0], 0, 10); e = np.array([np.sqrt(np.mean(x[i:i + 480] ** 2)) for i in range(0, len(x) - 480, 480)]); p = int(e.argmax()) * 480; i0 = int(np.argmax(e > e.max() * .02)) * 480
    if ini is not None: i0 = max(i0, p - int(ini * SR))
    x = x[i0:]; p -= i0
    if fim: x = x[:p + int(fim * SR)]
    x = x / (np.abs(x).max() + 1e-9); poe(ef, fade(x, .01, min(.6, len(x) / SR * .45)), t - p / SR, g)
def imp(t, nome='Impacto Curto', g=.8, fim=1.6): s(nome, t, g, fim, .25); hits.append((t, g))
# abertura
imp(.05, 'Impacto Épico', .55, 1.0); s('Whoosh Curto R to L', f(8), .5, .8); s('Whoosh Fogo', f(20), .5, .8); imp(f(22), 'Impacto Distorcido3', .6, .8)
for q in range(8): s('Futurista Click9', f(26 + q * 1.4), .22, .12)
for q, n in ((46, 'Whoosh Swipe6'), (49, 'Whoosh Swipe10'), (52, 'Whoosh Swipe13')): s(n, f(q), .35, .4)
imp(f(53), 'Impacto Distorcido2', .5, .9); s('Whoosh Swipe7', f(67), .25, .4); s('Whoosh Swipe8', f(80), .4, .5); s('Whoosh Swipe5', f(84), .4, .4)
for q in range(7): s('Futurista Click3', f(90 + q * 4), .26 + .02 * q, .12)
imp(f(117), 'Impacto Hit4', .6, 1.2); s('Bola de Fogo8', f(130), .4, .6)
# bola no ar 1
imp(f(140), 'Fogo Impacto', .75, .4); s('Whoosh Médio', f(168), .45, .8, 1.); s('Futurista Click7', f(190), .2, .3); imp(f(210), 'Fogo Impacto', .7, .4); imp(f(224), 'Impacto Distorcido', .5, 1.2); s('Whoosh Curto2', f(234), .5, .8)
s('Futurista Click4', f(272), .2, .3); imp(f(288), 'Impacto Grave', .55, 1.6)
# respiro
s('Transição Profunda9', f(313), .5, 1.1); s('Impacto Hit2', f(326), .35, 1.0); s('Impacto Hit2', f(348), .35, 1.0); s('Riser_Curto_Cinemático2', f(379), .55, .2, 1.9)
# volta
imp(f(381), 'Cinematic Impacto3', .9, 2.2); s('Bola de Fogo2', f(386), .35, .9); imp(f(429), 'Fogo Impacto', .6, .4); s('Whoosh Curto', f(438), .4, .4); s('Bola de Fogo', f(455), .45, .5)
for q, n, g in ((458, 'Impacto Curto', .7), (469, 'Impacto Hit4', .7), (482, 'Impacto Curto', .7), (491, 'Cinematic Impacto4', .95)): imp(f(q), n, g, 1.0 if q < 490 else 1.8); s('Whoosh Swipe9', f(q), .25, .1)
s('Whoosh Trovao', f(524), .45, 1.2); imp(f(550), 'Fogo Impacto', .6, .4)
for q, n in ((583, 'Whoosh Tec Curto'), (639, 'Whoosh Hit3'), (695, 'Whoosh Swipe3'), (751, 'Whoosh Terror'), (790, 'Whoosh Vibrante '), (835, 'Whoosh Curto2'), (874, 'Whoosh Swipe11'), (907, 'Whoosh Mágico2')): s(n, f(q), .5, .8)
imp(f(655), 'Fogo Impacto', .7, .4); imp(f(666), 'Impacto Distorcido2', .4, .9)
s('Riser_Trailer4', f(972), .4, .15, 1.9); imp(f(926), 'Impacto Hit4', .6, 1.4); imp(f(937), 'Impacto Hit4', .6, 1.4)
imp(f(975), 'Cinematic Impacto2', 1., 3.6); s('Impacto Curto2', f(986), .5, 1.6, .2); s('Impacto Curto', f(992), .5, 1.6, .2); s('Whoosh Swipe4', f(1000), .3, .4)
# torcida real do estádio do Al Hilal e gritos do banco
C = le(T + '/v/ain.mp4', 0, 40); c = lambda a, d, i, o: fade(C[int(a * SR):int((a + d) * SR)], i, o) / (np.abs(C).max() + 1e-9)
poe(ef, c(5.0, 2.9, .3, .5), f(235), .5); poe(ef, c(28.2, 2.4, .2, .5), f(693), .5)
g = le(glob.glob(BANCO + '/**/Grito Publico_*', recursive=True)[0], 0, 9); g = g / np.abs(g).max()
for q, d, v in ((0, 1.0, .35), (216, .9, .3), (440, 1.0, .35), (525, 2.2, .3), (663, 1.2, .35), (872, 1.9, .4)): poe(ef, fade(g[int(2.2 * SR):int((2.2 + d) * SR)], .12, .4), f(q), v)
# a trilha abre espaço em cada golpe
d = np.ones(N)
for t, v in hits: i = int(t * SR); n = int(.30 * SR); e = 1 - .38 * min(1, v) * (1 - np.linspace(0, 1, n)) ** 1.5; q = d[max(0, i):i + n]; d[max(0, i):i + n] = np.minimum(q, e[:len(q)])
mix = mus * d[:, None] * .60 + ef * .55; mix = np.tanh(mix * 1.05) ; mix = fade(mix, .002, .9)
w = wave.open(T + '/mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype('<i2').tobytes()); w.close()
def db(x): return ' '.join('%.0f' % (20 * np.log10(np.sqrt(np.mean(x[i:i + SR] ** 2)) + 1e-6)) for i in range(0, N, SR))
print('trilha', db(mus * d[:, None] * .6)); print('efeitos', db(ef * .55)); e = np.array([np.sqrt(np.mean(mus[i:i + 480] ** 2)) for i in range(int(31.5 * SR), int(33.5 * SR), 480)]); print('golpe final da trilha', 31.5 + e.argmax() * .01, 'cartela', 975 / 30)
