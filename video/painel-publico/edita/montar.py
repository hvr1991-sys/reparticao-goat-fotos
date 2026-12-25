"""Gera o site do EDITA AÍ (editor pessoal) a partir dos arquivos do Editor GOAT: python3 edita/montar.py <pasta de saída>
O código do painel é um só. Aqui ficam só a cara (edita.css), a mesa em 3 passos (edita.js), as imagens e as trocas de texto abaixo.
Texto trocado que sumiu do original para a montagem na hora, para nunca publicar com a marca do canal."""
import glob, json, os, re, shutil, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sai = sys.argv[1]
ler = lambda n: open(os.path.join(RAIZ, n), encoding="utf-8").read()

TROCAS = {
    "index.html": [("(aba Camadas)", "(aba Textos e fotos)"), 
        ("<title>EDITOR GOAT</title>", "<title>EDITA AÍ</title>"),
        ('<meta name="theme-color" content="#000000">', '<meta name="theme-color" content="#161616">'),
        (re.compile(r'<div class="loginHero".*?(?=<div class="loginForms">)', re.S), "@HEROI@"),
        ('<span class="marca lfMarca">EDITOR<img src="logo-goat.png" alt="GOAT" width="66" height="40"></span>', '<span class="wm lfMarca" role="img" aria-label="EDITA AÍ">EDITA A<i></i></span>'),
        ("Edição completa, edição rápida e o cardápio de estilos do canal.", "Use o seu e-mail e a sua senha."),
        ('<span class="marca" aria-label="Editor GOAT">EDITOR<img src="logo-goat.png" alt="" width="66" height="40"></span>', '<span class="wm" role="img" aria-label="EDITA AÍ">EDITA A<i></i></span>'),
        ('<span class="selo">Um original GOAT</span>', ""),
        ("O Claude edita no estilo do canal.", "O Claude edita para você."),
        ("O canal pode usar esta imagem.", "Eu posso usar este vídeo."),
        ("ana@canalgoat.com.br", "ana@exemplo.com"),
        ("Ceará 1994, a final da Copa do Brasil", "Ex.: Viagem de fim de ano"),
        ("QUERO CONTINUAR AQUI EM 2027!", "ESCREVA A FRASE AQUI"), ("CORINTHIANS SOBRE A SÉRIE A DE 2027", "QUEM DISSE"),
        (re.compile(r'<label><input type="radio" name="mosca" value="unifor".*?Sem mosca</label>'), '<label><input type="radio" name="mosca" value="sem" checked form="f"> Sem logo</label><label><input type="radio" name="mosca" value="propria" form="f"> Meu logo</label>'),
        ('<span class="k">Mosca</span>', '<span class="k">Logo</span>'), ('aria-label="Mosca"', 'aria-label="Logo no canto do vídeo"'),
        ("Vinheta GOAT no final", "Vinheta no final"),
        ("Pedidos <button", "Meus vídeos <button"), ("Nenhum pedido ainda.", "Nenhum vídeo ainda."),
        ("Escolha os vídeos brutos (um ou vários): eles entram em sequência na linha do tempo.", "Escolha um ou mais vídeos. Eles entram em sequência na linha do tempo."),
        ('placeholder="Colar link do Google Drive"', 'placeholder="ou cole um link (Drive, X, Instagram)"'),
        ("alças amarelas", "pontas brancas"),
        ("<h3>Ordem de produção</h3>", "<h3>Resumo</h3>"), (">Produzir</button>", ">Exportar vídeo</button>"),
        ("<h3>Recentes</h3>", "<h3>Meus vídeos</h3>"), ("Estilos do cardápio", "Estilos para começar"),
        ('<script src="app.js"></script>', '<script src="edita.js"></script>\n<script src="app.js"></script>'),
        ("</head>", '<link rel="stylesheet" href="edita.css">\n</head>'),
    ],
    "app.js": [('const API = "/api/goat-video"', 'const API = "https://producao-goat.vercel.app/api/edita"'), ('"EDITOR GOAT": toda ação passa por /api/goat-video', '"EDITA AÍ": toda ação passa por /api/edita'),
        ('goat: "GOAT", amarelo: "GOAT amarelo", propria: S.mosca?.nome || "própria (envie o arquivo)", sem: "sem mosca"', 'propria: S.mosca?.nome || "meu logo (envie o arquivo)", sem: "sem logo"'), ('{ unifor: "GOAT + Unifor", ', "{ "),
        ("Envie o arquivo da mosca ou escolha outra opção.", "Envie o arquivo do logo ou escolha “Sem logo”."), ("Enviando a mosca…", "Enviando o logo…"), ("Mosca pronta: ", "Logo pronto: "), ("Falha ao enviar a mosca.", "Falha ao enviar o logo."),
        ('S.bruto.length + " bruto"', 'S.bruto.length + (S.bruto.length > 1 ? " vídeos" : " vídeo")'), ('S.apoio.length + " apoio"', 'S.apoio.length + (S.apoio.length > 1 ? " materiais" : " material")'), ('["Título", $("#titulo")', '["Nome", $("#titulo")'),
        ("Nenhum pedido ainda.", "Nenhum vídeo ainda."), ("acompanhe em Pedidos.", "acompanhe em Meus vídeos."), ("vinheta GOAT no final: só no 16:9", "vinheta: não existe no EDITA AÍ")],
    "editor.js": [('"X",', '"Lados",'), ('"Y",', '"Altura",'), ('"Escala do vídeo"', '"Vídeo dentro do quadro"'), ('"Escala %"', '"Zoom %"'),
        ("i ? \"amarelo\" : \"branco\")", 'i ? "branco" : "branco")'), ('C = undefined; C = padrao("aspas")', 'C = undefined; C = padrao("sem")'), ('  C = padrao("aspas");\n  sincronizar();\n  const NOME', '  C = padrao("sem");\n  sincronizar();\n  const NOME'),
        ('$("#go").textContent = "Produzir"', '$("#go").textContent = "Exportar vídeo"'),
        ('{ unifor: "tarjas/mosca-goat-unifor.png", goat: "tarjas/mosca-goat.png", amarelo: "tarjas/logo-amarelo.png" }', "{}"), ('{ goat: "tarjas/mosca16-goat.png", amarelo: "tarjas/mosca16-amarelo.png" }', "{}")],
    "linha.js": [("pontas amarelas", "pontas brancas")], "linha2.js": [("#5fb053", "#ffffff"), ('`Camadas ${f + 1}` : "Camadas"', '`Textos e fotos ${f + 1}` : "Textos e fotos"')],
    "camadas.js": [], "quadro.js": [], "lance.js": [], "sw.js": [("EDITOR GOAT", "EDITA AÍ")],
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
for n in ["edita.css", "edita.js", "icone-192.png", "icone-512.png", "favicon.png", "favicon.ico"]: shutil.copy(os.path.join(AQUI, n), sai)
for d, fs in (("tarjas", glob.glob(AQUI + "/tarjas/*.png")), ("fonts", [f for f in glob.glob(RAIZ + "/fonts/*") if "Goatsark" not in f]), ("refs", glob.glob(RAIZ + "/refs/*"))):
    os.makedirs(os.path.join(sai, d), exist_ok=True)
    for f in fs: shutil.copy(f, os.path.join(sai, d))
json.dump({"name": "EDITA AÍ", "short_name": "EDITA AÍ", "start_url": "/", "display": "standalone", "background_color": "#161616", "theme_color": "#161616",
           "icons": [{"src": f"icone-{t}.png", "sizes": f"{t}x{t}", "type": "image/png"} for t in (192, 512)]}, open(os.path.join(sai, "manifest.webmanifest"), "w"), ensure_ascii=False)
print("montado em", sai)
