"""Gera o site do EDITA AÍ (editor pessoal) a partir dos arquivos do Editor GOAT: python3 edita/montar.py <pasta de saída>
O site funciona igual ao Editor GOAT, tela por tela (pedido do dono, dez/2026). Aqui ficam só o nome, o preto e branco (edita.css), as imagens e as trocas abaixo.
Texto trocado que sumiu do original para a montagem na hora, para nunca publicar com a marca do canal."""
import glob, json, os, re, shutil, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sai = sys.argv[1]
ler = lambda n: open(os.path.join(RAIZ, n), encoding="utf-8").read()

TROCAS = {
    "index.html": [
        ("<title>EDITOR GOAT</title>", "<title>EDITA AÍ</title>"),
        (re.compile(r'<div class="loginHero".*?(?=<div class="loginForms">)', re.S), "@HEROI@"),
        ('<span class="marca lfMarca">EDITOR<img src="logo-goat.png" alt="GOAT" width="66" height="40"></span>', '<span class="wm lfMarca" role="img" aria-label="EDITA AÍ">EDITA A<i></i></span>'),
        ("Edição completa, edição rápida e o cardápio de estilos do canal.", "Edição completa, edição rápida e o cardápio de estilos."),
        ('<span class="marca" aria-label="Editor GOAT">EDITOR<img src="logo-goat.png" alt="" width="66" height="40"></span>', '<span class="wm" role="img" aria-label="EDITA AÍ">EDITA A<i></i></span>'),
        ('<span class="selo">Um original GOAT</span>', ""),
        ("O Claude edita no estilo do canal.", "O Claude edita para você."),
        ("O canal pode usar esta imagem.", "Eu posso usar esta imagem."),
        ("Ceará 1994, a final da Copa do Brasil", "Ex.: Viagem de fim de ano"),
        ("ana@canalgoat.com.br", "ana@exemplo.com"),
        ("QUERO CONTINUAR AQUI EM 2027!", "ESCREVA A FRASE AQUI"), ("CORINTHIANS SOBRE A SÉRIE A DE 2027", "QUEM DISSE"),
        (re.compile(r'<label><input type="radio" name="mosca" value="unifor".*?(?=<label><input type="radio" name="mosca" value="propria")'), ""),
        ('name="mosca" value="sem" form="f"', 'name="mosca" value="sem" checked form="f"'),
        ("Vinheta GOAT no final", "Vinheta no final"),
        ("</head>", '<link rel="stylesheet" href="edita.css">\n</head>'),
    ],
    "app.js": [('const API = "/api/goat-video"', 'const API = "https://producao-goat.vercel.app/api/edita"'), ('"EDITOR GOAT": toda ação passa por /api/goat-video', '"EDITA AÍ": toda ação passa por /api/edita'),
        ('unifor: "GOAT + Unifor", goat: "GOAT", amarelo: "GOAT amarelo", ', ""),
        ('$("#vinCell").hidden = fmt() !== "16:9"; // vinheta GOAT no final: só no 16:9', '$("#vinCell").hidden = true; // a vinheta é do canal: não existe aqui')],
    "editor.js": [("i ? \"amarelo\" : \"branco\")", '"branco")'),
        ('{ unifor: "tarjas/mosca-goat-unifor.png", goat: "tarjas/mosca-goat.png", amarelo: "tarjas/logo-amarelo.png" }', "{}"), ('{ goat: "tarjas/mosca16-goat.png", amarelo: "tarjas/mosca16-amarelo.png" }', "{}")],
    "linha.js": [], "linha2.js": [("#5fb053", "#ffffff")], "camadas.js": [], "quadro.js": [], "lance.js": [], "sw.js": [("EDITOR GOAT", "EDITA AÍ")],
}
HEROI = '''<div class="lgArte" aria-hidden="true"><p class="lgNome">EDITA A<i></i></p>
<div class="lgTl"><div class="lgReg"></div><div class="lgF f1"><b style="left:14%;width:22%"></b><b style="left:58%;width:16%"></b></div><div class="lgF f2"><b style="left:0;width:33.5%"></b><b style="left:34%;width:21%"></b><b style="left:55.5%;width:44.5%"></b></div><div class="lgF f3"><b style="left:0;width:55%"></b><b style="left:55.5%;width:44.5%"></b></div></div></div>'''

os.makedirs(sai, exist_ok=True)
for nome, trocas in TROCAS.items():
    s = ler(nome)
    for de, para in trocas:
        n = len(de.findall(s)) if isinstance(de, re.Pattern) else s.count(de)
        if not n: sys.exit(f"{nome}: não achei para trocar: {getattr(de, 'pattern', de)[:80]}")
        s = de.sub(lambda _: para, s) if isinstance(de, re.Pattern) else s.replace(de, para)
    s = s.replace("@HEROI@", HEROI)
    if nome == "index.html":  # amarelo do canal sai da interface; nas opções de cor do texto do vídeo ele continua como cor
        a, b = s.split("</style>", 1); a = re.sub("#ffd318|#ffe066|#ffdc45|#ffde4d", "#f4f4f4", a, flags=re.I).replace("255,211,24", "255,255,255"); s = a + "</style>" + b
    if nome == "linha2.js": s = s.replace("#ffd318", "#ffffff")
    resto = [m for m in re.findall(r".{0,30}(?:canal goat|editor goat|goat\.png|um original|goat + unifor).{0,30}", re.sub(r"<style>.*?</style>", "", s, flags=re.S), re.I) if "producao-goat" not in m]
    if resto: sys.exit(f"{nome}: sobrou marca do canal: {resto[:3]}")
    open(os.path.join(sai, nome), "w", encoding="utf-8").write(s)
for n in ["edita.css", "icone-192.png", "icone-512.png", "favicon.png", "favicon.ico"]: shutil.copy(os.path.join(AQUI, n), sai)
for d, fs in (("tarjas", glob.glob(AQUI + "/tarjas/*.png")), ("fonts", [f for f in glob.glob(RAIZ + "/fonts/*") if "Goatsark" not in f]), ("refs", glob.glob(RAIZ + "/refs/*"))):
    os.makedirs(os.path.join(sai, d), exist_ok=True)
    for f in fs: shutil.copy(f, os.path.join(sai, d))
json.dump({"name": "EDITA AÍ", "short_name": "EDITA AÍ", "start_url": "/", "display": "standalone", "background_color": "#161616", "theme_color": "#161616",
           "icons": [{"src": f"icone-{t}.png", "sizes": f"{t}x{t}", "type": "image/png"} for t in (192, 512)]}, open(os.path.join(sai, "manifest.webmanifest"), "w"), ensure_ascii=False)
print("montado em", sai)
