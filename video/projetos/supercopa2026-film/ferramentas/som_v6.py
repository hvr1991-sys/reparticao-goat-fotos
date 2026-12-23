"""v6 (ajuste 6): mesma trilha e narração da v5; efeitos refeitos em camadas, um desenho de som por frase:
aproximação (sopro que vai para o lado do movimento) -> batida (grave sintetizado + corpo + estalo) -> brilho/cauda. A trilha respira a cada batida.
Uso: python3 som_v6.py -> assets/music/mix.wav; python3 som_v6.py narr -> assets/music/mix-narracao.wav"""
import subprocess, glob, os, sys, json, unicodedata, numpy as np
AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SFX = os.path.join(AQUI, '../../sfx'); SR = 48000; DUR = 43.1; NARR = "narr" in sys.argv; SAI = AQUI + ("/assets/music/mix-narracao.wav" if NARR else "/assets/music/mix.wav")
B = lambda n: n * .526
N = int(DUR * SR); mix = np.zeros((N, 2), 'f4')
import functools
nfc = lambda s: unicodedata.normalize('NFC', s)
ARQ = {nfc(os.path.basename(f)): f for f in glob.glob(SFX + '/**/*.mp3', recursive=True)}
@functools.lru_cache(None)
def _ler(f, a=0, d=None):
    c = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + ['-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).copy()
def ler(*a): return _ler(*a).copy()
def fades(x, i, o):
    i, o = int(i * SR), int(o * SR); r = lambda n: np.sin(np.linspace(0, np.pi / 2, n))[:, None]
    if i: x[:i] *= r(i)
    if o: x[-o:] *= r(o)[::-1]
    return x
def por(x, t, g):
    a = int(t * SR)
    if a < 0: x = x[-a:]; a = 0
    x = x[:max(0, N - a)]; mix[a:a + len(x)] += x * 10 ** (g / 20)
def sfx(nome, t, db, dur=3, ref='pico', ini=0, fi=.01, fo=None, pan=None):
    """ref pico/ataque: o ponto mais forte (ou o primeiro ataque) cai em t; ref inicio: o arquivo começa em t. db = pico final."""
    f = [v for k, v in ARQ.items() if k in (nfc(nome) + '_byEditorPro.mp3', nfc(nome) + '_ByEditorPro.mp3', nfc(nome) + '.mp3')]
    assert f, nome
    x = ler(f[0], ini, 12 if ref != 'inicio' else dur + 1); m = abs(x).max(1); pk = m.max()
    p = 0 if ref == 'inicio' else (int(m.argmax()) if ref == 'pico' else int((m > .35 * pk).argmax()))
    x = x[:min(len(x), p + int(dur * SR))]
    x = fades(x / pk, fi, fo or min(1.2, dur * .6))
    if pan:   # pan (de, ate) em -1..1: o som atravessa os alto-falantes junto com o texto
        k = np.linspace(pan[0], pan[1], len(x)); x = np.stack([x.mean(1) * np.sqrt((1 - k) / 2) * 1.35, x.mean(1) * np.sqrt((1 + k) / 2) * 1.35], 1)
    por(x, t - p / SR, db)
def grave(t, db, f0=130, f1=38, dur=.7):
    n = int(dur * SR); u = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-u * 16); x = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-u * 5.2)
    por(fades(np.stack([x, x], 1).astype('f4'), .003, dur * .3), t, db)
def golpe(b, corpo, estalo, db=-4, cauda=2.2, sub=1):
    t = B(b); sfx(corpo, t, db, cauda, 'ataque')
    if sub: grave(t, db - 1)
    if estalo: sfx(estalo, t, db - 6, .55, 'ataque', fo=.35)
# --- trilha: 17 batidas de subida antes do "drop" (27,375 s da música) na entrada do Cristiano (b28); volta a ele no título (b58)
M = AQUI + '/assets/music/five-armies.mp3'; D0 = 27.375
por(fades(ler(M, D0 - B(17), B(47) + .08), 1.6, .1), B(11), -2)
por(fades(ler(M, D0 - .06, DUR - B(58) + .06), .06, 3.2), B(58) - .06, -1)
t = np.arange(N) / SR
mix *= np.interp(t, [0, B(11), B(18.8), B(19.2), B(25), B(25.4), B(28) - .03, B(28), B(39.9), B(40.2), B(43.8), B(44), B(52), B(52.6), B(57.4), B(58) - .02, B(58), 99], [.5, .5, .55, .75, .9, .22, .12, 1, 1, .22, .3, 1, 1, .5, .6, .15, 1, 1])[:, None]
G = [(5.55, 'Cinematic Impacto4', 'Impacto Distorcido3', -3, 1.4), (16.2, 'Impacto Distorcido2', None, -8, 0.9), (16.85, 'Impacto Hit4', None, -8, 0.9), (17.5, 'Cinematic Impacto3', 'Impacto Distorcido', -5, 1.5), (19.42, 'Impacto Hit2', 'Porta velha batendo', -4, 1.5), (22.2, 'Impacto Distorcido2', 'Pistola de Fogo', -6, 1.2), (28.1, 'Impacto Épico', 'Impacto Distorcido3', -2, 3), (28.65, 'Impacto Curto', None, -6, 1.6), (33.84, 'Hit Orquestra Épico', 'Fogo Impacto', -3, 2), (44.4, 'Impacto Épico', 'Impacto Distorcido', -3, 2), (49.95, 'Cinematic Impacto4', 'Porta velha batendo', -3, 2), (58.0, 'Impacto Épico', None, -5, 2.4), (59.25, 'Cinematic Impacto2', 'Impacto Distorcido3', -3, 3), (69, 'Impacto Épico', 'Fogo Impacto', -2, 3), (70.32, 'Impacto Hit2', 'Impacto Distorcido3', -5, 1.6), (72.08, 'Cinematic Impacto4', 'Pistola de Fogo', -5, 2.2)]
resp = np.ones(N)
for b, *_r in G: u = t - B(b); resp *= 1 - .6 * np.where(u < 0, np.clip(1 + u / .05, 0, 1), np.exp(-u * 5))
mix *= resp[:, None] * .76   # trilha 2,4 dB abaixo da v5: os efeitos aparecem
# --- clima da abertura e dos momentos de preto
sfx('Suspense Grave', 0, -13, 9.5, 'inicio', 0, .05, 3); sfx('Reverb Envolvente e Grave', B(16), -15, 3.2, 'inicio', 0, .3, 1.2); sfx('Reverb Grave Expandido', B(52), -13, 4, 'inicio', 0, .2, 1.5)
for a in (25.4, 40.2): sfx('Batida Coração Lento', B(a), -5, 1.35 if a < 30 else 1.9, 'inicio', 0, .03, .25)
# --- rostos e viradas sem texto
for n, b0, g, d in [('Cinematic Impacto4', 0, -5, 2.4), ('Impacto Grave', 2.6, -8, 1.6), ('Cinematic Impacto7', 8, -9, 2), ('Reverb Subgrave Longo', 12.3, -9, 1.8), ('Reverb Subgrave Longo', 25.4, -9, 1.3),
                    ('Impacto Grave', 40.1, -8, 2), ('Impacto Grave', 42, -9, 1.2), ('Impacto Grave', 52, -8, 2.6), ('Reverb Subgrave Longo', 69, -6, 4.6)]:
    sfx(n, B(b0), g, d, 'ataque')
# --- batidas de cada frase
for b, c, e, db, cd in G: golpe(b, c, e, db, cd)
# --- 1. a grande final: letras atravessam a câmera
sfx('Whoosh Swipe11', B(5.1), -9, .35, fo=.2); sfx('Transition Riser Whoosh', B(5.5), -10, .25, fo=.18)
for k in range(5): sfx('Whoosh Swipe13', B(5.3) + .06 + k * .035, -13, .16, fo=.1, pan=(-.7 + k * .35,) * 2)
sfx('Whoosh Mágico2', B(6.2), -17, .7); sfx('Whoosh Reverso', B(7.95), -11, .3, fo=.2)
# --- 2. três linhas: esquerda, direita, frente
sfx('Whoosh Curto R to L', B(16.14), -8, .5, pan=(-.9, .3)); sfx('Whoosh Curto2', B(16.8), -8, .6, pan=(.9, -.3)); sfx('Whoosh Swipe4', B(17.42), -8, .25, fo=.15); sfx('Whoosh Swipe6', B(18.85), -9, .4, pan=(-.5, .9))
# --- 3. Toney: duas metades que se encaixam (lâmina + trava)
sfx('Whoosh Gelo', B(19.3), -12, .3, fo=.2, pan=(-.9, .4)); sfx('Whoosh Swipe10', B(19.34), -10, .25, fo=.15, pan=(.9, -.4)); sfx('Futurista Click3', B(19.45), -13, .3); sfx('Whoosh Gelo2_EditorPro', B(20.85), -11, .3, fo=.2)
# --- 4. contador até 20: tique mais agudo e mais lento até travar
for k in range(1, 21): sfx('Futurista Click10' if k % 2 else 'Futurista Click7', B(21.1) + .95 * (1 - (1 - (k - .5) / 20) ** (1 / 3)), -21 + k * .35, .1, fo=.06, pan=(-.5, -.4))
sfx('Whoosh Vibrante ', B(21.2), -11, .4); sfx('Whoosh Swipe5', B(22.05), -11, .3, pan=(0, .7)); sfx('Whoosh Curto R to L', B(22.75), -12, .4, pan=(.9, .4)); sfx('Whoosh Swipe8', B(25.0), -11, .3, fo=.2)
# --- 5. Cristiano: letras caindo e assentando
for k in range(9): sfx('Whoosh Swipe9', B(28) + .16 + k * .028, -16 + (k % 2), .12, fo=.08, pan=(-.8 + k * .2,) * 2)
for k in range(7): sfx('Whoosh Swipe12', B(28.45) + .16 + k * .032, -15, .1, fo=.07, pan=(-.8 + k * .26,) * 2)
sfx('Whoosh Curto2', B(30.4), -9, .5, pan=(-.6, .9))
# --- 6. 991: três rolos girando e travando um a um
for d in range(3):
    f = .42 + d * .13
    for k in range(1, 15 + d * 5): 
        q = 1 - (1 - k / (14 + d * 5)) ** (1 / 3)
        if q * f > .02: sfx('Futurista Click', B(33.02) + q * f, -23, .05, fo=.03, pan=(-.6 + d * .6,) * 2)
    sfx('Futurista Click3', B(33.02) + f, -11, .3, pan=(-.6 + d * .6,) * 2); grave(B(33.02) + f, -10, 110, 50, .22)
sfx('Transition Riser Whoosh', B(33.75), -11, .2, fo=.15); sfx('Whoosh Swipe6', B(34.15), -11, .4); sfx('Whoosh Reverso', B(35.95), -11, .3, fo=.2)
# --- 7. revanche: a palavra se fecha dos dois lados
sfx('Whoosh Trovao', B(44.36), -8, .6, fo=.4); sfx('Whoosh Swipe11', B(46.35), -10, .3, fo=.2)
# --- 8. Al Ahli e Al Nassr batem de frente
sfx('Whoosh Terror', B(49.8), -8, .35, fo=.25, pan=(-1, 0)); sfx('Whoosh Curto R to L', B(49.84), -8, .35, fo=.25, pan=(1, 0)); sfx('Whoosh Metal Curto', B(50.05), -12, .9); sfx('Whoosh Swipe4', B(51.85), -10, .3)
# --- 9. título: letras girando uma a uma, depois o golpe
for k in range(9): sfx(['Whoosh Swipe13', 'Whoosh Swipe9'][k % 2], B(57.75) + .1 + k * .05, -14, .14, fo=.09, pan=(-.8 + k * .2,) * 2)
sfx('Transition Riser Whoosh', B(59.2), -10, .25, fo=.18)
# --- 10. serviço
sfx('Whoosh Swipe4', B(70.25), -9, .25, fo=.15); sfx('Whoosh Curto R to L', B(71.75), -11, .4, pan=(.4, -.6)); sfx('Transition Riser Whoosh', B(72.0), -11, .2, fo=.15)
sfx('Whoosh Tec Curto', B(74.15), -9, .6, pan=(-.8, .8)); grave(B(74.3), -8); sfx('Futurista Click9', B(74.6), -14, .3)
# --- subidas
sfx('Riser Reverso', B(28) - .03, -8, .3, fo=.1); sfx('Riser_Curto_Cinemático2', B(44) - .08, -10, .3, fo=.2); sfx('Whoosh Médio', B(49.6), -12, .3, fo=.2); sfx('Riser Épico Vozes', B(58) - .06, -11, .5); sfx('Riser_Trailer2', B(69) - .08, -8, .4, fo=.2)
# --- brilho passando pelas letras
for i, a in enumerate([6.5, 18.1, 20.1, 23.7, 29.6, 34.7, 45.3, 61.1, 74.2]): sfx(['Reverb Brilho', 'Reverb Brilhante e Curto', 'Reverb Espacial Agudo'][i % 3], B(a), -22, 1.1, 'inicio', 0, .15, .7)
# --- cometas dando a volta na tela
for a, g in [(64.4, -9), (66, -11), (67.6, -9)]: sfx('Whoosh Abafado Grave', B(a), g, 1.0)
sfx('Reverb Brilho Contínuo', B(64), -17, 2.6, 'inicio', 0, .3, .8); sfx('Reverb Prolongado e Brilhante', B(69), -16, 4, 'inicio', 0, .1, 2)
# --- sopros finos nos reflexos dos cortes
W = ['Whoosh Fino', 'Whoosh Fino3', 'Whoosh Fino5', 'Whoosh Fino2']
for i, n in enumerate([8, 9.8, 11.6, 14.8, 21, 23.8, 29, 30.6, 32.2, 36, 37.4, 38.8, 44.6, 45.9, 46.5, 47.1, 47.7, 48.2, 48.7, 49.2]): sfx(W[i % 4], B(n) + .04, -17, .5)
# --- pé na bola
for a in (10.75, 23.2, 31.45): sfx('Bola de Fogo4', B(a), -13, .3, fo=.2); grave(B(a), -11, 180, 60, .16)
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
