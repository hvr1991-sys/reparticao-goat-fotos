#!/usr/bin/env python3
"""Mede uma referência com os analisadores locais do REA Video (Apache 2.0): cortes e tipo de transição, câmera de cada
plano, textos por cima (tempo, entrada, saída, cor, contorno, caixa, posição), BPM e se o corte cai na batida.
Só local: não usa chave, não envia o vídeo e não roda a parte de adivinhar IA nem a de recriar com serviço pago.

Preparar uma vez: bash video/setup-rea.sh. O decupar_ref.py já chama esta ferramenta sozinho quando ela está pronta.
Uso:  video/kits/rea/bin/python video/tools/medir_ref.py ref.mp4 pasta_saida [--sem-texto] | --teste
      -> pasta_saida/medidas.json e medidas.md
"""
import json, logging, os, sys
from concurrent.futures import ThreadPoolExecutor

logging.disable(logging.WARNING)
from rea_video.i18n import set_lang  # noqa: E402

set_lang("en")
import cv2  # noqa: E402
from rea_video.audio import analyze_audio  # noqa: E402
from rea_video.camera_track import Track, facts, summarize  # noqa: E402
from rea_video.media import iter_frames, video_info  # noqa: E402
from rea_video.packaging import analyze  # noqa: E402
from rea_video.shots import build_track, detect_shots  # noqa: E402

TRANS = {"cut": "corte seco", "jump": "corte seco no mesmo assunto", "start": "—", "fade": "escurece/clareia", "dissolve": "dissolve",
         "flash": "clarão", "blur": "desfoque", "wipe": "cortina", "slide": "empurra", "whip": "chicote", "zoom": "zoom", "iris": "íris"}
CAM = {"static": "parada", "push_in": "aproxima", "pull_out": "afasta", "pan_left": "gira p/ esquerda", "pan_right": "gira p/ direita",
       "tilt_up": "sobe", "tilt_down": "desce", "handheld": "na mão, tremida"}
ENTRA = {"cut": "seco", "pop": "salta (escala)", "fade": "fade", "slide": "desliza", "reveal": "letra a letra"}
TIPO = {"subtitle": "legenda", "huazi": "texto de destaque", "title": "título", "label": "etiqueta", "counter": "contador"}
COR = {"black": "preto", "white": "branco", "grey": "cinza", "red": "vermelho", "brown": "marrom", "orange": "laranja", "yellow": "amarelo",
       "green": "verde", "cyan": "ciano", "blue": "azul", "purple": "roxo", "pink": "rosa"}


def vale(c):
    """Placa, camisa e telão também são lidos: fica só o que tem cara de texto posto na edição."""
    if c["kind"] not in TIPO or len(c["text"].strip()) < 2:
        return False
    # o que está no cenário anda com a câmera ou dura pouco; o que foi posto na edição fica parado e dá tempo de ler
    return c["kind"] == "subtitle" or (c.get("conf", 1) >= .85 and c["t1"] - c["t0"] >= 1 and c.get("drift", 0) <= .04)


def juntar(ts):
    """Marca fixa (logo, @) é lida de novo a cada corte: vira uma linha só."""
    out = []
    for t in ts:
        a = next((o for o in out if t["tipo"] != "legenda" and o["texto"] == t["texto"] and abs(o["x"] - t["x"]) + abs(o["y"] - t["y"]) < .1), None)
        if a:
            a["t1"], a["vezes"] = max(a["t1"], t["t1"]), a.get("vezes", 1) + 1
        else:
            out.append(t)
    return out


def texto(c):
    s, (x, y, w, h) = c.get("style") or {}, c["bbox"]
    cor = lambda k: f"{COR.get(s.get(k + '_name'), s.get(k + '_name'))}"
    est = [f"{cor('fill')} {s.get('fill', '')}".strip()] if s.get("fill_name") else []
    if s.get("stroke_name"):
        est.append("contorno " + cor("stroke"))
    if s.get("box"):
        est.append("caixa " + cor("box"))
    if s.get("gradient"):
        est.append("degradê")
    return {"t0": round(c["t0"], 2), "t1": round(c["t1"], 2), "tipo": TIPO[c["kind"]], "texto": c["text"], "estilo": ", ".join(est),
            "entra": ENTRA.get((c.get("anim_in") or {}).get("kind"), "?"), "x": round(x + w / 2, 2), "y": round(y + h / 2, 2),
            "altura": round(c["line_h"], 3), "linhas": c.get("n_lines", 1)}


def cameras(v, info, planos):
    """O caminho da câmera de cada plano, numa leitura só do vídeo."""
    trilhos, k = [Track() for _ in planos], 0
    for q, bgr in enumerate(iter_frames(v, info, 480)):
        while k < len(planos) and q >= planos[k].end_frame:
            k += 1
        if k == len(planos):
            break
        trilhos[k].add(planos[k].t(q), cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY))
    return [facts({"camera_track": c}) if (c := summarize(t.steps)) else {} for t in trilhos]


def medir(v, com_texto=True):
    info = video_info(v)
    trilha = build_track(v, info); planos = detect_shots(trilha); cortes = [s.start for s in planos[1:]]
    with ThreadPoolExecutor(3) as ex:
        fc = ex.submit(cameras, v, info, planos)
        fa = ex.submit(analyze_audio, v, cortes) if info.has_audio else None
        pack = analyze(v, info, cortes) if com_texto else {"text_cues": []}
        cams, som = fc.result(), fa.result() if fa else {}
    out = []
    for i, s in enumerate(planos, 1):
        f = cams[i - 1]
        d = s.to_dict(); tr = d.get("transition") or {}
        cam, z = CAM.get(f.get("camera_traj"), ""), f.get("net_zoom_pct") or 0
        if cam in ("aproxima", "afasta"):  # sinal trocado = foi e voltou (soco de zoom, transição com escala)
            cam = "zoom que vai e volta" if (z > 0) != (cam == "aproxima") and abs(z) > 3 else f"{cam} {abs(z):.0f}%" if abs(z) >= 1 else cam
        out.append({"plano": i, "inicio": d["start"], "fim": d["end"], "camera": cam,
                    "transicao": TRANS.get(d["transition_in"], d["transition_in"]), "transicao_s": tr.get("duration", 0)})
    mus = som.get("music") or {}
    return {"duracao": round(info.duration, 2), "planos": out, "textos": juntar([texto(c) for c in sorted(pack["text_cues"], key=lambda c: c["t0"]) if vale(c)]),
            "som": {"voz": bool((som.get("voice") or {}).get("present")), "musica": bool(mus.get("present")), "bpm": som.get("tempo_bpm"),
                    "corte_na_batida": som.get("cuts_on_beat_ratio"), "acaso": som.get("cuts_on_beat_chance"), "montado_na_batida": bool(som.get("beat_synced_edit"))}}


def legenda(m):
    """A legenda da referência em uma linha, para copiar no projeto."""
    ls = [t for t in m["textos"] if t["tipo"] == "legenda"]
    meio = lambda k: sorted(t[k] for t in ls)[len(ls) // 2]
    ls = [t for t in ls if abs(t["y"] - meio("y")) < .05] if ls else []
    if len(ls) < 5:
        return ""
    comum = lambda v: max(set(v), key=v.count)
    pal = sorted(len(t["texto"].split()) for t in ls)[len(ls) // 2]
    est = comum([", ".join(e for e in t["estilo"].split(", ") if not e.startswith("caixa")) or "?" for t in ls])
    if sum("caixa" in t["estilo"] for t in ls) > len(ls) / 2:
        est += ", com caixa"
    return (f"- Legenda: {est}; {pal} palavra(s) por vez; centro em y {meio('y')}; altura da linha {meio('altura'):.1%} do quadro; "
            f"entra {comum([t['entra'] for t in ls if t['entra'] != '?'] or ['?'])}; cada uma fica {sorted(t['t1'] - t['t0'] for t in ls)[len(ls) // 2]:.1f} s")


def teste():
    c = lambda txt, t0, t1, tipo="label", drift=0., conf=1.: {"text": txt, "t0": t0, "t1": t1, "kind": tipo, "drift": drift, "conf": conf,
                                                             "bbox": [.1, .1, .2, .05], "line_h": .05}
    assert vale(c("oi gente", 0, .3, "subtitle")) and vale(c("@canal", 0, 5))
    assert not vale(c("PLACA", 0, 5, drift=.1)) and not vale(c("BORRÃO", 0, 5, conf=.5)) and not vale(c("CAMISA", 0, 3, "scene"))
    j = juntar([texto(c("@canal", 0, 5)), texto(c("@canal", 6, 9)), texto(c("oi gente", 0, 1, "subtitle")), texto(c("oi gente", 2, 3, "subtitle"))])
    assert [(t["t0"], t["t1"]) for t in j] == [(0, 9), (0, 1), (2, 3)]
    print("ok")


def resumo(m):
    s, n = m["som"], len(m["planos"])
    l = ["# Medidas da referência (automáticas)\n",
         "Confira olhando as `planos-NN.jpg`: tempo de corte, transição e legenda saem bem (o texto lido pode vir com letra trocada); câmera é estimativa.\n",
         f"- {m['duracao']:.1f} s · {n} planos · {(n - 1) / m['duracao'] * 60:.0f} cortes por minuto",
         f"- Som: {'voz' if s['voz'] else 'sem voz clara'}, {'música' if s['musica'] else 'sem música clara'}" + (f", {s['bpm']:.0f} BPM" if s["bpm"] else "")
         + (f"; {'montado na batida' if s['montado_na_batida'] else 'cortes não seguem a batida'} ({s['corte_na_batida']:.0%} dos cortes, por acaso seriam {s['acaso']:.0%})"
            if s["corte_na_batida"] is not None and s["acaso"] is not None else ""),
         legenda(m),
         "\n| # | tempo | câmera | entra por |", "|---|---|---|---|"]
    for p in m["planos"]:
        l.append(f"| {p['plano']} | {p['inicio']:.2f}–{p['fim']:.2f} | {p['camera'] or 'não deu para medir'} | {p['transicao']}" + (f" ({p['transicao_s']:.2f} s)" if p["transicao_s"] else "") + " |")
    if m["textos"]:
        l += ["\n## Textos por cima\nPosição = centro (0–1); altura = da linha, em fração da altura do quadro.\n", "| tempo | tipo | texto | estilo | entra | x, y | altura |", "|---|---|---|---|---|---|---|"]
        l += [f"| {t['t0']:.2f}–{t['t1']:.2f} | {t['tipo']} | {t['texto'].replace('|', '/').replace(chr(10), ' ⏎ ')} | {t['estilo']} | {t['entra']} | {t['x']}, {t['y']} | {t['altura']} |" for t in m["textos"]]
    return "\n".join(x for x in l if x) + "\n"


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        sys.exit(teste())
    a = [x for x in sys.argv[1:] if x != "--sem-texto"]
    if len(a) != 2:
        sys.exit(__doc__)
    m = medir(a[0], "--sem-texto" not in sys.argv)
    os.makedirs(a[1], exist_ok=True)
    json.dump(m, open(os.path.join(a[1], "medidas.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(a[1], "medidas.md"), "w").write(resumo(m))
    print(f"{len(m['planos'])} planos, {len(m['textos'])} textos -> {a[1]}/medidas.md")
