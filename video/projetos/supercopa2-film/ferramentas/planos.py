"""Monta assets/video/base.mp4 (1080x1920, 30 fps, mudo) da Chamada Supercopa 2: planos reais cortados na batida (0,48 s) da trilha.
Uso: python3 planos.py <pasta dos vídeos baixados> <tmp> [--teste]   (--teste = folha com início/meio/fim de cada plano)"""
import subprocess, sys, os, hashlib, json
from concurrent.futures import ThreadPoolExecutor
SRC, TMP = sys.argv[1:3]; AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(TMP, exist_ok=True)
B = .48; F, D, N, A, V = 'frio', 'cheio', 'noite', 'amarelo', 'verde'
# (batidas, fonte, t0, velocidade, y do recorte, altura do recorte, [(t, centro x)], cor, empurrão de câmera)
LISTA = [
 # A — tensão
 (3, 'convite', 26.95, .58, 0, 1920, [(0, 540)], N, .10),
 (2, 'convite', 3.25, 1, 0, 1920, [(0, 540)], N, .06),
 (2, 'convite', 28.05, .85, 0, 1920, [(0, 540)], N, .06),
 (3, 'sorteio', 90.48, .6, 120, 1230, [(90.1, 652), (91.4, 594)], F, .05),
 (2, 'tifocr2', 2.3, .9, 60, 850, [(0, 900)], F, .05),
 (2, 'hat', 21.5, .8, 130, 900, [(21, 900)], F, .05),
 (3, 'final25', .2, .9, 85, 960, [(.2, 830), (1.6, 800), (2, 800)], F, .05),
 (2, 'toney50', 24.0, .28, 310, 2250, [(24, 1230), (24.3, 1330)], 'claro', .04),
 (2, 'loki', 66.75, .85, 0, 940, [(66.7, 1080), (67.6, 1080)], F, .04),
 (2, 'final25', 33.0, .9, 0, 1080, [(33, 830), (34.5, 860)], F, .05),
 (2, 'final25', 18.6, .9, 0, 1000, [(18.6, 900), (20, 880)], F, .04),
 (3, 'sorteio', 114.9, .8, 118, 1230, [(115, 560)], F, .08),
 # B — pausa no preto e o olhar
 (2, None, 0, 1, 0, 0, [], F, 0),
 (2, 'falta', 0.0, .40, 0, 1000, [(0, 1290), (.42, 1100)], 'sombra', .06),
 # C — explosão
 (2, 'falta', 5.48, .28, 0, 1000, [(5.48, 850), (5.8, 850)], D, .06),
 (2, 'toney50', 26.3, .95, 310, 2250, [(26.3, 1150), (26.65, 1100), (27.5, 820)], D, .05),
 (1, 'brace', 9.02, 1, 0, 1080, [(8.4, 920), (9, 1230), (9.5, 1267)], D, .05),
 (1, 'toney50', 9.5, .9, 310, 2250, [(9.4, 1150), (10, 1050)], D, .05),
 (1, 'qadsiah', 5.9, .9, 0, 1060, [(5.5, 960), (6, 960), (7, 1000)], D, .05),
 (1, 'tnassr', 8.1, .9, 0, 860, [(8, 1290), (8.7, 1330)], D, .05),
 (1, 'ittihad', 104.3, 1, 60, 820, [(104, 1080)], D, .05),
 (1, 'hat', 23.6, .9, 130, 800, [(22, 1000)], D, .05),
 (1, 'ittihad', 94.6, .8, 0, 860, [(94.6, 960), (95, 1000)], D, .05),
 (1, 'toney50', 25.45, .7, 270, 2280, [(25.2, 1400), (26, 1400)], D, .04),
 (1, 'loki', 33.4, 1, 0, 940, [(33, 760)], D, .05),
 (1, 'hat', 9.6, .7, 0, 880, [(9.4, 1120), (10, 1080)], D, .05),
 (1, 'sorteio', 90.9, .8, 200, 800, [(90.9, 600)], 'ouro', .10),
 (1, 'loki', 3.5, 1, 0, 1000, [(3, 1060)], N, .12),
 (1, 'qadsiah', 36.0, .8, 0, 1080, [(36, 1150), (36.5, 1000), (37, 1000)], D, .05),
 (1, 'toney50', 28.0, 1, 310, 2250, [(28, 1330), (28.5, 1300)], D, .05),
 (1, 'loki', 88.6, .9, 0, 945, [(88, 1120), (89.4, 1150)], D, .05),
 (1, 'hat', 11.8, .8, 0, 900, [(11.8, 960)], D, .05),
 (1, 'ittihad', 114.7, 1, 0, 1080, [(114, 1000)], D, .05),
 (1, 'falta', 21.2, .9, 0, 1000, [(21, 820), (21.5, 850), (22, 1000)], D, .05),
 (1, 'loki', 91, 1, 0, 945, [(91, 900)], D, .05),
 (1, 'hat', 32.18, .8, 0, 1000, [(32, 780)], D, .05),
 # D — gols
 (2, 'falta', .95, 1, 130, 950, [(.87, 500), (1.2, 540), (1.5, 660), (2, 800)], D, .03),
 (2, 'falta', 2.0, 1, 100, 700, [(2, 560), (2.4, 900), (3, 860)], D, .03),
 (2, 'falta', 8.55, .9, 0, 1080, [(8.52, 740), (9, 925), (9.5, 930)], D, .05),
 (5, 'toney50', 12.85, 1.2, 520, 1850, [(12.85, 1024), (13.35, 790), (13.85, 560), (14.1, 480), (14.5, 560), (14.85, 560), (15.1, 600), (15.35, 800), (15.6, 1280)], D, .0),
 (2, 'toney50', 29.85, .9, 310, 2250, [(29.85, 800), (30.1, 690), (30.5, 720)], D, .05),
 (3, 'shabab', 13.0, 1.1, 250, 640, [(13, 1060), (13.5, 1180), (14, 1270), (14.5, 1300)], D, .0),
 (5, 'shabab', 18.5, .92, 0, 1080, [(18.2, 1180), (18.9, 1212), (19.5, 1212), (19.9, 1180), (20, 1137), (20.17, 1086), (20.33, 1060), (20.7, 1060)], D, .0),
 (4, 'toney50', 17.45, 1, 310, 2250, [(17.4, 900), (18.2, 1500), (18.49, 1400), (18.68, 1180), (18.87, 940), (19.06, 760), (19.25, 690), (19.43, 770)], D, .0),
 (1, 'toney50', 19.72, .8, 310, 2250, [(19.7, 640), (19.85, 700), (20.1, 1070)], D, .03),
 (2, 'tnassr', 10.3, .95, 0, 900, [(10.3, 1060), (11, 1080)], D, .05),
 (1, 'final25', 35.05, .55, 0, 1080, [(35, 980), (35.2, 1080), (35.45, 1480)], D, .03),
 (3, 'final25', 36.95, 1.1, 150, 800, [(36.9, 480), (37.4, 660), (37.6, 850), (37.95, 1330), (38.3, 1360)], D, .0),
 # E — frente a frente
 (1, 'convite', 24.2, .8, 60, 1000, [(24, 540)], A, .06),
 (1, 'toney50', .2, .8, 640, 1330, [(0, 1040)], V, .06),
]
GANHO = {'falta': 1.38, 'brace': 1.38, 'hat': 1.75, 'loki': 1.0}
GR = "eq=contrast=1.17:saturation={s}:brightness=-.01,colorbalance=rs=-.05:bs=.07:rh=.05:bh=-.05"
COR = {'frio': "eq=contrast=1.2:saturation=.62:brightness=-.05,colorbalance=rs=-.05:bs=.08:rh=.05:bh=-.05", 'cheio': GR.format(s=1.0),
 'claro': "curves=all='0/0 .5/.74 1/1',eq=contrast=1.12:saturation=.75,colorbalance=rs=-.04:bs=.07",
 'noite': "eq=contrast=1.12:saturation=.95:brightness=.02,colorbalance=rs=-.02:bs=.04:rh=.06:bh=-.05",
 'ouro': "hue=s=.35,eq=contrast=1.3:brightness=.01,colorbalance=rs=.02:bs=-.02:rm=.12:gm=.03:bm=-.14:rh=.12:gh=.05:bh=-.14",
 'sombra': "hue=s=.25,eq=contrast=1.45:brightness=-.17,geq=lum='lum(X,Y)*clip((X-250)/620,0.03,1)':cb='cb(X,Y)':cr='cr(X,Y)'",
 'amarelo': "hue=s=0,eq=contrast=1.45:brightness=-.10,format=gbrp,curves=r='0/0 .5/.72 1/1':g='0/0 .5/.55 1/.9':b='0/0 .5/.03 1/.35',format=yuv420p",
 'verde': "hue=s=0,eq=contrast=1.5:brightness=-.16,format=gbrp,curves=r='0/0 .5/.02 1/.55':g='0/0 .5/.52 1/1':b='0/0 .5/.2 1/.7',format=yuv420p"}
marcas = [0]
for p in LISTA: marcas.append(marcas[-1] + p[0])
qd = [round(m * B * 30) for m in marcas]
def corte(i):
    b, f, t0, v, y, h, ks, c, z = LISTA[i]; n = qd[i + 1] - qd[i]
    o = f'{TMP}/{hashlib.md5(repr((LISTA[i], n, COR[c], 4)).encode()).hexdigest()[:12]}.mkv'
    if os.path.exists(o): return o
    if not f: cmd = ['-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30']; vf = 'null'
    else:
        w = int(h * 9 / 16) // 2 * 2; e = str(ks[-1][1])
        for (ta, xa), (tb, xb) in reversed(list(zip(ks, ks[1:]))): e = f'if(lt(t,{tb - t0:.3f}),{xa}+({xb - xa})*max(0,t-({ta - t0:.3f}))/{tb - ta:.3f},{e})'
        vf = f"crop={w}:{h}:'max(0,min(iw-{w},({e})-{w / 2}))':{y},setpts=PTS/{v}"
        vf += ',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if f in ('sorteio', 'convite') or v < .6 and f in ('toney50', 'falta') else ',fps=30'
        soco = .07 if marcas[i] >= 32 and b <= 2 else .0; d = n / 30
        g = GANHO.get(f, 1)
        if g != 1: vf += f",curves=all='0/0 {1 / g:.3f}/.97 1/1'"
        vf += f",hqdn3d=1.5:1.5:3:3,scale=w='2*trunc(540*(1+{z}*t/{d:.3f}+{soco}*exp(-t*11)))':h=-2:flags=lanczos:eval=frame,crop=1080:1920"
        vf += f",unsharp=5:5:{.8 if h < 800 else .5},{COR[c]},vignette=PI/5.6,tpad=stop_mode=clone:stop=30,setsar=1,format=yuv420p"
        cmd = ['-ss', str(t0), '-t', str(n / 30 * v + .2), '-i', f'{SRC}/{f}.mp4', '-an']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', '-threads', '2', o + '.p.mkv'], check=True)
    os.rename(o + '.p.mkv', o); return o
with ThreadPoolExecutor(4) as ex: arqs = list(ex.map(corte, range(len(LISTA))))
if '--teste' in sys.argv:
    def tira(i):
        n = qd[i + 1] - qd[i]; o = f'{TMP}/q{i:02d}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', arqs[i], '-vf', f"select='eq(n,0)+eq(n,{n // 2})+eq(n,{n - 1})',scale=200:-2,tile=3x1,drawtext=text='{i} {LISTA[i][1]}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black", '-frames:v', '1', o], check=True); return o
    with ThreadPoolExecutor(4) as ex: ts = list(ex.map(tira, range(len(LISTA))))
    for k in range(0, len(ts), 15):
        g = ts[k:k + 15]; subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', x] for x in g), []), '-filter_complex', f"{''.join(f'[{j}]' for j in range(len(g)))}concat=n={len(g)}:v=1,tile=3x5:padding=6", '-frames:v', '1', f'{TMP}/folha{k // 15}.jpg'], check=True)
else:
    open(f'{TMP}/l.txt', 'w').write(''.join(f"file '{os.path.abspath(a)}'\n" for a in arqs))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt', '-vf', 'setpts=N/30/TB', '-frames:v', str(qd[-1]), '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-r', '30', '-g', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{AQUI}/assets/video/base.mp4'], check=True)
print('quadros', qd[-1], qd[-1] / 30, 'planos', len(LISTA)); json.dump([[q / 30, p[1], p[0]] for q, p in zip(qd, LISTA)], open(f'{AQUI}/ferramentas/tempos.json', 'w'))
