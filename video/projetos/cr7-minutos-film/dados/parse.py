import re,sys,json,glob
D='web/'
def goals(txt):
    out=[]
    # quebra por caixa de jogo
    boxes=re.split(r'(?i)\{\{\s*(?=(?:#invoke:\s*)?football ?box)',txt)
    for b in boxes[1:]:
        dm=re.search(r'\|\s*date\s*=\s*(.*)',b); d=re.sub(r'<ref.*','',dm.group(1)) if dm else '?'
        t1=re.search(r'\|\s*team1\s*=\s*(.*)',b); t2=re.search(r'\|\s*team2\s*=\s*(.*)',b); sc=re.search(r'\|\s*score\s*=\s*(.*)',b)
        for m in re.finditer(r'\[\[(?:Cristiano Ronaldo)(?:\|[^\]]*)?\]\]([^\[]*)',b):
            for g in re.finditer(r'\{\{goal\|([^{}]*)\}\}',m.group(1),re.I):
                p=[x.strip() for x in g.group(1).split('|')]
                for i in range(0,len(p),2):
                    if p[i] and 'o.g' not in (p[i+1] if i+1<len(p) else ''):
                        out.append(dict(data=d[:60],jogo=f"{t1 and t1.group(1)[:40]} x {t2 and t2.group(1)[:40]}",placar=sc and sc.group(1)[:30],min=p[i],nota=p[i+1] if i+1<len(p) else ''))
    return out
if __name__=='__main__':
    for f in sorted(glob.glob(D+'w_20*'))+[D+'mu2223.txt',D+'pt0019.txt',D+'pt20.txt']:
        g=goals(open(f).read()); print('##',f,len(g))
        if '-v' in sys.argv:
            for x in g: print('  ',x['data'],'|',x['jogo'],'|',x['placar'],'|',x['min'],x['nota'])
