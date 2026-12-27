#!/usr/bin/env python3
"""Mede o ritmo de um vídeo pronto e acusa o que o deixa parado ou com cara de IA; com --ref, compara com a referência.
Adaptado de cli/lib/qa.js do huashu-motion (MIT, licença em video/licencas/huashu-motion.txt).

Uso:
  python3 ritmo.py final.mp4                  -> abertura parada, trecho morto, quadro que pisca, 1º quadro vazio, cortes
  python3 ritmo.py final.mp4 --ref ref.mp4    -> o mesmo, mais cortes por minuto e movimento lado a lado com a referência
  python3 ritmo.py --teste                    -> confere a própria ferramenta
Sai com código 1 quando há algo a corrigir (✗). Pausa de propósito (cartela final, leitura) pode ficar: explique na nota.
"""
import json, os, subprocess, sys, tempfile
import numpy as np

L, A = 96, 54


def ler(v):
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                                   "-of", "json", v], capture_output=True, text=True, check=True).stdout)["streams"][0]
    n, d = map(int, s["avg_frame_rate"].split("/")); fps = n / d
    cru = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={L}:{A},format=gray", "-fps_mode", "passthrough",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    f = np.frombuffer(cru, np.uint8).reshape(-1, A, L).astype(np.int16)
    if len(f) < 2:
        sys.exit(f"erro: {v} não tem quadros suficientes para medir")
    return f, fps


def medir(v):
    f, fps = ler(v); n = len(f); dur = n / fps
    dif = lambda a, b: float(np.abs(a - b).mean())
    d = [dif(f[i + 1], f[i]) for i in range(n - 1)]
    t = lambda i: round(i / fps, 2)
    piscas = [t(i) for i in range(1, n - 1)
              if d[i - 1] > 6 and d[i] > 6 and dif(f[i - 1], f[i + 1]) < min(d[i - 1], d[i]) / 3]
    cortes = []
    for i in range(len(d)):
        viz = d[max(0, i - 6):i] + d[i + 1:i + 7]
        if d[i] > 14 and d[i] > 4 * ((sorted(viz)[len(viz) // 2] if viz else 0) + 1) and all(abs(p - t(i + 1)) >= .05 for p in piscas):
            if not cortes or t(i + 1) - cortes[-1] > .15:  # transição de vários quadros conta como um corte só
                cortes.append(t(i + 1))
    parados, ini = [], None
    for i, x in enumerate(d + [99]):
        if x < .25:
            ini = i if ini is None else ini
        elif ini is not None:
            if (i - ini) / fps >= 1:
                parados.append((t(ini), t(i)))
            ini = None
    seg = [round(float(np.mean(x)), 1) for s in range(int(np.ceil(len(d) / fps))) if (x := d[round(s * fps):round((s + 1) * fps)])]
    q = f[0]; claro = float((np.abs(q - np.median(q)) > 16).mean()); borda = float((np.abs(np.diff(q, axis=1)) > 20).mean())
    return {"dur": dur, "piscas": piscas, "cortes": cortes, "parados": parados, "seg": seg, "media": float(np.mean(seg)),
            "variacao": float(np.std(seg) / (np.mean(seg) + 1e-6)), "pico5": max(seg[:5]), "vazio0": claro < .03 and borda < .012,
            "cpm": len(cortes) / dur * 60}


def problemas(m):
    """Limites medidos pelo huashu-motion em 15 filmes aprovados: pico de 2 a 24 nos 5 s iniciais e média de 0,85 a 5,8."""
    p = []
    longo = [x for x in m["parados"] if x[1] - x[0] > 2]
    if longo:
        p.append("parado mais de 2 s em " + ", ".join(f"{a}–{b}s" for a, b in longo) + ": só vale em cartela final ou leitura")
    if m["dur"] >= 6 and (m["pico5"] < 1.5 or any(a < 5 and b - a >= 1.5 for a, b in m["parados"])):
        p.append(f"abertura parada (movimento máximo {m['pico5']} nos 5 s iniciais): abra com o assunto já em movimento")
    if m["dur"] >= 6 and m["media"] < .6 and m["cpm"] < 3:
        p.append("o vídeo quase não se mexe: parece slide. Corte, mude o tamanho do plano, ponha uma sequência rápida")
    if m["vazio0"]:
        p.append("primeiro quadro quase vazio: é ele que aparece antes de o vídeo tocar")
    return p


def relatar(v, ref=None):
    m = medir(v); p = problemas(m)
    print(f"{os.path.basename(v)}  {m['dur']:.1f} s · {len(m['cortes'])} cortes ({m['cpm']:.0f}/min) · movimento médio {m['media']:.1f} · variação {m['variacao']:.2f}"
          + (" (muito igual do começo ao fim: alterne trechos rápidos e calmos)" if m["variacao"] < .35 else ""))
    print("movimento por segundo: " + " ".join(map(str, m["seg"])))
    if m["parados"]:
        print("parado 1 s ou mais: " + ", ".join(f"{a}–{b}s" for a, b in m["parados"]))
    if m["piscas"]:
        print("quadro único diferente dos vizinhos aos " + ", ".join(f"{x}s" for x in m["piscas"][:12]) + ": clarão de gancho pode ficar; elemento piscando, corrija")
    if ref:
        r = medir(ref)
        print(f"\n{'':20}{'referência':>12}{'edição':>10}")
        for nome, k in (("cortes por minuto", "cpm"), ("movimento médio", "media"), ("pico nos 5 s iniciais", "pico5"), ("variação", "variacao")):
            print(f"{nome:22}{r[k]:>10.1f}{m[k]:>10.1f}")
        if r["cpm"] > 1 and not .7 <= m["cpm"] / r["cpm"] <= 1.3:
            p.append(f"cortes por minuto fora de ±30% da referência ({m['cpm']:.0f} contra {r['cpm']:.0f})")
        if r["media"] > 1 and m["media"] < .5 * r["media"]:
            p.append(f"menos da metade do movimento da referência ({m['media']:.1f} contra {r['media']:.1f}): faltou câmera, zoom ou elemento em cena")
    print("\n" + ("\n".join("✗ " + x for x in p) if p else "✓ nada a corrigir no ritmo"))
    return 1 if p else 0


def teste():
    with tempfile.TemporaryDirectory() as tmp:
        def gera(nome, filtro):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", filtro, "-pix_fmt", "yuv420p", f"{tmp}/{nome}.mp4"], check=True)
            return medir(f"{tmp}/{nome}.mp4")
        slide = problemas(gera("slide", "smptebars=s=320x568:d=8:r=30"))
        assert any("abertura" in x for x in slide) and any("slide" in x for x in slide) and any("parado" in x for x in slide), slide
        assert any("vazio" in x for x in problemas(gera("preto", "color=black:s=320x568:d=7:r=30")))
        # tela que inverte só no quadro 60 = piscada; inverte de vez no 120 = corte
        m = gera("pisca", "smptebars=s=320x568:d=6:r=30,negate=enable='eq(n,60)+gte(n,120)'")
        assert m["piscas"] == [2.0] and m["cortes"] == [4.0], m
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--teste"]:
        teste()
    elif len(a) == 1 or (len(a) == 3 and a[1] == "--ref"):
        sys.exit(relatar(a[0], a[2] if len(a) == 3 else None))
    else:
        sys.exit(__doc__)
