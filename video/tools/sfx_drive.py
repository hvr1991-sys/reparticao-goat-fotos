#!/usr/bin/env python3
"""Baixa o banco de efeitos sonoros do dono (pacote EditorPro, pasta do Google Drive) para video/kits/sfx/.

Os arquivos ficam fora do git (pacote pago: usar nos vídeos, nunca redistribuir os sons avulsos).
O catálogo com nome, categoria e duração fica em video/sfx-catalogo.tsv (este sim no git).

  python3 video/tools/sfx_drive.py            # baixa o que falta (rápido nas próximas vezes)
  python3 video/tools/sfx_drive.py --catalogo # baixa e regrava o catálogo
"""
import concurrent.futures as cf, os, subprocess, sys, urllib.request

PASTA = "https://drive.google.com/drive/folders/14S7EfFrGfVig5jGzVB-qs3qifXf22fwK"
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST, CAT = os.path.join(RAIZ, "kits", "sfx"), os.path.join(RAIZ, "sfx-catalogo.tsv")


def lista():
    try:
        import gdown
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gdown"], check=True)
        import gdown
    # só lista: o download do gdown usa um host que o proxy da nuvem bloqueia
    return [(f.id, f.path) for f in gdown.download_folder(PASTA, skip_download=True, quiet=True)]


def baixar(item):
    fid, rel = item
    alvo = os.path.join(DEST, rel)
    if os.path.exists(alvo) and os.path.getsize(alvo) > 0:
        return 0
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    url = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    with urllib.request.urlopen(url, timeout=120) as r:
        dados = r.read()
    if dados[:15].lower().startswith((b"<!doctype", b"<html")):
        raise RuntimeError(f"o Drive não liberou {rel}")
    with open(alvo + ".part", "wb") as f:
        f.write(dados)
    os.replace(alvo + ".part", alvo)
    return 1


def duracao(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main():
    itens = lista()
    with cf.ThreadPoolExecutor(8) as ex:
        novos = sum(ex.map(baixar, itens))
    print(f"{len(itens)} efeitos em {DEST} ({novos} baixados agora)")
    if "--catalogo" in sys.argv or not os.path.exists(CAT):
        linhas = ["categoria\tnome\tsegundos\tarquivo"]
        for _, rel in sorted(itens, key=lambda i: i[1].lower()):
            cat, nome = rel.split("/")[0], os.path.splitext(os.path.basename(rel))[0].replace("_byEditorPro", "").strip()
            linhas.append(f"{cat.replace('SFX ', '').replace(' PRO', '')}\t{nome}\t{duracao(os.path.join(DEST, rel)):.2f}\t{rel}")
        open(CAT, "w").write("\n".join(linhas) + "\n")
        print("catálogo:", CAT)


if __name__ == "__main__":
    main()
