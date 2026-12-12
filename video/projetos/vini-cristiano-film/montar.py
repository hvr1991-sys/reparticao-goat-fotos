"""Monta assets/video/base.mp4: bruto do Vini sem pausas + trecho da entrevista do CR7 (apoio) em cartão 4:5.
Áudio com crossfade curto (~0,24 s) em cada emenda, sem deslocar a imagem.
Rodar: python3 montar.py  (precisa de assets/bruto-sdr.mp4 e assets/apoio.mp4)"""
import json, subprocess

X = 0.12  # metade do crossfade de áudio
# (fonte, início, fim)
SEG = [
    ("p", 0.0, 5.74),     # "O Cristiano Ronaldo falou ... canal GOAT."
    ("a", 22.9, 31.95),   # CR7: "o meu objetivo ... é chegar a mil gols, mas não com obsessão ... é o que vai acontecer"
    ("p", 5.86, 12.84),
    ("p", 13.1, 17.78),
    ("p", 17.88, 20.34),
    ("p", 20.52, 40.6),
]
GAIN = {"p": 0.0, "a": 7.2}  # dB, iguala a entrevista à voz do apresentador

vf, af, mix, t, mapa = [], [], [], 0.0, []
for i, (src, a, b) in enumerate(SEG):
    d = b - a
    k = 0 if src == "p" else 1
    if src == "p":
        vf.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,format=yuv420p,setsar=1[v{i}]")
    else:
        vf.append(
            f"[1:v]trim={a}:{b},setpts=PTS-STARTPTS,fps=30,split[a{i}][b{i}];"
            f"[a{i}]scale=-2:1920,crop=1080:1920,boxblur=40:2,eq=brightness=-0.22:saturation=0.8[bg{i}];"
            f"[b{i}]crop=576:720:224:0,scale=1000:1250:flags=lanczos,unsharp=5:5:0.6[fg{i}];"
            f"[bg{i}][fg{i}]overlay=40:330,format=yuv420p,setsar=1[v{i}]")
    # áudio estendido X antes/depois (quando existe material) com fades, posicionado na linha do tempo
    aa, bb = max(0.0, a - X), b + X
    pre = a - aa
    af.append(f"[{k}:a]atrim={aa}:{bb},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
              f"volume={GAIN[src]}dB,afade=t=in:d={2*X if i else 0.02},afade=t=out:st={bb-aa-2*X}:d={2*X},"
              f"adelay={int(round((t-pre)*1000)) if i else 0}:all=1[x{i}]")
    mix.append(f"[x{i}]")
    mapa.append([src, a, b, round(t, 3)])
    t += d

fc = ";".join(vf + af) + ";" + "".join(f"[v{i}]" for i in range(len(SEG))) + f"concat=n={len(SEG)}:v=1:a=0[v];" \
    + "".join(mix) + f"amix=inputs={len(SEG)}:normalize=0:duration=longest,atrim=0:{t}[aout]"
open("dados/fc.txt", "w").write(fc)
json.dump({"dur": round(t, 3), "seg": mapa}, open("dados/mapa.json", "w"), indent=1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/bruto-sdr.mp4", "-i", "assets/apoio.mp4",
                "-filter_complex_script", "dados/fc.txt", "-map", "[v]", "-map", "[aout]",
                "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-c:a", "aac", "-b:a", "256k",
                "assets/video/base.mp4"], check=True)
print("base.mp4", round(t, 2), "s")
