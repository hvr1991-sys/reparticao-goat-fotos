#!/usr/bin/env python3
"""Fotos no lugar certo: marca as fotos da referência, encaixa a nossa no mesmo lugar e tamanho, confere e acusa foto repetida.
  fotos <ref> <fotos.json>                     desenha as marcas sobre a referência em fotos.jpg
  encaixar <projeto.json> <camada> <fotos.json> <n> --cabeca x,y,w,h     (cabeça na NOSSA foto, em % da imagem)
  conferir <projeto.json> <fotos.json>
  repetidas <projeto.json>
  sinais <projeto.json>                        impressão digital das fotos da arte, para nenhum outro pedido repetir
  usadas <pasta do pedido> <imagem|projeto.json> [...]    acusa foto que já saiu em outro pedido
fotos.json: {"alinhar": "proporcional" | "alto", "fotos": [{"n": 1, "papel": "principal", "caixa": [x,y,w,h], "cabeca": [x,y,w,h], "pose": "…", "frente_de": "…", "atras_de": "…"}]}
Tudo em % da referência. "cabeca" vai do alto do cabelo ao queixo. Sem pessoa, deixe "cabeca" fora: vale a "caixa". Foto que não vai ter equivalente leva "motivo"."""
import argparse, base64, json, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from referencia import rotulo

ler = lambda f: json.load(open(f, encoding="utf8"))
def grava(f, o): json.dump(o, open(f, "w", encoding="utf8"), ensure_ascii=False, indent=1)
def quatro(v, nome):
    v = [float(k) for k in (v.split(",") if isinstance(v, str) else v)]
    if len(v) != 4 or v[2] <= 0 or v[3] <= 0: sys.exit(f"{nome}: use x,y,largura,altura em %")
    return v
def camadas(ls, on=True):
    for L in ls:
        v = on and L.get("visivel") is not False and (L.get("opac") if L.get("opac") is not None else 1) > .02
        yield L, v
        yield from camadas(L.get("camadas") or [], v)
def acha(p, nome):
    r = [L for L, _ in camadas(p["camadas"]) if L["tipo"] == "imagem" and nome in (L.get("nome"), L.get("id"))]
    if len(r) != 1: sys.exit(f'{"Não há" if not r else "Há mais de uma"} camada de imagem "{nome}". Há: ' + ", ".join(L["nome"] for L, _ in camadas(p["camadas"]) if L["tipo"] == "imagem"))
    return r[0]
def arquivo(proj, p, L):
    s = (p.get("assets") or {}).get(L["asset"], {}).get("src")
    return os.path.join(os.path.dirname(os.path.abspath(proj)), s) if s else None
def mapa(f):
    m = ler(f); m.setdefault("alinhar", "proporcional")
    if m["fotos"] and not m.get("tamanho"): 
        d = os.path.dirname(os.path.abspath(f)); r = [x for x in os.listdir(d) if x.startswith("ref.")]
        if not r: sys.exit('Ponha "tamanho": [largura, altura] da referência no fotos.json')
        m["tamanho"] = list(Image.open(os.path.join(d, r[0])).size)
    for q in m["fotos"]:
        quatro(q["caixa"], f'foto {q.get("n")}, caixa')
        if q.get("cabeca"): quatro(q["cabeca"], f'foto {q["n"]}, cabeca')
    return m
def alvo(m, q, W, H, cab):
    """caixa da referência em pixels da nossa arte: mesma escala nos dois eixos, centro no mesmo lugar"""
    rw, rh = m["tamanho"]; s = min(W / rw, H / rh); x, y, w, h = q["cabeca"] if cab else q["caixa"]
    cy = (y + h / 2) / 100 * rh * s if m["alinhar"] == "alto" else (y + h / 2) / 100 * H
    return (x + w / 2) / 100 * W, cy, w / 100 * rw * s, h / 100 * rh * s
def miolo(f):
    """parte que não é transparente, em fração da imagem"""
    im = Image.open(f)
    if im.mode not in ("RGBA", "LA", "P"): return 0, 0, 1, 1, im.size
    a = np.asarray(im.convert("RGBA"))[..., 3] > 40; ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    if not len(ys): sys.exit(f + ": imagem vazia")
    return xs[0] / im.width, ys[0] / im.height, (xs[-1] + 1 - xs[0]) / im.width, (ys[-1] + 1 - ys[0]) / im.height, im.size
def naArte(L, u):
    """retângulo da imagem (fração) -> centro x, centro y, largura e altura na arte"""
    r = L.get("recorte") or {"x": 0, "y": 0, "w": 1, "h": 1}; x, y, w, h = [(u[0] - r["x"]) / r["w"], (u[1] - r["y"]) / r["h"], u[2] / r["w"], u[3] / r["h"]]
    dx, dy = (x + w / 2 - .5) * L["w"] * (-1 if L.get("flipX") else 1), (y + h / 2 - .5) * L["h"]; t = np.radians(L.get("rot") or 0)
    return L["x"] + L["w"] / 2 + dx * np.cos(t) - dy * np.sin(t), L["y"] + L["h"] / 2 + dx * np.sin(t) + dy * np.cos(t), w * L["w"], h * L["h"]


def fotos(a):
    m = mapa(a.mapa); im = Image.open(a.ref).convert("RGB"); k = 1100 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k))); d = ImageDraw.Draw(im); C = ["#00e5ff", "#ffd318", "#ff4fd8", "#58ff6a"]
    for i, q in enumerate(m["fotos"]):
        for c, l in ((q["caixa"], 4), (q.get("cabeca"), 2)):
            if c: d.rectangle([c[0] / 100 * im.width, c[1] / 100 * im.height, (c[0] + c[2]) / 100 * im.width, (c[1] + c[3]) / 100 * im.height], outline=C[i % 4], width=l)
        d.text((q["caixa"][0] / 100 * im.width + 8, q["caixa"][1] / 100 * im.height + 8), f'{q["n"]} {q.get("papel", "")}', fill=C[i % 4], font=rotulo(26))
    s = os.path.join(os.path.dirname(os.path.abspath(a.mapa)), "fotos.jpg"); im.save(s, quality=88); n = len(m["fotos"]); u = sum(not q.get("motivo") for q in m["fotos"]); print(f"{n} foto(s) na referência: são {u} fotos diferentes na nossa arte. Abra {s} e confira se as caixas cercam cada pessoa e cada cabeça.")


def encaixar(a):
    p = ler(a.projeto); m = mapa(a.mapa); L = acha(p, a.camada); q = next((x for x in m["fotos"] if x["n"] == a.n), None) or sys.exit(f"Não há foto {a.n} no mapa"); f = arquivo(a.projeto, p, L); mx, my, mw, mh, (iw, ih) = miolo(f)
    if q.get("cabeca") and not a.cabeca: sys.exit("Diga onde está a cabeça na nossa foto: --cabeca x,y,w,h em % da imagem (do alto do cabelo ao queixo). `ref medir foto.png pasta` faz a grade.")
    cab = bool(q.get("cabeca")); u = [v / 100 for v in quatro(a.cabeca, "--cabeca")] if cab else [mx, my, mw, mh]; W, H = p["w"], p["h"]; cx, cy, aw, ah = alvo(m, q, W, H, cab)
    L.pop("recorte", None); esc = ah / (u[3] * ih) if cab else max(ah / (u[3] * ih), aw / (u[2] * iw)) if mw > .98 and mh > .98 else min(ah / (u[3] * ih), aw / (u[2] * iw))
    L["w"], L["h"] = round(iw * esc, 2), round(ih * esc, 2); L["x"] = L["y"] = 0; x, y, _, _ = naArte(L, u); L["x"], L["y"] = round(cx - x, 2), round(cy - y, 2)
    q["camada"], q["foto_cabeca"] = L["nome"], [v * 100 for v in u] if cab else None; q.pop("motivo", None); grava(a.projeto, p); grava(a.mapa, m)
    print(f'{L["nome"]}: x {L["x"]:.0f}, y {L["y"]:.0f}, {L["w"]:.0f}×{L["h"]:.0f}')
    if esc > 1.15: print(f"  atenção: foto ampliada {esc:.2f}x, vai perder nitidez. Procure uma maior.")
    contas(p, L, q, m, (mx, my, mw, mh))


def contas(p, L, q, m, mi):
    """medidas da foto na arte contra a referência; devolve os erros"""
    W, H = p["w"], p["h"]; cab = bool(q.get("cabeca")); u = [v / 100 for v in q["foto_cabeca"]] if cab and q.get("foto_cabeca") else mi; x, y, w, h = naArte(L, u); cx, cy, aw, ah = alvo(m, q, W, H, cab); nome = "cabeça" if cab else "foto"; tam = h / ah if cab else max(w / aw, h / ah) if abs(w / aw - 1) < abs(h / ah - 1) else h / ah
    dx, dy = (x - cx) / W * 100, (y - cy) / H * 100; print(f'foto {q["n"]} ({L["nome"]}): {nome} com {tam * 100:.0f}% do tamanho da referência; {abs(dx):.1f}% para a {"direita" if dx > 0 else "esquerda"}, {abs(dy):.1f}% para {"baixo" if dy > 0 else "cima"}'); erros = []
    if not .87 <= tam <= 1.15: erros.append(f"tamanho {tam * 100:.0f}%")
    if abs(dx) > 5 or abs(dy) > 5: erros.append("fora do lugar")
    bx, by, bw, bh = naArte(L, mi); rx, ry, rw, rh = alvo(m, q, W, H, False); base, rb = min(H, by + bh / 2), min(H, ry + rh / 2)
    if base < rb - H * .06: print(f"  a foto acaba {round((rb - base) / H * 100)}% antes da base que ela tem na referência: procure uma foto com mais corpo ou esconda o corte como a referência faz")
    if cab: print(f"  largura do corpo: {min(W, bx + bw / 2) - max(0, bx - bw / 2):.0f}px, na referência {min(W, rx + rw / 2) - max(0, rx - rw / 2):.0f}px" + ("" if .75 < bw / rw < 1.35 else ". Muito diferente: a pose ou o enquadramento não são os da referência"))
    return erros


def conferir(a):
    p = ler(a.projeto); m = mapa(a.mapa); W, H = p["w"], p["h"]; ruim = []; usadas = {}
    if not m["fotos"]: return print("Referência sem foto: nada a encaixar.")
    livre = abs(W / H / (m["tamanho"][0] / m["tamanho"][1]) - 1) > .3
    for q in m["fotos"]:
        if q.get("motivo"): print(f'foto {q["n"]}: fica de fora. {q["motivo"]}'); continue
        L = next((L for L, v in camadas(p["camadas"]) if v and L["tipo"] == "imagem" and L.get("nome") == q.get("camada")), None)
        if not L: ruim.append(f'foto {q["n"]}: sem foto nossa no lugar. Rode `ref encaixar`, ou escreva "motivo" no fotos.json'); continue
        if L["asset"] in usadas: ruim.append(f'foto {q["n"]}: usa a mesma foto da {usadas[L["asset"]]}')
        usadas[L["asset"]] = q["n"]; ruim += [f'foto {q["n"]}: {e}' for e in contas(p, L, q, m, miolo(arquivo(a.projeto, p, L))[:4])]
    if ruim: print(("AVISO (formato bem diferente da referência): " if livre else "CORRIGIR: ") + "; ".join(ruim)); sys.exit(0 if livre and not any("mesma foto" in r or "sem foto" in r for r in ruim) else 1)
    fora = sum(bool(q.get("motivo")) for q in m["fotos"]); print("Cabeça no lugar e no tamanho da referência. Leia as observações acima, se houver." + (f" {fora} foto(s) da referência sem equivalente: diga na entrega." if fora else ""))


def traços(f):
    im = Image.open(f).convert("RGBA"); im.thumbnail((900, 900)); x = np.asarray(im); g = cv2.cvtColor(x[..., :3], cv2.COLOR_RGB2GRAY); a = (x[..., 3] > 200).astype(np.uint8) * 255; ys, xs = np.where(a > 0); return g, a, max(1, len(ys))
def mesma(A, B):
    """a mesma fotografia, mesmo cortada, virada, girada ou com outra cor? pontos que casam espalhados pela imagem toda"""
    s = cv2.SIFT_create(2500, contrastThreshold=.02); melhor = 0.
    for vira in (False, True):
        g, a = (cv2.flip(A[0], 1), cv2.flip(A[1], 1)) if vira else A[:2]; k1, d1 = s.detectAndCompute(g, a); k2, d2 = s.detectAndCompute(B[0], B[1])
        if d1 is None or d2 is None or min(len(k1), len(k2)) < 12: continue
        bons = [p[0] for p in cv2.BFMatcher().knnMatch(d1, d2, k=2) if len(p) == 2 and p[0].distance < .7 * p[1].distance]
        if len(bons) < 12: continue
        P, Q = np.float32([k1[b.queryIdx].pt for b in bons]), np.float32([k2[b.trainIdx].pt for b in bons]); M, dentro = cv2.estimateAffinePartial2D(P, Q, ransacReprojThreshold=4)
        if M is None or dentro.sum() < 12: continue
        D = dentro.ravel() > 0; area = min(cv2.contourArea(cv2.convexHull(P[D])) / A[2], cv2.contourArea(cv2.convexHull(Q[D])) / B[2]); maior = max(cv2.contourArea(cv2.convexHull(P[D])) / A[2], cv2.contourArea(cv2.convexHull(Q[D])) / B[2])
        if D.sum() >= 25 and maior > .3: melhor = max(melhor, maior)
    return melhor


def repetidas(a):
    p = ler(a.projeto); W, H = p["w"], p["h"]; F = []; ruim = []
    for L, v in camadas(p["camadas"]):
        if not v or L["tipo"] != "imagem" or (p.get("assets") or {}).get(L["asset"], {}).get("marca"): continue
        f = arquivo(a.projeto, p, L)
        if not f or not os.path.exists(f) or f.lower().endswith(".svg") or (not L.get("quad") and L["w"] * L["h"] < W * H * .02): continue
        F.append((L, f))
    T = {f: traços(f) for f in {f for _, f in F}}; vistos = {}
    for i, (L, f) in enumerate(F):
        for M, g in F[:i]:
            if not L.get("quad") and not M.get("quad") and all(abs(L[k] - M[k]) < W * .01 for k in "xywh"): continue  # cópia exata no mesmo lugar: tratamento
            k = tuple(sorted((f, g)))
            if k not in vistos: vistos[k] = 1. if f == g else mesma(T[f], T[g])
            if vistos[k]: ruim.append(f'"{L["nome"]}" e "{M["nome"]}" são a mesma foto')
    if ruim: print("FOTO REPETIDA, proibido: " + "; ".join(ruim) + ". Procure outra foto; se não houver, tire uma das duas."); sys.exit(1)
    print(f"{len(F)} foto(s), nenhuma repetida.")

# ---------- foto que já saiu em outro pedido ----------
NAO_FOTO = ("escudo", "logo", "textura", "grao", "grão", "patroc", "bandeira", "icone", "ícone", "papel", "fumaça", "fumaca", "névoa", "nevoa", "brilho", "lut")
def grafico(f):
    """escudo, ícone e textura lisa podem repetir: cor chapada na maior parte"""
    im = Image.open(f).convert("RGBA"); im.thumbnail((1400, 1400)); x = np.asarray(im).astype(int); c = x[..., :3]; op = x[..., 3] > 250; d = (np.abs(c[:-1, :-1] - c[1:, :-1]).max(2) == 0) & (np.abs(c[:-1, :-1] - c[:-1, 1:]).max(2) == 0); m = op[:-1, :-1] & op[1:, :-1] & op[:-1, 1:]
    escuro = c[:-1, :-1].max(2) < 6; m &= ~escuro; return m.sum() < 400 or d[m].mean() > .6
def pontos(g, a):
    k, d = cv2.SIFT_create(2500, contrastThreshold=.02).detectAndCompute(g, a); return (np.float32([p.pt for p in k]), np.round(np.sqrt(d)).clip(0, 15).astype(np.uint8), np.float32([p.response for p in k])) if d is not None else (np.zeros((0, 2), np.float32), np.zeros((0, 128), np.uint8), np.zeros(0))
def sinal(f, n=250):
    """até 250 pontos marcantes espalhados pela foto, em cerca de 17 KB de texto. Não dá para refazer a imagem a partir disto"""
    g, a, area = traços(f); P, d, r = pontos(g, a)
    if len(P) < 30: return None
    casa = (P[:, 1] * 6 // g.shape[0]).astype(int) * 6 + (P[:, 0] * 6 // g.shape[1]).astype(int); vez = np.zeros(len(P), int); conta = {}
    for i in np.argsort(-r): vez[i] = conta.get(casa[i], 0); conta[casa[i]] = vez[i] + 1
    e = np.lexsort((-r, vez))[:n]; q = d[e]; return f"{area}." + base64.b64encode(P[e].round().astype("<u2").tobytes() + (q[:, ::2] << 4 | q[:, 1::2]).tobytes()).decode()
def le_sinal(t):
    area, b = t.split(".", 1); b = np.frombuffer(base64.b64decode(b), np.uint8); n = len(b) // 68; P = np.frombuffer(b[:n * 4].tobytes(), "<u2").reshape(n, 2).astype(np.float32); q = b[n * 4:].reshape(n, 64); d = np.empty((n, 128), np.float32); d[:, ::2] = q >> 4; d[:, 1::2] = q & 15; return int(area), P, d
def inteira(f):
    g, a, area = traços(f); return area, [(p[0], p[1].astype(np.float32)) for p in (pontos(g, a), pontos(cv2.flip(g, 1), cv2.flip(a, 1)))]
def bate(S, F):
    """(pontos que casam, quanto da foto eles cobrem)"""
    area, P, d = S; melhor = (0, 0., 0.)
    for Q, e in F[1]:
        if len(Q) < 12 or len(P) < 12: continue
        bons = [m[0] for m in cv2.BFMatcher().knnMatch(d, e, k=2) if len(m) == 2 and m[0].distance < .78 * m[1].distance]
        if len(bons) < 8: continue
        A, B = P[[m.queryIdx for m in bons]], Q[[m.trainIdx for m in bons]]; M, ok = cv2.estimateAffinePartial2D(A, B, ransacReprojThreshold=5)
        if M is None: continue
        k = ok.ravel() > 0; esc = np.hypot(M[0, 0], M[0, 1])
        if k.sum() < 8 or not .12 < esc < 8: continue
        cob = max(cv2.contourArea(cv2.convexHull(A[k])) / area, cv2.contourArea(cv2.convexHull(B[k])) / F[0])
        # dos pontos que deveriam aparecer nas duas, quantos aparecem: painel de patrocínio igual atrás de outra pessoa fica baixo
        dentro = lambda X, Y: int(((X >= Y.min(0)) & (X <= Y.max(0))).all(1).sum()); I = cv2.invertAffineTransform(M); ha = min(dentro(cv2.transform(P[None], M)[0], Q), dentro(cv2.transform(Q[None], I)[0], P)); melhor = max(melhor, (int(k.sum()), float(cob), float(k.sum() / max(ha, 1))))
    return melhor
def ja_saiu(S, F): n, c, q = bate(S, F); return n >= 12 and c > .22 and q > .2
def fotos_da_arte(proj):
    p = ler(proj); W, H = p["w"], p["h"]; r = {}
    for L, v in camadas(p["camadas"]):
        if not v or L["tipo"] != "imagem" or (p.get("assets") or {}).get(L["asset"], {}).get("marca"): continue
        f = arquivo(proj, p, L)
        if not f or not os.path.exists(f) or f.lower().endswith(".svg") or (not L.get("quad") and L["w"] * L["h"] < W * H * .02): continue
        if any(x in (L.get("nome", "") + " " + os.path.basename(f)).lower() for x in NAO_FOTO) or grafico(f): continue
        r.setdefault(f, L.get("nome") or os.path.basename(f))
    return r
def sinais(a): print(json.dumps([{"nome": n, "sinal": s} for f, n in fotos_da_arte(a.projeto).items() for s in [sinal(f)] if s], ensure_ascii=False))
def usadas(a):
    u = os.path.join(a.pasta, ".fotos-usadas.json"); U = [(x, le_sinal(x["sinal"])) for x in (ler(u) if os.path.exists(u) else [])]; F = {}
    for i in a.arquivos: F.update(fotos_da_arte(i) if i.endswith(".json") else {i: os.path.basename(i)})
    mandou = [os.path.join(d, x) for d, _, l in os.walk(os.path.join(a.pasta, "anexos")) for x in l if x.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".avif"))]; dela = [le_sinal(s) for s in map(sinal, mandou) if s]; ruim = []
    for f, n in F.items():
        T = inteira(f); q = next((x for x, S in U if ja_saiu(S, T)), None)
        if q and not any(ja_saiu(S, T) for S in dela): ruim.append(f'"{n}" já saiu no pedido "{q["titulo"]}"')
    if ruim: print("FOTO DE OUTRO PEDIDO, proibido: " + "; ".join(ruim) + ". Procure outra foto."); sys.exit(1)
    print(f"{len(F)} foto(s), nenhuma usada em outro pedido.")


P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = P.add_subparsers(dest="cmd", required=True)
q = s.add_parser("fotos"); q.add_argument("ref"); q.add_argument("mapa")
q = s.add_parser("encaixar"); q.add_argument("projeto"); q.add_argument("camada"); q.add_argument("mapa"); q.add_argument("n", type=int); q.add_argument("--cabeca")
q = s.add_parser("conferir"); q.add_argument("projeto"); q.add_argument("mapa")
q = s.add_parser("repetidas"); q.add_argument("projeto")
q = s.add_parser("sinais"); q.add_argument("projeto")
q = s.add_parser("usadas"); q.add_argument("pasta"); q.add_argument("arquivos", nargs="+")
if __name__ == "__main__":
    a = P.parse_args(); globals()[a.cmd](a)
