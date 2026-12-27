"""Bundesliga 26/27 rodada a rodada: monta index.html a partir de dados.json. Tempos em batidas (125 BPM); movimento em anima.js, aparência em estilo.css."""
import json,html
BT=60/125
D=json.load(open('dados.json'));T=D['tab'];J=D['jogos']
N={'FC Augsburg':('FCA','AUGSBURG'),'Union Berlin':('FCU','UNION BERLIN'),'Werder Bremen':('SVW','WERDER BREMEN'),'Borussia Dortmund':('BVB','DORTMUND'),'SV Elversberg':('ELV','ELVERSBERG'),'Eintracht Frankfurt':('SGE','FRANKFURT'),'SC Freiburg':('SCF','FREIBURG'),'Hamburger SV':('HSV','HAMBURGO'),'TSG Hoffenheim':('TSG','HOFFENHEIM'),'1. FC Köln':('KOE','COLÔNIA'),'RB Leipzig':('RBL','LEIPZIG'),'Bayer Leverkusen':('B04','LEVERKUSEN'),'Mainz 05':('M05','MAINZ'),'Borussia Mönchengladbach':('BMG','M’GLADBACH'),'Bayern Munich':('FCB','BAYERN'),'SC Paderborn':('SCP','PADERBORN'),'Schalke 04':('S04','SCHALKE 04'),'VfB Stuttgart':('VFB','STUTTGART')}
R=range(1,15); lider={r:T[str(r)][0][0] for r in R}
troca=[r for r in R if r>1 and lider[r]!=lider[r-1]]; assert troca==[2,3,4,5,6,10,14]
def jogo(r,a,b):
    g=next(g for g in J[str(r)] if g[0]==a and g[3]==b); return f'{N[a][1]} <b>{g[1]} X {g[2]}</b> {N[b][1]}',(a,b)
dest={1:jogo(1,'Bayern Munich','VfB Stuttgart'),7:jogo(7,'SC Freiburg','Bayern Munich'),8:jogo(8,'Bayern Munich','Borussia Dortmund'),9:jogo(9,'RB Leipzig','FC Augsburg'),11:jogo(11,'SC Paderborn','Schalke 04'),12:jogo(12,'SV Elversberg','VfB Stuttgart'),13:jogo(13,'TSG Hoffenheim','Bayern Munich')}
# batida de cada rodada
ini={};b=12.
for r in R: ini[r]=b; b+=4 if r in troca[:-1] else 3
ini[14]+=1; FT=ini[14]+8; FIM=FT+18; DUR=round(FIM*BT,3)
esc=lambda k,c='':f'<img class="esc {c}" src="assets/esc/{k}.svg">'
pos={t:[next(i for i,x in enumerate(T[str(r)]) if x[0]==t) for r in R] for t in N}
pts={t:[next(x[1] for x in T[str(r)] if x[0]==t) for r in R] for t in N}
LIN=56
rows=''.join(f'<div class="row" id="r-{k}" style="transform:translateY({pos[t][0]*LIN}px)">{esc(k)}<span class="nome">{n}</span><span class="set up" id="u-{k}">▲</span><span class="set dn" id="d-{k}">▼</span>'+''.join(f'<span class="pts" id="p-{k}-{r}">{pts[t][r-1]}</span>' for r in R if r==1 or pts[t][r-1]!=pts[t][r-2])+'</div>' for t,(k,n) in N.items())
nums=''.join(f'<div class="pn {"z1" if i<=4 else "z2" if i==16 else "z3" if i>16 else ""}" style="top:{(i-1)*LIN}px">{i}</div>' for i in range(1,19))
def placa(r):
    if r in troca: k,n=N[lider[r]]; return f'<div class="aviso lid" id="a{r}"><i class="cabo"></i><div class="pl">{esc(k)}<div><small>NOVO LÍDER</small><b>{n}</b></div></div></div>'
    t,(a,c)=dest[r]; return f'<div class="aviso" id="a{r}"><i class="cabo"></i><div class="pl jg">{esc(N[a][0])}<div><small>DESTAQUE DA RODADA</small><span>{t}</span></div>{esc(N[c][0])}</div></div>'
alvo='<svg class="alvo" viewBox="-100 -100 200 200"><g class="g1"><circle r="92" fill="none" stroke="#E0231C" stroke-width="7" stroke-dasharray="130 26 60 18"/></g><g class="g2"><circle r="74" fill="none" stroke="#f6efd9" stroke-width="10" stroke-dasharray="80 12"/><circle r="74" fill="none" stroke="#0b0b0f" stroke-width="3" stroke-dasharray="4 9"/></g><circle r="58" fill="#E0231C"/><g class="g3"><circle r="44" fill="none" stroke="#0b0b0f" stroke-width="7" stroke-dasharray="58 11"/></g><circle r="30" fill="#0b0b0f"/><circle r="17" fill="#E0231C"/><circle r="8" fill="#0b0b0f"/></svg>'
mola=lambda x:f'<svg class="mola" style="left:{x}px" viewBox="0 0 60 200" preserveAspectRatio="none"><path d="M30 0 '+' '.join(f'L{8 if i%2 else 52} {8+i*14}' for i in range(14))+' L30 200" fill="none" stroke="#0b0b0f" stroke-width="15"/><path d="M30 0 '+' '.join(f'L{8 if i%2 else 52} {8+i*14}' for i in range(14))+' L30 200" fill="none" stroke="#f6efd9" stroke-width="7"/></svg>'
anel='<svg class="anel" viewBox="0 640 1331 170"><path d="M-6 762 L748 700" stroke="#0b0b0f" stroke-width="44"/><path d="M-6 762 L744 700" stroke="#f6efd9" stroke-width="30"/><path d="M-6 768 L744 706" stroke="#8b8f98" stroke-width="8"/></svg>'
aguia=lambda i:f'<div class="aguia" id="{i}"><img class="corpo" src="assets/img/aguia.webp">{mola(215)}{mola(395)}{mola(560)}<div class="anx">{anel}</div><div class="cab"><div class="anx">{anel}</div><img src="assets/img/aguia.webp"><div class="olho">{alvo}</div></div></div>'
arv=lambda i:f'<img class="arv" id="{i}" src="assets/img/arvore.webp">'
card=lambda i,cls,t:f'<div class="cartaz {cls}" id="{i}"><i class="cabo"></i><div class="pl">{t}</div></div>'
fim4=T['14'][:4]; assert [x[1] for x in fim4]==[31,30,30,29]
top=''.join(f'<div class="cartaz mini" id="t{i}"><i class="cabo"></i><div class="pl"><em>{i+1}º</em>{esc(N[x[0]][0])}<b>{N[x[0]][1]}</b><small>{x[1]} PTS</small></div></div>' for i,x in enumerate(fim4) if i)
sfx=[('impacto',0.1,.5),('swipe',2.2,.45),('whoosh',2.4,.4),('fino',5,.35),('whoosh',5.6,.4),('hud',7.4,.45),('impacto',8,.35),('riser',9.3,.35),('impacto-epico',12,.5)]
for r in R:
    if r>1: sfx.append(('impacto' if r in troca else 'foto',ini[r],.4 if r in troca else .35)); 
    sfx.append(('swipe',ini[r]+.45,.3))
sfx+=[('riser',ini[14]-2.3,.4),('impacto-epico',ini[14]+2,.6),('whoosh',FT-.3,.5),('impacto',FT+2,.55),('foto',FT+3,.4),('foto',FT+3.5,.4),('foto',FT+4,.4),('fino',FT+5,.35),('hud',FT+6,.35)]
import wave
dur=lambda f:(lambda w:w.getnframes()/w.getframerate())(wave.open(f'assets/sfx-limpo/{f}.wav'))
som=f'<audio id="trilha" src="assets/music/trilha.mp3" data-start="0" data-duration="{DUR}" data-media-start="0.479" data-track-index="50" data-volume="0.5"></audio>'+''.join(f'<audio id="fx{i}" src="assets/sfx-limpo/{f}.wav" data-start="{max(0,b*BT):.3f}" data-duration="{min(dur(f),DUR-b*BT):.3f}" data-track-index="{60+i%8}" data-volume="{v}"></audio>' for i,(f,b,v) in enumerate(sfx))
K={k:{'p':pos[t],'q':pts[t]} for t,(k,n) in N.items()}
json.dump(dict(ini=ini,FT=FT,DUR=DUR),open('tempos.json','w'))
neve='<div class="neve">'+'<i></i>'*46+'</div>'
page=f'''<!doctype html><html lang="pt-BR"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><title>Bundesliga 26/27</title><script src="assets/gsap.min.js"></script><link rel="stylesheet" href="estilo.css"></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<div id="palco">
<section id="c1"><div class="ceu"></div><div id="mundo">
<div class="chao" id="chao1"></div><img id="portao" src="assets/img/portao.webp"><div id="kombi"><img src="assets/img/kombi.webp"><span>GOAT</span></div>
<img id="to1" class="torc" src="assets/img/torc1.webp">{card('k1','',"14<br><small>RODADAS</small>")}{card('k2','am',"5<br><small>LÍDERES</small>")}<img id="to2" class="torc" src="assets/img/torc2.webp">{card('k3','',"QUEM<br>LIDEROU?")}{card('k4','pt',"18<br><small>CLUBES</small>")}</div>
<div id="voo"><div class="faixa">BUNDESLIGA 26/27</div><i></i><img src="assets/img/aviao.webp"></div>
{aguia('ag1')}{arv('v1')}{arv('v2')}
{card('g1','gig',"BUNDES<br>LIGA<small>26/27</small>")}{card('g2','gig am',"RODADA<br><small>A RODADA</small>")}</section>
<section id="c3"><div class="ceu"></div><div class="chao" id="chao3"></div><img id="portao3" src="assets/img/portao.webp"><img id="to5" class="torc" src="assets/img/torc2.webp">
<div id="voo3"><div class="faixa">VOLTA EM JANEIRO</div><i></i><img src="assets/img/aviao.webp"></div>
{neve}<div class="cartaz" id="camp"><i class="cabo"></i><div class="pl">{esc('B04')}<div><small>LÍDER NA PAUSA DE INVERNO</small><b>LEVERKUSEN</b><em>31 PONTOS</em></div></div></div>{top}
{aguia('ag3')}<img id="to6" class="torc" src="assets/img/torc2.webp">{arv('v3')}</section>
<section id="c2"><div class="ceu"></div><div id="cam2"><img id="portao2" src="assets/img/portao.webp"><img id="to3" class="torc" src="assets/img/torc1.webp">
<div id="rod"><i class="cabo"></i><div class="pl"><span>RODADA</span><div id="nr">{''.join(f'<b id="n{r}" class="{'d2' if r>9 else ''}">{r}</b>' for r in R)}</div></div></div><div id="tit">BUNDESLIGA<br>26/27</div>
{neve}<div id="poster"><i class="fita f1"></i><i class="fita f2"></i><div id="cab"><span>CLUBE</span><span>PTS</span></div><div id="tab">{nums}{rows}</div><div id="leg"><span><i class="z1"></i>CHAMPIONS</span><span><i class="z2"></i>PLAYOFF</span><span><i class="z3"></i>REBAIXAMENTO</span></div></div>
{''.join(placa(r) for r in R)}<img id="to4" class="torc" src="assets/img/torc2.webp"></div></section>
<div id="clarao"></div>
</div>
<div id="ret"></div><div id="grao"></div><div id="vin"></div><img id="mosca" src="assets/img/mosca-goat.png">{som}</div>
<script>const BT={BT},LIN={LIN},INI={json.dumps(ini)},TROCA={json.dumps(troca)},K={json.dumps(K)},FT={FT},FIM={FIM};</script><script src="anima.js"></script></body></html>'''
open('index.html','w').write(page); print(DUR,ini,FT)
