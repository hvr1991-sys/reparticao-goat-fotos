"""Corta as pausas do bruto (SDR): vídeo em corte seco, áudio com crossfade curto em cada emenda.
Gera assets/presenter.mp4, cortes.json (segmentos e mapa de tempos) e palavras.json (tempos já no vídeo cortado).
Uso: python3 cortar.py sdr.mp4 fala.words.json"""
import json, subprocess, sys
SEG = [(0.15,3.72),(4.10,4.85),(5.65,7.30),(7.85,8.55),(9.10,10.00),(13.15,17.55),(17.90,18.75),
       (19.70,20.45),(20.90,22.65),(23.20,24.00),(24.70,25.68),(27.92,29.45),(31.00,32.20),(33.20,35.40),
       (36.60,39.72),(40.25,44.90),(45.05,47.70),(48.15,49.45),(51.05,52.45),(58.62,60.95)]
D = 0.2  # crossfade de áudio em cada emenda
FIM = 1.3  # último quadro parado no fim, para o resumo "o narrador perfeito" ser lido
src, words = sys.argv[1], sys.argv[2]
n = len(SEG); off = []; o = 0
for s, e in SEG: off.append(o); o += (e - s) - D
total = o + D + FIM
fc = []
for i, (s, e) in enumerate(SEG):
    vs = s + (D/2 if i else 0); ve = e - (D/2 if i < n-1 else 0)
    fc.append(f"[0:v]trim={vs:.3f}:{ve:.3f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}]")
fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration={FIM}[v]")
last = "a0"
for i in range(1, n):
    fc.append(f"[{last}][a{i}]acrossfade=d={D}:c1=tri:c2=tri[x{i}]"); last = f"x{i}"
fc.append(f"[{last}]apad=pad_dur={FIM}[af]"); last = "af"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",src,"-filter_complex",";".join(fc),"-map","[v]","-map",f"[{last}]",
    "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","256k","-ar","48000",
    "assets/presenter.mp4"], check=True)
cortes = [round(off[i] + D/2, 3) for i in range(1, n)]
def novo(t):
    for i, (s, e) in enumerate(SEG):
        if s - 0.05 <= t <= e + 0.05: return round(min(max(t, s), e) - s + off[i], 3)
    return None
ws = []
for w in json.load(open(words)):
    a, b = novo(w["start"]), novo(w["end"])
    if a is not None and b is not None: ws.append({"w": w["w"], "a": a, "b": b, "seg": w["seg"]})
json.dump({"seg": SEG, "off": off, "D": D, "total": round(total, 3), "cortes": cortes}, open("cortes.json","w"), indent=1)
json.dump(ws, open("palavras.json","w"), ensure_ascii=False, indent=0)
print("total", round(total, 2), "cortes", cortes)
print(" ".join(f"{w['w']}[{w['a']}]" for w in ws))
