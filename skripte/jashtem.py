import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from perbashket import *; from obj8 import Obj; import gltf,teksturat,json,numpy as np
from concurrent.futures import ProcessPoolExecutor
A=acf_objs(); LIST=[A[i] for i in list(range(44,60))+list(range(62,72))]; KABINA=['747_cabin/Cabin_Main.obj','747_cabin/Cabin_Seats.obj']   # muret dhe sediljet që duken nga dritaret
SIZE={'Exterior_Fuselage_Paint':8192,'Cabin_Main':2048,'Cabin_Main_v2':2048,'Cabin_Seats':2048}
def size(b): return SIZE.get(b,2048 if re.search(r'_I$|sticker|detail_2|Windshield|Glass|door|pylon',b) else 4096)
FIX={'laminar/B747/engines/type':1}
def static(d):
    if 'vibration' in d or 'pack_ctrl' in d or 'outflow' in d or 'apu_inlet' in d or 'AoA_angle' in d: return 0.
    if re.search(r'custom_slider|door_open_ratio',d): return 0.   # dyert i bën dyert.py
    return None
EXT={r'tire_steer_actual_deg\[0\]':(-70,70),r'tire_steer_actual_deg\[[12]\]':(-13,13),r'eagle_claw_angle_deg\[[12]\]':(-12,8),r'eagle_claw_angle_deg\[[34]\]':(-12,58),'engine_rotation|tire_rotation':(0,360)}
def zgjero(o):
    for n in o.nodes[1:]:
        for k,(lo,hi) in EXT.items():
            if n.dref and re.search(k,n.dref) and n.kind=='R' and len(n.keys)>=2:
                (a,x),(b,y)=n.keys[0],n.keys[-1]; g=(y-x)/(b-a); g=round(g) if abs(g-round(g))<.01 else g; n.keys=[(lo,x+g*(lo-a)),(hi,x+g*(hi-a))]
def load(f):
    o=Obj(U+'objects/'+f,OFF,dref_fix=FIX); zgjero(o); return o
def tx(f):
    o=load(f); d=os.path.dirname(U+'objects/'+f); b=os.path.splitext(os.path.basename(o.tex.get('TEXTURE','x')))[0]
    if f not in KABINA: o.tex.pop('TEXTURE_LIT',None)
    return f,teksturat.konverto(d,o,TEX,size(b))
if __name__=='__main__':
    os.nice(10); todo={}
    for f in LIST:
        t=load(f).tex.get('TEXTURE'); todo.setdefault(t,f)
    with ProcessPoolExecutor(4) as ex: T=dict(ex.map(tx,todo.values()))
    G=gltf.Gltf(); T={os.path.basename(load(f).tex['TEXTURE']):t for f,t in T.items()}
    for f in LIST:
        o=load(f); b=os.path.splitext(os.path.basename(f))[0]; t=T[os.path.basename(o.tex['TEXTURE'])]
        glass='BLEND_GLASS' in o.flags; dec='ticker' in b
        nm=os.path.splitext(os.path.basename(o.tex['TEXTURE']))[0]+('_NC' if 'ATTR_no_cull' in o.flags else '')
        fn=lambda o,k,c,P,Uv: (mk(G,nm,t,glass,dec,nocull='ATTR_no_cull' in o.flags),None)
        G.add(o,b.replace(' ','_'),fn,static)
        print(f"{b:28s} {t['alpha']} soft {t['soft']:.3f} hole {t['hole']:.3f}")
    # dritat e majave: nyje bosh te xhami i majës, që të lëvizin me përkuljen e krahut
    for nm,g in(('LIGHT_TIP_R','Exterior_Glass_M_2'),('LIGHT_TIP_L','Exterior_Glass_M_3')):
        i=next(q for q,x in enumerate(G.d['nodes']) if x['name']==g); a=G.d['accessors'][G.d['meshes'][G.d['nodes'][i]['mesh']]['primitives'][0]['attributes']['POSITION']]
        c=(np.array(a['min'])+a['max'])/2; w=G.world(i,[c]); assert (w[0]<0)==(nm[-1]=='R'),(nm,w); G.node(nm,G.par[i],translation=c.tolist())
    # xhamat: burimi është gri 43 % i errët; në MSFS e mbulonin kabinën
    for x in G.d['materials']:
        if x['name'] in('Exterior_Glass','Exterior_Glass2'): x['pbrMetallicRoughness']['baseColorFactor']=[.45,.5,.52,.2]
    from detaje_kabine import shto_jashte
    shto_jashte(G.d)
    # dritaret e katit të sipërm: konturi merret nga vetë xhamat e modelit
    from dritare_lart import bej as dritare_lart
    PX,IX=[],[]; nb=0; B0=bytes(G.bin)
    for i,x in enumerate(G.d['nodes']):
        if x['name'].startswith('Exterior_Glass2') and 'mesh' in x:
            for q in G.d['meshes'][x['mesh']]['primitives']:
                rd=lambda k,t,w: np.frombuffer(B0,t,G.d['accessors'][k]['count']*w,G.d['bufferViews'][G.d['accessors'][k]['bufferView']].get('byteOffset',0)).reshape(-1,w)
                v=rd(q['attributes']['POSITION'],np.float32,3); PX.append(np.array([G.world(i,[y]) for y in v])); IX.append(rd(q['indices'],np.uint32,1).ravel()+nb); nb+=len(v)
    assert dritare_lart(G,np.concatenate(PX),np.concatenate(IX))==36
    # kabina e pasagjerëve: krejt e jona (kabina_pax.py). Dyert presin murin e saj, ndaj ajo shtohet para tyre.
    import kabina_pax,dyert; from dyert import Dyert; D=Dyert(G); trup=np.concatenate([f['T'][:,:,:3] for f in D.lexo(('Exterior_Fuselage','Exterior_door'))]).astype(float)
    kabina_pax.bej(G,trup,np.concatenate(PX),np.concatenate(IX),TEX,ri=None if '--pax' in sys.argv or not os.path.exists(f'{TEX}/CABIN_SHELL_EMIS.png') else [])
    dyert.DEP['P']=.14; Dyert(G).bej()
    json.dump([n for n,_ in G.litnodes],open(f'{ROOT}/skripte/ext_lit.json','w'))
    G.finish(f'{MOD}/B744_Exterior.gltf')
    from fshireset import shto as shto_fshirese; shto_fshirese('B744_Exterior')
    from pastro import pastro; print('rrjeta jetime të hequra',pastro(f'{MOD}/B744_Exterior.gltf'))
    json.dump(G.ranges,open(f'{ROOT}/skripte/ext_ranges.json','w'),indent=1)
    print('tris',G.tris,'nyje',len(G.d['nodes']),'mesh',len(G.d['meshes']),'mat',len(G.d['materials']),'anim',len(G.ranges)); print(G.ranges)
