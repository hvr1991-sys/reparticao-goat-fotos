import json,re,html,collections
s=open('dados/w.html').read()
def clean(c): return re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',c))).strip()
ts=[[[clean(c) for c in re.findall(r'<t[hd][^>]*>.*?(?=<t[hd]|</tr)',r,re.S)] for r in re.findall(r'<tr.*?</tr>',x,re.S)] for x in re.findall(r'<table.*?</table>',s,re.S)]
M=[t for t in ts if len(t)==19 and 'Away' in t[0][0]][0]
F=[t for t in ts if len(t)==19 and t[0][0]=='Pos'][0]
names=[r[0] for r in M[1:]]
res={}
for i,r in enumerate(M[1:]):
  for j,c in enumerate(r[1:]):
    m=re.match(r'(\d+)–(\d+)',c)
    if m: res[names[i],names[j]]=(int(m[1]),int(m[2]))
print(len(res))
K={'Augsburg':'FC Augsburg','Union Berlin':'Union Berlin','Bremen':'Werder Bremen','Dortmund':'Borussia Dortmund','Elversberg':'SV Elversberg','Frankfurt':'Eintracht Frankfurt','Freiburg':'SC Freiburg','Hamburger':'Hamburger SV','Hoffenheim':'TSG Hoffenheim','Köln':'1. FC Köln','Leipzig':'RB Leipzig','Leverkusen':'Bayer Leverkusen','Mainz':'Mainz 05','gladbach':'Borussia Mönchengladbach','München':'Bayern Munich','Paderborn':'SC Paderborn','Schalke':'Schalke 04','Stuttgart':'VfB Stuttgart'}
def nm(x): return next(v for k,v in K.items() if k in x)
d=json.load(open('dados/de1.json'))['matches']
pt=collections.Counter();gf=collections.Counter();ga=collections.Counter();n=collections.Counter()
used=set();out={};jogos={}
for r in range(1,15):
  ms=[m for m in d if m['round']==f'Matchday {r}'];jogos[r]=[]
  for m in ms:
    k=(nm(m['team1']),nm(m['team2']))
    if k not in res: print('FALTA',r,k);continue
    a,b=res[k];used.add(k);x,y=k
    sc=m.get('score');ft=sc if isinstance(sc,list) else (sc or {}).get('ft')
    if ft and tuple(ft)!=(a,b): print('DIVERGE',k,ft,a,b)
    jogos[r].append([x,a,b,y])
    gf[x]+=a;ga[x]+=b;gf[y]+=b;ga[y]+=a;n[x]+=1;n[y]+=1
    pt[x]+=3*(a>b)+(a==b);pt[y]+=3*(b>a)+(a==b)
  o=sorted(names,key=lambda t:(-pt[t],-(gf[t]-ga[t]),-gf[t],t))
  out[r]=[[t,pt[t],gf[t]-ga[t],gf[t],n[t]] for t in o]
  print(r,ms[0]['date'],ms[-1]['date'],[ (t[0].split()[-1][:6],t[1]) for t in out[r]])
print('sobra',set(res)-used)
for i,r in enumerate(F[1:]):
  t=out[14][i]; f=(r[1],int(r[9]),int(r[8].replace('−','-')),int(r[6]))
  print('ok' if f==tuple(t[:4]) else ('DIF',f,t),end=' ')
json.dump({'tab':out,'jogos':jogos},open('dados/rodadas.json','w'),ensure_ascii=False)
for r in out:
  print(r,jogos[r])
