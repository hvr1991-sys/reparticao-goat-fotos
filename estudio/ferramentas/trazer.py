#!/usr/bin/env python3
"""Baixa fotos de links públicos para escolher: posts do X, páginas (imagem de capa) ou a própria imagem. Sem login e sem contornar bloqueio.
uso: trazer.py <pasta> <link> [<link> …]  -> N.jpg, origem.json e folha.jpg numerada"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from referencia import rotulo
def pega(u, f=None):
    r = subprocess.run(["curl", "-sSfL", "--proto", "=https", "--max-time", "40", "--max-filesize", "40000000", "-A", "Mozilla/5.0", *(["-o", f] if f else []), "--", u], capture_output=True)
    if r.returncode: raise RuntimeError((r.stderr.decode().strip().splitlines() or ["não abriu"])[0][:120])
    return r.stdout
def fotos(u):
    """-> [(imagem, autor, texto)]"""
    m = re.match(r"https://(?:www\.|mobile\.)?(?:x|twitter)\.com/(\w+)/status/(\d+)", u)
    if m:
        t = json.loads(pega(f"https://api.fxtwitter.com/{m[1]}/status/{m[2]}")).get("tweet") or {}; L = (t.get("media") or {}).get("photos") or []
        if not L: raise RuntimeError("post sem foto")
        return [(re.sub(r"\?.*", "", p["url"]) + "?name=orig", f'{t["author"]["name"]} (@{t["author"]["screen_name"]})', t.get("text", "")[:160]) for p in L]
    if re.search(r"\.(jpe?g|png|webp|avif)(\?|$)", u, re.I): return [(u, "", "")]
    h = pega(u).decode("utf8", "replace"); m = re.search(r'<meta[^>]+og:image[^>]*>', h, re.I); c = m and re.search(r'content=["\']([^"\']+)', m[0])
    if not c: raise RuntimeError("página sem imagem de capa")
    t = re.search(r"<title[^>]*>([^<]*)", h); return [(c[1].replace("&amp;", "&"), re.sub(r"^https://(www\.)?|/.*", "", u), (t[1] if t else "")[:160].strip())]
def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); o = os.path.join(d, "origem.json"); L = json.load(open(o)) if os.path.exists(o) else []
    for u in sys.argv[2:]:
        try:
            for img, autor, texto in fotos(u):
                if any(x["imagem"] == img for x in L): continue
                n = max([x["n"] for x in L], default=0) + 1; f = os.path.join(d, f"{n}.jpg"); pega(img, f)
                try: im = Image.open(f); im.load()
                except Exception: os.remove(f); print(f"{u}: não é imagem"); continue
                if im.format != "JPEG": g = os.path.join(d, f"{n}.png"); im.save(g); os.remove(f); f = g
                L.append({"n": n, "arquivo": os.path.basename(f), "tamanho": list(im.size), "pagina": u, "imagem": img, "autor": autor, "texto": texto, "licenca": "não confirmada", "status": "consulta"}); json.dump(L, open(o, "w"), ensure_ascii=False, indent=1); print(f'{n}: {im.width}×{im.height} · {autor} · {texto[:70]!r}'.replace("\\n", " "))
        except Exception as e: print(f"{u}: {e}")
    if not L: sys.exit("Nenhuma foto. Tente outros links.")
    pai = os.path.dirname(os.path.abspath(d)); usou = set()
    if os.path.exists(os.path.join(pai, ".fotos-usadas.json")):
        from encaixe import inteira, ja_saiu, ler, le_sinal
        U = [(x, le_sinal(x["sinal"])) for x in ler(os.path.join(pai, ".fotos-usadas.json"))]
        for x in L if U else []:
            F = inteira(os.path.join(d, x["arquivo"])); q = next((y for y, S in U if ja_saiu(S, F)), None)
            if q: usou.add(x["n"]); print(f'{x["n"]}: JÁ USADA no pedido "{q["titulo"]}". Escolha outra.')
    C = 4; T = [Image.open(os.path.join(d, x["arquivo"])).convert("RGB") for x in L]; k = [i.resize((400, max(1, round(400 * i.height / i.width)))).crop((0, 0, 400, 540)) for i in T]; S = Image.new("RGB", (C * 410, -(-len(k) // C) * 550), "#222"); D = ImageDraw.Draw(S)
    for i, t in enumerate(k): x, y = i % C * 410, i // C * 550; S.paste(t, (x, y)); D.rectangle([x, y, x + 60, y + 44], fill="#ffd318"); D.text((x + 30, y + 22), str(L[i]["n"]), fill="#000", font=rotulo(30), anchor="mm")
        if L[i]["n"] in usou: D.rectangle([x, y, x + 400, y + 540], outline="#ff3b30", width=10); D.rectangle([x, y + 230, x + 400, y + 300], fill="#ff3b30"); D.text((x + 200, y + 265), "JÁ USADA", fill="#fff", font=rotulo(40), anchor="mm")
    S.save(os.path.join(d, "folha.jpg"), quality=86); print("Abra", os.path.join(d, "folha.jpg"), "e escolha pela pose. Licença não confirmada: avise na entrega.")
main()
