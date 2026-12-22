"""Monta a linha do tempo do painel (edição completa ou rápida): pedaços de um ou mais vídeos brutos, na ordem e na
velocidade marcadas pelo dono, num MP4/MKV só em SDR (tamanho e taxa do 1º vídeo, emendas com fade curtinho no áudio).
Uso: python3 video/tools/montar.py linha.json bruto1.mp4 [bruto2.mp4 …] -o montado.mkv
linha.json = campo `linha` do pedido (ou a `tarja`): {fontes:[{nome,ref,dur}], seq:[{f,a,b,vel}], marcas, camadas}.
Passe os brutos na ordem de `fontes` (ref = link ou nome do arquivo no bruto do pedido; dur confere o arquivo)."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rapido import montar  # noqa: E402

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    saida = a[a.index("-o") + 1] if "-o" in a else "montado.mkv"
    a = [x for i, x in enumerate(a) if x != "-o" and (i == 0 or a[i - 1] != "-o")]
    linha = json.load(open(a[0], encoding="utf-8"))
    brutos = [os.path.abspath(x) for x in a[1:]]
    if len(brutos) != len(linha.get("fontes") or []):
        sys.exit(f"A linha do tempo usa {len(linha.get('fontes') or [])} vídeo(s): passe os brutos nessa ordem.")
    print(montar(brutos, linha["seq"], linha.get("fontes"), os.path.abspath(saida)))
