"""Versão sem narração: inventa o tempo de cada palavra (cortes na batida da trilha, tempo de leitura garantido) e cria n0..n8 em silêncio.
Uso: python3 sem_voz.py && python3 gerar.py. Com narração, gravar assets/voz/n0..n8.mp3 e rodar tempos.py no lugar deste."""
import json, math, os, re, subprocess
norm = lambda w: re.sub(r"[^\w]", "", w.lower())
grade = lambda t: .325 + math.ceil((t - .325) * 3 - .02) / 3  # colcheia de "Christmas Rap" (90 BPM)
D, R = json.load(open("dados.json")), {c["id"]: c["txt"].split() for c in json.load(open("roteiro.json"))}
os.makedirs("assets/voz", exist_ok=True)
def mudo(n, d): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{d:.3f}", f"assets/voz/{n}.mp3"], check=True)
VIN = 13 / 3 + .325 - 1 / 3
mudo("n0", VIN - .4)
P, S = {"mudo": True, "n0": [[w, .1 * i, .1 * i + .1] for i, w in enumerate(R["n0"])]}, VIN
for c in D["cenas"]:
    ws = R[c["voz"]]; n = [norm(w) for w in ws]; cur, ini = 0, []
    for b in c["batidas"]:
        cur = n.index(norm(b["de"]), cur); ini.append(cur); cur += 1
    chaves, eventos = set(), set()
    for k, b in enumerate(c["batidas"]):
        pos = ini[k]
        for m, (_, w) in enumerate(b["keys"]):
            j = n.index(norm(w), pos); pos = j + 1; eventos.add(j)
            if m: chaves.add(j)
        for x in ("tag", "cartao"):
            if b.get(x): eventos.add(n.index(norm(b[x][1]), ini[k]))
    t, ult, o = .05, -9, []
    for j, w in enumerate(ws):
        if j in ini[1:]: t = grade(max(t, ult + (2.2 if c is D["cenas"][-1] else 1.15)) + S + .08) - S - .08  # batida nova entra .12 s antes da palavra
        elif j in chaves: t = max(t, ult + .8)
        if j in eventos: ult = t
        d = .09 + .035 * len(n[j]); o.append([w, round(t, 3), round(t + d, 3)]); t += d
    fim = grade(S + .5 + max(t, ult + 1.2 + (.6 if c is D["cenas"][-1] else 0)))
    mudo(c["voz"], fim - S - .5); P[c["voz"]] = o; S = fim
json.dump(P, open("palavras.json", "w"), ensure_ascii=False)
