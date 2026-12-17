#!/usr/bin/env python3
"""Busca de fotos de atletas nos sites oficiais dos clubes (Repartição GOAT · roda no GitHub Actions).

Pedido (rg_jobs kind "busca-atletas"), feito pela equipe na Repartição:
  payload {"lista": "Al Nassr: CR7, foto 1\nAl Hilal: Watkins\n..."}
Uma linha por atleta no formato "Clube: Atleta" (pode vir com número na frente e duas colunas
separadas por TAB, como na planilha). "foto N" pede a N-ésima foto diferente do mesmo atleta.

Para cada atleta:
  1. descobre o site oficial do clube (cache em tools/clubes_oficiais.json);
  2. procura páginas do site oficial que falem do atleta (busca na web restrita ao domínio);
     se o clube não tiver nada, tenta o site oficial da liga;
  3. usa a imagem principal da página (og:image), só se tiver rosto visível e resolução boa;
  4. recorta o fundo (PNG transparente) e guarda também o original.
Saída: busca/<id>/<Clube>/<Clube> - <Atleta>[ - foto N].png (+ _original.jpg), creditos.txt e busca/<id>.zip.
Nunca faz login nem contorna bloqueio: só páginas abertas ao público.
"""
import io, json, re, subprocess, sys, time, unicodedata, urllib.parse, zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baixar import UA, og_image  # noqa: E402

# limites de tempo: a busca inteira cabe num plantão e nenhum atleta trava a fila
TEMPO_TOTAL = 18 * 60      # segundos por pedido; o que sobrar vai para "não encontrados"
TEMPO_ATLETA = 70          # segundos por atleta
TIMEOUT = 12               # segundos por página ou imagem


def get(url, tentativas=1):
    """Download rápido (sem navegador): 12 s por tentativa."""
    import urllib.request
    ultimo = None
    for _ in range(max(1, tentativas)):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8",
                                                       "Accept": "text/html,image/avif,image/webp,image/*,*/*;q=0.5"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
                data = r.read(25 * 1024 * 1024 + 1)
                if len(data) > 25 * 1024 * 1024:
                    raise ValueError("arquivo maior que 25 MB")
                return ctype, data, r.geturl()
        except ValueError:
            raise
        except Exception as e:
            ultimo = e
    raise ultimo

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(__file__).resolve().parent / "clubes_oficiais.json"
MAX_LINHAS = 40

# sites oficiais das ligas (plano B quando o clube não tem a foto)
LIGAS = ["spl.com.sa", "bundesliga.com", "cbf.com.br"]
# nunca são "site oficial" de clube
NAO_OFICIAL = re.compile(r"wikipedia|transfermarkt|sofascore|fotmob|flashscore|espn|goal\.com|globo|uol|instagram|facebook|twitter|x\.com|youtube|tiktok|"
                         r"duckduckgo|bing|google|365scores|besoccer|worldfootball|soccerway|fbref|whoscored|reddit|linkedin|onefootball|marca|as\.com", re.I)


def chave(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def nome_arquivo(s):
    s = re.sub(r'[\\/:*?"<>|]+', "-", s).strip()
    return re.sub(r"\s+", " ", s)[:80]


def ler_lista(texto):
    """'Al Nassr: CR7, foto 1' → [{"clube", "atleta", "n"}]. Aceita duas colunas separadas por TAB."""
    itens = []
    for linha in str(texto or "").splitlines():
        for parte in linha.split("\t"):
            parte = re.sub(r"^\s*\d+[\s.)-]*", "", parte).strip()
            if ":" not in parte:
                continue
            clube, resto = [x.strip() for x in parte.split(":", 1)]
            m = re.search(r",?\s*foto\s*(\d+)\s*$", resto, re.I)
            n = int(m.group(1)) if m else 1
            atleta = resto[:m.start()].strip(" ,") if m else resto.strip(" ,")
            if clube and atleta:
                itens.append({"clube": clube[:60], "atleta": atleta[:60], "n": max(1, min(n, 8))})
    return itens[:MAX_LINHAS]


# ---------- busca na web (páginas públicas de resultado) ----------
def buscar(q, n=10):
    """Devolve até n URLs de resultado. Tenta DuckDuckGo (HTML) e, se falhar, Bing."""
    urls = []
    try:
        _, data, _ = get("https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(q), tentativas=2)
        html = data.decode("utf-8", "ignore")
        for m in re.finditer(r'class="result__a"[^>]+href="([^"]+)"', html):
            u = m.group(1).replace("&amp;", "&")
            if "uddg=" in u:
                u = urllib.parse.unquote(re.search(r"uddg=([^&]+)", u).group(1))
            urls.append(u)
    except Exception as e:
        print("  busca ddg falhou:", e, flush=True)
    if not urls:
        try:
            _, data, _ = get("https://www.bing.com/search?setlang=pt-BR&q=" + urllib.parse.quote(q), tentativas=2)
            html = data.decode("utf-8", "ignore")
            urls = [u.replace("&amp;", "&") for u in re.findall(r'<li class="b_algo".*?<a[^>]+href="(https?://[^"]+)"', html, re.S)]
        except Exception as e:
            print("  busca bing falhou:", e, flush=True)
    vistos, out = set(), []
    for u in urls:
        if u.startswith("http") and u not in vistos:
            vistos.add(u)
            out.append(u)
    return out[:n]


def dominio(u):
    d = urllib.parse.urlparse(u).netloc.lower()
    return d[4:] if d.startswith("www.") else d


def site_oficial(clube, cache):
    k = chave(clube)
    if k in cache:
        return cache[k]
    dom = None
    for q in (f"{clube} football club official website", f"{clube} site oficial clube futebol"):
        for u in buscar(q, 8):
            d = dominio(u)
            if d and not NAO_OFICIAL.search(d):
                dom = d
                break
        if dom:
            break
    cache[k] = dom
    return dom


# ---------- conferência da imagem ----------
_rosto = None


def tem_rosto(im):
    """Rosto visível (frontal ou de perfil) e grande o bastante para virar recorte."""
    global _rosto
    import cv2
    import numpy as np
    if _rosto is None:
        _rosto = [cv2.CascadeClassifier(cv2.data.haarcascades + f) for f in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]
    g = cv2.cvtColor(np.array(im.convert("RGB")), cv2.COLOR_RGB2GRAY)
    esc = 900 / max(g.shape)
    if esc < 1:
        g = cv2.resize(g, None, fx=esc, fy=esc)
    minimo = max(28, int(min(g.shape) * 0.06))
    for c in _rosto:
        if len(c.detectMultiScale(g, 1.1, 5, minSize=(minimo, minimo))):
            return True
    return False


def imagem_da_pagina(url):
    ctype, data, final = get(url, tentativas=2)
    if ctype.startswith("text/html"):
        img = og_image(data.decode("utf-8", "ignore"), final)
        if not img:
            raise ValueError("página sem imagem principal")
        _, data, final = get(img, tentativas=2)
        return data, final
    return data, final


# ---------- recorte do fundo ----------
_sessao = None


def recortar(im):
    global _sessao
    try:
        from rembg import new_session, remove
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "rembg==2.0.59", "onnxruntime==1.20.1"], check=False)
        from rembg import new_session, remove
    if _sessao is None:
        _sessao = new_session("isnet-general-use")
    return remove(im.convert("RGB"), session=_sessao, post_process_mask=True)


# ---------- busca de um atleta ----------
def fotos_do_atleta(clube, atleta, dom, quantas, prazo=None):
    """Até `quantas` imagens diferentes (bytes, origem, página) com rosto, do site do clube e depois da liga."""
    achadas, vistas = [], set()
    dominios = ([dom] if dom else []) + LIGAS
    limite = min(time.time() + TEMPO_ATLETA, prazo or 1e18)
    for d in dominios:
        if time.time() > limite:
            break
        for pagina in buscar(f"site:{d} {atleta}", 6):
            if time.time() > limite:
                break
            if dominio(pagina) != d and not dominio(pagina).endswith("." + d):
                continue
            try:
                data, origem = imagem_da_pagina(pagina)
            except Exception:
                continue
            if origem in vistas:
                continue
            vistas.add(origem)
            try:
                im = Image.open(io.BytesIO(data))
                im.load()
            except Exception:
                continue
            if max(im.size) < 700 or not tem_rosto(im):
                continue
            achadas.append((im, origem, pagina, d))
            if len(achadas) >= quantas:
                return achadas
        if achadas and len(achadas) >= quantas:
            break
    return achadas


def processar(job, root=ROOT):
    jid = int(job["id"])
    itens = ler_lista((job.get("payload") or {}).get("lista"))
    if not itens:
        return "erro", {"erro": 'lista vazia. Use uma linha por atleta: "Clube: Atleta" (ex.: "Al Hilal: Watkins").'}
    base = root / "busca" / str(jid)
    base.mkdir(parents=True, exist_ok=True)
    try:
        cache = json.loads(CACHE.read_text(encoding="utf-8"))
    except Exception:
        cache = {}

    # quantas fotos diferentes cada atleta precisa (ex.: CR7 foto 1..4)
    precisa = {}
    for it in itens:
        k = (chave(it["clube"]), chave(it["atleta"]))
        precisa[k] = max(precisa.get(k, 0), it["n"])
    banco = {}
    ok, faltou, creditos = 0, [], []
    prazo = time.time() + TEMPO_TOTAL
    for it in itens:
        k = (chave(it["clube"]), chave(it["atleta"]))
        rotulo = f'{it["clube"]}: {it["atleta"]}' + (f' (foto {it["n"]})' if it["n"] > 1 or precisa[k] > 1 else "")
        try:
            if k not in banco and time.time() > prazo:
                faltou.append({"pedido": rotulo, "motivo": "tempo da busca esgotou; peça de novo só este atleta"})
                continue
            if k not in banco:
                dom = site_oficial(it["clube"], cache)
                print(f"  {it['atleta']} ({it['clube']}) → {dom or 'site não achado'}", flush=True)
                banco[k] = fotos_do_atleta(it["clube"], it["atleta"], dom, precisa[k], prazo)
                print(f"    {len(banco[k])} foto(s)", flush=True)
            lista = banco[k]
            if len(lista) < it["n"]:
                faltou.append({"pedido": rotulo, "motivo": "não achei foto com rosto no site oficial do clube nem no da liga"})
                continue
            im, origem, pagina, d = lista[it["n"] - 1]
            pasta = base / nome_arquivo(it["clube"])
            pasta.mkdir(parents=True, exist_ok=True)
            nome = nome_arquivo(f'{it["clube"]} - {it["atleta"]}' + (f' - foto {it["n"]}' if precisa[k] > 1 else ""))
            original = im.convert("RGB")
            original.thumbnail((2400, 2400))
            original.save(pasta / f"{nome}_original.jpg", "JPEG", quality=92)
            corte = recortar(original)
            caixa = corte.getbbox()
            if caixa:
                corte = corte.crop(caixa)
            corte.save(pasta / f"{nome}.png", "PNG")
            creditos.append(f"{rotulo} | {d} | página: {pagina} | imagem: {origem}")
            ok += 1
        except Exception as e:
            faltou.append({"pedido": rotulo, "motivo": str(e)[:200]})

    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    (base / "creditos.txt").write_text(
        "Fotos dos sites oficiais (clubes e ligas). Confira o crédito de cada uma antes de publicar.\n\n" + "\n".join(creditos)
        + ("\n\nNão encontrados:\n" + "\n".join(f'- {f["pedido"]}: {f["motivo"]}' for f in faltou) if faltou else "") + "\n",
        encoding="utf-8")
    zip_path = root / "busca" / f"{jid}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(base.rglob("*")):
            if f.is_file():
                z.write(f, f"Fotos de atletas {jid}/" + str(f.relative_to(base)))
    url = f"https://raw.githubusercontent.com/hvr1991-sys/reparticao-goat-fotos/main/busca/{jid}.zip"
    status = "feito" if ok else "erro"
    return status, {"zip": f"busca/{jid}.zip", "url": url, "ok": ok, "total": len(itens), "faltou": faltou[:40],
                    **({} if ok else {"erro": "nenhuma foto encontrada"})}


if __name__ == "__main__":
    # teste local: python3 tools/busca_atletas.py "Al Hilal: Watkins"
    print(ler_lista(sys.argv[1] if len(sys.argv) > 1 else "1\tAl Nassr: CR7, foto 1\tAl Hilal: Watkins"))
