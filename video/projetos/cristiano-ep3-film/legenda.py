#!/usr/bin/env python3
"""Legenda em português do Brasil — Ep. 03. A fala é em português de Portugal; cada frase vira a versão BR.
Estilo do briefing (cinematográfico): frase inteira, branca, Barlow Condensed SemiBold, contorno preto discreto e
sombra suave, centralizada no terço de baixo, até 2 linhas, sem karaokê/palavra a palavra, sem nome do personagem.
Tempos medidos no áudio de cada take (início/fim da voz) e convertidos para o vídeo final pelos cortes do build.py.
Uso: python3 legenda.py saida.ass"""
import os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(AQUI, "build.py"), encoding="utf-8").read()
TAKES = eval(re.search(r"TAKES = (\[.*?\n\])", src, re.S).group(1))
inicio, t = [], 0.0
for tk in TAKES:
    inicio.append(t); t += tk[2] - tk[1]

# (take, início, fim) em segundos do arquivo original do take
FALAS = [
    (0, 5.60, 6.95, "Mais um motivo para marcar."),
    (0, 7.50, 8.95, "Mas que porta essa chave abre?"),
    (1, 5.45, 7.85, "Afinal, a chave era mesmo de verdade."),
    (2, 2.95, 4.85, "A Inês me pediu para preparar esta sala."),
    (2, 5.05, 6.35, "Vamos descobrir por quê."),
    (3, 4.95, 6.45, "Chuteiras, bolas..."),
    (3, 6.75, 7.95, "Para quem é tudo isso?"),
    (4, 2.70, 6.15, "Há crianças que sonham em jogar, mas não têm material."),
    (4, 6.50, 9.45, "Aprendi com você que nunca devemos desistir."),
    (5, 2.90, 5.20, "Vamos descobrir como podemos ajudá-las."),
    (5, 5.60, 6.95, "Ninguém deveria ficar de fora."),
    (6, 2.90, 6.10, "Cristiano, são sete países, além de Portugal."),
    (6, 6.85, 8.45, "E ainda tem outro para ser revelado."),
    (7, 0.85, 4.30, "Sem essa pessoa, não conseguimos abrir o campo para todos."),
]
Y, TAM = 1640, 64     # terço de baixo, acima da interface do Instagram/TikTok


def ts(s):
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02}:{cs // 100 % 60:02}.{cs % 100:02}"


ev = []
for k, a, b, txt in FALAS:
    ini, fim = TAKES[k][1], TAKES[k][2]
    a, b = max(a, ini), min(b, fim - 0.04)
    ev.append([inicio[k] + a - ini, inicio[k] + b - ini, txt])
for e, p in zip(ev, ev[1:]):
    e[1] = min(e[1], p[0] - 0.04)

with open(sys.argv[1], "w", encoding="utf-8") as f:
    f.write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Barlow Condensed SemiBold,{TAM},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0.5,0,1,2.6,1.6,8,110,110,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for a, b, txt in ev:
        f.write(f"Dialogue: 0,{ts(a)},{ts(b)},L,,0,0,0,,{{\\an2\\pos(540,{Y})\\blur0.6\\fad(90,90)}}{txt}\n")
print(sys.argv[1], len(ev), "falas")
