"""Mekanizmi i dyerve: krahë me formë U për dyert e pasagjerëve (tub në kornizë, dera rrotullohet jashtë dhe para) dhe pistonë për dyert e mallit.
Llogaritjet bëhen në rrafshin (p,z), p = jashtë trupit (ana*x). Këndi pozitiv: skaji i pasmë i derës del jashtë."""
import numpy as np
def rr(t): c,s=np.cos(t),np.sin(t); return np.array([[c,-s],[s,c]])   # (0,-1) -> (sin t,-cos t)
def kuti(a,b,h,w):
    """shufër me prerje w (rrafshi pz) x h (y) nga a në b: a,b = (p,y,z); kthen trekëndësha (p,y,z,n)"""
    a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); up=np.array([0,1.,0]) if abs(d[1])<.9 else np.array([0,0,1.]); s=np.cross(up,d); s/=np.linalg.norm(s); u=np.cross(d,s); r=[]
    q=[[c+s*i*w/2+u*j*h/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for c in(a,b)]
    F=[(q[0][i],q[0][(i+1)%4],q[1][(i+1)%4],q[1][i]) for i in range(4)]+[tuple(q[0]),tuple(q[1])]; m=(a+b)/2
    for f in F:
        n=np.cross(f[1]-f[0],f[2]-f[0]); n/=np.linalg.norm(n); f=f if n@(sum(f)/4-m)>0 else f[::-1]; n=n if n@(sum(f)/4-m)>0 else -n
        for t in((0,1,2),(0,2,3)): r.append([[*f[i],*n] for i in t])
    return r
def cilindër(a,b,rad,k=10):
    a,b=np.array(a,float),np.array(b,float); d=b-a; d/=np.linalg.norm(d); o=np.array([1.,0,0]) if abs(d[0])<.9 else np.array([0,0,1.]); s=np.cross(o,d); s/=np.linalg.norm(s); u=np.cross(d,s); r=[]
    N=[s*np.cos(t)+u*np.sin(t) for t in np.linspace(0,2*np.pi,k+1)]
    for i in range(k):
        A,B,C,D=[(c+n*rad,n) for c,n in((a,N[i]),(a,N[i+1]),(b,N[i+1]),(b,N[i]))]
        for t in((A,B,C),(A,C,D)): r.append([[*p,*n] for p,n in t])
        for c,n,f in((a,-d,1),(b,d,0)): t=[c,c+N[i]*rad,c+N[i+1]*rad]; t=t[::-1] if f else t; r.append([[*p,*n] for p in t])
    return r
def ne_bote(T,ana):   # (p,y,z) -> (x,y,z) me uv; pasqyrimi kthen radhën
    T=np.array(T,float); T[:,:,0]*=ana; T[:,:,3]*=ana; T=T[:,::-1] if ana<0 else T; return np.dstack([T,np.zeros((*T.shape[:2],2))])
def zgjidh(sk,z1,z0,ys,th,n=28):
    """sk(z,y) = p e lëkurës. Kthen T, A0, këndet (phi, theta) në kohë dhe depërtimin më të madh në kornizë."""
    w=z1-z0; zz=np.linspace(z0,z1,9); D=[]
    for y in ys: D.append(np.array([[sk(z,y),z-z1] for z in zz])); 
    FW=np.linspace(.0,w+.12,9); S=[np.array([sk(z1+f,y) for f in FW]) for y in ys]; p1=min(d[-1,0] for d in D); 
    def pozicion(delta):   # dera e hapur: skaji i varjes te z1+.04; hapësira 5 cm nga lëkura
        th1=np.pi-delta; R=rr(th1); o=-9
        for d,s in zip(D,S):
            q=(d-np.array([p1,0]))@R.T; q[:,1]+=.04; o=max(o,(np.interp(q[:,1],FW,s)+.05-q[:,0]).max())
        return th1,R,np.array([o,.04])
    # këndi që e mban derën më afër trupit
    b=min(np.radians(np.arange(0,16,1.)),key=lambda dl:max(((d-np.array([p1,0]))@pozicion(dl)[1].T+pozicion(dl)[2])[:,0].max() for d in D)); th1,R1,o1=pozicion(b)
    f=lambda d,T:(lambda A0:(np.linalg.norm(A0-T)-np.linalg.norm(R1@(A0-np.array([p1,0]))+o1-T)))(np.array([p1-th-.05,-d]))
    G=np.linspace(.35,w-.22,120)
    for e in np.arange(.05,.40,.01):   # tubi sa më afër hapjes
        T=np.array([p1-.17,e]); v=[f(d,T) for d in G]; k=next((i for i in range(119) if v[i]*v[i+1]<=0),None)
        if k is not None: break
    assert k is not None,('krahu',v[0],v[-1]); A0=np.array([p1-th-.05,-G[k]]); A1=R1@(A0-np.array([p1,0]))+o1
    ang=lambda v:np.arctan2(v[0],-v[1]); f0,f1=ang(A0-T),ang(A1-T); f1+=2*np.pi*(f1<f0); L=np.linalg.norm(A0-T); ph=np.linspace(0,f1-f0,n); tg=np.linspace(0,th1,121)
    P=[np.vstack([d*[1,.985]+[0,-.004],d*[1,.985]-[th,0]+[0,-.004]]) for d in D]
    def dep(i,t):   # sa futet dera në kornizë (0-30 cm thellë) para ose pas hapjes
        A=T+L*np.array([np.sin(f0+ph[i]),-np.cos(f0+ph[i])]); R=rr(t); m=0
        for d,s,y in zip(P,S,ys):
            q=(d-A0)@R.T+A; fz=np.interp(q[:,1],FW,s); a=(q[:,1]>0)&(q[:,0]<fz)&(q[:,0]>fz-.3); 
            if a.any(): m=max(m,np.minimum(q[a,1],fz[a]-q[a,0]).max())
            sb=d[0,0]; a=(q[:,1]<-w)&(q[:,0]<sb)&(q[:,0]>sb-.3)
            if a.any(): m=max(m,np.minimum(-w-q[a,1],sb-q[a,0]).max())
        return m
    J=np.full((n,121),1e9); B=np.zeros((n,121),int); J[0,0]=0; X=np.zeros((n,121))
    for i in range(1,n):
        c=np.array([dep(i,t) for t in tg]); X[i]=c
        for j in range(121):
            lo=max(0,j-14); st=J[i-1,lo:j+1]+((j-np.arange(lo,j+1)-120/(n-1))/10)**2*.15; k=st.argmin(); J[i,j]=st[k]+(c[j]/.01)**2*.4; B[i,j]=lo+k
    j=120; pt=[120]
    for i in range(n-1,0,-1): j=B[i,j]; pt.append(j)
    pt=pt[::-1]; return dict(T=T,e=e,A0=A0,A1=A1,p1=p1,phi=ph,theta=tg[pt],f0=f0,L=L,dep=max(X[i,pt[i]] for i in range(n)),kend=np.degrees(th1),larg=(max((R1@(q-np.array([p1,0]))+o1)[0]-sk(z1+np.clip((R1@(q-np.array([p1,0]))+o1)[1],0,w),y) for d,y in zip(D,ys) for q in d)))
def krahu(m,h):
    """gypi U i krahut në pozicionin e mbyllur (p,y,z) relativ me T; format e llogaritura në pozicionin e hapur"""
    T,A1=m['T'],m['A1']; pr=m['p1']; C=[T,np.array([T[0],-.09]),np.array([pr+.03,-.11]),np.array([pr+.09,-.02]),A1]; C[3][0]=max(C[3][0],(C[2][0]+A1[0])/2); R=rr(-m['phi'][-1]); C=[R@(c-T) for c in C]; r=[]
    for a,b in zip(C,C[1:]): r+=kuti((a[0],h,a[1]),(b[0],h,b[1]),.085,.05)
    for c in C[1:-1]: r+=cilindër((c[0],h-.0425,c[1]),(c[0],h+.0425,c[1]),.03)
    return r
