"""Corta os planos dos vídeos-fonte e monta assets/video/base.mp4 (1080x1920, 30 fps, mudo).
Uso: python3 planos.py <pasta dos vídeos baixados>"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
SRC = sys.argv[1]; AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = sys.argv[2]; os.makedirs(TMP, exist_ok=True)
# inicio na linha do tempo, fonte, t0 na fonte, velocidade, y do recorte, altura do recorte, [(t fonte, centro x)], cor
F, D, G = 'frio', 'cheio', 'ouro'
P = [
 (0.00, 'final25', 1.00, .50, 130, 950, [(1, 830), (2, 805), (2.5, 765), (3, 740)], F),
 (2.05, 'final25', 43.62, .30, 0, 1080, [(43.62, 960), (43.75, 1000), (43.89, 1037), (44.1, 1070)], F),
 (3.70, 'sorteio', 90.48, .31, 120, 1230, [(90.4, 640), (91.4, 594)], F),
 (6.68, 'toney50', 25.40, .50, 310, 2250, [(25.2, 1400), (26, 1400)], D),
 (7.75, 'toney50', 18.30, 1.0, 310, 2250, [(18.3, 1415), (18.49, 1400), (18.68, 1180), (18.87, 940), (19.06, 760), (19.25, 690), (19.43, 770)], D),
 (8.80, 'toney50', 26.65, .85, 310, 2250, [(26.65, 1100), (27.5, 820)], D),
 (9.80, 'final25', 31.90, .60, 0, 1080, [(31.9, 850), (33.8, 850)], F),
 (11.40, 'falta', 0.00, .36, 0, 1080, [(0, 1290), (.42, 1080)], F),
 (12.55, None, 0, 1, 0, 0, [], F),
 (12.94, 'shabab', 20.95, .25, 0, 560, [(20.9, 720), (21.4, 690)], D),   # fundo do pôster (luzes do estádio)
 (14.60, 'shabab', 18.90, .66, 0, 1080, [(18.9, 1212), (19.5, 1212), (19.9, 1180)], D),
 (16.13, 'shabab', 19.92, .40, 0, 1080, [(19.9, 1180), (20, 1137), (20.17, 1086), (20.33, 1060), (20.7, 1060)], D),
 (17.90, 'falta', 8.52, .95, 130, 950, [(8.52, 740), (9, 925), (9.5, 930)], D),
 (18.58, 'brace', 11.42, .62, 0, 1080, [(11.4, 930), (11.6, 910), (11.9, 1000)], D),
 (19.27, None, 0, 1, 0, 0, [], D),
 (22.40, 'hat', 22.00, .80, 130, 950, [(22, 1000), (24, 900)], D),
 (23.45, 'qadsiah', 24.10, .90, 130, 950, [(24, 1010), (25.4, 1010)], D),
 (24.50, 'falta', .87, .95, 130, 950, [(.87, 480), (1.2, 540), (1.5, 660), (2, 800)], D),
 (25.59, 'sorteio', 90.48, .45, 130, 820, [(90.4, 640), (91.4, 594)], G),
 (27.60, 'toney50', 24.02, 1, 310, 2250, [(24, 1230), (24.3, 1330)], D),
 (27.87, 'falta', .02, .9, 100, 800, [(0, 1290), (.3, 1160)], D),
 (28.14, 'toney50', 18.35, 1, 310, 2250, [(18.35, 1330), (18.7, 1180)], D),
 (28.41, 'shabab', 20.10, 1, 130, 950, [(20.1, 1100), (20.4, 1060)], D),
 (28.68, 'toney50', 29.55, 1, 310, 2250, [(29.5, 1100), (30, 1000)], D),
 (28.95, 'falta', 9.05, 1, 130, 950, [(9, 925), (9.5, 930)], D),
 (29.22, 'final25', 3.60, .8, 130, 950, [(3.6, 740), (4, 740)], D),
 (29.50, None, 0, 1, 0, 0, [], D),
]
FIM = 34.4
# as fontes da FOX vêm mais escuras (branco em ~75%): ganho antes da cor
GANHO = {'falta': 1.38, 'brace': 1.38, 'hat': 1.7}
COR = {
 'frio': "eq=contrast=1.18:saturation=.55:brightness=-.045,colorbalance=rs=-.05:bs=.09:gs=.01:rh=.05:bh=-.05",
 'cheio': "eq=contrast=1.16:saturation=.92:brightness=-.035,colorbalance=rs=-.05:bs=.07:rh=.05:bh=-.05",
 'ouro': "hue=s=.35,eq=contrast=1.3:brightness=.01,colorbalance=rs=.02:bs=-.02:rm=.12:gm=.03:bm=-.14:rh=.12:gh=.05:bh=-.14",
}
def q(t): return round(t * 30)
def corte(i):
    a = P[i]; n = q(P[i + 1][0] if i + 1 < len(P) else FIM) - q(a[0]); o = f'{TMP}/{i:02d}.mkv'
    enc = ['-frames:v', str(n), '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p', o]
    if os.path.exists(o): return o
    if not a[1]:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30', *enc], check=True); return o
    _, f, t0, v, y, h, ks, c = a; w = int(h * 9 / 16) // 2 * 2
    e = str(ks[-1][1])
    for (ta, xa), (tb, xb) in reversed(list(zip(ks, ks[1:]))):
        e = f'if(lt(t,{tb - t0:.3f}),{xa}+({xb - xa})*max(0,t-({ta - t0:.3f}))/{tb - ta:.3f},{e})'
    vf = f"crop={w}:{h}:'max(0,min(iw-{w},({e})-{w / 2}))':{y},setpts=PTS/{v}"
    vf += ',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if f == 'sorteio' else ',fps=30'
    g = GANHO.get(f, 1)
    vf += ',scale=1080:1920:flags=lanczos'
    if g != 1: vf += f",curves=all='0/0 {1 / g:.3f}/.97 1/1'"
    vf += f',hqdn3d=1.5:1.5:3:3,unsharp=5:5:.55,{COR[c]},vignette=PI/4.6,tpad=stop_mode=clone:stop=30,setsar=1'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-t', str(n / 30 * v + .15), '-i', f'{SRC}/{f}.mp4', '-an', '-vf', vf, *enc], check=True)
    return o
with ThreadPoolExecutor(3) as ex: fs = list(ex.map(corte, range(len(P))))
open(f'{TMP}/l.txt', 'w').write(''.join(f"file '{x}'\n" for x in fs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '30', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt', '-vf', 'setpts=N/30/TB', '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', f'{AQUI}/assets/video/base.mp4'], check=True)
