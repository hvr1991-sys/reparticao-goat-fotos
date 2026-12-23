"""Corta a gravação do dono em assets/voz/n0..n9.mp3: última tentativa de cada fala, sem erros, pausas curtas e emenda com fade.
Uso: python3 cortar_voz.py gravacao.m4a"""
import os, subprocess, sys
import numpy as np
SR = 48000
# trechos da gravação (s) de cada fala; no n6 sai "por quatro a um" (o placar certo é 4 a 0) e entra um respiro
F = {"n0": [(1.62, 5.46)], "n1": [(5.46, 9.64)], "n2": [(12.03, 21.30)], "n3": [(24.38, 33.16)], "n4": [(36.18, 45.90)], "n5": [(60.85, 69.10)],
     "n6": [(71.56, 74.345), .28, (75.415, 78.90)], "n7": [(81.88, 89.54)], "n8": [(91.38, 105.46)], "n9": [(121.29, 126.60)]}
MAXP = .20  # pausa máxima dentro da fala
af = "highpass=f=75,afftdn=nr=8:nf=-52,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1"
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
def fade(p, a=.012, b=.025):
    p = p.copy(); i, j = int(a * SR), int(b * SR)
    p[:i] *= np.linspace(0, 1, i); p[-j:] *= np.linspace(1, 0, j); return p
def enxuga(p):
    h = SR // 100; r = 20 * np.log10(np.sqrt((p[:len(p) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-7)
    q, out, ini, i = r < -40, [], 0, 0
    while i < len(q):
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) / 100 > MAXP and i and j < len(q):  # tira só o miolo da pausa
            s = int((j - i - MAXP * 100) / 2); m = (i + j) // 2
            out.append(fade(p[ini:(m - s) * h])); ini = (m + s) * h
        i = max(j, i + 1)
    return np.concatenate(out + [fade(p[ini:])])
os.makedirs("assets/voz", exist_ok=True)
for n, ts in F.items():
    y = np.concatenate([np.zeros(int(t * SR), np.float32) if isinstance(t, float) else enxuga(x[int(t[0] * SR):int(t[1] * SR)]) for t in ts])
    m = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=y.tobytes(), capture_output=True).stderr.decode()
    g = -16 - float(m.split("I:")[-1].split("LUFS")[0])  # todas as falas no mesmo volume
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"volume={g:.2f}dB,alimiter=limit=0.89:level=false", "-b:a", "192k", f"assets/voz/{n}.mp3"], input=y.tobytes(), check=True)
    print(n, f"{len(y) / SR:.2f}s ganho {g:+.1f} dB")
