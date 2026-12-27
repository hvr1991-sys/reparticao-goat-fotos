"""converte o realesr-general-x4v3.pth (pesos lidos sem torch, com unpickler restrito) em ONNX"""
import zipfile,pickle,sys,numpy as np,onnx,collections
from onnx import helper as h,numpy_helper as nh,TensorProto as TP
def carrega(p):
    z=zipfile.ZipFile(p);b=[n for n in z.namelist() if n.endswith('data.pkl')][0];r=b[:-8]
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if n=='OrderedDict': return collections.OrderedDict
            if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a:(st[off:off+int(np.prod(size))].reshape(size))
            if n in('FloatStorage','HalfStorage'): return {'FloatStorage':np.float32,'HalfStorage':np.float16}[n]
            raise Exception(m+n)
        def persistent_load(s,i): return np.frombuffer(z.read(r+'data/'+i[2]),i[1])
    return U(z.open(b)).load()
a=carrega(sys.argv[1]);b=carrega(sys.argv[2]);a=a.get('params',a);b=b.get('params',b);w=float(sys.argv[4])
d={k:(a[k]*w+b[k]*(1-w)).astype(np.float32) for k in a}
ns=[];ini=[];x='in';i=0
ks=sorted({int(k.split('.')[1]) for k in d})
for k in ks:
    W=d[f'body.{k}.weight']
    if W.ndim==4:
        ini+=[nh.from_array(W,f'w{k}'),nh.from_array(d[f'body.{k}.bias'],f'b{k}')];ns.append(h.make_node('Conv',[x,f'w{k}',f'b{k}'],[f'o{k}'],pads=[1]*4,kernel_shape=[3,3]))
    else:
        ini.append(nh.from_array(W.reshape(-1,1,1),f'w{k}'));ns.append(h.make_node('PRelu',[x,f'w{k}'],[f'o{k}']))
    x=f'o{k}'
ns.append(h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'))
ini.append(nh.from_array(np.array([1,1,4,4],np.float32),'sc'));ns.append(h.make_node('Resize',['in','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'))
ns.append(h.make_node('Add',['ps','up'],['out']))
g=h.make_graph(ns,'g',[h.make_tensor_value_info('in',TP.FLOAT,[1,3,'h','w'])],[h.make_tensor_value_info('out',TP.FLOAT,[1,3,'H','W'])],ini)
m=h.make_model(g,opset_imports=[h.make_opsetid('',16)]);m.ir_version=8;onnx.checker.check_model(m);onnx.save(m,sys.argv[3]);print('ok',len(ks))
