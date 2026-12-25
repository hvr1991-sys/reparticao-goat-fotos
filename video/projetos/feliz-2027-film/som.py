#!/usr/bin/env python3
"""Trilha + torcida + efeitos -> som.wav. + narração do Davi. Uso: som.py <pasta dos vídeos> [--sem-voz]. Música: "EDM Detection Mode" (Kevin MacLeod, CC BY 4.0) levada de 128 a 120 BPM (1 segundo = 2 batidas); a virada cai nos 22 s; sob os gols, um trecho cheio da mesma música."""
import subprocess, glob, numpy as np, wave, os, sys
V = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR, DUR = 48000, 29.5; N = int(SR * DUR); X = "../../sfx"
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
O = 12  # atraso da contagem 7…1 e dos cartazes (desenhados para começar no 3), por causa dos 5 s por gol
G, CORTE, CHUTE = 5, (2.9, 3.5, 3.0), (1.3, 1.15, 1.05)  # segundos por gol; entrada da comemoração; toque na bola
K = 120 / 128; vira = 3 * G; ini = 15.027 - 7 * K; ini0 = 45.027 - vira * K  # as duas partes caem no compasso
a1 = le("assets/music/trilha.mp3", ini0, vira * K + .1, f"atempo={K}")[:vira * SR]; a2 = le("assets/music/trilha.mp3", ini, (DUR - vira) * K + .5, f"atempo={K}")
f0 = int(.02 * SR); a1[-f0:] *= np.linspace(1, 0, f0)[:, None]; m = np.concatenate([a1, a2])[:N]; t = np.arange(len(m)) / SR
g = np.where(t < vira, .48, np.where(t < 9.9 + O, 1.5, 1.0)) * np.clip(t / .02, 0, 1) * np.clip((DUR - .05 - t) / 2.2, 0, 1) ** .8
g *= np.where((t > 9.75 + O) & (t < 9.99 + O), .35, 1)  # respiro antes da virada
# torcida de verdade: a explosão cai na bola na rede (990 e 992: fab; 991: dezessete)
torc = np.zeros((N, 2), np.float32)
for k, (arq, de) in enumerate((("fab", 7.0 - 1.5), ("dezessete", 2.9 - 2.1), ("fab", .02))):
    q = le(f"{V}/{arq}.mp4", de, G + .5); x = np.arange(len(q)) / SR; q *= (np.clip(x / .12, 0, 1) * np.clip((len(q) / SR - x) / .5, 0, 1))[:, None] * .34 / max(np.sqrt((q ** 2).mean()) * 3.5, 1e-6); a = k * G * SR; torc[a:a + len(q)] += q
S = [f"Shutter Câmera{n}_" for n in (3, 5, 7, 17, 11)]
for k in range(3):  # 10, 9, 8: batida do número, número que encolhe, chute e corte para a comemoração
    i = k * G; poe("Impacto Hit3" if k == 0 else "Impacto Hit5", i + .03, .6 if k == 0 else .5, .03, .7); poe("Whoosh Fino_", i + .72, .22, .2, .3)
    poe("Impacto Curto", i + CHUTE[k], .4, .02, .35); poe(f"Whoosh Swipe{10 if k % 2 else 12}", i + CORTE[k] - .02, .34, .15, .3); poe("Impacto Curto", i + CORTE[k], .3, .03, .4)
_poe = poe
def poe(nome, t, *a): _poe(nome, t + O, *a)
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
# narração (Davi Monteiro, Magnific): uma gravação só, cada frase posta no segundo do lance ou letreiro. (início e fim na gravação, segundo no vídeo)
FALAS = [(0, 1.05, .04), (1.43, 2.34, 1.2), (2.70, 4.82, 2.4), (5.14, 6.04, 5.03), (6.39, 7.16, 6.02), (7.40, 8.09, 7.0), (8.31, 9.98, 8.0), (10.31, 11.16, 10.03), (11.45, 13.06, 11.05), (13.34, 15.11, 13.0),
  (15.36, 16.25, 15.02), (16.55, 17.22, 16.02), (17.42, 18.06, 17.02), (18.29, 18.85, 18.02), (19.09, 19.68, 19.02), (19.87, 20.54, 20.02), (20.77, 21.20, 21.02),
  (21.40, 21.93, 22.05), (22.17, 23.88, 22.95), (24.07, 25.36, 25.35), (25.58, 26.41, 26.95), (26.65, 27.61, 28.15)]
voz = np.zeros((N, 2), np.float32)
if "--sem-voz" not in sys.argv:
    nar = le("assets/narracao-davi.mp3", 0, None, "highpass=f=85,equalizer=f=3500:t=q:w=1:g=2.5,acompressor=threshold=0.12:ratio=3:attack=5:release=90:makeup=1.5")
    for a, b, onde in FALAS:
        s = nar[max(0, int((a - .03) * SR)):int((b + .05) * SR)].copy(); f1 = int(.015 * SR); f2 = int(.05 * SR); s[:f1] *= np.linspace(0, 1, f1)[:, None]; s[-f2:] *= np.linspace(1, 0, f2)[:, None]
        s *= .2 / np.sqrt((s[np.abs(s).max(1) > .03] ** 2).mean()); i = max(0, int((onde - .03) * SR)); s = s[:N - i]; voz[i:i + len(s)] += s  # mesmo volume em todas as frases
ab = np.convolve((np.abs(voz).max(1) > .01).astype(np.float32), np.ones(int(.24 * SR)) / int(.24 * SR), "same").clip(0, .5) * 2  # 1 enquanto a voz fala: a trilha e a torcida abaixam
baixa = lambda q: (1 - q * ab)[:, None]
mix = np.zeros((N, 2), np.float32); mix[:len(m)] = m * (g * duck[:len(m)])[:, None] * .62; mix = mix * baixa(.72) + torc * baixa(.6) + sfx[:N] * .8 * baixa(.45) + voz * 1.25; f = int(.25 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
if os.environ.get("VOZ"): wave_ = wave.open(os.environ["VOZ"], "wb"); wave_.setparams((2, 2, SR, N, "NONE", "")); wave_.writeframes((voz.clip(-1, 1) * 32000).astype("<i2").tobytes()); wave_.close()
mix = np.tanh(mix * 1.05); w = wave.open("som.wav", "wb"); w.setparams((2, 2, SR, N, "NONE", "")); w.writeframes((mix * 32000).astype("<i2").tobytes()); print("ok", np.abs(mix).max())
