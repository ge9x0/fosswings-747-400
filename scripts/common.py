"""Shared paths and helpers."""
import os,re,glob,sys
ROOT=os.path.expanduser('~/Projects/fosswings-747-400'); U=glob.glob('/mnt/ssd2/b744-burime/ultimate/*/')[0]
SIM=f'{ROOT}/project/PackageSources/SimObjects/Airplanes/FossWings_B744'; TEX=f'{SIM}/texture'; MOD=f'{SIM}/model'
for d in(TEX,MOD): os.makedirs(d,exist_ok=True)
CGZ=104.110000610*.3048; OFF=(0,.6*.3048,-CGZ)   # origjina = CG e X-Plane
def acf_objs():
    r={}
    for l in open(U+'747-400.acf',encoding='latin-1'):
        m=re.match(r'P _obja/(\d+)/_v10_att_file_stl (.*)',l)
        if m: r[int(m[1])]=m[2].strip()
    return r
VEC=dict(roughnessFactor=1,metallicFactor=1,baseColorFactor=[1,1,1,1])
def material(name,t,glass=False,decal=False,emis=0,nocull=False,alpha=None):
    m=dict(pbrMetallicRoughness=dict(VEC),extensions={})
    p=m['pbrMetallicRoughness']; rel=lambda f:'../texture/'+os.path.basename(f)
    return m,p,rel
def mk(G,name,t,glass=False,decal=False,emis=False,nocull=False,alpha=None):
    if name in G.mats: return G.mats[name]
    m,p,rel=material(name,t)
    p['baseColorTexture']={'index':G.tex(rel(t['ALBD']))}
    if 'COMP' in t:
        i=G.tex(rel(t['COMP'])); p['metallicRoughnessTexture']={'index':i}; m['occlusionTexture']={'index':i}
    else: p['metallicFactor']=0; p['roughnessFactor']=.15 if glass else .6
    if 'NORM' in t: m['normalTexture']={'index':G.tex(rel(t['NORM'])),'scale':1}
    if emis and 'EMIS' in t: m['emissiveTexture']={'index':G.tex(rel(t['EMIS']))}; m['emissiveFactor']=[1,1,1]
    a=alpha or ('BLEND' if glass or decal else t['alpha'])
    if a!='OPAQUE': m['alphaMode']=a
    if a=='MASK': m['alphaCutoff']=.5
    if nocull: m['doubleSided']=True
    if decal: m['extensions']['ASOBO_material_draw_order']={'drawOrderOffset':1}
    if not m['extensions']: del m['extensions']
    return G.mat(name,m)
