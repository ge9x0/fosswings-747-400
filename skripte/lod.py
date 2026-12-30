"""Nivelet e lehta (LOD) të modelit. MSFS 2024 nuk e vizaton një model me shumë pika kur zë pak vend në ekran (LOD Selection System),
prandaj kabina nuk dukej nga jashtë. Nyjet dhe animacionet mbeten; pikat e afërta bashkohen sipas rrjetës g (metra)."""
import json,re,os,sys,numpy as np
from perbashket import *
T={5126:'f4',5125:'u4',5123:'u2'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def lehteso(rr,dst,rregulla,kap,heq=None):
    """rregulla(emri,përmasat) -> g ose None (hiqet)"""
    g=json.load(open(rr+'.gltf')); b=open(rr+'.bin','rb').read(); out=bytearray(); V=[]; A=[]; vj={}
    def lex(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; return np.frombuffer(b,T[a['componentType']],a['count']*K[a['type']],v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,K[a['type']])
    def shto(x,typ,tg=None,mm=False):
        while len(out)%4: out.append(0)
        v=dict(buffer=0,byteOffset=len(out),byteLength=x.nbytes); out.extend(np.ascontiguousarray(x).tobytes())
        if tg: v['target']=tg
        V.append(v); a=dict(bufferView=len(V)-1,componentType=5126 if x.dtype==np.float32 else 5125,count=len(x),type=typ)
        if mm: a['min']=x.min(0).tolist(); a['max']=x.max(0).tolist()
        A.append(a); return len(A)-1
    M=[]; nv={}; tot=0; tri=0; memo={}
    for n in g['nodes']:
        if 'mesh' not in n: continue
        me=g['meshes'][n['mesh']]; P=np.concatenate([lex(p['attributes']['POSITION']) for p in me['primitives']]); s=P.max(0)-P.min(0); q=None if heq and heq.search(n['name']) else rregulla(n['name'],s)
        key=(n['mesh'],q)
        if q is None: n.pop('mesh'); continue
        if key in memo:
            if memo[key] is None: n.pop('mesh')
            else: n['mesh']=memo[key]; tot+=nv[memo[key]]
            continue
        pr=[]
        for p in me['primitives']:
            at=p['attributes']; P,N,U=(lex(at[k]).astype(np.float32) for k in('POSITION','NORMAL','TEXCOORD_0')); I=lex(p['indices']).ravel().astype(np.int64)
            if q<0:   # ndenjëset: vetëm pozicioni bashkohet (shihen nga xhamat)
                _,f,inv=np.unique(np.round(P/-q).astype(np.int64),axis=0,return_index=True,return_inverse=True); I=f[inv.ravel()][I]; t=I.reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; e=P[t]; t=t[np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-9]; I=t.ravel()
            if q>0:
                ax=np.abs(N).argmax(1); sg=N[np.arange(len(N)),ax]<0; ky=np.c_[np.round(P/q),ax*2+sg,np.round(U*8)].astype(np.int64); _,f,inv=np.unique(ky,axis=0,return_index=True,return_inverse=True); I=f[inv.ravel()][I]
                t=I.reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; e=P[t]; t=t[np.linalg.norm(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]),axis=1)>1e-9]; I=t.ravel()
            if not len(I): continue
            u,I=np.unique(I,return_inverse=True); tot+=len(u); tri+=len(I)//3
            pr.append(dict(p,attributes=dict(POSITION=shto(P[u],'VEC3',34962,True),NORMAL=shto(N[u],'VEC3',34962),TEXCOORD_0=shto(U[u],'VEC2',34962)),indices=shto(I.ravel().astype(np.uint32),'SCALAR',34963)))
        if not pr: memo[key]=None; n.pop('mesh'); continue
        M.append(dict(name=me['name'],primitives=pr)); memo[key]=n['mesh']=len(M)-1; nv[len(M)-1]=sum(A[q_['attributes']['POSITION']]['count'] for q_ in pr)
    for an in g.get('animations',[]):
        for sm in an['samplers']:
            for k in('input','output'):
                i=sm[k]
                if i not in vj: a=g['accessors'][i]; vj[i]=shto(lex(i).astype(np.float32),a['type'],mm='min' in a)
                sm[k]=vj[i]
    g['meshes']=M; g['accessors']=A; g['bufferViews']=V; g['buffers']=[dict(uri=os.path.basename(dst)+'.bin',byteLength=len(out))]
    kap>=tot or print("MBI KUFI",kap); open(dst+'.bin','wb').write(out); json.dump(g,open(dst+'.gltf','w'),separators=(',',':')); print(os.path.basename(dst),'pika',tot,'tri',tri,'rrjeta',len(M)); return tot
CL=re.compile(r'^(CLK_|KLIK|EFBT_)'); IMET=re.compile(r'circuit_breaker|bolts|Headset|Flashboi|Glass|Windows|light_spill')
def brenda(g,mn): return lambda e,s: g if s.max()>=mn else None
def jashte(g,mn,kab,det): 
    def f(e,s):
        if s.max()<mn: return None
        if e.startswith('Cabin'): return None if kab is None or kab<0 and 'Seats' in e else -abs(kab)*.95 if 'Seats' in e else abs(kab)
        return det if '_I_M' in e or 'engine' in e and s.max()<1.5 else g
    return f
# (minSize në XML, rregullat, kufiri i pikave)
LODB=[(60,brenda(.012,.05),160000),(10,brenda(.05,.25),32000),(0,brenda(.2,.8),10000)]
LODJ=[(50,jashte(.0068,.042,.16,.029),270000),(20,jashte(.060,.170,-.34,.085),140000),(5,jashte(.178,.56,None,.28),62000),(0,jashte(.9,3,None,None),13000)]
# cargo ka më shumë kulme: qeliza pak më të mëdha, që të hyjë në të njëjtët kufij
LODF=[(50,jashte(.012,.055,.12,.042),270000),(20,jashte(.07,.2,-.25,.105),140000),(5,jashte(.23,.7,None,.36),62000),(0,jashte(1,3.4,None,None),13000)]
def bej(d,emri,L,heq):
    for i,(m,r,k) in enumerate(L,1): lehteso(d+emri,d+f'{emri}_LOD{i}',r,k,heq)
if __name__=='__main__':
    os.nice(10); d=f'{ROOT}/projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/' if len(sys.argv)<2 else sys.argv[1]
    bej(d+'model/','B744_Interior',LODB,re.compile(CL.pattern+'|'+IMET.pattern)); bej(d+'model/','B744_Exterior',LODJ,None)
    if os.path.exists(d+"../FossWings_B744F/model/B744F_Exterior.gltf"): bej(d+"../FossWings_B744F/model/","B744F_Exterior",LODF,None)
