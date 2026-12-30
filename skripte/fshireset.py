"""Fshirëset e xhamit: dy krahë me gomë, në modelin e brendshëm dhe të jashtëm. Lakimi i xhamit matet nga kulmet e vetë modelit.
Pushimi (poshtë, përgjatë buzës së xhamit, që të mos zërë pamjen) dhe harku 50° janë vlerësim: paketa X-Plane nuk ka fshirëse 3D."""
import json,sys,numpy as np
from pathlib import Path
MOD=Path(__file__).resolve().parents[1]/'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model'; DUR=100/24
XH=np.array([[.07,3.111,27.414],[.07,3.608,26.866],[.281,3.609,26.789],[.449,3.608,26.681],[.627,3.609,26.499],[.742,3.605,26.32],[.851,3.201,26.66],[.721,3.187,26.916],[.418,3.085,27.391],[.29,3.104,27.403],[.176,3.366,27.124],[.358,3.316,27.125]])
N=np.array([.47095801,.68926307,.55055878]); N/=np.linalg.norm(N); X=np.array([1,0,0.])-N*N[0]; X/=np.linalg.norm(X); Y=np.cross(N,X); O=XH[0]
_S=np.array(json.load(open(Path(__file__).resolve().parent/'xham.json')))   # (u,v,lartësia) e matur me rreze mbi trupin dhe xhamin e jashtëm
def sip(u,v):
    """lartësia e sipërfaqes: mesatare lineare lokale e pikave të matura"""
    u,v=np.atleast_1d(np.asarray(u,float)),np.atleast_1d(np.asarray(v,float)); r=[]
    for a,b in zip(u,v):
        w=np.exp(-((_S[:,0]-a)**2+(_S[:,1]-b)**2)/.05**2)+1e-9; A=np.stack([np.ones(len(_S)),_S[:,0]-a,_S[:,1]-b],1); r.append(np.linalg.solve((A*w[:,None]).T@A+np.diag([0,1e-6,1e-6]),(A*w[:,None]).T@_S[:,2])[0])
    return np.array(r)
P0=(.30,-.14); GJ=.74; PARK,FUND=42,100   # boshti nën buzën e xhamit: në pushim fshirësja fshihet pas panelit (matur nga syri i pilotit)
def poza(a):
    """korniza e krahut në këndin a: origjina, boshtet (gjatësi, tërthor, lart)"""
    r=np.radians(a); t=np.linspace(0,GJ,40); u,v=P0[0]+t*np.cos(r),P0[1]+t*np.sin(r); d=sip(u,v); fry=max(0,(d-(d[0]+(d[-1]-d[0])*t/GJ)).max())+.012
    x=X*np.cos(r)+Y*np.sin(r)+N*(d[-1]-d[0])/GJ; x/=np.linalg.norm(x); z=N-x*(N@x); z/=np.linalg.norm(z); return O+X*P0[0]+Y*P0[1]+N*(d[0]+fry),np.stack([x,np.cross(z,x),z],1)
def quat(M):
    w=np.sqrt(max(0,1+M[0,0]+M[1,1]+M[2,2]))/2
    if w>.1: q=[(M[2,1]-M[1,2])/(4*w),(M[0,2]-M[2,0])/(4*w),(M[1,0]-M[0,1])/(4*w),w]
    else:
        i=int(np.argmax(np.diag(M))); j,k=(i+1)%3,(i+2)%3; s=2*np.sqrt(max(1e-12,1+M[i,i]-M[j,j]-M[k,k])); q=[0]*4; q[i]=s/4; q[j]=(M[j,i]+M[i,j])/s; q[k]=(M[k,i]+M[i,k])/s; q[3]=(M[k,j]-M[j,k])/s
    return np.array(q)/np.linalg.norm(q)
def kuti(L):
    """trupa të ngushtuar: (x0,gjysmëgjerësia0,z0a,z0b, x1,gjysmëgjerësia1,z1a,z1b[,y0,y1])"""
    P,Nn,I=[],[],[]
    for q in L:
        x0,w0,a0,b0,x1,w1,a1,b1=q[:8]; y0,y1=(q[8:] or (0,0)); c=np.array([[x0,y0-w0,a0],[x0,y0-w0,b0],[x0,y0+w0,a0],[x0,y0+w0,b0],[x1,y1-w1,a1],[x1,y1-w1,b1],[x1,y1+w1,a1],[x1,y1+w1,b1]]); m=c.mean(0)
        for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            b=len(P); t=c[list(f)]; n=np.cross(t[1]-t[0],t[2]-t[0]); n/=np.linalg.norm(n)
            if n@(t.mean(0)-m)<0: t=t[::-1]; n=-n
            P+=list(t); Nn+=[n]*4; I+=[b,b+1,b+2,b,b+2,b+3]
    return np.array(P,np.float32),np.array(Nn,np.float32),np.array(I,np.uint32)
M_=.45   # mesi i gomës
KRAH=[(-.020,.010,-.03,.016,0,.017,-.03,.020),(0,.017,-.03,.020,.020,.010,-.03,.017),(.015,.0085,.004,.016,.20,.0060,.012,.021),(.20,.0060,.012,.021,M_,.0035,.012,.017),
      (M_-.012,.0050,.004,.016,M_+.012,.0050,.004,.016),(M_-.15,.0028,.0045,.0080,M_,.0040,.0050,.0125),(M_,.0040,.0050,.0125,M_+.15,.0028,.0045,.0080)]
GOMA=[(.17,.0030,-.003,.0045,GJ,.0030,-.003,.0045),(.17,.0013,-.012,-.003,GJ,.0013,-.012,-.003)]
def shto(emri):
    p=MOD/f'{emri}.gltf'; g=json.loads(p.read_text())
    if any(n.get('name')=='FW_WIPER_L' for n in g['nodes']): return 0
    bp=p.with_suffix('.bin'); B=bytearray(bp.read_bytes()); assert len(g['buffers'])==1 and len(B)==g['buffers'][0]['byteLength']
    def acc(a,typ,target=None,mm=False):
        a=np.ascontiguousarray(a)
        while len(B)%4: B.append(0)
        v=dict(buffer=0,byteOffset=len(B),byteLength=a.nbytes); B.extend(a.tobytes())
        if target: v['target']=target
        g['bufferViews'].append(v); r=dict(bufferView=len(g['bufferViews'])-1,componentType=5126 if a.dtype==np.float32 else 5125,count=len(a),type=typ)
        if mm: f=a.reshape(len(a),-1); r['min'],r['max']=f.min(0).tolist(),f.max(0).tolist()
        g['accessors'].append(r); return len(g['accessors'])-1
    ms=[]
    for n,c,rr,mt in(('FW_WIPER_KRAH',[.05,.05,.055,1],.45,.6),('FW_WIPER_GOMA',[.012,.012,.012,1],.85,0)): g['materials'].append(dict(name=n,pbrMetallicRoughness=dict(baseColorFactor=c,metallicFactor=mt,roughnessFactor=rr))); ms.append(len(g['materials'])-1)
    pr=[]
    for L,m in((KRAH,ms[0]),(GOMA,ms[1])):
        P,Nn,I=kuti(L); pr.append(dict(attributes=dict(POSITION=acc(P,'VEC3',34962,True),NORMAL=acc(Nn,'VEC3',34962),TEXCOORD_0=acc(np.zeros((len(P),2),np.float32),'VEC2',34962)),indices=acc(I,'SCALAR',34963),material=m))
    kk=np.linspace(PARK,FUND,12)
    for s,an in((1,'L'),(-1,'R')):   # x+ = majtas (kapiteni)
        T,Q=[],[]
        for a in kk:
            o,M=poza(a)
            if s<0: o=o*[-1,1,1]; M=(np.diag([-1,1,1])@M)@np.diag([1,-1,1])   # pasqyrim që mbetet rrotullim i pastër
            assert np.linalg.det(M)>.999; q=quat(M); Q.append(-q if Q and Q[-1]@q<0 else q); T.append(o)
        ids=[]
        for x,pp in enumerate(pr):
            nm=f'FW_WIPER_{an}'+('_G' if x else ''); g['meshes'].append(dict(name=nm,primitives=[json.loads(json.dumps(pp))])); g['nodes'].append(dict(name=nm,mesh=len(g['meshes'])-1,extensions={'ASOBO_unique_id':dict(id=nm)})); ids.append(len(g['nodes'])-1)
        g['nodes'].append(dict(name=f'FW_WIPER_{an}_P',translation=T[0].tolist(),rotation=Q[0].tolist(),children=ids,extensions={'ASOBO_unique_id':dict(id=f'FW_WIPER_{an}_P')})); i=len(g['nodes'])-1; g['scenes'][g.get('scene',0)]['nodes'].append(i)
        t=acc(np.linspace(0,DUR,len(kk)).astype(np.float32),'SCALAR',mm=True)
        g['animations'].append(dict(name=f'B744_WIPER_{an}',samplers=[dict(input=t,output=acc(np.array(T,np.float32),'VEC3'),interpolation='LINEAR'),dict(input=t,output=acc(np.array(Q,np.float32),'VEC4'),interpolation='LINEAR')],channels=[dict(sampler=0,target=dict(node=i,path='translation')),dict(sampler=1,target=dict(node=i,path='rotation'))]))
    while len(B)%4: B.append(0)
    g['buffers'][0]['byteLength']=len(B); t=p.with_suffix('.gltf.tmp'); t.write_text(json.dumps(g)); b2=p.with_suffix('.bin.tmp'); b2.write_bytes(B); b2.replace(bp); t.replace(p); return 1
if __name__=='__main__':
    print('pika të matura',len(_S))
    for e in sys.argv[1:] or('B744_Interior','B744_Exterior'): print(e,'u shtua' if shto(e) else 'ekziston')
