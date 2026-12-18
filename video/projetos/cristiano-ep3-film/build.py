#!/usr/bin/env python3
"""O Segredo do Milésimo — Episódio 03 (A Chave). Montagem 9:16 só com ffmpeg.

Uso: python3 build.py <pasta_dos_takes> <saida.mkv> [--ass fala.ass]
Takes como vieram do painel (pedido 01ccf43e). Atenção: os nomes vieram trocados —
"Take_06.mp4" é a retrospectiva (take 6 do Ep. 02: "Mais um motivo para marcar...") e
"Take_6_Episo_dio_2.mp4" é o take 6 deste episódio (Rafael: "são sete países").
Música: assets/music/*.mp3 (Kevin MacLeod, CC BY 4.0). Sem textos além da legenda PT-BR (legenda.py) e da mosca GOAT.
"""
import os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
SFX = os.path.join(REPO, "video", "sfx")
MOSCA = os.path.join(REPO, "kit", "artes-goat", "img", "mosca-goat.png")
MUS = os.path.join(AQUI, "assets", "music")

raw, saida = sys.argv[1], sys.argv[2]
LEGENDA = sys.argv[sys.argv.index("--ass") + 1] if "--ass" in sys.argv else None   # ajuste 1: legenda PT-BR (legenda.py)
FONTES = os.path.join(REPO, "video", "tools", "fontes")

# (arquivo, início, fim, P&B, zoom inicial, zoom final, ganho dB, filtros de voz [(a,b,filtro)] em tempo do trecho)
TAKES = [
    ("Take_06.mp4", 1.60, 10.00, True, 1.00, 1.07, 2.5, []),                  # retrospectiva Ep. 02 (P&B)
    ("Take_1.mp4", 0.00, 8.04, False, 1.00, 1.06, 4.0,
     [(2.55, 3.40, "equalizer=f=5000:t=q:w=1.2:g=7"), (2.55, 3.40, "volume=1.5")]),   # chave batendo na bancada
    ("Take_2.mp4", 0.50, 8.60, False, 1.00, 1.04, 2.5, []),                   # corredor
    ("Take_3.mp4", 0.00, 8.04, False, 1.00, 1.03, 5.0, []),                   # porta e sala (enquadramento lateral)
    ("Take_4.mp4", 1.90, 9.90, False, 1.00, 1.08, 4.5, [(0.0, 8.0, "MENSAGEM")]),   # mensagem gravada de Miguel
    ("Take_5.mp4", 1.90, 8.30, False, 1.00, 1.05, 4.0, []),                   # Cristiano decide ajudar
    ("Take_6_Episo_dio_2.mp4", 1.90, 9.40, False, 1.00, 1.06, 4.0, []),       # sete países
    ("Take_7_chamada_proximo_episodio.mp4", 0.00, 6.60, True, 1.00, 1.06, 4.5, []),   # antecipação Ep. 04 (P&B)
]
# emendas de áudio longas (ambientes diferentes): take -> (pré-rolagem com fade-in antes do corte, fade-out em s)
EMENDA = {0: (0.0, 1.10), 1: (0.0, 0.45), 2: (0.5, 1.70), 3: (0.0, 0.35), 4: (1.0, 0.75), 5: (1.0, 1.30),
          6: (1.0, 1.20), 7: (0.0, 0.06)}
CAUDA = 1.3      # preto no fim (o som do impacto final respira)
FADE_FIM = 0.6

VOZ = {
    "PHONE_SOFT": ["highpass=f=230", "lowpass=f=5200", "equalizer=f=1800:t=q:w=1:g=3"],
    "PHONE_SUBTLE": ["highpass=f=180", "lowpass=f=6500", "equalizer=f=2000:t=q:w=1:g=2"],
    "MENSAGEM": ["highpass=f=140", "lowpass=f=7800", "equalizer=f=2400:t=q:w=1:g=1.5"],
    "SPEAKER": ["highpass=f=480", "lowpass=f=3600", "equalizer=f=1600:t=q:w=0.8:g=5"],
}

def sfx(rel):
    p = os.path.join(SFX, rel)
    if os.path.exists(p):
        return p
    d, n = os.path.split(p)  # nomes com acento podem vir em outra normalização
    import unicodedata
    for base in os.listdir(SFX):
        if unicodedata.normalize("NFC", base) == unicodedata.normalize("NFC", rel.split("/")[0]):
            for f in os.listdir(os.path.join(SFX, base)):
                if unicodedata.normalize("NFC", f) == unicodedata.normalize("NFC", n):
                    return os.path.join(SFX, base, f)
    raise SystemExit("sfx não achado: " + rel)

# posições no vídeo final
starts, t = [], 0.0
for tk in TAKES:
    starts.append(t); t += tk[2] - tk[1]
FIM_TAKES = t
TOTAL = FIM_TAKES + CAUDA
S = dict(zip(["R", "T1", "T2", "T3", "T4", "T5", "T6", "T7"], starts))
print("início de cada take:", {k: round(v, 2) for k, v in S.items()}, "total", round(TOTAL, 2))

inputs, fc = [], []
def inp(path, *pre):
    inputs.extend([*pre, "-i", path]); return len([x for x in inputs if x == "-i"]) - 1

vlab, alab = [], []
starts_ = starts
for i, (f, a, b, pb, z0, z1, g, voz) in enumerate(TAKES):
    k = inp(os.path.join(raw, f))
    dur = b - a; n = round(dur * 24)
    grade = ("hue=s=0,eq=contrast=1.28:brightness=-0.01:gamma=1.04,vignette=angle=PI/4.5,noise=alls=7:allf=t"
             if pb else "eq=contrast=1.05:saturation=1.04:gamma=0.98,vignette=angle=PI/6")
    fc.append(f"[{k}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS,fps=24,scale=2160:3840:flags=lanczos,"
              f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24,"
              f"{grade},unsharp=5:5:0.4,setsar=1,format=yuv420p[v{i}]")
    vlab.append(f"[v{i}]")
    pre, fo = EMENDA.get(i, (0.0, 0.06))
    chain = [f"atrim=start={a - pre}:end={b}", "asetpts=PTS-STARTPTS", "aresample=48000", "aformat=channel_layouts=stereo",
             f"volume={g}dB"]
    for (va, vb, filt) in voz:
        for x in VOZ.get(filt, [filt]):
            chain.append(f"{x}:enable='between(t,{va + pre},{vb + pre})'")
    chain += [f"afade=t=in:d={pre or 0.03}:curve=qsin", f"afade=t=out:st={dur + pre - fo:.3f}:d={fo}:curve=qsin",
              f"adelay={int(round((starts_[i] - pre) * 1000))}:all=1"]
    fc.append(f"[{k}:a]" + ",".join(chain) + f"[a{i}]")
    alab.append(f"[a{i}]")

fc.append("".join(vlab) + f"concat=n={len(TAKES)}:v=1:a=0,tpad=stop_mode=add:stop_duration={CAUDA}:color=black,"
          f"fade=t=out:st={FIM_TAKES-FADE_FIM:.3f}:d={FADE_FIM}[vcat]")
km = inp(MOSCA, "-loop", "1", "-t", f"{TOTAL:.3f}")
fc.append(f"[{km}:v]scale=150:-1,format=rgba,fade=t=out:st={FIM_TAKES-FADE_FIM:.3f}:d={FADE_FIM}:alpha=1[mosca]")
# na retrospectiva (take 6 do Ep. 02) a cabeça de Cristiano ocupa o canto superior direito: a mosca passa para o esquerdo, mesma altura e tamanho
e6a, e6b = starts[0], starts[1]   # retrospectiva: cabeça no canto direito
fc.append(f"[mosca]split=2[mosD][mosE]")
fc.append(f"[vcat][mosD]overlay=x=W-56-w:y=150:enable='not(between(t,{e6a:.3f},{e6b-0.001:.3f}))'[vm1]")
sub = f",subtitles={LEGENDA}:fontsdir={FONTES}" if LEGENDA else ""
fc.append(f"[vm1][mosE]overlay=x=56:y=150:shortest=1:enable='between(t,{e6a:.3f},{e6b-0.001:.3f})'{sub},format=yuv420p[vout]")
fc.append("".join(alab) + f"amix=inputs={len(TAKES)}:normalize=0:duration=longest,apad=whole_dur={TOTAL:.3f},"
          f"atrim=0:{TOTAL:.3f},asplit=2[voz][vozsc]")

# ---- trilha e efeitos: (arquivo, início no vídeo, início no arquivo, duração, volume, fade in, fade out, envelope extra)
T = S
FALA_R = 8.70 - 1.60   # fim da pergunta na retrospectiva
camadas = [
    # 1. Mistério: retrospectiva + chave (cai depois da pergunta = suspensão; volta no corte para a cor)
    (os.path.join(MUS, "Deliberate_Thought.mp3"), 0.0, 0.0, T["T3"] + 1.7, 0.85, 0.2, 1.4, None),
    # corte cinematográfico P&B -> cor
    (sfx("SFX Risers PRO/Riser Tonal Reverse_byEditorPro.mp3"), T["T1"] - 3.65, 0.0, 3.9, 0.30, 0.3, 0.25, None),
    # a chave cai: brilho metálico + grave discreto (evolução no momento da revelação)
    (sfx("SFX Reverb PRO/Reverb Metálico e Agudo_byEditorPro.mp3"), T["T1"] + 2.65, 0.0, 4.5, 0.16, 0.02, 2.5, None),
    (sfx("SFX Tonalidade PRO/Violoncelo Grave Sustenido_byEditorPro.mp3"), T["T1"] + 2.6, 0.0, 7.0, 0.26, 1.2, 2.5, None),
    # 2. Expectativa: pulsação crescente no corredor até a porta
    (sfx("SFX Foley/Pessoas/Batida Coração Lento_byEditorPro.mp3"), T["T2"], 0.0, T["T3"] + 1.6 - T["T2"], 0.30, 1.5, 0.3,
     f"volume='0.35+0.65*(t/{T['T3'] + 1.6 - T['T2']:.2f})':eval=frame"),
    # 3. Revelação: textura de descoberta quando o material aparece
    (sfx("SFX Tonalidade PRO/Violino Em Suave_byEditorPro.mp3"), T["T3"] + 2.4, 0.0, T["T4"] - (T["T3"] + 2.4) + 0.4, 0.55, 1.4, 0.5, None),
    (sfx("SFX Risers PRO/Riser_Atmosférico_ByEditorPro.mp3"), T["T3"] + 1.9, 0.0, 4.0, 0.22, 0.8, 2.0, None),
    # 4. Emoção: piano entra no corte seco para Miguel; 5. Inspiração: segue sob a decisão de Cristiano
    (os.path.join(MUS, "Heartbreaking.mp3"), T["T4"], 0.0, T["T6"] + 0.9 - T["T4"], 2.2, 0.15, 1.4, None),
    (sfx("SFX Risers PRO/RISER_Suave_Emotivo_ByEditorPro.mp3"), T["T5"] + 0.2, 0.0, 6.4, 0.30, 1.5, 1.5, None),
    # 6. Surpresa: subida até "sete países" e impacto
    (sfx("SFX Risers PRO/Riser Mistério Longo.mp3"), T["T6"] + 2.25 - 4.2, 0.0, 4.3, 0.30, 0.5, 0.15, None),
    (sfx("SFX Hits PRO/Cinematic Impacto_byEditorPro.mp3"), T["T6"] + 2.25, 0.0, 5.0, 0.32, 0.02, 2.2, None),
    # 7. Suspense: "outro por revelar" e antecipação P&B com o tema da retrospectiva
    (sfx("SFX Emoção PRO/Suspense Silencioso_byEditorPro.mp3"), T["T6"] + 5.0, 0.0, 4.0, 0.30, 0.3, 1.2, None),
    (sfx("SFX Risers PRO/Riser Tonal Reverse_byEditorPro.mp3"), T["T7"] - 3.65, 0.0, 3.9, 0.40, 0.3, 0.25, None),
    (os.path.join(MUS, "Deliberate_Thought.mp3"), T["T7"], 0.0, TOTAL - T["T7"], 0.75, 0.4, 1.2, None),
    (sfx("SFX Hits PRO/Impacto Grave_byEditorPro.mp3"), T["T7"] + 0.02, 0.0, 4.0, 0.30, 0.01, 2.5, None),
    (sfx("SFX Reverb PRO/Reverb Subgrave Longo_byEditorPro.mp3"), FIM_TAKES - 0.15, 0.0, CAUDA + 0.15, 0.35, 0.02, 0.9, None),
]
# suspensão musical depois da pergunta da retrospectiva (cai para 25%), volta no corte para a cor
camadas[0] = camadas[0][:7] + (
    f"volume='if(lt(t,{FALA_R}),1,if(lt(t,{FALA_R+0.5}),1-0.75*(t-{FALA_R})/0.5,if(lt(t,{T['T1']}),0.25,1)))':eval=frame",)

mlabs = []
for j, (path, st, ss, dur, vol, fi, fo, env) in enumerate(camadas):
    k = inp(path, "-ss", f"{ss}", "-t", f"{dur + 0.05:.3f}")
    ch = [f"atrim=0:{dur:.3f}", "asetpts=PTS-STARTPTS", "aresample=48000", "aformat=channel_layouts=stereo",
          f"volume={vol}"]
    if env:
        ch.append(env)
    ch += [f"afade=t=in:d={fi}", f"afade=t=out:st={max(0, dur - fo):.3f}:d={fo}", f"adelay={int(st*1000)}:all=1"]
    fc.append(f"[{k}:a]" + ",".join(ch) + f"[m{j}]")
    mlabs.append(f"[m{j}]")
fc.append("".join(mlabs) + f"amix=inputs={len(mlabs)}:normalize=0:duration=longest,atrim=0:{TOTAL:.3f},volume=0.55[mus]")
# trilha abaixa sob as falas (sem sumir)
fc.append("[mus][vozsc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=450:makeup=1[musd]")
fc.append(f"[voz][musd]amix=inputs=2:normalize=0:duration=first,atrim=0:{TOTAL:.3f},alimiter=limit=0.95[aout]")

cmd = ["ffmpeg", "-y", "-v", "error", "-stats", *inputs, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
       "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
       "-c:a", "pcm_s16le", saida]
subprocess.run(cmd, check=True)
print("ok", saida)
