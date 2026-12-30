"""Zhvendosja e çdo sipërfaqeje në vlerën maksimale (glTF: x majtas, y lart, z para)."""
import json,sys,numpy as np
from obj8 import *
sys.path.insert(0,'.')
from perbashket import *
def rotq(q,p): u=np.array(q[:3]);return p+2*np.cross(u,np.cross(u,p)+q[3]*p)
def run(f,flt):
    d=json.load(open(f'{MOD}/{f}.gltf')); b=open(f'{MOD}/{f}.bin','rb').read(); N=d['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}
    def acc(i):
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; k={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.frombuffer(b,np.float32,a['count']*k,v['byteOffset']).reshape(-1,k)
    def cen(g,first=True):
        r=[]; n=N[g]
        if 'mesh' in n:
            for p in d['meshes'][n['mesh']]['primitives']: r.append(acc(p['attributes']['POSITION']).astype(float))
        for c in n.get('children',[]):
            q=cen(c)
            if q is not None: m=N[c]; r.append(np.array([rotq(m.get('rotation',(0,0,0,1)),p) for p in q[::max(1,len(q)//60)]])+m.get('translation',(0,0,0)))
        return np.vstack(r) if r else None
    def up(g,p):
        while g is not None: n=N[g]; p=rotq(n.get('rotation',(0,0,0,1)),p)+n.get('translation',(0,0,0)); g=par.get(g)
        return p
    for a in d['animations']:
        if not re.search(flt,a['name']): continue
        o=[]
        for c in a['channels'][:2]:
            s=a['samplers'][c['sampler']]; V=acc(s['output']); g=c['target']['node']; C=cen(g)
            if C is None: continue
            c0=C.mean(0); n=N[g]; P=[]
            for v in (V[0],V[-1]):
                q=v if c['target']['path']=='rotation' else n.get('rotation',(0,0,0,1)); t=v if c['target']['path']=='translation' else n.get('translation',(0,0,0))
                P.append(up(par.get(g),rotq(q,c0)+np.array(t)))
            o.append((np.round(P[0],2).tolist(),np.round(P[1]-P[0],3).tolist()))
        print(a['name'],o)
run(sys.argv[1],sys.argv[2])
