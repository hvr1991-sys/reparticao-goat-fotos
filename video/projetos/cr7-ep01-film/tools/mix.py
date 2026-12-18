"""Mixagem: diálogos (originais, nivelados) + trilha original com ducking + efeitos. Saída work/mix.wav (antes do -14 LUFS)."""
import subprocess, json, numpy as np
SR = 48000; DUR = 69.8; N = int(DUR * SR)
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
# ---- diálogos (som original dos takes), nivelados a -22 LUFS
lufs = {'abertura': -21.2, 'take_01': -24.1, 'take_02': -25.5, 'take_03': -22.5, 'take_04': -24.9, 'take_05': -22.8, 'take_06': -22.5}
seg = [('abertura', 0, 9.875, 0), ('take_01', 0, 8.04, 10.75), ('take_02', 0.4, 10.04, 18.79), ('take_03', 0.5, 10.04, 28.43),
       ('take_04', 0.5, 10.04, 37.97), ('take_05', 0.6, 10.04, 47.51), ('take_06', 0, 9.35, 56.95)]
voz = np.zeros((N, 2), np.float32)
af = 'highpass=f=70,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=180:makeup=1,equalizer=f=3000:t=q:w=1:g=1.5'
for t, a, b, o in seg:
    x = load(f'bruto/{t}.mp4', a, b, ['-af', af])
    put(voz, fade(x, 0.02, 0.06 if t != 'abertura' else 0.4), o, db(-22 - lufs[t]))
# ---- trilha com ducking sob as falas
mus = load('assets/trilha.wav')[:N]; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
env = np.ones(N, np.float32)
for c in json.load(open('legendas.json')):
    env[int((c['a'] - 0.15) * SR):int((c['b'] + 0.1) * SR)] = db(-7)
k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
aut = np.ones(N, np.float32)
aut[int(31.6 * SR):int(37.3 * SR)] = db(-6)                   # leitura da carta: trilha bem mais baixa
aut[int(64.2 * SR):int(66.3 * SR)] = db(-30)                  # silêncio antes da vibração
aut = np.convolve(aut, np.ones(int(.3 * SR)) / int(.3 * SR), 'same')
aut[int(66.3 * SR):] = 1.0                                     # impacto final cheio
mus *= (env * aut)[:, None] * db(-2)
# ---- efeitos
B = '../../sfx/'
fx = np.zeros((N, 2), np.float32)
put(fx, fade(load(B + 'SFX Diegetic/Passos Fortes Rapidos_byEditorPro.mp3', 3.2, 5.6, ['-af', 'lowpass=f=4000']), .2, .5), 10.75, db(-22))
put(fx, fade(load(B + 'SFX Foley/Sons do dia a dia/Abrindo Porta2_byEditorPro.mp3', 0, 1.08, ['-af', 'asetrate=48000*0.85,aresample=48000,lowpass=f=5000']), .01, .3), 22.0, db(-16))
put(fx, fade(load(B + 'SFX Diegetic/Papel Amassado Lento_byEditorPro.mp3', 2.6, 5.0), .3, .6), 29.0, db(-26))
put(fx, fade(load(B + 'SFX Diegetic/Papel Amassado Lento_byEditorPro.mp3', 6.0, 7.6), .2, .5), 32.0, db(-28))
put(fx, fade(load(B + 'SFX Natureza PRO/Vento nas Montanhas_byEditorPro.mp3', 1.0, 6.0, ['-af', 'lowpass=f=3000']), 1.0, 1.5), 46.6, db(-24))   # J-cut para a Madeira
put(fx, fade(load(B + 'SFX Diegetic/Papel Amassado Lento_byEditorPro.mp3', 8.0, 9.8), .2, .5), 47.7, db(-28))
put(fx, fade(load(B + 'SFX Hits PRO/Impacto Grave_byEditorPro.mp3', 0, 3.5), .005, 1.2), 8.7 - 0.10, db(-14))
put(fx, fade(load(B + 'SFX Hits PRO/Cinematic Impacto8_byEditorPro.mp3', 0, 4.0), .005, 1.5), 66.3 - 0.11, db(-8))
# vibração do telemóvel (sintetizada): 2 pulsos, zumbido ~165 Hz com batida na madeira
t = np.arange(int(0.5 * SR)) / SR
z = (np.sin(2 * np.pi * 165 * t) + .5 * np.sign(np.sin(2 * np.pi * 165 * t)) * .4 + .25 * np.sin(2 * np.pi * 330 * t + 1)) * (1 + .3 * np.sin(2 * np.pi * 28 * t))
z = fade(np.stack([z, z], 1).astype(np.float32) * .25, .02, .05)
for tt in (64.55, 65.15): put(fx, z, tt, db(-6))
mix = voz + mus + fx
open('work/mix.f32', 'wb').write(mix.astype(np.float32).tobytes())
for nome, x in (('voz', voz), ('mus', mus), ('fx', fx)):
    print(nome, 'pico', 20 * np.log10(np.abs(x).max() + 1e-9))
