"""Edição rápida GOAT: vídeo bruto + camada da tarja (feita no editor do painel) + mosca + legenda palavra a palavra.
Uso: python3 rapido.py bruto.mp4 [bruto2.mp4 …] --slug nome --cfg tarja.json [--camada camada.png] [--fixo fixo.png]
     [--foto foto.jpg] [--sem-legenda] [--nome arquivo.mp4] [--saida pasta] [--traducao traducao.json]
     python3 rapido.py bruto.mp4 --proxy proxy.mp4   (cópia leve 540p do original, para o painel reeditar os cortes)
tarja.json é o campo `tarja` do pedido (formato, inicio, duracao, corte, legY, legTam, legCor, cortes, durFonte).
vz/vx/vy: escala do vídeo em % (100 = preenche o quadro; menos = fundo preto) e deslocamento em pixels do quadro final.
vinheta true (só 16:9): a vinheta GOAT entra no fim (tools/vinheta.py).
legEstilo "caixa": cada grupo da legenda ganha uma caixa preta de cantos arredondados do tamanho do texto, centrada em legY.
formato "9:16" (Reel, 1080×1920, padrão) ou "16:9" (YouTube, 1920×1080; vídeo em pé ganha as laterais desfocadas).
cortes = trechos que ficam, em segundos do original ([[a,b],…], feitos na linha do tempo do painel): são aplicados
primeiro; inicio/duracao da tarja e a legenda já contam no vídeo cortado.
seq/fontes (linha do tempo nova, vale no lugar de cortes): pedaços [{f,a,b,vel}] de um ou mais brutos (passe os brutos na ordem de
fontes), montados em ordem e velocidade; quadro e camadas contam no vídeo montado. camadas = [{tipo, arq{url|arquivo}, T0, T1, x, y, w}].
camada.png e fixo.png são quadros do tamanho do formato (1080×1920 ou 1920×1080), transparentes, desenhados pelo painel (o que o dono viu na prévia).
Legenda sempre em português: o idioma da fala é identificado sozinho. Fala em outra língua → o script para com código 3
e pede a tradução de fala.info.json (um texto em português por trecho, na mesma ordem) em traducao.json; rode de novo
com --traducao traducao.json (a transcrição não é refeita) e as palavras traduzidas ganham o tempo do trecho falado.
Gera <slug>-com-legenda.mp4 (ou <slug>.mp4), ≤45 MB, −14 LUFS, e a capa .jpg."""
import hashlib, json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
FONTES = os.path.join(AQUI, "fontes")
WHOOSH = os.path.join(RAIZ, "video/projetos/ceara94-film/assets/sfx-limpo/whoosh-short.wav")
W, H = 1080, 1920  # trocado em main() pelo formato do pedido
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


def sonda(caminho):
    info = json.loads(sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", caminho, saida=True))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    hdr = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if v.get("color_transfer") in ("arib-std-b67", "smpte2084") else "")
    fps = v.get("avg_frame_rate", "30/1") if v.get("avg_frame_rate", "0/0") != "0/0" else "30/1"
    return float(info["format"]["duration"]), hdr, fps


def filtro_cortes(cortes, fade=0.02):
    """Trechos que ficam → trim/atrim + concat, com fade curtinho no áudio de cada emenda (sem estalo)."""
    p = [f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,"
         f"afade=t=in:d={fade},afade=t=out:st={max(0.0, b - a - fade):.3f}:d={fade}[a{i}]" for i, (a, b) in enumerate(cortes)]
    return ";".join(p) + ";" + "".join(f"[v{i}][a{i}]" for i in range(len(cortes))) + f"concat=n={len(cortes)}:v=1:a=1[cv][ca]"


def cortar(bruto, cortes, dur_fonte, dur, hdr):
    """Aplica os cortes do painel no original (já em SDR) e devolve o arquivo cortado; o mesmo corte é reaproveitado."""
    if dur_fonte and abs(dur_fonte - dur) > 0.5:
        sys.exit(f"O vídeo baixado tem {dur:.1f} s, mas o cortado no painel tinha {dur_fonte:.1f} s: não é o mesmo arquivo. "
                 "Peça ao dono o link do Drive do mesmo vídeo que ele abriu no painel.")
    nome = "cortado-" + hashlib.md5(json.dumps(cortes).encode()).hexdigest()[:10] + ".mkv"
    if not os.path.exists(nome):
        sh("ffmpeg", "-y", "-i", bruto, "-filter_complex", filtro_cortes(cortes) + f";[cv]{hdr}setsar=1[cvo]",
           "-map", "[cvo]", "-map", "[ca]", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "pcm_s16le", nome)
    return os.path.abspath(nome)


def dims(caminho):
    """Largura e altura como o vídeo aparece (celular em pé gravado "deitado" já virado)."""
    v0 = json.loads(sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", caminho, saida=True))["streams"][0]
    iw, ih = v0["width"], v0["height"]
    if any(abs(int(d.get("rotation", 0))) == 90 for d in v0.get("side_data_list", [])):
        iw, ih = ih, iw
    return iw, ih


def tem_audio(caminho):
    return bool(sh("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", caminho, saida=True).strip())


def atempo(vel):
    """Velocidade do áudio sem mudar o tom (atempo aceita 0,5–2 por etapa)."""
    f = []
    while vel < 0.5:
        f.append("atempo=0.5"); vel /= 0.5
    while vel > 2:
        f.append("atempo=2"); vel /= 2
    return ",".join(f + [f"atempo={vel:.4f}"])


def filtro_montagem(seq, info, W0, H0, fps, audio, fade=0.02):
    """Pedaços da linha do tempo ({f,a,b,vel}, segundos de cada bruto) na ordem: mesmo tamanho/taxa, emenda com fade curto."""
    p, junta = [], ""
    for k, c in enumerate(seq):
        f, vel = int(c["f"]), float(c.get("vel") or 1)
        d, hdr, _ = info[f]
        a, b = float(c["a"]), min(float(c["b"]), d)
        dd = (b - a) / vel
        p.append(f"[{f}:v]trim={a:.3f}:{b:.3f},setpts=(PTS-STARTPTS)/{vel},{hdr}scale={W0}:{H0}:force_original_aspect_ratio=decrease,"
                 f"pad={W0}:{H0}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p[v{k}]")
        p.append((f"[{f}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,{atempo(vel)}," if audio[f] else f"anullsrc=r=48000:cl=stereo,atrim=0:{dd:.3f},")
                 + f"aformat=sample_rates=48000:channel_layouts=stereo,afade=t=in:d={fade},afade=t=out:st={max(0.0, dd - fade):.3f}:d={fade}[a{k}]")
        junta += f"[v{k}][a{k}]"
    return ";".join(p) + f";{junta}concat=n={len(seq)}:v=1:a=1[cv][ca]"


def montar(brutos, seq, fontes=None, destino=None):
    """Monta a linha do tempo do painel (vários brutos, ordem, velocidade) num arquivo só, em SDR, no tamanho do 1º."""
    info = [sonda(b) for b in brutos]
    for i, F in enumerate(fontes or []):
        if F.get("dur") and abs(float(F["dur"]) - info[i][0]) > 0.5:
            print(f"AVISO: {os.path.basename(brutos[i])} tem {info[i][0]:.1f} s, mas o vídeo {i + 1} da linha do tempo ({F.get('nome')}) tinha "
                  f"{float(F['dur']):.1f} s: confira se é o mesmo arquivo e a ordem dos brutos.", file=sys.stderr)
    W0, H0 = (x // 2 * 2 for x in dims(brutos[0]))
    destino = destino or "montado-" + hashlib.md5(json.dumps([seq, brutos]).encode()).hexdigest()[:10] + ".mkv"
    if not os.path.exists(destino):
        entradas = [x for b in brutos for x in ("-i", b)]
        sh("ffmpeg", "-y", *entradas, "-filter_complex", filtro_montagem(seq, info, W0, H0, info[0][2], [tem_audio(b) for b in brutos]),
           "-map", "[cv]", "-map", "[ca]", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "pcm_s16le", destino)
    return os.path.abspath(destino)


def baixar_camada(c, k):
    """Arquivo de uma camada da linha do tempo: caminho local (arq.arquivo) ou o link assinado do pedido (arq.url)."""
    a = c["arq"]
    if a.get("arquivo"):
        return os.path.abspath(a["arquivo"])
    import urllib.request
    nome = f"camada-{k}-" + os.path.basename(a.get("nome") or "arq")
    if not os.path.exists(nome):
        urllib.request.urlretrieve(a["url"], nome)
    return os.path.abspath(nome)


def quadro_x(kf, t):
    """Centro horizontal (0–1 da largura do original) no tempo t do original. kf = [[t, x, modo]] em ordem;
    o modo diz como se chega ao ponto: "s" suave, "l" linear (pontos do automático), "c" corte seco."""
    if t <= kf[0][0]:
        return kf[0][1]
    for (ta, xa, _), (tb, xb, modo) in zip(kf, kf[1:]):
        if t < tb:
            if modo == "c":
                return xa
            u = (t - ta) / max(tb - ta, 1e-6)
            return xa + (xb - xa) * (u if modo == "l" else u * u * (3 - 2 * u))
    return kf[-1][1]


def para_fonte(te, cortes):
    """Tempo do vídeo cortado → tempo do original."""
    for a, b in cortes or []:
        if te <= b - a:
            return a + te
        te -= b - a
    return (cortes[-1][1] if cortes else 0) + te


def quadro_cmd(kf, cortes, dur, fps, iw, ow, caminho):
    """Comandos do sendcmd que movem o recorte vertical de um vídeo horizontal quadro a quadro."""
    passo, linhas, t = 1 / float(eval(fps)), [], 0.0
    while t < dur + 0.1:
        x = min(max(quadro_x(kf, para_fonte(t, cortes)) * iw - ow / 2, 0), iw - ow)
        linhas.append(f"{t:.4f} crop x {int(x)};")
        t += passo
    open(caminho, "w").write("\n".join(linhas) + "\n")


def proxy(bruto, destino):
    """Cópia leve do original inteiro (menor lado 540, ≤1 Mb/s): o painel mostra ela na reedição dos cortes."""
    _, hdr, _ = sonda(bruto)
    sh("ffmpeg", "-y", "-i", bruto, "-vf", f"{hdr}scale=540:540:force_original_aspect_ratio=increase:force_divisible_by=2",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-maxrate", "1M", "-bufsize", "2M", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", destino)
    print(destino, f"({os.path.getsize(destino) / 2**20:.1f} MB)")


def longe_da_tarja(y, tam, faixa, meia=None):
    """Mesma regra do editor: se a legenda entra na faixa da tarja, pula para o lado mais perto (acima ou abaixo)."""
    if not faixa:
        return y
    a, b, m = faixa[0], faixa[1], meia or round(tam * 0.62)
    if y + m <= a or y - m >= b:
        return y
    acima, abaixo = a - m, b + m
    return acima if acima - m >= 0 and (abaixo + m > H or y - acima <= abaixo - y) else abaixo


def traduzidas(palavras, textos):
    """Tempo palavra a palavra da legenda traduzida: cada trecho em português ocupa o tempo em que o trecho original
    foi falado, e cada palavra fica com uma fatia proporcional ao seu tamanho (o destaque acompanha a fala)."""
    out = []
    for i, texto in enumerate(textos):
        ws = [p for p in palavras if p["seg"] == i]
        novas = texto.split()
        if not ws or not novas:
            continue
        a, b = ws[0]["start"], ws[-1]["end"]
        pesos = [len(w) + 1 for w in novas]
        t = a
        for w, k in zip(novas, pesos):
            d = (b - a) * k / sum(pesos)
            out.append({"w": w, "start": round(t, 3), "end": round(t + d, 3)})
            t += d
    return out


def caixa_ass(w, h):
    """Retângulo de cantos arredondados (desenho ASS, curvas de Bézier) de w×h."""
    r = h * 0.32
    k, f = r * 0.45, lambda v: f"{v:.0f}"
    return " ".join(["m", f(r), "0", "l", f(w - r), "0", "b", f(w - k), "0", f(w), f(k), f(w), f(r), "l", f(w), f(h - r),
                     "b", f(w), f(h - k), f(w - k), f(h), f(w - r), f(h), "l", f(r), f(h), "b", f(k), f(h), "0", f(h - k), "0", f(h - r),
                     "l", "0", f(r), "b", "0", f(k), f(k), "0", f(r), "0"])


def legendas_ass(palavras, caminho, y, tam, cor, caixa=False):
    """Grupos de até 3 palavras numa linha só; a palavra dita fica na outra cor (karaokê exato pelo tempo do Whisper)."""
    from PIL import ImageFont
    f = ImageFont.truetype(os.path.join(FONTES, "BarlowCondensed-Bold.ttf"), tam)
    largura = lambda ws: f.getlength(" ".join(w["w"].upper() for w in ws))
    base, dest = COR[cor], COR["branco" if cor == "amarelo" else "amarelo"]
    grupos, g = [], []
    for p in palavras:
        if g and (len(g) == 3 or largura(g + [p]) > W - 180 - (tam if caixa else 0) or p["start"] - g[-1]["end"] > 0.6 or g[-1]["w"][-1:] in ".?!,;:"):
            grupos.append(g)
            g = []
        g.append(p)
    if g:
        grupos.append(g)
    ev = []
    for g in grupos:
        txt = [p["w"].upper().replace("{", "").replace("}", "") for p in g]
        lg = largura(g) * tam / sum(f.getmetrics())  # libass mede a fonte pela altura (ascendente + descendente), não pelo em
        for i, p in enumerate(g):
            fim = g[i + 1]["start"] if i + 1 < len(g) else p["end"] + 0.25
            linha = " ".join(f"{{\\c{dest}}}{t}{{\\c{base}}}" if j == i else t for j, t in enumerate(txt))
            ev.append([p["start"], fim, linha, lg])
    for e, prox in zip(ev, ev[1:]):  # nunca duas legendas na tela: cada uma some quando a próxima entra
        e[1] = min(e[1], prox[0])
    sem_borda = "\\bord0\\shad0" if caixa else ""
    linhas = []
    for a, b, linha, lg in ev:
        if b <= a:
            continue
        if caixa:  # caixa do tamanho do grupo (fica igual enquanto as palavras do grupo trocam o destaque)
            linhas.append(f"Dialogue: 0,{ass_tempo(a)},{ass_tempo(b)},L,,0,0,0,,{{\\an5\\pos({W // 2},{y})\\p1\\bord0\\shad0\\1c&H0B0B0B&}}{caixa_ass(lg + tam * 0.9, tam * 1.3)}{{\\p0}}")
        linhas.append(f"Dialogue: 1,{ass_tempo(a)},{ass_tempo(b)},L,,0,0,0,,{{\\an5\\pos({W // 2},{y})\\c{base}{sem_borda}}}{linha}")
    ev = linhas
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
    brutos = [ab(a) for a in args]  # vários vídeos na linha do tempo: na ordem de tarja.fontes
    bruto, slug = brutos[0], opt("--slug", "rapido")
    if opt("--proxy"):
        return proxy(bruto, ab(opt("--proxy")))
    cfg = json.load(open(opt("--cfg"), encoding="utf-8"))
    global W, H
    W, H = (1920, 1080) if cfg.get("formato") == "16:9" else (1080, 1920)
    camada, fixo, foto = ab(opt("--camada")), ab(opt("--fixo")), ab(opt("--foto"))
    legenda = "--sem-legenda" not in sys.argv
    saida, trad = ab(opt("--saida", ".")), ab(opt("--traducao"))
    tmp = os.path.join(saida, f".{slug}-tmp")
    os.makedirs(tmp, exist_ok=True)
    os.chdir(tmp)  # caminhos relativos no filtro subtitles evitam escapes

    dur, hdr, fps = sonda(bruto)
    seq = cfg.get("seq")
    if seq:  # linha do tempo nova: pedaços de um ou mais vídeos, em ordem e velocidade; tarja, legenda e enquadramento contam no montado
        n = len(cfg.get("fontes") or [0])
        if len(brutos) != n:
            sys.exit(f"A linha do tempo usa {n} vídeo(s) ({', '.join(F.get('nome', '?') for F in cfg.get('fontes') or [])}): passe os brutos nessa ordem.")
        bruto = montar(brutos, seq, cfg.get("fontes"))
        dur, hdr, fps = sonda(bruto)
    elif cfg.get("cortes"):  # cortes primeiro: a legenda e o tempo da tarja contam no vídeo já cortado
        bruto = cortar(bruto, cfg["cortes"], float(cfg.get("durFonte") or 0), dur, hdr)
        dur, hdr, fps = sonda(bruto)
    cobrir = lambda h: f"scale={W}:{h}:force_original_aspect_ratio=increase,crop={W}:{h},setsar=1,format=yuv420p"
    iw, ih = dims(bruto)
    kf = cfg.get("quadro") if H > W else None
    if W > H and ih > iw:  # vídeo em pé no 16:9: inteiro no centro, sobre ele mesmo desfocado (no 9:16 continua o recorte)
        def cobrir(h, _c=cobrir):
            return (f"split[fa][fb];[fa]{_c(h)},boxblur=30:2,eq=brightness=-0.08[fd];"
                    f"[fb]scale={W}:{h}:force_original_aspect_ratio=decrease,setsar=1,format=yuv420p[ff];[fd][ff]overlay=(W-w)/2:(H-h)/2")
    if kf and iw > ih:  # vídeo horizontal com enquadramento: o recorte vertical anda pelos pontos marcados no painel
        def cobrir(h, _c=cobrir):
            ow = int(ih * W / h) // 2 * 2
            quadro_cmd(kf, None if seq else cfg.get("cortes"), dur, fps, iw, ow, f"quadro-{h}.cmd")
            return f"sendcmd=f=quadro-{h}.cmd,crop={ow}:{ih}:0:0,scale={W}:{h},setsar=1,format=yuv420p"

    vz, vx, vy = float(cfg.get("vz", 100)) / 100, int(cfg.get("vx", 0)), int(cfg.get("vy", 0))

    def escala(h):
        """Escala/posição do vídeo pedidas no painel, sobre fundo preto (o que sai do quadro é cortado)."""
        if vz == 1 and not vx and not vy:
            return ""
        sw, sh_ = max(2, int(W * vz) // 2 * 2), max(2, int(h * vz) // 2 * 2)
        return (f",scale={sw}:{sh_}[zs];color=c=black:s={W}x{h}:r={fps}[zb];"
                f"[zb][zs]overlay=x={(W - sw) // 2 + vx}:y={(h - sh_) // 2 + vy}:shortest=1,format=yuv420p")

    # entradas na ordem: 0 bruto, [foto], [camada], [fixo]
    entradas = ["-i", bruto]
    if foto:  # tela dividida: vídeo em cima, foto embaixo, emenda escondida atrás da tarja
        corte = int(cfg.get("corte", 960)) // 2 * 2
        entradas += ["-loop", "1", "-framerate", fps, "-i", foto]
        fc = f"[0:v]{hdr}{cobrir(corte)}{escala(corte)}[t];[1:v]{cobrir(H - corte)}[f];[t][f]vstack=inputs=2:shortest=1[b0]"
    else:
        fc = f"[0:v]{hdr}{cobrir(H)}{escala(H)}[b0]"
    ult, k = "b0", 1 + bool(foto)

    # camada da tarja: aparece seca no início pedido (sem animação de entrada, pedido do dono);
    # sai deslizando ao fim da duração só quando há duração (0 = fica até o fim, parada)
    t0 = max(0.0, float(cfg.get("inicio", 0)))
    d = float(cfg.get("duracao", 0))
    t1 = min(t0 + d, dur - 0.3) if d > 0 else dur + 1
    if foto:  # tela dividida: a tarja esconde a emenda, então fica parada do primeiro ao último quadro
        t0, d, t1 = 0.0, 0, dur + 1
    if camada:
        entradas += ["-loop", "1", "-i", camada]
        x = "0" if foto or d <= 0 else f"'if(gt(t,{t1}),-w*(t-{t1})/.3,0)'"
        fc += f";[{k}:v]format=rgba[c];[{ult}][c]overlay=x={x}:y=0:enable='between(t,{t0},{t1 + .3})':shortest=1[b1]"
        ult, k = "b1", k + 1
    # camadas da linha do tempo (texto/imagem: PNG do quadro inteiro; vídeo: por cima, sem som, posição e largura)
    for j, c in enumerate(cfg.get("camadas") or []):
        a0, a1, arq = float(c["T0"]), float(c["T1"]), baixar_camada(c, j)
        if c.get("tipo") == "video":
            _, hp, _ = sonda(arq)
            w = max(2, int(float(c.get("w", .5)) * W) // 2 * 2)
            entradas += ["-i", arq]
            fc += (f";[{k}:v]{hp}setpts=PTS-STARTPTS+{a0}/TB,scale={w}:-2,format=yuva420p[o{j}];[{ult}][o{j}]overlay="
                   f"x=main_w*{float(c.get('x', .5))}-overlay_w/2:y=main_h*{float(c.get('y', .5))}-overlay_h/2:enable='between(t,{a0},{a1})':eof_action=pass[bc{j}]")
        else:
            entradas += ["-loop", "1", "-i", arq]
            fc += f";[{k}:v]format=rgba[o{j}];[{ult}][o{j}]overlay=0:0:enable='between(t,{a0},{a1})':shortest=1[bc{j}]"
        ult, k = f"bc{j}", k + 1
    caixa, lt = cfg.get("legEstilo") == "caixa", int(cfg.get("legTam", 64))
    ly = longe_da_tarja(int(cfg.get("legY", 1090)), lt, cfg.get("faixa") if camada else None, round(lt * 0.65) if caixa else None)
    if legenda:
        info = json.load(open("fala.info.json", encoding="utf-8")) if os.path.exists("fala.info.json") else {}
        if info.get("fonte") != bruto:  # mesma fonte já transcrita (2ª rodada, com a tradução): não refaz
            sh("python3", os.path.join(AQUI, "transcrever.py"), bruto, "fala.srt", "--modelo", opt("--modelo", "medium"), "--idioma", "auto")
            info = json.load(open("fala.info.json", encoding="utf-8"))
            if info["idioma"] != "pt" and info.get("prob", 1) < 0.8:  # dúvida (sotaque, fala curta, música): fica em português
                sh("python3", os.path.join(AQUI, "transcrever.py"), bruto, "fala.srt", "--modelo", opt("--modelo", "medium"), "--idioma", "pt")
                info = json.load(open("fala.info.json", encoding="utf-8"))
        palavras = json.load(open("fala.words.json", encoding="utf-8"))
        if info["idioma"] != "pt":
            if not trad:
                print(f"FALA EM '{info['idioma']}': traduza os {len(info['trechos'])} trechos de {os.path.abspath('fala.info.json')} para "
                      "português do Brasil (natural, curto, mesmo sentido; um texto por trecho, mesma ordem) em traducao.json "
                      "(lista JSON de textos) e rode de novo com --traducao traducao.json", file=sys.stderr)
                sys.exit(3)
            textos = json.load(open(trad, encoding="utf-8"))
            assert len(textos) == len(info["trechos"]), f"traducao.json tem {len(textos)} textos; a fala tem {len(info['trechos'])} trechos"
            palavras = traduzidas(palavras, textos)
        legendas_ass(palavras, "fala.ass", ly, lt, cfg.get("legCor", "branco"), caixa)
        fc += f";[{ult}]subtitles=fala.ass:fontsdir={FONTES}[bl]"
        ult = "bl"
    if fixo:  # mosca: o vídeo todo, acima de tudo
        entradas += ["-loop", "1", "-i", fixo]
        fc += f";[{k}:v]format=rgba[m];[{ult}][m]overlay=0:0:shortest=1[bm]"
        ult, k = "bm", k + 1
    fc += f";[{ult}]fps={fps},format=yuv420p[v]"  # quadros fixos: mesma taxa e base de tempo nas duas passadas

    # som: voz + whoosh na saída da tarja (único movimento dela), normalizado em −14 LUFS (duas passadas)
    sfx = [t1 - 0.1] if camada and d > 0 and not foto and t1 - 0.1 >= 0 and os.path.exists(WHOOSH) else []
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

    if cfg.get("vinheta") and W > H:  # vinheta GOAT no fim, opção do painel no 16:9
        import vinheta
        sem_vinheta = final + ".sem-vinheta.mp4"
        os.replace(final, sem_vinheta)
        vinheta.aplicar(sem_vinheta, final)
        os.remove(sem_vinheta)

    capa = os.path.join(saida, nome.rsplit(".", 1)[0].replace("-com-legenda", "") + "-capa.jpg")
    sh("ffmpeg", "-y", "-ss", f"{min(t0 + 1.2, dur / 2)}", "-i", final, "-frames:v", "1", "-q:v", "3", capa)
    mb = os.path.getsize(final) / 2**20
    assert mb <= 48, f"{nome} ficou com {mb:.1f} MB"
    print(f"{final} ({mb:.1f} MB)\n{capa}")


if __name__ == "__main__":
    assert filtro_cortes([[0, 1.5], [3, 4]]).endswith("[v0][a0][v1][a1]concat=n=2:v=1:a=1[cv][ca]") and "afade=t=out:st=0.980" in filtro_cortes([[3, 4]])
    assert atempo(4) == "atempo=2,atempo=2.0000" and atempo(0.25) == "atempo=0.5,atempo=0.5000"
    _m = filtro_montagem([{"f": 1, "a": 2, "b": 4, "vel": 2}, {"f": 0, "a": 0, "b": 1}], [(5, "", "30/1"), (9, "", "30/1")], 1080, 1920, "30/1", [True, False])
    assert "[1:v]trim=2.000:4.000,setpts=(PTS-STARTPTS)/2.0" in _m and "anullsrc" in _m and _m.endswith("[v0][a0][v1][a1]concat=n=2:v=1:a=1[cv][ca]")
    assert quadro_x([[0, .2, "s"], [2, .8, "l"], [4, .5, "c"]], 1) == .5 and quadro_x([[0, .2, "s"], [2, .8, "l"], [4, .5, "c"]], 3.9) == .8 and para_fonte(2, [[1, 2], [5, 9]]) == 6
    _t = traduzidas([{"w": "hello", "start": 1, "end": 1.4, "seg": 0}, {"w": "world", "start": 1.5, "end": 2, "seg": 0}], ["olá mundo"])
    assert [p["w"] for p in _t] == ["olá", "mundo"] and _t[0]["start"] == 1 and _t[-1]["end"] == 2 and _t[0]["end"] == _t[1]["start"]
    assert longe_da_tarja(1250, 64, [1189, 1505], 80) == 1109 and longe_da_tarja(1250, 64, [1189, 1505]) == 1149 and longe_da_tarja(1480, 64, [1189, 1505]) == 1545 and longe_da_tarja(800, 64, [1189, 1505]) == 800
    main()
