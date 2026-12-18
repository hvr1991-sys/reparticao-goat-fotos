#!/usr/bin/env python3
"""Legenda em português do Brasil (ajuste 1): a fala é em português de Portugal; cada frase vira a versão BR e as
palavras que não mudam guardam o tempo exato do Whisper (as outras são interpoladas dentro da frase).
Uso: python3 legenda.py saida.ass   (lê fala-palavras.json: tempos no vídeo final)"""
import difflib, json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "tools"))
import rapido

BR = [
    "Depois do próximo gol, às sete.",
    "Você vai entender por quê.",
    "Depois de mais um gol, o segundo envelope revelou um contato na Madeira.",
    "Bom dia, Cristiano. Parabéns pelo gol.",
    "Este é o campo da fotografia.",
    "Uma bandeira para cada gol que te faltava.",
    "Nove gols, nove bandeiras.",
    "Cada uma representa uma etapa.",
    "Este é o Miguel. Foi ele quem começou tudo isso.",
    "Oi, Miguel. Me conta.",
    "A chave está no terceiro envelope.",
    "Mas você só pode abrir depois do próximo gol.",
    "Mais um motivo para marcar.",
    "Mas que porta essa chave abre?",
    "Afinal, a chave era mesmo verdadeira.",
]
Y, Y_BANDEIRAS, TAM = 1560, 1770, 62          # no take 3 a legenda desce para não cobrir o desenho das bandeiras
TAKE3 = (21.60, 29.64)

norm = lambda s: re.sub(r"[^\wà-ú]", "", s.lower())
frases = json.load(open(os.path.join(AQUI, "fala-palavras.json"), encoding="utf-8"))
assert len(frases) == len(BR)
out = []
for orig, texto in zip(frases, BR):
    novas = texto.split()
    a_, b_ = orig[0]["start"], orig[-1]["end"]
    tempos = [None] * len(novas)
    sm = difflib.SequenceMatcher(a=[norm(w["w"]) for w in orig], b=[norm(w) for w in novas], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            tempos[j + k] = (orig[i + k]["start"], orig[i + k]["end"])
    j = 0
    while j < len(novas):                      # trechos sem correspondência: dividem o tempo livre pelo tamanho
        if tempos[j]:
            j += 1; continue
        k = j
        while k < len(novas) and not tempos[k]:
            k += 1
        ini = tempos[j - 1][1] if j else a_
        fim = tempos[k][0] if k < len(novas) else b_
        if fim - ini < 0.12 * (k - j):          # sem espaço: pega também o tempo da palavra vizinha
            ini = tempos[j - 1][0] if j else ini
            fim = tempos[k][1] if k < len(novas) else fim
        pesos = [len(w) + 1 for w in novas[j:k]]
        t = ini
        for m, p in zip(range(j, k), pesos):
            d = (fim - ini) * p / sum(pesos)
            tempos[m] = (t, t + d); t += d
        j = k
    for m in range(1, len(tempos)):            # monotônico
        if tempos[m][0] < tempos[m - 1][0]:
            tempos[m] = (tempos[m - 1][1], max(tempos[m][1], tempos[m - 1][1] + 0.1))
    out += [{"w": w, "start": round(a, 3), "end": round(b, 3)} for w, (a, b) in zip(novas, tempos)]

saida = sys.argv[1]
rapido.legendas_ass(out, saida, Y, TAM, "branco")
linhas = open(saida, encoding="utf-8").read().split("\n")
def seg(t):
    h, m, s = t.split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
for i, l in enumerate(linhas):
    if l.startswith("Dialogue:") and TAKE3[0] <= seg(l.split(",")[1]) < TAKE3[1]:
        linhas[i] = l.replace(f"\\pos(540,{Y})", f"\\pos(540,{Y_BANDEIRAS})")
open(saida, "w", encoding="utf-8").write("\n".join(linhas))
print(saida, len(out), "palavras")
