"""Decupagem de vídeo de referência: divide em planos e monta, para cada plano, início | meio | fim
(é o que mostra movimento de câmera, zoom, recorte e animação, que uma folha de quadros soltos esconde).

Uso:
  python3 decupar_ref.py ref.mp4 pasta_saida            -> planos.json, decupagem.md (ficha a preencher) e planos-NN.jpg
  python3 decupar_ref.py --comparar ref.mp4 saida.mp4 comparacao.jpg
                                                        -> ref (em cima) x edição (embaixo) nos mesmos pontos relativos
"""
import json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")


def dur(v):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v]).decode())


def quadro(v, t, larg):
    f = tempfile.mktemp(suffix=".jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={larg}:-2", f], check=True)
    im = Image.open(f).convert("RGB"); os.remove(f)
    return im


def fonte(tam):
    for n in sorted(os.listdir(FONTE)) if os.path.isdir(FONTE) else []:
        if n.lower().endswith((".ttf", ".otf")):
            return ImageFont.truetype(os.path.join(FONTE, n), tam)
    return ImageFont.load_default()


def cortes(v, limiar=0.2):
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", v, "-vf", f"select='gt(scene,{limiar})',showinfo", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]


def planos(v, minimo=0.25):
    d = dur(v); ts = [0.0]
    for t in cortes(v):
        if t - ts[-1] >= minimo and d - t >= minimo:
            ts.append(t)
    ts.append(d)
    out = []
    for a, b in zip(ts, ts[1:]):  # plano longo vira pedaços de até 2,5 s: corte suave ou movimento lento não some
        n = max(1, -(-(b - a) // 2.5).__int__())
        out += [(round(a + (b - a) * k / n, 2), round(a + (b - a) * (k + 1) / n, 2)) for k in range(n)]
    return out


def decupar(v, saida):
    os.makedirs(saida, exist_ok=True)
    ps = planos(v); f = fonte(22); larg = 220; linhas = []
    for i, (a, b) in enumerate(ps, 1):
        meio, ex = (a + b) / 2, min(0.08, (b - a) / 4)
        ims = [quadro(v, t, larg) for t in (a + ex, meio, b - ex)]
        h = ims[0].height; lin = Image.new("RGB", (larg * 3 + 8 * 2 + 150, h), "#111")
        dr = ImageDraw.Draw(lin)
        dr.text((10, 10), f"#{i}", fill="#FFD318", font=f)
        dr.text((10, 40), f"{a:.2f}s", fill="white", font=f)
        dr.text((10, 70), f"{b - a:.2f}s", fill="#aaa", font=f)
        for k, im in enumerate(ims):
            lin.paste(im, (150 + k * (larg + 8), 0))
        linhas.append(lin)
    pag = 6
    for p in range(0, len(linhas), pag):
        bloco = linhas[p:p + pag]; W = bloco[0].width; H = sum(x.height + 6 for x in bloco)
        folha = Image.new("RGB", (W, H), "#000"); y = 0
        for x in bloco:
            folha.paste(x, (0, y)); y += x.height + 6
        folha.save(os.path.join(saida, f"planos-{p // pag + 1:02d}.jpg"), quality=82)
    json.dump([{"plano": i, "inicio": a, "fim": b} for i, (a, b) in enumerate(ps, 1)], open(os.path.join(saida, "planos.json"), "w"), indent=1)
    d = dur(v); media = d / len(ps)
    md = [f"# Decupagem da referência\n\nDuração {d:.1f} s · {len(ps)} planos · plano médio {media:.2f} s "
          f"({'ritmo muito rápido' if media < 1.2 else 'ritmo rápido' if media < 2.5 else 'ritmo calmo'}).\n",
          "Olhe `planos-NN.jpg` (cada linha = início | meio | fim do plano) e preencha TODAS as colunas. "
          "Diferença entre início e fim = movimento (zoom, pan, giro, tremor); pessoa sobre fundo trocado = recorte.\n",
          "| # | tempo | enquadramento | câmera (zoom/pan/giro/tremor/estático) | recorte da pessoa | texto (fonte, tamanho, posição, animação de entrada) | elementos/gráficos | transição para o próximo | som |",
          "|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {i} | {a:.2f}–{b:.2f} |  |  |  |  |  |  |  |" for i, (a, b) in enumerate(ps, 1)]
    md += ["\n## Assinatura do estilo (o que faz esse vídeo ser ESSE vídeo)\n- \n- \n- \n",
           "## Plano de aplicação no pedido (elemento da referência → momento do nosso vídeo)\n- \n"]
    open(os.path.join(saida, "decupagem.md"), "w").write("\n".join(md))
    print(f"{len(ps)} planos, plano médio {media:.2f} s -> {saida}")


def comparar(ref, ed, out, n=8):
    dr, de = dur(ref), dur(ed); larg = 180; f = fonte(18)
    rs = [quadro(ref, dr * (k + .5) / n, larg) for k in range(n)]
    es = [quadro(ed, de * (k + .5) / n, larg) for k in range(n)]
    hr = max(x.height for x in rs); he = max(x.height for x in es)
    W = n * (larg + 6) + 110; folha = Image.new("RGB", (W, hr + he + 12), "#000"); d = ImageDraw.Draw(folha)
    d.text((8, hr // 2), "REFERÊNCIA", fill="#FFD318", font=f); d.text((8, hr + 12 + he // 2), "EDIÇÃO", fill="white", font=f)
    for k in range(n):
        folha.paste(rs[k], (110 + k * (larg + 6), 0)); folha.paste(es[k], (110 + k * (larg + 6), hr + 12))
    folha.save(out, quality=85)
    print(f"comparação -> {out} (ritmo: ref {len(planos(ref))} planos em {dr:.0f}s, edição {len(planos(ed))} planos em {de:.0f}s)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--comparar"] and len(a) == 4:
        comparar(*a[1:])
    elif len(a) == 2:
        decupar(*a)
    else:
        sys.exit(__doc__)
