"""v5 (ajuste 5): silêncio e graves na abertura, trilha crescendo até a virada do Cristiano, título e explosão no logo; (banco do dono), com ou sem narração, 48 kHz, -14 LUFS.
Uso: python3 som_v5.py -> assets/music/mix.wav (sem narração); python3 som_v5.py narr -> assets/music/mix-narracao.wav (usa assets/voz/*.wav e ferramentas/narracao.json)."""
import subprocess, glob, os, sys, json, unicodedata, numpy as np
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SFX = os.path.join(AQUI, '../../sfx'); SR = 48000; DUR = 43.1; NARR = "narr" in sys.argv; SAI = AQUI + ("/assets/music/mix-narracao.wav" if NARR else "/assets/music/mix.wav")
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
# --- trilha: 17 batidas de subida antes do "drop" (27,375 s da música) na entrada do Cristiano (b28); volta a ele no título (b58)
M = AQUI + '/assets/music/five-armies.mp3'; D0 = 27.375
por(fades(ler(M, D0 - B(17), B(47) + .08), 1.6, .1), B(11), -2)
por(fades(ler(M, D0 - .06, DUR - B(58) + .06), .06, 3.2), B(58) - .06, -1)
t = np.arange(N) / SR
mix *= np.interp(t, [0, B(11), B(18.8), B(19.2), B(25), B(25.4), B(28) - .03, B(28), B(39.9), B(40.2), B(43.8), B(44), B(52), B(52.6), B(57.4), B(58) - .02, B(58), 99], [.5, .5, .55, .75, .9, .22, .12, 1, 1, .22, .3, 1, 1, .5, .6, .15, 1, 1])[:, None]
# --- clima da abertura e dos momentos de preto
sfx('Suspense Grave', 0, -13, 9.5, 'inicio', 0, .05, 3); sfx('Reverb Envolvente e Grave', B(16), -15, 3.2, 'inicio', 0, .3, 1.2); sfx('Reverb Grave Expandido', B(52), -13, 4, 'inicio', 0, .2, 1.5)
for a in (25.4, 40.2): sfx('Batida Coração Lento', B(a), -5, 1.35 if a < 30 else 1.9, 'inicio', 0, .03, .25)
# --- graves nas entradas de rosto e nas viradas
for n, b0, g, d in [('Cinematic Impacto4', 0, -5, 2.4), ('Impacto Grave', 2.6, -8, 2.2), ('Cinematic Impacto7', 8, -9, 2), ('Reverb Subgrave Longo', 12.3, -9, 1.8), ('Cinematic Impacto2', 19.1, -11, 2), ('Reverb Subgrave Longo', 25.4, -9, 1.3), ('Impacto Épico', 28, -3, 4), ('Reverb Subgrave Longo', 28, -7, 3),
                    ('Cinematic Impacto6', 33.3, -7, 2.4), ('Impacto Grave', 40.1, -8, 2), ('Impacto Grave', 42, -9, 1.6), ('Impacto Épico', 44, -5, 3), ('Cinematic Impacto', 49.6, -9, 2), ('Impacto Grave', 52, -8, 2.6), ('Impacto Épico', 58, -3, 4), ('Impacto Grave', 59, -8, 2.4), ('Impacto Épico', 69, -1, 5), ('Reverb Subgrave Longo', 69, -5, 4.6)]:
    sfx(n, B(b0), g, d, 'ataque')
# --- subidas
sfx('Riser Reverso', B(28) - .06, -9, .4); sfx('Riser_Curto_Cinemático2', B(44) - .08, -10, .3, fo=.2); sfx('Riser Épico Vozes', B(58) - .06, -11, .5); sfx('Riser_Trailer2', B(69) - .08, -8, .4, fo=.2)
# --- feixes de luz por baixo dos cartões
for i, a in enumerate([5.6, 19.6, 33.6, 62.2]): sfx(['Reverb Brilho', 'Reverb Brilhante e Curto'][i % 2], B(a), -19, 1.7, 'inicio', 0, .15, .9)
for a in (16.1, 16.8, 17.5): sfx('Reverb Espacial Agudo', B(a), -24, .9, 'inicio', 0, .1, .5)
# --- cometas dando a volta na tela
for a, g in [(64.4, -9), (66, -11), (67.6, -9)]: sfx('Whoosh Abafado Grave', B(a), g, 1.0)
sfx('Reverb Brilho Contínuo', B(64), -17, 2.6, 'inicio', 0, .3, .8); sfx('Reverb Prolongado e Brilhante', B(69), -16, 4, 'inicio', 0, .1, 2)
# --- sopros finos nos reflexos dos cortes
W = ['Whoosh Fino', 'Whoosh Fino3', 'Whoosh Fino5', 'Whoosh Fino2']
for i, n in enumerate([8, 9.8, 11.6, 14.8, 21, 23.8, 29, 30.6, 32.2, 36, 37.4, 38.8, 44.6, 45.9, 46.5, 47.1, 47.7, 48.2, 48.7, 49.2]): sfx(W[i % 4], B(n) + .04, -17, .5)
# --- torcida
sfx('Grito Publico', B(8), -15, 2.2, 'inicio', 20, .3, .8); sfx('Gritos Comemorando', B(14), -14, 1.2, 'inicio', 1, .1, .5); sfx('Gritos Comemorando', B(23), -14, 1.3, 'inicio', 3, .1, .5)
sfx('Grito Publico', B(28), -11, 2.7, 'inicio', 40, .03, .7); sfx('Grito Publico', B(36), -11, 2.1, 'inicio', 55, .05, .5); sfx('Grito Publico', B(44), -11, 3, 'inicio', 70, .05, 1); sfx('Grito Publico', B(58), -14, 3.5, 'inicio', 90, .1, 1.4)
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
