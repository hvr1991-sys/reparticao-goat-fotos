"""Prévia do Instagram para o painel Estúdio (sessão aberta com "PRÉVIA do Instagram" no payload): só baixa o vídeo e entrega.
Uso: python3 previa.py --previa ID --token TOKEN --api URL --url LINK_DO_INSTAGRAM
O arquivo fica em uploads/<previa>/instagram.mp4: o painel mostra na prévia e usa como vídeo bruto do pedido."""
import json, os, subprocess, sys, tempfile, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from baixar import via_funcao


def opt(nome):
    return sys.argv[sys.argv.index(nome) + 1]


def post(api, dados):
    req = urllib.request.Request(api, json.dumps(dados).encode(), {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def main():
    previa, token, api, url = opt("--previa"), opt("--token"), opt("--api"), opt("--url")
    base = {"previa": previa, "token": token}
    saida = os.path.join(tempfile.mkdtemp(), "instagram.mp4")
    ok = via_funcao(url, saida, api, previa, token, acao="wp_buscar", campo="previa")
    if ok and os.path.getsize(saida) > 49 * 2**20:
        ok, erro = False, "Vídeo maior que 49 MB: escolha o arquivo do aparelho."
    else:
        erro = "O Instagram não liberou esse vídeo (post privado, apagado ou bloqueio do Instagram). Escolha o arquivo do aparelho."
    if ok:
        up = post(api, {**base, "acao": "wp_upload"})
        ok = not subprocess.run(["curl", "-fsS", "-X", "PUT", up["signedUrl"], "-H", "Content-Type: video/mp4", "--data-binary", "@" + saida]).returncode
        erro = erro if ok else "Não deu para guardar o vídeo da prévia."
    post(api, {**base, "acao": "wp_fim", "ok": ok, "erro": erro})
    print("prévia pronta" if ok else "prévia com erro: " + erro)
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
