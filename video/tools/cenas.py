#!/usr/bin/env python3
"""Encontra cada corte de um vídeo (PySceneDetect) e mede o ritmo da edição.
Uso: python3 video/tools/cenas.py VIDEO [--saida pasta] [--limiar 27] [--folha]
Gera cenas.json (início, fim e duração de cada plano, cortes por segundo, plano médio) e, com --folha,
folha.jpg com o primeiro quadro de cada plano. Serve para:
- estudar o ritmo de uma referência ("quantos cortes por segundo esse vídeo tem?");
- achar os trechos de um vídeo longo (aba Cortes do vídeo longo) e os pontos de corte naturais."""
import argparse, json, os, subprocess, sys
from scenedetect import open_video, SceneManager
from scenedetect.detectors import ContentDetector

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--saida", default="cenas")
ap.add_argument("--limiar", type=float, default=27.0, help="menor = mais sensível")
ap.add_argument("--folha", action="store_true")
a = ap.parse_args()
os.makedirs(a.saida, exist_ok=True)
v = open_video(a.video)
sm = SceneManager(); sm.add_detector(ContentDetector(threshold=a.limiar, min_scene_len=8))
sm.detect_scenes(v, show_progress=False)
lst = sm.get_scene_list()
dur = v.duration.seconds
if not lst:
    lst_s = [(0.0, dur)]
else:
    lst_s = [(s.seconds, e.seconds) for s, e in lst]
planos = [{"n": i + 1, "inicio": round(s, 3), "fim": round(e, 3), "duracao": round(e - s, 3)} for i, (s, e) in enumerate(lst_s)]
cortes = max(0, len(planos) - 1)
res = {"video": os.path.basename(a.video), "duracao": round(dur, 3), "planos": len(planos), "cortes": cortes,
       "cortes_por_segundo": round(cortes / dur, 3) if dur else 0,
       "plano_medio_s": round(sum(p["duracao"] for p in planos) / len(planos), 3), "lista": planos}
json.dump(res, open(os.path.join(a.saida, "cenas.json"), "w"), ensure_ascii=False, indent=1)
print(f"{res['planos']} planos, {res['cortes']} cortes, {res['cortes_por_segundo']} cortes/s, plano médio {res['plano_medio_s']} s")
if a.folha:
    fr = []
    for p in planos[:48]:
        f = os.path.join(a.saida, f"p{p['n']:03d}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(p["inicio"] + 0.05), "-i", a.video, "-frames:v", "1", "-vf", "scale=-2:320", f], check=True)
        fr.append(f)
    cols = 8; rows = (len(fr) + cols - 1) // cols
    ins = sum((["-i", f] for f in fr), [])
    pads = "".join(f"[{i}:v]scale=180:320:force_original_aspect_ratio=decrease,pad=180:320:(ow-iw)/2:(oh-ih)/2[f{i}];" for i in range(len(fr)))
    lay = "|".join(f"{(i % cols) * 180}_{(i // cols) * 320}" for i in range(len(fr)))
    xs = "".join(f"[f{i}]" for i in range(len(fr)))
    filt = pads + (f"{xs}xstack=inputs={len(fr)}:layout={lay}:fill=black" if len(fr) > 1 else "[f0]null")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", filt, "-frames:v", "1", os.path.join(a.saida, "folha.jpg")], check=True)
    for f in fr: os.remove(f)
    print("folha:", os.path.join(a.saida, "folha.jpg"))
