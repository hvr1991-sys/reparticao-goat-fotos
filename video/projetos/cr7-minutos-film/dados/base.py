import re,sys,csv,json,glob
from parse import goals
from collections import Counter
mon={m:i+1 for i,m in enumerate('January February March April May June July August September October November December'.split())}
def nd(d):
    m=re.search(r'(\d{4})\|(\d+)\|(\d+)',d)
    if m: return '%04d-%02d-%02d'%tuple(map(int,m.groups()))
    m=re.search(r'(\d+)\s+([A-Z][a-z]+)\s+(\d{4})',d)
    return '%s-%02d-%02d'%(m[3],mon[m[2]],int(m[1]))
nassr=[]
for f in sorted(glob.glob('web/w_20*')):
    t=open(f).read(); k=re.search(r'==\s*Pre-season',t); 
    e=re.search(r'\n==\s*Competitions',t)
    fr=goals(t[k.start():e.start()]); of=goals(t[e.start():])
    print(f[6:13],'amistosos',len(fr),'oficiais',len(of)); nassr+=[dict(x,temp=f[6:13]) for x in of]
pt=goals(open('web/pt0019.txt').read())+goals(open('web/pt20.txt').read())
print('nassr',len(nassr),'pt',len(pt))
if __name__=='__main__':
    t=open('web/w_List_of_international_goals_scored_by_Cristiano_Ronaldo.txt').read()
    t=re.sub(r'<ref[^>]*/>','',t); t=re.sub(r'<ref.*?</ref>','',t,flags=re.S)
    b=Counter();cur=None;n=0
    for ln in t[t.index('| 12 June 2004') if '| 12 June 2004' in t else 0:].split('\n'):pass
    i=t.index('|| 12 June 2004')
    seg=t[t.rindex('! scope="row"',0,i):]; seg=seg[:seg.index('\n|}')]
    for r in seg.split('\n|-'):
        m=re.search(r'(\d{1,2} (?:%s) \d{4})'%'|'.join(mon),r)
        if m: cur=nd(m[1])
        b[cur]+=1
    a=Counter(nd(x['data']) for x in pt)
    print('lista',sum(b.values()),'falta',b-a,'sobra',a-b)
    for x in nassr:
        if x['temp'][:4] in('2025','2026'): print(nd(x['data']),x['jogo'][:90],x['placar'],x['min'],x['nota'])
