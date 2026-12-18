#!/usr/bin/env python3
"""O Segredo do Milésimo — Episódio 02 (O Campo Esquecido). Montagem 9:16 só com ffmpeg.

Uso: python3 build.py <pasta_dos_takes> <saida.mp4>
Takes (nomes como vieram do painel): TAKE_06_-_episodio_01.mp4, Take_1.mp4, Take_2.mp4, Take_3.mp4,
TAke_4.mp4, Take_5.mp4, Take_06.mp4, Take_7_Final.mp4. Música: assets/music/*.mp3 (Kevin MacLeod, CC BY 4.0).
Sem textos (briefing): só a mosca GOAT. Ajuste 1: legenda PT-BR com --ass fala.ass (gerada por legenda.py).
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
    ("TAKE_06_-_episodio_01.mp4", 0.00, 8.80, True, 1.00, 1.07, 2.5,
     [(0.95, 2.05, "equalizer=f=120:t=q:w=1.2:g=7")]),           # vibração do celular em destaque
    ("Take_1.mp4", 0.00, 6.20, False, 1.00, 1.05, 4.5, []),
    ("Take_2.mp4", 0.60, 7.20, False, 1.00, 1.03, 3.2, []),
    ("Take_3.mp4", 0.00, 8.04, False, 1.00, 1.00, 6.0,               # bandeiras sempre inteiras
     [(0.0, 3.55, "PHONE_SOFT"), (5.90, 8.04, "PHONE_SOFT")]),     # Inês na videochamada; Cristiano natural
    ("TAke_4.mp4", 0.40, 11.20, False, 1.00, 1.04, 5.8,
     [(7.70, 9.90, "SPEAKER")]),                                     # Cristiano no alto-falante do celular
    ("Take_5.mp4", 1.60, 9.95, False, 1.00, 1.08, 4.3,
     [(0.0, 8.35, "PHONE_SUBTLE"), (1.27, 1.90, "volume=1.4")]),    # Miguel pela videochamada; "chave" em destaque
    ("Take_06.mp4", 2.40, 10.00, False, 1.00, 1.04, 4.0, []),
    ("Take_7_Final.mp4", 0.00, 8.04, True, 1.00, 1.06, 3.7, []),
]
# ajuste 1: emendas de áudio suaves. take -> (pré-rolagem em s antes do corte com fade-in, fade-out longo em s)
# 5 -> 6: a cauda do take 5 (ruído depois da fala de Miguel) some devagar e o ambiente do take 6 já entra por baixo.
EMENDA = {5: (0.0, 1.85), 6: (1.2, 0.06)}
CAUDA = 1.3      # preto no fim (o som do impacto final respira)
FADE_FIM = 0.6

VOZ = {
    "PHONE_SOFT": ["highpass=f=230", "lowpass=f=5200", "equalizer=f=1800:t=q:w=1:g=3"],
    "PHONE_SUBTLE": ["highpass=f=180", "lowpass=f=6500", "equalizer=f=2000:t=q:w=1:g=2"],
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
# no take 6 a cabeça de Cristiano ocupa o canto superior direito: a mosca passa para o esquerdo, mesma altura e tamanho
e6a, e6b = T_ini6 = starts[6], starts[7]
fc.append(f"[mosca]split=2[mosD][mosE]")
fc.append(f"[vcat][mosD]overlay=x=W-56-w:y=150:enable='not(between(t,{e6a:.3f},{e6b-0.001:.3f}))'[vm1]")
sub = f",subtitles={LEGENDA}:fontsdir={FONTES}" if LEGENDA else ""
fc.append(f"[vm1][mosE]overlay=x=56:y=150:shortest=1:enable='between(t,{e6a:.3f},{e6b-0.001:.3f})'{sub},format=yuv420p[vout]")
fc.append("".join(alab) + f"amix=inputs={len(TAKES)}:normalize=0:duration=longest,apad=whole_dur={TOTAL:.3f},"
          f"atrim=0:{TOTAL:.3f},asplit=2[voz][vozsc]")

# ---- trilha e efeitos: (arquivo, início no vídeo, início no arquivo, duração, volume, fade in, fade out, envelope extra)
T = S
camadas = [
    # 1. Mistério: retrospectiva + segundo envelope
    (os.path.join(MUS, "Deliberate_Thought.mp3"), 0.0, 0.0, T["T2"] + 2.6 - 0.0, 0.85, 0.15, 2.2, None),
    # 2. Descoberta + conexão (piano): entra quando Inês confirma o campo; cai antes da fala de Miguel
    (os.path.join(MUS, "Heartbreaking.mp3"), T["T2"] + 4.1, 0.0, T["T5"] + 0.55 - (T["T2"] + 4.1), 2.2, 1.6, 0.7, None),
    # pulsação grave depois da "chave" até o fim do take 6
    (sfx("SFX Foley/Pessoas/Batida Coração Lento_byEditorPro.mp3"), T["T5"] + 2.6, 0.0, T["T7"] - (T["T5"] + 2.6), 0.32, 2.5, 0.8,
     f"volume='0.45+0.55*(t/{T['T7'] - (T['T5'] + 2.6):.2f})':eval=frame"),
    (sfx("SFX Tonalidade PRO/Violoncelo Grave Sustenido_byEditorPro.mp3"), T["T5"] + 2.2, 0.0, 8.0, 0.30, 1.5, 2.0, None),
    # destaque da palavra "chave"
    (sfx("SFX Hits PRO/Impacto Grave_byEditorPro.mp3"), T["T5"] + 1.30, 0.0, 5.0, 0.22, 0.01, 3.0, None),
    # 4. Determinação: evolução de confiança na 1ª frase de Cristiano, depois suspense
    (sfx("SFX Risers PRO/Riser Tonal Vibrante_byEditorPro.mp3"), T["T6"] + 3.0 - 4.3, 0.0, 7.5, 0.45, 0.5, 1.5, None),
    (sfx("SFX Emoção PRO/Suspense Silencioso_byEditorPro.mp3"), T["T6"] + 5.25, 0.0, 4.2, 0.30, 0.05, 1.5, None),
    # suspensão que leva ao P&B final
    (sfx("SFX Risers PRO/Riser Tonal Reverse_byEditorPro.mp3"), T["T7"] - 3.65, 0.0, 3.9, 0.42, 0.3, 0.25, None),
    # antecipação: mesmo tema da retrospectiva, impacto na chave, grave no fim
    (os.path.join(MUS, "Deliberate_Thought.mp3"), T["T7"], 0.0, TOTAL - T["T7"], 0.75, 0.4, 1.2, None),
    (sfx("SFX Hits PRO/Cinematic Impacto_byEditorPro.mp3"), T["T7"] + 1.6, 0.0, 6.0, 0.40, 0.02, 2.0, None),
    (sfx("SFX Reverb PRO/Reverb Subgrave Longo_byEditorPro.mp3"), FIM_TAKES - 0.15, 0.0, CAUDA + 0.15, 0.35, 0.02, 0.9, None),
    # papel do envelope
    (sfx("SFX Diegetic/Papel Amassado Lento_byEditorPro.mp3"), T["T1"] + 0.3, 1.0, 5.6, 1.4, 0.3, 0.8, None),
    (sfx("SFX Diegetic/Papel Amassado Lento_byEditorPro.mp3"), T["T7"] + 0.1, 3.0, 2.4, 1.0, 0.2, 0.6, None),
    # corte cinematográfico P&B -> cor
    (sfx("SFX Risers PRO/Riser Tonal Reverse_byEditorPro.mp3"), T["T1"] - 3.65, 0.0, 3.9, 0.30, 0.3, 0.25, None),
]
# a 1ª camada: queda breve antes do corte para a cor (suspensão), volta no corte
camadas[0] = camadas[0][:7] + (
    f"volume='if(lt(t,{T['T1']-1.4}),1,if(lt(t,{T['T1']-0.9}),1-0.75*(t-{T['T1']-1.4})/0.5,if(lt(t,{T['T1']}),0.25,1)))':eval=frame",)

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
