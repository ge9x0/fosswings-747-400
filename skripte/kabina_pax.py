"""Kabina e pasagjerëve e 747-400, e bërë krejt nga ne (gjeometri, tekstura 4096, dritë e pjekur me rreze). Koordinata glTF: x majtas, y lart, z para.
Ndenjëset e një lloji ndajnë të njëjtën rrjetë dhe të njëjtin atlas; muret, dollapët dhe tavani ndjekin trupin e modelit dhe dritaret e tij."""
import os,sys,json,subprocess; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
TMP=os.environ.get('B744_TMP','/tmp')+'/tmp'; FB='/usr/share/fonts/google-noto/NotoSans-Bold.ttf'
ATL=4096; f32=np.float32
# ---------------------------------------------------------------- gjeometria: pjesë me letra (charts)
class Pjese:
    def __init__(s): s.P=[];s.Q=[];s.C=[];s.G=[]   # pika, uv në metra brenda letrës, letra, trekëndëshat
    def letra(s,mat,w,h,**k): s.C.append(dict(mat=mat,w=float(w),h=float(h),**k)); return len(s.C)-1
def normale(P,I,kend=42):
    """normale të lëmuara me kënd thyerjeje; kthen normalen për çdo cep"""
    t=P[I]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(n,axis=1,keepdims=True); nu=n/np.maximum(a,1e-12); _,w=np.unique(np.round(P,5),axis=0,return_inverse=True); w=w.ravel()[I]; cep={}; N=np.repeat(nu[:,None],3,1); c=np.cos(np.radians(kend))
    for i in range(len(I)):
        for k in range(3): cep.setdefault(w[i,k],[]).append(i)
    for i in range(len(I)):
        for k in range(3): j=cep[w[i,k]]; q=nu[j]@nu[i]>c; m=n[j][q].sum(0); l=np.linalg.norm(m); N[i,k]=m/l if l>1e-12 else nu[i]
    return N
class Model:
    """trekëndësha si cepa: P(n,3,3) UV(n,3,2 metra) letra(n)"""
    def __init__(s): s.P=[];s.U=[];s.K=[];s.C=[];s.N=[]
    def letra(s,mat,w,h,**k): s.C.append(dict(mat=mat,w=float(w),h=float(h),**k)); return len(s.C)-1
    def shto(s,P,UV,I,k,kend=42):
        P=np.asarray(P,float); I=np.asarray(I).reshape(-1,3); t=P[I]; ok=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)>1e-10; I=I[ok]
        s.N.append(normale(P,I,kend)); s.P.append(P[I]); s.U.append(np.asarray(UV,float)[I]); s.K.append(np.full(len(I),k))
    def rrjet(s,G,mat,kthe=False,kend=42,letra=None,**k):
        """G: (m,n,3) rrjet pikash; u përgjatë n, v përgjatë m. Faqja e jashtme: du x dv (kthe e ndërron)."""
        G=np.asarray(G,float); m,n,_=G.shape; du=np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0); dv=np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1); u=np.r_[0,du.cumsum()]; v=np.r_[0,dv.cumsum()]
        c=s.letra(mat,u[-1],v[-1],**k) if letra is None else letra; I=[]
        for i in range(m-1):
            for j in range(n-1): a,b,d,e=i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j; I+=[(a,b,d),(a,d,e)] if not kthe else [(a,d,b),(a,e,d)]
        UU,VV=np.meshgrid(u,v); s.shto(G.reshape(-1,3),np.stack([UU.ravel(),VV.ravel()],1),I,c,kend); return c
    def kapak(s,R,mat,drejt,**k):
        """unazë pikash R -> disk me qendër; drejt: drejtimi i normales"""
        R=np.asarray(R,float); c=R.mean(0); d=np.asarray(drejt,float); d/=np.linalg.norm(d); a=np.cross([0,1,0] if abs(d[1])<.9 else [0,0,1],d); a/=np.linalg.norm(a); b=np.cross(d,a); q=np.stack([(R-c)@a,(R-c)@b],1); lo=q.min(0); q-=lo; P=np.vstack([R,c]); U=np.vstack([q,-lo]); n=len(R); L=s.letra(mat,*np.maximum(q.max(0),1e-3),**k)
        I=np.array([(i,(i+1)%n,n) for i in range(n)]); g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]).sum(0); s.shto(P,U,I if g@d>0 else I[:,::-1],L)
    def loft(s,R,mat,kap=(True,True),kmat=None,kend=48,**k):
        """R: (m,n,3) unaza të mbyllura përgjatë boshtit"""
        R=np.asarray(R,float); G=np.concatenate([R,R[:,:1]],1); c=R.reshape(-1,3).mean(0); a,b,d=G[0,0],G[0,1],G[1,0]
        # drejtimi: vëllimi i nënshkruar
        t=np.concatenate([np.stack([G[:-1,:-1],G[:-1,1:],G[1:,1:]],2).reshape(-1,3,3),np.stack([G[:-1,:-1],G[1:,1:],G[1:,:-1]],2).reshape(-1,3,3)])-c; vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()
        s.rrjet(G,mat,kthe=vol<0,kend=kend,**k); ax=R[-1].mean(0)-R[0].mean(0)
        if kap[0]: s.kapak(R[0],kmat or mat,-ax)
        if kap[1]: s.kapak(R[-1],kmat or mat,ax)
    def kuti(s,lo,hi,mat,r=.006,faqe=None,**k):
        """kuti me buzë të thyera; faqe={'+z':(mat,{..})} ndërron materialin e një faqeje"""
        lo,hi=np.asarray(lo,float),np.asarray(hi,float); r=min(r,(hi-lo).min()*.45); F=faqe or {}
        for ax in range(3):
            for sg in(1,-1):
                a,b=(ax+1)%3,(ax+2)%3; em=('+' if sg>0 else '-')+'xyz'[ax]
                if F.get(em,1) is None: continue
                mt,kk=F.get(em,(mat,k)); H=[]
                # korniza e drejtuar: u horizontale, v lart
                if ax==1: a,b=0,2
                elif ax==0: a,b=2,1
                else: a,b=0,1
                A=[lo[a],lo[a]+r,hi[a]-r,hi[a]]; Bv=[lo[b],lo[b]+r,hi[b]-r,hi[b]]; G=np.zeros((4,4,3))
                for i in range(4):
                    for j in range(4):
                        e=(i in(0,3))+(j in(0,3)); G[i,j,a]=A[j]; G[i,j,b]=Bv[i]; G[i,j,ax]=(hi[ax] if sg>0 else lo[ax])-sg*(r*.5 if e==1 else r*.9 if e==2 else 0)
                n=np.cross(G[1,2]-G[1,1],G[2,1]-G[1,1]); fl=n[ax]*sg<0
                if (ax==2 and sg<0) or (ax==0 and sg>0): G=G[:,::-1]; fl=not fl   # që shkrimi të lexohet drejt nga jashtë
                s.rrjet(G,mt,kthe=fl,kend=50,**kk)
    def bashkim(s): return dict(P=np.concatenate(s.P),N=np.concatenate(s.N),U=np.concatenate(s.U),K=np.concatenate(s.K),C=s.C)
def se(w,d,n=16,e=3.2):
    """unazë superelipse (n,2) me gjerësi w dhe thellësi d"""
    t=np.arange(n)*2*np.pi/n+np.pi/n; c,q=np.cos(t),np.sin(t); return np.stack([np.sign(c)*abs(c)**(2/e)*w/2,np.sign(q)*abs(q)**(2/e)*d/2],1)
# ---------------------------------------------------------------- paketimi i letrave
def paketo(C,A=ATL,pad=6):
    o=sorted(range(len(C)),key=lambda i:-C[i]['h']*C[i].get('sh',1)); lo,hi=100.,9000.
    def prov(p,vendos=False):
        x=y=0; hr=0
        for i in o:
            q=p*C[i].get('sh',1); w,h=int(np.ceil(C[i]['w']*q))+2*pad,int(np.ceil(C[i]['h']*q))+2*pad
            if w>A: return False
            if x+w>A: x=0; y+=hr; hr=0
            hr=max(hr,h)
            if y+h>A: return False
            if vendos: C[i].update(x=x+pad,y=y+pad,pw=w-2*pad,ph=h-2*pad,ppm=q)
            x+=w
        return True
    for _ in range(30):
        m=(lo+hi)/2
        if prov(m): lo=m
        else: hi=m
    prov(lo,True); return lo
def uvatlas(m,A=ATL):
    C=m['C']; K=m['K']; o=np.array([(c['x'],c['y'],c['ppm'],c['ph']) for c in C])[K]; U=m['U']; u=(o[:,None,0]+U[...,0]*o[:,None,2])/A; v=(o[:,None,1]+o[:,None,3]-U[...,1]*o[:,None,2])/A; return np.stack([u,v],2)   # v lart në letër = lart në figurë
def pjek(skena,m,uv,res=1024,rreze=96,dao=.45):
    """skena: lista (tri(n,3,3),rrezatimi). Kthen (AO, ndriçimi) res x res"""
    exe=TMP+'/pjek'
    src=os.path.dirname(os.path.abspath(__file__))+'/pjek.cpp'
    if not os.path.exists(exe): subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-o',exe,src],check=True)
    S=np.concatenate([np.hstack([t.reshape(-1,9),np.full((len(t),1),l) if np.isscalar(l) else np.asarray(l).reshape(-1,1)]) for t,l in skena]).astype(f32); T=np.hstack([m['P'].reshape(-1,9),m['N'].reshape(-1,9),uv.reshape(-1,6)]).astype(f32); k=f'{TMP}/pjek_{os.getpid()}'
    with open(k+'.in','wb') as o: o.write(np.array([len(S),len(T),res,res,rreze],np.int32).tobytes()+np.array([dao],f32).tobytes()+S.tobytes()+T.tobytes())
    subprocess.run([exe,k+'.in',k+'.out'],check=True); r=np.fromfile(k+'.out',f32).reshape(res,res,2); [os.remove(k+x) for x in('.in','.out')]
    v=r[...,0]>=0; w=v.astype(f32); a=np.where(v[...,None],r,0)
    for _ in range(6):   # zgjerimi përtej buzëve
        n=sum(np.roll(w,q,ax) for ax in(0,1) for q in(1,-1)); b=sum(np.roll(a,q,ax) for ax in(0,1) for q in(1,-1)); f=(w==0)&(n>0); a[f]=b[f]/n[f][:,None]; w[f]=1
    a[w==0]=.5; return a[...,0],a[...,1]
def zmadho(a,A=ATL): return np.maximum(0,np.asarray(Image.fromarray((np.clip(a,0,2)*32000).astype(np.uint16).astype(np.int32),'I').convert('F').resize((A,A),Image.BICUBIC),f32)/32000)
# ---------------------------------------------------------------- materialet: ngjyrë, ashpërsi, metal, lartësi (mm)
_Z={}
def zhurme(h,w,sh,fara=0):
    """zhurmë e butë me shkallë sh pikselë"""
    r=np.random.default_rng(fara+int(sh*7)); a=r.random((max(2,int(h/sh)+3),max(2,int(w/sh)+3)),f32); im=Image.fromarray(a).resize((int(a.shape[1]*sh),int(a.shape[0]*sh)),Image.BICUBIC); q=np.asarray(im,f32); return q[:h,:w]-.5
def imta(h,w,fara=0): return np.random.default_rng(fara).random((h,w),f32)-.5
def shkrim(h,w,tx,madh,xy=(.5,.5),ngj=255,sfond=0):
    im=Image.new('L',(w,h),sfond); d=ImageDraw.Draw(im); f=ImageFont.truetype(FB,max(6,int(madh))); d.multiline_text((w*xy[0],h*xy[1]),tx,fill=ngj,font=f,anchor='mm',align='center'); return np.asarray(im,f32)/255
def harta(h,w):
    """ekrani: harta e fluturimit, e vizatuar nga ne me brigje të rastit"""
    n=zhurme(h,w,w/3,5)*1.2+zhurme(h,w,w/9,6)*.55+zhurme(h,w,w/28,7)*.22+zhurme(h,w,w/90,8)*.08; tok=n>.10; im=np.zeros((h,w,3),f32); im[:]=(.03,.13,.27); im+=(np.clip(n+.25,0,1)*.25)[...,None]*np.array([.3,.6,.9],f32); im[tok]=np.array([.20,.30,.13],f32)+np.clip(n[tok]-.1,0,1)[:,None]*np.array([.8,.55,.35],f32); im=np.clip(im*(1+.5*zhurme(h,w,3,9)[...,None]*tok[...,None]),0,1)
    q=Image.fromarray((im*255).astype(np.uint8)); d=ImageDraw.Draw(q); t=np.linspace(0,1,80); X=w*(.12+.76*t); Y=h*(.66-.30*np.sin(t*2.6)); p=[(a,b) for a,b in zip(X,Y)]; d.line(p,fill=(120,130,140),width=max(2,w//220)); d.line(p[:52],fill=(255,205,60),width=max(3,w//130)); a,b=p[51]; r=w/34
    d.polygon([(a+r,b-r*.2),(a-r*.6,b-r*.8),(a-r*.25,b),(a-r*.6,b+r*.8)],fill=(255,255,255)); f=ImageFont.truetype(FB,int(h*.052)); g=ImageFont.truetype(FB,int(h*.036))
    for (x,y),s in((p[0],'TIA'),(p[-1],'JFK')): d.ellipse([x-w/110,y-w/110,x+w/110,y+w/110],fill=(255,255,255)); d.text((x,y+h*.055),s,fill=(255,255,255),font=f,anchor='mm')
    d.rectangle([0,0,w,h*.11],fill=(8,14,26)); d.text((w*.03,h*.055),'Flight information',fill=(230,235,240),font=f,anchor='lm'); d.rectangle([0,h*.86,w,h],fill=(8,14,26))
    for i,(k,v) in enumerate((('Altitude','35 000 ft'),('Ground speed','492 kt'),('Outside','-54 °C'),('Time to go','3 h 12 min'))): d.text((w*(.03+.245*i),h*.893),k,fill=(140,155,175),font=g,anchor='lm'); d.text((w*(.03+.245*i),h*.95),v,fill=(255,255,255),font=g,anchor='lm')
    return np.asarray(q,f32)/255
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): a=np.clip(a,0,1); return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def letra_mat(c,NG):
    """(albedo sRGB, rough, metal, lartësi mm, vetëndriçim ose None)"""
    h,w=c['ph'],c['pw']; p=c['ppm']; m,*arg=c['mat'].split(':'); y,x=np.mgrid[0:h,0:w].astype(f32); X=x/p; Y=(h-1-y)/p; Wm,Hm=c['w'],c['h']; fr=(abs(hash(c['mat']))%1000)*0+c.get('fara',3); A=np.zeros((h,w,3),f32); E=None; M=np.zeros((h,w),f32); H=np.zeros((h,w),f32); R=np.full((h,w),.6,f32)
    buz=np.minimum(np.minimum(X,Wm-X),np.minimum(Y,Hm-Y))
    def qepje(d,gj=.0012,th=.9):   # tegel me fije: d = largësia nga vija (m)
        nonlocal H,A; g=np.exp(-(d/.0035)**2); H-=g*th; return g
    if m in('pelhure','karpet'):
        k=NG[arg[0]] if arg else NG['pelhure']; s=2*np.pi/.0024; wv=np.sin(X*s)*np.sin(Y*s); wv2=np.sin((X+Y)*s*.5); t=.5+.5*wv; H+=.10*wv+.05*wv2+.10*imta(h,w,1); A[:]=np.array(k,f32); A*=(1+.16*wv+.10*wv2+.22*imta(h,w,2)+.10*zhurme(h,w,p*.03,3))[...,None]; R[:]=.92
        dz=((np.floor(X/.021)+np.floor(Y/.021))%2)*(np.hypot((X%.021)-.0105,(Y%.021)-.0105)<.0028); A+=dz[...,None]*np.array([.10,.11,.13],f32)
        for q in c.get('teg',()): g=qepje(abs((X if q[0]=='x' else Y)-q[1]*(Wm if q[0]=='x' else Hm))); A*=(1-.35*g)[...,None]
        H+=.5*zhurme(h,w,p*.06,4)
    elif m=='lekure':
        k=NG[arg[0]] if arg else NG['lekure']; q=zhurme(h,w,max(2,p*.0016),5)+.6*zhurme(h,w,max(2,p*.0009),6); H+=.10*q+.35*zhurme(h,w,p*.05,7); A[:]=np.array(k,f32); A*=(1+.10*q+.07*zhurme(h,w,p*.04,8))[...,None]; R[:]=.46+.10*q
        for q_ in c.get('teg',()):
            d=(X if q_[0]=='x' else Y)-q_[1]*(Wm if q_[0]=='x' else Hm); g=qepje(abs(d)); A*=(1-.25*g)[...,None]; o=(Y if q_[0]=='x' else X)
            for sg in(1,-1): f=(abs(d-sg*.0055)<.0006)&((o%.0042)<.003); A[f]=np.array(k,f32)*1.35; H[f]+=.25
    elif m in('plastike','laminat'):
        k=NG[arg[0]] if arg else NG['plastike']; q=zhurme(h,w,max(2,p*.0007),9); A[:]=np.array(k,f32); A*=(1+.035*q+.03*zhurme(h,w,p*.09,10))[...,None]; H+=.030*q; R[:]=.50+.06*q
        for q_ in c.get('ndarje',()): d=abs((X if q_[0]=='x' else Y)-q_[1]*(Wm if q_[0]=='x' else Hm)); g=np.exp(-(d/.0011)**4); H-=g*.9; A*=(1-.55*g)[...,None]
    elif m=='dru':
        v=zhurme(h,w,p*.12,11)*.05+X*.06; un=np.sin((Y+v+.012*zhurme(h,w,p*.05,12))*2*np.pi/.011+3*zhurme(h,w,p*.25,13)); A[:]=np.array(NG['dru'],f32); A*=(1+.14*un+.12*imta(h,w,14)*.5+.18*zhurme(h,w,p*.05,15))[...,None]; R[:]=.24; H+=.01*un
    elif m=='metal': A[:]=np.array(NG.get(arg[0],(.60,.61,.62)) if arg else (.60,.61,.62),f32); A*=(1+.05*imta(h,w,16)+.05*zhurme(h,w,p*.02,17))[...,None]; R[:]=.34+.05*imta(h,w,18); M[:]=1
    elif m=='zi': A[:]=.035; A+=.01*imta(h,w,19)[...,None]; R[:]=.42; H+=.03*zhurme(h,w,max(2,p*.0008),20)
    elif m=='rrip': s=np.sin(X*2*np.pi/.003)*np.sin(Y*2*np.pi/.0022); A[:]=np.array(NG['rrip'],f32); A*=(1+.2*s)[...,None]; H+=.15*s; R[:]=.75
    elif m=='kapese':
        A[:]=.72; R[:]=.22; M[:]=1; g=(buz<.004); H-=g*.4; e=shkrim(h,w,'LIFT',h*.22); A*=(1-.6*e)[...,None]
    elif m=='ekran':
        A[:]=.012; R[:]=.10; E=harta(h,w)
    elif m=='ekran_madh':
        A[:]=.012; R[:]=.10; E=harta(h,w); k=(buz<.02); E[k]=0
    elif m=='nxjerrje':   # tabaka
        k=NG['plastike']; q=zhurme(h,w,max(2,p*.0007),9); A[:]=np.array(k,f32)*1.03; H+=.03*q; R[:]=.45; g=np.exp(-((buz-.012)/.0016)**2); H-=.6*g; A*=(1-.2*g)[...,None]
        r=np.hypot(X-Wm*.78,Y-Hm*.62); g=np.exp(-((r-.036)/.0018)**2); H-=.8*g; A*=(1-.18*g)[...,None]; H-=(r<.036)*.8; e=shkrim(h,w,'FASTEN SEAT BELT WHILE SEATED\nLIFE VEST UNDER YOUR SEAT',h*.045,(.36,.84)); A*=(1-.75*e)[...,None]
    elif m=='xhep':   # xhepi i revistave me kartën e sigurisë
        A[:]=np.array(NG['xhep'],f32); s=np.sin(X*2*np.pi/.004)*np.sin(Y*2*np.pi/.004); H+=.12*s; A*=(1+.12*s)[...,None]; R[:]=.85; t=Y>Hm*.80; A[t&(X<Wm*.55)]=(.80,.82,.84); A[t&(X>Wm*.50)&(X<Wm*.93)]=(.72,.30,.10); e=shkrim(h,w,'SAFETY',h*.10,(.28,.10)); f=e[...,None]*(t&(X<Wm*.5))[...,None]; A=A*(1-f)+f*np.array([.65,.05,.05],f32); g=np.exp(-((Y-Hm*.79)/.004)**2); H+=g*1.2; R[t]=.35
    elif m=='altopar':
        A[:]=.05; q=((X%.004)-.002)**2+((Y%.004)-.002)**2<.0000016; A[q]=.01; R[:]=.6
    elif m=='leter': A[:]=np.array(NG['mbulese'],f32); q=zhurme(h,w,max(2,p*.0012),21); A*=(1+.05*q)[...,None]; H+=.08*q; R[:]=.95; g=np.exp(-((buz-.006)/.0008)**2); H-=.3*g
    elif m=='perde':
        v=X+.006*np.sin(Y*3)+.004*zhurme(h,w,p*.2,22); s=np.sin(v*2*np.pi/.062); A[:]=np.array(NG['perde'],f32); A*=(.86+.18*s+.10*imta(h,w,23))[...,None]; H+=16*s+.1*imta(h,w,24); R[:]=.95
    elif m=='exit':
        E=np.zeros((h,w,3),f32); E[:]=(.0,.30,.10) if arg and arg[0]=='g' else (.62,.03,.02); e=shkrim(h,w,'EXIT',h*.72); E=E*(1-e[...,None])+e[...,None]*np.array([1.,1.,1.],f32); A[:]=E*.5+.05; R[:]=.35; E*=.9
    elif m=='wc':    # dera e tualetit
        k=NG['laminat']; q=zhurme(h,w,max(2,p*.0009),9); A[:]=np.array(k,f32); A*=(1+.03*q+.03*zhurme(h,w,p*.1,10))[...,None]; R[:]=.38; H+=.03*q
        for d in(abs(X-Wm*.5),abs(X-.035),abs(X-Wm+.035),abs(Y-Hm+.05)): g=np.exp(-(d/.0022)**4); H-=2*g; A*=(1-.65*g)[...,None]
        for x0,x1,y0,y1,ng in((.10,.20,.95,1.06,(.70,.71,.72)),(.30*Wm,.70*Wm,.12,.42,(.60,.60,.58))):
            q=(X>x0)&(X<x1)&(Y>y0)&(Y<y1); A[q]=ng; H[q]+=1.2; R[q]=.3
        q=(X>.10)&(X<.20)&(Y>1.02)&(Y<1.05); A[q]=(.05,.45,.12); q=(Y>.12)&(Y<.42)&(X>.32*Wm)&(X<.68*Wm)&((Y%.02)<.009); A[q]*=.35; H[q]-=2
        e=shkrim(h,w,'LAVATORY',Wm*p*.075,(.5,1-1.52/Hm)); A=A*(1-.8*e[...,None]); e=shkrim(h,w,'VACANT',Wm*p*.028,(.15/Wm,1-1.035/Hm)); A=A*(1-e[...,None])+e[...,None]
    elif m=='kuzhine':   # ballina e kuzhinës: rafte lart, furrat, banaku, karrocat poshtë
        k=np.array(NG['kuzhine'],f32); A[:]=k; R[:]=.32; q=zhurme(h,w,max(2,p*.001),9); A*=(1+.03*q)[...,None]
        def dol(x0,x1,y0,y1,ng,met,dor=None,tx=None):
            nonlocal A,H,R,M; ix=(X>x0)&(X<x1)&(Y>y0)&(Y<y1); b=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y)); A[ix]=np.array(ng,f32)*(1+.04*imta(h,w,31)[ix][:,None]); M[ix]=met; R[ix]=.30+.05*imta(h,w,32)[ix]; H[ix]=np.clip(b[ix]/.004,0,1)*2.2; e=ix&(b<.0025); A[e]*=.25
            if dor:
                q=(X>dor[0]-.03)&(X<dor[0]+.03)&(Y>dor[1]-.011)&(Y<dor[1]+.011); A[q]=(.70,.05,.04) if dor[2] else (.75,.75,.76); H[q]=4; R[q]=.35; M[q]=0 if dor[2] else 1
            if tx: ex=int(x0*p),int(x1*p),int(h-y1*p),int(h-y0*p); hh,ww=ex[3]-ex[2],ex[1]-ex[0]; s_=slice(max(ex[2],0),max(ex[2],0)+hh),slice(ex[0],ex[0]+ww); g=shkrim(hh,ww,tx,ww*.10,(.5,.72)); a=A[s_]; g=g[:a.shape[0],:a.shape[1]]; A[s_]=a*(1-.8*g[...,None]) if ng[0]>.3 else a+.75*g[...,None]
        n=max(2,int(Wm/.31)); s_=Wm/n
        for i in range(n): dol(i*s_+.006,(i+1)*s_-.006,.03,1.0,(.66,.67,.68),.85,((i+.5)*s_,.93,1))
        q=(Y>1.01)&(Y<1.05); A[q]=(.72,.72,.73); M[q]=1; H[q]=5
        n2=max(2,int(Wm/.36)); s2=Wm/n2
        for i in range(n2):
            if i%3==0: dol(i*s2+.01,(i+1)*s2-.01,1.12,1.52,(.10,.10,.11),.2,((i+.5)*s2,1.47,0),'COFFEE')
            else: dol(i*s2+.01,(i+1)*s2-.01,1.12,1.52,(.58,.59,.60),.9,((i+.5)*s2,1.17,0),'OVEN')
        for i in range(n2): dol(i*s2+.006,(i+1)*s2-.006,1.56,min(Hm-.03,1.96),(.70,.71,.72),.8,((i+.5)*s2,1.61,1))
    elif m=='logo':  # muri i ndarjes me motiv
        k=NG['laminat']; A[:]=np.array(k,f32); q=zhurme(h,w,max(2,p*.0009),9); A*=(1+.03*q)[...,None]; R[:]=.4
        for i in range(7): v=Y-Hm*(.25+.07*i)-.10*np.sin(X*2.2+i*.55); g=np.exp(-(v/.006)**2); A=A*(1-.30*g[...,None])+.30*g[...,None]*np.array(NG['pelhure'],f32)
    elif m=='dera':  # veshja e brendshme e derës
        A[:]=np.array(NG['plastike'],f32); q=zhurme(h,w,max(2,p*.0008),9); H+=.03*q; R[:]=.5; g=np.exp(-((buz-.03)/.002)**2); H-=2*g; A*=(1-.4*g)[...,None]; q=(Y<Hm*.38)&(Y>.05)&(buz>.05); H[q]+=np.clip((buz[q]-.05)/.03,0,1)*9; A[q]*=.97; e=shkrim(h,w,'SLIDE ARMED',w*.05,(.5,.52)); A=A*(1-e[...,None])+e[...,None]*np.array([.75,.05,.04],f32); q=(abs(Y-Hm*.56)<.018)&(abs(X-Wm*.5)<.16); A[q]=(.70,.71,.72); H[q]+=9; R[q]=.3
    else: raise KeyError(m)
    return np.clip(A,0,1),np.clip(R,.05,1),M,H,E
def ruaj_tex(out,emri,a,kind):
    from teksturat import SLOT
    p=f'{out}/{emri}_{kind}'.upper().replace(out.upper(),out)+'.png'; Image.fromarray(a).save(p,compress_level=1); open(p+'.xml','w').write(f'<BitmapConfiguration><BitmapSlot>{SLOT[kind]}</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha></BitmapConfiguration>'); return p
def normal_nga(H,ppm):
    """H mm, ppm pikselë/m -> harta normale DirectX"""
    s=ppm/1000.; gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5*s; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.5*s; n=1/np.sqrt(1+gx*gx+gy*gy); return (np.stack([-gx*n,-gy*n,n],-1)*127.5+127.5).clip(0,255).astype(np.uint8)
NGROH=np.array([1.,.93,.82],f32)   # drita e kabinës, e bardhë e ngrohtë
def pikturo(out,emri,C,ao,ir,NG,forca=1.):
    """Mbush atlasin nga letrat dhe ruan ALBD, COMP, NORM, EMIS"""
    A=np.zeros((ATL,ATL,3),np.uint8); Cc=np.zeros((ATL,ATL,3),np.uint8); Nn=np.zeros((ATL,ATL,3),np.uint8); Nn[:]=(128,128,255); Ee=np.zeros((ATL,ATL,3),np.uint8); Cc[:]=(255,150,0); pad=6
    for c in C:
        a,r,m,H,e=letra_mat(c,NG); y,x,h,w=c['y'],c['x'],c['ph'],c['pw']; n=normal_nga(np.pad(H,1,mode='edge'),c['ppm'])[1:-1,1:-1]; s=slice(y,y+h),slice(x,x+w); O=ao[s]; I=ir[s]; em=srgb(lin(a)*I[...,None]*NGROH*forca)
        if e is not None: em=np.maximum(em,e)
        S=slice(max(y-pad,0),y+h+pad),slice(max(x-pad,0),x+w+pad); pd=((min(y,pad),pad),(min(x,pad),pad),(0,0)); q=lambda z:np.pad((np.clip(z,0,1)*255).astype(np.uint8),pd,mode='edge')
        kr=lambda T,z:T.__setitem__(S,z[:T[S].shape[0],:T[S].shape[1]]); kr(A,q(a)); kr(Cc,q(np.stack([O,r,m],-1))); kr(Nn,np.pad(n,pd,mode='edge')); kr(Ee,q(em))
    return dict(ALBD=ruaj_tex(out,emri,A,'ALBD'),COMP=ruaj_tex(out,emri,Cc,'COMP'),NORM=ruaj_tex(out,emri,Nn,'NORM'),EMIS=ruaj_tex(out,emri,Ee,'EMIS'),alpha='OPAQUE')
NG=dict(pelhure=(.085,.125,.235),lekure=(.40,.43,.48),plastike=(.62,.625,.62),rrip=(.10,.11,.13),xhep=(.10,.13,.20),mbulese=(.80,.81,.80),dru=(.30,.17,.085),perde=(.12,.17,.30),laminat=(.70,.69,.655),kuzhine=(.62,.63,.63),biz=(.17,.19,.235),krem=(.55,.51,.44),mur=(.74,.73,.70),bin=(.80,.80,.785))
# ---------------------------------------------------------------- ndenjësja ekonomike
GJ=.49   # hapi i ndenjëseve anash
def eko():
    m=Model(); rec=.20; ZB=lambda y:-.02-(y-.42)*rec   # boshti i shpinës
    # jastëku: unaza x-y përgjatë z
    R=[]
    for z,w,h,yc in((-.03,.41,.10,.385),(.0,.435,.125,.39),(.12,.445,.13,.392),(.26,.445,.14,.398),(.38,.44,.135,.398),(.435,.43,.115,.388),(.462,.41,.07,.372)):
        q=se(w,h,14,3.4); y=q[:,1]+yc; k=q[:,1]>0; y=y+np.where(k,.012*(np.abs(q[:,0])/(w/2))**2-.006,0); R.append(np.stack([q[:,0],y,np.full(len(q),z)],1))
    m.loft(R,'pelhure',teg=(('x',.06),('x',.44)))
    # shpina: unaza x-z përgjatë y
    R=[]
    for y,w,d,bul in((.40,.40,.055,0),(.43,.435,.085,.004),(.52,.445,.100,.012),(.62,.445,.098,.010),(.74,.445,.088,0),(.88,.44,.080,-.004),(.98,.43,.072,-.004),(1.03,.41,.05,0)):
        q=se(w,d,14,3.0); z=q[:,1]; f=z>0; z=z+np.where(f,bul+.022*(np.abs(q[:,0])/(w/2))**2.4-.010,0); R.append(np.stack([q[:,0],np.full(len(q),y),z+ZB(y)+.045],1))
    m.loft(R,'pelhure',teg=(('y',.36),('y',.72),('x',.07),('x',.43)))
    # mbështetësja e kokës me krahë
    R=[]
    for y,w,d in((.985,.36,.035),(1.0,.395,.062),(1.06,.41,.074),(1.13,.41,.072),(1.185,.395,.056),(1.205,.36,.03)):
        q=se(w,d,14,3.0); z=q[:,1]+.045*(np.abs(q[:,0])/(w/2))**4; R.append(np.stack([q[:,0],np.full(len(q),y),z+ZB(y)+.075],1))
    m.loft(R,'lekure',teg=(('y',.5),))
    # mbulesa e bardhë e kokës
    X=np.linspace(-.135,.135,7); G=[[(x,y,ZB(y)+.075+d+.045*(abs(x)/.205)**4) for x in X] for y,d in((1.045,.0395),(1.10,.0415),(1.16,.0405),(1.195,.034),(1.212,.018),(1.216,-.004),(1.205,-.028),(1.13,-.042))]; m.rrjet(G,'leter')
    # guaska e pasme
    R=[]
    for y,w,d in((.34,.40,.02),(.37,.44,.034),(.55,.455,.040),(.80,.455,.040),(1.05,.45,.040),(1.13,.43,.034),(1.165,.39,.018)): q=se(w,d,12,4.); R.append(np.stack([q[:,0],np.full(len(q),y),q[:,1]+ZB(y)-.022],1))
    m.loft(R,'plastike',ndarje=(('y',.62),))
    pr=lambda x,y,o:(x,y,ZB(y)-.042-o)
    def pllake(y0,y1,w,th,mat,bmat='plastike',r=.008,x0=0,**k):   # pllakë paralele me guaskën, faqja mbrapa
        xs=[-w/2,-w/2+r,w/2-r,w/2]; ys=[y0,y0+r,y1-r,y1]; G=[[pr(x0+x,y,th if i in(1,2) and j in(1,2) else th*.55) for j,x in enumerate(xs)] for i,y in enumerate(ys)]; m.rrjet(np.array(G)[:,::-1],mat,kend=60,**k)
        B=[pr(x0+a,b,o) for a,b,o in()] ; u=np.array([pr(x0+x,y,th*.55) for x,y in((-w/2,y0),(w/2,y0),(w/2,y1),(-w/2,y1),(-w/2,y0))]); v=np.array([pr(x0+x,y,-.004) for x,y in((-w/2,y0),(w/2,y0),(w/2,y1),(-w/2,y1),(-w/2,y0))]); m.rrjet(np.stack([v,u]),bmat,kthe=True)
    pllake(.925,1.105,.285,.014,'zi',r=.010); m.rrjet(np.array([[pr(x,y,.0148) for x in(.122,-.122)] for y in(.942,1.088)]),'ekran',sh=1.15)
    pllake(.63,.885,.405,.020,'nxjerrje',r=.010); pllake(.888,.912,.06,.022,'metal',r=.004)
    # xhepi i revistave, i fryrë
    X=np.linspace(.19,-.19,8); G=[[pr(x,y,o*(1-.35*(abs(x)/.19)**4)) for x in X] for y,o in((.36,.004),(.40,.022),(.47,.032),(.55,.030),(.605,.024))]; m.rrjet(G,'xhep')
    # korniza metalike nën jastëk dhe jeleku i shpëtimit
    m.kuti((-.215,.285,-.02),(.215,.325,.40),'metal',.005); m.kuti((-.14,.205,.03),(.14,.283,.30),'zi',.012)
    # rripi: dy shirita mbi jastëk dhe kapësja
    ys=lambda x:.462+.010*(abs(x)/.22)**2
    X=np.r_[-.232,-.20,-.12,-.045]; G=[[(x,ys(x)+.004+(-.05 if x<-.22 else 0),.10+dz+.05*(1+x/.23)) for x in X] for dz in(-.024,.024)]; m.rrjet(G,'rrip',kthe=True); X=-X[::-1]; G=[[(x,ys(x)+.004+(-.05 if x>.22 else 0),.10+dz+.05*(1-x/.23)) for x in X] for dz in(-.024,.024)]; m.rrjet(G,'rrip',kthe=True)
    m.kuti((-.045,.466,.118),(.045,.484,.178),'metal',.006,faqe={'+y':('kapese',{})}); return m
def krahu_nd(m,x):
    """mbështetësja e krahut me trup poshtë"""
    R=[]
    for z,w,h,yc in((-.075,.040,.045,.615),(-.03,.046,.052,.622),(.10,.048,.050,.625),(.24,.050,.048,.625),(.285,.048,.040,.622),(.305,.036,.022,.618)): q=se(w,h,12,2.8); R.append(np.stack([q[:,0]+x,q[:,1]+yc,np.full(len(q),z)],1))
    m.loft(R,'lekure:plastike'); 
def grup(n,krahet=True):
    """n ndenjëse krah për krah, me krahë dhe këmbë të përbashkëta. Të njëjtat letra për çdo ndenjëse."""
    a=eko().bashkim(); k=Model(); krahu_nd(k,0.); b=k.bashkim(); L=Model()
    for z0,z1,y1 in((.02,-.10,.29),(.33,.38,.29)):   # këmbë të pjerrëta në shinë
        R=[]; 
        for t in(0,.5,1.): q=se(.030,.050,10,2.4); R.append(np.stack([q[:,0],np.full(len(q),.012+(y1-.012)*t),q[:,1]+z1+(z0-z1)*t],1))
        L.loft(R,'metal',kap=(False,False))
    L.kuti((-.028,0,-.16),(.028,.016,.44),'metal',.004); L.kuti((-.016,.20,-.06),(.016,.23,.36),'metal',.004); c=L.bashkim()
    out=[]; xs=(np.arange(n)-(n-1)/2)*GJ; ofs=[0,len(a['C']),len(a['C'])+len(b['C'])]; C=a['C']+b['C']+c['C']
    def vendos(q,x,o): P=q['P'].copy(); P[...,0]+=x; out.append((P,q['N'],q['U'],q['K']+o))
    for x in xs: vendos(a,x,0)
    for x in np.r_[xs-GJ/2,xs[-1]+GJ/2]: vendos(b,x,ofs[1])
    for x in((-.5*GJ*(n-1)*.62,.5*GJ*(n-1)*.62) if n>1 else(0,)): vendos(c,x,ofs[2])
    return dict(P=np.concatenate([o[0] for o in out]),N=np.concatenate([o[1] for o in out]),U=np.concatenate([o[2] for o in out]),K=np.concatenate([o[3] for o in out]),C=C)
# ---------------------------------------------------------------- ndenjësja business me guaskë
def biznes():
    m=Model(); w=.37; pt=[]   # guaska U në plan (x,z): majtas para -> mbrapa -> djathtas para
    for t in np.linspace(0,1,5): pt.append((-w,.55-.75*t))
    for a in np.linspace(180,270,6)[1:]: pt.append((-w+.16+.16*np.cos(np.radians(a)),-.20+.16*np.sin(np.radians(a))))
    pt+=[(-x,z) for x,z in pt[::-1]]; pt=np.array(pt); q=[pt[0]]; [q.append(p) for p in pt[1:] if np.hypot(*(p-q[-1]))>.01]; pt=np.array(q); d=np.gradient(pt,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nr=np.stack([d[:,1],-d[:,0]],1); H=np.interp(pt[:,1],(-.36,-.15,.10,.55),(1.22,1.18,.86,.70)); th=.022; R=[]
    if nr[0]@(-1,0)<0: nr=-nr
    for (x,z),n,h in zip(pt,nr,H):
        r=[(-th,.05),(-th,h*.5),(-th,h-.02),(-th*.6,h-.004),(0,h),(th*.6,h-.004),(th,h-.02),(th,h*.5),(th,.05)]; R.append([(x+n[0]*o,y,z+n[1]*o) for o,y in r])
    m.loft(np.array(R),'plastike:krem',kend=55)
    ZB=lambda y:-.10-(y-.46)*.22
    R=[]
    for z,ww,h,yc in((-.12,.50,.11,.40),(-.08,.535,.15,.405),(.10,.54,.16,.41),(.30,.54,.165,.415),(.42,.53,.145,.408),(.455,.50,.09,.395)): q=se(ww,h,14,3.6); y=q[:,1]+yc+np.where(q[:,1]>0,.012*(abs(q[:,0])/(ww/2))**2-.006,0); R.append(np.stack([q[:,0]-.06,y,np.full(14,z)],1))
    m.loft(R,'pelhure:biz',teg=(('y',.35),('y',.68),('x',.06),('x',.44)))
    R=[]
    for y,ww,dd,b in((.44,.50,.08,0),(.48,.53,.115,.004),(.60,.54,.125,.014),(.74,.54,.12,.008),(.90,.53,.11,0),(1.02,.52,.10,0),(1.08,.49,.06,0)): q=se(ww,dd,14,3.2); z=q[:,1]+np.where(q[:,1]>0,b+.03*(abs(q[:,0])/(ww/2))**2.4-.012,0); R.append(np.stack([q[:,0]-.06,np.full(14,y),z+ZB(y)+.055],1))
    m.loft(R,'pelhure:biz',teg=(('y',.25),('y',.5),('y',.75),('x',.07),('x',.43)))
    R=[]
    for y,ww,dd in((.99,.38,.04),(1.01,.42,.075),(1.08,.44,.09),(1.15,.43,.08),(1.185,.40,.04)): q=se(ww,dd,14,3.); R.append(np.stack([q[:,0]-.06,np.full(14,y),q[:,1]+.05*(abs(q[:,0])/(ww/2))**4+ZB(y)+.105],1))
    m.loft(R,'lekure:krem',teg=(('y',.5),)); X=np.linspace(-.15,.15,7); m.rrjet([[(x-.06,y,ZB(y)+.105+o+.05*(abs(x)/.22)**4) for x in X] for y,o in((1.03,.046),(1.09,.049),(1.15,.047),(1.182,.034),(1.197,.012),(1.198,-.006))],'leter')
    # mbështetësja e këmbëve, tastiera anësore me dru, krahët
    R=[]
    for t,h in((0,.05),(.08,.085),(.5,.09),(.92,.085),(1,.04)): q=se(.50,h,16,3.4); y=.385-.24*t; z=.46+.20*t; R.append(np.stack([q[:,0]-.06,q[:,1]*.85+y,q[:,1]*.55+z],1))
    m.loft(R,'pelhure:biz',teg=(('y',.5),))
    m.kuti((.225,.06,-.25),(.345,.60,.50),'plastike:krem',.010,faqe={'+y':('dru',{})}); m.kuti((-.355,.46,-.12),(-.325,.62,.36),'lekure:krem',.012); m.kuti((-.30,.06,-.16),(.20,.33,.38),'zi',.015)
    m.kuti((.255,.60,.02),(.315,.606,.13),'zi',.002); 
    # mbrapa guaskës: ekrani 17", tavolina, xhepi, ottomani për pasagjerin pas
    zb=-.36-.024; m.kuti((-.24,.84,zb-.024),(.24,1.14,zb+.02),'zi',.010); m.rrjet([[(x,y,zb-.0248) for x in(.222,-.222)] for y in(.865,1.118)],'ekran',sh=.9); m.kuti((-.26,.58,zb-.020),(.26,.80,zb+.02),'plastike:krem',.008,faqe={'-z':('nxjerrje',{})}); m.kuti((-.25,.10,zb-.24),(.25,.40,zb+.02),'plastike:krem',.012); R=[]
    for y,ww,dd in((.40,.46,.20),(.425,.48,.225),(.455,.48,.225),(.475,.45,.20)): q=se(ww,dd,16,4.); R.append(np.stack([q[:,0],np.full(16,y),q[:,1]+zb-.115],1))
    m.loft(R,'lekure:krem'); X=np.linspace(.17,-.17,6); m.rrjet([[(x,y,zb-.004-o*(1-.3*(abs(x)/.17)**4)) for x in X] for y,o in((.44,.0),(.47,.022),(.52,.026),(.57,.018))],'xhep')
    m.kuti((-.345,1.0,-.30),(-.315,1.10,-.27),'metal',.006); ys=lambda x:.497
    for sg in(-1,1): m.rrjet([[(sg*x-.06,.496-(.06 if x>.26 else 0),.06+dz+.05*(1-x/.27)) for x in(.275,.24,.14,.045)][::sg] for dz in(-.024,.024)],'rrip',kthe=True)
    m.kuti((-.105,.498,.085),(-.015,.516,.145),'metal',.006,faqe={'+y':('kapese',{})}); return m.bashkim()
# ---------------------------------------------------------------- trupi i kabinës
PER=1.6256; HAPI=PER/2   # periudha e teksturës së mureve = dy rreshta ndenjësesh (32 inç)
YF=-.655; YL=2.285       # dyshemetë
DERA=[(22.535,21.485),(13.055,12.005),(1.468,.418),(-8.415,-9.465),(-22.91,-23.96)]; DERA_L=(16.86,15.78)
class Trup:
    """x i lëkurës (brenda) në (z,y), nga trekëndëshat e trupit; tabelë e rregullt"""
    def __init__(s,t):
        t=t[(np.abs(t[:,:,0]).max(1)>.2)&(t[:,:,2].max(1)>-28)&(t[:,:,2].min(1)<31)&(t[:,:,1].max(1)>-1)]; s.z=np.arange(-27,30.01,.25); s.y=np.arange(-.9,4.61,.1); X=np.full((len(s.z),len(s.y)),np.nan)
        a,b,c=t[:,0],t[:,1],t[:,2]; dn=(b[:,2]-a[:,2])*(c[:,1]-a[:,1])-(c[:,2]-a[:,2])*(b[:,1]-a[:,1]); k=abs(dn)>1e-9; a,b,c,dn=a[k],b[k],c[k],dn[k]; lo=np.minimum(np.minimum(a,b),c); hi=np.maximum(np.maximum(a,b),c)
        for i,z in enumerate(s.z):
            q=(lo[:,2]<=z)&(hi[:,2]>=z); A,B,C,Dn,L,Hh=a[q],b[q],c[q],dn[q],lo[q],hi[q]
            for j,y in enumerate(s.y):
                r=(L[:,1]<=y)&(Hh[:,1]>=y)
                if not r.any(): continue
                p,e,g,d=A[r],B[r],C[r],Dn[r]; u=((z-p[:,2])*(g[:,1]-p[:,1])-(g[:,2]-p[:,2])*(y-p[:,1]))/d; v=((e[:,2]-p[:,2])*(y-p[:,1])-(z-p[:,2])*(e[:,1]-p[:,1]))/d; o=(u>-1e-3)&(v>-1e-3)&(u+v<1.001)
                if o.any(): x=np.abs(p[o,0]+u[o]*(e[o,0]-p[o,0])+v[o]*(g[o,0]-p[o,0])); X[i,j]=x.max()
        # vrimat e dritareve mbushen përgjatë z, pastaj lëmimi heq shkallët e nyjeve
        s.fund=np.array([s.z[~np.isnan(X[:,j])].max() if (~np.isnan(X[:,j])).any() else -99 for j in range(len(s.y))])   # ku mbaron lëkura para
        for j in range(len(s.y)):
            q=X[:,j]; ok=~np.isnan(q)
            if ok.sum()>3: md=np.array([np.nanmedian(q[max(0,i-3):i+4]) if ok[max(0,i-3):i+4].any() else np.nan for i in range(len(q))]); q=np.where(ok&(abs(q-md)<.12),q,np.nan); ok=~np.isnan(q); X[:,j]=np.interp(s.z,s.z[ok],q[ok])
            else: X[:,j]=0
        s.X=X
    def __call__(s,z,y):
        z,y=np.broadcast_arrays(np.asarray(z,float),np.asarray(y,float)); i=np.clip((z-s.z[0])/.25,0,len(s.z)-1.001); j=np.clip((y-s.y[0])/.1,0,len(s.y)-1.001); a,b=i.astype(int),j.astype(int); f,g=i-a,j-b; X=s.X; return (X[a,b]*(1-f)+X[a+1,b]*f)*(1-g)+(X[a,b+1]*(1-f)+X[a+1,b+1]*f)*g
# brezat e atlasit të mureve: (emri, gjatësia v në metra, materiali)
BREZ=[('mur',2.0),('psu',1.45),('dollap',.95),('vetull',.42),('tavan',1.35)]
def atlas_muri():
    """v i brezave në metra nga lart; ppm-ja vertikale e njëjtë me horizontalen do kërkonte 6.7 m, ndaj shkalla është ATL/shuma"""
    t=sum(b for _,b in BREZ); r={}; v=0
    for n,b in BREZ: r[n]=(v/t,(v+b)/t,b); v+=b
    return r
BR=atlas_muri()
class Mure:
    """rrjeta e vazhduar e mureve me vrima dritaresh; uv: u=z/PER, v sipas brezit"""
    def __init__(s,hull): s.h=hull; s.P=[];s.U=[]; s.F=[];s.FU=[]   # muret / dyshemeja
    def q(s,a,b,c,d,ua,ub,uc,ud,fl,dys=False):
        t=[(a,b,c),(a,c,d)]; u=[(ua,ub,uc),(ua,uc,ud)]
        for p,w in zip(t,u):
            p=np.array(p,float); w=np.array(w,float); n=np.cross(p[1]-p[0],p[2]-p[0])
            if np.linalg.norm(n)<1e-9: continue
            if n@np.asarray(fl,float)<0: p=p[::-1]; w=w[::-1]
            (s.F if dys else s.P).append(p); (s.FU if dys else s.U).append(w)
    def brez(s,L,emri,zs,z0,drejt,v0=0.):
        """L(z)->[(x,y)...] pikat e profilit; vazhdim i lëmuar përgjatë zs"""
        a,b,g=BR[emri]; K=[np.array(L(z),float) for z in zs]; l=np.r_[0,np.linalg.norm(np.diff(K[len(K)//2],axis=0),axis=1).cumsum()]+v0; v=b-(b-a)*np.minimum(l/g,1)
        m0=np.array([*K[0].mean(0),zs[0]]); dl=K[0][-1]-K[0][0]; sg=1. if np.cross([0,0,1.],[dl[0],dl[1],0])@np.asarray(drejt(m0),float)>0 else -1.   # shkrimi lexohet drejt nga të dyja anët
        for i in range(len(zs)-1):
            for j in range(len(l)-1):
                uz=lambda q:sg*(q-z0)/PER; p=[(*K[i][j],zs[i]),(*K[i+1][j],zs[i+1]),(*K[i+1][j+1],zs[i+1]),(*K[i][j+1],zs[i])]; u=[(uz(zs[i]),v[j]),(uz(zs[i+1]),v[j]),(uz(zs[i+1]),v[j+1]),(uz(zs[i]),v[j+1])]; m=np.mean(p,0); d=np.asarray(drejt(m),float); s.q(*p,*u,d)
def dritaret(PX,IX):
    """konturet e xhamave: lista (ana, pikat e renditura (n,3))"""
    U,w=np.unique(np.round(PX,3),axis=0,return_inverse=True); T=w.ravel()[IX.reshape(-1,3)]; pr=np.arange(len(U))
    def gj(i):
        while pr[i]!=i: pr[i]=pr[pr[i]]; i=pr[i]
        return i
    for a,b,c in T: pr[gj(a)]=gj(b); pr[gj(b)]=gj(c)
    L={}
    for i in range(len(U)): L.setdefault(gj(i),[]).append(i)
    R=[]
    for k in L.values():
        V=U[k]; z,y=np.ptp(V[:,2]),np.ptp(V[:,1])
        if len(V)<6 or not(.12<z<.42 and .2<y<.6) or V[:,1].min()<0 or abs(V[:,0]).max()<1: continue
        c=V[:,1:].mean(0); a=np.arctan2(V[:,1]-c[0],V[:,2]-c[1]); R.append((1 if V[:,0].mean()>0 else -1,V[np.argsort(a)]))
    return R
def pika_kont(V,n=20):
    """kontur i rimarrë me n pika të barabarta në kënd (z,y) + x"""
    c=(V.min(0)+V.max(0))/2; a=np.arctan2(V[:,1]-c[1],V[:,2]-c[2]); o=np.argsort(a); a=a[o]; W=V[o]; t=np.linspace(-np.pi,np.pi,n,endpoint=False); aa=np.r_[a-2*np.pi,a,a+2*np.pi]; WW=np.vstack([W]*3); return np.stack([np.interp(t,aa,WW[:,k]) for k in range(3)],1),c
def ndert_mure(hull,XH):
    M=Mure(hull); D=M.dera=Model(); xh=[]
    def anesh(z0,z1,s,yf,y1,zr,off,dr):   # muri anësor me vrima
        a,b,g=BR['mur']; W=[pika_kont(V) for sg,V in dr if sg==s]; W=sorted([w for w in W if z0+.1<w[1][2]<z1-.1 and yf<w[1][1]<y1],key=lambda w:w[1][2]); X=lambda z,y:s*(hull(z,y)-off); vv=lambda y:b-(b-a)*np.clip((y-yf)/(1.78 if yf<0 else 1.36),0,1); uu=lambda z:(z-zr)/PER; J=lambda z,y:(float(X(z,y)),y,z); UV=lambda z,y:(uu(z),vv(y)); nr=(-s,0,0)
        if W: ylo=min(w[0][:,1].min() for w in W)-.055; yhi=max(w[0][:,1].max() for w in W)+.055
        else: ylo=yf+.9; yhi=ylo+.4
        Y0=[yf,yf+.05,yf+.22,(yf+.22+ylo)/2,ylo]; Y1=[yhi,(yhi+y1)/2,y1]; hz=[(max(z0,w[1][2]-(np.ptp(w[0][:,2])/2+.05)),min(z1,w[1][2]+(np.ptp(w[0][:,2])/2+.05))) for w in W]; Z=[z0]+[q for h in hz for q in h]+[z1]; zs=[]
        for i in range(len(Z)-1):
            n=1 if i%2 else max(1,int(np.ceil((Z[i+1]-Z[i])/.6))); zs+=[(Z[i]+(Z[i+1]-Z[i])*k/n,Z[i]+(Z[i+1]-Z[i])*(k+1)/n,i//2 if i%2 else None) for k in range(n)]
        for za,zb,iw in zs:
            if zb-za<1e-4: continue
            def pn(ya,yb): M.q(J(za,ya),J(zb,ya),J(zb,yb),J(za,yb),UV(za,ya),UV(zb,ya),UV(zb,yb),UV(za,yb),nr)
            for Y in(Y0,Y1):
                for ya,yb in zip(Y,Y[1:]): pn(ya,yb)
            if iw is None: pn(ylo,yhi); continue
            V,c=W[iw]; hz0,hy0=np.ptp(V[:,2])/2,np.ptp(V[:,1])/2; n=28; t_=np.arange(n)*2*np.pi/n+np.pi/n; V=np.stack([np.zeros(n),c[1]+np.sign(np.sin(t_))*abs(np.sin(t_))**(2/3.)*hy0,c[2]+np.sign(np.cos(t_))*abs(np.cos(t_))**(2/2.6)*hz0],1); V[:,0]=s*hull(V[:,2],V[:,1]); hzz,hyy=np.ptp(V[:,2])/2,np.ptp(V[:,1])/2; cz,cy=c[2],c[1]; ku=np.arctan2(V[:,1]-cy,V[:,2]-cz); dz=np.cos(ku); dy=np.sin(ku)
            def unaz(k,d):   # kontur i zgjeruar me k metra, d nga muri drejt xhamit (0..1)
                z=cz+(V[:,2]-cz)*(1+k/hzz); y=cy+(V[:,1]-cy)*(1+k/hyy); xm=X(z,y); return np.stack([xm+(V[:,0]-s*.012-xm)*d,y,z],1)
            r=[unaz(.034,0),unaz(.027,-.06),unaz(.016,.10),unaz(.004,.55),unaz(-.002,.93)]
            # nga drejtkëndëshi te konturi
            kz=np.where(dz>0,(zb-cz),(cz-za)); ky=np.where(dy>0,(yhi-cy),(cy-ylo)); f=np.minimum(kz/np.maximum(abs(dz),1e-6),ky/np.maximum(abs(dy),1e-6)); RZ=cz+dz*f; RY=cy+dy*f
            for (qz,qy) in((za,ylo),(zb,ylo),(za,yhi),(zb,yhi)): i=np.argmin(np.hypot(RZ-qz,RY-qy)); RZ[i],RY[i]=qz,qy
            O=np.stack([X(RZ,RY),RY,RZ],1); vb=[O]+r
            for k in range(len(vb)-1):
                for i in range(n):
                    j=(i+1)%n; A,B,C,E=vb[k][i],vb[k][j],vb[k+1][j],vb[k+1][i]; m=(A+C)/2; d=np.array([-s*.6,(cy-m[1])*4,(cz-m[2])*4]) if k>1 else np.array([-s,0,0]); M.q(A,B,C,E,*[UV(p[2],p[1]) for p in(A,B,C,E)],d)
            xh.append((s,unaz(-.004,.80),(cz,cy,hzz,hyy)))
    def hapesira(z0,z1,zr,lloj,mes=None):   # kati kryesor
        n=max(1,int(round(abs(z1-z0)/.8128))); zs=np.linspace(z0,z1,n+1); ps=1.10; w=lambda z,y:hull(z,y)-.13; TV=1.875
        for s in(1,-1):
            anesh(z0,z1,s,YF,ps if lloj!='dere' else 1.60,zr,.13,XH)
            if lloj=='dere':
                M.brez(lambda z:[(s*w(z,1.60),1.60),(s*(w(z,1.72)-.03),1.72),(s*(w(z,1.72)-.14),1.80),(s*(w(z,1.72)-.34),1.835)],'vetull',zs,zr,lambda m:(-s,-1,0)); M.brez(lambda z:[(s*(w(z,1.72)-.34),1.835),(s*.75,1.86),(0,1.865)],'tavan',zs,zr,lambda m:(0,-1,0)); continue
            bf=lambda z:np.minimum(1.545,w(z,ps)-1.02)
            M.brez(lambda z:[(s*w(z,ps),ps),(s*(w(z,ps)-.10),ps-.005),(s*(bf(z)+.20),ps-.055),(s*(bf(z)+.10),ps-.050)],'psu',zs,zr,lambda m:(0,-1,0))
            M.brez(lambda z:[(s*(bf(z)+.10),ps-.050),(s*(bf(z)+.035),ps-.025),(s*(bf(z)+.005),ps+.045),(s*bf(z),ps+.17),(s*(bf(z)+.02),ps+.33),(s*(bf(z)+.065),ps+.47),(s*(bf(z)+.135),ps+.575)],'dollap',zs,zr,lambda m:(-s,(m[1]-ps-.25)*1.5,0))
            M.brez(lambda z:[(s*(bf(z)+.135),ps+.575),(s*(bf(z)+.19),ps+.60),(s*(bf(z)+.17),ps+.70),(s*(bf(z)+.06),ps+.755)],'vetull',zs,zr,lambda m:(-s,-.4 if m[1]>ps+.6 else 1,0))
            if lloj=='gjere':
                M.brez(lambda z:[(s*(bf(z)+.06),ps+.755),(s*1.42,TV-.005),(s*1.22,TV),(s*1.06,TV-.02)],'tavan',zs,zr,lambda m:(0,-1,0)); M.brez(lambda z:[(s*1.06,TV-.02),(s*.5,TV-.004),(0,TV)],'tavan',zs,zr,lambda m:(0,-1,0)); zm=np.linspace(*mes,n+1); M.brez(lambda z:[(s*1.06,TV-.02),(s*.90,TV-.075),(s*.86,TV-.16)],'vetull',zm,zr,lambda m:(s,-.6,0))
                M.brez(lambda z:[(s*.86,TV-.16),(s*.955,TV-.24),(s*.985,TV-.40),(s*.975,TV-.56),(s*.94,TV-.66),(s*.87,TV-.72),(s*.78,TV-.735)][::-1],'dollap',zm,zr,lambda m:(s,(m[1]-1.45)*1.5,0)); M.brez(lambda z:[(s*.78,TV-.735),(s*.40,TV-.725),(0,TV-.72)],'psu',zm,zr,lambda m:(0,-1,0))
                for z,d in((mes[0],-1),(mes[1],1)):   # faqet anësore të dollapit qendror
                    K=np.array([(0,TV),(s*1.0,TV-.03),(s*.86,TV-.16),(s*.955,TV-.24),(s*.985,TV-.40),(s*.975,TV-.56),(s*.94,TV-.66),(s*.78,TV-.735),(0,TV-.72)])
                    for i in range(1,len(K)-1): M.q(*[(*K[q],z) for q in(0,i,i+1,i+1)],*[(.1+K[q][0]*.05,BR['dollap'][0]+(K[q][1]-1)*.05) for q in(0,i,i+1,i+1)],(0,0,d))
            else: M.brez(lambda z:[(s*(bf(z)+.06),ps+.755),(s*(bf(z)-.12),TV+.01),(s*bf(z)*.4,TV+.03),(0,TV+.035)],'tavan',zs,zr,lambda m:(0,-1,0))
            for z,d in((z0,-1),(z1,1)):   # faqet anësore të dollapit
                b_=bf(z); K=np.array([(w(z,ps+.3)-.02,ps+.3)]+[(b_+x,ps+y) for x,y in((.20,-.055),(.10,-.05),(.035,-.025),(.005,.045),(0,.17),(.02,.33),(.065,.47),(.135,.575),(.19,.60),(.40,.62))])*(s,1)
                for i in range(1,len(K)-1): M.q(*[(*K[q],z) for q in(0,i,i+1,i+1)],*[(.1+abs(K[q][0])*.05,BR['dollap'][0]+(K[q][1]-1)*.05) for q in(0,i,i+1,i+1)],(0,0,d))
    def dysheme(z0,z1,y,off):
        n=max(1,int((z1-z0)/.8)); zs=np.linspace(z0,z1,n+1)
        for za,zb in zip(zs,zs[1:]):
            for s in(1,-1): xa,xb=s*(hull(za,y+.03)-off),s*(hull(zb,y+.03)-off); M.q((0,y,za),(0,y,zb),(xb,y,zb),(xa,y,za),(0,za/PER),(0,zb/PER),(xb/PER,zb/PER),(xa/PER,za/PER),(0,1,0),True)
    zn=[(27.6,22.60,'hund'),(22.60,21.42,'dere'),(21.42,13.12,'gjere'),(13.12,11.94,'dere'),(11.94,1.53,'gjere'),(1.53,.355,'dere'),(.355,-8.35,'gjere'),(-8.35,-9.53,'dere'),(-9.53,-22.85,'gjere'),(-22.85,-24.6,'dere')]
    M.zonat=zn
    for a,b,l in zn: hapesira(b,a,ZREF(b),l,{13.12:(14.05,20.60),1.53:(2.45,10.95),-8.35:(-7.40,-.60),-22.85:(-21.95,-10.45)}.get(b))
    dysheme(-24.6,27.6,YF,.13)
    # kati i sipërm
    z0,z1=9.55,19.35; zr=ZREF_L; zs=np.linspace(z0,z1,13); w=lambda z,y:hull(z,y)-.115
    for s in(1,-1):
        anesh(z0,z1,s,YL,3.58,zr,.115,XH); bf=lambda z:.94
        M.brez(lambda z:[(s*w(z,3.58),3.58),(s*(w(z,3.58)-.06),3.585),(s*1.14,3.575),(s*1.05,3.58)],'psu',zs,zr,lambda m:(0,-1,0)); M.brez(lambda z:[(s*1.05,3.58),(s*.98,3.60),(s*.945,3.67),(s*.94,3.78),(s*.955,3.90),(s*.985,3.99),(s*1.03,4.05)],'dollap',zs,zr,lambda m:(-s,(m[1]-3.8)*1.5,0))
        M.brez(lambda z:[(s*1.03,4.05),(s*1.06,4.07),(s*1.03,4.13),(s*.93,4.17)],'vetull',zs,zr,lambda m:(-s,-.4 if m[1]>4.08 else 1,0)); M.brez(lambda z:[(s*.93,4.17),(s*.60,4.215),(0,4.235)],'tavan',zs,zr,lambda m:(0,-1,0))
    dysheme(z0,z1,YL,.115); M.xham=xh; return M
ZREF_L=10.32
def ZREF(z): return {13.12:14.45,1.53:3.0,.355:0,-8.35:-7.0,-22.85:0,-9.53:0}.get(round(z,3),0.)
def teksture_muri(out,emri,ao,ir):
    """atlasi 4096 i mureve: u periodik (PER), v brezat"""
    H=W=ATL; A=np.zeros((H,W,3),np.uint8); Cc=A.copy(); Nn=A.copy(); Ee=A.copy()
    for n,(a,b,g) in BR.items():
        y0,y1=int(round(a*H)),int(round(b*H)); h=y1-y0; Y,X=np.mgrid[0:h,0:W].astype(f32); X*=PER/W; Y=(h-1-Y)/h*g; ps=W/PER; gr=zhurme(h,W+64,6,40)[:, :W]; gr2=np.roll(gr,17,1); mb=zhurme(h,W,ps*.2,41); fd=np.minimum(X,PER-X)/.1; mb*=np.clip(fd,0,1); R=np.full((h,W),.52,f32); M=np.zeros((h,W),f32); E=None; Hh=.05*gr; al=np.ones((h,W,3),f32)
        vij=lambda d,w=.0016,t=1.6:np.exp(-(d/w)**4)*t
        dx=lambda x:np.abs((X-x+PER/2)%PER-PER/2)
        if n=='mur':
            al*=np.array(NG['mur'],f32); y=Y*1.78/2.0 if False else Y; motiv=np.sin(X*2*np.pi/PER*160+2*np.sin(Y*3)); al*=(1+.012*motiv+.02*gr+.02*mb)[...,None]; k=np.zeros((h,W),f32)
            for x in(0,HAPI): k+=vij(dx(x))
            y_d=.22/1.78*2.0; k+=vij(np.abs(Y-y_d)); q=Y<y_d; al[q]=np.array((.36,.37,.39),f32)*(1+.10*gr[q])[:,None]; Hh[q]*=3; sl=q&(Y>.06)&(Y<y_d-.05)&((X%.016)<.007)&(dx(0)>.08)&(dx(HAPI)>.08); al[sl]*=.25; Hh[sl]-=3; Hh-=k; al*=(1-.45*np.clip(k,0,1))[...,None]
        elif n=='psu':
            al*=np.array(NG['bin'],f32)*.96; al*=(1+.02*gr+.02*mb)[...,None]; k=vij(dx(0))+vij(dx(HAPI)); yc=.36; 
            for c in(.25*PER,.75*PER):
                x=X-c; pl=np.maximum(abs(x)-.24,abs(Y-yc)-.105); k+=vij(np.abs(pl)); q=pl<0; al[q]*=.93
                for i in range(3):   # drita leximi, ventilim, shenja
                    r=np.hypot(x-(i-1)*.085+.08,Y-yc-.045); al[r<.026]=.12; Hh[r<.026]-=3; al[r<.017]=(.95,.93,.88); g_=np.hypot(x-(i-1)*.085+.08,Y-yc+.045); al[(g_<.024)]=.55; Hh[g_<.024]+=2.5*np.cos(np.clip(g_[g_<.024]/.024,0,1)*1.5); al[(g_<.007)]=.06
                q=(abs(x-.165)<.055)&(abs(Y-yc-.04)<.030); al[q]=.03; R[q]=.15; q2=(abs(x-.165)<.052)&(abs(Y-yc+.045)<.036)&(((X*220)%1)<.45)&(((Y*220)%1)<.45); al[q2]=.18; im=shkrim_v('NO SMOKING\nFASTEN SEAT BELT',.05,.10,.0095,ps,h/g); ph,pw=im.shape; iy=int((1-(yc+.065)/g)*h); ix=int((c+.115)*ps); E=np.zeros((h,W,3),f32) if E is None else E; E[iy:iy+ph,ix:ix+pw]=im[...,None]*np.array([1.,.72,.25],f32); al[iy:iy+ph,ix:ix+pw]+=im[...,None]*.5
                t=shkrim_v('A   B   C',.03,.14,.018,ps,h/g); iy=int((1-(yc-.075)/g)*h); ix=int((c-.13)*ps); al[iy:iy+t.shape[0],ix:ix+t.shape[1]]*=(1-.8*t[...,None])
            Hh-=k; al*=(1-.45*np.clip(k,0,1))[...,None]
        elif n=='dollap':
            al*=np.array(NG['bin'],f32); al*=(1+.012*gr+.015*mb)[...,None]; R[:]=.36; k=vij(dx(0),.0022,2.4)+vij(np.abs(Y-.10),.0018,2.0)+vij(np.abs(Y-.74),.0018,2.0)
            for c in(.5*PER,): q=(abs(X-c)<.055)&(abs(Y-.155)<.020); al[q]=(.70,.71,.72); M[q]=1; R[q]=.28; Hh[q]+=1.5; q=(abs(X-c)<.045)&(abs(Y-.150)<.008); al[q]=.10; Hh[q]-=3; M[q]=0
            for c,tx in((.25*PER,'21'),(.75*PER,'22')): t=shkrim_v(tx,.05,.09,.036,ps,h/g); iy=int((1-.24/g)*h); ix=int((c-.045)*ps); al[iy:iy+t.shape[0],ix:ix+t.shape[1]]*=(1-.85*t[...,None])
            Hh-=k; al*=(1-.5*np.clip(k*.5,0,1))[...,None]
        elif n=='vetull': al*=np.array((.86,.86,.84),f32); al*=(1+.01*gr)[...,None]; R[:]=.6
        else:
            al*=np.array((.82,.82,.80),f32); al*=(1+.012*gr+.015*mb)[...,None]; k=vij(dx(0),.0025,2.); Hh-=k; al*=(1-.4*np.clip(k*.5,0,1))[...,None]; R[:]=.62
        pr_ao=ao[y0:y1]; pr_ir=ir[y0:y1]; nm=normal_nga(np.pad(Hh,((1,1),(0,0)),mode='edge'),ps)[1:-1]; em=srgb(lin(np.clip(al,0,1))*pr_ir[:,None,None]*NGROH)
        if n=='vetull': em=np.maximum(em,np.exp(-((Y-.10)/.09)**2)[...,None]*np.array([1.,.94,.84],f32)*.98)   # drita e fshehur mbi dollapë
        if E is not None: em=np.maximum(em,E*.8)
        u8=lambda z:(np.clip(z,0,1)*255).astype(np.uint8); A[y0:y1]=u8(al); Cc[y0:y1]=u8(np.stack([np.repeat(pr_ao[:,None],W,1),R,M],-1)); Nn[y0:y1]=nm; Ee[y0:y1]=u8(em)
    return dict(ALBD=ruaj_tex(out,emri,A,'ALBD'),COMP=ruaj_tex(out,emri,Cc,'COMP'),NORM=ruaj_tex(out,emri,Nn,'NORM'),EMIS=ruaj_tex(out,emri,Ee,'EMIS'),alpha='OPAQUE')
def shkrim_v(tx,hm,wm,madh,ps,pv):
    """shkrim hm x wm metra, shkronja madh metra; horizontal ps px/m, vertikal pv px/m"""
    t=shkrim(int(hm*ps),int(wm*ps),tx,madh*ps); return np.asarray(Image.fromarray((t*255).astype(np.uint8)).resize((t.shape[1],max(1,int(hm*pv))),Image.LANCZOS),f32)/255
def teksture_tapeti(out,emri):
    """tapeti: lak i shkurtër me motiv, i përsëritshëm (PER)"""
    n=ATL; r=np.random.default_rng(3); a=r.random((n,n),f32); b=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),f32)/255-.5; Y,X=np.mgrid[0:n,0:n].astype(f32)/n; lak=np.sin(X*2*np.pi*400)*np.sin(Y*2*np.pi*400); m=np.sin(2*np.pi*(X*6+.18*np.sin(2*np.pi*Y*3)))*np.sin(2*np.pi*(Y*6+.18*np.sin(2*np.pi*X*3))); v=np.clip(m*4-2.2,0,1); im=np.array([.105,.125,.185],f32)*(1+1.3*b+.22*lak)[...,None]; im=im*(1-v[...,None]*.55)+v[...,None]*.55*np.array([.27,.25,.24],f32)*(1+1.2*b+.2*lak)[...,None]; H=.35*lak+1.1*b
    im=np.clip(im,0,1); u8=lambda z:(np.clip(z,0,1)*255).astype(np.uint8); R=np.full((n,n),.95,f32); return dict(ALBD=ruaj_tex(out,emri,u8(im),'ALBD'),COMP=ruaj_tex(out,emri,u8(np.stack([np.full_like(R,.72),R,R*0],-1)),'COMP'),NORM=ruaj_tex(out,emri,normal_nga(H,n/PER),'NORM'),EMIS=ruaj_tex(out,emri,u8(srgb(lin(im)*.38*NGROH)),'EMIS'),alpha='OPAQUE')
def perbashko(m):
    """letrat me të njëjtin material dhe përmasa të afërta bëhen një (teksel më të imët); laminati i thjeshtë merr më pak vend"""
    C=m['C']; ku={}; ri=[]; mp=np.zeros(len(C),int); sh=np.ones((len(C),2))
    for i,c in enumerate(C):
        c['sh']={'laminat:laminat':.3,'laminat':.3,'zi':.3,'perde':.6,'logo':.6,'exit':1.6}.get(c['mat'],1); g=.35 if c['mat'].startswith('laminat') else .06 if c['mat'] in('kuzhine','wc') else .10
        k=(c['mat'],round(np.log(max(c['w'],.01))/g),round(np.log(max(c['h'],.01))/g))
        if k not in ku: ku[k]=len(ri); ri.append(c)
        mp[i]=ku[k]; r=ri[ku[k]]; sh[i]=r['w']/c['w'],r['h']/c['h']
    m['U']=m['U']*sh[m['K']][:,None,:]; m['K']=mp[m['K']]; m['C']=ri; return m
# ---------------------------------------------------------------- mobiljet: kuzhina, tualete, ndarje, perde, dyer, EXIT
def mobilje(hull):
    m=Model(); L='laminat'; TV=1.862
    def bllok(x0,x1,z0,z1,para,mbrapa,ana='laminat:laminat',y0=YF,y1=TV,anL=None,anR=None):
        F={'+z':(para,{}),'-z':(mbrapa,{}),'-y':None,'+y':None}
        if anL: F['+x']=(anL,{})
        if anR: F['-x']=(anR,{})
        m.kuti((x0,y0,z0),(x1,y1,z1),ana,.014,faqe={k:v for k,v in F.items() if v is not None})
    def exit_(x,y,z,s=1): m.kuti((x-.15,y-.055,z-.02),(x+.15,y+.055,z+.02),'zi',.006,faqe={'+z':('exit',{}),'-z':('exit',{})})
    lm='laminat:laminat'; ku='kuzhine'; lo='logo'; wc='wc'
    # qendra: (z para, z pas, faqja para, faqja pas)
    for x0,x1,z0,z1,pa,mb in((-.93,.93,13.16,14.05,lo,ku),(-.93,.93,10.95,11.90,ku,lo),(-.93,0,1.57,2.45,lo,wc),(0,.93,1.57,2.45,lo,wc),(-.93,.93,-.60,.315,ku,lo),(-.93,.93,-8.31,-7.40,lo,ku),(-.93,0,-10.45,-9.57,wc,lo),(0,.93,-10.45,-9.57,wc,lo),(-.62,.62,-22.81,-21.95,lo,ku),(-.93,.93,20.60,21.38,ku,lo)): bllok(x0,x1,z0,z1,pa,mb)
    # muret e ndarjes anësore pranë dyerve, sipas trupit
    def ndarje(z,s,xb,y0=YF,y1=TV,off=.13,perde=False,lo_=.0):
        ys=np.linspace(y0,y1,9); xs=[0,.33,.66,1]; G=lambda dz:np.array([[(s*(xb+(hull(z,y)-off-.004-xb)*t),y,z+dz) for t in xs] for y in ys])
        for dz in(.018,-.018): g=G(dz); n=np.cross(g[0,1]-g[0,0],g[1,0]-g[0,0])[2]; m.rrjet(g if g[0,0,0]<g[0,-1,0] else g[:,::-1],lo if dz>0 else lm,kthe=(1 if g[0,0,0]<g[0,-1,0] else -1)*dz<0)
        m.rrjet(np.array([[(s*xb,y,z+d*s) for d in(.018,-.018)] for y in ys]),lm); m.rrjet(np.array([[(s*xb,y,z+d*s) for d in(-.018,.018)] for y in ys]),lm)
    for z in(21.40,13.14,11.92,1.55,.335,-8.33,-9.55,-22.83):
        for s in(1,-1): ndarje(z,s,1.50 if z>-20 else 1.18)
    for z in(13.14,): # perde në korridore
        for s in(1,-1): X=np.linspace(.95,1.49,15); m.rrjet([[(s*x,y,z+.012*np.sin((x-.95)*70)) for x in X] for y in np.linspace(YF+.03,1.80,4)],'perde'); m.rrjet([[(s*x,y,z+.012*np.sin((x-.95)*70)) for x in X[::-1]] for y in np.linspace(YF+.03,1.80,4)],'perde')
    # muri i fundit pas derës 5 dhe hunda
    def fund(z,y0,y1,off,d,mat,nx=9):
        ys=np.linspace(y0,y1,9); g=np.array([[(t*(hull(z,y)-off),y,z) for t in np.linspace(-1,1,nx)] for y in ys]); m.rrjet(g if d>0 else g[:,::-1],mat)
    fund(-24.58,YF,TV,.13,1,ku); fund(27.55,YF,TV,.13,-1,lo); fund(19.33,YL,4.23,.115,-1,lm); fund(9.57,YL,4.23,.115,1,lm)
    # kati i sipërm: tualete mbrapa, dera e kabinës së pilotëve
    m.kuti((.40,YL,9.58),(1.55,4.05,10.35),lm,.014,faqe={'+z':(wc,{})}); m.kuti((-1.55,YL,9.58),(-.40,4.05,10.35),lm,.014,faqe={'+z':(ku,{})}); m.kuti((-.34,YL,19.27),(.34,YL+1.86,19.32),lm,.01,faqe={'-z':(wc,{})})
    # dera e katit të sipërm, saktësisht pas derës së jashtme
    a,b=DERA_L
    for s in(1,-1):
        zs=np.linspace(b+.03,a-.03,7); ys=np.linspace(YL+.04,3.56,10); g=np.array([[(s*(hull(z,y)-.115-.022*min(1,min(i,6-i)*3)*min(1,min(j,9-j)*3)),y,z) for i,z in enumerate(zs)] for j,y in enumerate(ys)]); m.rrjet(g if s<0 else g[:,::-1],'dera'); exit_(s*1.28,3.50,(a+b)/2)
    for a,b in DERA:
        for s in(1,-1): exit_(s*1.22,1.70,(a+b)/2)
    # ndenjëset e ekuipazhit te dyert: pllaka të palosura
    for a,b in DERA[1:4]:
        for s in(1,-1): x=s*1.75; m.kuti((min(x,x+s*.45),YF+.38,a+.075-.16),(max(x,x+s*.45),YF+1.25,a+.075-.03),'lekure',.02)
    return perbashko(m.bashkim())

# ---------------------------------------------------------------- vendosja
def plani(hull):
    """(lloji, x, y, z) për çdo grup; hapi 32 inç ekonomike, 61 inç business"""
    r=[]
    def eko_z(z0,z1,zr,holo=None):   # z1 para, z0 pas; rreshtat në fazë me dritat e leximit
        k0=int(np.ceil((z0+.35-zr)/HAPI)); k1=int(np.floor((z1-.62-zr)/HAPI))
        for k in range(k0,k1+1):
            z=zr+k*HAPI; w=min(float(hull(z+d,y))-.13 for d in(-.2,.45) for y in(-.60,-.05,.45)); n=3 if w>2.93 else 2; x=w-.035-GJ*n/2
            for s in(1,-1): r.append((f'E{n}',s*x,YF,z))
            if not(holo and any(a<z<b for a,b in holo)): r.append(('E4',0,YF,z))
    eko_z(1.55,11.92,ZREF(1.53),[(1.4,2.95),(10.25,12)]); eko_z(-8.33,.335,ZREF(-8.35),[(-8.4,-6.95),(-1.25,.4)]); eko_z(-22.83,-9.55,0.,[(-22.9,-21.5),(-11.15,-9.4)])
    for z in np.arange(19.75,14.2,-1.55):   # business 2-2-2 poshtë
        w=float(hull(z,.0))-.13; w=min(w,float(hull(z,.5))-.13)
        for x in(w-.42,w-1.20): r+=[('B',x,YF,z),('B',-x,YF,z)]
        r+=[('B',.39,YF,z),('B',-.39,YF,z)]
    for z in(23.35,24.90,26.35):   # hunda
        w=min(float(hull(z+.6,y))-.13 for y in(-.5,.5)); r+=[('B',w-.44,YF,z),('B',-w+.44,YF,z)]
        if z<24: r+=[('B',.39,YF,z),('B',-.39,YF,z)]
    for z in np.arange(18.55,11.0,-1.55):   # kati i sipërm 2-2
        for x in(1.41,.70): r+=[('Bl',x,YL,z),('Bl',-x,YL,z)]
    return r
RREZ=dict(mur=.42,psu=.40,dollap=.50,vetull=1.5,tavan=.85)
def rrez_mure(P,U):
    v=U[:,:,1].mean(1); o=np.zeros(len(P)); 
    for n,(a,b,g) in BR.items(): o[(v>=a-1e-4)&(v<=b+1e-4)]=RREZ[n]
    return o
def bej(G,trup,PX,IX,tex,ri=None,rreze=72):
    """Shton kabinën te G. trup: (n,3,3); PX,IX: xhamat; tex: dosja e teksturave"""
    from perbashket import mk; duhet=lambda e: ri is None or e in ri   # ri: cilat tekstura rindërtohen (None = të gjitha)
    hull=Trup(trup); XH=dritaret(PX,IX); M=ndert_mure(hull,XH); WP,WU,DP,DU=(np.array(x) for x in(M.P,M.U,M.F,M.FU)); vk=rrez_mure(WP,WU); VEND=plani(hull); mod={'E2':grup(2),'E3':grup(3),'E4':grup(4),'B':biznes()}
    skena0=[(WP,vk),(DP,.09)]
    def rreth(z0,z1,y0=-9,y1=9,me=True):
        r=[(p[k],(l[k] if not np.isscalar(l) else l)) for p,l in skena0 for k in[(p[:,:,2].max(1)>z0)&(p[:,:,2].min(1)<z1)&(p[:,:,1].max(1)>y0)&(p[:,:,1].min(1)<y1)]]
        return r+([(mod[t[:2] if t[0]=='E' else 'B']['P']+np.array([x,y,z]),.14) for t,x,y,z in VEND if z0<z<z1 and y0-.2<y<y1] if me else [])
    MAT={}; TX={}
    def material(emri,t,nocull=False):
        m=mk(G,emri,t,emis=True,nocull=nocull,alpha='OPAQUE'); G.d['materials'][m]['emissiveFactor']=[120.]*3; return m
    # ndenjëset: një atlas për ekonomiken (letrat e E2,E3,E4 janë të njëjta), një për business
    for em,t0 in(('Cabin_Seat_Eco','E3'),('Cabin_Seat_Biz','B')):
        m=mod[t0]; paketo(m['C'])
        for t in mod:
            if t[0]==t0[0]: mod[t]['uv']=uvatlas(dict(mod[t],C=m['C']))
        if duhet(em):
            if t0=='E3':   # një ndenjëse e mesit në mes të kabinës, me fqinjët rreth saj
                t,x,y,z=min((v for v in VEND if v[0]=='E3' and v[1]>0),key=lambda v:abs(v[3]-6.)); k=slice(None); q=dict(P=m['P']+np.array([x,y,z]),N=m['N'])
            else: t,x,y,z=min((v for v in VEND if v[0]=='B' and v[1]>0),key=lambda v:abs(v[3]-17.)+abs(v[1]-1.7)); q=dict(P=m['P']+np.array([x,y,z]),N=m['N'])
            ao,ir=pjek(rreth(z-2.2,z+2.2,-1,2),q,m['uv'],1024,rreze); ao,ir=zmadho(ao),zmadho(ir); print(em,'px/m',int(m['C'][0]['ppm']),'ndriçimi',round(float(ir.mean()),2)); TX[em]=pikturo(tex,em,m['C'],ao**1.15,np.clip(ir*1.55,0,1),NG)
            del ao,ir
        else: TX[em]=dict(ALBD=f'{tex}/{em.upper()}_ALBD.png',COMP=f'{tex}/{em.upper()}_COMP.png',NORM=f'{tex}/{em.upper()}_NORM.png',EMIS=f'{tex}/{em.upper()}_EMIS.png',alpha='OPAQUE')
    mob=mobilje(hull); paketo(mob['C']); uvm=uvatlas(mob); em='Cabin_Furnish'
    gati=lambda e:{k:f'{tex}/{e.upper()}_{k}.png' for k in('ALBD','COMP','NORM','EMIS')}|{'alpha':'OPAQUE'}
    if duhet(em):
        ao,ir=pjek([(p,l) for p,l in skena0]+[(mob['P'],.4)],mob,uvm,1024,rreze); TX[em]=pikturo(tex,em,mob['C'],zmadho(ao),np.clip(zmadho(ir)*1.5,0,1),NG); print(em,'px/m',int(mob['C'][0]['ppm']/mob['C'][0]['sh']))
    else: TX[em]=gati(em)
    if duhet('Cabin_Shell'):
        # muret: AO dhe ndriçimi mesatar përgjatë z në një seksion me ndenjëse
        z0,z1=3.0,3.0+PER*2; k=(WP[:,:,2].min(1)>z0-1.2)&(WP[:,:,2].max(1)<z1+1.2)&(WP[:,:,0].mean(1)>0)&(WP[:,:,1].max(1)<2); u=WU[k].copy(); u[:,:,0]-=np.floor(u[:,:,0].min(1))[:,None]; q=dict(P=WP[k],N=np.repeat(np.cross(WP[k][:,1]-WP[k][:,0],WP[k][:,2]-WP[k][:,0])[:,None],3,1)); q['N']/=np.linalg.norm(q['N'],axis=2,keepdims=True)
        ao,ir=pjek(rreth(z0-2,z1+2,-1,2),q,u,1024,rreze); f=lambda a,p=30:np.asarray(Image.fromarray(np.median(a,1)[None].astype(f32)).resize((ATL,1),Image.BICUBIC),f32)[0].copy()
        A,I=f(ao),f(ir)
        for n,(a,b,g) in BR.items(): i0,i1=int(a*ATL),int(b*ATL); ker=np.ones(41)/41; sm=lambda z:np.convolve(np.pad(z[i0:i1],20,mode='edge'),ker,'valid'); A[i0:i1]=sm(A); I[i0:i1]=sm(I)
        TX['Cabin_Shell']=teksture_muri(tex,'Cabin_Shell',A,np.clip(I*1.6,.12,1))
    else: TX['Cabin_Shell']=gati('Cabin_Shell')
    TX['Cabin_Carpet']=teksture_tapeti(tex,'Cabin_Carpet') if duhet('Cabin_Carpet') else gati('Cabin_Carpet')
    def rrjete(nm,P,N,U,mt):
        V=np.concatenate([P.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2)],1); W,I=np.unique(np.round(V,5),axis=0,return_inverse=True); return G.addmesh(nm,W[:,:3],W[:,3:6],W[:,6:],I.reshape(-1),mt)
    def nyje(nm,me,**k): i=G.node(nm,None,mesh=me,**k); G.litnodes.append((G.d['nodes'][i]['name'],'sim/cabin_light'))
    def lem(P,U): I=np.arange(len(P)*3).reshape(-1,3); return P,normale(P.reshape(-1,3),I,50),U
    ms=material('Cabin_Shell',TX['Cabin_Shell']); hap=10.
    for lo in np.arange(-30,30,hap):   # copa 10 m, që indekset dhe pastrimi i dyerve të mbeten të shpejta
        k=(WP[:,:,2].mean(1)>=lo)&(WP[:,:,2].mean(1)<lo+hap)
        if k.any(): P,N,U=lem(WP[k],WU[k]); nyje(f'Cabin_Main_Mure_{int(lo+30)}',rrjete('Cabin_Main_Mure',P,N,U,ms))
    P,N,U=lem(DP,DU); nyje('Cabin_Main_Tapeti',rrjete('Cabin_Main_Tapeti',P,N,U,material('Cabin_Carpet',TX['Cabin_Carpet']))); nyje('Cabin_Main_Mobilje',rrjete('Cabin_Main_Mobilje',mob['P'],mob['N'],uvm,material('Cabin_Furnish',TX['Cabin_Furnish'])))
    # xhami i brendshëm: buzë e errët, dhe perdet e ulura në lartësi të ndryshme
    pr=[];ix=0; rg=np.random.default_rng(7)
    for s,V,(cz,cy,hz,hy) in M.xham:
        d=rg.choice([0,0,0,0,.22,.35,.5,1.],p=[.3,.15,.1,.1,.12,.09,.07,.07])
        if d==0: continue
        yb=cy+hy-2*hy*d; Q=V.copy(); Q=Q[Q[:,1]>yb] if (V[:,1]>yb).sum()>3 else V; o=[]
        n=len(V)
        for i in range(n):
            a,b=V[i],V[(i+1)%n]
            if a[1]>=yb: o.append(a)
            if (a[1]>=yb)!=(b[1]>=yb): o.append(a+(b-a)*((yb-a[1])/(b[1]-a[1])))
        for i in range(1,len(o)-1):
            t=np.array([o[0],o[i],o[i+1]]); nn=np.cross(t[1]-t[0],t[2]-t[0]); t=t if nn[0]*s<0 else t[::-1]; pr.append(t)
    P=np.array(pr); u=np.zeros((len(P),3,2)); a,b,g=BR['vetull']; u[...,0]=P[...,2]; u[...,1]=a+(b-a)*(.18+.1*(P[...,1]%.4)); P,N,U=lem(P,u); nyje('Cabin_Main_Perde',rrjete('Cabin_Main_Perde',P,N,U,ms))
    ma={'E':material('Cabin_Seat_Eco',TX['Cabin_Seat_Eco']),'B':material('Cabin_Seat_Biz',TX['Cabin_Seat_Biz'])}; me={t:rrjete('Cabin_Seats_'+t,m['P'],m['N'],m['uv'],ma[t[0]]) for t,m in mod.items()}; tot=0
    for t,x,y,z in VEND: tt=t[:2] if t[0]=='E' else 'B'; nyje('Cabin_Seats_'+t,me[tt],translation=[float(x),float(y),float(z)],**({'scale':[.9,.95,1.]} if t=='Bl' else {})); tot+=len(mod[tt]['P'])
    # hapësira e pilotëve e parë nga jashtë: dysheme nën atë të kabinës, mure deri te pragu i xhamave, tavan, ndarja mbrapa
    t=[]; zs=np.arange(19.36,28.4,.45); X=lambda z,y:max(float(hull(z,y))-.10-.16*min(max(z-25.3,0),1),0.); zf=lambda y:float(np.interp(y,hull.y,hull.fund))-.30
    def kat(a,b,c,d,drejt):
        for q in((a,b,c),(a,c,d)):
            q=np.array(q,float); q[:,2]=np.minimum(q[:,2],[zf(y) for y in q[:,1]]); q[:,0]=[np.sign(x)*min(abs(x),X(z,y)) for x,y,z in q]; n=np.cross(q[1]-q[0],q[2]-q[0])
            if np.linalg.norm(n)>1e-6: t.append(q if n@np.array(drejt,float)>0 else q[::-1])
    for za,zb in zip(zs,zs[1:]):
        for s in(1,-1):
            kat((0,2.12,za),(0,2.12,zb),(s*X(zb,2.12),2.12,zb),(s*X(za,2.12),2.12,za),(0,1,0))
            for Y in((2.12,2.45,2.75,3.0),(3.76,3.95,4.15,4.30)):
                for ya,yb in zip(Y,Y[1:]): kat((s*X(za,ya),ya,za),(s*X(zb,ya),ya,zb),(s*X(zb,yb),yb,zb),(s*X(za,yb),yb,za),(-s,-.01 if ya<3 else -.6,0))
            kat((s*X(za,4.30),4.30,za),(s*X(zb,4.30),4.30,zb),(0,4.32,zb),(0,4.32,za),(0,-1,0))
    for s in(1,-1):
        for ya,yb in zip(np.linspace(2.12,4.2,8),np.linspace(2.12,4.2,8)[1:]): kat((0,ya,23.40),(s*X(23.4,ya),ya,23.40),(s*X(23.4,yb),yb,23.40),(0,yb,23.40),(0,0,1))
    P=np.array(t); P,N,U=lem(P,np.zeros((len(P),3,2))); G.node('Exterior_Lining_M',None,mesh=rrjete('Exterior_Lining_M',P,N,U,G.mat('Cockpit_Lining',dict(pbrMetallicRoughness=dict(baseColorFactor=[.10,.105,.115,1.],metallicFactor=0.,roughnessFactor=.8)))))
    print('kabina pax: dritare',len(XH),'mure',len(WP),'dysheme',len(DP),'mobilje',len(mob['P']),'grupe',len(VEND),'ndenjëse',sum(int(t[1:]) if t[0]=='E' else 1 for t,*_ in VEND),'trekëndësha në skenë',tot+len(WP)+len(DP)+len(mob['P'])); return M
def nga_gltf(p):
    """trupi dhe xhamat nga një B744_Exterior.gltf i gatshëm (për provë të shpejtë)"""
    g=json.load(open(p)); b=np.fromfile(p[:-5]+'.bin',np.uint8); CT={5126:f32,5125:np.uint32}; K_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}; par={c:i for i,n in enumerate(g['nodes']) for c in n.get('children',())}
    def acc(i): a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(b[o:o+a['count']*K_[a['type']]*4],CT[a['componentType']]).reshape(-1,K_[a['type']])
    T=[];PX=[];IX=[];nb=0
    for i,n in enumerate(g['nodes']):
        if 'mesh' not in n or not n['name'].startswith(('Exterior_Fuselage','Exterior_Glass2','Door_')): continue
        if n['name'].startswith('Door_') and '_L' not in n['name']: continue
        for q in g['meshes'][n['mesh']]['primitives']:
            P=acc(q['attributes']['POSITION']).astype(float); I=acc(q['indices']).ravel().astype(int); k=i
            while k is not None:
                m=g['nodes'][k]; x,y,z,w=m.get('rotation',(0,0,0,1)); u=np.array([x,y,z]); P=P+2*np.cross(u,np.cross(u,P)+w*P)+np.array(m.get('translation',(0,0,0))); k=par.get(k)
            if n['name'].startswith('Exterior_Glass2'): PX.append(P); IX.append(I+nb); nb+=len(P)
            else: T.append(P[I].reshape(-1,3,3))
    return np.concatenate(T),np.concatenate(PX),np.concatenate(IX)
if __name__=='__main__':   # provë: vetëm kabina, te dosja e përkohshme
    import gltf; from perbashket import ROOT
    d=TMP+'/pax'; os.makedirs(d+'/model',exist_ok=True); os.makedirs(d+'/texture',exist_ok=True); G=gltf.Gltf(); bej(G,*nga_gltf(ROOT+'/projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/B744_Exterior.gltf'),d+'/texture',ri=None if len(sys.argv)<2 else sys.argv[1].split(',')); G.finish(d+'/model/pax.gltf')
