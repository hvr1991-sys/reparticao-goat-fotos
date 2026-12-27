#!/usr/bin/env python3
"""som2.py <pasta>: trilha "Five Armies" encaixada nas batidas + efeitos em camadas do banco do dono -> mix2.wav"""
import sys, os, glob, subprocess, wave, numpy as np
from scipy.signal import butter, sosfilt
T = sys.argv[1]; AQ = os.path.dirname(os.path.abspath(__file__)); BANCO = os.path.abspath(AQ + '/../../sfx'); SR = 48000; B = .52973; FIM = 48 * B; DUR = (round(FIM * 30) + 156) / 30; N = int(DUR * SR)
def le(f, a=0, d=None): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
def fade(x, i, o):
    x = x.copy(); i, o = min(len(x), int(i * SR)), min(len(x), int(o * SR))
    if i: x[:i] *= np.sin(np.linspace(0, np.pi / 2, i))[:, None]
    if o: x[-o:] *= np.cos(np.linspace(0, np.pi / 2, o))[:, None]
    return x
def poe(m, x, t, g=1.): i = int(t * SR); a = max(0, -i); i = max(0, i); x = x[a:a + N - i]; m[i:i + len(x)] += x * g
def env(ps): t = np.arange(N) / SR; return np.interp(t, [p[0] * B for p in ps], [p[1] for p in ps])[:, None]
M = le(AQ + '/assets/music/five-armies.mp3'); tr = lambda a, b: M[int(a * SR):int(b * SR)]; mus = np.zeros((N, 2)); D = 12 * B
poe(mus, fade(tr(14.285 - D, 15.4), .03, 1.0), 0, 1.5); poe(mus, fade(tr(147.55 - 36 * B - .03, 155), .03, 1.6), D - .03)
ab = sosfilt(butter(4, 380, 'low', fs=SR, output='sos'), mus, axis=0); k = env([(0, 0), (10.7, 0), (11, .85), (11.93, .85), (12, 0), (43.9, 0), (44.3, .8), (47.2, .8), (47.95, 0), (60, 0)]); mus = mus * (1 - k) + ab * k * .9
ef = np.zeros((N, 2)); hits = []; usados = []
def s(nome, b, g, fim=1.2, ini=None):
    """encaixa o pico do efeito na batida b; sempre com fade de entrada e saída"""
    c = [x for x in glob.glob(BANCO + '/**/*.*', recursive=True) if os.path.basename(x).startswith(nome)]; assert c, nome; c = min(c, key=len)
    x = le(c, 0, 14); e = np.array([np.sqrt(np.mean(x[i:i + 480] ** 2)) for i in range(0, max(1, len(x) - 480), 480)]); p = int(e.argmax()) * 480; i0 = int(np.argmax(e > e.max() * .02)) * 480
    if ini is not None: i0 = max(i0, p - int(ini * SR))
    x = x[i0:]; p -= i0; x = x[:p + int(fim * SR)]; x = x / (np.abs(x).max() + 1e-9); poe(ef, fade(x, .3 if ini and ini > 1 else .012, min(.9, fim * .7)), b * B - p / SR, g); usados.append(os.path.basename(c))
def imp(b, nome, g, fim=1.8): s(nome, b, g, fim, .2); hits.append((b * B, g))
# abertura: rostos saindo do preto
imp(.12, 'Cinematic Impacto6', .85, 3.0); s('Riser Fantasma Longo', 2.9, .22, .3, 2.); imp(3.05, 'Impacto Hit3', .5, 1.6); imp(5.05, 'Impacto Hit5', .5, 1.4); imp(6.55, 'Impacto Hit3', .55, 1.4)
imp(8, 'Impacto Hit6', .6, 1.4)
for b, n in ((9, 'Whoosh Swipe12'), (9.5, 'Whoosh Swipe9'), (10, 'Whoosh Swipe13'), (10.75, 'Whoosh Abafado Grave')): s(n, b, .42, .6, .5)
s('Riser_Trailer5', 11.95, .55, .12, 2.6)
# o chute abre a pancadaria
imp(12, 'Cinematic Impacto7', 1., 2.6); imp(12, 'Explosão', .5, 2.2); s('Whoosh Médio', 12.9, .45, 1., .6)
W_ = [(15, 'Whoosh Hit2', .5), (20, 'Whoosh Fino2', .45), (23, 'Whoosh Swipe10', .4), (27.5, 'Whoosh Metal Curto', .4), (29, 'Whoosh Hit', .5), (32, 'Whoosh Fino5', .45), (33, 'Whoosh Swipe2', .45), (36.75, 'Whoosh Fino7', .45), (38.75, 'Whoosh Swipe8', .4), (39.5, 'Whoosh Swipe5', .4)]
for b, n, g in W_: s(n, b, g, .7, .45)
imp(15.1, 'Impacto Curto', .5, .8)                                                     # bola na rede
imp(16.5, 'Hit Orquestra Épico', .6, 2.0); imp(18.5, 'Impacto Grave', .75, 1.8); imp(21.55, 'Impacto Curto', .55, .9); s('Impacto Hit2', 22.6, .45, .9, .15)
imp(24, 'Cinematic Impacto8', .7, 1.8); imp(26, 'Impacto Hit4', .6, 1.4); imp(30.1, 'Impacto Curto', .5, .8); imp(31, 'Cinematic Impacto5', .65, 1.6); imp(34.5, 'Impacto Hit6', .6, 1.2); imp(35.5, 'Impacto Hit3', .6, 1.2); imp(37.75, 'Cinematic Hit', .6, 1.4)
for j, b in enumerate((40.25, 40.75, 41.25, 41.75, 42.25, 42.6, 43, 43.5)): imp(b, ('Impacto Curto', 'Impacto Hit5')[j % 2], .38 + .03 * j, .5); s(('Whoosh Swipe12', 'Whoosh Fino8', 'Whoosh Swipe13', 'Whoosh Fino4')[j % 4], b, .28, .3, .25)
# respiro e arte final
imp(44, 'Impacto Épico', .8, 2.4); s('Riser_Trailer3', 47.95, .6, .12, 3.0)
imp(48, 'Cinematic Impacto2', 1., 4.6); imp(48, 'Explosão', .45, 3.5); s('Impacto Hit4', 48.55, .4, 1.4, .15); s('Whoosh Gelo2', 49.6, .22, .8, .4)
# torcida real (jogo do Al Hilal) por baixo de tudo, subindo nos gritos
C = le(T + '/v/ain.mp4', 5, 36); C = C / (np.abs(C).max() + 1e-9); L = np.zeros((N, 2)); poe(L, fade(C[:int(27 * SR)], .8, 1.), 0); G = le(glob.glob(BANCO + '/**/Grito Publico_*', recursive=True)[0], 2, 8); G /= np.abs(G).max()
ef += L * env([(0, .10), (8, .30), (11, .12), (12, .5), (44, .55), (44.4, .15), (47.9, .3), (48.3, .35), (51, 0), (60, 0)])
for b, d, g in ((12.2, 2.2, .3), (16.4, 2.4, .35), (22.3, 2.4, .35), (30.1, 1.8, .3), (39.5, 2.4, .35), (48, 2.8, .3)): poe(ef, fade(G[:int(d * SR)], .15, .9), b * B, g)
d = np.ones(N)                                                                               # a trilha abre espaço em cada golpe
for t, v in hits: i = max(0, int(t * SR)); n = int(.26 * SR); e = 1 - .36 * min(1, v) * (1 - np.linspace(0, 1, n)) ** 1.5; q = d[i:i + n]; d[i:i + n] = np.minimum(q, e[:len(q)])
mix = mus * d[:, None] * .82 + ef * .50; mix = fade(np.tanh(mix * 1.05), .002, .5)
w = wave.open(T + '/mix2.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32000).astype('<i2').tobytes()); w.close()
db = lambda x: ' '.join('%.0f' % (20 * np.log10(np.sqrt(np.mean(x[i:i + SR // 2] ** 2)) + 1e-6)) for i in range(0, N, SR // 2))
print('trilha', db(mus * d[:, None] * .82)); print('efeitos', db(ef * .5)); print('dur', DUR); print(sorted(set(usados)))
