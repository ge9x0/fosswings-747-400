"""747-400F: trupi 74F (kuvertë e sipërme e shkurtër, dera e hundës dhe dera anësore) me krahët, bishtin, rrotat dhe motorët e modelit tonë.
Shkruan FossWings_B744F/model/B744F_Exterior.gltf, skripte/f_ranges.json dhe skripte/f_lit.json. Teksturat shkojnë te texture/ e avionit bazë."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from perbashket import *; import perbashket,gltf,teksturat,json,numpy as np,jashtem
from obj8 import Obj; from concurrent.futures import ProcessPoolExecutor
CARGO='/mnt/ssd2/b744-burime/cargo/747-400/objects/'; MODF=os.path.dirname(SIM)+'/FossWings_B744F/model'
A=acf_objs(); TONAT=[A[i] for i in list(range(53,59))+list(range(62,72))]
E74=['74F_exterior/'+x+'.obj' for x in('Exterior_Fuselage','Exterior_Fuselage_NEW','Exterior_window','Exterior_Bulk_cargo')]
B74=['74F_interior/'+x+'.obj' for x in('Cargo_cabin','Cargo_cabin_upper_wall','Cargo_cabin_upper_walls','Cargo_cabin_upper_floor','Cargo_cabin_upper_roof','Cargo_cabin_seat','Cargo_cabin_front')]
FIKSE=('vibration','pack_ctrl','outflow','apu_inlet','AoA_angle','wiper','toggle_switch')
def static(d):
    if any(x in d for x in FIKSE): return 0.
    m=re.search(r'custom_slider_ratio\[(\d+)\]',d)
    if m and int(m[1]) not in(0,6,7,8,9,10,11): return 0.
    return None
def load(f):
    if f in E74+B74: o=Obj(CARGO+f,OFF)
    else: o=Obj(U+'objects/'+f,OFF,dref_fix=jashtem.FIX)
    jashtem.zgjero(o); return o
def dos(f): return os.path.dirname((CARGO if f in E74+B74 else U+'objects/')+f)
def tx(f):
    o=load(f); b=os.path.splitext(os.path.basename(o.tex['TEXTURE']))[0]
    if f not in B74: o.tex.pop('TEXTURE_LIT',None)
    for k in('TEXTURE_NORMAL','TEXTURE_LIT'):   # disa skedarë të përmendur nuk ekzistojnë në paketë
        if k in o.tex:
            try: teksturat.real(dos(f),o.tex[k])
            except FileNotFoundError: o.tex.pop(k)
    return f,teksturat.konverto(dos(f),o,TEX,2048 if f in B74 or b=='Exterior_Bulk_cargo' else jashtem.size(b))
if __name__=='__main__':
    os.nice(10); os.makedirs(MODF,exist_ok=True); L=TONAT+E74+B74
    with ProcessPoolExecutor(4) as ex: T=dict(ex.map(tx,L))
    G=gltf.Gltf()
    for f in L:
        o=load(f); b=os.path.splitext(os.path.basename(f))[0]; t=T[f]; glass='BLEND_GLASS' in o.flags; nc='ATTR_no_cull' in o.flags
        nm=os.path.splitext(os.path.basename(o.tex['TEXTURE']))[0]+('_NC' if nc else ''); pre=('F74_' if f in E74+B74 else '')+b.replace(' ','_')
        if f in B74:
            def fn(o,k,c,P,Uv,nm=nm,t=t):
                m=mk(G,'F74_'+nm,t,nocull=True,emis='EMIS' in t,alpha='MASK' if t['alpha']!='OPAQUE' else 'OPAQUE'); return m,None
        else:
            def fn(o,k,c,P,Uv,nm=nm,t=t,glass=glass,nc=nc,b=b,f=f): return mk(G,('F74_' if f in E74 else '')+nm,t,glass,'ticker' in b,nocull=nc),None
        G.add(o,pre,fn,static,prune=lambda n:'wiper_angle' in (n.dref or '')); print(f'{pre:32s} {t["alpha"]} soft {t["soft"]:.3f}')
    for nm,g in(('LIGHT_TIP_R','Exterior_Glass_M_2'),('LIGHT_TIP_L','Exterior_Glass_M_3')):
        i=next(q for q,x in enumerate(G.d['nodes']) if x['name']==g); a=G.d['accessors'][G.d['meshes'][G.d['nodes'][i]['mesh']]['primitives'][0]['attributes']['POSITION']]
        c=(np.array(a['min'])+a['max'])/2; w=G.world(i,[c]); assert (w[0]<0)==(nm[-1]=='R'),(nm,w); G.node(nm,G.par[i],translation=c.tolist())
    for x in G.d['materials']:
        if x['name'] in('Exterior_Glass','F74_Exterior_window'): x['pbrMetallicRoughness']['baseColorFactor']=[.35,.38,.4,.5]
    json.dump([n for n,_ in G.litnodes],open(f'{ROOT}/skripte/f_lit.json','w'))
    G.finish(f'{MODF}/B744F_Exterior.gltf')
    from fshireset import shto as shto_fshirese; shto_fshirese('../../FossWings_B744F/model/B744F_Exterior')   # fshirëset tona, si te versioni me pasagjerë
    json.dump(G.ranges,open(f'{ROOT}/skripte/f_ranges.json','w'),indent=1)
    print('tris',G.tris,'nyje',len(G.d['nodes']),'mat',len(G.d['materials']),'anim',len(G.ranges))
