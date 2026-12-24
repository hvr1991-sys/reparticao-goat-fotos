"""Som do vídeo: narração + falas originais + trilha + efeitos, no tempo de som.json. Uso: python3 mix.py -> som.wav (-14 LUFS)"""
import json, subprocess, re, numpy as np
D = json.load(open("som.json")); SR = 48000; N = int(D["DUR"] * SR)
def ler(f, a=0, d=None, filtro="anull"):
    c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", f, "-af", filtro, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def nivel(x, alvo):
    r = np.sqrt((x[: len(x) // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean((1, 2))); r = r[r > r.max() * .15]; return x * 10 ** (alvo / 20) / np.sqrt((r ** 2).mean())
def lufs(x, alvo):
    """cada bloco de voz na mesma altura percebida (a gravação tem frases até 11 dB mais baixas que as outras)"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode()
    return x * 10 ** ((alvo - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])) / 20)
def fade(x, i, o):
    i, o = int(i * SR), int(o * SR); x[:i] *= np.linspace(0, 1, i)[:, None]; x[-o:] *= np.linspace(1, 0, o)[:, None]; return x
def por(mix, x, t, g=1):
    a = max(0, int(t * SR)); x = x[: max(0, len(mix) - a)]; mix[a:a + len(x)] += x * g
voz, sfx = np.zeros((N, 2)), np.zeros((N, 2)); fala = np.zeros(N)
V = ler("assets/voz/n.mp3", filtro="highpass=f=70")
V = np.concatenate([V, np.zeros((65 * SR - len(V), 2), np.float32), ler("assets/voz/n2.mp3", filtro="highpass=f=70")])  # locução do ajuste 3 começa aos 65 s
for i, (t, a, b) in enumerate(D["voz"]):
    por(voz, fade(lufs(V[int(a * SR) - 1200:int(b * SR) + 2400].copy(), -15 if i in (11, 12) else -17), .02, .04), t - .025); fala[int(t * SR):int((t + b - a) * SR)] = 1
for t, f, a, b in D["fala"]:
    por(voz, fade(lufs(ler(f"assets/brutos/{f}.mp4", a, b - a + (.03 if f == "01" else .3), "highpass=f=80"), -18.5 if f in ("01", "02") else -17.5), .03, .04 if f == "01" else .32), t); fala[int(t * SR):int((t + b - a + .1) * SR)] = 1.25
E = {n: ler(f"assets/sfx-limpo/{n}.wav") for n in "rasgo0 rasgo1 rasgo2 vento letra digita cola foto fita batida torcida".split()}
G = dict(rasgo=.30, letra=.13, digita=.10, cola=.22, foto=.16, fita=.16, adesivo=.20)
for n, t, v in D["som"]:
    if n.startswith("rasgo"): por(sfx, E[n], t, G["rasgo"]); por(sfx, E["vento"], t + .1, .12)
    elif n == "adesivo": por(sfx, E["vento"], t - .12, G[n]); por(sfx, E["batida"], t + .24, G[n])
    else: por(sfx, E[n], t, G[n] * v)
for t in [D["fala"][0][0] + .9, D["fala"][1][0] + 1.2, D["voz"][9][0] + 1.5, D["voz"][13][0], D["voz"][16][0] + 2, D["voz"][17][0]]: por(sfx, E["torcida"], t, .07)
# trilha: baixa enquanto alguém fala, sobe no fim; começa numa batida (101 BPM, primeira batida em 0,539 s)
m = nivel(ler("assets/music/trilha.mp3", .539 + 13 * 60 / 101, D["DUR"]), -18)[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
k = int(.35 * SR); env = np.convolve(np.pad(fala, k, mode="edge"), np.hanning(k) / np.hanning(k).sum(), "same")[k:-k]
mix = voz + sfx + m * (10 ** ((0 - 13 * np.clip(env, 0, 1.3)) / 20))[:, None]
fade(mix, .005, 1.1); mix.astype("<f4").tofile("/tmp/mix.raw"); R = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "/tmp/mix.raw"]
pre = "acompressor=threshold=-16dB:ratio=2.5:attack=8:release=120,alimiter=limit=0.8:level=0"
j = json.loads(re.search(r"\{[^{}]*\}\s*$", subprocess.run(["ffmpeg", "-hide_banner", *R, "-af", pre + ",loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr)[0])
g = -14 - float(j["input_i"])
subprocess.run(["ffmpeg", "-v", "error", "-y", *R, "-af", f"{pre},volume={g}dB,alimiter=limit=0.84:level=0:attack=2:release=60", "-ar", str(SR), "som.wav"], check=True)
print(subprocess.run("ffmpeg -hide_banner -i som.wav -af ebur128=peak=true -f null - 2>&1 | grep -E ' I:|Peak:|LRA:' | tail -3", shell=True, capture_output=True, text=True).stdout)
