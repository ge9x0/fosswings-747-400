"""Heq rrjetat që s'i përdor asnjë nyje, bashkë me accessor-ët, bufferView-t dhe bajtet e tyre. fspackagetool rrëzohet ("Failed optimization task") kur mbeten."""
import json,sys
def pastro(p):
    g=json.load(open(p)); b=p[:-5]+'.bin'; B=open(b,'rb').read()
    M=sorted({n['mesh'] for n in g['nodes'] if 'mesh' in n}); hequr=len(g['meshes'])-len(M)
    if not hequr: return 0
    mm={o:i for i,o in enumerate(M)}; g['meshes']=[g['meshes'][i] for i in M]
    for n in g['nodes']:
        if 'mesh' in n: n['mesh']=mm[n['mesh']]
    P=[q for m in g['meshes'] for q in m['primitives']]; assert not any('targets' in q for q in P)
    S=[s for a in g.get('animations',[]) for s in a['samplers']]; K=g.get('skins',[])
    A=sorted({i for q in P for i in[*q['attributes'].values(),*([q['indices']] if 'indices' in q else[])]}|{s[k] for s in S for k in('input','output')}|{k['inverseBindMatrices'] for k in K if 'inverseBindMatrices' in k})
    am={o:i for i,o in enumerate(A)}; g['accessors']=[g['accessors'][i] for i in A]
    for q in P:
        q['attributes']={k:am[v] for k,v in q['attributes'].items()}
        if 'indices' in q: q['indices']=am[q['indices']]
    for s in S:
        for k in('input','output'): s[k]=am[s[k]]
    for k in K:
        if 'inverseBindMatrices' in k: k['inverseBindMatrices']=am[k['inverseBindMatrices']]
    assert not any('sparse' in a for a in g['accessors']) and not any('bufferView' in i for i in g.get('images',[]))
    V=sorted({a['bufferView'] for a in g['accessors']}); vm={o:i for i,o in enumerate(V)}; out=bytearray(); nv=[]
    for i in V:
        v=g['bufferViews'][i]; out+=b'\0'*(-len(out)%4); o=v.get('byteOffset',0); v['byteOffset']=len(out); out+=B[o:o+v['byteLength']]; nv.append(v)
    for a in g['accessors']: a['bufferView']=vm[a['bufferView']]
    g['bufferViews']=nv; out+=b'\0'*(-len(out)%4); g['buffers'][0]['byteLength']=len(out)
    open(b,'wb').write(out); json.dump(g,open(p,'w'),separators=(',',':')); return hequr
if __name__=='__main__':
    for p in sys.argv[1:]: print(p.split('/')[-1],'rrjeta jetime të hequra:',pastro(p))
