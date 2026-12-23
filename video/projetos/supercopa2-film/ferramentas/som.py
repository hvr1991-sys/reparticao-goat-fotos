"""Mix da Chamada Supercopa 2 (só trilha, torcida e efeitos). Uso: python3 som.py <epical-drums-04.mp3> <pasta dos vídeos> <saida.wav>"""
import subprocess, sys, os, numpy as np
MUS, SRC, OUT = sys.argv[1:4]; SR = 44100; B = .48; DUR = 47.8; N = int(DUR * SR)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')); FX = RAIZ + '/video/sfx/'
def le(f, ss=0, t=None, af='anull'):
    c = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', f, '-vn', '-af', af, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).copy()
def fade(x, i=.01, o=.05):
    a, b = int(i * SR), int(o * SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= (np.linspace(1, 0, b) ** 1.5)[:, None]; return x
mix = np.zeros((N, 2), 'f4')
def poe(x, t, db=0):
    i = int(t * SR); g = 10 ** (db / 20)
    if i < 0: x = x[-i:]; i = 0
    x = x[:N - i]; mix[i:i + len(x)] += x * g
def env(n, pts): return (10 ** (np.interp(np.arange(n) / SR, *zip(*pts)) / 20))[:, None].astype('f4')
def fx(nome, t, db, pico, ini=0, dur=None, fo=.4, af='anull', fi=.01):   # o pico do efeito cai no instante t
    import glob
    f = [g for g in glob.glob(FX + '*/*') if nome in g][0]; x = le(f, ini, dur, af); poe(fade(x, fi, min(fo, len(x) / SR / 2)), t - (pico - ini), db)
# trilha: "Epical Drums 04" (Mixkit), 125 bpm, batida em k*0,48 s
intro = le(MUS, 112 * B, 28 * B + .5); grave = le(MUS, 112 * B, 28 * B + .5, 'lowpass=f=420,lowpass=f=420')
m = np.interp(np.arange(len(intro)) / SR, [0, 3, 13], [0, .15, 1])[:, None].astype('f4'); x = grave * (1 - m) * 1.5 + intro * m
poe(fade(x * env(len(x), [(0, -4), (9, -3), (13.4, 1)]), .05, .5), 0)
poe(fade(le(MUS, 144 * B - .02, 56 * B + .04), .02, .03), 15.36 - .02)
poe(fade(le(MUS, 224 * B - .02), .02, 1.2), 42.24 - .02)
# torcida de verdade (gravações de torcedores, sem narração)
t1 = 'highpass=f=140,lowpass=f=6500'
r = le(f'{SRC}/entra.mp4', 4, 30, t1); r /= np.sqrt((r ** 2).mean()); f = le(f'{SRC}/fahli.mp4', 2, 30, t1); f /= np.sqrt((f ** 2).mean())
poe(fade(r[:int(13.6 * SR)] * env(int(13.6 * SR), [(0, -44), (3.4, -40), (6, -30), (13.5, -29)]), .8, .35), 0)
poe(fade(f[:int(9 * SR)] * env(int(9 * SR), [(0, -50), (1.5, -32), (3.5, -34), (9, -36)]), .8, .5), 4.6)
for t, d, g in [(15.36, 2.6, -27), (28.8, 2.2, -23), (32.16, 2.0, -24), (34.56, 3.0, -22), (39.36, 1.9, -23)]:
    n = int(d * SR); k = int((t % 17) * SR) % (len(r) - n); poe(fade(r[k:k + n] + .6 * f[k // 2:k // 2 + n], .12, d * .6), t - .08, g)
# efeitos
fx('Impacto Grave', .08, -5, .10, dur=5, fo=2.5)
fx('Cinematic Impacto6', 3.36, -14, .55, dur=4, fo=2); fx('Whoosh Abafado Grave', 1.44, -15, 2.0, .9, 2.4)
fx('Whoosh_Abafado', 6.72, -17, 1.35); fx('Impacto Hit4', 12.0, -12, .25, dur=3, fo=1.5)
fx('Reverb Subgrave Longo', 13.44, -7, .05, dur=1.9, fo=1.0)
for t in (13.92, 14.40, 14.88): fx('HUD Boom_', t, -9, .15, dur=.9, af='lowpass=f=120'); fx('HUD Boom_', t + .17, -13, .15, dur=.9, af='lowpass=f=120')
fx('Respiro Masculino Forte', 14.95, -10, 3.95, 3.2, 1.5, fo=.3, fi=.1)
fx('Whoosh Reverso', 15.22, -6, .45, dur=.62, fo=.1)
fx('Explosão', 15.36, -8, 1.2, .6, 4, fo=2.5); fx('Cinematic Impacto3', 15.36, -6, .25, dur=4, fo=2)
sw = [('Whoosh Swipe10', 0), ('Whoosh Swipe5', 0), ('Whoosh Fino3', 0), ('Whoosh Swipe13', 0), ('Whoosh Fino6', 0), ('Whoosh Swipe9', 0), ('Whoosh Fino8', 0), ('Whoosh Swipe7', 0)]
def pico(nome):
    import glob
    x = le([g for g in glob.glob(FX + '*/*') if nome + '_' in g][0]); return int(np.convolve((x ** 2).mean(1), np.ones(800), 'same').argmax()) / SR
for j, k in enumerate([36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 58, 62, 69, 77, 84]):
    n = sw[j % len(sw)][0]; fx(n + '_', k * B, -15, pico(n), fo=.15)
for k, n, p in [(56, 'Impacto Curto2', .85), (60, 'Cinematic Impacto4', .20), (67, 'Impacto Hit2', .20), (72, 'Impacto Distorcido2', .25), (82, 'Cinematic Impacto5', .55), (85, 'Impacto Curto_', .45)]:
    fx(n, k * B, -11, p, dur=3, fo=1.6)
fx('Riser_Trailer_', 42.24, -11, 4.30, 1.6, 2.9, fo=.15, fi=.5)
fx('Whoosh Hit2', 42.24, -10, .75, dur=2.5, fo=1.2); fx('Whoosh Hit3', 42.72, -10, .8, dur=2.5, fo=1.2)
fx('Hit Orquestra Épico', 43.2, -5, 1.1, .5, 5, fo=2.5); fx('Cinematic Impacto_', 43.2, -8, 1.2, .8, 4.5, fo=2.5)
fx('Whoosh Fino5_', 43.62, -19, pico('Whoosh Fino5')); fx('Whoosh Fino_', 44.0, -19, pico('Whoosh Fino'))
b = int(.9 * SR); mix[-b:] *= np.linspace(1, 0, b)[:, None]
bruto = OUT + '.f32'; mix.astype('f4').tofile(bruto); ent = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', bruto]
import json
pre = 'alimiter=limit=.89:level=0:attack=3:release=60'
g = 0
for _ in range(3):   # ganho + limitador até -14 LUFS
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *ent, '-af', f'volume={g}dB,{pre},loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(e[e.rindex('{'):]); print(round(g, 2), j['input_i'], j['input_tp']); g += -14 - float(j['input_i'])
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ent, '-af', f'volume={g}dB,{pre}', '-ar', '48000', OUT], check=True); os.remove(bruto)
