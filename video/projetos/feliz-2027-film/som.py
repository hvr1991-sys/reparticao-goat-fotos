#!/usr/bin/env python3
"""Trilha + torcida + efeitos -> som.wav. Uso: som.py <pasta dos vídeos>. Música: "EDM Detection Mode" (Kevin MacLeod, CC BY 4.0) levada de 128 a 120 BPM (1 segundo = 2 batidas); a virada cai nos 10 s."""
import subprocess, glob, numpy as np, wave, os, sys
V = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 17.5; N = int(SR * DUR); X = "../../sfx"
def le(p, ini=0, d=None, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), *(["-t", str(d)] if d else []), "-i", p, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def acha(n):
    r = [p for p in glob.glob(f"{X}/**/*", recursive=True) if os.path.basename(p).startswith(n) and p.endswith((".mp3", ".wav"))]; assert r, n; return min(r, key=len)
sfx = np.zeros((N + SR * 4, 2), np.float32); usados = {}
def poe(nome, t, vol, antes=.03, depois=.6):
    """toca o efeito com o pico no segundo t; antes/depois = segundos usados em volta do pico, com fade nas pontas"""
    if nome not in usados: usados[nome] = le(acha(nome))
    s = usados[nome]; e = np.abs(s).max(1); p = int(np.argmax(e)); a = max(0, p - int(antes * SR)); s = s[a:p + int(depois * SR)].copy(); s /= max(e.max(), 1e-6)
    fi, fo = min(int(.012 * SR) if antes < .1 else int(antes * SR * .5), p - a or 1), min(int(min(depois * .7, 1.2) * SR), len(s)); s[:fi] *= np.linspace(0, 1, fi)[:, None]; s[-fo:] *= (np.linspace(1, 0, fo) ** 1.6)[:, None]
    i = int(t * SR) - (p - a)
    if i < 0: s = s[-i:]; i = 0
    sfx[i:i + len(s)] += s * vol
K = 120 / 128; ini = 15.027 - 10 * K
m = le("assets/music/trilha.mp3", ini, DUR * K + .5, f"atempo={K}")[:N]; t = np.arange(len(m)) / SR
g = np.where(t < 9.9, 1.5, 1.0) * np.clip(t / .02, 0, 1) * np.clip((DUR - .05 - t) / 2.2, 0, 1) ** .8
g *= np.where((t > 9.75) & (t < 9.99), .35, 1)  # respiro antes da virada
torc = le(f"{V}/fab.mp4", .6, 3.4); q = np.arange(len(torc)) / SR; torc *= (np.clip(q / .15, 0, 1) * np.clip((3.4 - q) / .7, 0, 1))[:, None] * .3 / max(np.sqrt((torc ** 2).mean()) * 3.5, 1e-6)
S = [f"Shutter Câmera{n}_" for n in (3, 5, 7, 17, 11)]
for i in range(3):  # 10, 9, 8: batida do número, chute e corte para a comemoração
    poe("Impacto Hit3" if i == 0 else "Impacto Hit5", i + .03, .6 if i == 0 else .5, .03, .7); poe(f"Whoosh Swipe{10 if i % 2 else 12}", i + .62, .32, .1, .3); poe("Impacto Curto", i + 19 / 30, .3, .03, .4)
for c in (.24, 1.16, 2.13): poe("Impacto Curto", c, .34, .02, .3)
poe("Whoosh Médio", 2.98, .36, .35, .5)
for n in range(3, 10): poe("Impacto Curto", n, .42 + .02 * (n - 3), .02, .45); poe("HUD Sound2", n + .02, .2, .02, .3)
T7 = [3 + i * .25 for i in range(12)] + [6 + i / 6 for i in range(12)] + [8 + i * .125 for i in range(16)]
for i, b in enumerate(T7): poe(S[i % 5], b, .3 if i < 12 else .24 if i < 24 else .18, .015, .2)
poe("Riser Curto Distorcido", 9.95, .34, 1.7, .1); poe("Riser Whoosh Perfeito", 9.95, .3, 2.2, .15)
poe("Cinematic Impacto7", 10, .55, .03, 2.0); poe("Impacto Grave", 10, .5, .03, 2.2)
for i in (1, 2): poe("Impacto Curto", 10 + i * .125, .4, .02, .4)  # 0 e 2 batem
for i, b in enumerate((10.25, 10.5, 10.75, 11)): poe(S[i], b, .3, .015, .2)
poe("Impacto Hit5", 11.25, .5, .03, .8); poe("Whoosh Fino_", 11.4, .3, .2, .5)  # trava o 7 e sobe o Feliz
poe("Riser Whoosh Perfeito", 12.98, .34, .5, .15); poe("Whoosh Médio", 13.03, .42, .3, .6)  # mergulho na camisa
for i, b in enumerate((13.375, 13.5, 13.6, 13.7, 13.8, 13.87, 13.94)): poe("HUD Sound2", b, .16 + .02 * i, .015, .12)
poe("Cinematic Impacto7", 14, .6, .03, 2.6); poe("Impacto Grave", 14, .5, .03, 2.4); poe("Whoosh Mágico2", 14.4, .3, .3, 1.4)
env = np.convolve(np.abs(sfx[:N]).max(1), np.ones(2880) / 2880, "same"); duck = 1 - .45 * np.clip(env / .35, 0, 1)
mix = np.zeros((N, 2), np.float32); mix[:len(m)] = m * (g * duck[:len(m)])[:, None] * .62; mix[:len(torc)] += torc; mix += sfx[:N] * .8; f = int(.25 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
mix = np.tanh(mix * 1.05); w = wave.open("som.wav", "wb"); w.setparams((2, 2, SR, N, "NONE", "")); w.writeframes((mix * 32000).astype("<i2").tobytes()); print("ok", np.abs(mix).max())
