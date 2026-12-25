"""Baixa o vídeo bruto de um link do pedido: Google Drive (gdown), Instagram, X/Twitter e outros sites (yt-dlp) ou link direto.
Uso: python3 baixar.py <url> [saida.mp4] [--pedido ID --token TOKEN --api URL]
Instagram: o ambiente não alcança os servidores de mídia dele (o nome muda a cada vídeo), então, com --pedido/--token/--api
(os do pedido do painel), o yt-dlp só lê o post e a função goat-video (ação w_buscar) busca o arquivo e guarda no armazenamento do painel.
Sai com código 2 e uma mensagem em português simples quando o site não libera o vídeo (para o w_status "erro")."""
import json, os, re, subprocess, sys, time, urllib.request


def tipo(url):
    if re.search(r"drive\.google\.com|docs\.google\.com", url):
        return "drive"
    if re.search(r"[/.]instagram\.com/", url) or "instagr.am/" in url:
        return "instagram"
    if re.search(r"(^|[/.])(x|twitter)\.com/", url) or "//t.co/" in url:
        return "x"
    return "direto" if re.search(r"\.(mp4|mov|m4v|webm)(\?|$)", url, re.I) else "site"


def opt(nome):
    return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else os.environ.get("GOAT_" + nome[2:].upper())


def via_funcao(url, saida, api, pedido, token, acao="w_buscar", campo="pedido"):
    """Instagram: metadados pelo yt-dlp (www.instagram.com é liberado); os bytes vêm pela função do painel."""
    for espera in (0, 30, 90):  # "muitas requisições": o Instagram costuma liberar depois de uma pausa
        time.sleep(espera)
        r = subprocess.run(["yt-dlp", "--no-playlist", "-J", url], capture_output=True, text=True)
        if not r.returncode:
            break
    else:
        print(r.stderr[-1500:], file=sys.stderr)
        return False
    info = json.loads(r.stdout)
    partes = []
    for i, f in enumerate(info.get("requested_formats") or [info]):  # vídeo e áudio separados (ou um só)
        req = urllib.request.Request(api, json.dumps({"acao": acao, campo: pedido, "token": token, "url": f["url"],
                                                      "nome": f"{i}.{f.get('ext') or 'mp4'}"}).encode(), {"Content-Type": "application/json"})
        try:
            resp = json.load(urllib.request.urlopen(req, timeout=300))
        except urllib.error.HTTPError as e:
            print(e.read().decode()[-500:], file=sys.stderr)
            return False
        parte = f"{saida}.parte{i}.{f.get('ext') or 'mp4'}"
        if subprocess.run(["curl", "-fsSL", "-o", parte, resp["url"]]).returncode:
            return False
        partes.append(parte)
    ent = sum((["-i", x] for x in partes), [])
    mapa = sum((["-map", str(i)] for i in range(len(partes))), [])
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, *mapa, "-c", "copy", "-movflags", "+faststart", saida])
    for x in partes:
        os.remove(x)
    return not r.returncode and os.path.exists(saida)


def falha(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def main():
    pos = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and not sys.argv[i - 1].startswith("--")]
    url, saida = pos[0], (pos[1] if len(pos) > 1 else "bruto.mp4")
    t = tipo(url)
    api, pedido, token = opt("--api"), opt("--pedido"), opt("--token")
    if t == "drive":
        # direto pelo drive.usercontent.google.com (liberado na rede); o gdown às vezes é redirecionado para
        # *.googleusercontent.com, que a rede do ambiente bloqueia: fica só como segunda tentativa
        did = re.search(r"/file/d/([\w-]{10,})|[?&]id=([\w-]{10,})", url)
        did = did and (did.group(1) or did.group(2))
        ok = did and not subprocess.run(["curl", "-fsSL", "--retry", "4", "-o", saida,
                                         f"https://drive.usercontent.google.com/download?id={did}&export=download&confirm=t"]).returncode
        if ok and open(saida, "rb").read(512).lstrip()[:1] == b"<":  # página HTML (sem permissão) em vez do vídeo
            ok = False
        if not ok:
            r = subprocess.run(["gdown", "--fuzzy", url, "-O", saida])
            ok = not r.returncode
        if not ok or not os.path.exists(saida):
            falha('O Drive não liberou o vídeo: deixe o link como "qualquer pessoa com o link".')
    elif t == "direto":
        if subprocess.run(["curl", "-fsSL", "-o", saida, url]).returncode:
            falha("Não deu para baixar o vídeo desse link.")
    elif t == "instagram" and api and pedido and token:
        if not via_funcao(url, saida, api, pedido, token):
            falha("O Instagram não liberou o download desse vídeo (post privado, apagado ou bloqueio do Instagram). "
                  "Baixe o vídeo no celular e envie o arquivo pelo painel, ou suba no Drive e cole o link.")
    else:  # X/Twitter, Instagram sem os dados do pedido e outros sites que o yt-dlp conhece: melhor vídeo + áudio, em MP4
        base = saida.rsplit(".", 1)[0]
        for tentativa in range(3):  # o Instagram às vezes nega sem login ("empty media response") e libera na seguinte
            r = subprocess.run(["yt-dlp", "--no-playlist", "--no-progress", "-f", "bv*+ba/b", "--merge-output-format", "mp4",
                                "-o", base + ".%(ext)s", url], capture_output=True, text=True)
            feito = next((base + e for e in (".mp4", ".mkv", ".webm", ".mov") if os.path.exists(base + e)), None)
            if feito and not r.returncode:
                break
            time.sleep(15)
        if r.returncode or not feito:
            print(r.stderr[-1500:], file=sys.stderr)
            if t == "x":
                falha("O X não liberou esse vídeo (post apagado, conta privada ou só para maiores). Envie o arquivo pelo painel.")
            if t == "instagram":
                falha("O Instagram não liberou o download desse vídeo (post privado, apagado ou bloqueio do Instagram). "
                      "Baixe o vídeo no celular e envie o arquivo pelo painel, ou suba no Drive e cole o link.")
            falha("Não deu para baixar o vídeo desse site. Envie o arquivo pelo painel ou um link do Drive.")
        if feito != saida:
            os.replace(feito, saida)
    print(f"{saida} ({os.path.getsize(saida) / 2**20:.1f} MB, {t})")


if __name__ == "__main__":
    assert tipo("https://www.instagram.com/reel/ABC123/?igsh=x") == tipo("https://instagram.com/p/x/") == "instagram" and tipo("https://drive.google.com/file/d/x/view") == "drive"
    assert tipo("https://x.supabase.co/storage/v1/object/sign/a/b.mp4?token=1") == "direto" and tipo("https://youtu.be/x") == "site"
    assert tipo("https://x.com/a/status/1") == tipo("https://twitter.com/a/status/1") == "x" and tipo("https://www.box.com/v.mp4") == "direto"
    main()
