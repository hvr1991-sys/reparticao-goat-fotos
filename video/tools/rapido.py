"""Edição rápida GOAT: vídeo bruto + camada da tarja (feita no editor do painel) + mosca + legenda palavra a palavra.
Uso: python3 rapido.py bruto.mp4 --slug nome --cfg tarja.json [--camada camada.png] [--fixo fixo.png]
     [--foto foto.jpg] [--sem-legenda] [--nome arquivo.mp4] [--saida pasta]
tarja.json é o campo `tarja` do pedido (inicio, duracao, corte, legY, legTam, legCor).
camada.png e fixo.png são quadros 1080×1920 transparentes desenhados pelo painel (o que o dono viu na prévia).
Gera <slug>-com-legenda.mp4 (ou <slug>.mp4), ≤45 MB, −14 LUFS, e a capa .jpg."""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FONTES = os.path.join(AQUI, "fontes")
WHOOSH = os.path.join(RAIZ, "video/projetos/ceara94-film/assets/sfx-limpo/whoosh-short.wav")
W, H = 1080, 1920
COR = {"branco": "&HFFFFFF&", "amarelo": "&H18D3FF&"}  # ASS usa BGR


def opt(nome, padrao=None):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else padrao


def sh(*cmd, saida=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"falhou: {' '.join(cmd[:3])}…\n{r.stderr[-2000:]}")
    return r.stdout + r.stderr if saida else None


def ass_tempo(s):
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


def longe_da_tarja(y, tam, faixa):
    """Mesma regra do editor: se a legenda entra na faixa da tarja, pula para o lado mais perto (acima ou abaixo)."""
    if not faixa:
        return y
    a, b, m = faixa[0], faixa[1], round(tam * 0.62)
    if y + m <= a or y - m >= b:
        return y
    acima, abaixo = a - m, b + m
    return acima if acima - m >= 0 and (abaixo + m > H or y - acima <= abaixo - y) else abaixo


def legendas_ass(palavras, caminho, y, tam, cor):
    """Grupos de até 3 palavras numa linha só; a palavra dita fica na outra cor (karaokê exato pelo tempo do Whisper)."""
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(FONTES, "BarlowCondensed-Bold.ttf"), tam)
    largura = lambda ws: f.getlength(" ".join(w["w"].upper() for w in ws))
    base, dest = COR[cor], COR["branco" if cor == "amarelo" else "amarelo"]
    grupos, g = [], []
    for p in palavras:
        if g and (len(g) == 3 or largura(g + [p]) > W - 180 or p["start"] - g[-1]["end"] > 0.6 or g[-1]["w"][-1:] in ".?!,;:"):
            grupos.append(g)
            g = []
        g.append(p)
    if g:
        grupos.append(g)
    ev = []
    for g in grupos:
        txt = [p["w"].upper().replace("{", "").replace("}", "") for p in g]
        for i, p in enumerate(g):
            fim = g[i + 1]["start"] if i + 1 < len(g) else p["end"] + 0.25
            linha = " ".join(f"{{\\c{dest}}}{t}{{\\c{base}}}" if j == i else t for j, t in enumerate(txt))
            ev.append(f"Dialogue: 0,{ass_tempo(p['start'])},{ass_tempo(fim)},L,,0,0,0,,{{\\an5\\pos({W // 2},{y})\\c{base}}}{linha}")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Barlow Condensed,{tam},&H00FFFFFF,&H00FFFFFF,&H000B0B0B,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,5,70,70,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(ev) + "\n")


def main():
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and not sys.argv[i - 1].startswith("--")]
    ab = lambda v: v and os.path.abspath(v)
    bruto, slug = ab(args[0]), opt("--slug", "rapido")
    cfg = json.load(open(opt("--cfg"), encoding="utf-8"))
    camada, fixo, foto = ab(opt("--camada")), ab(opt("--fixo")), ab(opt("--foto"))
    legenda = "--sem-legenda" not in sys.argv
    saida = ab(opt("--saida", "."))
    tmp = os.path.join(saida, f".{slug}-tmp")
    os.makedirs(tmp, exist_ok=True)
    os.chdir(tmp)  # caminhos relativos no filtro subtitles evitam escapes

    info = json.loads(sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", bruto, saida=True))
    dur = float(info["format"]["duration"])
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    hdr = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if v.get("color_transfer") in ("arib-std-b67", "smpte2084") else "")
    fps = v.get("avg_frame_rate", "30/1") if v.get("avg_frame_rate", "0/0") != "0/0" else "30/1"
    cobrir = lambda h: f"scale={W}:{h}:force_original_aspect_ratio=increase,crop={W}:{h},setsar=1,format=yuv420p"

    # entradas na ordem: 0 bruto, [foto], [camada], [fixo]
    entradas = ["-i", bruto]
    if foto:  # tela dividida: vídeo em cima, foto embaixo, emenda escondida atrás da tarja
        corte = int(cfg.get("corte", 960)) // 2 * 2
        entradas += ["-loop", "1", "-framerate", fps, "-i", foto]
        fc = f"[0:v]{hdr}{cobrir(corte)}[t];[1:v]{cobrir(H - corte)}[f];[t][f]vstack=inputs=2:shortest=1[b0]"
    else:
        fc = f"[0:v]{hdr}{cobrir(H)}[b0]"
    ult, k = "b0", 1 + bool(foto)

    # camada da tarja: entra deslizando em 0,35 s no início pedido; sai deslizando ao fim da duração (0 = até o fim)
    t0 = max(0.0, float(cfg.get("inicio", 0.3)))
    d = float(cfg.get("duracao", 0))
    t1 = min(t0 + d, dur - 0.3) if d > 0 else dur + 1
    if foto:  # tela dividida: a tarja esconde a emenda, então fica parada do primeiro ao último quadro
        t0, d, t1 = 0.0, 0, dur + 1
    if camada:
        entradas += ["-loop", "1", "-i", camada]
        x = "0" if foto else f"'if(lt(t,{t0 + .35}),-w+w*(t-{t0})/.35,if(gt(t,{t1}),-w*(t-{t1})/.3,0))'"
        fc += f";[{k}:v]format=rgba[c];[{ult}][c]overlay=x={x}:y=0:enable='between(t,{t0},{t1 + .3})':shortest=1[b1]"
        ult, k = "b1", k + 1
    if legenda:
        sh("python3", os.path.join(AQUI, "transcrever.py"), bruto, "fala.srt", "--modelo", opt("--modelo", "medium"))
        legendas_ass(json.load(open("fala.words.json", encoding="utf-8")), "fala.ass",
                     longe_da_tarja(int(cfg.get("legY", 1090)), int(cfg.get("legTam", 64)), cfg.get("faixa") if camada else None),
                     int(cfg.get("legTam", 64)), cfg.get("legCor", "branco"))
        fc += f";[{ult}]subtitles=fala.ass:fontsdir={FONTES}[bl]"
        ult = "bl"
    if fixo:  # mosca: o vídeo todo, acima de tudo
        entradas += ["-loop", "1", "-i", fixo]
        fc += f";[{k}:v]format=rgba[m];[{ult}][m]overlay=0:0:shortest=1[bm]"
        ult, k = "bm", k + 1
    fc += f";[{ult}]fps={fps},format=yuv420p[v]"  # quadros fixos: mesma taxa e base de tempo nas duas passadas

    # som: voz + whoosh na entrada/saída da tarja, normalizado em −14 LUFS (duas passadas)
    sfx = [t for t in [t0 - 0.1] + ([t1 - 0.1] if d > 0 else []) if camada and t >= 0 and os.path.exists(WHOOSH)]
    af, ain = "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[voz]", ["-i", bruto]
    for j, t in enumerate(sfx, 1):
        ain += ["-i", WHOOSH]
        af += f";[{j}:a]volume=0.5,adelay={int(t * 1000)}:all=1[s{j}]"
    af += ";[voz]" + "".join(f"[s{j}]" for j in range(1, len(sfx) + 1)) + f"amix=inputs={len(sfx) + 1}:normalize=0:duration=first[a]"
    sh("ffmpeg", "-y", *ain, "-filter_complex", af, "-map", "[a]", "-c:a", "pcm_s16le", "mix.wav")
    med = sh("ffmpeg", "-i", "mix.wav", "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-", saida=True)
    m = json.loads(med[med.rindex("{"):])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")

    # entrega ≤45 MB: H.264 duas passadas, taxa pela duração
    kbps = min(int(45 * 8 * 1024 * 1024 / dur / 1000 - 192), 8000)
    nome = opt("--nome", f"{slug}-com-legenda.mp4" if legenda else f"{slug}.mp4")
    final = os.path.join(saida, nome)
    comum = ["-filter_complex", fc, "-map", "[v]", "-t", f"{dur}", "-r", fps, "-c:v", "libx264", "-preset", "slow",
             "-b:v", f"{kbps}k", "-maxrate", "9M", "-bufsize", "12M", "-pix_fmt", "yuv420p",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
    sh("ffmpeg", "-y", *entradas, *comum, "-pass", "1", "-an", "-f", "null", "/dev/null")
    sh("ffmpeg", "-y", *entradas, "-i", "mix.wav", *comum, "-map", f"{k}:a", "-af", ln, "-ar", "48000",
       "-pass", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)

    capa = os.path.join(saida, nome.rsplit(".", 1)[0].replace("-com-legenda", "") + "-capa.jpg")
    sh("ffmpeg", "-y", "-ss", f"{min(t0 + 1.2, dur / 2)}", "-i", final, "-frames:v", "1", "-q:v", "3", capa)
    mb = os.path.getsize(final) / 2**20
    assert mb <= 48, f"{nome} ficou com {mb:.1f} MB"
    print(f"{final} ({mb:.1f} MB)\n{capa}")


if __name__ == "__main__":
    assert longe_da_tarja(1250, 64, [1189, 1505]) == 1149 and longe_da_tarja(1480, 64, [1189, 1505]) == 1545 and longe_da_tarja(800, 64, [1189, 1505]) == 800
    main()
