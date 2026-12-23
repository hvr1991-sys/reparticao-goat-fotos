"""Comemoração com IA: narração digitada em tela preta + comemoração em 9:16 seguindo o rosto.
Uso (dentro da pasta): python3 gerar.py [--quadros t1,t2,...]   -> saida/final.mp4 ou saida/q-*.jpg
Tempos do vídeo em segundos do ORIGINAL (assets/bruto.mp4, do pedido); a comemoração começa em INI."""
import json, sys, subprocess, os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 60
VOZ = 0.35          # quando a voz começa
TB = 10.9           # batida: a tela preta vira a comemoração
INI, FIM = 41.0, 81.8
RAIZ = "../../../"
FONTE = RAIZ + "video/tools/fontes/BarlowCondensed-Bold.ttf"
TAM, ENTRE, X0, Y0 = 108, 124, 80, 500
AMARELO = (255, 211, 24)
# linhas na tela: palavras do roteiro, exatamente como o dono escreveu (None = espaço entre blocos)
LINHAS = ["VEJAM O AMBIENTE", "INTERNO DO VESTIÁRIO", "DO AL NASSR.", None,
          "COMO DEVE TÁ SENDO", "DIFÍCIL PRA ESSES", "CARAS HOJE", "CONVIVEREM COM ESSA", "PRESSÃO QUE O", "CRISTIANO RONALDO", "EXERCE SOBRE ELES..."]
# centro do rosto/ação (0-1 da largura) por trecho; cada trecho termina num corte do original
TRECHOS = [
 (41.0, 55.633, [(41,.43),(41.5,.47),(42,.50),(42.5,.53),(43,.54),(43.5,.565),(44,.58),(45,.576),(46,.585),(47,.59),(47.5,.57),(48,.53),(48.5,.52),
   (49,.475),(49.5,.44),(50,.35),(50.5,.29),(51,.26),(51.5,.26),(52,.28),(52.5,.32),(53,.32),(53.5,.30),(54,.28),(54.5,.28),(55,.33),(55.6,.34)], [(41,1),(55.6,1)]),
 (55.633, 63.7, [(55.6,.45),(59,.46),(63.7,.47)], [(55.6,1.12),(63.7,1.32)]),
 (63.7, 99, [(63.7,.66),(64.5,.67),(65,.665),(65.5,.62),(66,.62),(66.5,.66),(67,.65),(67.5,.63),(68,.66),(68.5,.62),(69,.59),(69.5,.63),(70,.655),
   (70.5,.70),(72.5,.70),(73,.66),(73.5,.58),(74,.52),(75,.52),(77,.52),(78,.52),(78.5,.56),(79,.65),(79.5,.65),(80,.61),(80.5,.565),(81,.486),(81.5,.42),(82,.41)],
   [(63.7,1),(72.5,1),(75,1.2),(77.5,1.2),(79,1)]),
]
CENTRO_MAX = .706   # acima disso o logo gravado no original (canto direito) entraria no quadro

def suave(pts, t, s=.22):
    d = np.linspace(-2.5*s, 2.5*s, 21); p = np.exp(-.5*(d/s)**2); xs, ys = zip(*pts)
    return float((np.interp(t+d, xs, ys)*p).sum()/p.sum())

def camera(t):
    for a, b, cs, zs in TRECHOS:
        if a <= t < b:
            z = suave(zs, t, .5); return z, min(suave(cs, t), CENTRO_MAX)

fonte = ImageFont.truetype(FONTE, TAM)
mosca = Image.open(RAIZ + "kit/artes-goat/img/mosca-goat.png").convert("RGBA")
mosca = mosca.resize((150, round(150*mosca.height/mosca.width)), Image.LANCZOS)

# instante de cada letra: as letras da palavra se espalham pelo tempo em que ela é dita
falas = json.load(open("assets/voz.words.json"))
telas = [p for l in LINHAS if l for p in l.split()]
assert len(falas) == len(telas), (len(falas), len(telas))
assert max(fonte.getlength(l) for l in LINHAS if l) <= W - 2*X0, "linha não cabe"
LETRAS, i, y = [], 0, Y0
for l in LINHAS:
    if l is None: y += 60; continue
    n = 0
    for p in l.split():
        f = falas[i]; i += 1
        a = f["start"]; b = min(f["end"], falas[i]["start"] if i < len(falas) else 99, a + .09*len(p))
        for k in range(len(p)): LETRAS.append((VOZ + a + (b-a)*k/len(p), l, n+k+1, y))
        n += len(p) + 1
    y += ENTRE

def tela_preta(t):
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    vis = [x for x in LETRAS if x[0] <= t]; linhas = {}
    for _, l, n, y in vis: linhas[y] = l[:n]
    for y, s in linhas.items(): d.text((X0, y), s, font=fonte, fill=(255, 255, 255), anchor="ls")
    cy = vis[-1][3] if vis else Y0
    cx = X0 + (d.textlength(linhas[cy], font=fonte) + 12 if vis else 0)
    if (vis and t - vis[-1][0] < .3) or int(t/.27) % 2 == 0: d.rectangle((cx, cy-82, cx+10, cy+4), fill=AMARELO)
    return im

def comemora(raw, t):
    im = Image.frombytes("RGB", (1920, 1080), raw)
    z, c = camera(t); dt = t - INI
    if dt < .5: z *= 1 + .14*(1-dt/.5)**3          # entrada: encosta e assenta
    h = 1080/z; w = h*W/H
    x = min(max(c*1920 - w/2, 0), 1920-w); y = (1080-h)*.8
    im = im.resize((W, H), Image.LANCZOS, box=(x, y, x+w, y+h))
    if dt < .12: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), .85*(1-dt/.12))
    return im

def quadro(n, raw):
    t = n/FPS; im = tela_preta(t) if raw is None else comemora(raw, INI + t - TB)
    im.paste(mosca, (W-56-150, 150), mosca); return im

def ler(ini, dur=None):
    return ["ffmpeg","-v","error","-ss",str(ini)] + (["-t",str(dur)] if dur else []) + ["-i","assets/bruto.mp4","-f","rawvideo","-pix_fmt","rgb24","-r",str(FPS),"-"]

def audio():
    q = lambda f: ["-i", "assets/" + f]
    ms = lambda s: f"adelay={round(s*1000)}:all=1"
    dur = TB + FIM - INI
    fc = (f"[0]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000,{ms(VOZ)}[v];"
          f"[1]aresample=48000,loudnorm=I=-15:TP=-2:LRA=11,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={FIM-INI-.9}:d=0.9,{ms(TB)}[m];"
          f"[2]volume=9dB,{ms(VOZ+.05)}[a];[3]volume=9dB,{ms(VOZ+3.5)}[b];[4]volume=-3dB,{ms(TB-1.0)}[c];[5]volume=-4dB,{ms(TB)}[d];[6]volume=-3dB,{ms(TB-PICO)}[e];"
          f"[v][m][a][b][c][d][e]amix=inputs=7:normalize=0,alimiter=limit=0.9:level=0,apad,atrim=0:{dur}")
    ent = q("voz.mp3")+q("music/trilha.mp3")+sum((q(f"sfx-limpo/{x}.wav") for x in ("tecla1","tecla2","riser","impacto","whoosh")), [])
    subprocess.run(["ffmpeg","-v","error","-y",*ent,"-filter_complex",fc,"-ar","48000","saida/mix.wav"], check=True)
    med = subprocess.run(["ffmpeg","-hide_banner","-i","saida/mix.wav","-af","loudnorm=I=-14:TP=-1:LRA=11:print_format=json","-f","null","-"], capture_output=True, text=True).stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}")+1])
    g = -14 - float(m["input_i"]); print("mix", m["input_i"], "LUFS, pico", m["input_tp"], "ganho", round(g, 2))
    subprocess.run(["ffmpeg","-v","error","-y","-i","saida/mix.wav","-af",f"volume={g}dB,alimiter=limit=0.89:level=0","-ar","48000","saida/som.wav"], check=True)
PICO = 0.45         # pico do whoosh dentro do arquivo

os.makedirs("saida", exist_ok=True)
if "--quadros" in sys.argv:
    for s in sys.argv[sys.argv.index("--quadros")+1].split(","):
        t = float(s); raw = None if t < TB else subprocess.run(ler(INI+t-TB, .05), capture_output=True).stdout[:1920*1080*3]
        quadro(round(t*FPS), raw).save(f"saida/q-{t:05.1f}.jpg", quality=88)
elif "--som" in sys.argv: audio()
else:
    audio(); nb, nt = round(TB*FPS), round((TB+FIM-INI)*FPS)
    dec = subprocess.Popen(ler(INI), stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","saida/som.wav",
        "-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",
        "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","pcm_s16le","-shortest","saida/master.mkv"], stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, nt, 16):
            lote = [(n, None if n < nb else dec.stdout.read(1920*1080*3)) for n in range(i, min(i+16, nt))]
            lote = [(n, r) for n, r in lote if r is None or len(r) == 1920*1080*3]
            for im in ex.map(lambda a: quadro(*a), lote): enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); dec.kill()
