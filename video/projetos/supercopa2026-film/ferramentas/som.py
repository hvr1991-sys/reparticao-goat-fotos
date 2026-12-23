"""Trilha + efeitos do banco do dono -> assets/music/mix.wav (48 kHz estéreo, -14 LUFS)."""
import subprocess, glob, os, unicodedata, numpy as np
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SFX = os.path.join(AQUI, '../../sfx'); SR = 48000; DUR = 34.4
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
# --- trilha: introdução (4,40 s) e, na mesma batida, o trecho do "drop" (27,36 s da música = 12,94 s do vídeo)
M = AQUI + '/assets/music/five-armies.mp3'
por(fades(ler(M, 4.40, 9.84), .02, .06), 0, -3)
b = fades(ler(M, 24.20, DUR - 9.78), .06, 2.6); t = np.arange(len(b)) / SR + 9.78
b *= np.interp(t, [0, 12.35, 12.60, 12.90, 12.93, 99], [1, 1, .06, .06, 1, 1])[:, None]
por(b, 9.78, -2)
# --- batidas grandes
for n, t, g, d in [('Cinematic Impacto4', .36, -5, 3), ('Impacto Grave', 3.70, -6, 3.4), ('Cinematic Impacto6', 6.68, -6, 2.6), ('Reverb Subgrave Longo', 9.80, -8, 2.7),
                   ('Cinematic Impacto2', 11.40, -9, 1.1), ('Impacto Épico', 12.94, -2, 4), ('Reverb Subgrave Longo', 12.94, -5, 4), ('Cinematic Impacto4', 16.13, -6, 2.5),
                   ('Cinematic Impacto6', 19.27, -5, 2.2), ('Impacto Hit2', 20.31, -7, 1.6), ('Impacto Hit4', 21.36, -5, 2), ('Cinematic Impacto2', 22.40, -6, 2.4),
                   ('Impacto Grave', 25.59, -3, 3.4), ('Impacto Épico', 29.80, -1, 4.6), ('Reverb Subgrave Longo', 29.80, -4, 4.6)]:
    sfx(n, t, g, d, 'ataque')
# --- subidas
sfx('Riser Reverso', 3.62, -9, .5); sfx('Riser Épico Vozes', 6.60, -9, .6)
sfx('Riser_Curto_Cinemático2', 12.45, -6, .45, fo=.3); sfx('Riser Reverso', 19.2, -10, .5); sfx('Riser Reverso', 25.5, -8, .5); sfx('Riser_Trailer2', 29.6, -6, .5, fo=.25)
# --- cortes secundários
for i, t in enumerate([2.05, 7.75, 8.80, 14.60, 17.90, 18.58, 23.45, 24.50]):
    sfx(['Whoosh Fino', 'Whoosh Curto', 'Whoosh Fino3', 'Whoosh Abafado Grave', 'Whoosh Fino5', 'Whoosh Curto2'][i % 6], t + .03, -11, .7)
for i in range(7): sfx('Whoosh Fino%s' % (i + 2), 27.60 + .27 * i + .02, -10 + i * .5, .3)
for t in (31.37, 32.0): sfx('Whoosh Fino2', t, -14, .6)
# --- coração e torcida
sfx('Batida Coração Lento', 0.0, -9, 3.6, 'inicio', 0, .05, .6); sfx('Batida Coração Lento', 9.8, -6, 2.9, 'inicio', 0, .05, .3)
sfx('Grito Publico', 6.6, -17, 3.3, 'inicio', 20, .3, .6); sfx('Grito Publico', 12.94, -11, 6.5, 'inicio', 40, .03, 1.2)
sfx('Gritos Comemorando', 16.2, -15, 3, 'inicio', 1, .3, 1); sfx('Grito Publico', 22.3, -10, 3.4, 'inicio', 70, .25, .8); sfx('Grito Publico', 29.8, -16, 4.5, 'inicio', 90, .05, 2.5)
mix = np.tanh(mix * .85) / .95
tmp = AQUI + '/assets/music/_t.f32'; mix.astype('f4').tofile(tmp); E = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', tmp]
import json
r = subprocess.run(['ffmpeg', *E, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=20:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1]); g = -14 - float(j['input_i']); print(j['input_i'], j['input_tp'], j['input_lra'], 'ganho', g)
subprocess.run(['ffmpeg', '-v', 'error', '-y', *E, '-af', f'volume={g}dB,alimiter=limit=0.86:level=0:attack=3:release=80', '-ar', '48000', '-c:a', 'pcm_s16le', AQUI + '/assets/music/mix.wav'], check=True); os.remove(tmp)
print(subprocess.run(['ffmpeg', '-i', AQUI + '/assets/music/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-420:])
