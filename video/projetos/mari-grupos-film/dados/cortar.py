"""Corta as pausas do bruto (SDR) a partir de dados/sil.txt (silencedetect: fim, duração).
Gera dados/cortes.json, dados/mapa.json e dados/fc.txt (filtro ffmpeg com fade de 30 ms em cada emenda)."""
import json
sil = [tuple(map(float, l.split())) for l in open("dados/sil.txt")]
INI, FIM = 2.0, 139.4
keep, a = [], INI
for e, d in sil:
    s = e - d
    if d < 0.24 or s < INI or e > FIM: continue
    keep.append((a, s + 0.08)); a = e - 0.06
keep.append((a, FIM))
keep = [(round(x, 3), round(y, 3)) for x, y in keep if y - x > 0.1]
mapa, t = [], 0
for x, y in keep: mapa.append([x, y, round(t, 3)]); t += y - x
json.dump(keep, open("dados/cortes.json", "w")); json.dump(mapa, open("dados/mapa.json", "w"))
fc = []
for i, (x, y) in enumerate(keep):
    fc.append(f"[0:v]trim={x}:{y},setpts=PTS-STARTPTS[v{i}];")
    fc.append(f"[0:a]atrim={x}:{y},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={round(y-x-0.03,3)}:d=0.03[a{i}];")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[v][a]")
open("dados/fc.txt", "w").write("\n".join(fc))
print(len(keep), "trechos, duração", round(t, 2))
