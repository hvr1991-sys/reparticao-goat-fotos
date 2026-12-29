"""Vinheta CENTRAL DO ROBOZÃO: cenas 3D (Blender 5.3 via `pip install bpy`, Cycles na CPU).
Uso: python cena.py <A|B> <quadros: 0-149 ou 3,40,99> <pasta> [escala%] [amostras]
A = olho + central + revelação (quadros 0–149) · B = íris fechada + título (150–239). 30 fps, sai EXR (o pos.py finaliza)."""
import bpy, sys, os, math, random, json, time
from math import pi, sin, cos, radians as rad
from mathutils import Vector, Euler, Matrix
AQ=os.path.dirname(os.path.abspath(__file__)); TX=AQ+'/assets/tex/'; FPS=30
CENA,QS,OUT=sys.argv[1:4]; ESC=int(sys.argv[4]) if len(sys.argv)>4 else 100; AM=int(sys.argv[5]) if len(sys.argv)>5 else 32
random.seed(77)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
F0,F1=(0,149) if CENA=='A' else (150,239)
S.frame_start,S.frame_end=F0,F1; S.render.fps=FPS
AMAR=(1,.658,0,1)
# ---------- curvas
cl=lambda x:max(0.,min(1.,x))
def ln(t,a,b): return cl((t-a)/(b-a))
def ss(t,a,b): x=ln(t,a,b); return x*x*x*(x*(6*x-15)+10)
def eo(t,a,b,p=4): return 1-(1-ln(t,a,b))**p
def ei(t,a,b,p=3): return ln(t,a,b)**p
def mola(t,a,d=.5,z=9,w=26):
    if t<a: return 0
    u=t-a; return 1-math.exp(-z*u)*cos(w*u)
def tk(t,ps):
    """caminho suave (Catmull-Rom) por pontos (tempo, valores...)"""
    if t<=ps[0][0]: return list(ps[0][1:])
    if t>=ps[-1][0]: return list(ps[-1][1:])
    i=max(j for j in range(len(ps)) if ps[j][0]<=t); a,b=ps[i],ps[i+1]; h=b[0]-a[0]; u=(t-a[0])/h
    p=ps[i-1] if i else a; n=ps[i+2] if i+2<len(ps) else b; r=[]
    for k in range(1,len(a)):
        m0=(b[k]-p[k])/(b[0]-p[0]) if b[0]!=p[0] else 0; m1=(n[k]-a[k])/(n[0]-a[0])
        r.append((2*u**3-3*u*u+1)*a[k]+(u**3-2*u*u+u)*h*m0+(-2*u**3+3*u*u)*b[k]+(u**3-u*u)*h*m1)
    return r
# ---------- materiais
def nt(nome):
    m=bpy.data.materials.new(nome); m.use_nodes=True; return m,m.node_tree
def metal(nome,cor,rug=.3,modo='radial',esc=40,bump=.12,sujo=.12):
    """metal escovado: riscos em anel (radial) ou ao longo do eixo x (reto)"""
    m,t=nt(nome); N=t.nodes;L=t.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(*cor,1)
    co=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value=3
    if modo=='radial':
        se=N.new('ShaderNodeSeparateXYZ'); L.new(co.outputs['Object'],se.inputs[0]); cb=N.new('ShaderNodeCombineXYZ'); L.new(se.outputs[0],cb.inputs[0]); L.new(se.outputs[2],cb.inputs[1])
        le=N.new('ShaderNodeVectorMath'); le.operation='LENGTH'; L.new(cb.outputs[0],le.inputs[0]); no.noise_dimensions='1D'; no.inputs['Scale'].default_value=esc; L.new(le.outputs['Value'],no.inputs['W'])
    else:
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.6,esc,esc); L.new(co.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],no.inputs['Vector']); no.inputs['Scale'].default_value=1
    mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=max(.05,rug-sujo); mr.inputs['To Max'].default_value=rug+sujo; L.new(no.outputs['Fac'],mr.inputs[0]); L.new(mr.outputs[0],b.inputs['Roughness'])
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.02; L.new(no.outputs['Fac'],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    return m
def luz(nome,cor=AMAR,f=6):
    m,t=nt(nome); t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); e.inputs[0].default_value=cor; e.inputs[1].default_value=f
    m['e']=e.name; return m
def forca(m): return m.node_tree.nodes[m['e']].inputs[1]
def tela(nome,arq,f=1.,alfa=False,interl=True):
    m,t=nt(nome); t.nodes.clear(); N=t.nodes;L=t.links; e=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); i=N.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+arq); i.extension='CLIP'
    L.new(i.outputs[0],e.inputs[0]); e.inputs[1].default_value=f; m['e']=e.name
    if alfa:
        i.image.alpha_mode='CHANNEL_PACKED'; tr=N.new('ShaderNodeBsdfTransparent'); mx=N.new('ShaderNodeMixShader'); L.new(i.outputs[1],mx.inputs[0]); L.new(tr.outputs[0],mx.inputs[1]); L.new(e.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    else:
        g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.12; g.inputs['Color'].default_value=(.06,.06,.06,1); a=N.new('ShaderNodeAddShader'); L.new(e.outputs[0],a.inputs[0]); L.new(g.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0])
    return m
def facho(nome,f=.5,cor=(1,.72,.25,1)):
    """facho de luz: plano aditivo que some nas bordas e na ponta"""
    m,t=nt(nome); t.nodes.clear(); N=t.nodes;L=t.links; o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=cor; tr=N.new('ShaderNodeBsdfTransparent'); a=N.new('ShaderNodeAddShader')
    uv=N.new('ShaderNodeTexCoord'); se=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs['UV'],se.inputs[0])
    def M(op,x,y=0.):
        n=N.new('ShaderNodeMath'); n.operation=op
        for k,v in enumerate((x,y)):
            if isinstance(v,(int,float)): n.inputs[k].default_value=v
            else: L.new(v,n.inputs[k])
        return n.outputs[0]
    b=M('POWER',M('SINE',M('MULTIPLY',se.outputs[0],pi)),2.2); c=M('POWER',se.outputs[1],1.6); fo=M('MULTIPLY',M('MULTIPLY',b,c),f); L.new(fo,e.inputs[1])
    L.new(e.outputs[0],a.inputs[0]); L.new(tr.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0]); return m
ACO=metal('aco',(.56,.56,.58),.28); ESC1=metal('escuro',(.075,.075,.082),.32); PRE=metal('preto',(.022,.022,.025),.36); OUR=metal('amarelo',(1,.62,.02),.26)
ACOR=metal('aco_reto',(.55,.55,.57),.3,'reto'); ESCR=metal('escuro_reto',(.09,.09,.1),.34,'reto'); PRER=metal('preto_reto',(.03,.03,.034),.4,'reto'); OURR=metal('amarelo_reto',(1,.62,.02),.28,'reto')
LED=luz('led',f=3.6); LEDB=luz('ledb',(1,.93,.8,1),5)
# ---------- malhas
def obj(nome,v,f,mat,suave=False,pai=None):
    me=bpy.data.meshes.new(nome); me.from_pydata(v,[],f); me.validate(); o=bpy.data.objects.new(nome,me); S.collection.objects.link(o)
    for m in (mat if isinstance(mat,list) else [mat]): me.materials.append(m)
    if suave: me.shade_smooth()
    if pai: o.parent=pai
    return o
def vazio(nome='v',pai=None):
    o=bpy.data.objects.new(nome,None); S.collection.objects.link(o); o.parent=pai; return o
class Malha:
    def __init__(s): s.v=[];s.f=[]
    def add(s,v,f): b=len(s.v); s.v+=v; s.f+=[tuple(i+b for i in q) for q in f]
    def caixa(s,c,t,ch=.03,M=None):
        """caixa chanfrada centro c, tamanho t"""
        x,y,z=[a/2 for a in t]; ch=min(ch,x*.8,y*.8,z*.8); V=[]; 
        for zz,k in((-z,ch),(-z+ch,0),(z-ch,0),(z,ch)):
            a,b=x-k,y-k; q=ch
            V+=[(a-q,-b,zz),(a,-b+q,zz),(a,b-q,zz),(a-q,b,zz),(-a+q,b,zz),(-a,b-q,zz),(-a,-b+q,zz),(-a+q,-b,zz)]
        F=[tuple(range(7,-1,-1)),tuple(range(24,32))]+[(j*8+i,j*8+(i+1)%8,j*8+8+(i+1)%8,j*8+8+i) for j in range(3) for i in range(8)]
        cc=Vector(c); V=[tuple((M@Vector(p) if M else Vector(p))+cc) for p in V]; s.add(V,F)
    def arco(s,r0,r1,y0,y1,a0=0,a1=2*pi,n=128,ch=.02,dente=None):
        """setor de anel chanfrado em volta do eixo Y; dente=(quantos,altura) faz engrenagem"""
        fech=abs(a1-a0-2*pi)<1e-6; m=n if fech else n+1; V=[]
        for i in range(m):
            a=a0+(a1-a0)*i/n; R=r1
            if dente: R=r1+(dente[1] if (a*dente[0]/(2*pi))%1<.5 else 0)
            for r,y in((r0+ch,y0),(R-ch,y0),(R,y0+ch),(R,y1-ch),(R-ch,y1),(r0+ch,y1),(r0,y1-ch),(r0,y0+ch)): V.append((r*cos(a),y,r*sin(a)))
        F=[(i*8+k,((i+1)%m)*8+k,((i+1)%m)*8+(k+1)%8,i*8+(k+1)%8) for i in range(m if fech else m-1) for k in range(8)]
        if not fech: F+=[tuple(range(8)),tuple((m-1)*8+k for k in range(7,-1,-1))]
        s.add(V,F)
    def obj(s,nome,mat,**k): return obj(nome,s.v,s.f,mat,**k)
def anel(nome,mat,*a,pai=None,**k):
    m=Malha(); m.arco(*a,**k); return m.obj(nome,mat,pai=pai)
def plano(nome,w,h,mat,pai=None):
    """plano de frente para -Y, UV direto"""
    o=obj(nome,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],mat,pai=pai); u=o.data.uv_layers.new()
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    return o
FT=bpy.data.fonts.load(AQ+'/assets/fonts/BarlowCondensed-Bold.ttf')
def texto(s,tam,ext,bev,mat,pai=None,esp=1.):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.font=FT; c.size=tam; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=2; c.resolution_u=6; c.align_x='CENTER'; c.align_y='CENTER'; c.space_character=esp
    for m in(mat if isinstance(mat,list) else [mat]): c.materials.append(m)
    o=bpy.data.objects.new('t',c); S.collection.objects.link(o); o.parent=pai; o.rotation_euler=(pi/2,0,0); return o
def texto_anel(frase,r,tam,ext,mat,y=0,pai=None,voltas=1,mats=None):
    """frase em volta de um anel (assinatura da referência), letra por letra"""
    p=vazio('ta',pai); fr=frase*voltas; W=[]
    from PIL import ImageFont
    f=ImageFont.truetype(AQ+'/assets/fonts/BarlowCondensed-Bold.ttf',100); W=[f.getlength(c) for c in fr]; tot=sum(W); a=pi/2; cache={}
    for c,w in zip(fr,W):
        am=a-pi*w/tot; a-=2*pi*w/tot
        if c==' ': continue
        o=texto(c,tam,ext,.0,mat,p) if c not in cache else bpy.data.objects.new('t',cache[c].data)
        if c in cache: S.collection.objects.link(o); o.parent=p
        cache[c]=o; o.location=(r*cos(am),y,r*sin(am)); o.rotation_euler=(pi/2,-(am-pi/2),0)
        o.rotation_euler=(Matrix.Rotation(-(am-pi/2),3,'Y')@Matrix.Rotation(pi/2,3,'X')).to_euler()
    print('escala texto anel',tot*tam/100*.72,2*pi*r); return p
def iris(R,n,mat,esp=.03,pai=None,filete=None,tilt=4.5):
    """diafragma mecânico: n lâminas curvas que giram no pino da borda. devolve função(abertura 0..1)"""
    raiz=vazio('iris',pai); L=[]
    ps=[]
    K=14
    for i in range(K+1):
        u=i/K; x=R*(1-1.42*u); ps.append((x, .10*R*sin(pi*u)*(1 if u<.7 else 1)-.10*R*sin(pi*.704)*u/.704 if u<.704 else 0.0-(u-.704)*.02*R))
    for i in range(K+1):
        u=i/K; an=pi*.80*(1-u); ps.append((R*1.04*cos(an)+0, R*1.04*sin(an)*.98))
    N=len(ps); ch=esp*.35
    c=(sum(p[0] for p in ps)/N,sum(p[1] for p in ps)/N)
    def enc(p,k): d=Vector((c[0]-p[0],c[1]-p[1])); d.normalize(); return (p[0]+d.x*k,p[1]+d.y*k)
    V=[(p[0]-R,y,p[1]) for y,k in((-esp/2,ch),(-esp/2+ch,0),(esp/2,0)) for p in [enc(q,k) for q in ps]]
    Fc=[tuple(range(N)),tuple(range(3*N-1,2*N-1,-1))]+[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(2) for i in range(N)]
    me0=None
    for k in range(n):
        g=vazio('g',raiz); g.rotation_euler=(0,-2*pi*k/n,0)
        o=obj('lam',V,Fc,mat,pai=g) if me0 is None else bpy.data.objects.new('lam',me0)
        if me0 is not None: S.collection.objects.link(o); o.parent=g
        else: me0=o.data
        o.location=(R,0,0); L.append(o)
        if filete:
            q=ps[:K+1]; w=esp*.35; v=[]; 
            for p in q: v+=[(p[0]-R,-esp*.62,p[1]+w*.6),(p[0]-R,-esp*.62,p[1]+w*2.0)]
            fo=obj('fil',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(int(K*.52))],filete,pai=o)
        ma=Malha(); ma.arco(0,esp*1.3,-esp*1.6,-esp*.4,n=10,ch=esp*.15); pino=ma.obj('pino',ACO,pai=g); pino.location=(R*.97,0,0)
    def pose(ab,f):
        for o in L:
            o.rotation_mode='XYZ'
            # inclina um pouco cada lâmina para passar por cima da vizinha
            o.rotation_euler=(Matrix.Rotation(rad(tilt),3,'X')@Matrix.Rotation(rad(58)*ab,3,'Y')).to_euler(); o.keyframe_insert('rotation_euler',frame=f)
    raiz['n']=n; return raiz,pose
def area(loc,alvo,w,h,p,cor=(1,1,1),pai=None):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=p; l.color=cor; o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.parent=pai; return o
ANIM=[]   # funções (t,f) chamadas em cada quadro
def gira(o,fn): ANIM.append(lambda t,f:(setattr(o,'rotation_euler',(o.rotation_euler[0],fn(t),o.rotation_euler[2])),o.keyframe_insert('rotation_euler',frame=f)))
def valor(sock,fn): ANIM.append(lambda t,f:(setattr(sock,'default_value',fn(t)),sock.keyframe_insert('default_value',frame=f)))
def energia(o,fn): ANIM.append(lambda t,f:(setattr(o.data,'energy',fn(t)),o.data.keyframe_insert('energy',frame=f)))
def visivel(objs,a,b):
    """só existe nos quadros a..b (alivia o render)"""
    for o in objs:
        for f,h in((F0-1,not(a<=F0-1)),(a,False),(b+1,True)):
            o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
def desc(o): return [o]+[x for c in o.children for x in desc(c)]
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.clip_start=.01; cam.data.dof.use_dof=True
def mira(pos,alvo,rol,lente,foco,fst,f):
    q=(Vector(alvo)-Vector(pos)).to_track_quat('-Z','Y'); cam.rotation_mode='QUATERNION'; q=q@Euler((0,0,rol)).to_quaternion()
    if f>F0 and cam.rotation_quaternion.dot(q)<0: q.negate()
    cam.location=pos; cam.rotation_quaternion=q; cam.data.lens=lente; cam.data.dof.focus_distance=foco; cam.data.dof.aperture_fstop=fst
    for p in('location','rotation_quaternion'): cam.keyframe_insert(p,frame=f)
    cam.data.keyframe_insert('lens',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f); cam.data.dof.keyframe_insert('aperture_fstop',frame=f)
def faiscas(n,centro,raio,t0,vel,tam=.035,dur=2.5,grav=1.2,brilho=.35,mat=None,pai=None,prof=1.):
    """lascas de metal voando do centro a partir de t0"""
    me=None; led=luz('fa',f=12)
    for i in range(n):
        an=random.uniform(0,2*pi); el=random.uniform(-.8,.8); d=Vector((cos(an)*cos(el),sin(el)*prof,sin(an)*cos(el))); v=d*vel*random.uniform(.25,1); r=d*raio*random.uniform(.6,1.1); s=tam*random.uniform(.3,1.3)
        m=led if random.random()<brilho else (mat or ACO); L=s*(3.5 if m is led else 1.4); w=s*(.22 if m is led else .8)
        o=obj('fs',[(-L/2,0,0),(0,-w/2,w/3),(L/2,0,0),(0,w/2,-w/3),(0,0,w/2)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)],m,pai=pai); w3=[random.uniform(-9,9) for _ in range(3)]
        def fn(t,f,o=o,v=v,r=r,w3=w3,m=m):
            u=max(0,t-t0); k=(1-math.exp(-1.7*u))/1.7; o.location=Vector(centro)+r+v*k+Vector((0,0,-grav*u*u*.5)); e=0. if t<t0 else cl(1-(u/dur))**.6; o.scale=(e+1e-4,)*3
            if m is led: o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('X','Z'); o.keyframe_insert('rotation_quaternion',frame=f)
            else: o.rotation_euler=[a*u for a in w3]; o.keyframe_insert('rotation_euler',frame=f)
            o.keyframe_insert('location',frame=f); o.keyframe_insert('scale',frame=f)
        ANIM.append(fn)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.012,.014,1)
exec(open(AQ+('/cena_a.py' if CENA=='A' else '/cena_b.py')).read())
for f in range(F0-1,F1+2):
    for fn in ANIM: fn(f/FPS,f)
# ---------- render
r=S.render; r.engine='CYCLES'; c=S.cycles; c.samples=AM; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=3; c.transparent_max_bounces=12; c.transmission_bounces=0; c.caustics_reflective=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=0
r.resolution_x,r.resolution_y,r.resolution_percentage=1920,1080,ESC; r.use_motion_blur=True; r.motion_blur_shutter=.38; r.use_persistent_data=True
r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.color_mode='RGB'; S.view_settings.view_transform='Raw' if 'Raw' in [x.name for x in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
os.makedirs(OUT,exist_ok=True)
qs=[int(x) for x in QS.split(',')] if '-' not in QS else list(range(int(QS.split('-')[0]),int(QS.split('-')[1])+1))
for q in qs:
    p=f'{OUT}/{q:04d}.exr'
    if os.path.exists(p) and ESC>60: continue
    t0=time.time(); S.frame_set(q); r.filepath=p+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('Q',q,round(time.time()-t0,1),flush=True)
