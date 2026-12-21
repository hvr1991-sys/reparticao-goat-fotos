import subprocess, sys
sys.path.insert(0, "/home/user/reparticao-goat-fotos/video/tools")
from rapido import quadro_x
S = sys.argv[1]
B = S + "/brutos/"
MOSCA = "/home/user/reparticao-goat-fotos/kit/artes-goat/img/mosca-goat.png"
A, Z = 10.0, 25.0
# centro horizontal (0–1) da bola no gol 3, tempo do original; "c" = corte de cena
kf = [[10.0, .515, "s"], [10.5, .50, "s"], [11.0, .48, "s"], [12.0, .46, "s"], [12.5, .44, "s"], [14.7, .44, "s"],
      [14.733, .52, "c"], [16.083, .62, "c"], [16.5, .65, "s"], [17.0, .66, "s"], [17.5, .64, "s"], [18.0, .62, "s"],
      [18.8, .64, "s"], [19.6, .26, "l"], [20.0, .25, "s"], [20.5, .28, "s"], [21.5, .28, "s"], [22.5, .30, "s"],
      [23.0, .40, "s"], [23.5, .43, "s"], [25.0, .43, "s"]]  # v2: câmera à direita na finalização (ajuste 1)
iw, ih, ow = 1920, 1080, 608
linhas, t = [], 0.0
while t < Z - A + 0.05:
    x = min(max(quadro_x(kf, A + t) * iw - ow / 2, 0), iw - ow)
    linhas.append(f"{t:.4f} crop x {int(x)};")
    t += 1 / 60
open("quadro3.cmd", "w").write("\n".join(linhas) + "\n")
fade = 0.08
def af(d): return f"aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d={fade},afade=t=out:st={d - fade:.3f}:d={fade}"
fc = (f"[0:v]trim={A}:{Z},setpts=PTS-STARTPTS,scale=1080:1920,setsar=1,fps=60,format=yuv420p[v0];"
      f"[1:v]trim={A}:{Z},setpts=PTS-STARTPTS,scale=1080:1920,setsar=1,fps=60,format=yuv420p[v1];"
      f"[2:v]trim={A}:{Z},setpts=PTS-STARTPTS,sendcmd=f=quadro3.cmd,crop={ow}:{ih}:0:0,scale=1080:1920:flags=lanczos,setsar=1,fps=60,format=yuv420p[c3];"
      f"[3:v]scale=150:-1,format=rgba[m];[c3][m]overlay=874:150:shortest=1[v2];"
      + "".join(f"[{i}:a]atrim={A}:{Z},asetpts=PTS-STARTPTS,{af(Z - A)}[a{i}];" for i in range(3))
      + "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", B + "gol1.mp4", "-i", B + "gol2.mp4", "-i", B + "gol3.mp4", "-loop", "1", "-i", MOSCA,
                "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
                "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-c:a", "pcm_s16le", "montado.mkv"], check=True)
