"""Recorta o apresentador do fundo SOMENTE nas janelas de gancho (regra do canal: nunca o vídeo inteiro).

Uso (dentro do projeto HyperFrames):
  python3 recorte_ganchos.py assets/presenter.mp4 0-2.15 14.45-15.15 21-22.08 ...

Para cada janela gera assets/cut/gancho-NN.webm (com transparência), mede o topo da cabeça
(px no quadro original 1080x1920, para calcular o zoom que deixa a palavra inteira acima dela)
e imprime as tags <video> prontas para colar dentro de #cam-cut no index.html.
"""
import glob, os, subprocess, sys
import numpy as np

# launcher do plugin HyperFrames instalado (versão mais nova encontrada)
_plug = sorted(glob.glob(os.path.expanduser("~/.claude/plugins/cache/hyperframes/hyperframes/*/skills/hyperframes/scripts/plugin-cli.mjs")))
# sem o plugin instalado, usa a CLI do video/node_modules (npm install em video/)
HF = ["node", _plug[-1]] if _plug else [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "node_modules", ".bin", "hyperframes")]
src, wins = sys.argv[1], [tuple(map(float, w.split("-"))) for w in sys.argv[2:]]
assert wins, "informe ao menos uma janela a-b"
os.makedirs("assets/cut", exist_ok=True)


def head_top(webm, dur):
    tops = []
    for t in np.arange(0, dur, 0.25):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-c:v", "libvpx-vp9", "-ss", f"{t:.2f}", "-i", webm, "-frames:v", "1",
                              "-vf", "alphaextract,scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        if len(raw) == 270 * 480:
            rows = np.where((np.frombuffer(raw, np.uint8).reshape(480, 270)[:, 60:210] > 128).any(axis=1))[0]
            if len(rows):
                tops.append(int(rows[0]) * 4)
    return min(tops) if tops else None


tags = []
for i, (a, b) in enumerate(wins):
    seg, cut = f"assets/cut/gancho-{i:02d}.mp4", f"assets/cut/gancho-{i:02d}.webm"
    # -ss depois do -i: corte exato no quadro, para o recorte casar com o vídeo original
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ss", f"{a}", "-t", f"{b - a}", "-an",
                    "-c:v", "libx264", "-crf", "16", "-g", "30", "-pix_fmt", "yuv420p", seg], check=True)
    subprocess.run(HF + ["remove-background", seg, "-o", cut], check=True, capture_output=True)
    os.remove(seg)
    top = head_top(cut, b - a)
    # zoom máximo para a palavra (base em y≈510) ficar inteira acima da cabeça: s*top - (s-1)*1920 >= 520
    smax = 1400 / (1920 - top) if top else 1.0
    print(f"janela {a}-{b}: topo da cabeça {top}px → zoom máximo {smax:.2f}")
    tags.append(f'<video id="cut-{i:02d}" class="clip" src="{cut}" data-start="{a}" data-media-start="0" data-duration="{round(b - a, 3)}" '
                f'data-track-index="6" data-layout-allow-occlusion muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover"></video>')
print("\n".join(tags))
