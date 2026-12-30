"""Krahason gjeometrinë burim me atë të ndërtuar: tipat, numrin e kulmeve, kufijtë, indekset jashtë kufirit."""
import json,numpy as np,collections
S='projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/'; P='projekti/Packages/fosswings-aircraft-b744/SimObjects/Airplanes/FossWings_B744/model/'
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def load(d,m):
    g=json.load(open(d+m+'.gltf')); return g,np.fromfile(d+m+'.bin',np.uint8)
def acc(g,b,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; t=np.dtype(CT[a['componentType']]); n=NC[a['type']]; st=v.get('byteStride') or t.itemsize*n; o=v.get('byteOffset',0)+a.get('byteOffset',0)
    idx=o+np.arange(a['count'])[:,None]*st+np.arange(t.itemsize*n)[None]; return b[idx].copy().view(t).reshape(-1,n)
def mat(n):
    x,y,z,w=n.get('rotation',(0,0,0,1)); R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M=np.eye(4); M[:3,:3]=R*np.array(n.get('scale',(1,1,1))); M[:3,3]=n.get('translation',(0,0,0)); return M
for m in('B744_Interior','B744_Exterior'):
    for d in(S,P):
        g,b=load(d,m); print('\n##',m,'burim' if d==S else 'NDERTUAR',{k:len(v) for k,v in g.items() if isinstance(v,list)}, g.get('extensionsUsed'))
        W={}
        def rec(i,M):
            W[i]=M@mat(g['nodes'][i])
            for c in g['nodes'][i].get('children',[]): rec(c,W[i])
        for r in g['scenes'][0]['nodes']: rec(r,np.eye(4))
        T=collections.Counter(); big=[]; out=[]
        for i,n in enumerate(g['nodes']):
            if 'mesh' not in n: continue
            for p in g['meshes'][n['mesh']]['primitives']:
                a=g['accessors'][p['attributes']['POSITION']]; ia=g['accessors'][p['indices']]; T[(a['componentType'],a['type'],a.get('normalized'),ia['componentType'],p.get('mode',4))]+=1
                q=acc(g,b,p['attributes']['POSITION'])[:,:3].astype(float); ix=acc(g,b,p['indices']).ravel(); ex=p.get('extras',{}).get('ASOBO_primitive',{}); bv=ex.get('BaseVertexIndex',0); st=ex.get('StartIndex',0); pc=ex.get('PrimitiveCount'); use=ix[st:st+pc*3]+bv if pc else ix
                if use.max()>=len(q): out.append((n['name'],int(use.max()),len(q))); continue
                w=q[use]@W[i][:3,:3].T+W[i][:3,3]; t=w.reshape(-1,3,3); e=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1)
                big.append((float(e.max()),n['name'],len(q),len(use)//3,w.min(0).round(2).tolist(),w.max(0).round(2).tolist()))
        big.sort(reverse=True); print('tipat',dict(T)); print('indekse jashtë',out[:8],len(out)); [print('  brinja max %.2f %s kulme %d tris %d %s %s'%x) for x in big[:7]]; print('  më shumë kulme',[(x[1],x[2]) for x in sorted(big,key=lambda x:-x[2])[:6]])
