"""Tempo de cada palavra da narração (faster-whisper medium); o texto exibido é o do roteiro.
Uso: python3 tempos.py  -> palavras.json"""
import json, re, difflib
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
out = {}
for c in json.load(open("roteiro.json")):
    segs, _ = m.transcribe(f"assets/voz/{c['id']}.mp3", language="pt", word_timestamps=True)
    ws = [w for s in segs for w in s.words]
    ref = c["txt"].split()
    sm = difflib.SequenceMatcher(a=[norm(w) for w in ref], b=[norm(w.word) for w in ws], autojunk=False)
    t = [None] * len(ref)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n): t[a + i] = (ws[b + i].start, ws[b + i].end)
    # palavras sem par (ex.: "2027" lido como "dois mil e vinte e sete"): reparte o vão entre os vizinhos
    fim = ws[-1].end if ws else 1.0
    i = 0
    while i < len(t):
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None: j += 1
            a = t[i - 1][1] if i else 0.0
            b = t[j][0] if j < len(t) else fim
            for k in range(i, j): t[k] = (a + (b - a) * (k - i) / (j - i), a + (b - a) * (k - i + 1) / (j - i))
            i = j
        else: i += 1
    out[c["id"]] = [[w, round(s, 2), round(e, 2)] for w, (s, e) in zip(ref, t)]
    print(c["id"], sum(x is not None for x in sm.get_matching_blocks()), len(ref), len(ws))
json.dump(out, open("palavras.json", "w"), ensure_ascii=False)
assert all(len(v) == len(c["txt"].split()) for c, v in zip(json.load(open("roteiro.json")), out.values()))
