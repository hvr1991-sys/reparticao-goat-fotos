#!/usr/bin/env python3
"""Planos de impacto prontos para o HyperFrames (receitas adaptadas do Video Shotcraft, Apache 2.0).
Uso: python3 video/motion/planos/montar.py spec.json pasta_da_peca
spec: {"formato":"9:16","cor":"#FF5B2E","fundo":"#0E0E12","planos":[ {plano}, ... ]}
Cada plano: {"tipo":..., "dur":2.4, "imagem":"foto.jpg", "foco":[50,35], ...}  (foco = % do quadro onde está o assunto;
"texto_em":"topo" ou "base"; "zoom" muda a força do zoom-seco e do corte3)
  zoom-seco  imagem, texto        plano aberto e zoom seco no foco
  congelado  imagem, texto        foto viva, congela, circula o foco e escreve ao lado (circulo: raio em % da largura)
  contador   valor, texto         número que bate a cada golpe até o valor
  corte3     imagem, texto        três cortes, cada um mais perto do foco
  grade      imagens (4)          quatro cenas ao mesmo tempo, entrando em sequência
  mascara    imagem, texto        a imagem aparece dentro de uma palavra gigante (até 7 letras) e depois toma a tela
  tiras      imagem, texto        três fatias diagonais da mesma imagem
  virada     frente, verso        cartão que vira ("frente"/"verso": texto ou caminho de imagem)
Caminhos das imagens são relativos ao spec. Vídeo: tire os quadros antes (ffmpeg -ss T -i v.mp4 -frames:v 1 q.jpg).
Depois: npx hyperframes check <pasta> && npx hyperframes render <pasta> -o planos.mp4
Só números e frases que o cliente passou. Em close de rosto deixe sem texto ou use texto_em. Confira nos quadros que nada cobre rosto."""
import json, os, shutil, sys
if len(sys.argv) != 3: sys.exit(__doc__)
aqui = os.path.dirname(os.path.abspath(__file__)); spec, out = sys.argv[1:]
s = json.load(open(spec, encoding="utf-8")); base = os.path.dirname(os.path.abspath(spec))
W, H = {"9:16": (1080, 1920), "4:5": (1080, 1350), "1:1": (1080, 1080), "16:9": (1920, 1080)}[s.get("formato", "9:16")]
TIPOS = {"zoom-seco": ["imagem"], "congelado": ["imagem"], "contador": ["valor"], "corte3": ["imagem"], "grade": ["imagens"],
         "mascara": ["imagem", "texto"], "tiras": ["imagem"], "virada": ["frente", "verso"]}
ass = os.path.join(out, "assets"); os.makedirs(ass, exist_ok=True); n = 0
def copia(c):
    global n
    p = os.path.join(base, c)
    if not os.path.isfile(p): sys.exit("não achei a imagem: " + c)
    n += 1; nome = "i%d%s" % (n, os.path.splitext(c)[1].lower()); shutil.copy(p, os.path.join(ass, nome)); return "assets/" + nome
ext = (".jpg", ".jpeg", ".png", ".webp")
if not s.get("planos"): sys.exit("faltam os planos")
t = 0
for i, p in enumerate(s["planos"]):
    if p.get("tipo") not in TIPOS: sys.exit("plano %d: tipo precisa ser um de %s" % (i + 1, ", ".join(TIPOS)))
    for k in TIPOS[p["tipo"]]:
        if p.get(k) in (None, "", []): sys.exit("plano %d (%s): falta %s" % (i + 1, p["tipo"], k))
    if p.get("imagem"): p["imagem"] = copia(p["imagem"])
    if p["tipo"] == "grade":
        if len(p["imagens"]) != 4: sys.exit("grade precisa de 4 imagens")
        p["imagens"] = [copia(x) for x in p["imagens"]]
    for k in ("frente", "verso"):
        if str(p.get(k, "")).lower().endswith(ext): p[k] = {"img": copia(p[k])}
    if p["tipo"] == "mascara" and len(p["texto"]) > 7: sys.exit("mascara: use uma palavra de até 7 letras")
    p["dur"] = max(1.6, float(p.get("dur", 2.6))); p["em"] = round(t, 3); t += p["dur"]
shutil.copy(os.path.join(aqui, "..", "vendor", "gsap.min.js"), ass)
shutil.copy(os.path.join(aqui, "..", "..", "tools", "fontes", "BarlowCondensed-Bold.ttf"), ass)
h = open(os.path.join(aqui, "modelo.html"), encoding="utf-8").read()
for k, v in {"__W__": W, "__H__": H, "__DUR__": round(t, 3), "__FUNDO__": s.get("fundo", "#0E0E12"), "__COR__": s.get("cor", "#FF5B2E")}.items(): h = h.replace(k, str(v))
h = h.replace("__SPEC__", json.dumps(s["planos"], ensure_ascii=False).replace("</", "<\\/"))
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(h)
json.dump({"paths": {}}, open(os.path.join(out, "hyperframes.json"), "w"))
print("pronto:", out, "| %.1f s" % t, "| cortes em", ", ".join("%.2f" % p["em"] for p in s["planos"]))
