"""Mixagem do Ep. 02: diálogos originais (só nivelados), trilha original contínua com ducking sob as falas, efeitos.
Saída work/mix.f32 (estéreo 48 kHz) antes do -14 LUFS."""
import subprocess, json, numpy as np
SR = 48000; DUR = 49.25; N = int(DUR * SR)
def load(p, a=0, b=None, extra=[]):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-to', str(b)] if b else []) + ['-i', p] + extra + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def fade(x, fi, fo):
    n = len(x); i = int(fi * SR); o = int(fo * SR)
    if i: x[:i] *= np.linspace(0, 1, i)[:, None]
    if o: x[n - o:] *= np.linspace(1, 0, o)[:, None]
    return x
def put(bus, x, t, g=1.0):
    s = int(t * SR); e = min(N, s + len(x)); bus[s:e] += x[:e - s] * g
db = lambda v: 10 ** (v / 20)
cortes = json.load(open('tools/cortes.json'))
lufs = {'ep01_take_06': -22.5, 'take_01': -24.7, 'take_02': -25.7, 'take_03': -22.5, 'take_04': -27.0, 'take_05': -32.2, 'take_06': -26.5, 'take_final': -24.6}
af = 'highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=180:makeup=1,equalizer=f=3000:t=q:w=1:g=1.5'
voz = np.zeros((N, 2), np.float32); falas = []; o = 0.0; inicios = {}
for t, a, d, c in cortes:
    x = load(f'bruto/{t}.mp4', a, a + d, ['-af', af + (',aformat=channel_layouts=stereo' if True else '')])
    g = db(-22 - lufs[t])
    if t == 'ep01_take_06':   # retrospectiva: voz com leve eco de memória
        x2 = x.copy(); dl = int(0.11 * SR); x2[dl:] += x[:-dl] * 0.22; x = x2
    put(voz, fade(x, 0.4 if t == 'ep01_take_06' else 0.03, 0.06), o, g)
    for w in json.load(open(f'rastreio/{t}.words.json')):
        if a <= w['start'] < a + d: falas.append((o + w['start'] - a, o + min(w['end'], a + d) - a))
    inicios[t] = o; o += d
# ---- trilha contínua (não reinicia nos takes), ducking sob as falas
mus = load('assets/trilha.wav')[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
env = np.ones(N, np.float32)
for a, b in falas: env[int((a - 0.15) * SR):int((b + 0.12) * SR)] = db(-8)
k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
aut = np.ones(N, np.float32)
aut[int(6.85 * SR):int(7.75 * SR)] = db(-26)        # suspensão antes de voltar à cor
aut[int(43.75 * SR):int(47.25 * SR)] = db(1)
k = int(.2 * SR); aut = np.convolve(aut, np.ones(k) / k, 'same')
aut[int(7.75 * SR):int(7.8 * SR)] = np.linspace(db(-26), 1, int(.05 * SR))
aut[int(47.25 * SR):] = 1.0
mus *= (env * aut)[:, None] * db(-3)
mus = fade(mus, 0, 0.9)
# ---- efeitos (banco do dono video/sfx)
B = '../../sfx/'
fx = np.zeros((N, 2), np.float32)
# vibração do telemóvel (mesma síntese do Ep. 01): 2 pulsos, discreta
tt = np.arange(int(0.5 * SR)) / SR
z = (np.sin(2 * np.pi * 165 * tt) + .2 * np.sign(np.sin(2 * np.pi * 165 * tt)) + .25 * np.sin(2 * np.pi * 330 * tt + 1)) * (1 + .3 * np.sin(2 * np.pi * 28 * tt))
z = fade(np.stack([z, z], 1).astype(np.float32) * .25, .02, .05)
for v in (5.975, 6.575): put(fx, z, v, db(-9))
# respiro e passagem para a cor: riser de mistério sobe na suspensão, impacto suave no corte
put(fx, fade(load(B + 'SFX Risers PRO/Riser Mistério Longo.mp3', 0, 4.38), 1.2, 0.05)[-int(1.05 * SR):], 6.70, db(-24))
put(fx, fade(load(B + 'SFX Hits PRO/Impacto Grave_byEditorPro.mp3', 0, 2.6), .005, 1.4), 7.75 - 0.10, db(-24))
# ambiente da Madeira (vento e pássaros) sob os takes do campo
ini = inicios
for tk in ('take_01', 'take_02', 'take_04', 'take_05'):
    d = dict((c[0], c[2]) for c in cortes)[tk]
    put(fx, fade(load(B + 'SFX Natureza PRO/Pássaros Cantando_byEditorPro.mp3', 0.5, 0.5 + d), .25, .25), ini[tk], db(-34))
    put(fx, fade(load(B + 'SFX Natureza PRO/Vento nas Montanhas_byEditorPro.mp3', 1.0, 1.0 + d, ['-af', 'lowpass=f=2500']), .25, .25), ini[tk], db(-32))
# pontos de tensão: a chave (take 06) e a antecipação final
put(fx, fade(load(B + 'SFX Hits PRO/Cinematic Impacto5_byEditorPro.mp3', 0, 3.0), .005, 1.2), ini['take_06'] + 0.95 - 0.08, db(-24))
put(fx, fade(load(B + 'SFX Risers PRO/Riser Fantasma Longo_byEditorPro.mp3', 0, 8.26), .8, 0.05)[-int(3.5 * SR):], 43.75, db(-30))
put(fx, fade(load(B + 'SFX Hits PRO/Cinematic Impacto8_byEditorPro.mp3', 0, 4.0), .005, 1.5), 47.25 - 0.11, db(-10))
mix = voz + mus + fx
open('work/mix.f32', 'wb').write(mix.astype(np.float32).tobytes())
for nome, x in (('voz', voz), ('mus', mus), ('fx', fx)):
    print(nome, 'pico', round(20 * np.log10(np.abs(x).max() + 1e-9), 1))
print('falas', [(round(a, 2), round(b, 2)) for a, b in falas[:3]], len(falas))
