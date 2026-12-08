"""Baixa o vídeo bruto de um link do pedido: Google Drive (gdown), Instagram/outros sites (yt-dlp) ou link direto.
Uso: python3 baixar.py <url> [saida.mp4]
Sai com código 2 e uma mensagem em português simples quando o site não libera o vídeo (para o w_status "erro")."""
import os, re, subprocess, sys, time


def tipo(url):
    if re.search(r"drive\.google\.com|docs\.google\.com", url):
        return "drive"
    if re.search(r"[/.]instagram\.com/", url) or "instagr.am/" in url:
        return "instagram"
    return "direto" if re.search(r"\.(mp4|mov|m4v|webm)(\?|$)", url, re.I) else "site"


def falha(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def main():
    url, saida = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "bruto.mp4")
    t = tipo(url)
    if t == "drive":
        # Link direto do drive.usercontent (o gdown 6 não aceita --fuzzy e o host para onde ele redireciona é bloqueado aqui)
        m = re.search(r"/d/([\w-]+)|[?&]id=([\w-]+)", url)
        if m:
            fid = m.group(1) or m.group(2)
            subprocess.run(["curl", "-fsSL", "-o", saida, f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"])
            if os.path.exists(saida):
                with open(saida, "rb") as f:
                    html = f.read(64).lstrip().lower().startswith(b"<")
                if html:  # devolveu página HTML (sem acesso)
                    os.remove(saida)
        if not os.path.exists(saida):
            subprocess.run(["gdown", url, "-O", saida])
        if not os.path.exists(saida) or os.path.getsize(saida) < 10000:
            falha('O Drive não liberou o vídeo: deixe o link como "qualquer pessoa com o link".')
    elif t == "direto":
        if subprocess.run(["curl", "-fsSL", "-o", saida, url]).returncode:
            falha("Não deu para baixar o vídeo desse link.")
    else:  # Instagram (post, reel) e outros sites que o yt-dlp conhece: melhor vídeo + áudio, em MP4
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
    main()
