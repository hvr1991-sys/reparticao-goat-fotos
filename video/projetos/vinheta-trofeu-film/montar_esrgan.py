# monta o RRDBNet x4plus em ONNX lendo o .pth sem torch
import zipfile,pickle,sys,collections,numpy as np,onnx
from onnx import helper as h,numpy_helper as nh,TensorProto as T
z=zipfile.ZipFile(sys.argv[1]); root=z.namelist()[0].split('/')[0]
class St: 
    def __init__(s,n): s.__name__=n
def rebuild(st,off,size,stride,*a):
    d=np.frombuffer(z.read(f'{root}/data/{st[2]}'),np.float32); n=int(np.prod(size)); return d[off:off+n].reshape(size).copy()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if n=='_rebuild_tensor_v2': return rebuild
        if n=='OrderedDict': return collections.OrderedDict
        if n=='FloatStorage': return St(n)
        raise Exception('bloqueado '+m+n)
    def persistent_load(s,p): return p
d=U(z.open(f'{root}/data.pkl')).load(); w=d.get('params_ema',d)
N=[];I=[nh.from_array(np.array(.2,np.float32),'k'),nh.from_array(np.array([1,1,2,2],np.float32),'sc')];c=[0]
def nd(op,i,**a): c[0]+=1;o=f't{c[0]}';N.append(h.make_node(op,i,[o],**a));return o
def conv(x,n):
    for s in('weight','bias'): I.append(nh.from_array(w[f'{n}.{s}'],f'{n}.{s}'))
    return nd('Conv',[x,n+'.weight',n+'.bias'],pads=[1]*4)
lr=lambda x:nd('LeakyRelu',[x],alpha=.2)
f=conv('x','conv_first');b=f
for i in range(23):
    r=b
    for j in(1,2,3):
        fs=[b]
        for k in range(1,5): fs.append(lr(conv(fs[0] if k==1 else nd('Concat',fs,axis=1),f'body.{i}.rdb{j}.conv{k}')))
        b=nd('Add',[b,nd('Mul',[conv(nd('Concat',fs,axis=1),f'body.{i}.rdb{j}.conv5'),'k'])])
    b=nd('Add',[r,nd('Mul',[b,'k'])])
f=nd('Add',[f,conv(b,'conv_body')])
for n in('conv_up1','conv_up2'): f=lr(conv(nd('Resize',[f,'','sc'],mode='nearest',nearest_mode='floor',coordinate_transformation_mode='asymmetric'),n))
o=conv(lr(conv(f,'conv_hr')),'conv_last');N.append(h.make_node('Identity',[o],['y']))
v=lambda n:h.make_tensor_value_info(n,T.FLOAT,[None,3,None,None])
m=h.make_model(h.make_graph(N,'g',[v('x')],[v('y')],I),opset_imports=[h.make_opsetid('',17)]);m.ir_version=9
onnx.save(m,sys.argv[2])
