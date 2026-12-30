import subprocess as _sp
if _sp.run(['pgrep','-f','FlightSimulator2024.exe'],capture_output=True).stdout: raise SystemExit('MSFS është hapur: renderimi do të mbushte RAM-in')
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from perbashket import *; from obj8 import Obj,FLIP; import gltf,teksturat,json,subprocess,numpy as np
from concurrent.futures import ProcessPoolExecutor
A=acf_objs(); BL=os.path.expanduser('~/Apps/blender-4.5.18-linux-x64/blender'); TMP='/tmp/b744'
SKIP={24:'x',32:'x',35:'x'}; DEC={24:.055,10:.15,18:.2,11:.35,12:.35}
LIST=[i for i in range(1,37) if i not in(32,35)]
PANEL4K={'Cockpit_OH','Cockpit_OH1','Cockpit_Panel','Cockpit_Panel_NEW','Cockpit_Pedestal','Cockpit_Pedestal1','Cockpit_TQ','Cockpit_GS','Cockpit_acu','Cockpit_Main','Cockpit_Main_2','Cockpit_MCP','Cockpit_Glass_2','Cockpit_Seats','Cockpit_floor'}
PANEL4K.update({'Cockpit_bolts','Cockpit_circuit_breaker','Cockpit_circuit_breaker_2','Cockpit_sticker','Cockpit_Main_3'})
SIZE={1:4096,2:2048,4:2048,19:4096,20:2048,21:2048,29:2048,23:2048,22:2048,17:2048,30:2048}
PAN='sim/cockpit2/switches/panel_brightness_ratio[0]'
def load(i):
    o=Obj(U+'objects/'+A[i],OFF)
    for n in o.nodes[1:]:
        if n.kind in'RT' and len(n.keys)==2 and re.search('rheostat|brightness',n.dref) and .29<n.keys[1][0]<.34 and n.keys[0][0]==0:
            a,b=n.keys; n.keys=[a,(1.,a[1]+(b[1]-a[1])*(3 if b[0]>.32 else 1/b[0]))]
    return o
def base(i): return os.path.splitext(os.path.basename(A[i]))[0]
def pune(i):
    d=os.path.dirname(U+'objects/'+A[i]); o=load(i); t=teksturat.konverto(d,o,TEX,4096 if os.path.splitext(os.path.basename(o.tex.get('TEXTURE','')))[0] in PANEL4K else 2048)
    if i in DEC and not os.path.exists(f'{TMP}/dec{i}.npz'):
        g=[ps for n in o.nodes for k,ps in n.geo.items()]; P,N,V,I=zip(*[o.mesh(p) for p in g]); b=np.cumsum([0]+[len(p) for p in P])
        np.savez(f'{TMP}/raw{i}.npz',P=np.vstack(P),U=np.vstack(V),I=np.concatenate([x+q for x,q in zip(I,b)]))
        r=subprocess.run([BL,'-b','--factory-startup','-P',os.path.dirname(os.path.abspath(__file__))+'/decimo.py','--',f'{TMP}/raw{i}.npz',f'{TMP}/dec{i}.npz',str(DEC[i])],capture_output=True,text=True)
        if not os.path.exists(f'{TMP}/dec{i}.npz'): raise RuntimeError(r.stdout[-800:]+r.stderr[-800:])
    return i,t
def static(d):
    if 'compass_heading' in d or 'rel_trim_elv' in d: return 0.
    return None
def prune(n):
    d=n.dref or ''
    return n.kind=='vis' and ('view_is_external' in d or ('EFB' in d and (n.vis[0][:3]!=('hide',1.0,2.0) or n.parent.kind=='vis')))
VISOK=re.compile('window_open|show_t|mach_dec')
if __name__=='__main__':
    os.nice(10)
    with ProcessPoolExecutor(4) as ex: T=dict(ex.map(pune,[24,10,18,11]+[i for i in LIST if i not in(24,10,18,11)]))
    G=gltf.Gltf()
    for i in LIST:
        o=load(i); b=base(i); t=T[i]; glass='BLEND_GLASS' in o.flags or i==36; lits='EMIS' in t
        if i in DEC:
            q=np.load(f'{TMP}/dec{i}.npz'); g=G.node(b); G.node(b+'_M',g,mesh=G.addmesh(b,q['P'],q['N'],q['U'],q['I'],mk(G,b,t))); print(b,'DEC',len(q['I'])//3); continue
        def fn(o,key,c,P,Uv):
            lit=key if key else (PAN if lits and i in(1,5,23,22) else None)
            if not lits: lit=None
            m=mk(G,b+('_LIT' if lit else ''),t,glass,'ticker' in b,emis=bool(lit))
            if lit: G.d['materials'][m]['emissiveFactor']=[max(o.nits.values(),default=300)]*3
            return m,lit
        G.add(o,b,fn,static,prune=prune)
    # klikimet nga objekti 0
    cm=G.mat('KLIKO',dict(pbrMetallicRoughness=dict(baseColorFactor=[.8,0,0,.1]),extensions={'ASOBO_material_invisible':{}}))
    o=load(0)
    # zona të gabuara të burimit: NAV RAD i CDU 1/3 me copa të përziera (poshtë bëhen nga e para) dhe rrotullat e padukshme VOR/ADF/ILS mbi ekranet e CDU-së
    HEQ={i for i,m in enumerate(o.manips) if re.search(r'fms[13]/func_key/navrad|fms1/radio/(ils|vor)|radios/actv_(adf[12]|nav1)',' '.join(m['args']))}; print('zona klikimi të hequra',len(HEQ)); assert len(HEQ)==24
    G.add(o,'KLIK',None,static,clickmat=cm,skip=lambda k,key,c,P,Uv:k=='dukshem' or key in HEQ,prune=lambda n:n.kind=='vis' and ('EFB' in n.dref))
    # NAV RAD i CDU 1 dhe 3 mungon te burimi si zonë klikimi: kopjo zonën e MENU-së, zhvendosur si RTE nga INIT
    def kl(n,k): return next((x for x in G.clicks if any(str(q).endswith(f'fms{n}/func_key/{k}') for q in x[1]['args'])),None)
    for n in(1,3):
        i,r,m=kl(n,'index'),kl(n,'fpln'),kl(n,'fix'); dv=(np.array(r[1]['pos'])-i[1]['pos']); j=next(q for q,x in enumerate(G.d['nodes']) if x['name']==m[0]); src=G.d['nodes'][j]
        x=G.node(m[0]+'_NR',G.par.get(j),mesh=src['mesh'],translation=(np.array(src.get('translation',(0,0,0)))+dv).tolist()); mp=dict(m[1],args=['button',f'laminar/B747/fms{n}/func_key/navrad','NAV RAD'],pos=(np.array(m[1]['pos'])+dv).tolist()); G.clicks.append((G.d['nodes'][x]['name'],mp))
    # ekranet: qendra (x,y,z), gjerësi, vektori "lart"
    def ekran(name,c,w,up,mat,uv=(0,0,1,1),lift=.0012,prerje=0):
        c=np.array(c,float); up=np.array(up,float); X=np.array([w/2,0,0]); n=np.cross(up,[1.,0,0]); n/=np.linalg.norm(n)   # x+ = majtas i pilotit
        n=n if n[1]*1+(-n[2])>0 else -n; c=c+n*lift; u0,v0,u1,v1=uv
        P=np.array([c+X+up,c-X+up,c-X-up,c+X-up]); UV=np.array([[u0,v0],[u1,v0],[u1,v1],[u0,v1]]); I=np.array([0,1,2,0,2,3])
        if prerje:   # këndi poshtë-djathtas i prerë (rrotulla BARO e ISFD-së)
            mix=lambda A,a,b: A[a]+(A[b]-A[a])*prerje
            P,UV=[np.array([A[0],A[1],mix(A,2,1),mix(A,2,3),A[3]]) for A in(P,UV)]; I=np.array([0,1,2,0,2,3,0,3,4])
        if np.dot(np.cross(P[1]-P[0],P[2]-P[0]),n)<0: I=I[::-1].copy()
        G.node(name,None,mesh=G.addmesh(name,P,np.tile(n,(len(P),1)),UV,I,mat))
    scr=lambda n: G.mat(n,dict(emissiveFactor=[1000.]*3,pbrMetallicRoughness=dict(baseColorFactor=[0,0,0,1],roughnessFactor=.6,metallicFactor=1)))
    E={'SCREEN_PFD1':(.529,2.945,26.921),'SCREEN_PFD2':(-.525,2.945,26.921),'SCREEN_ND1':(.321,2.945,26.921),'SCREEN_ND2':(-.317,2.945,26.921),'SCREEN_EICAS1':(.002,2.939,26.921)}
    for n,c in E.items(): ekran(n,c,.180,(0,.0838,.0338),scr(n))
    ekran('SCREEN_EICAS2',(.002,2.792,26.78),.180,(0,.0233,.087),scr('SCREEN_EICAS2'))
    ekran('SCREEN_CDU1',(.195,2.793,26.805),.114,(0,.0122,.0458),scr('SCREEN_CDU1')); ekran('SCREEN_CDU2',(-.191,2.793,26.805),.114,(0,.0122,.0458),scr('SCREEN_CDU2'))
    ekran('SCREEN_CDU3',(.002,2.698,26.22),.114,(0,0,.0475),scr('SCREEN_CDU3')); ekran('SCREEN_ISFD',(.1616,2.93755,26.9216),.0592,(0,.0274,.0111),scr('SCREEN_ISFD'),prerje=.27)
    L=json.load(open(f'{ROOT}/skripte/lcd.json')); W,H=L['size']
    for n,(c,w,up,(x,y,ww,hh)) in L['dritare'].items(): ekran('LCD_'+n,c,w,up,scr('SCREEN_LCD'),(x/W,y/H,(x+ww)/W,(y+hh)/H),.0008)
    # tableti: katrori i ekranit nga vetë modeli (C,B,A,D = lart-majtas, lart-djathtas, poshtë-djathtas, poshtë-majtas)
    q=np.array([[.9409,2.8706,-5.4166],[.8598,2.8896,-5.2049],[.7474,2.7645,-5.2367],[.8286,2.7455,-5.4484]])+(.02,.39048,31.58943); nn=np.array([-.665,.677,-.315]); q=q.mean(0)+(q-q.mean(0))*.985+nn*.0012
    I=np.array([0,1,2,0,2,3]); I=I if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),nn)>0 else I[::-1].copy()
    G.node('SCREEN_EFB',None,mesh=G.addmesh('SCREEN_EFB',q,np.tile(nn/np.linalg.norm(nn),(4,1)),np.array([[0,0],[1,0],[1,1],[0,1.]]),I,scr('SCREEN_EFB')))
    # prekja: loja s'ia çon miun ekranit SCREEN_EFB, ndaj mbi të rri një rrjetë 24x18 zonash të padukshme (kodi te sjellja.py, leximi te B744_EFB.js)
    qp=q+nn*.0015; cn=nn/np.linalg.norm(nn); pk=lambda a,b: qp[0]+(qp[1]-qp[0])*a+(qp[3]-qp[0])*b
    for r in range(18):
        for k in range(24):
            P=np.array([pk(k/24,r/18),pk((k+1)/24,r/18),pk((k+1)/24,(r+1)/18),pk(k/24,(r+1)/18)]); nm=f'EFBT_{r*24+k:03d}'
            G.node(nm,None,mesh=G.addmesh(nm,P,np.tile(cn,(4,1)),np.array([[0,0],[1,0],[1,1],[0,1.]]),I,cm))
    # kamera e pilotit etj. përcaktohet te cameras.cfg
    dp={}
    for d,g in G.dynpos:
        def pts(g):
            n=G.d['nodes'][g]; r=[]
            if 'mesh' in n:
                a=G.d['accessors'][G.d['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION']]; r.append(G.world(g,[(np.array(a['min'])+a['max'])/2]))
            for k in n.get('children',[]): r+=pts(k)
            return r
        r=[p for p in pts(g)]
        if r and not G.d['nodes'][g]['name'].startswith('KLIK'): dp.setdefault(d,[]).append(np.mean(r,0).tolist())
    from detaje_kabine import shto
    shto(G.d)
    from ekrane_shtese import shto_ekrane
    shto_ekrane(G.d)
    G.finish(f'{MOD}/B744_Interior.gltf')
    from fshireset import shto as shto_fshirese; shto_fshirese('B744_Interior')
    json.dump(dict(ranges=G.ranges,clicks=G.clicks,lit=G.litnodes,vis=[v for v in G.visnodes if VISOK.search(v[1][3])],dyn=dp),open(f'{ROOT}/skripte/int.json','w'),indent=0)
    print('tris',G.tris,'nyje',len(G.d['nodes']),'mat',len(G.d['materials']),'anim',len(G.ranges),'klik',len(G.clicks),'lit',len(G.litnodes),'vis',len(G.visnodes))
