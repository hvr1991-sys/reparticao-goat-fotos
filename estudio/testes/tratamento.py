"""Prova do tratamento copiado da referência, com pessoas desenhadas aqui (sem foto e sem baixar modelo).
Uso: python3 testes/tratamento.py"""
import json, os, subprocess, sys, tempfile
import numpy as np, cv2
from PIL import Image
from PIL.PngImagePlugin import PngInfo
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 800, 1000; y, x = np.mgrid[:H, :W].astype(np.float32); g = np.random.default_rng(3)
u, v = (x - 400) / 170, (y - 380) / 230; r2 = u * u + v * v; corpo = ((x - 400) / 330) ** 2 + ((y - 1000) / 330) ** 2 < 1; pescoco = (abs(x - 400) < 85) & (y > 500) & (y < 800); M = ((r2 < 1) | corpo | pescoco); rug = cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 3) * 60
def pessoa(luz, base=(196, 150, 122), dura=.0):
    n = np.clip(u, -1, 1) * luz[0] - np.clip(v, -1, 1) * luz[1]; s = 1 + n * dura; c = np.float32(base)[None, None] * s[..., None] + rug[..., None]; cab = (v < -.45) & (r2 < 1); c[cab] = c[cab] * .22; c[corpo & (y > 700)] = (40, 70, 160); return c
def salva(a, f, m=None): a = np.clip(a, 0, 255).astype(np.uint8); Image.fromarray(a if m is None else np.dstack([a, m.astype(np.uint8) * 255])).save(f)
def refer(tipo):
    a = pessoa((1, .3), dura=.3); fundo = np.float32([18, 17, 14])
    if tipo == "contraluz": d = cv2.distanceTransform(M.astype(np.uint8), cv2.DIST_L2, 5); q = np.clip(np.exp(-d / 14) * (u > .1), 0, 1)[..., None]; a = a * .17 * (1 - q) + np.float32([255, 128, 60]) * q + 200 * np.clip(q - .75, 0, 1)
    if tipo == "pb": l = a @ np.float32([.299, .587, .114]); a = np.repeat(((l - 120) * 1.4 + 120)[..., None], 3, 2)
    return np.where(M[..., None], a, fundo)
def cmd(d, *a): r = subprocess.run([sys.executable, R + "/ferramentas/tratamento.py", *a], capture_output=True, text=True, cwd=d); return r.returncode, r.stdout + r.stderr
ok = []
def t(n, c, x=""): ok.append(bool(c)); print("  ok " if c else "FALHOU", n, "" if c else str(x)[-900:])
for tipo in ("contraluz", "pb"):
    d = tempfile.mkdtemp(); os.makedirs(d + "/ref"); salva(refer(tipo), d + "/ref/ref.png"); salva(pessoa((-1, 0), dura=.12), d + "/foto.png", M); cx = [5, 10, 90, 90]; cab = [28.75, 15, 42.5, 46]
    i = PngInfo(); i.add_text("caixa", json.dumps([cx, W, H])); Image.fromarray(M.astype(np.uint8) * 255).save(d + "/ref/mascara-1.png", pnginfo=i)
    json.dump({"fotos": [{"n": 1, "caixa": cx, "cabeca": cab, "camada": "Atleta", "foto_cabeca": cab}]}, open(d + "/ref/fotos.json", "w"))
    P = d + "/projeto.json"; json.dump({"versao": 1, "nome": "t", "w": W, "h": H, "fundo": "#12110E", "identidade": "livre", "fontes": [], "assets": {"f": {"src": "foto.png"}}, "camadas": [{"id": "a", "nome": "Atleta", "tipo": "imagem", "asset": "f", "x": 0, "y": 0, "w": W, "h": H}]}, open(P, "w"))
    F = d + "/ref/fotos.json"; rend = lambda: subprocess.run(["node", R + "/cli.mjs", "render", P], capture_output=True, text=True)
    c, s = cmd(d, "luz", d + "/ref/ref.png", F, "1"); L = json.load(open(F))["fotos"][0].get("luz", ""); t(tipo + ": lê o tratamento", c == 0 and (("contraluz na borda direita" in L and "rosto na sombra" in L) if tipo == "contraluz" else "preto e branco" in L), s + L)
    rend(); c, s = cmd(d, "conferir-luz", P, F, d + "/arte.png"); t(tipo + ": foto sem tratamento é recusada", c == 1 and "CORRIGIR" in s, s)
    c, s = cmd(d, "tratar", P, F, "1"); a = json.load(open(P)); n = [l["nome"] for l in a["camadas"]]; t(tipo + ": cria camadas soltas, sem mexer na foto", c == 0 and len(n) > 2 and ("Tratamento 1 · Contraluz" if tipo == "contraluz" else "Tratamento 1 · Preto e branco") in n and a["camadas"][0]["asset"] == "f", s)
    cmd(d, "tratar", P, F, "1"); t(tipo + ": rodar de novo não duplica", [l["nome"] for l in json.load(open(P))["camadas"]] == n)
    rend(); c, s = cmd(d, "conferir-luz", P, F, d + "/arte.png"); t(tipo + ": depois do tratamento passa", c == 0, s)
print(f"{sum(ok)}/{len(ok)}"); sys.exit(not all(ok))
