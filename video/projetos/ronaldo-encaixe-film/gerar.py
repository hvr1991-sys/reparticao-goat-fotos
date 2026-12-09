"""Ronaldo encaixe: desafio do "encaixe" (referência: carro que passa pelo contorno desenhado na pista).

CR7 comemora (comemoração nº 11 do compilado enviado pelo dono, 15,28–16,36 s: salto do "SIU" com a camisa amarela
do Al-Nassr, corpo inteiro) e, no pouso, encaixa exatamente no contorno vermelho. Ajuste 3: uniforme amarelo do
Al-Nassr (a v2 usava o branco); a câmera acompanha o salto e para no enquadramento do contorno. O clipe repete 3 vezes, como na
referência. Ajuste 2: corpo inteiro e vídeo preenchendo a tela toda (recorte 9:16 do quadro quadrado, sem fundo
desfocado); versão com e versão sem o texto do desafio (--sem-texto).

Uso (dentro desta pasta):  python3 gerar.py [--nome saida.mp4] [--sem-texto]
Gera: build/contorno.png, build/titulo.png, build/loop.wav, saida em out/.
"""
import argparse, json, os, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, "../../.."))
os.chdir(AQUI)
os.makedirs("build", exist_ok=True); os.makedirs("out", exist_ok=True)

W, H = 1080, 1920
CLIPE = "assets/cr7-comemoracao11.mov"   # 1,08 s (27 quadros), 720x720, 25 fps (fora do git: vem do compilado)
DUR = 1.08
VOLTAS = 3
ENCAIXE = 0.96                             # quadro 24 do clipe (pouso do SIU) = contorno
# recorte 9:16 do quadro quadrado (405 de largura) → tela cheia. A câmera acompanha o corpo (x por quadro, medido
# com a máscara BiRefNet de cada quadro e suavizado) e para em x=0 no pouso, onde está o contorno.
CW = 405
CAM_X = [134, 151, 169, 180, 189, 189, 193, 196, 202, 200, 196, 199, 202, 195, 184, 168, 132, 93, 71, 49, 27, 19, 13,
         0, 0, 0, 0]
CAM_X = [min(x, 166) for x in CAM_X]        # borda direita ≤ 571: fora da marca "Qiddiya" do canto de baixo
CX = CAM_X[round(ENCAIXE * 25)]
ESC = W / CW                               # 2,667
TOPO = 0                                   # vídeo ocupa a tela toda
FONTE = os.path.join(REPO, "video/tools/fontes/BarlowCondensed-Bold.ttf")
MOSCA = os.path.join(REPO, "kit/artes-goat/img/mosca-goat.png")
WHOOSH = os.path.join(REPO, "video/sfx/SFX Whoosh PRO/Whoosh Swipe8_byEditorPro.mp3")  # pico em 0,55 s
VERMELHO = (226, 30, 36)
AMARELO = (255, 211, 24)


def contorno():
    """Contorno do corpo no quadro do encaixe, no estilo da referência (traço vermelho à mão)."""
    m = cv2.imread("assets/mascara-encaixe.png", 0)
    m = np.where(m > 128, 255, 0).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(float)
    # suaviza (média móvel circular) para parecer desenhado
    k = 9
    c = np.stack([np.convolve(np.r_[c[-k:, i], c[:, i], c[:k, i]], np.ones(2 * k + 1) / (2 * k + 1), "valid") for i in (0, 1)], 1)
    S = 3  # supersample
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    pts = [((x - CX) * ESC * S, (TOPO + y * ESC) * S) for x, y in c]
    # abre o traço onde o corpo sai pela borda de baixo ou da esquerda do vídeo (pés e mão fora do quadro)
    trechos, atual = [], []
    for p, (_, yo) in zip(pts, c):  # _ = x no quadro original
        if yo >= m.shape[0] - 4 or _ <= 3:
            if len(atual) > 1: trechos.append(atual)
            atual = []
        else:
            atual.append(p)
    if len(atual) > 1:
        if trechos and pts[0] == trechos[0][0]: trechos[0] = atual + trechos[0]
        else: trechos.append(atual)
    for t in trechos:
        d.line(t, fill=(90, 0, 0, 120), width=17 * S, joint="curve")   # sombra leve, como a referência
        d.line(t, fill=VERMELHO + (255,), width=11 * S, joint="curve")
        for p in (t[0], t[-1]):
            r = 5.5 * S; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=VERMELHO + (255,))
    img.resize((W, H), Image.LANCZOS).save("build/contorno.png")


def titulo():
    """'ESSE DESAFIO DERROTA / 99,9% DOS JOGADORES!' (referência em inglês, traduzida)."""
    S = 2
    img = Image.new("RGBA", (W * S, 420 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONTE, 82 * S)
    linhas = [[("ESSE DESAFIO DERROTA", (255, 255, 255))],
              [("99,9% ", VERMELHO), ("DOS ", (255, 255, 255)), ("JOGADORES!", AMARELO)]]
    y = 6 * S
    for ln in linhas:
        larg = sum(d.textlength(t, font=f) for t, _ in ln); x = (W * S - larg) / 2
        for t, cor in ln:
            d.text((x, y), t, font=f, fill=cor + (255,), stroke_width=9 * S, stroke_fill=(0, 0, 0, 255))
            x += d.textlength(t, font=f)
        y += 88 * S
    img = img.transform(img.size, Image.AFFINE, (1, 0.18, -0.18 * 120 * S, 0, 1, 0), Image.BICUBIC)  # itálico como a referência
    img = img.resize((W, 420), Image.LANCZOS)
    bb = img.getbbox(); img.crop((0, 0, W, bb[3] + 10)).save("build/titulo.png")
    return bb


def audio_volta():
    """Áudio de uma volta: som do próprio lance + whoosh subindo até o encaixe; fades de 20 ms (nada estala no loop)."""
    ini = ENCAIXE - 0.55
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", WHOOSH, "-af",
                    f"atrim=0:{DUR - ini:.3f},afade=t=out:st={DUR - ini - 0.25:.3f}:d=0.25,adelay={int(ini * 1000)}:all=1,apad=whole_dur={DUR}",
                    "-ar", "48000", "-ac", "2", "assets/sfx-limpo/whoosh-encaixe.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", CLIPE, "-i", "assets/sfx-limpo/whoosh-encaixe.wav", "-filter_complex",
                    f"[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55[a];[1:a]volume=1.0[b];"
                    f"[a][b]amix=inputs=2:duration=first:normalize=0,atrim=0:{DUR},afade=t=in:d=0.02,afade=t=out:st={DUR - 0.02}:d=0.02",
                    "build/loop.wav"], check=True)


def camera():
    """Recorte 9:16 que acompanha o corpo quadro a quadro → build/camera.mp4 (1080x1920, sem áudio)."""
    cap = cv2.VideoCapture(CLIPE)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "25",
                          "-i", "-", "-vf", "unsharp=5:5:0.7", "-c:v", "libx264", "-preset", "slow", "-crf", "12",
                          "-pix_fmt", "yuv420p", "build/camera.mp4"], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        x = CAM_X[min(i, len(CAM_X) - 1)]
        p.stdin.write(cv2.resize(f[:, x:x + CW], (W, H), interpolation=cv2.INTER_LANCZOS4).tobytes()); i += 1
    p.stdin.close(); p.wait()


def render(nome):
    total = DUR * VOLTAS
    tit = f"[v2][2:v]overlay=0:{TITULO_Y}[v3];" if TEXTO else "[v2]null[v3];"
    fc = (f"[0:v]setsar=1[v1];"
          f"[v1][1:v]overlay=0:0[v2];{tit}"
          f"[3:v]scale=150:-1[m];[v3][m]overlay={W - 56 - 150}:150,format=yuv420p[v]")
    tmp = "build/master.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", str(VOLTAS - 1), "-i", "build/camera.mp4", "-i", "build/contorno.png",
                    "-i", "build/titulo.png", "-i", MOSCA, "-stream_loop", str(VOLTAS - 1), "-i", "build/loop.wav",
                    "-filter_complex", fc, "-map", "[v]", "-map", "4:a", "-t", f"{total}", "-r", "25",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-c:a", "pcm_s16le", tmp], check=True)
    # loudnorm em duas passadas (−14 LUFS)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-af", ln + ",aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"out/{nome}"], check=True)
    print("ok", f"out/{nome}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--nome", default="ronaldo-encaixe.mp4")
    ap.add_argument("--sem-texto", action="store_true"); a = ap.parse_args()
    TEXTO = not a.sem_texto
    contorno(); titulo(); audio_volta(); camera()
    TITULO_Y = 250                         # logo abaixo da mosca (termina em ~150+92) e acima da cabeça do contorno (y≈443)
    render(a.nome)
