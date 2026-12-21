"""Prepara os efeitos do banco do dono (video/sfx) já no tamanho usado, com fade (assets/sfx-limpo/*.wav)."""
import csv, subprocess, re
CAT = {r["nome"]: r["arquivo"] for r in csv.DictReader(open("../../sfx-catalogo.tsv"), delimiter="\t")}
ESCOLHA = {  # nome do arquivo: (nome no catálogo, duração usada)
    "rabisco": ("Lápis Rabiscando", 0.9), "papel": ("Papel Amassado Forte", 0.7),
    "swipe-a": ("Whoosh Swipe9", 0.6), "swipe-b": ("Whoosh Swipe12", 0.44), "swipe-c": ("Whoosh Swipe10", 0.8),
    "swipe-d": ("Whoosh Swipe13", 0.8), "gelo": ("Whoosh Gelo", 1.2), "fino": ("Whoosh Fino3", 1.0),
    "hit-a": ("Impacto Distorcido3", 1.6), "hit-b": ("Impacto Curto", 1.4), "hit-c": ("Cinematic Impacto7", 2.0),
    "certo": ("HUD Confirmação Rápida", 0.9), "erro": ("HUD Erro Forte", 1.0), "placar": ("Futurista Click4", 0.5),
    "ui": ("UI_Interface3", 0.6), "shutter": ("Shutter Vintage5", 0.6), "epico": ("Hit Orquestra Épico", 2.6),
    "riser": ("HUD Rise Fino Crescente", 1.6), "lente": ("Zoom Lente Camera3", 0.6),
}
for nome, (cat, dur) in ESCOLHA.items():
    src = "../../sfx/" + CAT[cat]
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-af", "silencedetect=n=-45dB:d=0.02", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"silence_end: ([\d.]+)", out)
    s0 = re.findall(r"silence_start: ([\d.]+)", out)
    ini = float(m[0]) if m and s0 and float(s0[0]) < 0.01 else 0.0
    ini = max(0, ini - 0.01)
    fo = min(0.35 * dur, 0.4)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-t", str(dur), "-i", src, "-af",
                    f"afade=t=in:d=0.006,afade=t=out:st={dur-fo}:d={fo},alimiter=limit=0.7,aresample=48000",
                    "-ac", "2", f"assets/sfx-limpo/{nome}.wav"], check=True)
    print(nome, cat, round(ini, 3), dur)
