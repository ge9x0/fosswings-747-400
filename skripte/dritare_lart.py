"""Dritaret e katit të sipërm nga jashtë: burimi nuk ka korniza të brendshme dhe dukej mbrapa e mureve. Për çdo xham: faqe anësore, kornizë, xham i brendshëm dhe perde."""
import numpy as np
from gltf import *
def ishuj(P,I):
    k=np.round(P,3); u,iv=np.unique(k,axis=0,return_inverse=True); iv=iv.ravel(); F=iv[I].reshape(-1,3); p=list(range(len(u)))
    def f(a):
        while p[a]!=a: p[a]=p[p[a]]; a=p[a]
        return a
    for a,b,c in F: p[f(a)]=f(b); p[f(b)]=f(c)
    r=np.array([f(a) for a in F[:,0]]); return u,[F[r==x] for x in np.unique(r)]
def prej(Q,v,siper):   # pritje e shumëkëndëshit konveks në lartësinë v
    R=[]
    for i in range(len(Q)):
        a,b=Q[i-1],Q[i]; ia,ib=(a[1]>=v)==siper,(b[1]>=v)==siper
        if ia!=ib: t=(v-a[1])/(b[1]-a[1]); R.append(a+t*(b-a))
        if ib: R.append(b)
    return np.array(R)
PERDE=[0,.3,0,0,1,.55,0,.3,0,.75,0,0,.4,0,1,0,.3,0]   # sa është ulur perdja
def bej(G,P,I):
    """P,I: trekëndëshat e xhamave në koordinatat e modelit"""
    u,L=ishuj(P,I); B={k:([],[],[]) for k in('KORNIZA','XHAMI','PERDJA')}; n=0
    def pf(k,q,nn):
        p,m,ix=B[k]; b=len(p); q=np.asarray(q); c=np.cross(q[1]-q[0],q[2]-q[0]); q=q if c@nn>0 else q[::-1]; p+=list(q); m+=[nn]*len(q)
        for i in range(1,len(q)-1): ix.extend((b,b+i,b+i+1))
    for F in sorted(L,key=lambda F:(u[F].mean((0,1))[0]<0,-u[F].mean((0,1))[2])):
        V=u[np.unique(F)]
        if V[:,1].min()<2.2 or np.ptp(V[:,2])>.4 or np.ptp(V[:,1])>.6: continue
        c=(V.min(0)+V.max(0))/2; e=u[F]; N=np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0]).sum(0); N/=np.linalg.norm(N); N*=np.sign(N[0]*c[0])
        Z=np.array([0,0,1.])-N*N[2]; Z/=np.linalg.norm(Z); Y=np.cross(N,Z); Y*=np.sign(Y[1]); q=np.stack([(V-c)@Z,(V-c)@Y],1); q=q[np.argsort(np.arctan2(q[:,1],q[:,0]))]   # xhamat janë konveksë
        W=lambda q,d:c+q[:,:1]*Z+q[:,1:]*Y-N*d; m=len(q); hw=np.abs(q).max(0)
        def brenda(k): return q*(1-k/hw)
        r=[(brenda(-.004),.004),(brenda(.012),.045),(brenda(.045),.052),(brenda(.050),.060)]
        for (a,da),(b,db) in zip(r,r[1:]):
            A,C=W(a,da),W(b,db)
            for i in range(m):
                j=(i+1)%m; f=[A[i],A[j],C[j],C[i]]; nn=np.cross(f[1]-f[0],f[2]-f[0]); l=np.linalg.norm(nn)
                if l<1e-9: continue
                nn/=l; nn=nn if nn@N>0 else -nn; pf('KORNIZA',f,nn)
        h=brenda(.050); lo,hi=h[:,1].min(),h[:,1].max(); v=hi-(hi-lo)*PERDE[n%len(PERDE)]
        for k,z,d in(('PERDJA',True,.058),('XHAMI',False,.060)):
            s=prej(h,v,z)
            if len(s)>2 and np.ptp(s[:,1])>1e-4: pf(k,W(s,d),N)
        n+=1
    M=dict(KORNIZA=((.62,.61,.58),.6,16),XHAMI=((.02,.022,.025),.12,55),PERDJA=((.70,.68,.62),.7,30))
    for k,(p,m,ix) in B.items():
        if not p: continue
        bc,ro,em=M[k]; mt=G.mat('Cabin_Upper_'+k,dict(pbrMetallicRoughness=dict(baseColorFactor=[*bc,1.],metallicFactor=0.,roughnessFactor=ro),emissiveFactor=[em*1.,em*.89,em*.7]))
        nm='UPPER_WIN_'+k; G.node(nm,None,mesh=G.addmesh(nm,np.array(p),np.array(m),np.zeros((len(p),2)),np.array(ix),mt)); G.litnodes.append((nm,'sim/cabin_light'))
    print('dritare lart',n,'trekëndësha',sum(len(b[2])//3 for b in B.values())); return n
