"""Gera index.html (HyperFrames) e dados/sfx.json do 'Duelo no Botão' (Vini x João Monteiro).
Tempos já no vídeo cortado (dados/mapa.json). Estilo: referência 'Apresentador com motion editorial vermelho'
trocada para as cores GOAT (preto, amarelo #FFD318, creme #F3EBDD)."""
import json

DUR_BASE = 128.98
O = 7.6        # abertura com nome do quadro + regras (antes da fala)
RA = 129.0     # ranking final (tempo do vídeo cortado)
FIM = round(O + RA + 4.2, 2)  # ranking final segura até aqui
mapa = json.load(open("dados/mapa.json"))
cortes = [o for a, b, o in mapa][1:]

# posições no quadro (base 1080x1920): rosto e topo da cabeça
VINI = (252, 930)
JOAO = (895, 905)

H = []   # html
J = []   # js
S = []   # efeitos sonoros [arquivo, tempo, ganho dB]
uid = [0]


def nid(p):
    uid[0] += 1
    return f"{p}{uid[0]}"


def sfx(nome, t, g=0):
    S.append([nome, round(t, 3), g])


# ---------- câmera: zoom alternado nas emendas (suave ~0,45 s) ----------
z, ult = 1.0, -9
J.append('tl.set("#cam", { scale: 1 }, 0);')
for t in cortes:
    if t - ult < 0.6:
        continue
    z = 1.1 if z == 1.0 else 1.0
    J.append(f'tl.to("#cam", {{ scale: {z}, duration: 0.45, ease: "power2.out" }}, {t});')
    ult = t


def shake(t, f=1.0):
    J.append(f'tl.fromTo("#shk", {{ x: 0, rotation: 0 }}, {{ keyframes: {{ x: [0, {-18*f:.0f}, {13*f:.0f}, {-7*f:.0f}, 3, 0], '
             f'rotation: [0, -0.5, 0.4, -0.2, 0, 0] }}, duration: 0.32, ease: "none", immediateRender: false }}, {t + 0.02});')


def flash(t, o=0.5):
    J.append(f'tl.fromTo("#flash", {{ opacity: {o} }}, {{ opacity: 0, duration: 0.18, ease: "power2.out", immediateRender: false }}, {t});')


# ---------- tela cheia de tipografia (fundo preto, letras entram com desfoque/deslize) ----------
def tela(l1, l2, a, b, fundo="#0b0b0b", c1="#F3EBDD", c2="#FFD318", tam=230, som="hit-a", sai="papel"):
    i = nid("tl")
    letras = lambda s, cls: "".join(f'<span class="lt {cls}">{c if c != " " else "&nbsp;"}</span>' for c in s)
    H.append(f'<div class="tela" id="{i}" style="background:{fundo}"><div class="tx" style="font-size:{tam}px">'
             f'<div style="color:{c1}">{letras(l1, i + "a")}</div><div style="color:{c2}">{letras(l2, i + "b")}</div></div></div>')
    J.append(f'tl.set("#{i}", {{ opacity: 1 }}, {a});')
    J.append(f'tl.fromTo(".{i}a", {{ opacity: 0, x: -90, filter: "blur(18px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.22, stagger: 0.035, ease: "power3.out", immediateRender: false }}, {a + 0.02});')
    J.append(f'tl.fromTo(".{i}b", {{ opacity: 0, x: 90, filter: "blur(18px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.22, stagger: 0.035, ease: "power3.out", immediateRender: false }}, {a + 0.14});')
    J.append(f'tl.fromTo("#{i} .tx", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {b - a:.2f}, ease: "none", immediateRender: false }}, {a});')
    sfx(som, a, -2)
    flash(a, 0.35)
    if sai == "papel":
        tira(b - 0.18)
        J.append(f'tl.set("#{i}", {{ opacity: 0 }}, {b});')
    else:
        J.append(f'tl.set("#{i}", {{ opacity: 0 }}, {b});')
        sfx("swipe-b", b - 0.1, -4)


def tira(t, dir=1):
    """faixa de papel creme que atravessa a tela na diagonal (transição da referência)."""
    i = nid("tr")
    H.append(f'<div class="tira" id="{i}"></div>')
    x0, x1 = (-1500, 1500) if dir > 0 else (1500, -1500)
    J.append(f'tl.fromTo("#{i}", {{ x: {x0}, opacity: 1 }}, {{ x: {x1}, duration: 0.42, ease: "power2.inOut", immediateRender: false }}, {t});')
    J.append(f'tl.set("#{i}", {{ opacity: 0 }}, {t + 0.43});')
    sfx("papel", t, -6)


# ---------- cartão de pergunta no topo (pílula + 2 linhas: creme / amarelo) ----------
def pergunta(n, l1, l2, a, b, lado=1, d2=0.2):
    i = nid("q")
    fs = lambda t: min(124, int(880 / (0.43 * len(t))))
    H.append(f'<div class="perg" id="{i}"><div class="pil">PERGUNTA {n}</div><div class="l1" style="font-size:{fs(l1)}px">{l1}</div><div class="l2" style="font-size:{fs(l2)}px">{l2}</div></div>')
    dx = -70 * lado
    J.append(f'tl.fromTo("#{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.01, immediateRender: false }}, {a});')
    J.append(f'tl.fromTo("#{i} .pil", {{ scale: 0, rotation: -12 }}, {{ scale: 1, rotation: -3, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }}, {a});')
    J.append(f'tl.fromTo("#{i} .l1", {{ x: {dx}, opacity: 0, filter: "blur(14px)" }}, {{ x: 0, opacity: 1, filter: "blur(0px)", duration: 0.28, ease: "power3.out", immediateRender: false }}, {a + 0.08});')
    J.append(f'tl.fromTo("#{i} .l2", {{ x: {-dx}, opacity: 0, filter: "blur(14px)" }}, {{ x: 0, opacity: 1, filter: "blur(0px)", duration: 0.28, ease: "power3.out", immediateRender: false }}, {a + d2});')
    J.append(f'tl.to("#{i}", {{ opacity: 0, y: -40, duration: 0.18, ease: "power2.in" }}, {b - 0.18});')
    sfx(["swipe-a", "swipe-c", "swipe-d", "gelo"][n % 4], a - 0.05, -5)
    sfx("ui", a + 0.02, -9)


# ---------- resposta: círculo desenhado à mão no rosto + palavra manuscrita ----------
def resposta(txt, quem, a, b, certo=True, palavra_x=None, palavra_y=520):
    """resposta escrita à mão: entra só DEPOIS de a palavra ser dita (sem círculo no rosto)."""
    i = nid("r")
    px = palavra_x if palavra_x is not None else 380
    risco = '<div class="risco"></div>' if not certo else '<div class="subl"></div>'
    H.append(f'<div class="hand" id="{i}w" style="left:{px}px;top:{palavra_y}px">{txt}{risco}</div>')
    J.append(f'tl.fromTo("#{i}w", {{ opacity: 0, scale: 0.6, rotation: -14 }}, {{ opacity: 1, scale: 1, rotation: -5, duration: 0.26, ease: "back.out(2.4)", immediateRender: false }}, {a});')
    if not certo:
        J.append(f'tl.fromTo("#{i}w .risco", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.18, ease: "power2.out", immediateRender: false }}, {a + 0.24});')
    else:
        J.append(f'tl.fromTo("#{i}w .subl", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.22, ease: "power2.out", immediateRender: false }}, {a + 0.24});')
    J.append(f'tl.to("#{i}w", {{ opacity: 0, duration: 0.15 }}, {b - 0.15});')
    sfx("rabisco", a, -9)
    sfx("certo" if certo else "erro", a + 0.05, -6 if certo else -8)


def palavra(txt, a, b, x, y, seta=None, rot=-6, tam=92):
    """palavra solta manuscrita com seta desenhada (ref.: 'EU' com traço de seta)."""
    i = nid("p")
    H.append(f'<div class="hand" id="{i}" style="left:{x}px;top:{y}px;font-size:{tam}px">{txt}</div>')
    J.append(f'tl.fromTo("#{i}", {{ opacity: 0, scale: 0.5, rotation: {rot - 10} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.25, ease: "back.out(2.2)", immediateRender: false }}, {a});')
    J.append(f'tl.to("#{i}", {{ opacity: 0, duration: 0.15 }}, {b - 0.15});')
    if seta:
        (x0, y0), (x1, y1) = seta
        mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.35, (y0 + y1) / 2 - (x1 - x0) * 0.35
        ang = __import__("math").atan2(y1 - my, x1 - mx)
        import math
        h1 = (x1 - 38 * math.cos(ang - 0.5), y1 - 38 * math.sin(ang - 0.5))
        h2 = (x1 - 38 * math.cos(ang + 0.5), y1 - 38 * math.sin(ang + 0.5))
        H.append(f'<svg class="circ" id="{i}s" viewBox="0 0 1080 1920"><path d="M {x0} {y0} Q {mx:.0f} {my:.0f} {x1} {y1} M {h1[0]:.0f} {h1[1]:.0f} L {x1} {y1} L {h2[0]:.0f} {h2[1]:.0f}" '
                 f'stroke="#FFFFFF" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>')
        J.append(f'tl.set("#{i}s", {{ opacity: 1 }}, {a});')
        J.append(f'tl.fromTo("#{i}s path", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.3, ease: "power2.out", immediateRender: false }}, {a + 0.1});')
        J.append(f'tl.to("#{i}s", {{ opacity: 0, duration: 0.15 }}, {b - 0.15});')
    sfx("rabisco", a, -10)


def selo(txt, a, b, x, y, rot=-7, cor="#FFD318", fg="#0b0b0b", tam=74, som="hit-b"):
    i = nid("s")
    H.append(f'<div class="selo" id="{i}" style="left:{x}px;top:{y}px;font-size:{tam}px;background:{cor};color:{fg}">{txt}</div>')
    J.append(f'tl.fromTo("#{i}", {{ opacity: 0, scale: 2.2, rotation: {rot + 8} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.2, ease: "power4.out", immediateRender: false }}, {a});')
    J.append(f'tl.to("#{i}", {{ opacity: 0, scale: 0.8, duration: 0.15, ease: "power2.in" }}, {b - 0.15});')
    sfx(som, a, -6)
    shake(a, 0.6)


def placar(a, b, n1, p1, n2, p2, nota=""):
    i = nid("pl")
    H.append(f'<div class="placar" id="{i}"><div class="pn">{n1}</div><div class="pp" id="{i}a">{p1}</div><div class="px">×</div>'
             f'<div class="pp" id="{i}b">{p2}</div><div class="pn">{n2}</div>{f"<div class=pnt>{nota}</div>" if nota else ""}</div>')
    J.append(f'tl.fromTo("#{i}", {{ opacity: 0, y: -60, rotationX: 70 }}, {{ opacity: 1, y: 0, rotationX: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false }}, {a});')
    J.append(f'tl.fromTo(["#{i}a", "#{i}b"], {{ scale: 1.8 }}, {{ scale: 1, duration: 0.25, stagger: 0.12, ease: "power4.out", immediateRender: false }}, {a + 0.15});')
    J.append(f'tl.to("#{i}", {{ opacity: 0, y: -40, duration: 0.18, ease: "power2.in" }}, {b - 0.18});')
    sfx("placar", a, -6)
    sfx("hit-b", a + 0.15, -10)


# ================= roteiro (tempos do vídeo cortado; a abertura entra antes, em tl, e o resto vai em tm a partir de O) =================
JC, SC = J, S          # conteúdo
JI, SI = [], []        # abertura

# ---------- placar fixo no canto superior esquerdo (na linha da mosca, sem encostar nela) ----------
VALS_V = [0, 1, 2, 3, 5, 7]
VALS_J = [0, 2, 5, 8, 11]
spans = lambda q, vals: "".join(f'<span class="pv" id="pf{q}{v}">{v}</span>' for v in vals)
H.append(f'<div id="pfix"><div class="pfn">VINI</div><div class="pfv" id="pfV">{spans("V", VALS_V)}<div class="pmais" id="pmV"></div></div>'
         f'<div class="pfx">×</div><div class="pfv" id="pfJ">{spans("J", VALS_J)}<div class="pmais" id="pmJ"></div></div><div class="pfn">JOÃO</div></div>')
J.append('tl.set(["#pfV0", "#pfJ0"], { opacity: 1 }, 0);')
J.append('tl.fromTo("#pfix", { opacity: 0, y: -50, rotationX: 70 }, { opacity: 1, y: 0, rotationX: 0, duration: 0.35, ease: "back.out(1.8)", immediateRender: false }, 0.0);')
J.append(f'tl.to("#pfix", {{ opacity: 0, duration: 0.01 }}, {RA});')
sfx("placar", 0.0, -9)
atual = {"V": 0, "J": 0}


def ponto(q, novo, t, mais=None):
    """troca o número do placar fixo: o antigo sobe e sai, o novo cai batendo; '+N' amarelo salta ao lado."""
    velho = atual[q]
    atual[q] = novo
    J.append(f'tl.to("#pf{q}{velho}", {{ opacity: 0, y: -50, duration: 0.14, ease: "power2.in" }}, {t});')
    J.append(f'tl.fromTo("#pf{q}{novo}", {{ opacity: 0, y: 60, scale: 1.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }}, {t + 0.1});')
    J.append(f'tl.fromTo("#pfix", {{ scale: 1 }}, {{ keyframes: {{ scale: [1, 1.12, 1] }}, duration: 0.3, ease: "power2.out", immediateRender: false }}, {t + 0.1});')
    if mais:
        i = nid("pm")
        cx = 206 if q == "V" else 338
        H.append(f'<div class="pmais2" id="{i}" style="left:{cx - 70}px">{mais}</div>')
        J.append(f'tl.fromTo("#{i}", {{ opacity: 0, y: 30, scale: 0.5 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.25, ease: "back.out(2.5)", immediateRender: false }}, {t + 0.12});')
        J.append(f'tl.to("#{i}", {{ opacity: 0, y: -30, duration: 0.25 }}, {t + 1.6});')
    sfx("placar", t + 0.1, -5)
    sfx("hit-b", t + 0.12, -12)


# ---------- pergunta 1 (Zidane): o João aperta no meio; a pergunta fica inteira na tela ----------
pergunta(1, "ZIDANE, EXPULSO NA FINAL DE 2006,", "DEU CABEÇADA EM QUAL ITALIANO?", 0.05, 8.6, d2=5.9)
selo("JOÃO APERTOU!", 2.3, 4.6, 290, 1240, rot=-5, tam=84, som="hit-c")
ponto("V", 1, 9.5, "+1")

pergunta(2, "CAMPEÃO DA CHAMPIONS", "EM 2025 E 2026?", 14.9, 19.1)
palavra("aperta e depois pensa", 19.25, 23.3, 210, 470, seta=((560, 590), (510, 720)), rot=-4, tam=96)
resposta("PSG", None, 23.95, 25.25, certo=True, palavra_x=440, palavra_y=520)
ponto("V", 2, 24.0, "+1")

pergunta(3, "QUEM VENCEU A COPA AMÉRICA", "DE 2021 NO MARACANÃ?", 25.3, 31.2, lado=-1)
resposta("Chile?", None, 31.2, 32.7, certo=False, palavra_x=400, palavra_y=520)
resposta("Argentina", None, 33.7, 37.2, certo=True, palavra_x=330, palavra_y=500)
ponto("V", 3, 33.75, "+1")

pergunta(4, "CHAMPIONS DE 2012", "NOS PÊNALTIS EM MUNIQUE?", 37.4, 47.1)
resposta("Chelsea", None, 47.12, 50.6, palavra_x=400, palavra_y=520)
ponto("V", 5, 47.2, "+2")
palavra("a pressão pega", 51.5, 54.35, 300, 500, seta=((430, 600), (300, 740)), rot=-5, tam=96)

pergunta(5, "QUEM SOU EU? GOLEIRO", "ÍDOLO DO GALO", 54.5, 62.62, lado=-1)
resposta("Victor", None, 62.64, 65.0, palavra_x=380, palavra_y=500)
ponto("J", 2, 62.7, "+2")
selo("RODADA 2 = 2 PONTOS", 69.05, 72.6, 120, 330, rot=-4, tam=70, som="hit-a")
selo("RODADA 3 = 3 PONTOS", 70.45, 73.1, 330, 460, rot=3, cor="#F3EBDD", tam=70, som="hit-b")

pergunta(6, "3 CHAMPIONS SEGUIDAS", "COM O REAL MADRID?", 76.3, 81.64)
resposta("Zidane", None, 81.65, 83.0, palavra_x=380, palavra_y=520)
ponto("V", 7, 81.7, "+2")
pergunta(7, "QUEM A ISLÂNDIA ELIMINOU", "NA EURO 2016?", 83.0, 93.9, lado=-1)
selo("PEDIU PRA TROCAR", 93.95, 95.9, 210, 330, rot=-5, tam=72, som="hit-b")
pergunta(8, "GOL DO TÍTULO DA ESPANHA", "NA COPA DE 2026?", 97.1, 102.2)
resposta("Ferran Torres", None, 102.25, 103.55, palavra_x=250, palavra_y=520)
ponto("J", 5, 102.3, "+3")
pergunta(9, "ATACANTE INGLÊS ARTILHEIRO", "NA ARÁBIA EM 25/26?", 103.6, 110.68, lado=-1)
resposta("Toney", None, 110.7, 111.55, palavra_x=380, palavra_y=520)
ponto("J", 8, 110.75, "+3")

tela("VIROU!", "8 × 7", 111.55, 112.5, tam=260, som="hit-c")
selo("RODADA FINAL · VALE 3", 113.9, 115.1, 150, 330, rot=-4, tam=66, som="hit-a")
pergunta(10, "5 GOLS EM 9 MINUTOS", "CONTRA O WOLFSBURG?", 115.15, 121.8)
resposta("Lewandowski", None, 121.82, 123.0, palavra_x=300, palavra_y=520)
ponto("J", 11, 121.9, "+3")

# vitória: polaroide tremida com o quadro congelado (ref.: moldura de polaroide)
PV = 122.9
H.append('<div class="pola-bg" id="polbg"></div><div class="pola" id="pola"><img src="assets/img/vitoria.jpg" alt="João Monteiro comemora a vitória" />'
         '<div class="pt"><span style="color:#0b0b0b">JOÃO</span> <span style="color:#c99a00">VENCEU</span></div></div>')
J.append(f'tl.fromTo("#polbg", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15, immediateRender: false }}, {PV});')
J.append(f'tl.fromTo("#pola", {{ opacity: 0, scale: 1.6, rotation: 10 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: 0.3, ease: "power4.out", immediateRender: false }}, {PV});')
J.append(f'tl.fromTo("#pola", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -5, 4, -3, 5, -2, 0], y: [0, 3, -4, 2, -3, 4, 0] }}, duration: 0.5, ease: "steps(6)", repeat: 2, immediateRender: false }}, {PV + 0.3});')
J.append(f'tl.to(["#pola", "#polbg"], {{ opacity: 0, duration: 0.01 }}, 124.45);')
sfx("shutter", PV - 0.02, -4)
sfx("epico", PV + 0.02, -6)
flash(PV, 0.7)
shake(PV)
tela("DE", "VIRADA!", 124.5, 125.7, tam=300, som="hit-a", sai="corte")
palavra("o dono do jogo perdeu", 126.8, 128.95, 140, 480, seta=((330, 600), (250, 730)), rot=-5, tam=96)

# ranking final (ref.: tela fixa de fechamento com marca, título 2 linhas e botão)
H.append('''<div id="rank">
  <div class="rt1">RANKING</div><div class="rt2">DUELO NO BOTÃO</div>
  <div class="rl" id="rl1"><span class="rp">1º</span><span class="rn">JOÃO MONTEIRO</span><span class="rv">1 V</span></div>
  <div class="rl" id="rl2"><span class="rp">2º</span><span class="rn">VINI</span><span class="rv">0 V</span></div>
  <div class="rsub">atualizado a cada duelo</div>
  <div class="rbt">QUEM ENCARA O PRÓXIMO? →</div>
</div>''')
tira(RA - 0.2, dir=-1)
J.append(f'tl.set("#rank", {{ opacity: 1 }}, {RA});')
J.append(f'tl.fromTo(".rt1", {{ opacity: 0, x: -120, filter: "blur(16px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }}, {RA + 0.1});')
J.append(f'tl.fromTo(".rt2", {{ opacity: 0, x: 120, filter: "blur(16px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }}, {RA + 0.25});')
J.append(f'tl.fromTo("#rl1", {{ opacity: 0, x: -200 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }}, {RA + 0.7});')
J.append(f'tl.fromTo("#rl2", {{ opacity: 0, x: -200 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }}, {RA + 1.0});')
J.append(f'tl.fromTo(".rsub", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3, immediateRender: false }}, {RA + 1.4});')
J.append(f'tl.fromTo(".rbt", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }}, {RA + 1.7});')
J.append(f'tl.fromTo(".rbt", {{ scale: 1 }}, {{ scale: 1.05, duration: 0.6, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }}, {RA + 2.1});')
sfx("riser", RA - 1.2, -10)
sfx("hit-c", RA + 0.1, -5)
sfx("placar", RA + 0.7, -6)
sfx("placar", RA + 1.0, -6)
sfx("swipe-d", RA + 1.6, -8)

# ================= abertura (tempo absoluto 0..O): nome do quadro + regras que eles falam no vídeo =================
J, S = JI, SI
tela("DUELO", "NO BOTÃO", 0.0, 1.35, tam=250, sai="corte")
REG = [("APERTOU O BOTÃO,", "RESPONDE NA HORA"), ("ERROU?", "O PONTO VAI PRO ADVERSÁRIO"),
       ("RODADA 1 VALE 1 PONTO,", "A 2 VALE 2 E A 3 VALE 3"), ("NÃO SABE?", "PODE PEDIR PRA TROCAR")]
H.append('<div id="regras"><div class="rg-vs"><span>VINI</span> <b>×</b> <span>JOÃO MONTEIRO</span></div><div class="rg-pil">AS REGRAS</div>'
         + "".join(f'<div class="rg" id="rg{k}"><div class="rgn">{k + 1}</div><div class="rgt"><span>{a}</span> <b>{b}</b></div></div>' for k, (a, b) in enumerate(REG))
         + '</div>')
J.append('tl.set("#regras", { opacity: 1 }, 1.35);')
J.append('tl.fromTo(".rg-vs", { opacity: 0, y: -40, filter: "blur(14px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }, 1.4);')
J.append('tl.fromTo(".rg-pil", { scale: 0, rotation: -12 }, { scale: 1, rotation: -3, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }, 1.7);')
sfx("hit-b", 1.4, -6)
sfx("ui", 1.72, -8)
for k in range(4):
    t = 2.25 + k * 0.75
    J.append(f'tl.fromTo("#rg{k}", {{ opacity: 0, x: {-140 if k % 2 == 0 else 140}, filter: "blur(16px)" }}, {{ opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out", immediateRender: false }}, {t});')
    J.append(f'tl.fromTo("#rg{k} .rgn", {{ scale: 2.2 }}, {{ scale: 1, duration: 0.25, ease: "power4.out", immediateRender: false }}, {t + 0.05});')
    sfx(["swipe-a", "swipe-c", "gelo", "swipe-d"][k], t - 0.05, -7)
    sfx("placar", t + 0.08, -9)
J.append(f'tl.fromTo("#regras", {{ scale: 1 }}, {{ scale: 1.04, duration: {O - 1.35:.2f}, ease: "none", immediateRender: false }}, 1.35);')
tira(O - 0.2)
J.append(f'tl.set("#regras", {{ opacity: 0 }}, {O});')
J.append(f'tl.fromTo("#grain", {{ x: 0, y: 0 }}, {{ keyframes: {{ x: [0, -90, 60, -140, 110, 0], y: [0, 70, -110, 40, -60, 0] }}, duration: 0.4, ease: "steps(6)", repeat: {int(FIM / 0.4) - 1} }}, 0);')
J, S = JC, SC

# som: conteúdo deslocado por O
SOM = [[n, round(t, 3), g] for n, t, g in SI] + [[n, round(t + O, 3), g] for n, t, g in SC]
JS = "\n".join(JI) + "\nconst tm = gsap.timeline();\n" + "\n".join(l.replace("tl.", "tm.", 1) for l in JC) + f"\ntl.add(tm, {O});"

CSS = open("estilo.css").read()
html = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{FIM}" data-width="1080" data-height="1920">
  <div id="shk">
  <div id="cam">
    <video id="pres" class="clip" src="assets/video/base.mp4" data-start="{O}" data-duration="{DUR_BASE}" data-track-index="0" muted playsinline></video>
  </div>
  {"".join(H)}
  </div>
  <div id="grain"></div>
  <img id="mosca" src="assets/img/mosca-goat.png" alt="Canal GOAT" />
  <div id="flash"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{JS}
tl.set({{}}, {{}}, {FIM});
window.__timelines["main"] = tl;
</script>
</body>
</html>
'''
open("index.html", "w").write(html)
json.dump(SOM, open("dados/sfx.json", "w"))
print("ok", len(SOM), "efeitos, duração", FIM)
