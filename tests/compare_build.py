"""Compares the built package with the source."""
import sys,os; src=open(os.path.dirname(os.path.abspath(__file__))+'/geometry.py').read().split("for m in('B744_Interior'")[0]; exec(src)
def area(g,b,p):
    q=acc(g,b,p['attributes']['POSITION'])[:,:3].astype(float); ix=acc(g,b,p['indices']).ravel()
    if ix.max()>=len(q): return None
    t=q[ix.reshape(-1,3)]; return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2
keq=0
for m in('B744_Interior','B744_Exterior','B744F_Exterior'):
    f=lambda d:d.replace('FossWings_B744/','FossWings_B744F/') if 'B744F' in m else d
    G,B=load(f(S),m); g,b=load(f(P),m); print(m,'bins in gltf',g['buffers'][0]['byteLength'],'on disk',len(b))
    R=sorted((v.get('byteOffset',0),v.get('byteOffset',0)+v['byteLength'],i) for i,v in enumerate(g['bufferViews'])); ov=[(x,y) for x,y in zip(R,R[1:]) if y[0]<x[1]]; print('mbivendosje bufferView',len(ov),ov[:3])
    N={n['name']:n for n in g['nodes'] if 'mesh' in n}
    for n in G['nodes']:
        if 'mesh' not in n: continue
        for a,c in zip(G['meshes'][n['mesh']]['primitives'],g['meshes'][N[n['name']]['mesh']]['primitives']):
            x,y=area(G,B,a),area(g,b,c)
            if y is None or abs(x-y)>.02*x+1e-7:
                keq+=1; ia=g['accessors'][c['indices']]; v=g['bufferViews'][ia['bufferView']]; print('PRISHUR',n['name'],'burim %.5f'%x,'ndërtuar',y,'idx acc',{k:ia.get(k) for k in('byteOffset','componentType','count','bufferView')},'bv',{k:v.get(k) for k in('byteOffset','byteLength','byteStride')})
print('broken meshes',keq); sys.exit(keq>0)
