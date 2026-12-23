"""v5 (ajuste 5): mesmos lances, luz noturna fria da referência. Lê ferramentas/cortes.json ([[inicio, clipe, cor|null, espelha 0/1], ...]) e monta assets/video/base.mp4 (1080x1920, 30 fps, mudo).
Uso: python3 planos_v5.py <pasta dos vídeos baixados> <tmp> [--teste]   (--teste: só uma folha com 3 quadros de cada clipe)"""
import subprocess, sys, os, json, hashlib
from concurrent.futures import ThreadPoolExecutor
SRC, TMP = sys.argv[1:3]; AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(TMP, exist_ok=True)
F, D, G = 'frio', 'cheio', 'ouro'
# fonte, t0, velocidade, y do recorte, altura do recorte, [(t, centro x)], cor padrão
C = {
 'cr_baixa':   ('final25', 1.6, .8, 0, 1080, [(1, 830), (2, 805), (2.5, 765), (3, 740)], F),
 'pen_foco':   ('final25', 33.2, .9, 0, 1080, [(33, 830), (34.5, 860)], F),
 'pen_corre':  ('final25', 35.05, .55, 0, 1080, [(35, 980), (35.2, 1080), (35.45, 1480)], F),
 'pen_bate':   ('final25', 36.95, 1.15, 150, 800, [(36.9, 480), (37.4, 660), (37.6, 850), (37.95, 1330), (38.3, 1360)], F),
 'pen_salta':  ('final25', 43.62, .30, 0, 1080, [(43.62, 960), (43.75, 1000), (43.89, 1037), (44.1, 1070)], F),
 'pen_goleiro':('final25', 18.6, 1.0, 0, 1000, [(18.6, 900), (20, 880)], F),
 'taca':       ('sorteio', 90.48, .31, 120, 1230, [(90.4, 640), (91.4, 594)], F),
 'taca_det':   ('sorteio', 115.0, .8, 60, 1230, [(115, 560), (117, 560)], G),
 'toney_dom':  ('toney50', 12.85, 1.0, 500, 1700, [(12.85, 1024), (13.35, 790), (13.85, 560), (14.1, 480)], D),
 'toney_chute':('toney50', 14.5, 1.0, 560, 1950, [(14.5, 560), (14.85, 560), (15.1, 600), (15.35, 800), (15.6, 1250), (16, 1250)], D),
 'toney_17':   ('toney50', 18.2, 1.0, 310, 2250, [(18.2, 1500), (18.49, 1400), (18.68, 1180), (18.87, 940), (19.06, 760), (19.25, 690), (19.43, 770)], D),
 'toney_def':  ('toney50', 17.4, 1.0, 310, 2250, [(17.4, 900), (18.2, 1100)], D),
 'toney_rede': ('toney50', 19.72, .8, 310, 2250, [(19.7, 640), (19.85, 700), (20.1, 1070)], D),
 'toney_rosto':('toney50', 25.4, .6, 150, 2400, [(25.2, 1400), (26, 1400)], D),
 'toney_lado': ('toney50', 24.02, 1.0, 310, 2250, [(24, 1230), (24.3, 1330)], D),
 'toney_fumo': ('toney50', 26.65, .9, 310, 2250, [(26.65, 1100), (27.5, 820)], D),
 'toney_costas':('toney50', 29.55, .9, 310, 2250, [(29.5, 1100), (30, 1000)], D),
 'toney_gol2': ('hat', 4.05, 1.1, 150, 640, [(4, 740), (4.5, 650), (5, 560), (5.5, 500)], D),
 'toney_riso': ('hat', 9.62, .55, 0, 880, [(9.4, 1120), (10, 1080)], D),
 'verde':      ('hat', 22.0, .8, 130, 950, [(22, 1000), (24, 900)], D),
 'cr_olho':    ('falta', 0.0, .5, 0, 1080, [(0, 1290), (.42, 1080)], D),
 'falta_corre':('falta', .95, 1.0, 130, 950, [(.87, 500), (1.2, 540), (1.5, 660), (2, 800)], D),
 'falta_bola': ('falta', 2.0, 1.0, 100, 700, [(2, 560), (2.4, 900), (3, 860)], D),
 'falta_grito':('falta', 8.52, .95, 0, 1080, [(8.52, 740), (9, 925), (9.5, 930)], D),
 'falta_grito2':('falta', 9.05, .9, 130, 950, [(9, 925), (9.5, 930)], D),
 'cr_punho':   ('falta', 21.2, .9, 0, 1000, [(21, 820), (21.5, 850), (22, 1000)], D),
 'brace_corre':('brace', 8.6, 1.0, 0, 1080, [(8.4, 920), (9, 1230), (9.5, 1267), (10, 800)], D),
 'brace_pulo': ('brace', 11.42, .7, 0, 1080, [(11.4, 930), (11.6, 910), (11.9, 1000)], D),
 'cr_costas7': ('qadsiah', 5.75, .9, 0, 1060, [(5.5, 960), (6, 960), (7, 1000)], D),
 'gol_canto':  ('qadsiah', 15.7, 1.2, 200, 700, [(15.4, 1330), (16.2, 1240), (17, 1180)], D),
 'cr_salta2':  ('qadsiah', 20.45, .9, 0, 1080, [(20, 1150), (20.5, 1180), (21, 1100)], D),
 'cr_riso':    ('qadsiah', 36.0, .8, 0, 1080, [(36, 1150), (36.5, 1000), (37, 1000)], D),
 'amarela':    ('qadsiah', 24.3, .9, 130, 950, [(24, 1010), (25.4, 1010)], D),
 'cr_arranca': ('shabab', 13.0, 1.15, 250, 640, [(13, 1060), (13.5, 1180), (14, 1270), (14.5, 1300)], D),
 'cr_vem':     ('shabab', 18.5, .9, 0, 1080, [(18.2, 1180), (18.9, 1212), (19.5, 1212), (19.9, 1180)], D),
 'cr_siu':     ('shabab', 19.92, .55, 0, 1080, [(19.9, 1180), (20, 1137), (20.17, 1086), (20.33, 1060), (20.7, 1060)], D),
 'siu_longo':  ('shabab', 18.5, .9, 0, 1080, [(18.2, 1180), (18.9, 1212), (19.5, 1212), (19.9, 1180), (20, 1137), (20.17, 1086), (20.33, 1060), (20.7, 1060)], D),
 'estadio':    ('shabab', 20.95, .25, 0, 560, [(20.9, 720), (21.4, 690)], D),
}
GANHO = {'falta': 1.38, 'brace': 1.38, 'hat': 1.3}   # fontes da FOX/hat vêm escuras
COR = {
 'frio': "eq=contrast=1.22:saturation=.6:brightness=-.07,colorbalance=rs=-.06:gs=-.01:bs=.12:rm=-.03:bm=.03:rh=.05:bh=-.04",
 'cheio': "eq=contrast=1.2:saturation=.72:brightness=-.075,colorbalance=rs=-.07:gs=-.02:bs=.12:rm=-.02:gm=-.03:bm=.03:rh=.05:bh=-.04",
 'ouro': "hue=s=.35,eq=contrast=1.3:brightness=.01,colorbalance=rs=.02:bs=-.02:rm=.12:gm=.03:bm=-.14:rh=.12:gh=.05:bh=-.14",
 'mono': "hue=s=0,eq=contrast=1.35:brightness=-.05,curves=r='0/0 .5/.3 1/.86':g='0/0 .5/.36 1/.92':b='0/.02 .5/.78 1/1'",
}
X264 = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p']
def corte(nome, n, cor=None, esp=0):
    chave = hashlib.md5(repr((nome and C[nome], n, cor, esp)).encode()).hexdigest()[:12]; o = f'{TMP}/{chave}.mkv'
    if os.path.exists(o): return o
    p = f'{TMP}/{chave}.p.mkv'
    if not nome: cmd = ['-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30']; vf = 'null'
    else:
        f, t0, v, y, h, ks, c = C[nome]; w = int(h * 9 / 16) // 2 * 2; e = str(ks[-1][1])
        for (ta, xa), (tb, xb) in reversed(list(zip(ks, ks[1:]))):
            e = f'if(lt(t,{tb - t0:.3f}),{xa}+({xb - xa})*max(0,t-({ta - t0:.3f}))/{tb - ta:.3f},{e})'
        vf = f"crop={w}:{h}:'max(0,min(iw-{w},({e})-{w / 2}))':{y},setpts=PTS/{v}"
        vf += ',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1' if f == 'sorteio' else ',fps=30'
        vf += ',scale=1080:1920:flags=lanczos'
        g = GANHO.get(f, 1)
        if g != 1: vf += f",curves=all='0/0 {1 / g:.3f}/.97 1/1'"
        vf += f",hqdn3d=1.5:1.5:3:3,unsharp=5:5:{.8 if h < 800 else .55},{COR[cor or c]},vignette=PI/4.6{',hflip' if esp else ''},tpad=stop_mode=clone:stop=30,setsar=1"
        cmd = ['-ss', str(t0), '-t', str(n / 30 * v + .15), '-i', f'{SRC}/{f}.mp4', '-an']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cmd, '-vf', vf, '-frames:v', str(n), *X264, p], check=True); os.rename(p, o); return o
if '--teste' in sys.argv:
    ns = list(C)
    def quad(k):
        o = corte(k, 21); j = f'{TMP}/t_{k}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-vf', f"select='eq(n,0)+eq(n,9)+eq(n,19)',scale=130:-2,tile=3x1,drawtext=text='{k}':fontsize=24:fontcolor=yellow:box=1:boxcolor=black", '-frames:v', '1', j], check=True); return j
    with ThreadPoolExecutor(3) as ex: js = list(ex.map(quad, ns))
    n = len(js); subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum([['-i', j] for j in js], []), '-filter_complex', ''.join(f'[{i}]' for i in range(n)) + f'xstack=inputs={n}:fill=black:layout=' + '|'.join(f'{(i % 6) * 396}_{(i // 6) * 236}' for i in range(n)), f'{TMP}/folha.jpg'], check=True); sys.exit()
P = json.load(open(AQUI + '/ferramentas/cortes.json')); FIM = P.pop()[0]; q = lambda t: round(t * 30)
J = [(a[1], q(P[i + 1][0] if i + 1 < len(P) else FIM) - q(a[0]), a[2], a[3]) for i, a in enumerate(P)]
with ThreadPoolExecutor(3) as ex: fs = list(ex.map(lambda j: corte(*j), J))
open(f'{TMP}/l.txt', 'w').write(''.join(f"file '{x}'\n" for x in fs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-r', '30', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt', '-vf', 'setpts=N/30/TB', '-r', '30', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', f'{AQUI}/assets/video/base.mp4'], check=True)
