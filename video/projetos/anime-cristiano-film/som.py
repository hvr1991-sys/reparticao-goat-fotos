"""Trilha (corte do vazio 26-30 s da música) + efeitos -> som.wav em -14 LUFS"""
import subprocess, csv, os, numpy as np
SR = 48000; DUR = 64.5; V = '../../'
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
m = ler('assets/trilha.mp3'); mus = np.zeros_like(mix)
def soma(dst, x, t):
    i = int(round(t * SR)); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), len(dst) - i); dst[i:i + n] += x[:n]
# trilha remontada nos compassos (120 BPM): (início no vídeo, início no arquivo, fim no arquivo)
for v, x0, x1 in [(0, 0, 26.5), (26, 30, 40), (36, 32, 40), (44, 36, 40), (48, 40, 48), (56, 44, 49), (61, 50, 54.5)]:
    e = .5 if v == 26 else .02 if v else 0      # emenda curtinha: entra 20 ms antes da batida
    soma(mus, fade(m[int((x0 - (.02 if v > 26 else 0)) * SR):int((x1 + .06) * SR)].copy(), e, .5 if v == 0 else 1. if v in (61,) else .08), v - (.02 if v > 26 else 0))
# (efeito, instante do pico no vídeo, pico no arquivo, início no arquivo, duração, volume de pico)
S = [('Impacto Hit4', .08, .1, 0, 1.8, .55), ('Whoosh Swipe5', .8, .4, .15, .7, .40), ('Whoosh Swipe10', 1.45, .2, .05, .4, .22),
 ('Tv Ligando Grave', 4.35, .6, .2, 1.3, .22), ('Whoosh Fogo', 5.05, .5, .1, 1.4, .45), ('Gritos Comemorando', 6.0, 1.2, 0, 2.6, .10), ('Whoosh Swipe9', 5.4, .1, 0, .4, .2), ('Whoosh Swipe10', 6.25, .2, .05, .4, .35), ('Whoosh Mágico2', 6.6, .3, 0, 1.1, .34), ('Whoosh Swipe2', 7.75, .6, .1, 1.3, .5),
 ('Whoosh Hit2', 8.0, .7, .1, 2.0, .55), ('Passos Fortes Rapidos', 9.1, 1.5, .5, 5.0, .16), ('Whoosh Swipe5', 9.5, .4, .15, .7, .45), ('Whoosh Swipe10', 10.5, .2, .05, .4, .45),
 ('Whoosh Médio', 12.5, 2.8, 1.8, 1.9, .42), ('Whoosh Swipe10', 16.5, .2, .05, .4, .45), ('Whoosh Swipe8', 11.5, .5, .2, .9, .50), ('Whoosh Swipe5', 13.5, .4, .15, .7, .50), ('Whoosh Metal Curto', 16, .5, .2, 1.0, .40), ('Whoosh Swipe5', 17.5, .4, .15, .7, .50), ('Whoosh Swipe8', 18.75, .5, .2, .9, .50),
 ('Passos Fortes Rapidos', 13.9, 1.5, .5, 7.1, .16), ('Whoosh Swipe9', 21.25, .1, 0, .4, .2),
 *[('Passos em Grama Seca', t, 2.8, 2.72, .3, g) for t, g in ((20.15, .24), (20.42, .24), (20.7, .27), (20.97, .27), (21.25, .30), (21.52, .30), (21.8, .34), (22.07, .36), (22.35, .40), (22.62, .44), (22.93, .55))],
 ('Whoosh Swipe8', 22.4, .5, .2, .9, .42), ('Whoosh Swipe10', 23.2, .2, .05, .4, .35), ('Impacto Curto', 23.3, .16, .1, .8, .75), ('Fogo Impacto', 23.33, .3, .1, .6, .35), ('Whoosh Swipe5', 23.75, .4, .15, .7, .5),
 ('Tecido Pano', 24.07, .57, .5, .9, .5), ('Whoosh Swipe8', 24.6, .5, .2, .9, .35), ('Whoosh Swipe9', 24.92, .1, 0, .4, .3),
 ('Impacto Épico', 24.08, .3, 0, 2.6, .60), ('Gritos Comemorando2', 25.2, 2.4, 1.2, 3.6, .34), ('Digital Camera3', 26.05, 1.3, .85, .7, .45),
 ('Cinematic Impacto5', 28.0, .1, 0, 2.2, .60), ('Papel Amassado Forte', 30.8, .2, 0, 1.5, .55), ('Whoosh Swipe10', 32.05, .2, .05, .4, .5), ('Impacto Hit6', 32.12, 1.1, .8, 1.6, .30),
 ('Risada Aplauso', 33.3, 1.0, 0, 3.2, .14), ('Whoosh Swipe2', 35.9, .6, .1, 1.3, .5), ('Whoosh Vibrante', 36.7, .8, .1, 1.9, .30), ('Whoosh Médio', 36.85, 2.8, 1.8, 1.9, .5),
 # mapa: whoosh do voo + impacto do pouso em cada país
 *[x for t in (38.5, 40, 41, 42, 43) for x in (('Whoosh Swipe8' if t != 41 else 'Whoosh Swipe5', t - .3, .5, .2 if t != 41 else .15, .8, .42), ('Impacto Curto', t, .4, .3, 1.2, .5))],
 ('Whoosh Hit2', 43.85, .7, .1, 1.6, .4), ('Cinematic Impacto5', 44.5, .1, 0, 1.8, .55), ('Whoosh Swipe2', 45.2, .6, .1, 1.3, .5), ('Whoosh Swipe9', 45.75, .1, 0, .4, .25),
 ('Whoosh Swipe5', 47.95, .4, .15, .7, .4), ('Whoosh Mágico2', 49.7, .3, 0, 1.1, .4), ('Whoosh Médio', 51.0, 2.8, 1.8, 1.9, .5),
 # final novo: rua, túnel, entrega da bola, 1000 no céu
 ('Passos em Paralelepípedo', 51.9, .8, .3, 2.6, .30), ('Whoosh Swipe9', 51.35, .1, 0, .4, .25), ('Risada Aplauso', 52.4, 1.0, 0, 2.2, .14),
 ('Whoosh Swipe8', 54, .5, .2, .9, .5), ('Passos Graves', 54.8, .8, .2, 3.4, .20), ('Impacto Hit4', 55.0, .1, 0, 1.8, .6), ('Gritos Comemorando2', 55.6, 2.4, 1.6, 2.6, .20),
 ('Impacto Hit4', 56.02, .1, 0, 1.8, .55), ('Whoosh Swipe9', 56.42, .1, 0, .4, .35), ('Whoosh Swipe2', 57.95, .6, .1, 1.3, .5),
 ('Whoosh Swipe9', 58.3, .1, 0, .4, .25), ('Whoosh Mágico2', 59.0, .3, 0, 1.1, .4), ('Whoosh Vibrante', 59.9, .8, .1, 1.5, .4), ('Whoosh Swipe5', 60.25, .4, .15, .7, .45),
 ('Impacto Curto', 60.5, .4, .3, 1.0, .5), ('Impacto Curto', 60.67, .4, .3, 1.0, .5), ('Impacto Curto', 60.84, .4, .3, 1.0, .55),
 ('Riser Whoosh Perfeito', 60.85, 3.0, 1.0, 2.8, .5), ('Impacto Épico', 61.0, .3, 0, 3.2, .75), ('Cinematic Impacto5', 61.02, .1, 0, 2.2, .55), ('Whoosh Swipe9', 61.55, .1, 0, .4, .25), ('Gritos Comemorando', 62.2, 1.2, 0, 3.4, .28)]
VOZES = [('br', 38.5, .16, dict(d=1.3)), ('pt', 40.0, .16, dict(d=1.1, pan=-.25)), ('ng', 41.0, .16, dict(d=1.1)), ('sa', 42.0, .16, dict(d=1.1, pan=.2)), ('jp', 43.0, .16, dict(tom=1.12, d=1.1, pan=.3)),
         ('ng', 44.5, .11, dict(tom=.97)), ('jp', 44.5, .11, dict(pan=-.4)), ('grupo', 44.52, .11, dict(pan=.4))]      # o SIIIU fica só no mapa; o final não repete
fx = np.zeros_like(mix)
for n, t, pk, ini, d, g in S:
    x = ler(V + 'sfx/' + cat[n], ini, d); x = fade(x, .02, min(.45, len(x) / SR * .4)); mx = np.abs(x).max()
    if n.startswith('Whoosh'): pk = np.abs(x).max(1).argmax() / SR + ini      # pico medido cai na batida
    soma(fx, x / mx * g, max(0, t - (pk - ini)))
def voz(n, t, g, tom=1., d=None, ini=None, pan=0.):
    """grito de SIIIU: ataque no instante t; tom > 1 = mais agudo; nunca cortado (fade no fim)"""
    x = ler(f'assets/siu/{n}.mp3', 0, None); e = np.abs(x).max(1); i = int(np.argmax(e > .18 * e.max())) if ini is None else int(ini * SR); x = x[max(0, i - 400):]
    if tom != 1: k = np.arange(0, len(x) - 1, tom); x = np.stack([np.interp(k, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
    if d: x = x[:int(d * SR)]
    x = fade(x.copy(), .008, min(.45, len(x) / SR * .35)); x = x / np.sqrt((x ** 2).mean()) * g; x *= [1 - max(0, pan), 1 + min(0, pan)]; soma(vz, x, t)
vz = np.zeros_like(mix)
for v in VOZES: voz(*v[:3], **v[3])
env = np.convolve(np.abs(vz).max(1)[::480], np.ones(12) / 12, 'same'); env = np.interp(np.arange(len(mix)), np.arange(len(env)) * 480, np.clip(env / .12, 0, 1))[:, None]
mix = (mus + fx * .8) * (1 - .45 * env) + vz      # trilha e efeitos abaixam só enquanto gritam
open('som.f32', 'wb').write(mix.astype(np.float32).tobytes())
E = f'ffmpeg -hide_banner -y -f f32le -ar {SR} -ac 2 -i som.f32 -af '
import json, re
o = subprocess.run((E + 'alimiter=limit=0.9:level=0,loudnorm=I=-14:TP=-1.2:LRA=14:print_format=json -f null -').split(), capture_output=True, text=True).stderr
j = json.loads(o[o.rindex('{'):]); print(j['input_i'], j['input_tp'])
g = -14 - float(j['input_i'])
subprocess.run((E + f'volume={g:.2f}dB,alimiter=limit=0.84:level=0:attack=2:release=60 -c:a pcm_s16le som.wav').split(), check=True, capture_output=True); os.remove('som.f32')
o = subprocess.run('ffmpeg -hide_banner -i som.wav -af ebur128=peak=true -f null -'.split(), capture_output=True, text=True).stderr; print(o[o.rindex('Summary'):])
