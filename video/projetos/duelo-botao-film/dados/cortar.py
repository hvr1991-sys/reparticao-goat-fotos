"""Corta as pausas do bruto (SDR) e gera assets/video/base.mp4 (enquadrado, cor corrigida) + base.wav (emendas com crossfade).
Uso: python3 dados/cortar.py sdr.mp4"""
import json, subprocess, sys
src = sys.argv[1]
INI, FIM = 3.70, 145.45
sil = [(0.21,1.05),(1.22,4.23),(20.54,20.98),(21.07,22.45),(26.18,27.04),(31.89,32.42),(32.42,33.59),
       (33.84,34.27),(36.58,37.30),(37.44,38.38),(51.73,52.20),(54.07,54.80),(56.38,57.27),(65.90,66.35),(74.60,75.18),
       (76.73,77.18),(85.77,86.23),(100.15,101.18),(109.07,109.54),(109.96,110.63),(115.60,116.04),
       (116.89,117.62),(123.90,124.92),(125.39,126.47),(130.59,131.20),(136.83,137.47)]
PAD = 0.12
# extra: risos longos sem fala que não acrescentam
extra = [(16.2, 18.6)]
cuts = []
for a, b in sil + extra:
    a2, b2 = a + PAD, b - PAD
    if b2 - a2 >= 0.22: cuts.append((a2, b2))
cuts.sort()
keep, t = [], INI
for a, b in cuts:
    if b <= INI or a >= FIM: continue
    if a > t: keep.append((round(t, 3), round(a, 3)))
    t = max(t, b)
keep.append((round(t, 3), FIM))
keep = [k for k in keep if k[1] - k[0] > 0.15]
mapa, o = [], 0.0
for a, b in keep:
    mapa.append([a, b, round(o, 3)]); o += b - a
json.dump(mapa, open("dados/mapa.json", "w"))
print(len(keep), "trechos, duração", round(o, 2))
GRADE = ("curves=master='0/0 0.05/0.03 0.4/0.42 0.85/0.9 1/1',colorbalance=rs=-0.02:gs=0.01:bs=0.02:rh=-0.04:bh=0.02,"
         "eq=contrast=1.07:saturation=1.12:gamma=1.01,unsharp=5:5:0.5,vignette=PI/6")
sel = "+".join(f"between(t,{a},{b})" for a, b in keep)
vf = f"select='{sel}',setpts=N/FRAME_RATE/TB,crop=864:1536:148:164,scale=1080:1920:flags=lanczos,{GRADE}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", vf, "-r", "30", "-c:v", "libx264", "-preset", "fast",
                "-crf", "15", "-pix_fmt", "yuv420p", "assets/video/base.mp4"], check=True)
# áudio: cada trecho com 0,125 s a mais nas pontas, fade 0,25 s, sobreposto ao vizinho (crossfade)
X = 0.125
parts, labels = [], []
for i, (a, b) in enumerate(keep):
    s, e = max(0, a - X), b + X
    d = e - s
    pos = mapa[i][2] - (a - s)
    parts.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d={2*X},afade=t=out:st={d-2*X}:d={2*X},"
                 f"adelay={int(max(0,pos)*1000)}|{int(max(0,pos)*1000)}[a{i}]")
    labels.append(f"[a{i}]")
fc = ";".join(parts) + ";" + "".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{o}[out]"
open("dados/fc_audio.txt", "w").write(fc)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex_script", "dados/fc_audio.txt", "-map", "[out]",
                "-ar", "48000", "-ac", "2", "assets/video/base.wav"], check=True)
