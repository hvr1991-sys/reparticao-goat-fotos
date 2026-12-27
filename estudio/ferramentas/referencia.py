"""Referência enviada no pedido: mede, identifica a letra, lê cores e compara com a arte.
Chamado por `node cli.mjs ref …`. A medida ajuda; quem decide é o olho de quem abre as imagens.

  medir    <ref> <pasta> [--w 1080 --h 1350]      ficha.md, medidas.json, grade.jpg, detalhe-*.jpg
  cor      <ref> x,y [x,y …]                      cor nos pontos (em % da imagem, como na grade)
  letra    <ref> "TEXTO" --caixa x,y,w,h [--w --h] [--rot graus] [--cor #hex] [--saida letra.jpg] [--so familia,…]
                                                  fontes mais parecidas e a camada pronta (caixa em %)
  comparar <ref> <arte> <saida.jpg> [--topo] [--luz]  lado a lado, mapa das diferenças e notas
           --topo: mesma escala, alinhada no alto (referência cortada) · --luz: ignora a cor (cor trocada a pedido)
"""
import argparse, concurrent.futures as cf, glob, json, os, re, signal, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "estudio-fontes")
hexa = lambda c: "#%02X%02X%02X" % tuple(int(round(float(v))) for v in c)
lab = lambda a: cv2.cvtColor(a.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def abre(f):
    im = ImageOps.exif_transpose(Image.open(f))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA"); fundo = Image.new("RGBA", im.size, "white"); im = Image.alpha_composite(fundo, im)
    return im.convert("RGB")


def rotulo(tam=16):
    return ImageFont.truetype(os.path.join(RAIZ, "assets/fontes/InstrumentSans-Bold.ttf"), tam)


# ---------- medir ----------
def paleta(a, n=7):
    p = cv2.resize(a, (120, max(1, int(120 * a.shape[0] / a.shape[1]))), interpolation=cv2.INTER_AREA).reshape(-1, 3)
    L = lab(p[None])[0]; cv2.setRNGSeed(1)
    _, r, c = cv2.kmeans(L, min(n * 2, len(p)), None, (3, 40, .2), 3, cv2.KMEANS_PP_CENTERS)
    g = [[c[i], int((r == i).sum())] for i in range(len(c))]; g.sort(key=lambda x: -x[1]); out = []
    for cor, q in g:  # junta tons quase iguais
        for o in out:
            if np.linalg.norm(o[0] - cor) < 9: o[0] = (o[0] * o[1] + cor * q) / (o[1] + q); o[1] += q; break
        else: out.append([cor, q])
    rgb = lambda c: cv2.cvtColor(np.float32([[c]]), cv2.COLOR_LAB2RGB)[0, 0].clip(0, 1) * 255
    return [{"cor": hexa(rgb(c)), "area": round(100 * q / len(p), 1)} for c, q in sorted(out, key=lambda x: -x[1])[:n]]


def tons(a):
    y = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); L = lab(a)
    fino = cv2.absdiff(y, cv2.GaussianBlur(y, (0, 0), 1.2)); liso = cv2.GaussianBlur(cv2.absdiff(y, cv2.GaussianBlur(y, (0, 0), 6)), (0, 0), 6)
    calmo = fino[liso <= np.percentile(liso, 30)]
    p = [int(np.percentile(y, k)) for k in (1, 25, 50, 75, 99)]
    return {"preto": p[0], "escuros": p[1], "medio": p[2], "claros": p[3], "branco": p[4], "saturacao": int(hsv[..., 1].mean() / 2.55), "temperatura": round(float(L[..., 2].mean()), 1), "grao": round(float(calmo.mean()), 2), "detalhe": round(float((cv2.Canny(y, 60, 160) > 0).mean() * 100), 1)}


def grade(im, larg=1400):
    im = im.resize((larg, round(larg * im.height / im.width)), Image.LANCZOS); m = 34; f = rotulo(15)
    o = Image.new("RGB", (im.width + m, im.height + m), "#111"); o.paste(im, (m, m)); d = ImageDraw.Draw(o, "RGBA")
    for i in range(0, 21):
        k = i / 20; x, y = m + k * im.width, m + k * im.height; forte = i % 2 == 0; c = (0, 255, 255, 150 if forte else 55)
        d.line([(x, m), (x, o.height)], fill=c); d.line([(m, y), (o.width, y)], fill=c)
        if forte:
            d.text((min(x, o.width - 14), 8), str(i * 5), fill="white", font=f, anchor="ma"); d.text((m - 6, min(y, o.height - 9)), str(i * 5), fill="white", font=f, anchor="rm")
    return o


def medir(a):
    im = abre(a.ref); os.makedirs(a.pasta, exist_ok=True); x = np.asarray(im); W, H = a.w or 1080, a.h or 1350
    grade(im).save(os.path.join(a.pasta, "grade.jpg"), quality=88)
    n = 0
    for j in range(3):
        for i in range(2):  # 6 pedaços ampliados, com sobra nas bordas
            n += 1; c = [i / 2 - .03, j / 3 - .03, (i + 1) / 2 + .03, (j + 1) / 3 + .03]; q = [max(0, v) if k < 2 else min(1, v) for k, v in enumerate(c)]
            p = im.crop((round(q[0] * im.width), round(q[1] * im.height), round(q[2] * im.width), round(q[3] * im.height)))
            p.resize((1000, round(1000 * p.height / p.width)), Image.LANCZOS).save(os.path.join(a.pasta, f"detalhe-{n}.jpg"), quality=88)
    faixas = [{"faixa": nm, "cores": [c["cor"] for c in paleta(x[int(k0 * len(x)):int(k1 * len(x))], 3)]} for nm, k0, k1 in (("topo", 0, .33), ("meio", .33, .66), ("base", .66, 1))]
    r = {"tamanho": [im.width, im.height], "proporcao": round(im.width / im.height, 3), "destino": [W, H], "paleta": paleta(x), "por_faixa": faixas, "tons": tons(x)}
    json.dump(r, open(os.path.join(a.pasta, "medidas.json"), "w"), indent=1, ensure_ascii=False)
    t = r["tons"]; dif = abs(im.width / im.height - W / H)
    md = f"""# Ficha da referência

Imagem de {im.width}×{im.height}. Destino {W}×{H}: 1% = {W / 100:g} px na largura e {H / 100:g} px na altura.
{"**Referência pequena:** letra fina e textura não dão para ler com certeza. Diga na entrega o que foi deduzido." if min(im.size) < 700 else ""}
{"**Proporção diferente do destino:** mantenha a relação entre os elementos e recomponha o respiro. Não estique." if dif > .06 else ""}
Paleta: {", ".join(f"{c['cor']} ({c['area']:g}%)" for c in r["paleta"])}
Tons 0–255: preto {t['preto']}, médio {t['medio']}, branco {t['branco']} · saturação {t['saturacao']}% · grão {t['grao']} · detalhe {t['detalhe']}%

Abra `grade.jpg` e todos os `detalhe-N.jpg`. Preencha tudo, com números lidos na grade (em %).

## 1. Elementos, do fundo para a frente
| elemento | x | y | largura | altura | giro | cor | na frente ou atrás de quem | acabamento (borda, sombra, textura, mescla) |
|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  |

## 2. Letras (rode `ref letra` em cada tipo)
| texto na referência | nosso texto | fonte | altura | espaçamento | caixa | efeito |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

## 3. Fotografia
Recorte e enquadramento · tamanho da pessoa na arte · direção da luz · cor (natural, duas tintas, P&B) · contorno · sombra:

## 4. Assinatura: as 3 a 6 coisas que fazem esta arte ser ela
-
-
-

## 5. Plano: cada item da assinatura → camada da nossa arte
-

## 6. O que não vem junto (logo, foto, pessoa, texto, marca d'água) e o que entra no lugar
-
"""
    open(os.path.join(a.pasta, "ficha.md"), "w").write(md); print(md.split("Abra `grade")[0]); print("->", a.pasta)


def cor(a):
    x = np.asarray(abre(a.ref)).astype(float); H, W = x.shape[:2]; r = max(1, W // 300)
    for p in a.pontos:
        u, v = [float(k) for k in p.split(",")]; i, j = int(min(W - 1, u / 100 * W)), int(min(H - 1, v / 100 * H))
        print(p, hexa(np.median(x[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1].reshape(-1, 3), axis=0)))


# ---------- letra ----------
def acervo():
    """fontes abertas do Fontsource (OFL, Apache, UFL), baixadas uma vez para o cache; sem rodar scripts de instalação"""
    L = json.load(open(os.path.join(RAIZ, "ferramentas/fontes.json"))); nomes = [x for v in L.values() for x in v]; base = os.path.join(CACHE, "node_modules/@fontsource")
    falta = [n for n in nomes if not os.path.isdir(os.path.join(base, n))]
    if falta:
        os.makedirs(CACHE, exist_ok=True); open(os.path.join(CACHE, "package.json"), "w").write('{"private":true}')
        r = subprocess.run(["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", "--no-package-lock", "--loglevel=error", *["@fontsource/" + n for n in nomes]], cwd=CACHE, capture_output=True, text=True)
        if r.returncode: print("aviso: não baixei o acervo de fontes:", r.stderr.strip()[-300:], file=sys.stderr)
    cl = {n: k for k, v in L.items() for n in v}; out = []
    for n in nomes:
        for f in glob.glob(os.path.join(base, n, "files", f"{n}-latin-*-*.woff2")):
            m = re.search(r"-latin-(\d+)-(normal|italic)\.woff2$", f)
            if m: out.append({"id": n, "classe": cl[n], "peso": int(m[1]), "italico": m[2] == "italic", "arq": f})
    for d in ("goat", "livre"):  # fontes das identidades entram no mesmo páreo
        p = os.path.join(RAIZ, "identidades", d, "identidade.json")
        for f in json.load(open(p))["fontes"]: out.append({"id": f["familia"].lower().replace(" ", "-"), "classe": "identidade " + d, "peso": f["peso"], "italico": bool(f.get("italico")), "arq": os.path.normpath(os.path.join(os.path.dirname(p), f["src"])), "da_identidade": True})
    return out


def ttf(f):
    """o FreeType daqui pode não abrir WOFF2: guarda uma cópia TTF no cache"""
    if not f.endswith(".woff2"): return f
    d = os.path.join(CACHE, "ttf", os.path.basename(f)[:-6] + ".ttf")
    if not os.path.exists(d):
        from fontTools.ttLib import TTFont
        os.makedirs(os.path.dirname(d), exist_ok=True); t = TTFont(f); t.flavor = None; tmp = f"{d}.{os.getpid()}"; t.save(tmp); os.replace(tmp, d)
    return d


def caixa_de(m):
    ys, xs = np.where(m); return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else None


def tira_de(m, alt=72, larg=None):
    b = caixa_de(m); p = m[b[1]:b[3], b[0]:b[2]].astype(np.float32); return cv2.resize(p, (larg or max(8, round(p.shape[1] * alt / p.shape[0])), alt), interpolation=cv2.INTER_AREA)


def desenha(f, texto, S=160, tr=0):
    """máscara do texto + deslocamentos relativos à origem da linha de base; tr em milésimos"""
    ft = ImageFont.truetype(f, S); ls = tr * S / 1000; larg = sum(ft.getlength(c) for c in texto) + abs(ls) * len(texto) + S * 2
    im = Image.new("L", (int(larg), int(S * 2.4))); d = ImageDraw.Draw(im); x0, y0 = S, int(S * 1.6); x = x0
    if not tr: d.text((x0, y0), texto, font=ft, fill=255, anchor="ls")
    else:
        for i, c in enumerate(texto):
            d.text((x, y0), c, font=ft, fill=255, anchor="ls"); prox = texto[i:i + 2]; x += (ft.getlength(prox) - ft.getlength(prox[1:])) + ls
    m = np.asarray(im) > 110; b = caixa_de(m); H = ft.getbbox("H", anchor="ls")
    return (m, b[0] - x0, b[1] - y0, b[2] - b[0], b[3] - b[1], -H[1]) if b else None


def reto(m, g):
    """desfaz a inclinação de g graus em torno do meio da altura"""
    h, w = m.shape; k = np.tan(np.radians(g)); return cv2.warpAffine((m * 255).astype(np.uint8), np.float32([[1, k, -k * h / 2 + h * abs(k)], [0, 1, 0]]), (int(w + 2 * h * abs(k)), h)) > 110


def inclinacao(m):
    """ângulo em que as hastes ficam de pé: o que mais concentra tinta em colunas"""
    b = caixa_de(m); p = m[b[1]:b[3], b[0]:b[2]]; e = max(1, p.shape[0] / 120); p = cv2.resize(p.astype(np.uint8), None, fx=1 / e, fy=1 / e, interpolation=cv2.INTER_AREA) > 0
    v = {g: float((np.diff(reto(p, g).sum(0).astype(float)) ** 2).sum()) for g in range(-6, 23)}; g = max(v, key=v.get); return g if abs(g) >= 4 and v[g] > 1.25 * v[0] else 0


def nota_letra(t):
    f, texto, alvo, prop, inc = t
    try:
        arq = ttf(f["arq"]); r = desenha(arq, texto)
        if not r: return None
        n = max(1, len(texto) - 1); p0 = r[3] / r[4]; tr = 0
        if len(texto) > 1: # espaçamento que iguala a proporção da palavra; o que passar do razoável vira esticado
            tr = max(-70, min(900, (prop - p0) * r[4] / n / 160 * 1000))
            if abs(tr) < 6: tr = 0
            if tr: r = desenha(arq, texto, tr=tr)
        p1 = r[3] / r[4]; est = p1 / prop; g = tira_de(r[0], 72, alvo.shape[1]); a, b = cv2.GaussianBlur(alvo, (0, 0), 1.6), cv2.GaussianBlur(g, (0, 0), 1.6)
        c = float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-6)); peso = abs(float(alvo.mean() - g.mean()))
        return {**f, "ttf": arq, "inc": inc, "nota": c - .55 * abs(np.log(est)) - .5 * peso - (abs(tr) / 1500 if abs(tr) < 90 else .06 + tr / 12000), "tr": round(tr), "est": est}
    except Exception: return None


def letra(a):
    im = abre(a.ref); W, H = im.size; x, y, w, h = [float(v) for v in a.caixa.split(",")]; X0, Y0 = x / 100 * W, y / 100 * H; p = im.crop((round(X0), round(Y0), round(X0 + w / 100 * W), round(Y0 + h / 100 * H)))
    X0, Y0 = round(X0), round(Y0); k = max(1, 420 / max(p.size)); p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS); cw, ch = p.size
    if a.rot: p = p.rotate(a.rot, Image.BICUBIC, fillcolor=tuple(int(v) for v in np.median(np.asarray(p)[[0, -1]].reshape(-1, 3), axis=0)))
    v = np.asarray(p); L = lab(v)
    if a.cor: alvo_cor = lab(np.uint8([[[int(a.cor[i:i + 2], 16) for i in (1, 3, 5)]]]))[0, 0]; dist = np.linalg.norm(L - alvo_cor, axis=2); m = dist < 26
    else: # duas massas de cor: a letra é a que menos encosta na borda do recorte
        cv2.setRNGSeed(1); _, r, _ = cv2.kmeans(L.reshape(-1, 3), 2, None, (3, 40, .2), 4, cv2.KMEANS_PP_CENTERS); r = r.reshape(L.shape[:2]); borda = np.concatenate([r[0], r[-1], r[:, 0], r[:, -1]]); m = r == (0 if (borda == 1).mean() > .5 else 1)
    q, lb, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); mn = max(12, st[1:, 4].max() * .012) if q > 1 else 0
    for i in range(1, q):
        if st[i, 4] < mn: m[lb == i] = False
    b = caixa_de(m)
    if not b: sys.exit("Não achei letra nessa caixa. Ajuste --caixa ou diga --cor.")
    texto = a.texto; alvo = tira_de(m); prop = (b[2] - b[0]) / (b[3] - b[1]); so = set(a.so.split(",")) if a.so else None; L0 = [f for f in acervo() if not so or f["id"] in so]
    T0 = [(f, texto, alvo, prop, 0) for f in L0]; g = 0 if a.reta else inclinacao(m)
    if g: m2 = reto(m, g); b2 = caixa_de(m2); T0 += [(f, texto, tira_de(m2), (b2[2] - b2[0]) / (b2[3] - b2[1]), g) for f in L0 if not f["italico"]]
    with cf.ProcessPoolExecutor() as e: R = [r for r in e.map(nota_letra, T0, chunksize=12) if r]
    R.sort(key=lambda r: -r["nota"]); top, vis = [], set()
    for r in R:
        if r["id"] not in vis: vis.add(r["id"]); top.append(r)
        if len(top) == a.n: break
    corl = hexa(np.median(v[cv2.erode(m.astype(np.uint8), np.ones((3, 3))) > 0] if m.sum() > 400 else v[m], axis=0)); D = (a.w or 1080, a.h or 1350); ex, ey = D[0] / W / k, D[1] / H / k; esc = ex # letra não estica: escala pela largura
    f0 = rotulo(17); lin = [("referência", tira_de(m, 90))]; saida = []
    for r in top:
        ms = desenha(r["ttf"], texto, tr=r["tr"]); esticar = round(1 / 1 * r["est"], 3); esticar = 1 if abs(esticar - 1) < .025 else esticar; alt = (b[3] - b[1]) * esc; tam = 160 * alt / ms[4] / esticar; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if a.rot: t = np.radians(a.rot); dx, dy = cx - cw / 2, cy - ch / 2; cx, cy = cw / 2 + dx * np.cos(t) - dy * np.sin(t), ch / 2 + dx * np.sin(t) + dy * np.cos(t)
        gx, gy = X0 * D[0] / W + cx * ex, Y0 * D[1] / H + cy * ey; s = tam / 160; nome = json.loads(json.dumps(r["id"]))
        cam = {"nome": texto.title(), "tipo": "texto", "texto": texto, "x": round(gx - (ms[3] / 2 + ms[1]) * s), "y": round(gy - alt / 2 - (ms[2] + ms[5]) * s * esticar), "tam": round(tam), "fonte": familia(r), "peso": r["peso"], "tracking": r["tr"], "cor": corl, **({"italico": True} if r["italico"] else {}), **({"esticar": esticar} if esticar != 1 else {}), **({"rot": a.rot} if a.rot else {}), **({"inclinar": r["inc"]} if r["inc"] else {})}
        saida.append({"id": r["id"], "classe": r["classe"], "nota": round(r["nota"] * 100), "usar": None if r.get("da_identidade") else f"node cli.mjs ref usar {r['id']} {r['peso']}{' italico' if r['italico'] else ''} <projeto.json>", "camada": cam}); lin.append((f"{r['id']} {r['peso']}{' itálico' if r['italico'] else ''}{' inclinada ' + str(r['inc']) + '°' if r['inc'] else ''} · {round(r['nota'] * 100)}", tira_de(reto(ms[0], -r["inc"]) if r["inc"] else ms[0], 90)))
    folha = Image.new("RGB", (min(1500, 40 + max(t.shape[1] for _, t in lin)), 122 * len(lin)), "white"); d = ImageDraw.Draw(folha)
    for i, (n, t) in enumerate(lin): d.text((12, i * 122 + 5), n, font=f0, fill="#C2185B" if not i else "#444"); folha.paste(Image.fromarray(255 - (t * 255).astype(np.uint8)), (12, i * 122 + 27))
    folha.save(a.saida or "letra.jpg", quality=90)
    print(json.dumps(saida, ensure_ascii=False, indent=1)); print("Confira o desenho das letras em", a.saida or "letra.jpg", "(a primeira linha é a referência). A nota ordena; o olho escolhe.")
    if top[0]["nota"] < .8: print("Nenhuma ficou próxima: pode ser letra desenhada, com efeito, ou a caixa pegou outra coisa. Aperte a caixa, use --cor ou --rot.")


PESOS = {100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}


def familia(f):
    """nome da família; no acervo vem do CSS, porque o arquivo costuma trazer o nome do corte padrão da fonte variável"""
    css = os.path.join(os.path.dirname(os.path.dirname(f["arq"])), "index.css")
    if not f.get("da_identidade") and os.path.exists(css): return re.search(r"font-family: '([^']+)'", open(css).read())[1]
    from fontTools.ttLib import TTFont
    n = TTFont(ttf(f["arq"]), lazy=True)["name"]; return n.getDebugName(16) or n.getDebugName(1)


def usar(a):
    """copia a fonte para o projeto e registra em doc.fontes"""
    f = next((x for x in acervo() if x["id"] == a.id and x["peso"] == a.peso and x["italico"] == a.italico and not x.get("da_identidade")), None)
    if not f:
        import difflib
        A = [x for x in acervo() if not x.get("da_identidade")]; ps = sorted({f"{x['peso']}{' italico' if x['italico'] else ''}" for x in A if x["id"] == a.id}); sys.exit(f"{a.id} não tem {a.peso}{' italico' if a.italico else ''}. Tem: {', '.join(ps)}" if ps else f"{a.id} não está no acervo. Parecidas no nome: {', '.join(difflib.get_close_matches(a.id, {x['id'] for x in A}, 5, .4)) or 'nenhuma'}")
    d = os.path.join(os.path.dirname(os.path.abspath(a.projeto)), "assets"); os.makedirs(d, exist_ok=True); g = ttf(f["arq"]); fam = familia(f); nome = os.path.basename(g); open(os.path.join(d, nome), "wb").write(open(g, "rb").read())
    j = json.load(open(a.projeto)); e = {"familia": fam, "peso": f["peso"], "ps": fam.replace(" ", "") + "-" + (PESOS.get(f["peso"], str(f["peso"])) + ("Italic" if f["italico"] else "")).replace("RegularItalic", "Italic"), "src": "assets/" + nome, **({"italico": True} if f["italico"] else {})}
    j["fontes"] = [x for x in j.get("fontes", []) if (x["familia"], x["peso"], bool(x.get("italico"))) != (e["familia"], e["peso"], f["italico"])] + [e]; json.dump(j, open(a.projeto, "w"), indent=1, ensure_ascii=False); print(json.dumps(e, ensure_ascii=False))


# ---------- comparar ----------
def comparar(a):
    R, A = abre(a.ref), abre(a.arte); R0, A0 = R, A; N = (240, 300)
    if a.topo: A = A.resize((R.width, round(A.height * R.width / A.width)), Image.LANCZOS); h = min(R.height, A.height); R, A = R.crop((0, 0, R.width, h)), A.crop((0, 0, A.width, h))
    if a.luz: R, A = R.convert("L").convert("RGB"), A.convert("L").convert("RGB")
    r, s = [np.asarray(i.resize(N, Image.LANCZOS)) for i in (R, A)]
    g = lambda x, k: cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), k); corr = lambda p, q: float(((p - p.mean()) * (q - q.mean())).mean() / (p.std() * q.std() + 1e-9))
    det = lambda x: cv2.GaussianBlur((cv2.Canny(x, 60, 160) > 0).astype(np.float32), (0, 0), 9); dr, ds = det(r), det(s)
    massas = max(0, corr(g(r, 12), g(s, 12))); lugar = max(0, corr(dr, ds)); tr, ts = tons(np.asarray(R.resize((540, 675)))), tons(np.asarray(A.resize((540, 675))))
    luz = max(0, 1 - np.mean([abs(tr[k] - ts[k]) for k in ("preto", "escuros", "medio", "claros", "branco")]) / 70)
    sig = lambda x: np.float32([[c["area"] / 100, *lab(np.uint8([[[int(c["cor"][i:i + 2], 16) for i in (1, 3, 5)]]]))[0, 0]] for c in paleta(x, 10)]); emd = cv2.EMD(sig(r), sig(s), cv2.DIST_L2)[0]; cores = max(0, 1 - emd / 45); dens = min(tr["detalhe"], ts["detalhe"]) / max(tr["detalhe"], ts["detalhe"], .1)
    notas = {"massas de claro e escuro": massas, "lugar dos elementos": lugar, "luz e contraste": luz, "cores": cores, "quantidade de detalhe": dens}
    C, Lh = 5, 6; dif = []; lr, ls = g(r, 3), g(s, 3); br, bs = [cv2.GaussianBlur(lab(x), (0, 0), 3) for x in (r, s)]
    for j in range(Lh):
        for i in range(C):
            c = np.s_[j * 50:(j + 1) * 50, i * 48:(i + 1) * 48]; dl = float((ls[c] - lr[c]).mean()); dc = float(np.linalg.norm((bs[c] - br[c])[..., 1:].reshape(-1, 2).mean(0))); dd = float((ds[c] - dr[c]).mean() * 100); dif.append((abs(dl) / 40 + dc / 25 + abs(dd) / 10, j, i, dl, dc, dd))
    dif.sort(reverse=True); pior = dif[:5]; alt = 900; f = rotulo(22)
    ims = [grade(i, 800).resize((round(alt * i.width / i.height), alt), Image.LANCZOS) for i in (R0, A0)]; mapa = np.clip(np.linalg.norm(bs - br, axis=2) * 3.2, 0, 255).astype(np.uint8); mp = Image.fromarray(cv2.applyColorMap(mapa, cv2.COLORMAP_INFERNO)[..., ::-1]).resize((round(alt * R.width / R.height), alt) if a.topo else ims[1].size); d = ImageDraw.Draw(mp)
    for n, (_, j, i, *_x) in enumerate(pior, 1): b = [i * mp.width / C, j * mp.height / Lh, (i + 1) * mp.width / C - 1, (j + 1) * mp.height / Lh - 1]; d.rectangle(b, outline="#00FFFF", width=3); d.text((b[0] + 9, b[1] + 6), str(n), fill="#00FFFF", font=f)
    peq = [i.resize((round(300 * i.width / i.height), 300), Image.LANCZOS) for i in (R0, A0)]; peq += [p.convert("L").convert("RGB") for p in peq]
    T = ims + [mp]; larg = max(sum(t.width for t in T) + 40, sum(p.width for p in peq) + 60); fo = Image.new("RGB", (larg, 40 + alt + 20 + 300 + 10), "#1b1b1d"); d = ImageDraw.Draw(fo); X = 10
    for t, n in zip(T, ("REFERÊNCIA", "NOSSA ARTE", "ONDE DIFERE (claro = mais)")): d.text((X, 8), n, fill="white", font=f); fo.paste(t, (X, 40)); X += t.width + 10
    X = 10
    for p in peq: fo.paste(p, (X, 60 + alt)); X += p.width + 10
    fo.save(a.saida, quality=88); print("Proximidade da referência (0 a 100, medida de imagem):")
    if a.luz: notas.pop("cores")
    for k, v in notas.items(): print(f"  {k}: {round(v * 100)}")
    print("Maiores diferenças (número no mapa; posição em %):")
    for n, (_, j, i, dl, dc, dd) in enumerate(pior, 1): print(f"  {n}. x {i * 20}–{i * 20 + 20}, y {round(j * 100 / 6)}–{round((j + 1) * 100 / 6)}: " + (", ".join(t for t in (abs(dl) > 14 and (f"nossa {'mais clara' if dl > 0 else 'mais escura'} ({dl:+.0f})"), dc > 9 and f"cor diferente ({dc:.0f})", abs(dd) > 2.5 and ("mais detalhe que a referência" if dd > 0 else "falta detalhe")) if t) or "pequena"))
    if abs(R.width / R.height - A.width / A.height) > .06: print("Proporções diferentes: o mapa estica a referência até o nosso formato. Se a composição foi alinhada pelo alto, use --topo.")
    print("Foto, texto e cor de marca nossos mudam os números. Decida olhando", a.saida); json.dump({k: round(v * 100) for k, v in notas.items()}, open(os.path.splitext(a.saida)[0] + ".json", "w"), ensure_ascii=False)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True); T = lambda q: (q.add_argument("--w", type=int), q.add_argument("--h", type=int))
q = s.add_parser("medir"); q.add_argument("ref"); q.add_argument("pasta"); T(q)
q = s.add_parser("cor"); q.add_argument("ref"); q.add_argument("pontos", nargs="+")
q = s.add_parser("letra"); q.add_argument("ref"); q.add_argument("texto"); q.add_argument("--caixa", required=True); q.add_argument("--rot", type=float, default=0); q.add_argument("--cor"); q.add_argument("--saida"); q.add_argument("--so"); q.add_argument("--reta", action="store_true", help="não testar inclinação"); q.add_argument("--n", type=int, default=6); T(q)
q = s.add_parser("usar"); q.add_argument("id"); q.add_argument("peso", type=int); q.add_argument("italico", nargs="?", choices=["italico"]); q.add_argument("projeto")
q = s.add_parser("comparar"); q.add_argument("ref"); q.add_argument("arte"); q.add_argument("saida"); q.add_argument("--topo", action="store_true"); q.add_argument("--luz", action="store_true")
if __name__ == "__main__":
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    a = p.parse_args()
    if a.cmd == "usar": a.italico = bool(a.italico)
    {"medir": medir, "cor": cor, "letra": letra, "usar": usar, "comparar": comparar}[a.cmd](a)
