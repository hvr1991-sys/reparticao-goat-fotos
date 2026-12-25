"""Análise de lance pedida no painel: liga o pedido à ferramenta lance.py (que faz o desenho; aqui nada é desenhado).
  python3 lance_painel.py baixar --pedido ID --token TOKEN --api URL --pasta DIR   vídeo, réguas dos momentos e roteiro.json
  python3 lance_painel.py previa DIR      uma imagem por parada em DIR/previa/ (abra e confira TODAS antes de enviar)
  python3 lance_painel.py enviar DIR [notas]   manda a prévia para o dono aprovar e termina (não monta nada)
  python3 lance_painel.py montar DIR [--sufixo v2] [notas]   só depois do ok do dono: vídeo, prévia leve, capa e "pronto"
DIR fica fora do repositório (guarda o token do pedido). Regras e campos do roteiro: skill analise-tatica."""
import json, os, re, shutil, subprocess, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
try:
    import cv2
    from PIL import Image  # noqa: F401 (o lance.py usa)
except ImportError:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "opencv-python-headless", "pillow", "numpy"], check=True)
    os.execv(sys.executable, [sys.executable] + sys.argv)
import lance, rapido
from previa import post

LOGO = os.path.join(AQUI, "../../kit/artes-goat/img/logo-amarelo.png")
seg = lambda t: f"{t:.1f} s".replace(".", ",")


def base(L, w, h, dur, edita=False):
    """Roteiro inicial só com o que o dono marcou: a sessão completa, sem inventar nome nem número."""
    M, k, tr = L["momentos"], h / 1080, []
    fim = round(min(dur, max([m["t"] for m in M], default=dur) + 4) - .05, 2)
    if M:
        t1 = M[0]["t"]; ini = 0 if fim <= 15 else max(0, round(t1 - 3, 2))  # lance curto: inteiro e volta; longo: direto ao ponto
        if fim <= 15 and fim > t1 + .3:
            tr += [{"tipo": "toca", "de": 0, "ate": fim}, {"tipo": "volta", "de": fim, "ate": t1, "dur": .7}]
        elif t1 > ini + .1:
            tr.append({"tipo": "toca", "de": ini, "ate": t1})
        for i, m in enumerate(M):
            d = [{"tipo": "circulo", "em": [round(p["x"] * w), round(p["y"] * h)], "raio": round(46 * k), **({"lado": "rival"} if p["lado"] == "rival" else {})} for p in m["pontos"]]
            if m["texto"]: d.append({"tipo": "texto", "texto": m["texto"], "entra": .6})
            tr.append({"tipo": "congela", "em": m["t"], "dur": 2.2, "desenhos": d})
            ate = M[i + 1]["t"] if i + 1 < len(M) else fim
            if ate > m["t"] + .1: tr.append({"tipo": "toca", "de": m["t"], "ate": ate, "vel": .7})
    else:
        tr = [{"tipo": "toca", "de": 0, "ate": fim}]
    R = {"video": "lance.mp4", "saida": "analise.mp4", "formato": L["formato"], "titulo": L["titulo"], **({"cor": "#FFFFFF", "rival": "#FF6A5E"} if edita else {"logo": "goat.png"}), "trechos": tr}
    cam = [[m["t"], round(sum(p["x"] for p in m["pontos"]) / len(m["pontos"]) * w), round(h / 2)] for m in M if m["pontos"]]
    if cam: R["camera"] = cam
    return R


def resumo(R):
    out = []
    for x in R["trechos"]:
        if x["tipo"] == "toca": out.append({"t": x["de"], "texto": f"Toca até {seg(x['ate'])}", "detalhe": "câmera lenta" if x.get("vel", 1) < 1 else ""})
        elif x["tipo"] == "volta": out.append({"t": x["de"], "texto": f"Volta até {seg(x['ate'])}"})
        else:
            tx = [e for e in x.get("desenhos", []) if e["tipo"] == "texto"]
            out.append({"t": x["em"], "texto": " · ".join(e["texto"] for e in tx) or "Parada sem texto", "detalhe": " · ".join([e["apoio"] for e in tx if e.get("apoio")] + [f"congela {seg(x.get('dur', 2.2))}"])})
    return out


class Pedido:
    def __init__(s, pasta):
        s.d = pasta; s.c = json.load(open(os.path.join(pasta, "pedido.json"))); s.p = s.c["dados"]
    def f(s, *n): return os.path.join(s.d, *n)
    def api(s, acao, **k): return post(s.c["api"], {"acao": acao, "pedido": s.c["pedido"], "token": s.c["token"], **k})
    def sobe(s, arq, nome, tipo):
        up = s.api("w_upload", nome=nome)
        if subprocess.run(["curl", "-fsS", "--retry", "3", "-X", "PUT", up["signedUrl"], "-H", "Content-Type: " + tipo, "--data-binary", "@" + arq]).returncode: sys.exit("falha ao enviar " + nome)
        return up["path"]


def opt(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def baixar():
    pasta, ped, tok, api = opt("--pasta"), opt("--pedido"), opt("--token"), opt("--api")
    os.makedirs(pasta, exist_ok=True)
    r = post(api, {"acao": "w_pedido", "pedido": ped, "token": tok})["pedido"]
    if not r.get("lance"): sys.exit("este pedido não é uma análise de lance")
    json.dump({"pedido": ped, "token": tok, "api": api, "dados": r}, open(os.path.join(pasta, "pedido.json"), "w"))
    P = Pedido(pasta); P.api("w_status", status="producao", notas="Montando o vídeo aprovado." if r["lance"].get("aprovado") else "Assistindo ao lance e preparando a prévia.")
    b, bruto = r["bruto"][0], P.f("bruto.mp4")
    c = ["curl", "-fsSL", "--retry", "3", "-o", bruto, b["url"]] if b.get("path") else [sys.executable, os.path.join(AQUI, "baixar.py"), b["url"], bruto, "--pedido", ped, "--token", tok, "--api", api]
    if subprocess.run(c).returncode or not os.path.exists(bruto):
        P.api("w_status", status="erro", notas="Não consegui baixar o vídeo do lance. Confira se o link está aberto ou envie o arquivo."); sys.exit(2)
    dur, hdr, _ = rapido.sonda(bruto)
    if hdr:  # iPhone grava em HDR: sem converter, a imagem sai lavada
        rapido.sh("ffmpeg", "-y", "-i", bruto, "-vf", hdr.rstrip(","), "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-c:a", "aac", "-b:a", "192k", P.f("lance.mp4"))
    else: shutil.copy(bruto, P.f("lance.mp4"))
    shutil.copy(LOGO, P.f("goat.png"))
    L = r["lance"]; w, h = lance.tamanho(P.f("lance.mp4"))
    R = L.get("roteiro") or base(L, w, h, dur, "/api/edita" in api)  # EDITA AÍ: sem logo do canal, branco e vermelho
    json.dump(R, open(P.f("roteiro.json"), "w"), ensure_ascii=False, indent=1)
    for i, m in enumerate(L["momentos"], 1): lance.regua(P.f("lance.mp4"), min(m["t"], dur - .1), P.f(f"momento-{i}.png"))
    print(json.dumps({"destacar": L["destacar"], "titulo": L["titulo"], "nomes_e_placar": L["nomes"], "formato": L["formato"], "momentos": L["momentos"], "mudancas_pedidas": L["mudancas"], "tamanho": [w, h], "duracao": round(dur, 2), "ajustes": [a["texto"] for a in r["ajustes"]]}, ensure_ascii=False, indent=1))


def previa(P):
    R, T = lance.abre(P.f("roteiro.json")); shutil.rmtree(P.f("previa"), ignore_errors=True); os.makedirs(P.f("previa"))
    xs = [x for x in R["trechos"] if x["tipo"] == "congela"] or R["trechos"][:1]
    for i, x in enumerate(xs, 1):
        q = lance.quadro(T, x, x["_n"] - 1); q = cv2.resize(q, None, fx=2 / 3, fy=2 / 3, interpolation=cv2.INTER_AREA)
        cv2.imwrite(P.f("previa", f"{i:02d}.jpg"), q, [1, 88]); print(P.f("previa", f"{i:02d}.jpg"))


def enviar(P, notas):
    fs = sorted(os.listdir(P.f("previa"))) if os.path.isdir(P.f("previa")) else []
    if not fs: sys.exit("rode a previa antes")
    if os.path.getmtime(P.f("previa", fs[0])) < os.path.getmtime(P.f("roteiro.json")): sys.exit("o roteiro mudou depois da prévia: rode a previa de novo")
    n = P.p["lance"]["rodada"]; R = json.load(open(P.f("roteiro.json")))
    P.api("w_lance", roteiro=R, resumo=resumo(R), previas=[P.sobe(P.f("previa", f), f"lance-previa-{n}-{f}", "image/jpeg") for f in fs], notas=notas)
    print("prévia enviada: agora é com o dono. Encerre a sessão.")


def montar(P, notas):
    if not P.p["lance"].get("aprovado"): sys.exit("o dono ainda não aprovou a prévia: use enviar")
    suf = opt("--sufixo"); t = unicodedata.normalize("NFD", P.p["titulo"]).encode("ascii", "ignore").decode().lower()
    slug = (re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:50] or "analise") + (f"-{suf}" if suf else "")
    lance.montar(P.f("roteiro.json")); R, T = lance.abre(P.f("roteiro.json")); mp4 = R["saida"]
    if os.path.getsize(mp4) > 45 * 2**20:
        dur = rapido.sonda(mp4)[0]; k = int(45 * 8 * 2**20 / dur / 1000 - 192)
        rapido.sh("ffmpeg", "-y", "-i", mp4, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{int(k * .95)}k", "-maxrate", f"{k}k", "-bufsize", f"{k}k", "-c:a", "copy", "-movflags", "+faststart", P.f("menor.mp4")); mp4 = P.f("menor.mp4")
    rapido.proxy(mp4, P.f("leve.mp4"))
    x = next((x for x in R["trechos"] if x["tipo"] == "congela"), R["trechos"][0]); cv2.imwrite(P.f("capa.jpg"), lance.quadro(T, x, x["_n"] - 1), [1, 90])
    for arq, nome, tipo in ((mp4, slug + ".mp4", "video/mp4"), (P.f("leve.mp4"), f"previa-{slug}.mp4", "video/mp4"), (P.f("capa.jpg"), slug + "-capa.jpg", "image/jpeg")):
        P.api("w_entregue", path=P.sobe(arq, nome, tipo), nome=nome)
    P.api("w_status", status="pronto", notas=notas or "Análise pronta, do jeito que você aprovou."); print("entregue:", slug)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("baixar", "previa", "enviar", "montar"): sys.exit(__doc__)
    if sys.argv[1] == "baixar": baixar()
    else:
        resto = [a for i, a in enumerate(sys.argv[3:], 3) if a != "--sufixo" and sys.argv[i - 1] != "--sufixo"]
        P = Pedido(sys.argv[2]); {"previa": lambda: previa(P), "enviar": lambda: enviar(P, " ".join(resto)), "montar": lambda: montar(P, " ".join(resto))}[sys.argv[1]]()
