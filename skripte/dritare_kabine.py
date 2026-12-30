"""Te modeli i XP-së muri i kabinës (kati kryesor) ka 57 dritare për anë, 0,2 m më lart dhe me hap tjetër se 80 dritaret e trupit:
nga jashtë shihej vetëm muri. Brezi i dritareve hiqet dhe ndërtohet prapë me nga një hapje pas çdo xhami; dyshemeja, tavani dhe sediljet s'preken."""
import numpy as np
def xham(g,s):
    g=g[(g[:,0]*s>2.2)&(g[:,1]>-.05)&(g[:,1]<.55)]; g=g[np.argsort(g[:,2])]; z=g[:,2]; k=np.r_[0,np.where(np.diff(z)>.18)[0]+1,len(z)]
    c=np.array([(z[a],z[b-1]) for a,b in zip(k[:-1],k[1:])]); w=c[:,1]-c[:,0]; return c[(w>.15)&(w<.45)],g[:,1].min(),g[:,1].max()
def muri(o,s):
    t=o.pos[o.idx.reshape(-1,3)]; k=((t[:,:,0]*s).min(1)>1.8)&(t[:,:,1].max(1)<1.6)&(t[:,:,1].max(1)>-.1); return t[k][:,:,1:]
RR=np.array([-.09,.19,.61,.75,1.083])    # rreshtat e kulmeve të murit origjinal (XP)
DX=np.array([.02,0,-.115,-.15,-.225])   # x i tyre ndaj rreshtit .19
def baza(o,s):
    P=o.pos; r=(P[:,0]*s>2.)&(abs(P[:,1]-.19)<.05); b=np.floor(P[r,2]/.5).astype(int); x=P[r,0]*s; k=np.array(sorted(set(b))); m=np.array([x[b==q].max() for q in k])
    m=np.array([np.median(m[max(0,i-2):i+3]) for i in range(len(m))]); return lambda z: np.interp(z,(k+.5)*.5,m)
def rreshto(o,g,buze=.015):
    """Ndryshon o (Obj i Cabin_Main) në vend; g: kulmet e xhamave (XP). Indekset e hequra bëhen trekëndësha bosh që blloqet TRIS të mbeten të sakta."""
    n0=len(o.pos); T3=o.idx.reshape(-1,3); hequr=0; PV=[];PN=[];PU=[];PI=[]
    for s in(1,-1):
        w,ya,yb=xham(g,s); X=baza(o,s); P=o.pos[:n0]; x=P[:,0]*s; hyn=(P[:,1]>.1)&(P[:,1]<.8); t=T3
        k=(x[t]>X(P[t,2])-.25).all(1)&hyn[t].any(1)&(P[t,1]>-.2).all(1)&(P[t,1]<1.2).all(1); hequr+=k.sum()
        # ngjyra: një shtyllë muri pa detaje, rresht për rresht
        shty=(x>2.55)&(abs(P[:,2]-15.32)<.05); uv=[]
        for y in RR: c=np.where(shty&(abs(P[:,1]-y)<.03))[0]; uv.append(o.uv[c[np.argmax(x[c])]] if len(c) else None)
        uv=np.array([u if u is not None else next(q for q in uv if q is not None) for u in uv])
        a=T3[k][0]; e=np.cross(P[a[1]]-P[a[0]],P[a[2]]-P[a[0]]); drejt=np.sign((e@o.nrm[a[0]])) or 1
        T3[k]=0
        lo,hi=ya-buze,yb+buze; ys=np.array(sorted([RR[0],RR[1],lo,hi,RR[2],RR[3],RR[4]])); W=[(a-buze,b+buze) for a,b in w]
        zs=[W[0][0]-.4]+[q for p in W for q in p]+[W[-1][1]+.4]; zs=np.array(zs); hap=set(range(1,len(zs)-1,2))
        V=[];U=[]
        for z in zs:
            for y in ys: V.append((s*(X(z)+np.interp(y,RR,DX)+.012),y,z)); U.append([np.interp(y,RR,uv[:,0]),np.interp(y,RR,uv[:,1])])
        nb=n0+sum(map(len,PV)); m=len(ys); I=[]
        for i in range(len(zs)-1):
            for j in range(m-1):
                if i in hap and ys[j]>=lo-1e-6 and ys[j+1]<=hi+1e-6: continue
                q=[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j]; V_=np.array([V[c] for c in q[:3]]); d=np.sign(np.cross(V_[1]-V_[0],V_[2]-V_[0])[0]*-s)
                if d!=drejt: q=q[::-1]
                I+=[q[0],q[1],q[2],q[0],q[2],q[3]]
        PV.append(np.array(V)); PU.append(np.array(U)); PN.append(np.tile([-s,0.,0.],(len(V),1))); PI.append(np.array(I)+nb)
    o.pos=np.vstack([o.pos]+PV); o.nrm=np.vstack([o.nrm]+PN); o.uv=np.vstack([o.uv]+PU); return hequr,np.concatenate(PI)
def apliko(o,g):
    hequr,I=rreshto(o,g)
    for n in o.nodes:
        for k,L in n.geo.items():
            for i,(ids,R,T) in enumerate(L): t=ids.reshape(-1,3); L[i]=(t[t.any(1)].reshape(-1),R,T)
    L=next(L for k,L in o.nodes[0].geo.items() if k[0]=='dukshem'); L.append((I,L[0][1],L[0][2])); o.idx=np.concatenate([o.idx,I])
    print('kabina: hequr',hequr,'trekendesha, shtuar',len(I)//3); return o
