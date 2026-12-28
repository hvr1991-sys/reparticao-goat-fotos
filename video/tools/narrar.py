"""Narração local (Supertonic 3), sem conta e sem crédito, com o jeito de falar frase a frase.
Uso: python3 video/tools/narrar.py roteiro.txt saida.wav --voz M1 [--takes 6] [--sem-conferir] | --teste

roteiro.txt: uma frase por linha. [tom] no começo da linha vale dali em diante; [pausa 0.8] acrescenta silêncio.
    [conversa] Olha isso aqui.
    [empolgado] Ninguém está mexendo nesse computador!
    [pausa 0.5]
    [serio vel=0.95 altura=-1] Acabou a desculpa.
Tons: ver TONS. Ajuste fino por linha: vel (1 = normal), altura (semitons), variacao (semitons), volume (dB).

O modelo não entende instrução de estilo: para cada frase são gravadas várias versões, fica a mais próxima do tom pedido
e a altura/variação que faltar é corrigida. Grava também saida.frases.json (tempos) e, na conferência, saida.words.json."""
import sys, os, re, json, difflib, subprocess, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(AQUI, "..", "kits", "voz")
# tom: (velocidade, altura em semitons, variação da melodia em semitons, volume em dB, pausa depois em s)
TONS = {"neutro": (1, 0, 7, 0, .28), "conversa": (1.06, .3, 8.5, 0, .2), "animado": (1.1, 1.3, 10, 1, .16), "empolgado": (1.16, 2.2, 12.5, 2, .12),
        "urgente": (1.22, 1, 8.5, 1.5, .08), "ironico": (.97, 0, 10, 0, .4), "serio": (.95, -.6, 5, 0, .38), "epico": (.88, -1.2, 8.5, 1, .5),
        "suspense": (.84, -1, 5, -2, .6), "emocionante": (.92, .3, 9, 0, .42), "calmo": (.9, -.5, 5, -1.5, .45), "triste": (.82, -1.2, 3.5, -2.5, .55),
        "baixinho": (.95, -.8, 4, -5, .32)}
CAMPOS = ["vel", "altura", "variacao", "volume"]

def ler(txt):
    itens, tom = [], ("neutro", *TONS["neutro"])
    for n, linha in enumerate(txt.splitlines(), 1):
        linha = linha.strip()
        while m := re.match(r"\[([^\]]+)\]\s*", linha):
            p = "".join(c for c in unicodedata.normalize("NFD", m[1].lower()) if not unicodedata.combining(c)).split(); linha = linha[m.end():]
            if p[0] == "pausa": itens.append(float(p[1].rstrip("s")) if len(p) > 1 else 1.0); continue
            if p[0] not in TONS: sys.exit(f"linha {n}: tom '{p[0]}' não existe. Use: {', '.join(TONS)}")
            v = list(TONS[p[0]])
            for x in p[1:]:
                k, _, y = x.partition("=")
                if k not in CAMPOS: sys.exit(f"linha {n}: '{x}' não existe. Use: {', '.join(CAMPOS)}")
                v[CAMPOS.index(k)] = float(y)
            tom = (p[0], *v)
        if not linha: continue
        if re.search(r"\d", linha): sys.exit(f"linha {n}: escreva números por extenso: {linha}")
        # palavra toda em maiúsculas faz o modelo soletrar/arrastar; sigla curta fica
        itens.append((re.sub(r"\b[A-ZÀ-Ý]{4,}\b", lambda m: m[0].lower(), linha), tom))
    if not any(isinstance(i, tuple) for i in itens): sys.exit("roteiro vazio")
    return itens

def abre(voz):
    global TTS_, EST
    from supertonic import TTS
    TTS_ = TTS(model_dir=os.path.join(KIT, "modelo"), auto_download=False, intra_op_num_threads=1); EST = TTS_.get_voice_style(voz)

def tomada(a):
    import numpy as np
    semente, texto, vel, passos = a; np.random.seed(semente)
    return TTS_.synthesize(texto, voice_style=EST, lang="pt", total_steps=passos, speed=vel)[0][0]

def gravar(itens, voz, takes=6, passos=12):
    import numpy as np, parselmouth
    from concurrent.futures import ProcessPoolExecutor
    from parselmouth.praat import call
    SR = json.load(open(os.path.join(KIT, "modelo", "onnx", "tts.json")))["ae"]["sample_rate"]
    lim = (120, 520) if voz[0] == "F" else (65, 380)
    def melodia(w):
        f = parselmouth.Sound(w.astype(float), SR).to_pitch_ac(time_step=.01, pitch_floor=lim[0], pitch_ceiling=lim[1]).selected_array["frequency"]; f = f[f > 0]
        if len(f) < 8: return None
        s = 12 * np.log2(f / np.median(f)); return float(np.median(f)), float(np.percentile(s, 90) - np.percentile(s, 10))
    def apara(w):
        j = int(SR * .02); e = np.sqrt(np.convolve(w ** 2, np.ones(j) / j, "same")); i = np.flatnonzero(e > e.max() * .012)
        return w[max(0, i[0] - int(.03 * SR)):i[-1] + int(.06 * SR)]
    frases = [i for i in itens if isinstance(i, tuple)]
    fila = [(1000 * n + k, t, min(2, max(.7, 1.15 * tom[1])), passos) for n, (t, tom) in enumerate(frases) for k in range(takes)]
    with ProcessPoolExecutor(os.cpu_count(), initializer=abre, initargs=(voz,)) as p: ws = [(w, melodia(w)) for w in map(apara, p.map(tomada, fila))]
    tomadas = [ws[i:i + takes] for i in range(0, len(ws), takes)]
    base = float(np.median([m[0] for ws in tomadas for _, m in ws if m]))  # altura natural desta voz neste texto
    saida, tempos, pos, n = [], [], 0, 0
    def poe(x):
        nonlocal pos
        saida.append(x); pos += len(x)
    for it in itens:
        if isinstance(it, float): poe(np.zeros(int(it * SR))); continue
        t, (nome, _, alt, var, vol, pausa) = it; ws = tomadas[n]; n += 1
        falta = lambda m: (alt - 12 * np.log2(m[0] / base), var / max(m[1], 1))
        w, m = min(ws, key=lambda x: 99 if not x[1] else abs(falta(x[1])[0]) + 6 * abs(np.log2(falta(x[1])[1])))
        if m:
            d, amp = falta(m); d, amp = float(np.clip(d, -2, 2.5)), float(np.clip(amp, .7, 1.35))  # além disso a voz fica metálica
            if abs(d) > .3 or abs(amp - 1) > .08:
                som = parselmouth.Sound(w.astype(float), SR); man = call(som, "To Manipulation", .01, *lim); pt = call(man, "Extract pitch tier")
                call(pt, "Formula", f"{m[0]} * (self / {m[0]}) ^ {amp} * 2 ^ ({d} / 12)"); call([pt, man], "Replace pitch tier")
                w = call(man, "Get resynthesis (overlap-add)").values[0]
        f = int(.008 * SR); w = w.astype(float).copy(); w[:f] *= np.linspace(0, 1, f); w[-f:] *= np.linspace(1, 0, f)
        ativo = np.abs(w) > .02 * np.abs(w).max(); w *= .08 * 10 ** (vol / 20) / np.sqrt((w[ativo] ** 2).mean())
        tempos.append({"texto": t, "tom": nome, "a": round(pos / SR, 3), "b": round((pos + len(w)) / SR, 3), "melodia": [round(x, 1) for x in melodia(w) or ()]})
        poe(w); poe(np.zeros(int(pausa * SR)))
    x = np.concatenate(saida); return x * min(1, .89 / np.abs(x).max()), SR, tempos

def confere(wav, itens):
    subprocess.run(["python3", os.path.join(AQUI, "transcrever.py"), wav, "--modelo", "small"], check=True, stdout=subprocess.DEVNULL, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"})
    limpa = lambda s: re.findall(r"\w+", s.lower())
    a = limpa(" ".join(i[0] for i in itens if isinstance(i, tuple))); b = limpa(" ".join(w["w"] for w in json.load(open(wav.rsplit(".", 1)[0] + ".words.json"))))
    s = difflib.SequenceMatcher(None, a, b, False); print(f"conferência: {100 * s.ratio():.0f}% das palavras entendidas pelo transcritor")
    for op, i, j, k, l in s.get_opcodes():
        if op != "equal": print(f"  escrito '{' '.join(a[i:j])}' -> ouvido '{' '.join(b[k:l])}'")

if __name__ == "__main__":
    py = os.path.join(KIT, "bin", "python")
    if os.path.realpath(sys.prefix) != os.path.realpath(KIT):
        subprocess.run(["bash", os.path.join(AQUI, "..", "setup-voz.sh")], check=True); os.execv(py, [py, os.path.abspath(__file__), *sys.argv[1:]])
    opt = lambda n, p: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else p
    if "--teste" in sys.argv:
        i = ler("[Épico vel=0.9] GRANDE final na ONU\n[pausa 0.5]\nOutra"); assert i[0][0] == "grande final na ONU" and i[0][1][:2] == ("epico", .9) and i[1] == .5 and i[2][1][0] == "epico"
        f = "O jogo começa hoje, e ninguém quer ficar de fora."; _, _, r = gravar(ler(f"[empolgado] {f}\n[triste] {f}"), "M1", 3, 8); e, t = r
        assert e["melodia"][0] > t["melodia"][0] and e["melodia"][1] > t["melodia"][1] and e["b"] - e["a"] < t["b"] - t["a"], r
        print("ok", e["melodia"], t["melodia"]); sys.exit()
    import soundfile
    ent, sai = sys.argv[1:3]; voz = opt("--voz", "M1").upper()
    if not os.path.exists(os.path.join(KIT, "modelo", "voice_styles", voz + ".json")): sys.exit(f"voz '{voz}' não existe: M1 a M5, F1 a F5")
    itens = ler(open(ent, encoding="utf-8").read()); x, SR, tempos = gravar(itens, voz, int(opt("--takes", 6)))
    soundfile.write(sai, x, SR, subtype="PCM_16"); json.dump(tempos, open(sai.rsplit(".", 1)[0] + ".frases.json", "w"), ensure_ascii=False, indent=1)
    print(f"{sai}: {len(x) / SR:.1f} s, voz {voz}, {len(tempos)} frases")
    if "--sem-conferir" not in sys.argv: confere(sai, itens)
