"""Monta assets/video/base.mp4: bruto do Henrique (já em 1080x1920) sem pausas nem respiros.
Fala detectada pela energia (20 ms, limiar -29 dB, abaixo do respiro; piso da sala ~-40 dB); silêncios >= 0,16 s são cortados,
deixando 0,07 s antes e 0,10 s depois da fala. Áudio com crossfade curto (~0,24 s) em cada emenda.
Rodar: python3 montar.py  (precisa de assets/bruto1080.mp4)"""
import json, subprocess
import numpy as np

INI, FIM = 4.18, 124.55       # primeira e última fala
# tomadas repetidas: fica só a segunda (1ª tropeça em "…Ronaldo e…" e em "se sai daí")
EXCL = [(81.0, 87.72), (97.5, 104.02)]
TH, MINSIL, PRE, POS = -29, 0.16, 0.07, 0.10
X = 0.12                      # metade do crossfade de áudio

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "assets/bruto1080.mp4", "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
hop = 320
n = len(x) // hop
db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
fala = db > TH
for a, b in EXCL:
    fala[int(a * 50):int(b * 50)] = False
# trechos de fala
seg, i = [], int(INI * 50)
while i < int(FIM * 50):
    if fala[i]:
        j = i
        while j < n and (fala[j] or (j + int(MINSIL * 50) < n and fala[j:j + int(MINSIL * 50)].any())):
            j += 1
        seg.append([i / 50, j / 50])
        i = j
    i += 1
cl = lambda v: next((b for a, b in EXCL if a <= v < b), v)
seg = [[max(INI, cl(a - PRE)), min(FIM, b + POS)] for a, b in seg if b - a > 0.06]
# junta trechos que se sobrepõem depois do respiro
m = []
for a, b in seg:
    if m and a - m[-1][1] < 0.08:
        m[-1][1] = b
    else:
        m.append([a, b])
SEG = [(round(a, 2), round(b, 2)) for a, b in m]

vf, af, mix, t, mapa = [], [], [], 0.0, []
for k, (a, b) in enumerate(SEG):
    d = b - a
    vf.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[v{k}]")
    aa, bb = max(0.0, a - X), b + X
    pre = a - aa
    af.append(f"[0:a]atrim={aa}:{bb},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
              f"afade=t=in:d={2*X if k else 0.02},afade=t=out:st={bb-aa-2*X:.3f}:d={2*X},"
              f"adelay={int(round((t-pre)*1000)) if k else 0}:all=1[x{k}]")
    mix.append(f"[x{k}]")
    mapa.append([a, b, round(t, 3)])
    t += d

fc = ";".join(vf + af) + ";" + "".join(f"[v{k}]" for k in range(len(SEG))) + f"concat=n={len(SEG)}:v=1:a=0[v];" \
    + "".join(mix) + f"amix=inputs={len(SEG)}:normalize=0:duration=longest,atrim=0:{t:.3f}[aout]"
open("dados/fc.txt", "w").write(fc)
json.dump({"dur": round(t, 3), "seg": mapa}, open("dados/mapa.json", "w"), indent=1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/bruto1080.mp4", "-filter_complex_script", "dados/fc.txt",
                "-map", "[v]", "-map", "[aout]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-c:a", "aac", "-b:a", "256k",
                "assets/video/base.mp4"], check=True)
print("base.mp4", round(t, 2), "s,", len(SEG), "trechos")
