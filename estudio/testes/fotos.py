"""Prova do detector de foto repetida: a mesma foto cortada, virada, girada, em duas tintas ou menor tem de ser pega; fotos diferentes, mesmo do mesmo uniforme, não.
Uso: python3 testes/fotos.py [pasta de fotos]   (padrão: o acervo em ../busca)"""
import concurrent.futures as cf, glob, itertools, os, sys, tempfile
import numpy as np
from PIL import Image, ImageOps
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/ferramentas"); import encaixe as E
def deriva(f, d):
    im = Image.open(f).convert("RGBA"); w, h = im.size; a = im.getchannel("A"); b = a.getbbox(); im = im.crop(b); w, h = im.size; r = {}
    r["virada"] = ImageOps.mirror(im); r["rosto e peito"] = im.crop((int(w * .15), 0, int(w * .85), int(h * .55))); r["girada e menor"] = im.resize((w // 2, h // 2)).rotate(8, expand=True)
    c = ImageOps.colorize(ImageOps.grayscale(im.convert("RGB")), "#200008", "#ffd318").convert("RGBA"); c.putalpha(im.getchannel("A")); r["duas tintas"] = c; o = []
    for n, i in r.items(): p = os.path.join(d, f"{abs(hash(f))}-{n}.png"); i.save(p); o.append((f, p, True, n))
    return o
def um(t): return E.mesma(E.traços(t[0]), E.traços(t[1])), t
if __name__ == "__main__":
    A = sorted(f for x in ("png", "jpg", "webp") for f in glob.glob(os.path.join(sys.argv[1] if len(sys.argv) > 1 else R + "/../busca", "**/*." + x), recursive=True)); bons = [f for f in A if "_original" not in f and min(Image.open(f).size) > 350]
    print(len(A), "arquivos,", len(bons), "fotos"); d = tempfile.mkdtemp(); T = [t for f in bons[:: max(1, len(bons) // 12)] for t in deriva(f, d)]; pares = list(itertools.combinations(bons, 2)); mesmos = [p for p in pares if os.path.dirname(p[0]) == os.path.dirname(p[1])]; resto = [p for p in pares if p not in set(mesmos)]
    igual = lambda a, b: np.abs(np.asarray(Image.open(a).convert("L").resize((48, 48)), float) - np.asarray(Image.open(b).convert("L").resize((48, 48)), float)).mean() < 4  # o acervo guarda a mesma foto em mais de uma pasta
    T += [(a, b, igual(a, b), "guardada em duas pastas") for a, b in mesmos[:150] + resto[:: max(1, len(resto) // 150)]]
    with cf.ProcessPoolExecutor() as e: r = list(e.map(um, T))
    P = [x for x in r if x[1][2]]; N = [x for x in r if not x[1][2]]; fp = [x for x in N if x[0]]; fn = [x for x in P if not x[0]]
    print(f"repetidas pegas: {len(P) - len(fn)}/{len(P)} · diferentes liberadas: {len(N) - len(fp)}/{len(N)}")
    for v, t in fn: print("  não pegou:", os.path.basename(t[0]), t[3])
    for v, t in fp: print("  acusou:", *[os.path.relpath(x, R + "/..") for x in t[:2]], round(v, 2))
    sys.exit(1 if fn or fp else 0)
