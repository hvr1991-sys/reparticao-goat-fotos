# Monta o vídeo vertical: cada trecho de cortes.json recortado em 9:16 seguindo a bola, sem as tarjas originais,
# com os letreiros GOAT no início de cada jogo e a mosca GOAT.
import json, subprocess, sys, os, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
bruto, track, trab = sys.argv[1:4]
os.makedirs(trab, exist_ok=True)
FPS = 24000 / 1001
c = json.load(open(f'{AQUI}/cortes.json'))
tr = {(round(s['a'], 2)): s for s in json.load(open(track))}
# janelas em que a tarja original aparece (detectadas na imagem), com folga
TARJAS = [(1.0, 9.8), (203.5, 216.8), (340.2, 348.8), (358.0, 366.8), (389.2, 398.0), (436.5, 445.3), (455.2, 463.8),
          (495.0, 503.8), (529.7, 538.5), (550.5, 559.0), (597.0, 605.5), (627.7, 635.8), (637.2, 646.0),
          (683.2, 692.0), (727.0, 735.8)]
SW, SH = 1920, 1080

def alvo(s):
    """centro x desejado em cada amostra (4 qps)."""
    xs = []; ult = None; idade = 99
    for q in s['pts']:
        cand = None
        if q['balls']:
            bs = sorted(q['balls'], reverse=True)
            if ult is not None and idade < 6:
                perto = [b for b in bs if abs(b[1] - ult) < 450]
                if perto: cand = perto[0][1]
                elif bs[0][0] > 0.45: cand = bs[0][1]
            else:
                cand = bs[0][1]
        if cand is not None:
            ult = cand; idade = 0; xs.append(cand); continue
        idade += 1
        if ult is not None and idade <= 4: xs.append(ult); continue
        pes = q['pes']
        if pes:
            px = np.array([p[0] for p in pes]); ph = np.array([p[1] for p in pes])
            xs.append(float(np.average(px, weights=ph)))
        else:
            xs.append(xs[-1] if xs else SW / 2)
    return np.array(xs)

def caminho(s, n, cw):
    a = alvo(s)
    ta = np.arange(len(a)) / 4.0
    tf = np.arange(n) / FPS
    x = np.interp(tf, ta, a) if len(a) > 1 else np.full(n, a[0] if len(a) else SW / 2)
    # suaviza: média móvel gaussiana (~0,6 s) e depois limita a velocidade
    k = int(FPS * 0.6); g = np.exp(-0.5 * (np.arange(-k, k + 1) / (k / 2)) ** 2); g /= g.sum()
    xp = np.pad(x, k, mode='edge'); x = np.convolve(xp, g, mode='valid')
    vmax = 900 / FPS
    for i in range(1, n):
        x[i] = x[i - 1] + np.clip(x[i] - x[i - 1], -vmax, vmax)
    return np.clip(x - cw / 2, 0, SW - cw)

partes = []; letreiros = []; tout = 0.0
for gi, g in enumerate(c):
    for si, (a, b) in enumerate(g['seg']):
        dur = b - a; n = int(round(dur * FPS))
        com_tarja = any(a < t1 and b > t0 for t0, t1 in TARJAS)
        ch = 840 if com_tarja else SH
        cw = int(round(ch * 9 / 16 / 2)) * 2
        xs = caminho(tr[round(a, 2)], n, cw)
        cmd = f'{trab}/cmd_{gi:02d}_{si}.txt'
        with open(cmd, 'w') as f:
            for i in range(n):
                f.write(f'{i / FPS:.4f} crop x {int(xs[i])};\n')
        logo = 'delogo=x=1385:y=38:w=442:h=145' if 339 <= a < 726 else 'delogo=x=1636:y=38:w=190:h=170'
        vf = (f"{logo},sendcmd=f={cmd},crop=w={cw}:h={ch}:x={int(xs[0])}:y=0,"
              f"scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,fps=24000/1001,format=yuv420p")
        af = f"afade=t=in:d=0.03,afade=t=out:st={dur - 0.04:.3f}:d=0.04,aresample=48000"
        out = f'{trab}/p_{gi:02d}_{si}.mp4'
        if not os.path.exists(out):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a}', '-t', f'{dur}', '-i', bruto, '-vf', vf, '-af', af,
                            '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-c:a', 'pcm_s16le', out.replace('.mp4', '.mov')], check=True)
            os.rename(out.replace('.mp4', '.mov'), out)
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]))
        if si == 0 and g.get('jogo'):
            letreiros.append((tout + 0.15, g['jogo']))
        partes.append(out); tout += d
        print(gi, si, a, b, 'tarja' if com_tarja else '', f'{tout:.2f}', flush=True)
with open(f'{trab}/lista.txt', 'w') as f:
    for p in partes: f.write(f"file '{p}'\n")
json.dump(letreiros, open(f'{trab}/letreiros.json', 'w'), ensure_ascii=False)
print('total', tout)
