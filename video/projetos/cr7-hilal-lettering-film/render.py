#!/usr/bin/env python3
"""Letreiro com fundo transparente -> MOV ProRes 4444 (alfa reto), sem som, com desfoque de movimento.
Uso: python3 render.py saida.mov [--quadros 0.5,1.2 pasta]   (30 qps; subquadros só onde há movimento rápido)"""
import io, os, subprocess, sys
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); DUR, OBT = 6, 0.5
QPS = os.environ.get('QPS', '30')  # QPS=24000/1001 para casar com o vídeo de baixo
FPS = float(Fraction(QPS))
def subs(i): t = i / FPS; return 12 if t < 2.07 or 5.1 <= t < 5.94 else 2  # trechos rápidos pedem mais subquadros
JS = r"""
const { chromium } = require('playwright'); const [,, url, dir, ...ts] = process.argv;
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
await p.goto(url); await p.evaluate(() => document.fonts.load('700 40px "Barlow Condensed"')); await p.evaluate(() => document.fonts.ready);
for (const x of ts) { const [n, t] = x.split(':'); await p.evaluate((t) => { window.__timelines.main.seek(t, false); }, +t);
await p.screenshot({ path: `${dir}/${n}.png`, omitBackground: true }); } await b.close(); })();
"""
def fotografa(a):
    d, itens = a
    subprocess.run(["node", "-e", JS.replace("process.argv", "['','',...process.argv.slice(1)]"), "file://" + AQUI + "/index.html?qps=" + str(FPS), d, *itens], check=True)
def junta(a):
    d, i = a; SUB = subs(i)
    q = [np.asarray(Image.open(f"{d}/{i:04d}_{s}.png").convert("RGBA"), np.float32) for s in range(SUB)]
    al = sum(x[..., 3:] for x in q) / SUB; pm = sum(x[..., :3] * x[..., 3:] for x in q) / SUB
    rgb = np.where(al > 0, pm / np.maximum(al, 1e-3), 11.0)
    al = np.where((rgb.max(-1, keepdims=True) < 70) & (al < 250), np.round(al / 4) * 4, al)  # degrau invisível na sombra: alfa comprime melhor
    rgb = np.where(rgb.max(-1, keepdims=True) < 70, 11.0, rgb)  # sombra em preto liso: sem ruído, arquivo menor
    Image.fromarray(np.concatenate([rgb, al], -1).clip(0, 255).round().astype(np.uint8), "RGBA").save(f"{d}/f{i:04d}.png", compress_level=1)
if __name__ == "__main__":
    if sys.argv[1] == "--quadros":
        os.makedirs(sys.argv[3], exist_ok=True); fotografa((sys.argv[3], [f"q{t}:{t}" for t in sys.argv[2].split(",")])); sys.exit()
    saida, d = sys.argv[1], sys.argv[1] + ".quadros"; os.makedirs(d, exist_ok=True)
    n, w = int(FPS * DUR), max(2, (os.cpu_count() or 4))
    itens = [f"{i:04d}_{s}:{min(DUR, (i + OBT * s / subs(i)) / FPS + 1e-4):.5f}" for i in range(n) for s in range(subs(i))]
    passo = w
    with ProcessPoolExecutor(w) as ex:
        if '--so-juntar' not in sys.argv: list(ex.map(fotografa, [(d, itens[k::passo]) for k in range(passo)]))
        list(ex.map(junta, [(d, i) for i in range(n)]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", QPS, "-i", f"{d}/f%04d.png", "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le", "-c:v", "prores_ks",
        "-profile:v", "4444", "-alpha_bits", "8", "-vendor", "apl0", "-qscale:v", "12", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", saida], check=True)
