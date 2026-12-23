#!/usr/bin/env python3
"""Monta index.html: textos e tempos (em batidas de 125 BPM) aqui; aparência em estilo.css, movimento em anima.js."""
import json, pathlib, wave
A = pathlib.Path(__file__).parent
BT = 60 / 125; FIM = 176; DUR = round(FIM * BT, 3)
n = [0]
def v(src, ini, fim, pos=0, extra=''):
    n[0] += 1
    return f'<video id="v{n[0]}" class="clip" src="assets/video/{src}.mp4" muted playsinline data-start="{ini*BT:.3f}" data-duration="{(fim-ini)*BT:.3f}" data-media-start="{pos}" data-track-index="{n[0]}" {extra}></video>'
IC = {'ok': '<path d="M5 13l5 5L20 6"/>', 'seta': '<path d="M4 12h16m-6-6l6 6-6 6"/>', 'baixa': '<path d="M12 4v11m-5-5l5 5 5-5M5 20h14"/>', 'cur': '<path d="M5 3l5 16 2.6-6.6L19 10z"/>', 'elo': '<path d="M10 14a4 4 0 006 0l3-3a4 4 0 00-6-6l-1 1M14 10a4 4 0 00-6 0l-3 3a4 4 0 006 6l1-1"/>',
 'pe': '<rect x="7" y="3" width="10" height="18" rx="2.5"/>', 'deita': '<rect x="3" y="7" width="18" height="10" rx="2.5"/>', 'voz': '<path d="M4 10v4M8 7v10M12 4v16M16 8v8M20 11v2"/>', 'vai': '<path d="M21 4L3 11l6 3 3 6z"/><path d="M9 14l5-4"/>'}
ic = lambda k: f'<svg viewBox="0 0 24 24">{IC[k]}</svg>'
def cena(id, dentro, x='', solto=''): return f'<div class="cena" id="{id}" {x}><div class="lente" id="{id}L"><div class="mundo" id="{id}M">{dentro}</div></div>{solto}</div>'
digita = lambda t: ''.join(f'<s>{c}<b></b></s>' for c in t)
tela = lambda f, x, y, w, h, e, st='': f'<div class="rec" style="width:{w*e:.0f}px;height:{h*e:.0f}px;{st}"><img src="assets/tela/{f}.jpg" alt="" style="left:{-x*e:.1f}px;top:{-y*e:.1f}px;width:{1440*e:.0f}px"></div>'

# 2 · link da live
fontes = ['YouTube', 'HLS', 'RTMP', 'SRT', 'Sinal do estúdio']
s2 = cena('s2', f'''<h1 class="a cen" id="s2t" style="top:250px;font-size:112px">Cole o link da live</h1>
<div class="pil" id="barra" style="left:290px;top:452px;width:1340px;height:150px"></div><div class="a elo" id="elo">{ic("elo")}</div><div class="val" id="bv" style="left:436px;top:502px">youtube.com/watch?v=…</div><div class="val" id="bd" style="left:436px;top:502px">{digita("youtube.com/live/supercopa")}</div>
<div class="bt" id="ini" style="left:1318px;top:474px;width:290px;height:106px;font-size:38px">Iniciar</div><div class="bt k" id="ini2" style="left:1318px;top:474px;width:290px;height:106px;font-size:34px;opacity:0">{ic("ok")}No ar</div>
<div class="chs" id="chs">{"".join(f'<p id="ch{i}">{t}</p>' for i, t in enumerate(fontes))}</div>''')

# 3 · agenda
jogos = [('14:15', 'Bayern x Leverkusen', 'Bundesliga', 'encerrado'), ('16:20', 'Al Ahli x Al Nassr', 'Supercopa Saudita', 'agendado'), ('19:50', 'Goiás x Ceará', 'Brasileirão Série B', 'agendado')]
s3 = cena('s3', '''<h1 class="a" id="s3t" style="left:130px;top:300px;font-size:104px">Ou deixe<br>na agenda</h1><p class="a" id="s3p" style="left:136px;top:548px;font-size:32px;line-height:1.45;color:var(--c)">A captura começa sozinha<br>10 minutos antes do jogo.</p>
<div class="rel h" id="rel"><span id="hr">16:06</span></div>''' + ''.join(f'<div class="jg" id="jg{i}" style="top:{196+i*236}px"><b class="h">{h}</b><h3>{t}</h3><p>{c}</p><u class="sit" id="st{i}">{s}</u></div>' for i, (h, t, c, s) in enumerate(jogos)) + '<u class="sit viva" id="stv"><i></i>Capturando agora</u>', 'style="perspective:2200px"', '<div id="onda3"></div>')

# 4 · painel ao vivo (tela real; o vídeo e o medidor andam por cima)
X, Y = 240, 128
s4 = cena('s4', f'''<div id="tela" style="left:{X}px;top:{Y}px"><img src="assets/tela/ao0.jpg" alt="">{v("ao", 30.5, 46.2, 0, 'style="left:49px;top:63px;width:883px;height:497px"')}<i id="med"></i><i id="medm"></i><p id="medt">Empolgação do áudio: +<span id="db">0</span> dB acima do normal da partida.</p></div>''', '', '<div class="leg" id="l4" style="left:120px;top:940px">Assiste ao jogo inteiro por você</div><div class="leg cl" id="l4b" style="left:120px;top:940px">Mede o grito do narrador</div>')

# 5 · como acha o gol
s5 = cena('s5', f'''<h1 class="a cen" id="s5t" style="top:176px;font-size:92px">Lê o placar da transmissão</h1><h1 class="a cen" id="s5u" style="top:176px;font-size:92px;opacity:0">Três sinais, um gol</h1>
<div id="plc">{v("placar", 45.8, 58.8, 1.3, 'style="width:1542px;height:150px"')}</div>
<div class="sn" id="sn0" style="left:300px"><div class="voz">{"".join(f'<i class="oz"></i>' for _ in range(44))}</div><h3>Grito</h3><p>narrador e torcida</p></div><div class="sn" id="sn1" style="left:750px"><div class="mini"></div><h3>Placar</h3><p>mudou na tela</p></div><div class="sn" id="sn2" style="left:1200px"><div class="jan">{v("m3", 52, 60.2, 0)}</div><h3>Câmera</h3><p>troca de plano e replay</p></div>
<div id="gol"><u>GOL</u><h1>72’ Cristiano Ronaldo</h1></div>''')

# 6 · o corte pronto e a qualidade
s6 = cena('s6', f'''<div class="cart" id="kt" style="left:470px;top:300px">{tela("l1", 951, 1311, 439, 147, 2.232, 'opacity:1" id="k1')}{tela("l2", 951, 1212, 439, 246, 2.232, 'opacity:0" id="k2')}<i id="kb"></i></div><h1 class="a cen" id="s6t" style="top:120px;font-size:84px">O corte aparece na lista</h1>''')
s6b = f'<div class="cena" id="s6b"><div id="cel">{v("cel", 65.2, 80.4, 0)}</div><div class="leg cl q" id="q0">1920 × 1080</div><div class="leg cl q" id="q1">60 quadros por segundo</div><div class="leg q" id="q2">Mesma qualidade da transmissão</div><div class="bt" id="gv" style="left:560px;top:850px;width:800px;height:116px;font-size:38px">Gerar vertical seguindo a bola</div><div class="bt k" id="gv2" style="left:560px;top:850px;width:800px;height:116px;font-size:38px;opacity:0">{ic("ok")}Vertical pronto</div></div>'

# 7 · deitado vira vertical: a janela segue o caminho calculado pelo motor (assets/motor.json)
s7 = f'''<div class="cena" id="s7"><h1 class="a" id="r7" style="left:110px;top:118px;font-size:84px">O mesmo lance, dois formatos</h1><div id="hz">{v("hz", 79.8, 114, 0)}<div id="som1"></div><div id="som2"></div><div id="jan"></div></div><div id="vt">{v("vt", 79.8, 114, 0)}</div>
<div class="leg cl" id="l7a">{ic("pe")}A câmera segue a bola</div><div class="leg cl" id="l7b">{ic("pe")}e o rosto do jogador</div><p class="fm" id="fh">{ic("deita")}16:9</p><p class="fm" id="fv">{ic("pe")}9:16</p></div>'''
cols = [('t1', "GOL 60’ Toney"), ('t2', "GOL 88’ Mané"), ('t3', 'Corte manual')]
s7b = '<div class="cena" id="s7b">' + ''.join(f'<div class="col" id="c{i}" style="left:{i*640}px">{v(f, 114, 122.6, 0)}<div class="leg" id="cl{i}">{t}</div></div>' for i, (f, t) in enumerate(cols)) + '</div>'

# 8 · telegram
s8 = cena('s8', f'''<h1 class="a" id="s8t" style="left:150px;top:330px;font-size:112px">E chega<br>no Telegram</h1><p class="a" id="s8p" style="left:156px;top:600px;font-size:34px;line-height:1.45;color:var(--c)">Cada gol vai para os grupos da equipe,<br>deitado e em pé, sem ninguém enviar.</p>
<div class="fone" id="fo" style="left:1130px;top:70px;width:560px;height:1160px"><div class="in ch"><div class="cb"><img src="assets/img/icone.png" alt=""><h3>Gols do Canal GOAT</h3><p>grupo da equipe</p></div>
<div class="ms" id="m0" style="top:150px;width:440px"><div class="mv" style="height:236px">{v("tgh", 124, 134.4, 0)}</div><p>GOL 72’ Cristiano Ronaldo<br><s>Horizontal</s></p></div><div class="ms" id="mm1" style="top:492px;width:330px"><div class="mv" style="height:460px">{v("tgv", 127, 134.4, 0)}</div><p>GOL 72’ Cristiano Ronaldo<br><s>Vertical</s></p></div></div></div>''', 'style="perspective:2200px"')

# 9 · melhores momentos: a régua do jogo; altura = força do lance, a sensibilidade decide quem entra
LN = [(4, 3), (9, 6), (13, 4), (18, 8), (23, 2), (27, 5), (33, 7), (38, 3), (43, 9), (52, 4), (57, 6), (60, 10), (66, 5), (72, 10), (77, 3), (81, 7), (88, 10)]
rx = lambda m: 200 + m * 1520 / 90
s9 = cena('s9', f'''<h1 class="a cen" id="s9t" style="top:120px;font-size:96px">Você escolhe a sensibilidade</h1><h1 class="a cen" id="s9u" style="top:120px;font-size:96px;opacity:0">E o resumo sai sozinho</h1>
<div id="sld"><p style="left:0">menos cortes</p><p style="right:0">mais cortes</p><div class="tr"><i id="tri"></i></div><div id="bol"></div></div><h1 class="a h" id="sv">3</h1>
<div class="reg" id="reg"></div>{"".join(f'<i class="ln" id="ln{i}" style="left:{rx(m)-9:.0f}px;height:{40+f*20}px;top:{770-40-f*20}px"><b></b></i>' for i, (m, f) in enumerate(LN))}<p class="mn9" id="mn0" style="left:200px">0’</p><p class="mn9" id="mn1" style="left:960px">intervalo</p><p class="mn9" id="mn2" style="left:1720px">90’</p>
<div class="rs" id="rs0" style="left:295px"><div class="jan">{v("m2", 141, 150, 0)}</div><h3>Resumo do 1º tempo</h3><p>no intervalo</p></div><div class="rs" id="rs1" style="left:835px"><div class="jan">{v("m3", 142, 150, 0)}</div><h3>Resumo do jogo</h3><p>no apito final</p></div><div class="rs" id="rs2" style="left:1375px;width:250px"><div class="jan" style="width:210px;height:270px">{v("t3", 143, 150, 0)}</div><h3>Teaser</h3><p>em pé</p></div>''')

# 10 · aparelhos
s10 = cena('s10', f'''<h1 class="a cen" id="s10t" style="top:56px;font-size:76px">A equipe toda vê os mesmos cortes</h1><p class="a cen" id="s10p" style="top:150px;font-size:28px;color:var(--c)">Editor de montagem no computador, cortes no celular</p>
<div class="note" id="nt" style="left:150px;top:232px;width:1212px;height:770px"><img src="assets/tela/ed.jpg" alt=""><div id="edv">{v("ed", 149, 160, 0)}</div></div><div class="fone" id="fo2" style="left:1400px;top:206px;width:384px;height:808px"><div class="in"><img src="assets/tela/cel1.jpg" alt=""><img id="fc2" src="assets/tela/cel2.jpg" alt="" style="opacity:0"></div></div>''', 'style="perspective:2200px"')
FL = [['Marcar lance', 'Pausar automáticos', 'Trocar autor', 'Buscar jogador', 'Prévia', 'Salvar vários'], ['Seleção', 'Faca', 'Camadas', 'Texto', 'Tarja', 'Mosca GOAT', 'Legendas', 'Exportar'], ['Jogo ou programa', 'Nome do autor pela ESPN', 'Jogo gravado também', 'Voltar 10 s', 'Área segura']]
s11 = cena('s11', ''.join(f'<div class="fl" id="fl{r}" style="top:{306+r*170}px">' + ''.join(f'<p id="fp{r}{k}" class="{"pr" if (r+k)%3==1 else ""}"><i></i><span>{t}</span></p>' for k, t in enumerate(l)) + '</div>' for r, l in enumerate(FL)))

logo = (A / 'assets/logo.path').read_text()
sF = f'<div class="cena" id="sF"><svg id="goat" viewBox="0 0 1920 1080"><g id="gt"><path fill-rule="evenodd" id="gp" d="{logo}" fill="#fff"/></g></svg><h1 id="edt">Cortes</h1></div>'
frase = lambda i, t, c='': f'<div class="frase {c}" id="f{i}"><p>{t}</p></div>'
abre = '<div class="cena" id="s1">' + frase(0, 'Saiu o gol<u>.</u>') + frase(1, 'O corte sai') + frase(2, 'sozinho<u>.</u>') + '<div id="lock"><h1 id="lockT">GOAT Cortes</h1><img id="lockI" src="assets/img/icone.png" alt=""></div></div><div id="anel"></div>'
fecha = '<div class="cena" id="s12">' + frase(3, 'O jogo rola.', 'm') + frase(4, 'O corte chega.', 'm') + frase(5, 'Deitado e em pé<u>.</u>', 'm') + '</div>'

# sons: (arquivo, batida, volume); todos já preparados com fade em assets/sfx-limpo
SFX = [('fino', 0, .25), ('fino', 2, .25), ('fino', 4, .25), ('hud', 6, .3), ('whoosh', 7.9, .5), ('tick', 10.2, .25), ('tick', 10.8, .25), ('tick', 11.4, .25), ('tick', 12, .25), ('tick', 12.6, .25), ('tick', 13.2, .25), ('whoosh', 14.4, .35), ('click', 17, .75), ('hud', 17.3, .35),
 ('whoosh', 19.8, .4), ('swipe', 21, .3), ('swipe', 21.6, .3), ('swipe', 22.2, .3), ('tick', 24.4, .3), ('tick', 25, .3), ('tick', 25.6, .3), ('tick', 26.2, .3), ('hud', 27, .45), ('whoosh', 29.8, .5), ('fino', 33, .3), ('riser', 36.6, .2), ('whoosh', 39.6, .35), ('hud', 41, .4), ('whoosh', 45.2, .5),
 ('hud', 48.4, .45), ('foto', 51.8, .4), ('swipe', 53.6, .35), ('swipe', 54, .35), ('swipe', 54.4, .35), ('whoosh', 56.8, .45), ('hud', 57.6, .45), ('swipe', 59.6, .3), ('hud', 62, .35), ('click', 65, .75), ('whoosh', 65.2, .5), ('fino', 67.6, .35), ('fino', 69, .35), ('fino', 70.4, .35), ('whoosh', 73.4, .4), ('click', 77.4, .75), ('hud', 77.7, .4), ('whoosh', 79.6, .45),
 ('lapis', 81.6, .3), ('fino', 83, .3), ('foto', 90.4, .4), ('fino', 91, .3), ('whoosh', 101.4, .55), ('hud', 103, .3), ('whoosh', 113.6, .45), ('foto', 114, .4), ('foto', 115.2, .4), ('foto', 116.4, .4), ('whoosh', 122, .4), ('swipe', 123.6, .3), ('hud', 125, .4), ('hud', 128, .4),
 ('whoosh', 133.6, .35), ('tick', 136, .3), ('tick', 136.7, .3), ('tick', 137.4, .3), ('tick', 138.1, .3), ('tick', 138.8, .3), ('whoosh', 140.2, .3), ('swipe', 141.4, .35), ('swipe', 142.6, .35), ('swipe', 143.8, .35), ('whoosh', 149, .4), ('swipe', 153, .3), ('whoosh', 156.4, .35), ('tick', 157, .3), ('tick', 157.7, .3), ('tick', 158.4, .3), ('tick', 159.1, .3), ('tick', 159.8, .3), ('fino', 161, .3), ('fino', 163, .3), ('fino', 165, .3), ('whoosh', 168, .55), ('fino', 170.4, .3)]
DS = {}
for f in {s[0] for s in SFX}:
    w = wave.open(str(A / f'assets/sfx-limpo/{f}.wav')); DS[f] = w.getnframes() / w.getframerate()
som = f'<audio id="trilha" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0.479" data-track-index="200" data-volume="0.4"></audio>' + ''.join(f'<audio id="fx{i}" src="assets/sfx-limpo/{f}.wav" data-start="{b*BT:.3f}" data-duration="{min(DS[f], DUR-b*BT):.3f}" data-track-index="{210+i%6}" data-volume="{vol}"></audio>' for i, (f, b, vol) in enumerate(SFX))
corpo = abre + s2 + s3 + s4 + s5 + s6 + s6b + s7 + s7b + s8 + s9 + s10 + s11 + fecha + sF + f'<div id="cursor">{ic("cur")}</div>' + som
dados = f'const M={(A/"assets/motor.json").read_text()},LN={json.dumps(LN)};\n'
(A / 'index.html').write_text(f'<!doctype html>\n<html lang="pt-BR"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1920, height=1080" />\n<script src="assets/gsap.min.js"></script><style>\n{(A/"estilo.css").read_text()}</style></head><body>\n<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1920" data-height="1080">\n{corpo}\n</div><script>\n{dados}{(A/"anima.js").read_text()}</script></body></html>\n')
print('index.html', DUR, 's,', n[0], 'vídeos,', len(SFX), 'sons')
