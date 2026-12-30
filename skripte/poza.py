"""poza.py hyrja.gltf dalja.gltf ranges.json '{"regex":vlera}' : ngrin animacionet reale të glTF në një pozë (test i skedarit final)."""
import json,sys,re,numpy as np,shutil,os
sys.path.insert(0,os.path.dirname(__file__)); from gltf import slug,DUR
def poza(src,dst,ranges,vals):
    d=json.load(open(src)); b=open(src.replace('.gltf','.bin'),'rb').read(); R={slug(k):(k,v) for k,v in json.load(open(ranges)).items()}
    def acc(i): 
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(b,np.float32,a['count']*n,v['byteOffset']).reshape(-1,n)
    for an in d.pop('animations',[]):
        dref,(lo,hi)=R[an['name']]; v=0.
        for k,x in vals.items():
            if re.search(k,dref): v=x
        t=(min(max(v,lo),hi)-lo)/((hi-lo) or 1)*DUR
        for c in an['channels']:
            s=an['samplers'][c['sampler']]; T=acc(s['input'])[:,0]; O=acc(s['output']); i=int(np.clip(np.searchsorted(T,t)-1,0,len(T)-2)); f=np.clip((t-T[i])/(T[i+1]-T[i]),0,1)
            q=O[i]*(1-f)+O[i+1]*f; q=q/np.linalg.norm(q) if len(q)==4 else q
            d['nodes'][c['target']['node']][c['target']['path']]=q.tolist()
    d['buffers'][0]['uri']=os.path.relpath(src.replace('.gltf','.bin'),os.path.dirname(dst))
    for im in d.get('images',[]): im['uri']=os.path.relpath(os.path.join(os.path.dirname(src),im['uri']),os.path.dirname(dst))
    d['extensionsUsed']=[]; json.dump(d,open(dst,'w'))
if __name__=='__main__': poza(sys.argv[1],sys.argv[2],sys.argv[3],json.loads(sys.argv[4]))
