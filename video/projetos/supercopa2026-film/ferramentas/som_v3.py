"""v3 (ajuste 2): trilha + efeitos (banco do dono), com ou sem narração, 48 kHz, -14 LUFS.
Uso: python3 som_v3.py -> assets/music/mix.wav (sem narração); python3 som_v3.py narr -> assets/music/mix-narracao.wav (usa assets/voz/*.wav e ferramentas/narracao.json)."""
import subprocess, glob, os, sys, json, unicodedata, numpy as np
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SFX = os.path.join(AQUI, '../../sfx'); SR = 48000; DUR = 33.6; NARR = "narr" in sys.argv; SAI = AQUI + ("/assets/music/mix-narracao.wav" if NARR else "/assets/music/mix.wav")
B = lambda n: n * .526
N = int(DUR * SR); mix = np.zeros((N, 2), 'f4')
nfc = lambda s: unicodedata.normalize('NFC', s)
ARQ = {nfc(os.path.basename(f)): f for f in glob.glob(SFX + '/**/*.mp3', recursive=True)}
def ler(f, a=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).copy()
def fades(x, i, o):
    i, o = int(i * SR), int(o * SR); r = lambda n: np.sin(np.linspace(0, np.pi / 2, n))[:, None]
    if i: x[:i] *= r(i)
    if o: x[-o:] *= r(o)[::-1]
    return x
def por(x, t, g):
    a = int(t * SR)
    if a < 0: x = x[-a:]; a = 0
    x = x[:max(0, N - a)]; mix[a:a + len(x)] += x * 10 ** (g / 20)
def sfx(nome, t, db, dur=3, ref='pico', ini=0, fi=.01, fo=None):
    """ref pico/ataque: o ponto mais forte (ou o primeiro ataque) cai em t; ref inicio: o arquivo começa em t. db = pico final."""
    f = [v for k, v in ARQ.items() if k in (nfc(nome) + '_byEditorPro.mp3', nfc(nome) + '_ByEditorPro.mp3', nfc(nome) + '.mp3')]
    assert f, nome
    x = ler(f[0], ini, 12 if ref != 'inicio' else dur + 1); m = abs(x).max(1); pk = m.max()
    p = 0 if ref == 'inicio' else (int(m.argmax()) if ref == 'pico' else int((m > .35 * pk).argmax()))
    x = x[:min(len(x), p + int(dur * SR))]
    por(fades(x / pk, fi, fo or min(1.2, dur * .6)), t - p / SR, db)
# --- trilha na batida: entra 17 batidas antes do "drop" (27,375 s da música) e volta a ele no encerramento
M = AQUI + '/assets/music/five-armies.mp3'; D0 = 27.375
por(fades(ler(M, D0 - B(17), B(46) + .05), .02, .08), 0, -2)
por(fades(ler(M, D0 - .05, DUR - B(46) + .05), .05, 2.8), B(46) - .05, -1.5)
t = np.arange(N) / SR
mix *= np.interp(t, [0, B(16.4), B(16.7), B(17) - .02, B(17), B(27), B(27) + .1, B(28.6), B(29) - .02, B(29), 99], [1, 1, .15, .1, 1, 1, .35, .3, .1, 1, 1])[:, None]
# --- batidas grandes
for n, t0, g, d in [('Cinematic Impacto4', 0, -7, 1.6), ('Impacto Hit4', 3, -5, 1.6), ('Impacto Grave', 6, -7, 2.4), ('Cinematic Impacto6', 8, -9, 1.8), ('Impacto Hit2', 9.5, -10, 1.2),
                    ('Cinematic Impacto2', 12, -8, 1.6), ('Impacto Hit3', 14, -7, 1.2), ('Reverb Subgrave Longo', 15, -9, 1.2), ('Impacto Épico', 17, -2, 4), ('Reverb Subgrave Longo', 17, -5, 3.4),
                    ('Impacto Hit5', 19, -9, 1.4), ('Cinematic Impacto7', 23.5, -6, 2), ('Reverb Subgrave Longo', 27, -8, 1.6), ('Impacto Épico', 29, -3, 3), ('Cinematic Impacto5', 33.5, -4, 2),
                    ('Impacto Grave', 36, -7, 1.6), ('Impacto Hit4', 37, -8, 1.4), ('Cinematic Impacto6', 39, -5, 2.4), ('Impacto Hit2', 42, -9, .9), ('Impacto Hit6', 43.5, -8, .9), ('Impacto Hit2', 44, -9, .9),
                    ('Cinematic Impacto', 46, -4, 1.4), ('Impacto Hit4', 47, -5, 1.4), ('Impacto Hit3', 48.5, -6, 1.2), ('Impacto Hit6', 49.5, -8, 1), ('Impacto Épico', 51, -1, 4.6), ('Reverb Subgrave Longo', 51, -4, 4.6), ('Impacto Hit', 52.5, -10, 1.4), ('Impacto Hit5', 54, -11, 1.4), ('Cinematic Impacto2', 55.5, -8, 2)]:
    sfx(n, B(t0), g, d, 'ataque')
# --- subidas
sfx('Riser Reverso', B(8) - .05, -11, .4); sfx('Riser_Curto_Cinemático2', B(17) - .12, -6, .4, fo=.25); sfx('Riser Reverso', B(29) - .05, -8, .4)
sfx('Riser Épico Vozes', B(39) - .05, -10, .5); sfx('Riser_Trailer2', B(51) - .1, -6, .4, fo=.2)
# --- um whoosh por corte / entrada de texto, alternando
W = ['Whoosh Fino', 'Whoosh Curto', 'Whoosh Fino3', 'Whoosh Abafado Grave', 'Whoosh Fino5', 'Whoosh Curto2', 'Whoosh Fino2']
for i, n in enumerate([1, 2, 3.9, 5, 7, 8.1, 9.1, 11, 13.4, 14.7, 16, 16.7, 20, 24.7, 25.15, 26, 26.7, 30, 31, 32, 33, 34.5, 35.7, 37.4, 37.8, 38.2, 38.6, 39.4, 41.7, 42.1, 44.1, 46.1, 48.2, 49.5, 50, 50.5, 54]): sfx(W[i % 7], B(n) + .03, -12, .6)
# --- letras girando e placares (20 e 991)
for n in (.2, 6.1, 17.3, 40.5): sfx('Whoosh Fino6', B(n) + .12, -15, .5)
for t0, d, n in ((B(12) + .05, .6, 10), (B(21) + .1, 1.15, 18)):
    for i in range(n): sfx('Futurista Click%s' % ['', '2', '4', '5'][i % 4], t0 + d * (i / n) ** 1.3, -19, .2, 'ataque')
# --- coração e torcida
sfx('Batida Coração Lento', B(15), -5, 1.0, 'inicio', 0, .03, .15); sfx('Batida Coração Lento', B(27), -5, 1.0, 'inicio', 0, .03, .2)
sfx('Grito Publico', B(3), -13, 1.6, 'inicio', 20, .05, .8); sfx('Gritos Comemorando', B(12.6), -14, 1.6, 'inicio', 1, .1, .6)
sfx('Grito Publico', B(17), -12, 5.2, 'inicio', 40, .03, 1.2); sfx('Grito Publico', B(29), -13, 3, 'inicio', 70, .05, .8); sfx('Grito Publico', B(36), -11, 3.4, 'inicio', 90, .1, .8); sfx('Gritos Comemorando', B(46), -14, 2.4, 'inicio', 3, .05, .8); sfx('Grito Publico', B(51), -14, 5, 'inicio', 55, .05, 2.5)
if NARR:
    voz = np.zeros_like(mix); fundo = mix.copy(); mix = voz
    for f, t0 in json.load(open(AQUI + '/ferramentas/narracao.json')): por(ler(f'{AQUI}/assets/voz/{f}.wav'), t0, 0)
    e = np.abs(voz).max(1); h = 480; m = e[:len(e) // h * h].reshape(-1, h).max(1) > .03
    a = np.zeros(len(m)); v = 0.
    for i in range(len(m)):   # abaixa rápido (~60 ms, com 80 ms de antecedência) e volta em ~350 ms
        alvo = m[i:i + 9].any(); v += (alvo - v) * (.3 if alvo else .045); a[i] = v
    g = 10 ** (-10.5 * np.interp(np.arange(len(mix)), np.arange(len(a)) * h, a) / 20)
    mix = fundo * g[:, None] + voz * .95
mix = np.tanh(mix * .85) / .95
tmp = SAI + '.f32'; mix.astype('f4').tofile(tmp); E = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp]
import json
r = subprocess.run(['ffmpeg', *E, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=20:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); g = -14 - float(j['input_i']); print(j['input_i'], j['input_tp'], j['input_lra'], 'ganho', g)
subprocess.run(['ffmpeg', '-v', 'error', '-y', *E, '-af', f'volume={g}dB,alimiter=limit=0.86:level=0:attack=3:release=80', '-ar', '48000', '-c:a', 'pcm_s16le', SAI], check=True); os.remove(tmp)
print(subprocess.run(['ffmpeg', '-i', SAI, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-420:])
