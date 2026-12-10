"""Corta as pausas da fala (deixa ~0,14 s) e gera assets/presenter.mp4 + cortes.json (mapa original→editado).
Uso: python3 cortes.py <bruto.mp4> <fala.wav>"""
import json, re, subprocess, sys
src, wav = sys.argv[1], sys.argv[2]
FIM = 124.45
out = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=noise=-38dB:d=0.28", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
segs, cur = [], 0.0
for s, e in zip(st, en):
    if e >= FIM: break
    segs.append((cur, s + 0.07)); cur = e - 0.07
segs.append((cur, FIM))
segs = [(round(a, 3), round(b, 3)) for a, b in segs if b - a > 0.1]
json.dump(segs, open("cortes.json", "w"))
F = 0.03
fc = []
for i, (a, b) in enumerate(segs):
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={F},afade=t=out:st={b-a-F:.3f}:d={F}[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-g", "30", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "assets/presenter.mp4"], check=True)
print(len(segs), "trechos; duração", round(sum(b - a for a, b in segs), 2))
