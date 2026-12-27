"""Decupagem de vídeo de referência: divide em planos e monta, para cada plano, início | meio | fim
(é o que mostra movimento de câmera, zoom, recorte e animação, que uma folha de quadros soltos esconde).

Uso:
  python3 decupar_ref.py ref.mp4 pasta_saida            -> planos.json, decupagem.md (ficha a preencher), planos-NN.jpg e
                                                           medidas.md (legenda, câmera, transição e batida, pelo medir_ref.py)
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


def medidas(v, saida):
    """Cortes, câmera, transição e texto medidos pelo medir_ref.py; {} se não der (a decupagem segue só com o ffmpeg)."""
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        subprocess.run(["bash", os.path.join(raiz, "setup-rea.sh")], check=True, capture_output=True, timeout=240)
        subprocess.run([os.path.join(raiz, "kits/rea/bin/python"), os.path.join(raiz, "tools/medir_ref.py"), v, saida],
                       check=True, capture_output=True, timeout=600)
        return json.load(open(os.path.join(saida, "medidas.json")))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        print("aviso: sem as medidas automáticas (" + (getattr(e, "stderr", b"") or str(e).encode()).decode(errors="ignore").strip()[-200:] + ")")
        return {}


def planos(v, minimo=0.25, marcas=None):
    d = dur(v); ts = [0.0]
    for t in cortes(v) if marcas is None else marcas:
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
    med = medidas(v, saida); mp = med.get("planos") or []
    ps = planos(v, marcas=[p["inicio"] for p in mp[1:]] if mp else None); f = fonte(22); larg = 220; linhas = []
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
          "Diferença entre início e fim = movimento (zoom, pan, giro, tremor); pessoa sobre fundo trocado = recorte. "
          "O que está como (medido) veio de `medidas.md`: confirme no olho e corrija.\n",
          "| # | tempo | enquadramento | câmera (zoom/pan/giro/tremor/estático) | recorte da pessoa | texto (fonte, tamanho, posição, animação de entrada) | elementos/gráficos | transição para o próximo | som |",
          "|---|---|---|---|---|---|---|---|---|"]
    for i, (a, b) in enumerate(ps, 1):
        j = max((k for k, p in enumerate(mp) if p["inicio"] <= a + .05), default=0)
        cam = f"{mp[j]['camera']} (medido)" if mp and mp[j]["camera"] else ""
        fim = j + 1 < len(mp) and abs(mp[j + 1]["inicio"] - b) < .1
        md.append(f"| {i} | {a:.2f}–{b:.2f} |  | {cam} |  |  |  | {mp[j + 1]['transicao'] + ' (medido)' if fim else 'mesmo plano' if mp and i < len(ps) else ''} |  |")
    md += ["\n## Assinatura do estilo (o que faz esse vídeo ser ESSE vídeo)\n- \n- \n- \n",
           "## Plano de aplicação no pedido (elemento da referência → momento do nosso vídeo)\n- \n"]
    open(os.path.join(saida, "decupagem.md"), "w").write("\n".join(md))
    print(f"{len(ps)} planos, plano médio {media:.2f} s -> {saida}" + (" (leia medidas.md)" if med else ""))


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
