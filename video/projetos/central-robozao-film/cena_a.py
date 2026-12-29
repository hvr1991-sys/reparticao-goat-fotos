# Olho (y=0) -> central (y 3..50) -> porta em íris (y=50) -> câmara do Robozão (y=64). Uma tomada só.
# ===== OLHO
OLHO=vazio('olho'); IR=luz('iris',f=0); IRF=luz('iris_fundo',(1,.45,0,1),0); FIO=luz('fio',f=0)
G=[]
anel('casco',PRE,2.55,4.6,-.1,1.2,pai=OLHO,n=160,ch=.12)
for i in range(24):   # placas do casco
    m=Malha(); a=2*pi*i/24; m.arco(2.62,3.5,-.28,-.05,a+.012,a+2*pi/24-.012,n=8,ch=.03); m.obj('placa',ESC1 if i%4 else ACO,pai=OLHO)
def an(r0,r1,y0,y1,mat,vel=0,**k):
    o=anel('an',mat,r0,r1,y0,y1,pai=OLHO,**k); 
    if vel: gira(o,lambda t,v=vel:v*(ss(t,.12,1.2)*1.2+.25*mola(t,.2)))
    return o
an(2.2,2.5,-.34,.4,ACO,.5,n=720,dente=(90,.05)); an(1.98,2.16,-.2,.4,ESC1,-.9,n=288,dente=(36,.03)); an(2.165,2.195,-.22,.2,FIO)
an(1.55,1.9,-.38,.4,PRE,n=160,ch=.05); an(1.36,1.5,-.46,.4,ACO,1.3,n=640,dente=(80,-.03)); an(1.2,1.33,-.4,.4,ESC1,-1.1,n=192,ch=.03); an(1.505,1.53,-.36,.3,FIO); an(1.12,1.18,-.36,.4,OUR,n=160,ch=.02)
ta=texto_anel('PROTOCOLO CR7  •  CENTRAL DO ROBOZÃO  •  ',1.725,.215,.012,FIO,-.40,OLHO,4); gira(ta,lambda t:-.8*ss(t,.1,1.3))
m=Malha()
for i in range(36):   # parafusos
    a=2*pi*i/36; m.caixa((2.34*cos(a),-.36,2.34*sin(a)),(.09,.06,.09),.02,Matrix.Rotation(-a,3,'Y'))
b=m.obj('paraf',PRE,pai=OLHO); gira(b,lambda t:.5*(ss(t,.12,1.2)*1.2+.25*mola(t,.2)))
for k,(n,r0,r1,y0,y1,mt,lg,v) in enumerate([(96,.46,1.12,.18,-.12,ACO,.011,.5),(64,.5,.92,.05,-.2,OUR,.014,-.7),(48,.62,1.1,-.02,-.26,ESC1,.022,.35)]):   # fibras da íris, em camadas
    m=Malha()
    for i in range(n):
        a=2*pi*i/n; R=Matrix.Rotation(-a,3,'Y'); L=math.hypot(r1-r0,y1-y0); inc=math.atan2(y1-y0,r1-r0); jr=random.uniform(-.05,.05)
        m.caixa((( r0+r1)/2*cos(a),(y0+y1)/2+jr*.4,(r0+r1)/2*sin(a)),(L+jr,.07,lg*2),.008,R@Matrix.Rotation(inc,3,'Z')@Matrix.Rotation(.35,3,'X'))
    o=m.obj('fib',mt,pai=OLHO); gira(o,lambda t,v=v:v*(ss(t,.15,1.1)+.35*mola(t,.2,z=7)))
anel('brasa',IRF,.45,1.12,.26,.3,pai=OLHO); anel('borda',IR,.425,.45,-.02,.2,pai=OLHO); anel('tubo',PRE,.45,.62,.2,1.6,pai=OLHO)
pup,ppose=iris(.44,9,ESC1,.012,OLHO,None); pup.location=(0,.1,0); ANIM.append(lambda t,f:ppose(.10+.10*mola(t,.2,z=8)+.8*ss(t,.5,.86),f))
pulso=lambda t:0 if t<.09 else (1.9*math.exp(-9*(t-.12)) if t>=.12 else 1.9*(t-.09)/.03)+(.55 if sin(t*90)>-.3 or t>.42 else .15)*ss(t,.14,.36)
valor(forca(IR),lambda t:5*pulso(t)); valor(forca(IRF),lambda t:1.5*pulso(t)); valor(forca(FIO),lambda t:3*pulso(max(0,t-.04)))
a1=area((-3.2,-3.4,3),(0,0,0),.5,5,1,pai=OLHO); a2=area((3.6,-2.6,-1.4),(0,0,0),.5,4,1,(1,.75,.35),OLHO); a3=area((.5,-4.5,3.6),(0,0,0),4,.4,1,pai=OLHO)
for a,p,d in((a1,320,.10),(a2,240,.2),(a3,160,.32)): energia(a,lambda t,p=p,d=d:p*ss(t,d,d+.22)*(1+1.2*math.exp(-8*max(0,t-d-.1))))
# pálpebras blindadas que se abrem em leque + córnea de vidro
for sg in(1,-1):
    for k in range(5):
        R=2.42+.035*k; e=.03; V=[];nS,nF=40,5; f0,f1=rad(-1.5),rad(21)
        for rr in(R,R+e):
            for i in range(nS+1):
                s_=rad(-84+168*i/nS)
                for j in range(nF+1): fi=f0+(f1-f0)*j/nF; V.append((rr*sin(s_),-rr*cos(s_)*cos(fi),sg*rr*cos(s_)*sin(fi)))
        n1=nF+1; T=(nS+1)*n1; F=[]
        for i in range(nS):
            for j in range(nF): a,b,c_,d=i*n1+j,(i+1)*n1+j,(i+1)*n1+j+1,i*n1+j+1; F+=[(a,b,c_,d),(T+d,T+c_,T+b,T+a)]
            for j in(0,nF): F.append((i*n1+j,(i+1)*n1+j,T+(i+1)*n1+j,T+i*n1+j))
        o=obj('palp',V,F,[ACOR,ESCR,ACOR,ESCR,PRER][k],pai=OLHO); o.location=(0,.55,0)
        def fn(t,f,o=o,k=k,sg=sg): u=ss(t,.13,.42)*(1-.10*math.exp(-9*max(0,t-.42))*(t>.42)); o.rotation_euler=(-sg*rad(18*k*(1-u)+(44+3*k)*u),0,0); o.keyframe_insert('rotation_euler',frame=f)
        ANIM.append(fn)
        if k==0:
            m=Malha(); 
            for i in range(40):
                s0,s1=rad(-80+4*i),rad(-80+4*i+4.1); v=[]
                for s_ in(s0,s1):
                    for fi in(rad(-.6),rad(.5)): v.append(((R-.004)*1.02*sin(s_),-(R)*1.022*cos(s_)*cos(fi),sg*R*1.022*cos(s_)*sin(fi)))
                m.add(v,[(0,2,3,1)])
            m.obj('fio',FIO,pai=o)
mc,tc=nt('cornea'); tc.nodes.clear(); N=tc.nodes; o_=N.new('ShaderNodeOutputMaterial'); g_=N.new('ShaderNodeBsdfGlossy'); g_.inputs['Roughness'].default_value=.03; tr_=N.new('ShaderNodeBsdfTransparent'); fr_=N.new('ShaderNodeFresnel'); fr_.inputs[0].default_value=1.4; mx_=N.new('ShaderNodeMixShader')
for a,b in((fr_.outputs[0],mx_.inputs[0]),(tr_.outputs[0],mx_.inputs[1]),(g_.outputs[0],mx_.inputs[2]),(mx_.outputs[0],o_.inputs[0])): tc.links.new(a,b)
V=[];F=[]
for i in range(17):
    for j in range(64): fi=rad(62)*i/16; a=2*pi*j/64; V.append((1.42*sin(fi)*cos(a),.55-1.42*cos(fi),1.42*sin(fi)*sin(a)))
for i in range(16):
    for j in range(64): F.append((i*64+j,i*64+(j+1)%64,i*64+64+(j+1)%64,i*64+64+j))
co_=obj('cornea',V,F,mc,True,OLHO)
visivel(desc(OLHO),F0-1,32); visivel([co_],F0-1,18)
# ===== CENTRAL
HALL=vazio('hall'); R8=6.2; PORTA=50
def oct(r,k): a=pi/8+k*pi/4; return Vector((r*cos(a),0,r*sin(a)))
fr=Malha(); fr2=Malha(); led=Malha(); ledb=Malha(); par=Malha(); tub=Malha(); am=Malha()
for j in range(14):
    y=3.2+j*3.5
    for k in range(8):
        A,B=oct(R8,k),oct(R8,k+1); c=(A+B)/2; L=(B-A).length; M=Matrix.Rotation(-math.atan2(B.z-A.z,B.x-A.x),3,'Y')
        fr.caixa((c.x,y,c.z),(L+.2,.55,.5),.06,M); q=c*.945; fr2.caixa((q.x,y,q.z),(L*.62,.32,.16),.04,M)
        if (k+j)%2==0: q=c*.925; led.caixa((q.x,y-.10,q.z),(L*.5,.05,.05),.01,M)
        q=A*.985; fr2.caixa((q.x,y,q.z),(.75,.8,.75),.1,M)
        for u in(-.3,.3):   # painéis das paredes com relevo
            q=c*1.05+(B-A)*u; z=random.uniform(.15,.5); par.caixa((q.x,y+1.75,q.z),(L*.5,2.6,z),.08,M)
            if random.random()<.6: q=c*.99+(B-A)*u; (am if random.random()<.09 else fr2).caixa((q.x,y+1.75+random.uniform(-.6,.6),q.z),(L*.28,random.uniform(.5,1.5),.18),.03,M)
            if random.random()<.35: q=c*.965+(B-A)*u; ledb.caixa((q.x,y+1.2,q.z),(.05,.7,.04),.01,M)
for k in range(8):
    for d,rr,s in((0,.955,.2),(.09,.93,.1),(-.09,.93,.1)):
        a=pi/8+k*pi/4+d; tub.caixa((R8*rr*cos(a),26.5,R8*rr*sin(a)),(s,48,s),s*.28)
for x in(-1,1): fr.caixa((x*1.55,26.5,-4.75),(.35,48,.35),.05); led.caixa((x*1.30,26.5,-4.62),(.06,48,.05),.01)
for j in range(120): fr2.caixa((0,3+j*.4,-4.85),(2.8,.16,.12),.02)
fr.obj('quadros',ACOR,pai=HALL); fr2.obj('quadros2',ESCR,pai=HALL); par.obj('par',PRER,pai=HALL); tub.obj('tub',ESCR,pai=HALL); am.obj('am',OURR,pai=HALL); led.obj('led',LED,pai=HALL); ledb.obj('ledb',LEDB,pai=HALL)
def monitor(arq,w,h,pos,gy,gx=0,cabo=True,f=1.1,liga=0):
    g=vazio('mon',HALL); g.location=pos; g.rotation_euler=(gx,0,gy); mt=tela('t_'+arq+str(pos),arq,f); p=plano('tela',w,h,mt,g); p.location=(0,-.1,0)
    m=Malha(); m.caixa((0,.06,0),(w+.16,.26,h+.16),.06); m.caixa((0,.3,0),(w*.55,.3,h*.5),.08); 
    for sx in(-1,1):
        m.caixa((sx*(w/2+.12),0,0),(.12,.36,h*.55),.03)
        if cabo: m.caixa((sx*w*.32,.25,h/2+2.2),(.09,.09,4.4),.02)
    m.obj('corpo',ESCR,pai=g); b=Malha(); b.caixa((0,-.09,-h/2-.05),(w*.7,.05,.03),.008); b.obj('b',LED,pai=g)
    if liga: valor(forca(mt),lambda t:f*(0 if t<liga else (1 if sin(t*140)>-.2 or t>liga+.14 else .1)))
    return g
ms=[('p a',0)]
monitor('f1.png',3.6,2.02,(-3.0,9.5,1.1),.62); monitor('pa.png',1.7,2.83,(3.3,11.5,.2),-.6); monitor('hud.png',3.2,1.4,(.6,13.5,3.5),0,-.3,False)
monitor('n7.png',2.1,2.1,(-3.5,16,-1.5),.7,.1,False); monitor('calor.png',3.5,2.19,(3.1,19,1.3),-.62); monitor('f4.png',2.9,4.83,(-3.1,24.5,.35),.55)
monitor('traj.png',3.5,2.19,(3.2,27,-1.0),-.6,.05,False); monitor('n5.png',2.3,2.3,(1.9,31,3.0),-.3,-.25); monitor('f2.png',4.4,2.47,(3.0,36.5,.7),-.5); monitor('pb.png',2.0,3.33,(-3.4,34,.2),.6)
monitor('pc.png',2.0,3.33,(-3.3,41,.4),.5); monitor('hud.png',3.2,1.4,(-1.2,39,3.7),.1,-.3,False); monitor('f3.png',3.6,2.02,(3.2,44,.6),-.45)
for x in(-1,1):   # braços robóticos no caminho (parallax)
    for y in(14.5,29,39.5):
        g=vazio('br',HALL); g.location=(x*4.6,y,-3.4); m=Malha(); m.caixa((0,0,.2),(.9,.9,.6),.1); m.caixa((-x*.35,0,1.2),(.34,.34,1.9),.08,Matrix.Rotation(-x*.4,3,'Y')); m.caixa((-x*1.2,0,2.2),(1.5,.26,.26),.06,Matrix.Rotation(x*.3,3,'Y')); m.caixa((-x*1.95,0,2.0),(.2,.2,.7),.05); m.obj('b',ACOR,pai=g)
        o=anel('j',OUR,.0,.3,-.3,.3,pai=g,n=24,ch=.05); o.location=(-x*.72,0,2.1); o2=vazio('v',g); gira(g,lambda t,x=x,y=y:.12*sin(t*5+y)*x)
for y,c in((6,(1,.95,.88)),(13,(1,.8,.5)),(20,(1,.95,.9)),(27,(1,.8,.5)),(34,(1,.95,.9)),(41,(1,.8,.5)),(47,(1,.95,.9))): area((0,y,5.3),(0,y+.6,0),3.2,.7,300,c,HALL)
visivel(desc(HALL),13,112)
# ===== PORTA
PT=vazio('porta'); PT.location=(0,PORTA,0); anel('bat',ACO,5.0,5.7,-.6,.8,pai=PT,n=180,ch=.1); anel('bat2',PRE,5.6,11,-.2,.9,pai=PT,n=96,ch=.1); eng=anel('eng',ESC1,5.72,6.1,-.45,.1,pai=PT,n=480,dente=(60,.12),ch=.03); LP=luz('lp',f=5); anel('lp',LP,4.94,5.0,-.55,-.4,pai=PT)
gira(eng,lambda t:1.5*ss(t,2.7,3.5)); m=Malha()
for i in range(12): a=2*pi*i/12+.13; m.caixa((5.35*cos(a),-.7,5.35*sin(a)),(.8,.4,.5),.08,Matrix.Rotation(-a,3,'Y'))
m.obj('trava',OUR,pai=PT); FILP=luz('filp',f=3)
pi_,ppt=iris(5.15,10,ACOR,.16,PT,FILP,-4.5); gira(pi_,lambda t:-.9*ss(t,2.85,3.5)); ANIM.append(lambda t,f:ppt(.02*mola(t,2.8,z=6)*(t>2.8)+.98*ss(t,2.86,3.32),f)); valor(forca(FILP),lambda t:4+12*math.exp(-6*abs(t-2.9)))
a=area((0,PORTA-7,4.4),(0,PORTA,0),7,1,60,(1,.93,.82),PT); a.location=(0,-7,4.4); a=area((0,0,0),(0,1,.2),6,.6,40,(1,.75,.35),PT); a.location=(0,-5,-4.2); a.rotation_euler=(rad(125),0,0)
visivel(desc(PT),40,115)
# ===== CÂMARA DO ROBOZÃO
CH=vazio('camara'); CH.location=(0,64,0); hit=3.5
mh=tela('heroi','heroi.png',1,True); hr=plano('heroi',10.4,10.4*1153/1630,mh,CH); hr.visible_glossy=False
valor(forca(mh),lambda t:.012+0.92*(eo(t,hit-.03,hit+.12)*(1+.7*math.exp(-7*max(0,t-hit)))))
def hp(t,f): hr.location=(-.35,0,.02); hr.keyframe_insert('location',frame=f)
ANIM.append(hp)
def cj(y,itens,vel,tx=0,tz=0):
    g=vazio('cj',CH); g.location=(0,y,.6)
    for it in itens: anel('r',it[0],*it[1:5],pai=g,**(it[5] if len(it)>5 else {}))
    def fn(t,f): 
        k=eo(t,3.05,4.2,3); g.rotation_euler=Euler((tx*(1-k)*1.6+tx*.25*sin(t*2.2),vel*(1.8*k+.45*(t-3)),tz*(1-k)*1.6+tz*.25*cos(t*1.9)),'XYZ'); s=.55+.45*eo(t,2.95,3.6,3)+.02*math.exp(-9*max(0,t-hit))*(t>hit); g.scale=(s,)*3
        g.keyframe_insert('rotation_euler',frame=f); g.keyframe_insert('scale',frame=f)
    ANIM.append(fn); return g
LC=luz('lc',f=4.2)
g=cj(1.6,[(ACO,3.55,3.95,-.2,.2,dict(n=640,dente=(64,.12),ch=.03)),(LC,3.46,3.54,-.1,.1)],.7,.5,.2)
g=cj(2.4,[(ESC1,4.5,5.2,-.25,.25,dict(n=192,ch=.07)),(LC,5.21,5.27,-.1,.1)]+[(OUR,4.6,5.1,-.42,-.2,dict(a0=i*pi/3,a1=i*pi/3+.55,n=20,ch=.05)) for i in range(6)],-.5,-.35,.5)
g=cj(3.4,[(ACO,6.6,7.3,-.3,.3,dict(a0=i*pi/4+.03,a1=i*pi/4+pi/4-.12,n=24,ch=.09)) for i in range(8)]+[(LC,6.45,6.53,-.1,.1)],.35,.3,-.4)
tr=vazio('tr',CH); tr.location=(0,1.9,.6); TXA=luz('txa',(1,.95,.86,1),1.6); texto_anel('CENTRAL DO ROBOZÃO  •  PROTOCOLO CR7  •  ',5.9,.92,.07,[TXA,ACO],0,tr,3); gira(tr,lambda t:-.5*(t-3)-.9*eo(t,3.05,4.2,3))
g=cj(6,[(PRE,8.4,10.5,-.4,.6,dict(n=160,ch=.12))]+[(LEDB,8.6,8.66,-.45,-.3)]+[(ACO,8.8,10.2,-.6,-.3,dict(a0=i*pi/6+.05,a1=i*pi/6+.42,n=12,ch=.08)) for i in range(12)],-.15)
m=Malha()   # paredes de lâminas atrás
for i in range(48): a=2*pi*i/48; m.caixa((13*cos(a),4,13*sin(a)),(1.3,9,.35),.08,Matrix.Rotation(-a+.5,3,'Y'))
m.obj('lam',ESCR,pai=CH)
HL=luz('halo',(1,.6,.05,1),0); anel('disco',HL,0,2.9,4.6,4.7,pai=CH,n=96); valor(forca(HL),lambda t:1.1*ss(t,2.9,3.2)*(1-ss(t,hit-.05,hit+.12))+.8*math.exp(-12*max(0,t-hit))*(t>=hit)+.012)
# plataforma: aro de engrenagem que envolve a cintura
pl=vazio('pl',CH); pl.location=(-.2,.2,-3.75); pl.rotation_euler=(pi/2,0,0)
for it in((ACO,2.5,3.3,-.35,.35,dict(n=480,dente=(48,.14),ch=.05)),(LC,2.42,2.5,-.42,-.3),(ESC1,3.5,4.6,-.1,.7,dict(n=160,ch=.08)),(LC,4.62,4.68,-.05,.05)): anel('p',*it[:5],pai=pl,**(it[5] if len(it)>5 else {}))
fm=facho('facho',.42)
for i,(x,gi) in enumerate(((-7,.5),(-3.6,.24),(0,0),(3.6,-.24),(7,-.5))):
    p=plano('fc',3.4,15,fm,CH); p.location=(x*.75,3.0+i*.1,2.8); p.visible_glossy=False; p.visible_diffuse=False
    def fn(t,f,p=p,gi=gi,i=i): p.rotation_euler=(0,gi+.14*sin(t*2.4+i*1.7),0); s=max(.001,eo(t,hit-.25,hit+.1)); p.scale=(s,1,1); p.keyframe_insert('rotation_euler',frame=f); p.keyframe_insert('scale',frame=f)
    ANIM.append(fn)
faiscas(260,(0,63.2,-.2),2.6,hit-.03,9,.06,2.2,1.0,.45)
faiscas(90,(0,58,0),3.,3.02,5,.045,2.4,.6,.2)
k1=area((-6,56.5,5),(0,64,0),4,1.2,900,(1,.95,.88)); k2=area((6.5,57,-2.5),(0,65,0),1.2,6,700,(1,.72,.3)); k3=area((0,68.4,8),(0,65,0),8,1,1200,(1,.9,.75))
for a,p in((k1,900),(k2,800),(k3,1200)): energia(a,lambda t,p=p:p*.5*(.25*ss(t,2.85,3.1)+.9*eo(t,hit-.03,hit+.1)+1.3*math.exp(-7*max(0,t-hit))*(t>hit)))
visivel(desc(CH),84,150); visivel([k1,k2,k3],84,150)
# ===== íris que fecha na cara da câmera (5,0 s)
FE=vazio('fecha',cam); FE.location=(0,0,-1.25); FE.rotation_euler=(pi/2,0,0)
anel('fa',ACO,1.2,1.5,-.1,.1,pai=FE,n=120,ch=.03); FILF=luz('filf',f=5); fi,fp=iris(1.22,10,ACOR,.035,FE,FILF,-4.5); gira(fi,lambda t:-1.1*(1-ss(t,4.6,4.98))); ANIM.append(lambda t,f:fp(1.25-1.25*ei(t,4.62,4.965,2.4),f))
la=area((0,0,0),(0,0,-1),.9,.12,14,(1,.95,.88),cam); la.location=(-.5,.55,-.3); la.rotation_euler=(rad(-28),rad(-20),0); energia(la,lambda t:4.5*ss(t,4.6,4.9)); lb=area((0,0,0),(0,0,-1),.12,.9,1,(1,.75,.35),cam); lb.location=(.85,-.2,-.3); lb.rotation_euler=(rad(8),rad(35),0); energia(lb,lambda t:3.5*ss(t,4.6,4.9))
visivel(desc(FE)+[la,lb],137,150)
# ===== CÂMERA (x,y,z, alvo x,y,z, rolagem, lente)
P=[(0,1.25,-7.0,.75,.12,0,.05,-.26,50),(.3,.75,-5.0,.42,.03,0,.02,-.16,48),(.62,.16,-2.0,.10,0,.1,0,.02,40),(.86,0,-.55,0,0,2,0,.10,30),(1.0,.0,1.3,0,.0,9,.1,.14,24),
   (1.25,.35,7.0,.2,-.7,14,.4,.17,21),(1.6,-.55,15.5,-.15,.5,24,.1,-.16,21),(1.95,.75,23.2,.05,-.9,33,.3,.14,22),(2.35,-.6,33.5,.25,.5,45,.3,-.12,22),(2.7,.1,41.0,.05,0,52,0,.03,24),(3.0,0,44.6,-.05,0,60,0,0,26),
   (3.3,0,47.6,-.25,0,64,.0,-.05,27),(3.5,-.25,49.8,-.45,-.05,64,.05,-.035,28),(4.0,-.75,51.3,-.55,-.05,64,.1,.0,29),(4.6,.55,52.6,-.35,-.08,64,.1,.03,30),(5.05,.8,53.4,-.25,-.05,64,.1,.05,30)]
def fcam(t,f):
    x,y,z,ax,ay,az,ro,le=tk(t,P); tr=1.*math.exp(-7*max(0,t-hit))*(t>=hit)*.10+.05*math.exp(-9*max(0,t-.2))*(t>=.2)*.6+.05*math.exp(-10*max(0,t-4))*(t>=4)+.05*math.exp(-10*max(0,t-4.5))*(t>=4.5)+.012*ss(t,1,1.4)*(1-ss(t,2.8,3.1))
    x+=tr*sin(t*71); z+=tr*cos(t*83); ax+=tr*.8*sin(t*64+1); az+=tr*.8*cos(t*77)
    d=(Vector((ax,ay,az))-Vector((x,y,z))).length
    if t<.9: foco=max(.12,-.18-y if y<-.3 else .3); fs=1.1 if t<.6 else 2.
    elif t<2.9: foco=6.5; fs=.32
    else: foco=64-y; fs=.55
    if 2.3<t<3.12: foco=foco+(max(1.,50-y)-foco)*ss(t,2.3,2.5)*(1-ss(t,2.98,3.12)); fs=.9
    if t>4.55: foco=foco+(1.22-foco)*ss(t,4.6,4.8); fs=1.8
    foco=foco if not .86<t<1.1 else 1.2+(t-.86)*20
    mira((x,y,z),(ax,ay,az),ro,le,foco,fs,f)
ANIM.append(fcam)
