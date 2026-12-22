"""Gera index.html a partir de dados/base-gols.json e dados/palavras.json. Uso: python3 gerar.py [--sem-legenda]"""
import json,sys
b=json.load(open('dados/base-gols.json'))['resumo']; W=json.load(open('dados/palavras.json'))
R=[b['regulamentar'][str(m)] for m in range(1,91)]; AC2=b['periodos']['acréscimos 2T']
assert b['total']==991 and min(R)>=1 and sum(R[75:])+AC2==b['de76']
# legenda: grupos de até 4 palavras (o gancho 0–4 s já é a própria pergunta animada na tela)
import math
F=[];cur=[]
for w in W:                                  # frases: quebra em pontuação ou pausa
    if w['start']<4: continue
    if cur and (cur[-1]['w'][-1] in ',.?!' or w['start']-cur[-1]['end']>.25): F.append(cur);cur=[]
    cur.append(w)
F.append(cur); G=[]
for f in F:                                  # cada frase em linhas equilibradas de até ~30 letras
    L=sum(len(x['w'])+1 for x in f); n=math.ceil(L/30); cur=[];ac=0;k=1
    for x in f:
        l=len(x['w'])+1
        if cur and k<n and ac+l/2>L*k/n: G.append(cur);cur=[];k+=1
        cur.append(x); ac+=l
    G.append(cur)
G=[[[x['w'],x['start'],x['end']] for x in g] for g in G]
if '--sem-legenda' in sys.argv: G=[]
h=open('modelo.tpl').read().replace('/*DADOS*/',f"const R={json.dumps(R)},AC2={AC2},T76={b['de76']},LEG={json.dumps(G,ensure_ascii=False)};")
open('index.html','w').write(h)
print(len(G),'grupos de legenda')
