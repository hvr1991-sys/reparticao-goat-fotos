"""Corta as pausas do bruto (SDR) com crossfade curto no áudio. Gera assets/presenter.mp4 e corte.json (mapa de tempos)."""
import json, subprocess, sys
SRC = sys.argv[1]
SIL = [(8.62,8.976),(20.11,20.441),(25.59,25.848),(26.56,26.904),(30.61,31.005),(34.31,34.582),(36.35,36.632),
       (38.47,38.813),(41.85,42.296),(44.79,45.039),(56.36,56.627),(63.93,64.214),(67.64,68.036),(70.58,70.835),
       (76.37,76.725),(86.13,86.414)]
PAD, D, FIM = 0.12, 0.15, 90.166
segs, a = [], 0.0
for s, e in SIL:
    segs.append((a, s + PAD)); a = e - PAD
segs.append((a, FIM))
n = len(segs)
fc, out_t, t = [], [], 0.0
for i, (s, e) in enumerate(segs):
    vs = s + (D/2 if i else 0); ve = e - (D/2 if i < n-1 else 0)
    fc.append(f"[0:v]trim={vs:.3f}:{ve:.3f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}]")
    out_t.append({"orig": [round(vs,3), round(ve,3)], "ed": [round(t,3), round(t+ve-vs,3)]}); t += ve - vs
fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]")
prev = "a0"
for i in range(1, n):
    fc.append(f"[{prev}][a{i}]acrossfade=d={D}:c1=tri:c2=tri[x{i}]"); prev = f"x{i}"
subprocess.run(["ffmpeg","-v","error","-y","-i",SRC,"-filter_complex",";".join(fc),"-map","[v]","-map",f"[{prev}]",
                "-c:v","libx264","-preset","fast","-crf","16","-r","30","-c:a","aac","-b:a","256k","assets/presenter.mp4"],check=True)
json.dump(out_t, open("corte.json","w"), indent=1)
print("duração editada", round(t,3))
