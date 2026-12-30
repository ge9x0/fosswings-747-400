"""Lexues OBJ8 (X-Plane) -> pemë nyjesh me animacione, gati për glTF.
Boshtet: X-Plane (x djathtas, y lart, z prapa) -> glTF/MSFS (x majtas, y lart, z para): (x,y,z)->(-x,y,-z)."""
import numpy as np, re, math
FLIP=np.array([-1.,1.,-1.])

def rot(axis,deg):
    a=np.asarray(axis,float); n=np.linalg.norm(a)
    if n<1e-9 or abs(deg)<1e-9: return np.eye(3)
    x,y,z=a/n; c,s=math.cos(math.radians(deg)),math.sin(math.radians(deg)); C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])

def quat(R):
    t=np.trace(R)
    if t>0: s=math.sqrt(t+1)*2; q=[(R[2,1]-R[1,2])/s,(R[0,2]-R[2,0])/s,(R[1,0]-R[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(R))); j,k=(i+1)%3,(i+2)%3
        s=math.sqrt(max(R[i,i]-R[j,j]-R[k,k]+1,1e-12))*2; q=[0,0,0,0]
        q[i]=s/4; q[j]=(R[j,i]+R[i,j])/s; q[k]=(R[k,i]+R[i,k])/s; q[3]=(R[k,j]-R[j,k])/s
    q=np.array(q); return q/np.linalg.norm(q)

PLOT=re.compile(r'set_dial_pos|heading/degrees$|altitude_dial_ft$|display_brightness|barometer_setting|heading_electric|rmi_\w+/captain/bearing|clock_chr_seconds|ias_mach/rheostat|freq_(MHz|khz)/sel_dial|digts_\d+_dial|autopilot/vvi_dial_fpm$')
class Node:
    def __init__(s,parent,kind='group',dref=None):
        s.parent=parent; s.kind=kind; s.dref=dref; s.R=np.eye(3); s.T=np.zeros(3)   # transformi statik lokal
        s.axis=None; s.keys=[]; s.geo={}; s.vis=[]; s.lights=[]; s.name=None; s.loop=0

class Obj:
    """nodes[0]=rrënja. geo: {(lloji,çelësi): [indekset,(R,T)]}, lloji 'dukshem' ose 'kliko'."""
    def __init__(s,path,off=(0,0,0),euler=(0,0,0),dref_fix=None):
        s.tex={}; s.flags=set(); s.manips=[]; s.nits={}; dref_fix=dref_fix or {}
        vt=[]; idx=[]; cmds=[]
        with open(path,encoding='latin-1') as f:
            for line in f:
                if line.startswith('VT'): vt.append(line[2:]); continue
                p=line.split()
                if not p or p[0][0]=='#': continue
                c=p[0]
                if c=='IDX10' or c=='IDX': idx.extend(p[1:])
                elif c.startswith('TEXTURE'): s.tex[c]=' '.join(p[1:])
                elif c in('NORMAL_METALNESS','BLEND_GLASS','ATTR_no_cull'): s.flags.add(c)
                elif c.startswith(('ANIM','TRIS','ATTR','LIGHT')): cmds.append(p)
        v=np.array([l.split()[:8] for l in vt],dtype=np.float64) if vt else np.zeros((0,8))
        s.pos=v[:,:3]; s.nrm=v[:,3:6]; s.uv=v[:,6:8]; s.idx=np.array(idx,dtype=np.int64)
        root=Node(None); s.nodes=[root]
        th,ps,ph=euler
        R0=rot((0,1,0),-ps)@rot((1,0,0),th)@rot((0,0,1),-ph); T0=np.array(off,float)
        # gjendja: (nyja, R statike, T statike, fshehur)
        st=(root,R0,T0,False); stack=[]; cur=None; manip=None; draw=True; light=None; cock=False
        for p in cmds:
            c=p[0]
            if c=='ANIM_begin': stack.append(st)
            elif c=='ANIM_end': st=stack.pop()
            elif c in('ANIM_trans','ANIM_rotate'):
                n,R,T,h=st
                if c=='ANIM_trans':
                    a=np.array(p[1:4],float); b=np.array(p[4:7],float); d=p[9] if len(p)>9 else 'none'
                    if d in('none','no_ref') or np.allclose(a,b): st=(n,R,T+R@a,h)
                    else: st=s._dyn(st,'T',None,[(float(p[7]),a),(float(p[8]),b)],d)
                else:
                    ax=np.array(p[1:4],float); r1,r2=float(p[4]),float(p[5]); d=p[8] if len(p)>8 else 'none'
                    if d in('none','no_ref') or r1==r2: st=(n,R@rot(ax,r1),T,h)
                    else: st=s._dyn(st,'R',ax,[(float(p[6]),r1),(float(p[7]),r2)],d)
            elif c=='ANIM_rotate_begin': cur=['R',np.array(p[1:4],float),[],p[4] if len(p)>4 else 'none']
            elif c=='ANIM_trans_begin': cur=['T',None,[],p[1] if len(p)>1 else 'none']
            elif c=='ANIM_rotate_key': cur[2].append((float(p[1]),float(p[2])))
            elif c=='ANIM_trans_key': cur[2].append((float(p[1]),np.array(p[2:5],float)))
            elif c in('ANIM_rotate_end','ANIM_trans_end'):
                k,ax,keys,d=cur[:4]; n,R,T,h=st
                if not keys: continue
                if d in('none','no_ref') or all(np.allclose(q[1],keys[0][1]) for q in keys):
                    st=(n,R@rot(ax,keys[0][1]),T,h) if k=='R' else (n,R,T+R@keys[0][1],h)
                else:
                    st=s._dyn(st,k,ax,keys,d)
                    if len(cur)>4: st[0].loop=cur[4]
                cur=None
            elif c in('ANIM_hide','ANIM_show'):
                a,b,d=float(p[1]),float(p[2]),p[3] if len(p)>3 else 'none'
                if d in dref_fix:
                    if a<=dref_fix[d]<=b: st=(*st[:3],c=='ANIM_hide')
                elif d not in('none','no_ref'):
                    n=st[0]; m=Node(n,'vis',d); m.vis=[(c[5:],a,b,d)]; m.R,m.T=st[1],st[2]; s.nodes.append(m); st=(m,np.eye(3),np.zeros(3),st[3])
            elif c.startswith('ATTR_manip'):
                if c=='ATTR_manip_none': manip=None
                elif c in('ATTR_manip_wheel','ATTR_manip_keyframe'): s.manips[-1].setdefault('extra',[]).append(p) if s.manips else None
                else: manip=dict(cmd=c[11:],args=p[1:],id=len(s.manips)); s.manips.append(manip)
            elif c=='ATTR_draw_disable': draw=False
            elif c=='ATTR_draw_enable': draw=True
            elif c=='ANIM_keyframe_loop':
                if cur: cur.append(float(p[1]))
                elif st[0].keys: st[0].loop=float(p[1])
            elif c=='ATTR_light_level':
                light=p[3]; s.nits[light]=max(s.nits.get(light,0),float(p[4]) if len(p)>4 else 300)   # p[4] (nits) është opsional
            elif c=='ATTR_light_level_reset': light=None
            elif c=='ATTR_cockpit' : cock=True; manip=None   # kthehet te manipulatori i panelit: pa këtë llamba e hartës mbulonte ekranet
            elif c=='ATTR_no_cockpit': cock=False
            elif c.startswith('LIGHT'): st[0].lights.append((p,st[1],st[2],st[3]))
            elif c=='TRIS':
                if st[3]: continue
                o,nn=int(p[1]),int(p[2]); ids=s.idx[o:o+nn]
                if draw: st[0].geo.setdefault(('dukshem',light,cock),[]).append((ids,st[1],st[2]))
                if manip is not None and len(ids): st[0].geo.setdefault(('kliko',manip['id'],None),[]).append((ids,st[1],st[2]))
    def _dyn(s,st,kind,axis,keys,dref):
        n,R,T,h=st; m=Node(n,kind,dref); m.R,m.T=R,T; m.axis=axis
        m.keys=sorted(keys,key=lambda k:k[0])
        if len(m.keys)>2 and not('fpm' in dref or 'autopilot' in dref): m.keys=[k for k in m.keys if abs(k[0]) not in(999,9999,99999)] or m.keys
        if kind=='R' and len(m.keys)==2 and PLOT.search(dref):   # çelësat rrotullues pa fund: XP ekstrapolon, ne japim një rrotullim të plotë
            (a0,x),(b0,y)=m.keys; g=(y-x)/(b0-a0)
            if g: sp=360/abs(g); m.keys=[(a0+sp*i/8,x+g*sp*i/8) for i in range(9)]
        elif abs(m.keys[0][0])==999 and abs(m.keys[1][0])==999: pass
        s.nodes.append(m); return (m,np.eye(3),np.zeros(3),h)
    def mesh(s,parts):
        """Bashkon pjesët -> (pos,nrm,uv,idx) në bosht glTF, trekëndësha CCW."""
        P,N,U,I=[],[],[],[]; b=0
        for ids,R,T in parts:
            u,inv=np.unique(ids,return_inverse=True)
            P.append((s.pos[u]@R.T+T)*FLIP); n=s.nrm[u]@R.T*FLIP; l=np.linalg.norm(n,axis=1,keepdims=True); l[l==0]=1; n=n/l
            n[np.abs(n).sum(1)==0]=(0,1,0); N.append(n)
            U.append(np.c_[s.uv[u,0],1-s.uv[u,1]]); t=inv.reshape(-1,3)[:,[0,2,1]]; I.append(t.reshape(-1)+b); b+=len(u)
        return np.vstack(P),np.vstack(N),np.vstack(U),np.concatenate(I)
def conv_rot(R): F=np.diag(FLIP); return F@R@F
