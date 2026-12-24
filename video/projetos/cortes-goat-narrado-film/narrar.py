#!/usr/bin/env python3
"""Põe a narração sobre o vídeo pronto sem recodificar a imagem.
Uso: python3 narrar.py bruto.mp4 saida.mp4   (a trilha/efeitos do vídeo abaixam só enquanto a voz fala; final em -14 LUFS)"""
import json, pathlib, re, subprocess, sys, tempfile
import numpy as np
SR = 48000; A = pathlib.Path(__file__).parent
# (início e fim na narração gravada, início no vídeo) em segundos
FALAS = [(0, 4.10, .10), (4.32, 7.60, 4.70), (7.62, 8.35, 8.12), (8.55, 13.05, 9.55), (13.20, 15.55, 15.0), (15.62, 17.55, 19.2), (17.68, 19.12, 21.9),
 (19.20, 20.96, 25.6), (21.04, 23.0, 27.65), (23.08, 24.84, 29.7), (24.90, 27.82, 32.4), (27.92, 30.2, 35.75), (30.36, 31.74, 39.85), (31.80, 33.5, 43.6),
 (33.60, 37.1, 49.4), (37.24, 40.68, 54.8), (40.80, 44.3, 59.1), (44.42, 'min', 64.5), ('min', 49.7, 67.65), (49.84, 53.7, 71.7), (53.88, 54.8, 77.2),
 (54.95, 55.95, 78.2), (56.05, 57.46, 79.2), (57.54, 59.1, 81.6)]
MIN = (45.85, 46.40)      # pausa curtinha: corta no ponto mais silencioso
DUCK = 10 ** (-12 / 20)

def le(f, filtro='anull'):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vn', '-af', filtro, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def lufs(x):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
fundo = le(sys.argv[1]); n = len(fundo)
voz = le(A / 'assets/narracao.mp3', 'highpass=f=80,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120')
k = int(.02 * SR); a = int(MIN[0] * SR); b = int(MIN[1] * SR)
e = np.convolve(voz[a:b, 0] ** 2, np.ones(k) / k, 'valid'); corte = (a + int(e.argmin()) + k // 2) / SR
print('corte da pausa curta em', round(corte, 3))
pista = np.zeros_like(fundo); alvo = np.ones(n, np.float32); fim_ant = 0
for ini, fim, t in FALAS:
    ini = corte if ini == 'min' else ini; fim = corte if fim == 'min' else fim
    x = voz[int(ini * SR):int(fim * SR)].copy(); f = int(.012 * SR); r = np.linspace(0, 1, f)[:, None]
    x[:f] *= r; x[-f:] *= r[::-1]; i = int(t * SR); assert i >= fim_ant, (t, fim_ant / SR); assert i + len(x) <= n
    pista[i:i + len(x)] += x; fim_ant = i + len(x)
    alvo[max(0, i - int(.18 * SR)):min(n, i + len(x) + int(.1 * SR))] = DUCK
pista *= 10 ** ((-15.5 - lufs(pista)) / 20)
# envelope suave (sobe e desce sem degrau); pausas menores que 0,5 s ficam baixas
baixo = alvo < 1; d = np.flatnonzero(np.diff(baixo.astype(int)))
for p, q in zip(d[:-1], d[1:]):
    if not baixo[p + 1] and q - p < .5 * SR: alvo[p:q + 2] = DUCK
j = int(.3 * SR); w = np.hanning(j); w /= w.sum()
env = np.convolve(np.pad(alvo, j, 'edge'), w, 'same')[j:-j]
mix = fundo * env[:, None] + pista
with tempfile.TemporaryDirectory() as tmp:
    g = -14 - lufs(mix)
    for _ in range(3):      # limitador muda um pouco o volume: corrige até bater -14
        y = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'volume={g}dB,aresample=192000,alimiter=limit=0.84:level=false:latency=1,aresample={SR}', '-f', 'f32le', '-'], input=mix.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        y = np.frombuffer(y, np.float32).reshape(-1, 2); g += -14 - lufs(y)
    (pathlib.Path(tmp) / 'm.f32').write_bytes(y.tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', f'{tmp}/m.f32', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sys.argv[2]], check=True)
    if len(sys.argv) > 3: (pathlib.Path(sys.argv[3])).write_bytes(pista.astype(np.float32).tobytes())
