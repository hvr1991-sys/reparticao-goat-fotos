"""Prova da identificação de letra: palavras com fonte, tamanho e posição conhecidos, em imagem pequena, com ruído e JPEG."""
import json, os, subprocess, sys, tempfile, concurrent.futures as cf
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, "ferramentas")); import referencia as F
CASOS = [("anton", 400, "MATCH DAY", 0, 0), ("bebas-neue", 400, "SEMIFINAL", 0, 0), ("playfair-display", 700, "Believers", 0, 0), ("permanent-marker", 400, "WELCOME", 0, 0), ("montserrat", 800, "CAMPEÃO", 0, 0), ("league-gothic", 400, "RUMO AO TÍTULO", 40, 0), ("alfa-slab-one", 400, "1970", 0, 0), ("archivo-black", 400, "OBRIGADO", -20, 0), ("space-grotesk", 700, "Next match", 0, 0), ("oswald", 600, "FINAL", 0, -8), ("bodoni-moda", 700, "Capitão", 0, 0), ("pacifico", 400, "Obrigado", 0, 0), ("anton", 400, "BEGRAOUI", 0, 0, 12), ("archivo-black", 400, "REFORÇO", 0, 0, 9)]


def um(c):
    i, peso, t, tr, rot, inc = (*c, 0)[:6]; f = next(x for x in F.acervo() if x["id"] == i and x["peso"] == peso and not x["italico"]); W, H = 1080, 1350; r = F.desenha(F.ttf(f["arq"]), t, 160, tr); mk = F.reto(r[0], -inc) if inc else r[0]; k = 700 / r[3]; tam = 160 * k; m = Image.fromarray((mk * 255).astype(np.uint8)); b = F.caixa_de(mk); m = m.crop(b).resize((round((b[2] - b[0]) * k), round(r[4] * k)), Image.LANCZOS); x, y = 190, 500
    im = Image.new("RGB", (W, H), "#1B3A6B"); w, h = m.size; cx, cy = x + w / 2, y + h / 2
    if rot: m = m.rotate(rot * -1, Image.BICUBIC, expand=True)
    im.paste(Image.new("RGB", m.size, "#F3E9D0"), (round(cx - m.width / 2), round(cy - m.height / 2)), m); im = im.resize((540, 675), Image.LANCZOS); a = np.asarray(im).astype(int) + np.random.default_rng(1).normal(0, 9, (675, 540, 3)); d = tempfile.mkdtemp(); p = d + "/r.jpg"; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(p, quality=70)
    cxa = f"{(cx - m.width / 2) / W * 100 - 2},{(cy - m.height / 2) / H * 100 - 1.5},{m.width / W * 100 + 4},{m.height / H * 100 + 3}"
    o = subprocess.run([sys.executable, os.path.join(R, "ferramentas/referencia.py"), "letra", p, t, "--caixa", cxa, "--rot", str(rot), "--saida", d + "/l.jpg", "--w", "1080", "--h", "1350"], capture_output=True, text=True); L = json.loads(o.stdout[:o.stdout.rindex("]") + 1]); ids = [z["id"] for z in L]; pos = ids.index(i) + 1 if i in ids else 99
    v = next((z["camada"] for z in L if z["id"] == i), None); ey = cy - h / 2 - (r[2] + r[5]) * k; ex = cx - r[3] * k / 2 - r[1] * k
    return i, t, pos, L[0]["id"], L[0]["nota"], v and [round(v["tam"] / tam * 100 - 100, 1), round(v["x"] - ex), round(v["y"] - ey), v["peso"] - peso, v.get("inclinar", 0) - inc]


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as e: L = list(e.map(um, CASOS))
    for l in L: print(*l)
    t1, t3 = sum(l[2] == 1 for l in L), sum(l[2] <= 3 for l in L); med = [l for l in L if l[5] and abs(l[5][0]) < 6 and abs(l[5][1]) < 14 and abs(l[5][2]) < 14]
    print(f"primeira: {t1}/{len(L)} · entre as três: {t3}/{len(L)} · tamanho e lugar certos: {len(med)}/{len(L)}"); sys.exit(0 if t3 >= len(L) - 1 and len(med) >= len(L) - 1 else 1)
