"""Shkruan glTF për MSFS 2024 nga pemët obj8. Çdo dataref = një animacion glTF me emër (100 kuadro)."""
import numpy as np, json, re, zlib
from obj8 import rot,quat,conv_rot,FLIP
DUR=100/24
def slug(d): return re.sub(r'_+','_',re.sub(r'[^A-Za-z0-9]','_',d.replace('sim/flightmodel2/','').replace('sim/cockpit2/','').replace('sim/','').replace('laminar/B747/',''))).strip('_')
def interp(keys,v):
    if v<=keys[0][0]: return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if v<=b: return y if b==a else x+(y-x)*(v-a)/(b-a)
    return keys[-1][1]
class Gltf:
    def __init__(s): 
        s.bin=bytearray(); s.d=dict(asset=dict(version='2.0',generator='b744-msfs24',extensions={'ASOBO_normal_map_convention':{'tangent_space_convention':'DirectX'}}),
          extensionsUsed=['ASOBO_normal_map_convention','ASOBO_unique_id'],scene=0,scenes=[dict(name='Scene',nodes=[])],nodes=[],materials=[],meshes=[],textures=[],images=[],samplers=[{'magFilter':9729,'minFilter':9987}],accessors=[],bufferViews=[],animations=[],buffers=[])
        s.mats={}; s.texs={}; s.chan={}; s.ranges={}; s.clicks=[]; s.visnodes=[]; s.litnodes=[]; s.dynpos=[]; s.par={}; s.tris=0; s.used=set()
    def acc(s,a,typ,target=None,mm=False):
        a=np.ascontiguousarray(a); ct=5126 if a.dtype==np.float32 else 5125
        while len(s.bin)%4: s.bin.append(0)
        bv=dict(buffer=0,byteOffset=len(s.bin),byteLength=a.nbytes); s.bin+=a.tobytes()
        if target: bv['target']=target
        s.d['bufferViews'].append(bv); r=dict(bufferView=len(s.d['bufferViews'])-1,componentType=ct,count=len(a),type=typ)
        if mm: f=a.reshape(len(a),-1); r['min']=f.min(0).tolist(); r['max']=f.max(0).tolist()
        s.d['accessors'].append(r); return len(s.d['accessors'])-1
    def tex(s,uri):
        if uri not in s.texs:
            s.d['images'].append(dict(uri=uri,mimeType='image/png',name=uri.split('/')[-1][:-4])); s.d['textures'].append(dict(sampler=0,source=len(s.d['images'])-1)); s.texs[uri]=len(s.d['textures'])-1
        return s.texs[uri]
    def mat(s,name,m):
        if name in s.mats: return s.mats[name]
        s.d['materials'].append(dict(name=name,**m)); s.mats[name]=len(s.d['materials'])-1
        for e in m.get('extensions',{}): 
            if e not in s.d['extensionsUsed']: s.d['extensionsUsed'].append(e)
        return s.mats[name]
    def uniq(s,n):
        b=n; i=2
        while n in s.used: n=f'{b}_{i}'; i+=1
        s.used.add(n); return n
    def node(s,name,parent=None,**k):
        name=s.uniq(name); s.d['nodes'].append(dict(name=name,extensions={'ASOBO_unique_id':{'id':name}},**k)); i=len(s.d['nodes'])-1
        if parent is None: s.d['scenes'][0]['nodes'].append(i)
        else: s.d['nodes'][parent].setdefault('children',[]).append(i); s.par[i]=parent
        return i
    def addmesh(s,name,P,N,U,I,m):
        t=np.asarray(P,float)[np.asarray(I).reshape(-1,3)]; ok=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>1e-12   # trekëndëshat pa sipërfaqe e prishin optimizuesin e fspackagetool
        if ok.any() and not ok.all(): I=np.asarray(I).reshape(-1,3)[ok].ravel()
        s.tris+=len(I)//3
        pr=dict(attributes=dict(POSITION=s.acc(P.astype(np.float32),'VEC3',34962,True),NORMAL=s.acc(N.astype(np.float32),'VEC3',34962),TEXCOORD_0=s.acc(U.astype(np.float32),'VEC2',34962)),indices=s.acc(I.astype(np.uint32),'SCALAR',34963),material=m)
        s.d['meshes'].append(dict(name=name,primitives=[pr])); return len(s.d['meshes'])-1
    def world(s,g,P):
        p=np.asarray(P,float).mean(0)
        while g is not None:
            n=s.d['nodes'][g]; x,y,z,w=n.get('rotation',(0,0,0,1)); u=np.array([x,y,z]); p=p+2*np.cross(u,np.cross(u,p)+w*p)+np.array(n.get('translation',(0,0,0))); g=s.par.get(g)
        return p
    def add(s,o,pre,matfn,static,clickmat=None,skip=None,parent=None,prune=None):
        """static: funksion dataref->vlerë fikse ose None (dinamik)."""
        kids={}; 
        for n in o.nodes[1:]: kids.setdefault(id(n.parent),[]).append(n)
        def has(n): return bool(n.geo) or any(has(k) for k in kids.get(id(n),[]))
        def rec(n,par):
            if not has(n): return
            R,T=n.R,n.T; dyn=False
            if n.kind in 'RT':
                sv=static(n.dref)
                if sv is not None:
                    v=interp(n.keys,sv)
                    if n.kind=='R': R=R@rot(n.axis,v)
                    else: T=T+R@v
                else: dyn=True
            if n is o.nodes[0]: g=par if par is not None else s.node(pre)
            else:
                nm=pre+'_'+(slug(n.dref) if n.dref else 'g')
                if prune and prune(n): return
                v0=n.keys[0][1] if dyn else None
                R1=R@rot(n.axis,v0) if dyn and n.kind=='R' else R; T1=T+R@v0 if dyn and n.kind=='T' else T
                g=s.node(nm,par,translation=(T1*FLIP).tolist(),rotation=quat(conv_rot(R1)).tolist())
                if dyn: s.chan.setdefault(n.dref+(f'@{n.loop:g}' if n.loop else ''),[]).append((g,n.kind,R,T,n.axis,n.keys))
                if n.kind=='vis': s.visnodes.append((s.d['nodes'][g]['name'],n.vis[0]))
                if dyn: s.dynpos.append((n.dref,g))
            for (k,key,cock),parts in n.geo.items():
                P,N,U,I=o.mesh(parts)
                if skip and skip(k,key,cock,P,U): continue
                if k=='dukshem':
                    m,lit=matfn(o,key,cock,P,U)
                    if m is None: continue
                    nm=s.uniq(f"{pre}_{'LIT_'+slug(lit) if lit else 'M'}"); s.used.discard(nm)
                    x=s.node(nm,g,mesh=s.addmesh(nm,P,N,U,I,m))
                    if lit: s.litnodes.append((s.d['nodes'][x]['name'],lit))
                elif clickmat is not None:
                    mp=dict(o.manips[key],pos=s.world(g,P).tolist()); nm=f"CLK_{key:03d}"
                    x=s.node(nm,g,mesh=s.addmesh(nm,P,N,U,I,clickmat)); s.clicks.append((s.d['nodes'][x]['name'],mp))
            for k in kids.get(id(n),[]): rec(k,g)
        rec(o.nodes[0],parent)
    def finish(s,path,scale=None):
        for dref,chs in s.chan.items():
            lo=min(c[5][0][0] for c in chs); hi=max(c[5][-1][0] for c in chs); s.ranges[dref]=(lo,hi)
            an=dict(name=slug(dref.replace('@','_LOOP')),channels=[],samplers=[])
            for g,kind,R,T,ax,keys in chs:
                ks=[]
                for (a,x),(b,y) in zip(keys,keys[1:]):
                    n=max(1,int(abs(y-x)//45)+1) if kind=='R' else 1
                    ks+=[(a+(b-a)*i/n,x+(y-x)*i/n) for i in range(n)]
                ks.append(keys[-1]); ks=[(lo,ks[0][1])]*(ks[0][0]>lo)+ks+[(hi,ks[-1][1])]*(ks[-1][0]<hi)
                t=[(k[0]-lo)/((hi-lo) or 1)*DUR for k in ks]
                for i in range(1,len(t)):
                    if t[i]<=t[i-1]: t[i]=t[i-1]+1e-5
                if kind=='R':
                    q=[]; 
                    for k in ks:
                        v=quat(conv_rot(R@rot(ax,k[1]))); q.append(-v if q and np.dot(q[-1],v)<0 else v)
                    out,ty,pa=np.array(q),'VEC4','rotation'
                else: out,ty,pa=np.array([(T+R@k[1])*FLIP for k in ks]),'VEC3','translation'
                an['samplers'].append(dict(input=s.acc(np.array(t,np.float32),'SCALAR',mm=True),output=s.acc(out.astype(np.float32),ty),interpolation='LINEAR'))
                an['channels'].append(dict(sampler=len(an['samplers'])-1,target=dict(node=g,path=pa)))
            s.d['animations'].append(an)
        if not s.d['animations']: del s.d['animations']
        s.d['buffers']=[dict(uri=path.split('/')[-1].replace('.gltf','.bin'),byteLength=len(s.bin))]
        for k in('textures','images'): 
            if not s.d[k]: del s.d[k]
        json.dump(s.d,open(path,'w')); open(path.replace('.gltf','.bin'),'wb').write(s.bin)
