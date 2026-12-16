"""Discurso Cristiano: legenda em português numa caixa preta fixa que cobre a legenda original em inglês.
Uso (na pasta do projeto): python3 gerar.py bruto/bruto.mp4 saida.mp4"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tools"))
from rapido import caixa_ass, ass_tempo, FONTES
from PIL import ImageFont

W, H = 1080, 1920
BOX = (48, 1238, 1032, 1522)   # cobre todas as linhas da legenda original (x 78–1010, y 1250–1510)
FIM_ORIGINAL = 36.4            # a legenda original some aqui
TAM = 96
AMARELO, BRANCO = "&H18D3FF&", "&HFFFFFF&"
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
MOSCA = os.path.join(RAIZ, "kit/artes-goat/img/mosca-goat.png")

fonte = ImageFont.truetype(os.path.join(FONTES, "BarlowCondensed-Bold.ttf"), TAM)
escala = TAM / sum(fonte.getmetrics())


def quebra(ps, maxw=(BOX[2] - BOX[0] - 90) / escala):
    """Divide em até 2 linhas equilibradas."""
    if fonte.getlength(" ".join(ps)) <= maxw * 0.75 or len(ps) < 3:
        return [ps]
    melhor = min(range(1, len(ps)), key=lambda k: abs(fonte.getlength(" ".join(ps[:k])) - fonte.getlength(" ".join(ps[k:]))))
    return [ps[:melhor], ps[melhor:]]


def gerar_ass(caminho):
    w = json.load(open("fala.words.json"))
    frases = json.load(open("frases.json"))
    bw, bh = BOX[2] - BOX[0], BOX[3] - BOX[1]
    cx, cy = (BOX[0] + BOX[2]) // 2, (BOX[1] + BOX[3]) // 2
    ev = [f"Dialogue: 0,{ass_tempo(0)},{ass_tempo(FIM_ORIGINAL)},L,,0,0,0,,{{\\an7\\pos({BOX[0]},{BOX[1]})\\p1\\bord0\\shad0\\1c&H0B0B0B&}}{caixa_ass(bw, bh)}{{\\p0}}"]
    for i, (texto, a, b) in enumerate(frases):
        ini = 0.0 if i == 0 else w[a]["start"] - 0.05
        fim = frases[i + 1] and (w[frases[i + 1][1]]["start"] - 0.05) if i + 1 < len(frases) else FIM_ORIGINAL
        fa, fb = w[a]["start"], w[b - 1]["end"]
        ps = texto.split()
        pesos = [len(p) + 1 for p in ps]
        tempos, t = [], fa
        for k in pesos:
            tempos.append(t); t += (fb - fa) * k / sum(pesos)
        linhas = quebra(ps)
        def montar(dest):
            out, j = [], 0
            for ln in linhas:
                pal = []
                for p in ln:
                    pal.append(f"{{\\c{AMARELO}}}{p}{{\\c{BRANCO}}}" if j == dest else p); j += 1
                out.append(" ".join(pal))
            return "\\N".join(out)
        marcos = [(ini, -1)] + [(max(ini, tempos[j]), j) for j in range(len(ps))] + [(fb + 0.25, -1)]
        marcos = [m for m in marcos if m[0] < fim]
        for k, (t0, dest) in enumerate(marcos):
            t1 = marcos[k + 1][0] if k + 1 < len(marcos) else fim
            if t1 - t0 < 0.01:
                continue
            ev.append(f"Dialogue: 1,{ass_tempo(t0)},{ass_tempo(t1)},L,,0,0,0,,{{\\an5\\pos({cx},{cy})\\c{BRANCO}\\bord0\\shad0}}{montar(dest)}")
    open(caminho, "w", encoding="utf-8").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Barlow Condensed,{TAM},&H00FFFFFF,&H00FFFFFF,&H000B0B0B,&H80000000,-1,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")


def sh(*a, saida=False):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-3000:])
    return r.stderr


if __name__ == "__main__":
    bruto, final = sys.argv[1], sys.argv[2]
    gerar_ass("legenda.ass")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", bruto], capture_output=True, text=True).stdout)
    fc = (f"[0:v]subtitles=legenda.ass:fontsdir={FONTES}[l];[1:v]scale=150:-1[m];"
          f"[l][m]overlay=W-56-150:150:shortest=1,format=yuv420p[v]")
    med = sh("ffmpeg", "-i", bruto, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-")
    m = json.loads(med[med.rindex("{"):])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    kbps = min(int(45 * 8 * 1024 * 1024 / dur / 1000 - 192), 8000)
    ent = ["-i", bruto, "-loop", "1", "-i", MOSCA]
    comum = ["-filter_complex", fc, "-map", "[v]", "-t", f"{dur}", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
             "-maxrate", "9M", "-bufsize", "12M", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    sh("ffmpeg", "-y", *ent, *comum, "-pass", "1", "-an", "-f", "null", "/dev/null")
    sh("ffmpeg", "-y", *ent, *comum, "-map", "0:a", "-af", ln, "-ar", "48000", "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)
    print(final, os.path.getsize(final) / 2**20, "MB")
