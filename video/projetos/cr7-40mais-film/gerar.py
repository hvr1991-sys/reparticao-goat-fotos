"""Gera index.html (rodar dentro da pasta do projeto)."""
import json
W=json.load(open("dados/narracao.words.json"));W=W if isinstance(W,list) else W["words"]
W=[list(w.values()) if isinstance(w,dict) else w for w in W]
fix={"-41":"41","-34.":"34.","acelerou.":"acelerou!","gols.":"gols!","milésimo.":"milésimo!","contando.":"contando!"}
w2=[]
for t,a,b,*_ in W:
    t=t.strip()
    if t=="o" and w2 and w2[-1][0]=="todo": w2[-1][2]=b;continue
    w2.append([fix.get(t,t),a,b])
for i in range(1,len(w2)):
    if w2[i-1][0]=='fez': w2[i][0]='40:'
    if w2[i-1][0]=='aos': w2[i][0]='41?'
grupos=[];g=[]
for i,w in enumerate(w2):
    g.append(w);fim=w[0][-1] in ".,!?:"
    if fim or len(g)==4 or (i+1<len(w2) and w2[i+1][1]-w[2]>.25) or sum(len(x[0])+1 for x in g)>20: grupos.append(g);g=[]
if g: grupos.append(g)
# junta sobra de uma palavra curta ao grupo anterior quando cabe
r=[]
for g in grupos:
    if r and len(g)==1 and r[-1][-1][0][-1] not in ".!?" and sum(len(x[0])+1 for x in r[-1]+g)<=24: r[-1]+=g
    else: r.append(g)
grupos=r
leg="";js=""
for i,g in enumerate(grupos):
    leg+=f'<div class="lg" id="lg{i}">'+" ".join(f'<span id="lg{i}w{k}">{w[0].upper()}</span>' for k,w in enumerate(g))+"</div>\n"
    ini=g[0][1]; fim=min(g[-1][2]+.5, grupos[i+1][0][1] if i+1<len(grupos) else 99)
    js+=f'tl.set("#lg{i}",{{opacity:1}},{ini:.2f});tl.set("#lg{i}",{{opacity:0}},{fim:.2f});tl.fromTo("#lg{i}",{{y:14}},{{y:0,duration:.14,ease:"power2.out",immediateRender:false}},{ini:.2f});\n'
    for k,w in enumerate(g):
        f=g[k+1][1] if k+1<len(g) else fim
        js+=f'tl.set("#lg{i}w{k}",{{color:"#ffd318"}},{w[1]:.2f});tl.set("#lg{i}w{k}",{{color:"#fff"}},{f:.2f});\n'
bolas="".join(f'<i id="bo{i}" style="left:{(i%15)*62}px;top:{(i//15)*62}px"></i>' for i in range(75))
slots="".join(f'<i id="sl{i}" style="left:{i*105}px"></i>' for i in range(9))
idades="".join(f'<b id="d{i}" style="left:{i*190}px;top:{-i*0}px">{36+i}</b>' for i in range(5))
faixas="".join(f'<i class="fx" id="fx{i}" style="top:{-400+i*330}px"></i>' for i in range(9))
vel="".join(f'<i class="vl" id="vl{i}" style="top:{180+i*97}px;left:{(i*367)%900}px;width:{220+(i*131)%420}px;height:{6+(i*5)%16}px;opacity:{.25+(i%4)*.2:.2f}"></i>' for i in range(14))
h=open("modelo.tpl").read()
for k,v in dict(LEG=leg,JSLEG=js,BOLAS=bolas,SLOTS=slots,IDADES=idades,FAIXAS=faixas,VEL=vel).items(): h=h.replace("{{"+k+"}}",v)
open("index.html","w").write(h);print(len(grupos),[" ".join(w[0] for w in g) for g in grupos])
