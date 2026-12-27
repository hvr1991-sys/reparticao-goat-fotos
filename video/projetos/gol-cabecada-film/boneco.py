"""Boneco articulado (3D simples, medidas em metros) que vira silhueta para o traço. Também mistura com poses tiradas de foto."""
import cv2, numpy as np
R=np.radians
OSSO=dict(coxa=.43,canela=.43,pe=.17,tronco=.50,pescoco=.27,braco=.29,ante=.25,mao=.10,omb=.19,quad=.10)
# juntas 0..16 = padrão COCO; 17,18 = pontas dos pés; 19,20 = mãos; 21 = centro da cabeça
def corpo(yaw=0,lean=8,roll=0,pe=((0,5,3),(0,5,3)),br=((0,20,8),(0,20,8)),lado=0,cabeca=0,incl=.12):
    """yaw: 0 = de lado para a direita, 90 = de frente, 180 = para a esquerda, -90 = de costas.
    pe/br: (esquerdo, direito) com (ângulo para a frente, dobra, abertura para o lado). Devolve as juntas em metros, chão em y=0."""
    B=OSSO; J=np.zeros((22,3)); L,Ri=1,-1
    up=np.array([np.sin(R(lean)),np.sin(R(lado)),np.cos(R(lean))]); up/=np.linalg.norm(up)
    d=lambda th,ab,s:np.array([np.sin(R(th))*np.cos(R(ab)),s*np.sin(R(ab)),-np.cos(R(th))*np.cos(R(ab))])
    ps=up*B['tronco']; J[21]=ps+(up*.75+np.array([np.sin(R(lean+cabeca)),0,np.cos(R(lean+cabeca))])*.25)*B['pescoco']
    J[0:5]=J[21]
    for s,(om,co,pu,qu,jo,to,po,ma),(t,k,a),(bt,bk,ba) in ((L,(5,7,9,11,13,15,17,19),pe[0],br[0]),(Ri,(6,8,10,12,14,16,18,20),pe[1],br[1])):
        J[qu]=[0,s*B['quad'],0]; J[jo]=J[qu]+d(t,a,s)*B['coxa']; J[to]=J[jo]+d(t-k,a*.6,s)*B['canela']; J[po]=J[to]+d(t-k+78,a*.6,s)*B['pe']
        J[om]=ps+np.array([0,s*B['omb'],-.03]); J[co]=J[om]+d(bt+lean*.6,ba,s)*B['braco']; J[pu]=J[co]+d(bt+lean*.6+bk,ba*.7,s)*B['ante']; J[ma]=J[pu]+d(bt+lean*.6+bk*1.05,ba*.7,s)*B['mao']
    J[:,2]-=J[[15,16,17,18],2].min()-.05
    c,s=np.cos(R(yaw)),np.sin(R(yaw)); x=J[:,0]*c+J[:,1]*s; z=J[:,0]*s-J[:,1]*c; P=np.stack([x,-J[:,2]+incl*z],1)
    if roll:
        o=P[[11,12]].mean(0); q=P-o; r=R(roll); P=o+np.stack([q[:,0]*np.cos(r)-q[:,1]*np.sin(r),q[:,0]*np.sin(r)+q[:,1]*np.cos(r)],1)
    return P
def corre(f,yaw,forca=1.,lean=None,**k):
    """Passada de corrida; f = fase em voltas (1 volta = 2 passos)."""
    pe=[];br=[]
    for s in (0,.5):
        a=2*np.pi*(f+s); pe.append((8*forca+42*forca*np.sin(a),14+82*forca*max(0,np.cos(a))**1.2,3)); br.append((-38*forca*np.sin(a)-4,30+55*forca,9))
    P=corpo(yaw,4+11*forca if lean is None else lean,0,pe,br,**k); P[:,1]-=.05*forca*abs(np.sin(2*np.pi*f)); return P
def mistura(A,B,u): return A+(B-A)*u
def da_foto(k,cab,s=1.):
    """22 juntas a partir dos 17 pontos lidos na foto."""
    J=np.zeros((22,2)); J[:17]=k[:,:2]; J[21]=cab; J[:5]=cab
    for a,b,m,f in ((7,9,19,.4),(8,10,20,.4)): J[m]=J[b]+(J[b]-J[a])*f
    for a,b,m in ((13,15,17),(14,16,18)): v=J[b]-J[a]; J[m]=J[b]+v*.36+[-.05*np.hypot(*v),0]
    return J
def silhueta(J,m,cor,tam=720):
    """J já em pixels do quadro; m = pixels por metro. Devolve o dicionário que a figura() desenha."""
    M=np.zeros((tam,tam),np.uint8); S=16
    def cap(a,b,ra,rb):
        a,b=J[a] if np.isscalar(a) else a,J[b] if np.isscalar(b) else b
        for u in np.linspace(0,1,max(3,int(np.hypot(*(b-a))/max(1,.3*min(ra,rb)*m)))):
            p=a+(b-a)*u; cv2.circle(M,(int(p[0]*S),int(p[1]*S)),int(max(1.,(ra+(rb-ra)*u)*m)*S),1,-1,cv2.LINE_8,4)
    for q,j,t,p in ((11,13,15,17),(12,14,16,18)): cap(q,j,.092,.072); cap(j,t,.064,.046); cap(t,p,.045,.036)
    for o,c,p,h in ((5,7,9,19),(6,8,10,20)): cap(o,c,.062,.052); cap(c,p,.048,.036); cap(p,h,.036,.034)
    n=J[[5,6]].mean(0); q=J[[11,12]].mean(0); cv2.fillPoly(M,[(J[[5,6,12,11]]*S).astype(np.int32)],1,cv2.LINE_8,4)
    cap(5,6,.065,.065); cap(11,12,.095,.095); cap(n,q,.13,.115); cap(n,21,.055,.055); cap(21,21,.115,.115)
    ys,xs=np.nonzero(M)
    if len(xs)<30: return None
    k=np.c_[J[:17],np.ones(17)]
    return dict(m=M,b=np.array([xs.min(),ys.min(),xs.max()+1,ys.max()+1],float),cab=J[21].copy(),k=k,cor=cor)
def recorte(f,T,cor,tam=720):
    """Silhueta real de uma foto, levada para o quadro. T(p) = ponto da foto -> quadro (escala uniforme T.s)."""
    m=np.unpackbits(f['m'])[:f['forma'][0]*f['forma'][1]].reshape(f['forma']); o=T(np.zeros((1,2)))[0]
    M=cv2.warpAffine(m.astype(np.float32),np.float32([[T.s,0,o[0]],[0,T.s,o[1]]]),(tam,tam),flags=cv2.INTER_AREA); M=(M>.5).astype(np.uint8)
    ys,xs=np.nonzero(M)
    if len(xs)<30: return None
    k=f['k'].copy(); k[:,:2]=T(k[:,:2]); return dict(m=M,b=np.array([xs.min(),ys.min(),xs.max()+1,ys.max()+1],float),cab=T(f['cab'][None])[0],k=k,cor=cor)
