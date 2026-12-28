#!/usr/bin/env python3
"""Tratamento da foto igual ao da referência: luz, contraste, cor, pele e textura. Mede, monta um ponto de partida em camadas e confere.
  luz <ref> <fotos.json> <n>                      lê o tratamento da foto n da referência: luz-n.jpg e o resumo
  tratar <projeto.json> <fotos.json> <n>          cria as camadas de tratamento na nossa foto (rode depois de `ref encaixar`)
  conferir-luz <projeto.json> <fotos.json> <arte.png>    põe as pessoas lado a lado em luz-comparada.jpg e diz o que falta
  ambiente <projeto.json> <pessoas.json|fotos.json> <arte.png>   compara as pessoas da arte entre si (preto, sombra, luz) em ambiente.jpg
pessoas.json: {"pessoas": [{"camada": "nome da camada", "foto_cabeca": [x,y,w,h]}]}, cabeça em % da nossa foto, do alto do cabelo ao queixo.
Letra ou logo por cima da pessoa na referência: marque em "tapa": [[x,y,w,h]] (%) na foto do fotos.json, para não entrar na medida.
Só muda luz, cor e textura. Feição, corpo, tom natural da pele, marcas, uniforme e escudo ficam como são."""
import argparse, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from referencia import abre, rotulo, hexa, lab
from encaixe import ler, grava, camadas, acha, arquivo, mapa, naArte
from recortar import ia

Y = lambda a: a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114
ALT = 256


def pessoa_ref(ref, pasta, q):
    """imagem da referência e máscara da pessoa marcada"""
    a = np.asarray(abre(ref)); H, W = a.shape[:2]; f = os.path.join(pasta, f'mascara-{q["n"]}.png'); x, y, w, h = [v / 100 for v in q["caixa"]]; cx = [int(x * W), int(y * H), int(w * W), int(h * H)]; sel = json.dumps([q["caixa"], W, H])
    if os.path.exists(f) and Image.open(f).info.get("caixa") == sel: return a, np.asarray(Image.open(f).convert("L"))
    m = ia(a, cx)
    from PIL.PngImagePlugin import PngInfo
    i = PngInfo(); i.add_text("caixa", sel); Image.fromarray(m).save(f, pnginfo=i); return a, m


def recorte(a, m, cab, alt, folga=.45):
    """cabeça e ombros na mesma escala: a cabeça fica com `alt` pixels de altura. Devolve cor, máscara e a caixa da cabeça"""
    x, y, w, h = cab; k = alt / h; px, py = w * folga + h * .35, h * folga; X0, Y0, X1, Y1 = x - px, y - h * .15, x + w + px, y + h + py; M = np.float32([[k, 0, -X0 * k], [0, k, -Y0 * k]]); T = (max(8, round((X1 - X0) * k)), max(8, round((Y1 - Y0) * k)))
    v = lambda i, c: cv2.warpAffine(i if k > .5 else cv2.GaussianBlur(i, (0, 0), .42 / k), M, T, flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderValue=c)
    return v(a, (0, 0, 0)), v(m, 0), [(x - X0) * k, (y - Y0) * k, w * k, h * k]


def medir(a, m, cab, comum):
    """a: RGB; m: máscara; cab: caixa da cabeça em px; comum: altura da cabeça em px que as duas imagens têm de verdade"""
    c, mk, (x, y, w, h) = recorte(a, m, cab, comum); c = np.clip(c, 0, 255).astype(np.float32); gy, gx = np.mgrid[:c.shape[0], :c.shape[1]].astype(np.float32); on = mk > 200
    dentro = on & (gx >= x) & (gx <= x + w) & (gy >= y) & (gy <= y + h); u, v = (gx - x - w / 2) / w, (gy - y - h / 2) / h
    rosto = on & (((u / .40) ** 2 + ((v - .10) / .36) ** 2) < 1); l = Y(c)
    if rosto.sum() < 40: rosto = dentro if dentro.sum() >= 40 else on
    if rosto.sum() < 20: return None
    if dentro.sum() < 40: dentro = rosto
    L = lab(c.astype(np.uint8)); cr = np.hypot(L[..., 1], L[..., 2]); p = np.percentile(l[dentro], [3, 20, 50, 80, 97]); pele = rosto & (l > np.percentile(l[rosto], 30)); med = float(np.median(l[pele]))
    # direção da luz: plano ajustado à luz larga do rosto, sem cabelo nem olhos
    g = cv2.GaussianBlur(np.where(on, l, 0), (0, 0), comum * .07) / np.maximum(cv2.GaussianBlur(on.astype(np.float32), (0, 0), comum * .07), .05); A = np.c_[u[rosto], v[rosto], np.ones(rosto.sum())]; gxl, gyl, _ = np.linalg.lstsq(A, g[rosto] / max(20, med), rcond=None)[0]
    banda = lambda s, t: float(np.median((np.abs(cv2.GaussianBlur(l, (0, 0), s) - cv2.GaussianBlur(l, (0, 0), t)) / (cv2.GaussianBlur(l, (0, 0), comum * .05) + 14))[pele]) * 1.48);  # relativa à luz do lugar: barba, olho e contorno aceso não contam como poro
    tinta = lambda z: (lambda q: (q - Y(q)).tolist())(c[z].mean(0))
    esc, cla = dentro & (l <= np.percentile(l[dentro], 18)), rosto & (l >= np.percentile(l[rosto], 90))
    # contraluz: a faixa junto ao contorno contra o que vem logo para dentro, de cada lado
    d = cv2.distanceTransform((mk > 128).astype(np.uint8), cv2.DIST_L2, 5); f1, f2 = on & (d > comum * .012) & (d < comum * .05), on & (d > comum * .09) & (d < comum * .16); cc = {}; livre = (gy > y - 2) & (gy < y + h * 1.35) & (gx > 3) & (gx < c.shape[1] - 4); ld = {}
    for n, z in (("esquerda", u < -.18), ("direita", u > .18)): i, j = f1 & z & livre, f2 & z & livre; ld[n] = float(np.median(l[i]) - np.median(l[j])) if min(i.sum(), j.sum()) > 25 else 0.; q = on & z & livre & (d < comum * .3) & (l > 70) & (l < 215); cc[n] = hexa(c[q][cr[q] >= np.percentile(cr[q], 60)].mean(0)) if q.sum() > 25 else "#FFFFFF"  # a cor da luz aparece na passagem, não no estouro
    return {"tons": [round(float(z), 1) for z in p], "pele": round(med, 1), "contraste_pele": round(float(np.subtract(*np.percentile(l[pele], [95, 8])) / max(25, med)), 3), "luz_x": round(float(gxl), 3), "luz_y": round(float(-gyl), 3), "croma": round(float(np.median(cr[pele])), 1), "croma_max": round(float(np.percentile(cr[on], 92)), 1),
            "tinta_sombra": [round(z, 1) for z in tinta(esc)], "tinta_luz": [round(z, 1) for z in tinta(cla)], "relevo": round(banda(max(.8, comum * .018), comum * .075), 4), "poro": round(banda(.5, max(1.1, comum * .014)), 4), "brilho": round(float((l[pele] > med + (255 - med) * .45).mean() * 100), 1), "contorno": {k: round(z, 1) for k, z in ld.items()}, "cor_contorno": cc}


def contraluz(t):
    """luz por trás: borda acesa e rosto quase todo na sombra"""
    b = max(t["contorno"], key=t["contorno"].get); return b if t["contorno"][b] > 22 and t["tons"][2] < 75 else None


def viva(h):
    """a mesma cor em brilho cheio"""
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float); return hexa(np.clip(c * 255 / max(1, c.max()), 0, 255))


def queda(a, m, cab):
    """quanto a pessoa escurece do peito para baixo: 1 = nada"""
    x, y, w, h = cab; l = Y(a.astype(np.float32)); H = len(l); ys = np.where((m > 200).any(1))[0]
    if not len(ys): return 1., "#000000"
    fim = min(H - 1, ys[-1]); b = lambda p, q: (lambda f, s: (float(f[s].mean()), s.sum()) if s.sum() > 40 else (None, 0))(l[int(max(0, p)):int(max(1, q))], m[int(max(0, p)):int(max(1, q))] > 200); c, _ = b(y + h * 1.15, y + h * 1.7); z, _ = b(fim - max(4, h * .3), fim + 1); t = a[max(0, int(fim - h * .2)):fim + 1][m[max(0, int(fim - h * .2)):fim + 1] > 200]
    return (round(z / max(8, c), 2) if c and z and fim > y + h * 1.9 else 1.), hexa(np.percentile(t, 20, axis=0)) if len(t) else "#000000"


def cor_unica(a, m):
    """a pessoa inteira em preto e branco ou numa tinta só?"""
    p = a[m > 200]; p = p[:: max(1, len(p) // 20000)]; L = lab(p[None].astype(np.uint8))[0]; cr = np.hypot(L[:, 1], L[:, 2])
    if np.percentile(cr, 93) < 7: return {"tipo": "preto e branco"}
    s = cr > 6; v = L[s, 1:] / cr[s, None]
    if s.mean() > .55 and np.hypot(*(v * cr[s, None]).sum(0)) / cr[s].sum() > .985 and np.median(np.abs(np.degrees(np.arctan2(v[:, 1], v[:, 0])) - np.degrees(np.arctan2(*v.mean(0)[::-1])))) < 5:
        l = Y(p.astype(np.float32)); o = []
        for k in (3, 25, 50, 75, 97): t = np.percentile(l, k); z = np.abs(l - t) < 9; o.append([round(float(t) / 255, 3), hexa(np.median(p[z], 0))])
        return {"tipo": "uma tinta", "cores": [x for i, x in enumerate(o) if not i or x[0] - o[i - 1][0] > .02]}
    return None


def grao(a):
    y = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32); r = y - cv2.medianBlur(a, 3) @ np.float32([.299, .587, .114]); t = 24; b = [(np.abs(cv2.GaussianBlur(y[i:i + t, j:j + t], (0, 0), 3) - y[i:i + t, j:j + t].mean()).mean(), r[i:i + t, j:j + t].std()) for i in range(0, len(y) - t, t) for j in range(0, y.shape[1] - t, t)]; b.sort(); return round(float(np.median([z for _, z in b[:max(4, len(b) // 5)]])), 2) if b else 0.


def lado(x, y):
    f = np.hypot(x, y)
    if f < .12: return "de frente, sem lado definido"
    s = [t for t, on in (("de cima", y > .1), ("de baixo", y < -.1), ("da direita", x > .1), ("da esquerda", x < -.1)) if on] or ["de frente"]; return " e ".join(s) + (", dura" if f > .55 else ", marcada" if f > .28 else ", suave")


def diz(t, un, qd):
    r = [f'luz {lado(t["luz_x"], t["luz_y"])}', f'contraste na pele {"alto" if t["contraste_pele"] > .85 else "médio" if t["contraste_pele"] > .5 else "baixo"}', f'pele {"com relevo e poro marcados" if t["relevo"] > .11 else "lisa" if t["relevo"] < .05 else "natural"}', f'{"brilho forte" if t["brilho"] > 9 else "pouco brilho" if t["brilho"] < 2 else "brilho moderado"}', un["tipo"] if un else "cor " + ("contida" if t["croma"] < 15 else "forte" if t["croma"] > 32 else "natural")]
    c = max(t["contorno"], key=t["contorno"].get)
    if t["contorno"][c] > 18: r.append(f"contraluz na borda {c}, cor {t['cor_contorno'][c]}" + (", rosto na sombra" if contraluz(t) else ""))
    if qd < .7: r.append("o corpo escurece para baixo")
    return "; ".join(r)


def folha(L, saida):
    """cada linha: cabeça e ombros ampliados e o mapa de luz em cinco degraus, na mesma escala"""
    f = rotulo(20); alt = 330; I = []
    for n, a, m, cab in L:
        c, mk, _ = recorte(a, m, cab, alt); c = np.clip(c, 0, 255).astype(np.uint8); l = cv2.GaussianBlur(Y(c.astype(np.float32)), (0, 0), alt * .03); z = np.digitize(l, [38, 80, 128, 185]); cor = np.uint8([[18, 18, 40], [48, 52, 120], [150, 70, 120], [240, 140, 60], [255, 240, 170]])[z]; cor[mk < 128] = 30; cor[(mk >= 128) & (mk <= 200)] = 70; I.append((n, c, cor))
    W = sum(max(c.shape[1], 1) * 2 + 24 for _, c, _ in I); H = max(c.shape[0] for _, c, _ in I); o = Image.new("RGB", (W, H + 40), "#1b1b1d"); d = ImageDraw.Draw(o); X = 8
    for n, c, z in I: d.text((X, 9), n, fill="white", font=f); o.paste(Image.fromarray(c), (X, 38)); X += c.shape[1] + 6; d.text((X, 9), "mapa de luz", fill="#ccc", font=f); o.paste(Image.fromarray(z), (X, 38)); X += c.shape[1] + 18
    return o if saida is None else o.save(saida, quality=90)


def px(c, W, H): return [c[0] / 100 * W, c[1] / 100 * H, c[2] / 100 * W, c[3] / 100 * H]
def achaRef(f):
    d = os.path.dirname(os.path.abspath(f)); r = [x for x in sorted(os.listdir(d)) if x.startswith("ref.")]; return (os.path.join(d, r[0]) if r else sys.exit("Não achei ref.* ao lado do fotos.json")), d
def le_ref(ref, d, q):
    a, m = pessoa_ref(ref, d, q); m = m.copy(); H, W = m.shape
    for x, y, w, h in q.get("tapa") or []: z = m[int(y / 100 * H):int((y + h) / 100 * H), int(x / 100 * W):int((x + w) / 100 * W)]; z[z > 150] = 150  # letra por cima: continua pessoa, mas não entra na medida
    m[(m > 128) & (m <= 200) & (m != 150)] = 201; cab = px(q.get("cabeca") or q["caixa"], a.shape[1], a.shape[0]); return a, m, cab


def luz(a):
    m = mapa(a.mapa); q = next((x for x in m["fotos"] if x["n"] == a.n), None) or sys.exit(f"Não há foto {a.n}"); d = os.path.dirname(os.path.abspath(a.mapa)); im, mk, cab = le_ref(a.ref, d, q); t = medir(im, mk, cab, min(ALT, max(24, cab[3]))) or sys.exit("Não achei a pessoa nessa marca: confira a caixa e a cabeça"); un, (qd, base) = cor_unica(im, mk), queda(im, mk, cab)
    q["luz"] = diz(t, un, qd); grava(a.mapa, m); s = os.path.join(d, f"luz-{a.n}.jpg"); folha([("referência", im, mk, cab)], s); json.dump({**t, "cor_unica": un, "queda": qd, "cor_da_base": base, "grao": grao(im)}, open(os.path.join(d, f"luz-{a.n}.json"), "w"), ensure_ascii=False, indent=1)
    print(f"foto {a.n}: {q['luz']}.\n  sombra puxa para {hexa(np.clip(np.array(t['tinta_sombra']) * 2 + 60, 0, 255))}, luz para {hexa(np.clip(np.array(t['tinta_luz']) * 1.2 + 200, 0, 255))}, grão {grao(im)}\nAbra {s}." + ("\n  referência pequena: textura da pele só dá para ler no olho." if cab[3] < 110 else ""))


def curva(x, pts):
    p = sorted(pts); return np.interp(x, [i for i, _ in p], [j for _, j in p])


def desenha_contraluz(im, ch, lado, cor, saida):
    """luz de trás seguindo a silhueta: núcleo quase branco, passagem na cor medida, fios do cabelo acesos e um halo por fora. Só soma luz, a foto não muda"""
    A = im[..., 3].astype(np.float32) / 255; l = Y(im[..., :3].astype(np.float32)); H, W = A.shape; p = int(ch * .12); A = np.pad(A, p); l = np.pad(l, p, mode="edge"); on = (A > .5).astype(np.uint8)
    # a foto cortada na beira não é contorno da pessoa: prolonga antes de medir
    on[:, :p] = on[:, p:p + 1]; on[:, -p:] = on[:, -p - 1:-p]; on[-p:] = on[-p - 1:-p]
    d, f = cv2.distanceTransform(on, cv2.DIST_L2, 5), cv2.distanceTransform(1 - on, cv2.DIST_L2, 5); b = cv2.GaussianBlur(on.astype(np.float32), (0, 0), ch * .022); gx, gy = cv2.Sobel(b, cv2.CV_32F, 1, 0), cv2.Sobel(b, cv2.CV_32F, 0, 1); n = np.hypot(gx, gy) + 1e-6; s = 1 if lado == "direita" else -1
    vira = np.clip((-gx / n * s * .9 + gy / n * .42 + .1) / 1.02, 0, 1) ** 1.15; vira = cv2.GaussianBlur(vira, (0, 0), ch * .006); alta = l - cv2.GaussianBlur(l, (0, 0), ch * .012); fio = np.clip(alta / 22, 0, 1.6); escuro = np.clip((95 - cv2.GaussianBlur(l, (0, 0), ch * .02)) / 60, 0, 1); e = lambda v, q: np.exp(-v / (ch * q))
    dentro = vira * (e(d, .0075) * 1.05 + e(d, .024) * .42 + e(d, .075) * escuro * (.10 + fio * .95) + e(d, .05) * (1 - escuro) * .22); fora = vira * (e(f, .006) * .5 + e(f, .035) * .34); hh, ww = on.shape; yy, xx = np.mgrid[:hh, :ww]; fora = fora * np.clip((np.minimum.reduce([yy - p, xx - p, ww - p - xx]) + 1) / (ch * .05), 0, 1); q = np.where(on > 0, dentro, fora); q = np.clip(cv2.GaussianBlur(q, (0, 0), max(.6, ch * .0012)), 0, 1)
    c = np.array([int(viva(cor)[i:i + 2], 16) for i in (1, 3, 5)], np.float32); t = np.clip((q - .45) / .5, 0, 1)[..., None]; rgb = c * (1 - t) + np.float32([255, 240, 214]) * t; o = np.dstack([rgb, q * 255]).astype(np.uint8)[p:p + H, p:p + W]; Image.fromarray(o).save(saida)


def rampa(a, m):
    """a cor da pele da referência em cada degrau de luz, da sombra ao brilho"""
    p = a[m > 200].astype(np.float32); l = Y(p); L = lab(p[None].astype(np.uint8))[0]; cr = np.hypot(L[:, 1], L[:, 2]); o = []
    for c, q in ((12, 9), (32, 11), (60, 16), (95, 20), (140, 24), (190, 26), (240, 15)):
        s = np.abs(l - c) < q
        if s.sum() > 60: s &= cr >= np.percentile(cr[s], 35); o.append([round(c / 255, 3), hexa(np.median(p[s], 0))])
    return o if len(o) > 3 else None


def tratar(a):
    P = ler(a.projeto); mp = mapa(a.mapa); q = next((x for x in mp["fotos"] if x["n"] == a.n), None) or sys.exit(f"Não há foto {a.n}"); q.get("camada") or sys.exit("Rode `ref encaixar` antes"); ref, d = achaRef(a.mapa); ri, rm, rc = le_ref(ref, d, q); L = acha(P, q["camada"])
    im = np.asarray(Image.open(arquivo(a.projeto, P, L)).convert("RGBA")); H, W = im.shape[:2]; oi, om = im[..., :3], im[..., 3]; oc = px(q.get("foto_cabeca") or [0, 0, 100, 100], W, H); com = max(24, min(ALT, rc[3], oc[3])); r, o = medir(ri, rm, rc, com), medir(oi, om, oc, com)
    if not r or not o: sys.exit("Não deu para medir: confira a cabeça marcada nas duas fotos")
    if L.get("flipX"): o["luz_x"] *= -1; o["contorno"] = dict(zip(("esquerda", "direita"), (o["contorno"]["direita"], o["contorno"]["esquerda"])))
    k = a.forca; pre = f'Tratamento {q["n"]} · '; novas = []; aj = lambda n, c, **x: novas.append({"nome": pre + n, "tipo": "ajuste", "recortar": True, "ajuste": c, **x}); un, (qd, base) = cor_unica(ri, rm), queda(ri, rm, rc)
    # contraste: mesma abertura de sombra e luz em volta do meio. O meio anda pouco: tom de pele é da pessoa, não da referência
    # exceção: contraluz. Aí o rosto está na sombra, é luz e não tom de pele, e o meio desce de verdade
    atras = contraluz(r); O, R = o["tons"], r["tons"]; meio = O[2] + (np.clip((R[2] - O[2]) * .8, -120, 14) if atras else np.clip((R[2] - O[2]) * .5, -34, 14)); teto = 1.5 if atras else 2.4; alvo = [meio * R[0] / max(1, R[2]), meio * R[1] / max(1, R[2]), meio, 255 - (255 - meio) * (255 - R[3]) / max(1, 255 - R[2]), 255 - (255 - meio) * (255 - R[4]) / max(1, 255 - R[2])]; pts = [[0, max(0, min(alvo[0] - O[0], 14) if alvo[0] > O[0] else 0)]]
    for i, j in zip(O, alvo):
        j = i + (j - i) * k; e, s = pts[-1]
        if i - e < 9: continue
        pts.append([i, float(np.clip(j, s + (i - e) * .3, s + (i - e) * teto))])
    if 255 - pts[-1][0] > 9: pts.append([255, float(min(255, max(pts[-1][1] + 4, 255 if R[4] > 205 else 255 - (255 - R[4]) * .35)))])
    pts = [[round(i), round(min(255, max(0, j)))] for i, j in pts]; aj("Contraste", {"tipo": "curvas", "pontos": pts}); depois = medir(np.clip(curva(oi.astype(np.float32), pts), 0, 255).astype(np.uint8), om, oc, com)
    if un and un["tipo"] == "preto e branco": aj("Preto e branco", {"tipo": "preto-branco"})
    elif un: aj("Preto e branco", {"tipo": "preto-branco"}); aj("Tinta da referência", {"tipo": "mapa-degrade", "cores": un["cores"]})
    else:
        s = np.clip((r["croma"] / max(4, depois["croma"]) - 1) * 80 * k, -40 if atras else -65, 0 if atras else 28)
        if abs(s) > 6: aj("Saturação", {"tipo": "matiz-saturacao", "saturacao": round(float(s))})
        f = lambda c, p, lim: [round(float(np.clip((i - j) * p * k, -lim, lim))) for i, j in zip(r[c], depois[c])]; sb, lz = f("tinta_sombra", 1.1, 26), f("tinta_luz", .5, 16)
        rp = rampa(ri, rm)
        if atras: aj("Cor da luz", {"tipo": "mapa-degrade", "cores": rp or [[0, "#050404"], [.3, hexa(np.array([int(viva(r["cor_contorno"][atras])[i:i + 2], 16) for i in (1, 3, 5)]) * .42)], [.68, viva(r["cor_contorno"][atras])], [1, "#FFF1DC"]]}, mescla="cor", opac=.6)
        if max(map(abs, sb + lz)) > 3: aj("Tinta das sombras e das luzes", {"tipo": "balanco-cor", "sombras": sb, "meios": [round((i + j) * .15) for i, j in zip(sb, lz)], "luzes": lz})
    # direção da luz: escurece o lado oposto e abre o lado da luz, com a passagem no meio da cabeça
    cx, cy, cw, ch = naArte(L, [v / 100 for v in (q.get("foto_cabeca") or [0, 0, 100, 100])]); dx, dy = r["luz_x"] - o["luz_x"], (r["luz_y"] - o["luz_y"]) * .6; forte = float(np.hypot(dx, dy)) * k; AW, AH = P["w"], P["h"]
    if forte > .12:
        t = np.arctan2(dy, dx); u = np.array([np.cos(t), -np.sin(t)]); comp = abs(AW * u[0]) + abs(AH * u[1]); c = .5 + float(np.dot([cx - AW / 2, cy - AH / 2], u)) / comp; z = max(cw, ch) * .62 / comp; pz = lambda v: round(float(np.clip(v, 0, 1)), 4); g = round(float(np.degrees(t)) % 360, 1); al = round(float(np.clip(forte * .8, .12, .72)), 2); cl = viva(r["cor_contorno"][atras]) if atras else "#FFFFFF"
        novas.append({"nome": pre + "Lado da sombra", "tipo": "degrade", "recortar": True, "estilo": "linear", "ang": g, "cores": [[0, "#05060A", al], [pz(c - z), "#05060A", al], [pz(c + z * (.75 if atras else .35)), "#05060A", 0]], "mescla": "multiplicar"}); novas.append({"nome": pre + "Lado da luz", "tipo": "degrade", "recortar": True, "estilo": "linear", "ang": g, "cores": [[pz(c + z * (.25 if atras else -.1)), cl, 0], [pz(c + z), cl, al], [1, cl, al]], "mescla": "superexposicao-cor" if atras else "luz-suave"})
    oq = queda(oi, om, oc)[0]
    if qd < .72 and qd < oq * .8: ini = cy + ch * .7; fim = min(AH, L["y"] + L["h"]); novas.append({"nome": pre + "Queda de luz no corpo", "tipo": "cor", "recortar": True, "cor": base, "mescla": "normal", "opac": round(min(.92, (1 - qd) * k), 2), "mascara": {"tipo": "degrade", "de": [0, round(fim)], "ate": [0, round(min(ini, fim - 40))]}})
    # pele: relevo, poro ou alisamento, depois da curva
    F = [x for x in L.get("filtros") or [] if not x.get("tratar")]; rel, po = r["relevo"] / max(.004, depois["relevo"]), r["poro"] / max(.002, depois["poro"]); e = L["w"] / W
    if atras or po < .8: F.append({"tipo": "reduzir-ruido", "raio": round(max(1.4, ch * .004), 1), "quantidade": 10 if po > .5 else 15, "tratar": True})
    if rel > 1.15: F.append({"tipo": "claridade", "raio": round(max(4, ch * .06)), "quantidade": round(float(min(30, (rel - 1) * 40 * k))), "tratar": True})
    elif rel < .92: F.append({"tipo": "claridade", "raio": round(max(3, ch * .028)), "quantidade": -round(float(min(68, 18 + (1 - rel) * 70 * k))), "tratar": True})  # passagem de luz macia, sem apagar poro nem marca
    if com >= 110 and po > 1.15: F.append({"tipo": "nitidez", "raio": round(max(.8, ch * .006), 1), "quantidade": round(float(min(40, (po - 1) * 45 * k))), "tratar": True})
    if F: L["filtros"] = F
    else: L.pop("filtros", None)
    E = L.setdefault("efeitos", {}); E.pop("sombraInterna", None) if (E.get("sombraInterna") or {}).get("tratar") else None
    b = max(r["contorno"], key=r["contorno"].get); g = r["contorno"][b] - o["contorno"][b]
    if atras:
        fn = f'contraluz-{q["n"]}.png'; desenha_contraluz(im, oc[3], ("esquerda" if atras == "direita" else "direita") if L.get("flipX") else atras, r["cor_contorno"][atras], os.path.join(os.path.dirname(os.path.abspath(a.projeto)), fn)); P["assets"][f'contraluz{q["n"]}'] = {"src": fn}
        novas.append({"nome": pre + "Contraluz", "tipo": "imagem", "asset": f'contraluz{q["n"]}', **{c: L[c] for c in ("x", "y", "w", "h", "rot", "flipX", "mascara") if c in L}, "mescla": "tela", "opac": round(float(min(1, .95 * k)), 2)})
    elif g > 16 and "sombraInterna" not in E: E["sombraInterna"] = {"cor": viva(r["cor_contorno"][b]), "ang": 25 if b == "direita" else 155, "dist": round(ch * (.012 if atras else .025)), "tam": round(ch * (.028 if atras else .05)), "opac": round(float(min(.95, (.45 if atras else .1) + g / 80 * k)), 2), "mescla": "tela", "tratar": True}
    if not E: L.pop("efeitos")
    def poe(ls):
        for i, x in enumerate(ls):
            if x is L:
                ls[:] = [y for y in ls if not str(y.get("nome", "")).startswith(pre)]; i = next(j for j, y in enumerate(ls) if y is L); ls[i + 1:i + 1] = novas; return True
            if poe(x.get("camadas") or []): return True
    usados = {x.get("id") for x, _ in camadas(P["camadas"])}
    for i, n in enumerate(novas): n["id"] = next(z for z in (f't{q["n"]}{i}{s}' for s in ("", *"abcdefgh")) if z not in usados or z.startswith(f't{q["n"]}{i}'))
    poe(P["camadas"]); q["luz"] = diz(r, un, qd); grava(a.projeto, P); grava(a.mapa, mp); print(f'foto {q["n"]}, referência: {q["luz"]}.\nCamadas criadas em cima de "{L["nome"]}":'); [print("  " + n["nome"][len(pre):], json.dumps({c: v for c, v in n.items() if c not in ("nome", "id", "tipo", "recortar")}, ensure_ascii=False)[:230]) for n in novas]; print("  filtros:", json.dumps(L.get("filtros") or [], ensure_ascii=False)); print("É o ponto de partida. Renderize, rode `ref conferir-luz` e acerte olhando.")


def visivel(P, proj, L, A):
    """onde a pessoa da camada L aparece na arte: 255 à vista, 150 coberta por letra, selo ou outra pessoa"""
    k = A.shape[1] / P["w"]
    im = Image.open(arquivo(proj, P, L)).convert("RGBA"); W, H = im.size; al = np.asarray(im)[..., 3]; cs = [naArte(L, [x, y, 0, 0])[:2] for x, y in ((0, 0), (1, 0), (0, 1))]; M = cv2.getAffineTransform(np.float32([[0, 0], [W, 0], [0, H]]), np.float32(cs) * k); m = cv2.warpAffine(al, M, (A.shape[1], A.shape[0]), flags=cv2.INTER_AREA)
    # letra, selo ou outra pessoa por cima não é pele: sai da medida
    lista = [x for x, v in camadas(P["camadas"]) if v]; fg = int(A.shape[1] * .022)
    for x in lista[next(i for i, x in enumerate(lista) if x is L) + 1:]:
        if x["tipo"] == "imagem" and not x.get("recortar") and x.get("mescla", "normal") == "normal" and x.get("asset"):
            b = np.asarray(Image.open(arquivo(proj, P, x)).convert("RGBA"))[..., 3]; Hb, Wb = b.shape; c3 = [naArte(x, [u, v, 0, 0])[:2] for u, v in ((0, 0), (1, 0), (0, 1))]; b = cv2.warpAffine(b, cv2.getAffineTransform(np.float32([[0, 0], [Wb, 0], [0, Hb]]), np.float32(c3) * k), (A.shape[1], A.shape[0]), flags=cv2.INTER_AREA); m[(b > 90) & (m > 150)] = 150
        elif x["tipo"] == "texto" or x["tipo"] == "forma" and x.get("w", 9e9) * x.get("h", 9e9) < P["w"] * P["h"] * .03:
            y0, h0 = x.get("y", 0) * k, max(x.get("h") or 0, x.get("tam") or 0) * k; larg = x.get("w") or P["w"]; x0 = x.get("x", 0) * k - (0 if x.get("w") else larg * k / 2); z = m[max(0, int(y0 - fg)):int(y0 + h0 + fg), max(0, int(x0 - fg)):int(x0 + larg * k + fg)]; z[z > 150] = 150
    return m


def conferir(a):
    P = ler(a.projeto); mp = mapa(a.mapa); ref, d = achaRef(a.mapa); A = np.asarray(abre(a.arte)); k = A.shape[1] / P["w"]; ruim, linhas = [], []
    if os.path.getmtime(a.arte) < os.path.getmtime(a.projeto): sys.exit("A arte é mais velha que o projeto: rode `node cli.mjs render` antes.")
    for q in mp["fotos"]:
        if q.get("motivo"): continue
        L = next((x for x, v in camadas(P["camadas"]) if v and x["tipo"] == "imagem" and x.get("nome") == q.get("camada")), None)
        if not L: ruim.append(f'foto {q["n"]}: sem foto nossa'); continue
        m = visivel(P, a.projeto, L, A)
        cx, cy, cw, ch = [v * k for v in naArte(L, [v / 100 for v in (q.get("foto_cabeca") or [0, 0, 100, 100])])]; oc = [cx - cw / 2, cy - ch / 2, cw, ch]; ri, rm, rc = le_ref(ref, d, q); com = max(24, min(ALT, rc[3], ch)); r, o = medir(ri, rm, rc, com), medir(A, m, oc, com)
        if not r or not o: print(f'foto {q["n"]}: cabeça fora da arte ou coberta, confira olhando'); continue
        linhas.append(folha([("referência " + str(q["n"]), ri, rm, rc), ("nossa", A, m, oc)], None)); falta, grave = [], []; un, uo = cor_unica(ri, rm), cor_unica(A, m)
        def t(cond, forte, msg): (grave if forte else falta).append(msg) if cond or forte else None
        c = o["contraste_pele"] / max(.05, r["contraste_pele"]); t(not .75 < c < 1.35, not .5 < c < 2, f'contraste na pele {"baixo" if c < 1 else "alto"} demais ({c * 100:.0f}% do da referência): mexa em "Contraste" e na claridade')
        if bool(un) != bool(uo) and uo and uo["tipo"] == "uma tinta" and contraluz(r): falta.append('a nossa ficou numa cor só: baixe a opacidade de "Cor da luz" até a pele voltar a ter variação')
        elif bool(un) != bool(uo): grave.append(f'a referência está {"em " + un["tipo"] if un else "em cor"} e a nossa não')
        elif not un: s = o["croma"] / max(4, r["croma"]); dc = abs(o["croma"] - r["croma"]); t(not .7 < s < 1.4 and dc > 5, not .4 < s < 2.4 and dc > 14, f'pele {"sem cor" if s < 1 else "colorida"} demais ({s * 100:.0f}% da saturação da referência)')
        dx, dy = r["luz_x"] - o["luz_x"], r["luz_y"] - o["luz_y"]; t(abs(dx) > .22 and not (o["luz_x"] * r["luz_x"] > 0 and abs(o["luz_x"]) > .55), abs(r["luz_x"]) > .25 and o["luz_x"] * r["luz_x"] < -.02, f'luz do lado errado ou fraca: na referência vem {lado(r["luz_x"], r["luz_y"])}; na nossa, {lado(o["luz_x"], o["luz_y"])}'); t(abs(dy) > .4 and abs(dx) <= .22, False, f'luz de cima para baixo diferente: referência {lado(r["luz_x"], r["luz_y"])}; nossa, {lado(o["luz_x"], o["luz_y"])}')
        e = o["relevo"] / max(.004, r["relevo"]); t(not .65 < e < 1.6, e < .33, f'{"pele lisa, falta relevo: suba a claridade" if e < 1 else "pele marcada demais: baixe a claridade"} ({e * 100:.0f}%)')
        if com >= 110: e = o["poro"] / max(.002, r["poro"]); t(not .55 < e < 1.9, False, f'{"falta textura fina na pele: suba a nitidez" if e < 1 else "textura fina demais: baixe a nitidez"} ({e * 100:.0f}%)')
        for z, n in (("tinta_sombra", "sombras"), ("tinta_luz", "luzes")): v = np.array(r[z]) - o[z]; t(np.abs(v).max() > 13 and not un, False, f'cor das {n} longe: some {[int(round(i)) for i in v]} em "Tinta das sombras e das luzes"')
        b = max(r["contorno"], key=r["contorno"].get); t(r["contorno"][b] > 18 and o["contorno"][b] < r["contorno"][b] * .4, False, f"falta a contraluz na borda {b}"); v = o["pele"] - r["pele"]; t(abs(v) > 45, False, f'rosto {"mais claro" if v > 0 else "mais escuro"} que o da referência ({v:+.0f}): se for luz, corrija; se for o tom natural da pessoa, deixe')
        qr, qo = queda(ri, rm, rc)[0], queda(A, m, oc)[0]; t(qr < .65 and qo > qr * 1.6, False, "na referência o corpo escurece para baixo, na nossa não"); print(f'foto {q["n"]} ({L["nome"]}): ' + ("tratamento próximo da referência." if not falta and not grave else "")); [print("  - " + x) for x in grave + falta]
        if grave and not q.get("motivo_luz"): ruim += [f'foto {q["n"]}: {x}' for x in grave]
    s = os.path.join(os.path.dirname(os.path.abspath(a.projeto)), "luz-comparada.jpg")
    if linhas: o = Image.new("RGB", (max(i.width for i in linhas), sum(i.height + 8 for i in linhas)), "#000"); y = 0; [(o.paste(i, (0, sum(j.height + 8 for j in linhas[:n])))) for n, i in enumerate(linhas)]; o.save(s, quality=90); print("Abra", s, "e compare o rosto, a pele, o lado da luz e as sombras. O olho decide; os números só apontam.")
    if ruim: print("CORRIGIR: " + "; ".join(ruim) + '. Se for de propósito, escreva "motivo_luz" na foto em fotos.json.'); sys.exit(1)


def recortes(a):
    """quantas fotos recortadas de bom tamanho há na arte (só o número, para a entrega saber se precisa conferir)"""
    P = ler(a.projeto); vistos = set()
    for L, v in camadas(P["camadas"]):
        if not v or L["tipo"] != "imagem" or L.get("recortar") or L.get("quad") or L.get("mescla", "normal") != "normal" or (P.get("assets") or {}).get(L["asset"], {}).get("marca") or L["w"] * L["h"] < P["w"] * P["h"] * .05: continue
        f = arquivo(a.projeto, P, L)
        if not f or f.lower().endswith(".svg") or not os.path.exists(f): continue
        im = Image.open(f)
        if im.mode in ("RGBA", "LA", "P"): m = np.asarray(im.convert("RGBA").resize((96, 96)))[..., 3]; (.08 < (m > 200).mean() < .92) and vistos.add(L["asset"])
    print(len(vistos))


def ambiente(a):
    """as pessoas da arte entre si: mesmo preto, mesma cor de sombra, mesma luz. Tom de pele é de cada um e não entra na conta"""
    P = ler(a.projeto); A = np.asarray(abre(a.arte)); k = A.shape[1] / P["w"]; G = ler(a.pessoas); G = G.get("pessoas", G.get("fotos", [])); T, F, ruim, obs = [], [], [], []
    if os.path.getmtime(a.arte) < os.path.getmtime(a.projeto): sys.exit("A arte é mais velha que o projeto: rode `node cli.mjs render` antes.")
    for q in G:
        cab = q.get("foto_cabeca"); nome = q.get("camada")
        if q.get("motivo") or not cab or not nome: continue
        L = next((x for x, v in camadas(P["camadas"]) if v and x["tipo"] == "imagem" and nome in (x.get("nome"), x.get("id"))), None)
        if not L: ruim.append(f'não há camada "{nome}" à vista'); continue
        m = visivel(P, a.projeto, L, A); cx, cy, cw, ch = [v * k for v in naArte(L, [v / 100 for v in cab])]; x, y = cx - cw / 2, cy - ch / 2; X0, Y0, X1, Y1 = [int(v) for v in (max(0, x), max(0, y), min(A.shape[1], x + cw), min(A.shape[0], y + ch))]
        if X1 - X0 < 12 or Y1 - Y0 < 12: obs.append(f"{nome}: cabeça fora da arte"); continue
        c = A[Y0:Y1, X0:X1]; e = min(1, 256 / ch); c = cv2.resize(c, None, fx=e, fy=e, interpolation=cv2.INTER_AREA); on = cv2.resize(m[Y0:Y1, X0:X1], (c.shape[1], c.shape[0]), interpolation=cv2.INTER_AREA) > 200; gy, gx = np.mgrid[:c.shape[0], :c.shape[1]]; on &= (((gx * 1. / e + X0 - cx) / cw / .48) ** 2 + ((gy * 1. / e + Y0 - cy) / ch / .49) ** 2) < 1
        if on.sum() < 150: obs.append(f"{nome}: rosto coberto demais para medir, confira olhando"); continue
        z = cv2.cvtColor(c.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)[on]; l = z[:, 0]; s, t = z[l <= np.percentile(l, 18)].mean(0), z[l >= np.percentile(l, 92)].mean(0)
        T.append({"nome": nome, "preto": float(np.percentile(l, 10)), "luz": float(np.percentile(l, 97)), "sombra": s[1:], "claro": t[1:], "ok": q.get("motivo_ambiente"), "alt": ch}); F.append((nome, A, m, [x, y, cw, ch]))
    for t in T: print(f'{t["nome"]}: preto {t["preto"]:.1f}, luz {t["luz"]:.0f}, cor da sombra {t["sombra"][0]:+.0f}/{t["sombra"][1]:+.0f}, cor da luz {t["claro"][0]:+.0f}/{t["claro"][1]:+.0f}')
    if len(T) > 1:
        o = sorted(T, key=lambda t: t["preto"]); d = o[-1]["preto"] - o[0]["preto"]
        lim = 7 if min(o[0]["alt"], o[-1]["alt"]) < .5 * max(o[0]["alt"], o[-1]["alt"]) and (o[-1]["alt"] < o[0]["alt"]) else 4  # quem está menor, mais longe na cena, pode ter o preto mais lavado; o contrário não
        if d > lim: (obs if o[0]["ok"] or o[-1]["ok"] else ruim).append(f'"{o[0]["nome"]}" se destaca do conjunto: o preto está mais fundo que o de "{o[-1]["nome"]}" (diferença de {d:.1f}; até {lim} passa). Leve à mais macia com uma curva presa à foto inteira: cabelo, rosto e roupa')
        for t in T:
            r = [u for u in T if u is not t]; ds = float(np.hypot(*(t["sombra"] - np.median([u["sombra"] for u in r], 0)))); dl = t["luz"] - float(np.median([u["luz"] for u in r]))
            if ds > 9: (obs if t["ok"] else ruim).append(f'a sombra de "{t["nome"]}" tem outra cor (diferença de {ds:.0f}; até 9 passa): tinja a sombra como a dos outros')
            if abs(dl) > 18: obs.append(f'"{t["nome"]}" está com a luz {"mais forte" if dl > 0 else "mais fraca"} que a dos outros ({dl:+.0f}): se não for o tom da pele ou a distância na cena, iguale')
    if F: s = os.path.join(os.path.dirname(os.path.abspath(a.projeto)), "ambiente.jpg"); I = [folha([f], None) for f in F]; o = Image.new("RGB", (max(i.width for i in I), sum(i.height + 6 for i in I))); [o.paste(i, (0, sum(j.height + 6 for j in I[:n]))) for n, i in enumerate(I)]; o.save(s, quality=88); print("Abra", s, "e a arte a 360 px de largura. Pergunta: alguém parece colado, ou de outra foto?")
    for x in obs: print("  - " + x)
    if ruim: print("CORRIGIR: " + "; ".join(ruim) + '. Se for de propósito, escreva "motivo_ambiente" na pessoa.'); sys.exit(1)
    print("Ambientação: as pessoas estão no mesmo preto e na mesma cor de sombra." if len(T) > 1 else "Uma pessoa ou nenhuma: nada a igualar entre fotos.")


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
q = s.add_parser("luz"); q.add_argument("ref"); q.add_argument("mapa"); q.add_argument("n", type=int)
q = s.add_parser("tratar"); q.add_argument("projeto"); q.add_argument("mapa"); q.add_argument("n", type=int); q.add_argument("--forca", type=float, default=1.)
q = s.add_parser("conferir-luz"); q.add_argument("projeto"); q.add_argument("mapa"); q.add_argument("arte")
q = s.add_parser("recortes"); q.add_argument("projeto")
q = s.add_parser("ambiente"); q.add_argument("projeto"); q.add_argument("pessoas"); q.add_argument("arte")
if __name__ == "__main__":
    a = p.parse_args(); {"luz": luz, "tratar": tratar, "conferir-luz": conferir, "ambiente": ambiente, "recortes": recortes}[a.cmd](a)
