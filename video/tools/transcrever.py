"""Transcreve áudio/vídeo para .srt com timestamps por palavra (Whisper local, CPU).
Uso: python3 transcrever.py entrada.mp4 [saida.srt] [--modelo small] [--idioma pt]"""
import sys, json
from faster_whisper import WhisperModel

def ts(s):
    ms = round(s * 1000)
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"

def opt(nome, padrao):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else padrao

modelo, idioma = opt("--modelo", "small"), opt("--idioma", "pt")
args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and not sys.argv[i - 1].startswith("--")]
entrada = args[0]
saida = args[1] if len(args) > 1 else entrada.rsplit(".", 1)[0] + ".srt"

segs, info = WhisperModel(modelo, device="cpu", compute_type="int8").transcribe(entrada, language=idioma, word_timestamps=True, vad_filter=True)
segs = list(segs)
with open(saida, "w", encoding="utf-8") as f:
    for i, s in enumerate(segs, 1):
        f.write(f"{i}\n{ts(s.start)} --> {ts(s.end)}\n{s.text.strip()}\n\n")
# palavras com tempo, para legendas animadas palavra a palavra
with open(saida.rsplit(".", 1)[0] + ".words.json", "w", encoding="utf-8") as f:
    json.dump([{"w": w.word.strip(), "start": w.start, "end": w.end} for s in segs for w in s.words], f, ensure_ascii=False)
print(f"{saida} ({info.language}, {len(segs)} trechos)")
