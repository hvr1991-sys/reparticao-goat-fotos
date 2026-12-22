import csv,json,re
from collections import Counter
from base import nassr,pt,nd
G=[]
fix={'198':'103','503':'104','517':'105','518':'109'}
for x in csv.DictReader(open('web/clubs.csv')):
    G.append(dict(n=int(x['Goal_no']),temporada=x['Season'],time=x['Team'],jogo=f"{x['Opponent']} ({x['Venue']}) {x['Result']}",comp=x['Competition'],minuto=fix.get(x['Goal_no'],x['Minute']),fonte='Transfermarkt (até mai/2022)'))
for o,m,c in(('Sheriff (A) 0:2','39','Europa League'),('Everton (A) 1:2','44','Premier League'),('Sheriff (H) 3:0','81','Europa League')):
    G.append(dict(temporada='22/23',time='Manchester United',jogo=o,comp=c,minuto=m,fonte='Wikipedia'))
cl=lambda s:re.sub(r'\{\{[^}]*\}\}|\[\[(?:[^|\]]*\|)?|\]\]','',s)
for x in nassr: G.append(dict(data=nd(x['data']),time='Al Nassr',jogo=cl(x['jogo'])+' '+x['placar'],minuto=x['min'],fonte='Wikipedia'))
P=[dict(x) for x in pt]
P.append(dict(next(x for x in pt if nd(x['data'])=='2026-06-23'),min='39',nota=''))
for x in P: G.append(dict(data=nd(x['data']),time='Portugal',jogo=re.sub(r'\{\{fb(?:-rt)?\|([^}]*)\}\}?',r'\1',x['jogo'])+' '+x['placar'],minuto=x['min'],fonte='Wikipedia'))
def per(m,g):
    a,_,b=m.partition('+'); a=int(a)
    if a>90: return 'prorrogação' if not b else 'acréscimos da prorrogação'
    if b: return {45:'acréscimos 1T',90:'acréscimos 2T'}[a]
    return '1T' if a<=45 else '2T'
# correções pelo Transfermarkt atual (base de eventos de ago/2026), que manda quando a Wikipédia diverge
TM={('2021-06-23','31'):'30',('2026-02-21','80'):'79',('2026-04-29','79'):'76',('2026-05-21','62'):'63',('2026-05-21','80'):'81'}
for g in G:
    k=(g.get('data'),g['minuto'])
    if k in TM: g['minuto']=TM.pop(k); g['fonte']='Transfermarkt (ago/2026)'
def troca(opp,temp,de,para):
    c=[g for g in G if opp in g['jogo'] and g.get('temporada')==temp and g['minuto']==de]
    assert len(c)==1,(opp,de,c); c[0]['minuto']=para; c[0]['fonte']='Transfermarkt (ago/2026)'
troca('Dep','12/13','23','22');troca('Dep','12/13','44','43');troca('Dep','12/13','84','83');troca('Espanyol','15/16','62','61')
assert not TM
for g in G: g['minuto']=g['minuto'].replace("'",'').strip(); g['periodo']=per(g['minuto'],g)
reg=Counter(int(g['minuto']) for g in G if g['periodo'] in('1T','2T'))
p=Counter(g['periodo'] for g in G)
res=dict(total=len(G),times=Counter(g['time'] for g in G),periodos=p,regulamentar={m:reg[m] for m in range(1,91)},
 de76=sum(reg[m] for m in range(76,91))+p['acréscimos 2T'])
if __name__=='__main__':
    print({k:v for k,v in res.items() if k!='regulamentar'})
    for i in range(0,90,10): print([f'{m}:{reg[m]}' for m in range(i+1,i+11)])
    print(reg.most_common(12)); print('faixas',[sum(reg[m] for m in range(a,a+15)) for a in range(1,91,15)])
    print([g['minuto'] for g in G if 'pror' in g['periodo']],Counter(g['minuto'] for g in G if '+' in g['minuto']))
    json.dump(dict(resumo=res,gols=G),open('base-gols.json','w'),ensure_ascii=False,indent=0)
