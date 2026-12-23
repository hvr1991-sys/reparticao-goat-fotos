"""Corta assets/voz/bruta.wav (narração feita com Qwen3-TTS VoiceDesign, voz sintética própria) em frases e grava ferramentas/narracao.json [[frase, segundo no vídeo]]."""
import subprocess, json, os, numpy as np
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; B = lambda n: n * .526
# nome, gravação, janela (s), batida em que a frase começa, batida limite
F = [('gol', '-k21', .15, 1.30, .6, 4.9), ('taca', '-k21', 1.30, 2.9, 5, 8), ('toney', '', 3.12, 4.72, 8.2, 12), ('artilheiro', '', 4.75, 5.60, 12.1, 15), ('outro', '', 6.3, 6.92, 15.05, 16.2), ('ele', '', 6.95, 7.5, 16.1, 17),
     ('cristiano', '', 7.6, 8.85, 17.7, 21), ('gols', '', 8.98, 11.12, 21.1, 27), ('agora', '-r40', 0, 1.0, 27.3, 29), ('revanche', '-r31', 1.1, 2.7, 29, 33), ('frente', '-r42', 0, 1.6, 33.4, 36),
     ('gigantes', '-r42', 1.75, 3.45, 36.2, 39), ('umataca', '-r42', 3.5, 5.2, 39.4, 42), ('times', '', 16.28, 17.26, 42.1, 45.9), ('final', '', 17.26, 19.5, 46.6, 51), ('dia', '', 20.3, 21.35, 52.2, 53.9), ('hora', '', 21.4, 22.33, 53.95, 55.6), ('canal', '', 22.34, 24.02, 55.7, 60)]
fil = 'highpass=f=70,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.1:g=3,acompressor=threshold=-20dB:ratio=3.5:attack=5:release=90:makeup=4,aresample=48000'
ler = lambda f: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{A}/assets/voz/bruta{f}.wav', '-af', fil, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4')
G = {f: ler(f) for f in {x[1] for x in F}}
out = []
for n, g, a, b, b0, b1 in F:
    y = G[g][int(a * SR):int(b * SR)].copy(); e = np.convolve(np.abs(y), np.ones(480) / 480, 'same'); k = np.where(e > .035 * e.max())[0]
    y = y[max(0, k[0] - 960):k[-1] + 2400]; d = len(y) / SR; cabe = B(b1) - B(b0); v = max(1.04, min(1.2, d / cabe))
    y = y / abs(y).max() * .89; i, o = 240, 1400; y[:i] *= np.linspace(0, 1, i); y[-o:] *= np.linspace(1, 0, o)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={v:.3f}', '-ac', '2', f'{A}/assets/voz/{n}.wav'], input=y.astype('f4').tobytes(), check=True)
    out.append([n, round(B(b0), 3)]); print(f'{n:11} dur {d / v:.2f}  espaço {cabe:.2f}  x{v:.2f}', '' if d / v <= cabe else '<<< não cabe', 'início/fim', k[0] < 100, k[-1] > len(e) - 100)
json.dump(out, open(A + '/ferramentas/narracao.json', 'w'))
