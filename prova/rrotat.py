"""Fundi i rrotave në model kundrejt pikave të kontaktit te flight_model.cfg: sa cm mbi (+) ose nën (-) tokë janë, për çdo ngjeshje."""
import json,re,sys,numpy as np
from pathlib import Path
A=Path(__file__).resolve().parents[1]/'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744'; g=json.load(open(A/'model/B744_Exterior.gltf')); B=(A/'model/B744_Exterior.bin').read_bytes(); X=(A/'model/B744_Exterior.xml').read_text()
CT={5126:np.float32,5123:np.uint16,5125:np.uint32}
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; k=dict(SCALAR=1,VEC3=3,VEC4=4)[a['type']]; return np.frombuffer(B,CT[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
N=g['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; AN={a['name']:a for a in g['animations']}
def poza(vl):
    r={}
    for nm,f in vl.items():
        for c in AN[nm]['channels']:
            s=AN[nm]['samplers'][c['sampler']]; t=acc(s['input'])[:,0]; v=acc(s['output']); q=np.array([np.interp(np.clip(f,0,1)*100/24,t,v[:,k]) for k in range(v.shape[1])]); r[(c['target']['node'],c['target']['path'])]=q/np.linalg.norm(q) if len(q)==4 else q
    return r
def bota(i,r):
    M=np.eye(4)
    while i is not None:
        n=N[i]; x,y,z,w=r.get((i,'rotation'),n.get('rotation',(0,0,0,1))); m=np.eye(4); m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(r.get((i,'scale'),n.get('scale',(1,1,1)))); m[:3,3]=r.get((i,'translation'),n.get('translation',(0,0,0))); M=m@M; i=par.get(i)
    return M
P={}; XM={}
for m in re.finditer(r'^point\.(\d+) = (.*)$',(A/'flight_model.cfg').read_text(),re.M): P[int(m[1])]=[float(x) for x in m[2].split(',')]
def nen(i): return [i]+[y for c in N[i].get('children',[]) for y in nen(c)]
PIKA={0:0,1:2,2:1,3:4,4:3}   # këmba e modelit -> pika e kontaktit (anët)
def kodi(nm,cc,V):
    """vlera 0-1 e animimit nga kodi RPN i vetë XML-së"""
    e=re.search(r'<ANIM_NAME>'+nm+r'</ANIM_NAME><ANIM_CODE>(.*?)</ANIM_CODE>',X,re.S)[1]
    def var(m):
        n,u=m[1],m[2]
        if 'COMPRESSION' in n: assert int(n[-1])==PIKA[int(nm[-1])],nm+' lexon '+n; return repr(cc)
        v=V[n]; return repr(float(np.radians(v) if u=='radians' else v))
    e=re.sub(r'\(A:([^,]+), ([^)]+)\)',var,e); st=[]
    for t in e.split():
        if t in('+','-','*','/','min','max'): b=st.pop(); a=st.pop(); st.append({'+':a+b,'-':a-b,'*':a*b,'min':min(a,b),'max':max(a,b)}[t] if t!='/' else a/b)
        elif t=='sin': st.append(float(np.sin(st.pop())))
        else: st.append(float(t))
    return st[-1]/100
def fundi(i,d,c):
    vl={**{f'gear_deploy_ratio_{k}':1 for k in range(5)},f'gear_tire_vertical_deflection_mtr_{i}':d}
    if i: vl[f'gear_eagle_claw_angle_deg_{i}']=c
    r=poza(vl); R=[]
    for q in {k for ch in AN[f'gear_tire_rotation_angle_deg_{i}']['channels'] for k in nen(ch['target']['node'])}:
        if 'mesh' in N[q]:
            M=bota(q,r)
            for p in g['meshes'][N[q]['mesh']]['primitives']: V=acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]; j=V[:,1].argmin(); R.append((float(V[j,2]),float(V[j,1]))); XM.setdefault(i,[]).append(float(V[:,0].mean()))
    return R
if __name__=='__main__':
    keq=0
    for i in range(5):
        p=P[PIKA[i]]; mx=p[8]*p[9]
        for hp in(0,7):          # hunda lart, gradë
            sr=np.sin(np.radians(hp)); r=[]
            for h in(3,1.5,.8,.3,0,-.05,-.2,-.5,-.8):   # ft mbi tokë; negativ = pjesë e udhës së ngjeshur
                cc=max(0,-h); H=h if h>0 else -cc*mx; agl=H-p[3]-p[1]*sr   # drejtim: hunda lart ngre pikat përpara
                V={'PLANE ALT ABOVE GROUND':agl,'PLANE PITCH DEGREES':-hp,'PLANE BANK DEGREES':0}
                d=kodi(f'gear_tire_vertical_deflection_mtr_{i}',cc,V); c=kodi(f'gear_eagle_claw_angle_deg_{i}',cc,V) if i else 0; R=fundi(i,d,c)
                f=min(y*np.cos(np.radians(hp))+z*sr for z,y in R)+agl*.3048   # lartësia mbi tokë me pjerrësinë e avionit
                r.append(round(100*f)); keq+=f<-.09
            print(f'këmba {i} hunda {hp}°: cm mbi tokë për h=3,1.5,.8,.3,0 ft dhe ngjeshje 5,20,50,80 %:',r)
    for i in range(1,5): x=np.mean(XM[i]); l=P[PIKA[i]][2]*.3048; print(f'këmba {i}: modeli {x:+.2f} m (+ majtas), pika {l:+.2f} m (+ djathtas)'); keq+=x*l>0
    print('GABIM' if keq else 'KALUAN',keq); sys.exit(bool(keq))
