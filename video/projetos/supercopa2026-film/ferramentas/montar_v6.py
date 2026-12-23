"""v6 (ajuste 6): troca só os textos (e o tremor/impacto de cada batida) da composição v5. ferramentas/index-v5.html + ferramentas/textos_v6.js -> index.html"""
import os
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); s = open(A + '/ferramentas/index-v5.html').read(); js = open(A + '/ferramentas/textos_v6.js').read()
def troca(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
def bloco(ini, fim, b):
    global s
    i = s.index(ini); j = s.index(fim, i); s = s[:i] + b + s[j:]
troca('*{margin:0;', '@font-face{font-family:"GOAT";font-weight:900;src:url("assets/fonts/BarlowCondensed-Black.woff2") format("woff2")}\n*{margin:0;')
bloco('.t{position:absolute', '#vin{', '''#cena{position:absolute;inset:0;background:#000;transform-origin:50% 50%}
#esc{position:absolute;left:0;right:0;bottom:0;height:1100px;opacity:0;background:linear-gradient(180deg,rgba(0,0,0,0),rgba(0,0,0,.78) 48%,rgba(0,0,0,.9))}
.l{position:absolute;white-space:nowrap;font-family:"GOAT";font-weight:900;line-height:1;perspective:1500px;visibility:hidden}
.l i{display:inline-block;font-style:normal;white-space:pre;will-change:transform;-webkit-background-clip:text;background-clip:text;color:transparent;background-repeat:no-repeat;padding:0 .012em;margin:0 -.004em}
.l.m{font-family:"Montserrat";font-weight:600}
.br i{background-image:linear-gradient(105deg,rgba(255,211,24,0) 35%,#ffd318 50%,rgba(255,211,24,0) 65%),linear-gradient(180deg,#fff 22%,#aab6cf 58%,#f4f7ff 82%)}
.ou i{background-image:linear-gradient(105deg,rgba(255,255,255,0) 35%,#fff 50%,rgba(255,255,255,0) 65%),linear-gradient(180deg,#fff0a0 16%,#ffd318 45%,#e79a00 72%,#ffd93d 88%)}
.ve i{background-image:linear-gradient(105deg,rgba(255,255,255,0) 35%,#fff 50%,rgba(255,255,255,0) 65%),linear-gradient(180deg,#eafff2 18%,#46e08c 55%,#17a860 80%)}
.pt i{background:none;color:#0b0b0b}
.rolo{display:inline-block;position:relative;overflow:hidden;height:1em;vertical-align:top;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 16%,#000 88%,transparent 100%)}
#faixa{position:absolute;background:#ffd318;visibility:hidden}
#vivo{position:absolute;border-radius:50%;background:#e01515;visibility:hidden}
#bola{display:block;width:100%;height:100%}
''')
troca('<div id="bm" class="ab">', '<div id="cena"><div id="bm" class="ab">')
troca(' <canvas id="fx" width', ' <div id="esc"></div>\n <canvas id="fx" width')
troca('<div id="txt" class="ab" data-layout-ignore></div>', '<div id="txt" class="ab" data-layout-ignore><div id="faixa"></div><div id="vivo"></div></div></div>')
bloco('/* ---------- textos: [de', '/* ---------- rostos:', js.split('//@@DRAW')[0])
bloco(' // textos e feixes', ' // logo final e mosca', js.split('//@@DRAW')[1].strip('\n') + '\n')
troca('/* v5 (ajuste 5)', '/* v6 (ajuste 6): textos gigantes, um movimento diferente por frase, com impacto de luz e tremor (ferramentas/textos_v6.js). Base da v5')
open(A + '/index.html', 'w').write(s)
