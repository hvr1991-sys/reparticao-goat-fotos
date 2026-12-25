#!/usr/bin/env python3
"""Trilha + efeitos -> som.wav. Música: "EDM Detection Mode" (Kevin MacLeod, CC BY 4.0), 128 BPM; a virada (15,03 s) cai na batida 22."""
import subprocess, glob, numpy as np, wave, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR, BT, DUR = 48000, 60 / 128, 16.875; N = int(SR * DUR); X = "../../sfx"
def le(p, ini=0, d=None): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), *(["-t", str(d)] if d else []), "-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def acha(n):
    r = [p for p in glob.glob(f"{X}/**/*", recursive=True) if os.path.basename(p).startswith(n) and p.endswith((".mp3", ".wav"))]; assert r, n; return min(r, key=len)
mix = np.zeros((N, 2), np.float32); sfx = np.zeros((N + SR * 4, 2), np.float32); usados = {}
def poe(nome, b, vol, antes=.03, depois=.6, comeco=None):
    """toca o efeito com o pico na batida b; `antes`/`depois` = segundos usados em volta do pico, com fade nas pontas"""
    if nome not in usados: usados[nome] = le(acha(nome))
    s = usados[nome]; e = np.abs(s).max(1); p = int(np.argmax(e)); a = max(0, p - int(antes * SR)); s = s[a:p + int(depois * SR)].copy(); s /= max(e.max(), 1e-6)
    fi, fo = min(int(.012 * SR) if antes < .1 else int(antes * SR * .5), p - a or 1), int(min(depois * .7, 1.2) * SR); s[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = min(fo, len(s)); s[-fo:] *= (np.linspace(1, 0, fo) ** 1.6)[:, None]
    i = int(b * BT * SR) - (p - a); 
    if i < 0: s = s[-i:]; i = 0
    sfx[i:i + len(s)] += s * vol
m = le("assets/music/trilha.mp3", 15.027 - 22 * BT, DUR)[:N]; t = np.arange(len(m)) / SR
g = np.where(t < 21.9 * BT, 1.55, 1.0) * np.clip(t / .02, 0, 1) * np.clip((DUR - .05 - t) / 1.6, 0, 1) ** .8
g *= np.where((t > 21.55 * BT) & (t < 22 * BT - .01), .35, 1)  # respiro antes da virada
W, S = [f"Whoosh Fino{n}_" for n in ("2", "4", "6", "8")], [f"Shutter Câmera{n}_" for n in (3, 5, 7, 17, 11)]
poe("Impacto Hit3", .12, .62, .05, 1.1); poe("Riser Whoosh Perfeito", 2, .22, .7, .3)
for i, b in enumerate([.5, 1, 2.5, 5, 5.5, 5.75, 8, 8.5, 9, 9.5, 10.5, 13, 13.5, 14.5, 17, 17.5, 18, 18.5, 21, 21.25, 21.5, 21.75]): poe(S[i % 5] if i % 2 else f"Whoosh Swipe{10 if i % 4 else 12}", b, .26 if i % 2 else .3, .1, .3)
for i, b in enumerate([3, 6, 11, 15, 19]): poe(W[i % 4], b + .08, .42, .35, .5); poe("Impacto Curto", b + .1, .32, .03, .55)
for b in (2, 10, 14): poe("Whoosh Médio", b, .3, .35, .5)
for i in range(4): poe("Futurista Click3", 11.2 + i * .2, .2, .02, .2); poe("Futurista Click7", 12 + i * .25, .24, .02, .2)
for b in (7, 16.45): poe("HUD Sound2", b, .24, .03, .3)
poe("Whoosh Fino_", 19.75, .34, .25, .4); poe("Whoosh Fino_", 20.8, .34, .25, .3); poe("Impacto Hit5", 20.95, .3, .03, .5)
poe("Riser Curto Distorcido", 21.9, .34, 1.7, .12); poe("Cinematic Impacto7", 22, .8, .03, 2.0); poe("Impacto Grave", 22, .45, .03, 1.6)
T7 = [22, 22.5, 23, 23.5] + [24 + i * .4 for i in range(5)] + [26 + i * .25 for i in range(8)]
for i, b in enumerate(T7): poe(S[i % 5], b, .42 if i < 9 else .36, .015, .22)
for i in range(3): poe("Impacto Curto", 22.68 + i * .5, .42, .03, .4)
poe("Riser Whoosh Perfeito", 27.9, .3, 1.2, .15); poe("Cinematic Impacto5", 28, .9, .03, 3.4); poe("Impacto Hit", 28, .4, .03, 2.0); poe("Whoosh Mágico2", 29.1, .22, .3, .9)
for i in range(6): poe("Futurista Click5", 29.85 + i * .13, .07, .01, .12)
dk = np.abs(sfx[:N]).max(1); k = int(.06 * SR); env = np.convolve(dk, np.ones(k) / k, "same"); duck = 1 - .45 * np.clip(env / .35, 0, 1)
mix[:len(m)] = m * (g * duck[:len(m)])[:, None] * .62; mix += sfx[:N] * .8; f = int(.25 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
mix = np.tanh(mix * 1.05); w = wave.open("som.wav", "wb"); w.setparams((2, 2, SR, N, "NONE", "")); w.writeframes((mix * 32000).astype("<i2").tobytes()); print("ok", np.abs(mix).max())
