"""Pret dyert e 747-400 (pasagjerë) në trup: krahu i derës me trashësi, korniza, paradhoma dhe animacioni B744_DOOR_n (n = INTERACTIVE POINT, 0-1).
Punon mbi Gltf para finish(). Koordinata glTF: x majtas, y lart, z para. Konturet u matën nga pamje pa perspektivë të modelit (hartat normale të dyerve)."""
import numpy as np
import mekanizma as MK_
# n: (emri, ana, z para, z pas, y poshtë, y lart, pjerrësia dy/dz, lloji)
def pax(z,y=(-.495,1.41),sl=0): return z,z-1.05,y[0],y[1],sl
Z={1:22.535,2:13.055,3:1.468,4:-8.415,5:-22.91}
DYER={0:('L1',1,*pax(Z[1]),'P'),1:('L2',1,*pax(Z[2]),'P'),2:('R1',-1,*pax(Z[1]),'P'),3:('CF',-1,20.43,17.57,-2.64,-.74,0,'C'),4:('CA',-1,-11.85,-14.70,-2.60,-.72,-.045,'C'),
      7:('L3',1,*pax(Z[3]),'P'),8:('L4',1,*pax(Z[4]),'P'),9:('L5',1,*pax(Z[5],(-.51,1.40),-.03),'P'),10:('R2',-1,*pax(Z[2]),'P'),11:('R3',-1,*pax(Z[3]),'P'),12:('R4',-1,*pax(Z[4]),'P'),13:('R5',-1,*pax(Z[5],(-.51,1.40),-.03),'P'),14:('CB',-1,-16.33,-17.40,-2.22,-.80,-.10,'B')}
TH={'P':.12,'C':.14,'B':.10}; DEP={'P':1.5,'C':3.2,'B':1.6}
def kontur(z1,z0,y0,y1,sl,r):
    c=[]; zc=(z0+z1)/2
    for cz,cy,a0 in((z1-r,y1-r,0),(z0+r,y1-r,90),(z0+r,y0+r,180),(z1-r,y0+r,270)):
        for k in range(5): a=np.radians(a0+k*22.5); z,y=cz+r*np.cos(a),cy+r*np.sin(a); c.append((z,y+sl*(z-zc)))
    return np.array(c)   # kundër orës në (z,y)
def pris(V,K):
    """V: kulme (n,8+) shumëkëndësh; kthen (brenda, [jashtë...]). Rrafshi i prerjes: kolonat 2 (z) dhe 1 (y)."""
    out=[]; cur=V
    for i in range(len(K)):
        a,b=K[i],K[(i+1)%len(K)]; d=(b[0]-a[0])*(cur[:,1]-a[1])-(b[1]-a[1])*(cur[:,2]-a[0]); I=[];O=[]
        for j in range(len(cur)):
            k=(j+1)%len(cur); p,q=cur[j],cur[k]; dp,dq=d[j],d[k]
            (I if dp>=0 else O).append(p)
            if (dp>=0)!=(dq>=0): m=p+(q-p)*(dp/(dp-dq)); I.append(m); O.append(m)
        if len(O)>2: out.append(np.array(O))
        if len(I)<3: return None,out
        cur=np.array(I)
    return cur,out
def fan(P): return [np.array([P[0],P[i],P[i+1]]) for i in range(1,len(P)-1)]
class Dyert:
    def __init__(s,G): s.G=G; s.anim={g for c in G.chan.values() for g,*_ in c}
    def acc(s,i):
        a=s.G.d['accessors'][i]; v=s.G.d['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]; t=np.float32 if a['componentType']==5126 else np.uint32; o=v['byteOffset']; r=np.frombuffer(bytes(s.G.bin[o:o+4*n*a['count']]),t); return r.reshape(-1,n) if n>1 else r
    def mat(s,g):
        R=np.eye(3);T=np.zeros(3)
        while g is not None:
            if g in s.anim: return None
            n=s.G.d['nodes'][g]; x,y,z,w=n.get('rotation',(0,0,0,1)); Q=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); R=Q@R; T=Q@T+np.array(n.get('translation',(0,0,0)),float); g=s.G.par.get(g)
        return R,T
    def lexo(s,pre):
        r=[]
        for i,n in enumerate(s.G.d['nodes']):
            if 'mesh' in n and n['name'].startswith(pre):
                M=s.mat(i)
                if M is None: continue
                p=s.G.d['meshes'][n['mesh']]['primitives'][0]; A=p['attributes']; P=s.acc(A['POSITION'])@M[0].T+M[1]; N=s.acc(A['NORMAL'])@M[0].T; V=np.hstack([P,N,s.acc(A['TEXCOORD_0'])]); r.append(dict(i=i,n=n,M=M,mat=p['material'],T=V[s.acc(p['indices']).reshape(-1,3)],ndr=False))
        return r
    def mesh(s,nm,T,m,parent,M=None):
        V=np.asarray(T).reshape(-1,8).copy()
        if M is not None: V[:,:3]=(V[:,:3]-M[1])@M[0]; V[:,3:6]=V[:,3:6]@M[0]
        U,I=np.unique(np.round(V,5),axis=0,return_inverse=True); return s.G.addmesh(nm,U[:,:3],U[:,3:6],U[:,6:],I.reshape(-1),m)
    def lekura(s,F,ana,K,g=.6):
        z0,y0=K.min(0)-g; z1,y1=K.max(0)+g; r=[]
        for f in F:
            T=f['T']; c=T.mean(1); k=(T[:,:,2].max(1)>z0)&(T[:,:,2].min(1)<z1)&(T[:,:,1].max(1)>y0)&(T[:,:,1].min(1)<y1)&(c[:,0]*ana>1.)&(T[:,:,3].mean(1)*ana>.1); r.append(T[k])
        return np.vstack(r)
    @staticmethod
    def X(L,ana,z,y):
        a,b,c=L[:,0],L[:,1],L[:,2]; d=(b[:,2]-a[:,2])*(c[:,1]-a[:,1])-(c[:,2]-a[:,2])*(b[:,1]-a[:,1]); d=np.where(abs(d)<1e-12,1e-12,d)
        u=((z-a[:,2])*(c[:,1]-a[:,1])-(c[:,2]-a[:,2])*(y-a[:,1]))/d; v=((b[:,2]-a[:,2])*(y-a[:,1])-(z-a[:,2])*(b[:,1]-a[:,1]))/d; k=(u>-.002)&(v>-.002)&(u+v<1.002)
        if not k.any():   # vrima e dritares: mesatarja e lëkurës përreth
            q=L.mean(1); w=np.hypot(q[:,2]-z,q[:,1]-y); i=np.argsort(w)[:6]; assert w[i[0]]<.8,('pa lëkurë',z,y); return float(np.average(q[i,0],weights=1/(w[i]+.02)))
        x=a[:,0]+u*(b[:,0]-a[:,0])+v*(c[:,0]-a[:,0]); return ana*(x[k]*ana).max()
    def bej(s):
        G=s.G; F=s.lexo(('Exterior_Fuselage',)); XH=s.lexo(('Exterior_Glass','Exterior_detail_2','Exterior_Detail')); DR=s.lexo(('Exterior_door',)); CB=s.lexo(('Cabin_Main','Cabin_Seats'))
        plain=lambda n,c,r=.7: G.mat(n,dict(pbrMetallicRoughness=dict(baseColorFactor=[*c,1.],metallicFactor=0.,roughnessFactor=r)))
        MB=plain('Door_Inner',(.62,.61,.58)); MK=plain('Door_Frame',(.22,.23,.24)); MD=plain('Door_Entry',(.50,.47,.42)); MH=plain('Door_Hold',(.30,.31,.30)); rap=[]
        trup=[f for f in F if 'ticker' not in f['n']['name']]; L0={n:s.lekura(trup,d[1],kontur(*d[2:7],.17)) for n,d in DYER.items()}
        for n,(em,ana,z1,z0,y0,y1,sl,ll) in DYER.items():
            K=kontur(z1,z0,y0,y1,sl,.17 if ll=='P' else .12); L=L0[n]; X=lambda z,y: s.X(L,ana,z,y); mn=K.min(0); mx=K.max(0); th=TH[ll]; leaf=[]; prap=[]
            for f in F+XH:
                T=f['T']; c=T.mean(1); near=(T[:,:,2].max(1)>mn[0])&(T[:,:,2].min(1)<mx[0])&(T[:,:,1].max(1)>mn[1])&(T[:,:,1].min(1)<mx[1])&(c[:,0]*ana>1.)
                if not near.any(): continue
                keep=[T[~near]]; inn=[]
                for t in T[near]:
                    if f in XH and np.min(abs(t[:,0]-X(np.clip(t[:,2].mean(),mn[0],mx[0]),np.clip(t[:,1].mean(),mn[1],mx[1]))))>.3: keep.append(t[None]); continue
                    if t[:,3].mean()*ana<-.3 and f in trup: keep.append(t[None]); continue
                    a,o=pris(t,K)
                    if a is None: keep.append(t[None]); continue
                    for q in o: keep+= [x[None] for x in fan(q)]
                    inn+=fan(a)
                if not inn: continue
                f['T']=np.vstack(keep); f['ndr']=True; inn=np.array(inn); leaf.append((f['mat'],inn))
                if f in trup:
                    b=inn[:,::-1].copy(); b[:,:,0]-=ana*th; b[:,:,3:6]*=-1; b[:,:,6:]=0; prap.append(b)
            for f in DR:   # doreza lëviz me derën; pragu i poshtëm rri
                T=f['T']; c=T.mean(1); k=(c[:,2]>z0-.02)&(c[:,2]<z1+.17)&(c[:,1]>y0+.3)&(c[:,1]<y1-.15)&(c[:,0]*ana>1.)
                if ll=='P' and k.any(): leaf.append((f['mat'],T[k])); f['T']=T[~k]; f['ndr']=True
            C=np.vstack([np.linspace(K[i],K[(i+1)%len(K)],7)[:-1] for i in range(len(K))]); XC=np.array([X(z,y) for z,y in C]); m=len(C); cz,cy=(z0+z1)/2,(y0+y1)/2
            def brez(d0,d1,jasht):   # brezi rreth konturit mes dy thellësive
                r=[]
                for i in range(m):
                    j=(i+1)%m; e=C[j]-C[i]; nr=np.array([0,-e[0],e[1]]); nr=nr/np.linalg.norm(nr); nr=nr if jasht else -nr
                    p=[np.array([XC[a]-ana*d,C[a][1],C[a][0],*nr,0,0]) for a,d in((i,d0),(j,d0),(j,d1),(i,d1))]; g=np.cross(p[1][:3]-p[0][:3],p[2][:3]-p[0][:3]); p=p if g@nr>0 else p[::-1]; r+=fan(p)
                return np.array(r)
            D=DEP[ll]; xb=XC.min() if ana>0 else XC.max(); xb-=ana*D
            fund=[np.array([[xb,q[1],q[0],ana,0,0,0,0] for q in(t if ana<0 else t[::-1])]) for t in fan(C)]
            t0=fund[0]; g=np.cross(t0[1,:3]-t0[0,:3],t0[2,:3]-t0[0,:3])[0]; fund=[t[::-1] for t in fund] if g*ana<0 else fund
            # fundi i paradhomës është i rrafshët: pikat e thella çohen te xb
            B=brez(.30,1.,False) if D>.3 else np.zeros((0,3,8)); dq=B.copy()
            for t in dq:
                for v in t:
                    i=np.argmin(abs(C[:,0]-v[2])+abs(C[:,1]-v[1])); 
                    if abs(v[0]-(XC[i]-ana*1.))<1e-6: v[0]=xb
            root=G.node(f'Door_{em}_hap'); mk=lambda nm,T,mt: G.node(nm,root,mesh=s.mesh(nm,T,mt,root)) if len(T) else None
            mk(f'Door_{em}_korniza',brez(.0,min(.30,D),False),MK); mk(f'Door_{em}_paradhoma',(dq if ll=='P' else np.vstack([dq,np.array(fund)])),MD if ll=='P' else MH)
            # krahu
            MA=G.mat('Door_Arm',dict(pbrMetallicRoughness=dict(baseColorFactor=[.55,.56,.57,1.],metallicFactor=.85,roughnessFactor=.38))); MW=plain('Door_Bustle',(.78,.77,.73),.75); LF=s.lekura(trup,ana,K,1.6); sk=lambda z,y:ana*s.X(LF,ana,z,y)
            qrot=lambda ax,a:[ax[0]*np.sin(a/2),ax[1]*np.sin(a/2),ax[2]*np.sin(a/2),np.cos(a/2)]; kan=[]   # (nyja, kuaternionet, zhvendosjet ose None)
            if ll=='P':
                ys=np.linspace(y0+.12,y1-.12,5); mz=MK_.zgjidh(sk,z1,z0,ys,th); T,A0=mz['T'],mz['A0']; bot=lambda q,y:np.array([ana*q[0],y,z1+q[1]]); pv=bot(A0,cy)
                tr=[bot(T+mz['L']*np.array([np.sin(mz['f0']+f),-np.cos(mz['f0']+f)]),cy) for f in mz['phi']]; th_=[qrot((0,1,0),-ana*q) for q in mz['theta']]; t=np.linspace(0,1,len(tr))
                ka=G.node(f'Door_{em}_krah',root,translation=bot(T,0.).tolist(),rotation=[0.,0.,0.,1.]); H=(y0+.72,y0+1.64); nm=f'Door_{em}_krah_M'; W=[]
                for h in H: W+=MK_.krahu(mz,h)
                W+=MK_.cilindër((0,H[0]-.12,0),(0,H[1]+.12,0),.035); G.node(nm,ka,mesh=s.mesh(nm,MK_.ne_bote(W,ana),MA,ka)); kan.append((ka,[qrot((0,1,0),-ana*q) for q in mz['phi']],None))
                # faqja e brendshme: thesi i rrëshqitëses, shtylla dhe mbajtëset e krahëve, doreza
                zA=z1+A0[1]; fq=lambda z,y:sk(z,y)-th; p2=min(fq(z,y) for z in(z0+.12,z1-.12) for y in(y0+.1,y0+.56)); W=MK_.kuti((p2-.07,y0+.33,z0+.10),(p2-.07,y0+.33,z1-.10),.50,.18); det=[(MW,W)]
                W=MK_.kuti((A0[0]+mz['p1']*0,H[0]-.10,zA),(A0[0],H[1]+.10,zA),.06,.05)
                for h in H: W+=MK_.kuti((A0[0],h,zA),(fq(zA,h)+.01,h,zA),.12,.10)
                hy=y0+.86; W+=MK_.kuti((fq(z0+.18,hy)-.05,hy,z0+.16),(fq(z0+.18,hy)-.05,hy,z0+.42),.035,.03)+MK_.kuti((fq(z0+.17,hy)-.05,hy,z0+.17),(fq(z0+.17,hy)+.01,hy,z0+.17),.05,.05); det.append((MA,W))
                rap.append(f"{em} kënd {mz['kend']:.0f} larg {mz['larg']:.2f} depërt {mz['dep']:.3f} krahu {mz['L']:.2f}")
            else:
                pv=np.array([X(cz,mx[1]-.13)+(ana*.02 if ll=='C' else -ana*.12),y1,cz]); t=np.linspace(0,1,21); A=[np.radians(ana*118*u if ll=='C' else -ana*75*u) for u in t]
                th_=[qrot((0,0,1),a) for a in A]; tr=[pv+np.array([ana*.05*u if ll=='C' else 0,0,0]) for u in t]; det=[]
                if ll=='C':   # dy pistonë me trup te korniza dhe bosht te dera
                    for j,z in enumerate((z1-.13,z0+.13)):
                        yp,yq=y1-1.25,y1-.38; P=np.array([ana*(sk(z,yp)-.20),yp]); Q0=np.array([ana*(sk(z,yq)-th-.03),yq])-pv[:2]; Q=np.array([tr[i][:2]+np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@Q0 for i,a in enumerate(A)]); d=Q-P; g=np.linalg.norm(d,axis=1); an_=np.arctan2(d[:,1],d[:,0]); lp=g.min()-.03; assert g.max()<2*lp-.05,('pistoni',em,g.min(),g.max())
                        for k,(nm,pos,rad,mt) in enumerate(((f'Door_{em}_cil{j}',P,.045,MK),(f'Door_{em}_bosht{j}',Q,.026,MA))):
                            W=MK_.ne_bote(MK_.cilindër((0,0,0),(lp if k==0 else -lp,0,0),rad),1); pz=[np.array([*(pos if k==0 else pos[i]),z]) for i in range(len(t))]; nd=G.node(nm,root,translation=pz[0].tolist(),rotation=qrot((0,0,1),an_[0])); G.node(nm+'_M',nd,mesh=s.mesh(nm+'_M',W,mt,nd)); kan.append((nd,[qrot((0,0,1),a) for a in an_],None if k==0 else pz))
                    rap.append(f'{em} pistoni {g.min():.2f}-{g.max():.2f}')
            dr=G.node(f'Door_{em}',translation=pv.tolist(),rotation=[0.,0.,0.,1.]); M=(np.eye(3),pv); kan.insert(0,(dr,th_,tr))
            for q,(mt,T_) in enumerate(leaf): nm=f'Door_{em}_L{q}'; G.node(nm,dr,mesh=s.mesh(nm,T_,mt,dr,M))
            for q,(mt,W) in enumerate(det): nm=f'Door_{em}_det{q}'; G.node(nm,dr,mesh=s.mesh(nm,MK_.ne_bote(W,ana),mt,dr,M))
            nm=f'Door_{em}_brenda'; G.node(nm,dr,mesh=s.mesh(nm,np.vstack(prap+[brez(0,th,True)]),MB,dr,M))
            ti=G.acc((t*100/24).astype(np.float32),'SCALAR',mm=True); an=dict(name=f'B744_DOOR_{n}',samplers=[],channels=[])
            for nd,qs,ts in kan:
                for v,ty,path in((qs,'VEC4','rotation'),(ts,'VEC3','translation')):
                    if v is None: continue
                    an['samplers'].append(dict(input=ti,output=G.acc(np.array(v,np.float32),ty),interpolation='LINEAR')); an['channels'].append(dict(sampler=len(an['samplers'])-1,target=dict(node=nd,path=path)))
            G.d['animations'].append(an); G.ranges[f'B744_DOOR_{n}']=(0.,1.)
            # kabina brenda paradhomës hiqet
            hq=0
            for f in CB:
                T=f['T']; c=T.mean(1); near=(T[:,:,2].max(1)>mn[0])&(T[:,:,2].min(1)<mx[0])&(T[:,:,1].max(1)>mn[1])&(T[:,:,1].min(1)<mx[1])&(T[:,:,0]*ana>abs(xb)-.02).any(1)&(c[:,0]*ana>abs(xb)-.3)
                if not near.any(): continue
                keep=[T[~near]]
                for q in T[near]:
                    a,o=pris(q,K)
                    if a is None: keep.append(q[None]); continue
                    hq+=1; [keep.append(x[None]) for w in o for x in fan(w)]
                f['T']=np.vstack(keep); f['ndr']=True
            rap.append(f'{em}: krahu {sum(len(T) for _,T in leaf)} tri, kabina {hq}')
        # muri i kabinës nuk del jashtë trupit te bishti
        n_=0
        for f in CB:
            if not f['n']['name'].startswith('Cabin_Main'): continue
            for ana in(1,-1):
                for z0,z1 in((-25.5,-19.5),(18.,29.)):
                    V=f['T'].reshape(-1,8); k=np.where((V[:,0]*ana>1.2)&(V[:,2]>z0)&(V[:,2]<z1)&(V[:,1]>-.3)&(V[:,1]<1.6))[0]
                    if not len(k): continue
                    L=s.lekura(trup,ana,np.array([[z0,-.4],[z1,1.7]]))
                    U,inv=np.unique(np.round(V[k,1:3],3),axis=0,return_inverse=True); xs=[]
                    for y,z in U:
                        try: xs.append(abs(s.X(L,ana,z,y)))
                        except AssertionError: xs.append(9.)
                    lim=np.array(xs)[inv.reshape(-1)]-.05; q=abs(V[k,0])>lim; V[k[q],0]=ana*lim[q]; n_+=int(q.sum()); f['ndr']|=bool(q.any()); f['T']=V.reshape(-1,3,8)
        for f in F+XH+DR+CB:
            if f['ndr'] and not len(f['T']): print('bosh:',f['n']['name']); del f['n']['mesh']
            elif f['ndr']: f['n']['mesh']=s.mesh(f['n']['name'],f['T'],f['mat'],None,f['M'])
        print('dyert:',' | '.join(rap),'| kulme kabine të futura',n_)
