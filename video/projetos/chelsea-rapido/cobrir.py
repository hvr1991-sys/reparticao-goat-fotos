"""Roda o rapido.py com a caixa da legenda em português de tamanho fixo cobrindo a legenda em inglês do original."""
import json, sys, os, re
sys.argv = sys.argv[:]
REP = "/home/user/reparticao-goat-fotos/video/tools"
sys.path.insert(0, REP)
import rapido
DET = json.load(open(os.environ["DET"])); FPS = 10
BX0, BX1, BY0, BY1 = 90, 990, 1368, 1532   # cobre x 182–897, y 1387–1512 (inglês, em 1080×1920) com folga
# intervalos com legenda em inglês na tela
iv = []
for i, o in enumerate(DET):
    if o is None: continue
    t = i / FPS
    if iv and t - iv[-1][1] <= 0.35: iv[-1][1] = t
    else: iv.append([t, t])
iv = [[max(0, a - 0.12), b + 0.15] for a, b in iv]
orig = rapido.legendas_ass
def nova(palavras, caminho, y, tam, cor, caixa=False):
    segs = json.load(open(os.environ["SEGS"])) if os.environ.get("SEGS") else [[0, 1e9]]
    txt = None
    for a, b in segs:  # cada frase da legenda original vira um bloco próprio (não junta frases vizinhas)
        ws = [p for p in palavras if a - 0.01 <= p["start"] < b]
        if not ws: continue
        orig(ws, caminho, (BY0 + BY1) // 2, tam, cor, caixa)
        t = open(caminho, encoding="utf-8").read().split("\n")
        txt = t if txt is None else txt + [l for l in t if l.startswith("Dialogue")]
    txt = [l for l in txt if l.strip()]
    seg_ = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x))(*s.split(":"))
    idx = [i for i, l in enumerate(txt) if l.startswith("Dialogue")]
    for i, j in zip(idx, idx[1:]):  # nunca duas legendas na tela ao mesmo tempo
        p, q = txt[i].split(",", 3), txt[j].split(",", 3)
        if seg_(p[2]) > seg_(q[1]): p[2] = q[1]; txt[i] = ",".join(p)
    seg = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x))(*s.split(":"))
    ev, out = [], []
    for l in txt:
        if l.startswith("Dialogue: 1,") and seg(l.split(",")[2]) <= seg(l.split(",")[1]): continue
        if l.startswith("Dialogue: 1,"): ev.append(l.split(",")[1:3])
        if l.startswith("Dialogue: 0,"):  # caixa por grupo: troca pela caixa fixa
            a, b = l.split(",")[1:3]; ev.append([a, b]); continue
        out.append(l)
    seg = lambda s: (lambda h, m, x: int(h) * 3600 + int(m) * 60 + float(x))(*s.split(":"))
    todos = sorted(iv + [[seg(a), seg(b)] for a, b in ev])
    m = []
    for a, b in todos:
        if m and a <= m[-1][1] + 0.05: m[-1][1] = max(m[-1][1], b)
        else: m.append([a, b])
    box = rapido.caixa_ass(BX1 - BX0, BY1 - BY0)
    for a, b in m:
        out.append(f"Dialogue: 0,{rapido.ass_tempo(a)},{rapido.ass_tempo(b)},L,,0,0,0,,{{\\an7\\pos({BX0},{BY0})\\p1\\bord0\\shad0\\1c&H0B0B0B&}}{box}{{\\p0}}")
    open(caminho, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("caixas:", m, file=sys.stderr)
rapido.legendas_ass = nova
rapido.main()
