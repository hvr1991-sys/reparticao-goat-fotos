# Íris fechada como fundo, título que crava em 5,25 / 5,5 s e logo GOAT em 6,0 s. Quadro final parado.
BG=vazio('bg'); FL=luz('fl',f=2); LC=luz('lc',f=3)
ir,ip=iris(8.2,12,metal('lam',(.085,.085,.092),.32,'reto'),.22,BG,FL,-4.5); ir.location=(0,1.2,0); ANIM.append(lambda t,f:ip(0.012*math.exp(-6*max(0,t-5))*abs(cos((t-5)*30)),f)); gira(ir,lambda t:-.06*(t-5)-.12*eo(t,5,5.9))
valor(forca(FL),lambda t:.05+4*math.exp(-6*max(0,t-5.0))+3*math.exp(-6*max(0,t-5.5))*(t>=5.5)+3*math.exp(-6*max(0,t-6.0))*(t>=6))
def roda(y,itens,v):
    g=vazio('rd',BG); g.location=(0,y,0)
    for it in itens: anel('r',it[0],*it[1:5],pai=g,**(it[5] if len(it)>5 else {}))
    gira(g,lambda t:v*((t-5)*.35+.9*eo(t,5,6.2,3))); return g
roda(.55,[(ACO,6.25,6.75,-.15,.15,dict(n=720,dente=(90,.12),ch=.03)),(LC,6.16,6.21,-.08,.05)],.5)
roda(.35,[(ESC1,7.1,7.9,-.3,.3,dict(a0=i*pi/5+.03,a1=i*pi/5+pi/5-.07,n=20,ch=.08)) for i in range(10)]+[(OUR,7.25,7.75,-.42,-.28,dict(a0=i*2*pi/5+.1,a1=i*2*pi/5+.36,n=14,ch=.05)) for i in range(5)],-.35)
roda(.2,[(PRE,8.2,9.4,-.4,.4,dict(n=160,ch=.12)),(LC,8.1,8.16,-.2,-.05)],.2)
m=Malha()
for i in range(40): a=2*pi*i/40; m.caixa((8.8*cos(a),-.28,8.8*sin(a)),(.2,.2,.2),.05,Matrix.Rotation(-a,3,'Y'))
m.obj('par',ACO,pai=BG); hub=anel('hub',PRE,0,.5,-.35,.1,pai=BG,n=60,ch=.06); hub.location=(0,1.1,0)
fm=facho('facho',.16)
for i in range(7):   # feixes atrás do letreiro
    g=vazio('fx',BG); p=plano('fx',1.7,7.5,fm,g); p.location=(0,.45,-3.75); p.rotation_euler=(0,pi,0); p.location=(0,.45,3.9); p.rotation_euler=(0,0,0); p.visible_glossy=False; p.visible_diffuse=False; g.rotation_euler=(0,i*2*pi/7,0); gira(g,lambda t,i=i:i*2*pi/7+.16*(t-5)*(1 if i%2 else -1)+.6*eo(t,5,6,3))
BR=metal('branco',(.93,.93,.90),.3,'reto',30,.08); AF=metal('am_frente',(1,.64,.0),.27,'reto',30,.08); LAT=metal('lateral',(.62,.62,.64),.2,'reto',30,.1); LATA=metal('lateral_a',(1,.60,.02),.2,'reto',30,.1)
# um pouco de luz própria para a cor da marca não escurecer no metal
for mt,c,f in((BR,(1,1,.97,1),.3),(AF,(1,.655,0,1),.5)): b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=.72; b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=f
def cai(o,alvo,t0,dist=9,gir=.5):
    """vem de trás da câmera e crava com um quique curto"""
    def fn(t,f):
        u=ei(t,t0-.23,t0,2.2); q=-.22*math.exp(-9*max(0,t-t0))*sin(28*max(0,t-t0)); o.location=(alvo[0],alvo[1]-dist*(1-u)+(q if t>=t0 else 0),alvo[2]+.4*(1-u)); o.rotation_euler=(gir*(1-u),0,.25*gir*(1-u)); s=1 if t>t0-.23 else .0001; o.scale=(s,)*3
        for p in('location','rotation_euler','scale'): o.keyframe_insert(p,frame=f)
    ANIM.append(fn)
from bpy_extras.object_utils import world_to_camera_view
def bloco(s,tam,ext,bev,fr,la,z,t0,esp=1.):
    g=vazio('tt'); a=texto(s,tam,ext,bev,la,g,esp); b=texto(s,tam,.02,.012,fr,g,esp); b.location=(0,-ext-bev-.012,0); a.data.offset=.035; bpy.context.view_layer.update(); print(s,'largura',a.dimensions.x,'altura',a.dimensions.y); cai(g,(0,-.9,z),t0); return g
T1=bloco('CENTRAL DO',1.42,.16,.03,BR,LAT,.88,5.25,1.08); T2=bloco('ROBOZÃO',3.55,.30,.05,AF,LATA,-1.12,5.5,1.02)
LG=vazio('lg'); cu=bpy.data.curves.new('lg','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.05; cu.bevel_depth=.012; cu.offset=0
W_=2.15
for c in json.load(open(AQ+'/assets/logo.json')):
    sp=cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.use_cyclic_u=True
    for p,(x,y) in zip(sp.points,c): p.co=(x*W_,y*W_,0,1)
cu.materials.append(BR); lo=bpy.data.objects.new('lg',cu); S.collection.objects.link(lo); lo.parent=LG; lo.rotation_euler=(pi/2,0,0); cai(LG,(0,-1.0,2.42),6.0,8,.3)
# luzes: duas laterais, contraluz e um brilho que varre o letreiro
area((-7,-7,5),(0,0,0),2,6,420,(1,.96,.9)); area((8,-6,-3),(0,0,0),1.2,7,420,(1,.72,.3)); area((0,-5,7),(0,0,0),9,.8,330); area((0,-9,-6),(0,0,-1),9,.7,200,(1,.8,.5))
sw=area((0,-4,0),(0,0,0),.5,9,0,(1,.97,.9))
def fs(t,f): 
    u=ln(t,6.15,7.0); sw.location=(-9+18*u,-3.6,.5); sw.rotation_euler=(rad(90),0,rad(-25+50*u)); sw.data.energy=190*sin(pi*u); sw.keyframe_insert('location',frame=f); sw.keyframe_insert('rotation_euler',frame=f); sw.data.keyframe_insert('energy',frame=f)
ANIM.append(fs)
fl=area((0,-3,0),(0,0,0),8,4,0,(1,.85,.55)); energia(fl,lambda t:260*math.exp(-9*max(0,t-5))+210*math.exp(-9*max(0,t-5.5))*(t>=5.5)+90*math.exp(-9*max(0,t-6))*(t>=6))
faiscas(150,(0,-.6,-1),2.6,5.5,9,.055,1.5,1.6,.55,prof=.6); faiscas(50,(0,-.6,.9),1.8,5.25,7,.045,1.1,1.4,.5,prof=.6); faiscas(40,(0,-.6,2.4),.8,6.0,5,.04,1.0,1.2,.5,prof=.6)
def fcam(t,f):
    k=eo(t,5,6.6,3); d=-10.2-1.9*k+.4*ss(t,6.2,8.0); x=1.5*(1-k)+.0; z=-1.1*(1-k)+.22
    tr=sum(a*math.exp(-8*(t-b)) for b,a in((5,.14),(5.25,.06),(5.5,.16),(6.0,.07)) if t>=b)+.004*(1-ss(t,7,7.8))
    x+=tr*sin(t*73); z+=tr*cos(t*87); mira((x,d,z),(tr*.6*sin(t*61),0,.32+tr*.6*cos(t*79)),.05*(1-k)+tr*.12*sin(t*50),34,-d-1.0,2.2,f)
ANIM.append(fcam)
