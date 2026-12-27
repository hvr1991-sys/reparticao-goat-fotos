#!/usr/bin/env python3
"""Trilha + efeitos -> som.wav. Música: "Voltaic" (Kevin MacLeod, CC BY 4.0), 120 BPM: cada ano cai em 2 batidas. Efeitos do banco do dono (video/sfx)."""
import subprocess, glob, numpy as np, wave, os, json
os.chdir(os.path.dirname(os.path.abspath(__file__))); G = json.load(open("dados.json"))["gols"]
SR = 48000; X = "../../sfx"; dur = lambda a: 2 if a == "2013" else 1.5 if a == "2026" else 1; t = 2.0; ANOS = []
for a in G: ANOS.append((a, t)); t += dur(a)
FIM = t; DUR = FIM + 5.5; N = int(SR * DUR)
def le(p, ini=0, d=None, af="anull"): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ini), *(["-t", str(d)] if d else []), "-i", p, "-af", af, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def acha(n):
    r = [p for p in glob.glob(f"{X}/**/*", recursive=True) if os.path.basename(p).startswith(n) and p.endswith((".mp3", ".wav"))]; assert r, n; return min(r, key=len)
sfx = np.zeros((N + SR * 6, 2), np.float32); usados = {}
def poe(nome, t, vol, antes=.03, depois=.6):
    """toca o efeito com o pico no segundo t; antes/depois = segundos em volta do pico, com fade nas pontas (nada é cortado seco)"""
    if nome not in usados: usados[nome] = le(acha(nome))
    s = usados[nome]; e = np.abs(s).max(1); p = int(np.argmax(e)); a = max(0, p - int(antes * SR)); s = s[a:p + int(depois * SR)].copy(); s /= max(e.max(), 1e-6)
    fi, fo = max(2, min(int(.012 * SR) if antes < .1 else int(antes * SR * .5), p - a or 2)), min(int(min(depois * .7, 1.2) * SR), len(s)); s[:fi] *= np.linspace(0, 1, fi)[:, None]; s[-fo:] *= (np.linspace(1, 0, fo) ** 1.6)[:, None]
    i = int(t * SR) - (p - a)
    if i < 0: s = s[-i:]; i = 0
    sfx[i:i + len(s)] += s * vol
S = [f"Shutter Câmera{n}_" for n in (6, 12, 14, 2, 10)]; WH = ["Whoosh Fino2", "Whoosh Swipe13", "Whoosh Fino5", "Whoosh Swipe9", "Whoosh Fino8", "Whoosh Swipe7", "Whoosh Fino3"]; ERA = ("2003", "2009", "2019", "2021", "2023")
# abertura: impacto no 1º quadro, rajada de fotos, título e bloco branco
poe("Impacto Hit2", .04, .6, .03, 1.0); [poe(S[i % 5], .1 + i / 10, .2, .012, .12) for i in range(17)]; poe("Impacto Curto2", .16, .4, .02, .5); poe("Riser Ouro Curto", 1.97, .3, 1.2, .15)
for n, (a, t) in enumerate(ANOS):
    if a in ERA or n == 0: poe("Whoosh Vibrante" if n % 2 else "Whoosh Gelo_" if n else "Whoosh Hit3", t + .02, .42, .22, .45); poe("Impacto Hit4", t + .03, .3, .02, .6)
    else: poe(WH[n % 7], t + .01, .26, .12, .25)
    for i in range(5): poe(S[(i + n) % 5], t + i * .0667, .2, .012, .1)
    poe("Futurista Click3" if n % 2 else "Futurista Click8", t + .3335, .22, .02, .2)
    poe(("Impacto Curto", "Impacto Curto2", "Impacto Distorcido3")[n % 3], t + .3335, .42 + .2 * G[a] / 69, .02, .45)   # o número trava: quanto mais gols, mais forte
    if a == "2013": poe("Cinematic Impacto5", t + .3335, .55, .03, 1.5); poe("Whoosh Mágico2", t + .6, .28, .2, .8); [poe(S[i], t + 1 + i * .0667, .22, .012, .12) for i in range(4)]
    if a == "2026": [poe(S[i], t + 1 + i * .0667, .22, .012, .12) for i in range(4)]
for i in range(22): poe(S[i % 5], FIM + i / 15, .12 + .008 * i, .012, .1)
poe("Whoosh Hit3", FIM + .02, .4, .22, .45); poe("Riser Whoosh Perfeito", FIM + 1.47, .42, 1.6, .12)
poe("Cinematic Impacto2", FIM + 1.5, .75, .03, 3.2); poe("Impacto Grave", FIM + 1.5, .55, .03, 3); poe("Whoosh Fino6", FIM + 2.5, .3, .15, .4); poe("Impacto Curto", FIM + 2.55, .42, .02, .6)
K = 120.2246 / 120; bat = 60 / 120.2246; ini = .121 + 16 * bat                                # começa num compasso
m = le("assets/music/trilha.mp3", ini, DUR * K + .5, f"atempo={1/K}")[:N]; x = np.arange(len(m)) / SR; m /= np.abs(m).max()
g = np.clip(x / .02, 0, 1) * np.clip((DUR - .05 - x) / 2.6, 0, 1) ** .8 * np.where(x < 2, .8, 1); g *= np.where((x > FIM + 1.32) & (x < FIM + 1.49), .25, 1)
q = le(acha("Gritos Comemorando_"), 1, 5); y = np.arange(len(q)) / SR; q *= (np.clip(y / .5, 0, 1) * np.clip((4 - y) / 2.4, 0, 1) ** 1.3)[:, None] * .22 / np.abs(q).max(); i = int((FIM + 1.45) * SR); sfx[i:i + len(q)] += q
env = np.convolve(np.abs(sfx[:N]).max(1), np.ones(2880) / 2880, "same"); duck = 1 - .4 * np.clip(env / .35, 0, 1)
mix = np.zeros((N, 2), np.float32); mix[:len(m)] = m * (g * duck[:len(m)])[:, None] * .62; mix += sfx[:N] * .8; f = int(.3 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
mix = np.tanh(mix * 1.05); w = wave.open("som.wav", "wb"); w.setparams((2, 2, SR, N, "NONE", "")); w.writeframes((mix * 32000).astype("<i2").tobytes()); print("ok", DUR, np.abs(mix).max())
