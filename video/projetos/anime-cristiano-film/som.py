"""Trilha (corte do vazio 26-30 s da música) + efeitos -> som.wav em -14 LUFS"""
import subprocess, csv, os, numpy as np
SR = 48000; DUR = 50.0; V = '../../'
cat = {r[1]: r[3] for r in csv.reader(open(V + 'sfx-catalogo.tsv', encoding='utf8'), delimiter='\t') if len(r) > 3}
def ler(p, ini=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(ini)] + (['-t', str(d)] if d else []) + ['-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(a, e, s):
    e, s = int(e * SR), int(s * SR)
    if e: a[:e] *= np.linspace(0, 1, e)[:, None]
    if s: a[-s:] *= np.linspace(1, 0, s)[:, None] ** 1.5
    return a
mix = np.zeros((int(DUR * SR), 2), np.float32)
m = ler('assets/trilha.mp3'); a, b = m[:int(26.5 * SR)], m[int(29.5 * SR) + int(.5 * SR):]    # o golpe de 32,0 s cai em 28,0
a = fade(a, 0, .5); b = fade(b, .5, 0); mus = np.zeros_like(mix)
def soma(dst, x, t):
    i = int(round(t * SR)); n = min(len(x), len(dst) - i); dst[i:i + n] += x[:n]
soma(mus, a, 0); soma(mus, b, 26.0); mus[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
# (efeito, instante do pico no vídeo, pico no arquivo, início no arquivo, duração, volume de pico)
S = [('Impacto Hit4', .08, .1, 0, 1.8, .55), ('Whoosh Swipe5', .8, .4, .15, .7, .40), ('Whoosh Swipe10', 1.45, .2, .05, .4, .22),
 ('Tv Ligando Grave', 4.35, .6, .2, 1.3, .22), ('Whoosh Fogo', 5.05, .5, .1, 1.4, .60), ('Whoosh Swipe8', 5.9, .5, .2, .9, .35), ('Impacto Curto', 6.95, .4, .1, 2.0, .55),
 ('Whoosh Hit2', 8.0, .7, .1, 2.6, .55), ('Passos em Paralelepípedo', 8.9, .6, .3, 1.7, .22), ('Whoosh Mágico2', 9.45, .3, 0, 1.1, .42), ('Whoosh Swipe9', 10.3, .1, 0, .4, .25),
 ('Whoosh Swipe8', 12, .5, .2, .9, .50), ('Whoosh Swipe5', 13.5, .4, .15, .7, .50), ('Whoosh Metal Curto', 16, .5, .2, 1.0, .40), ('Whoosh Swipe5', 17.5, .4, .15, .7, .50), ('Whoosh Swipe8', 18.75, .5, .2, .9, .50),
 ('Passos Fortes Rapidos', 13.0, 1.5, .5, 9.0, .16), ('Whoosh Médio', 22.5, 2.8, 1.8, 1.9, .55), ('Fogo Impacto', 22.85, .3, .1, .6, .55),
 ('Impacto Épico', 24.08, .3, 0, 2.6, .60), ('Gritos Comemorando2', 24.9, 2.4, 1.2, 3.6, .34), ('Digital Camera3', 26.05, 1.3, .85, .7, .45),
 ('Cinematic Impacto5', 28.0, .1, 0, 2.2, .60), ('Papel Amassado Forte', 30.55, .2, 0, 1.5, .55), ('Whoosh Swipe10', 32.05, .2, .05, .4, .5), ('Impacto Hit6', 32.12, 1.1, .8, 1.6, .30),
 ('Risada Aplauso', 33.3, 1.0, 0, 3.2, .14), ('Whoosh Swipe2', 35.9, .6, .1, 1.3, .5), ('Whoosh Vibrante', 36.7, .8, .1, 1.9, .30), ('Whoosh Swipe8', 38.25, .5, .2, .9, .45),
 ('Gritos Comemorando', 39.4, 1.2, 0, 3.6, .22), ('Riser Whoosh Perfeito', 41.95, 3.0, 1.0, 2.8, .45), ('Cinematic Impacto5', 42.02, .1, 0, 1.8, .60), ('Whoosh Swipe9', 42.35, .1, 0, .4, .35),
 ('Impacto Hit4', 44.02, .1, 0, 1.8, .60), ('Whoosh Swipe9', 44.35, .1, 0, .4, .35), ('Whoosh Swipe5', 46.1, .4, .15, .7, .4), ('Impacto Épico', 46.12, .3, 0, 3.2, .55), ('Whoosh Swipe10', 46.95, .2, .05, .4, .25)]
fx = np.zeros_like(mix)
for n, t, pk, ini, d, g in S:
    x = ler(V + 'sfx/' + cat[n], ini, d); x = fade(x, .02, min(.45, len(x) / SR * .4)); mx = np.abs(x).max()
    if n.startswith('Whoosh'): pk = np.abs(x).max(1).argmax() / SR + ini      # pico medido cai na batida
    soma(fx, x / mx * g, max(0, t - (pk - ini)))
mix = mus * 1.0 + fx * .8
open('som.f32', 'wb').write(mix.astype(np.float32).tobytes())
E = f'ffmpeg -hide_banner -y -f f32le -ar {SR} -ac 2 -i som.f32 -af '
import json, re
o = subprocess.run((E + 'alimiter=limit=0.9:level=0,loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json -f null -').split(), capture_output=True, text=True).stderr
j = json.loads(o[o.rindex('{'):]); print(j['input_i'], j['input_tp'])
g = -14 - float(j['input_i'])
subprocess.run((E + f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=2:release=60 -c:a pcm_s16le som.wav').split(), check=True, capture_output=True); os.remove('som.f32')
o = subprocess.run('ffmpeg -hide_banner -i som.wav -af ebur128=peak=true -f null -'.split(), capture_output=True, text=True).stderr; print(o[o.rindex('Summary'):])
