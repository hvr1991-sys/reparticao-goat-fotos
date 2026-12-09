"""Gera index.html do vídeo "Aumento do número de estrangeiros" (Vini Pereira, Arábia Saudita).

Tempos já no vídeo cortado (assets/presenter.mp4, ver corte.py / corte.json).
Recortes do apresentador: assets/cut/gancho-NN.webm (recorte_ganchos.py), janelas em CUT_WINS.
"""
DUR = 86.49
CUTS = [8.665, 19.889, 25.128, 25.93, 29.726, 33.121, 34.979, 36.907, 40.034, 42.618, 54.029, 61.422, 64.938, 67.572, 73.197, 82.692]
CUT_WINS = [(0, 5.1), (15.0, 17.7), (18.3, 19.9), (22.6, 25.13), (27.9, 29.72), (35.0, 40.05), (57.7, 61.42), (63.6, 64.94), (70.6, 73.2), (80.8, 86.49)]

# pico de cada efeito (s) — o som é posicionado para o pico cair no instante do movimento
PICO = dict(impacto=.34, whoosh=.21, whoosh2=.53, click=.05, tick=.11, shutter=.06, ui=.09, ui2=.14, riser=.27, zoom=.22, glitch=.05)
LEN = dict(impacto=1.4, whoosh=.9, whoosh2=.9, click=.5, tick=.25, shutter=.7, ui=.9, ui2=.9, riser=2.6, zoom=.5, glitch=.45)
SONS = [
    ("impacto", 0.12, .5), ("whoosh2", 1.0, .3), ("impacto", 1.68, .55), ("whoosh", 3.1, .35), ("ui", 4.12, .4), ("whoosh", 4.85, .22),
    ("whoosh2", 5.12, .45), ("shutter", 5.55, .35), ("ui2", 6.0, .3), ("whoosh", 8.5, .35),
    ("ui", 9.3, .4), *[("tick", 9.5 + i * 0.09, .22) for i in range(6)], ("whoosh", 11.62, .25),
    ("zoom", 11.79, .45), ("ui2", 12.2, .3), ("whoosh", 13.45, .35),
<<<<<<< Updated upstream
    ("impacto", 15.05, .4), ("whoosh", 15.38, .35), ("click", 16.93, .45),
=======
    ("impacto", 15.05, .4), ("whoosh", 15.38, .35), ("click", 16.93, .45), ("tick", 10.38, .3), ("tick", 12.48, .3), ("tick", 32.03, .3), ("whoosh", 58.33, .25), ("whoosh", 61.2, .2),
>>>>>>> Stashed changes
    *[("tick", 18.35 + i * 0.1, .25) for i in range(5)], ("whoosh2", 22.63, .35),
    ("whoosh2", 25.13, .45), ("shutter", 25.45, .3), ("whoosh", 26.3, .3),
    ("impacto", 28.01, .55), ("ui", 31.5, .4), ("whoosh", 34.75, .25),
    ("impacto", 35.89, .4), *[("tick", 35.92 + i * 0.09, .2) for i in range(5)], ("click", 36.39, .3), ("click", 38.08, .4),
    ("whoosh2", 42.62, .45), ("ui2", 42.88, .3), ("click", 45.02, .35), ("whoosh", 45.42, .3),
    ("ui", 47.72, .35), ("click", 50.46, .4), ("click", 51.6, .4), ("click", 53.14, .4), ("click", 54.85, .4), ("whoosh", 55.4, .3),
    ("impacto", 57.81, .5), ("whoosh", 58.11, .3), ("click", 59.45, .4), ("click", 60.23, .4), ("click", 60.83, .4), ("whoosh", 61.35, .22),
    ("riser", 63.71, .35), ("whoosh", 64.85, .2),
    ("glitch", 70.72, .35), ("glitch", 70.98, .3), ("whoosh", 73.1, .2),
<<<<<<< Updated upstream
    ("whoosh2", 73.2, .45), ("click", 74.58, .35), ("whoosh", 75.55, .3),
=======
    ("whoosh2", 73.2, .45), ("click", 73.65, .3), ("whoosh", 74.05, .3), ("whoosh", 74.8, .3), ("whoosh", 77.75, .3),
>>>>>>> Stashed changes
    ("whoosh", 80.88, .35), ("impacto", 83.46, .45), ("impacto", 85.88, .6), ("riser", 85.95, .35),
]


def audio_tags():
    out = []
    for i, (n, t, v) in enumerate(SONS):
        s = t - PICO[n]
        ms = max(0.0, -s)
        s = max(0.0, s)
        d = min(LEN[n] - ms, DUR - s)
        out.append(f'<audio id="sfx{i:02d}" class="clip" src="assets/sfx-limpo/{n}.wav" data-start="{s:.3f}" data-media-start="{ms:.3f}" '
                   f'data-duration="{d:.3f}" data-track-index="{20 + i % 4}" data-volume="{v}"></audio>')
    return "\n      ".join(out)


def cut_tags():
    return "\n          ".join(
        f'<video id="cut-{i:02d}" class="clip cutv" src="assets/cut/gancho-{i:02d}.webm" data-start="{a}" data-media-start="0" '
        f'data-duration="{b - a:.2f}" data-track-index="{6 + i % 2}" data-layout-allow-occlusion muted playsinline></video>'
        for i, (a, b) in enumerate(CUT_WINS))


HTML = open("modelo.tpl", encoding="utf-8").read()
HTML = (HTML.replace("{{DUR}}", f"{DUR}").replace("{{SONS}}", audio_tags()).replace("{{CUTS_TAGS}}", cut_tags())
        .replace("{{CUTS}}", str(CUTS)).replace("{{CUT_WINS}}", str([list(w) for w in CUT_WINS])))
open("index.html", "w", encoding="utf-8").write(HTML)
print("index.html gerado,", len(SONS), "efeitos")
