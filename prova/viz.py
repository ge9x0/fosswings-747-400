"""python3 prova/viz.py <gltf> <dal.png> x,y,z tx,ty,tz [fov] [emis] [dritë] [amb] [regex përjashtim] [anim=v,...] — pamje e shpejtë pa Blender (glTF: x majtas, y lart, z para)"""
import sys,json,re,subprocess,os,numpy as np; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
CT={5126:np.float32,5123:np.uint16,5125:np.uint32}
def Rq(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pamje(gl,dal,cam,tgt,fov=65,emis=0,drite=1.2,amb=.55,jo=None,anim={},W=1600,H=900,txmax=2048,vetem=None):
    T=os.environ.get('B744_TMP','/tmp')+'/tmp'; g=json.load(open(gl)); D=os.path.dirname(gl); B=np.memmap(os.path.join(D,g['buffers'][0]['uri']) if 'uri' in g['buffers'][0] else gl[:-5]+'.bin',np.uint8,'r'); N=g['nodes']
    def acc(i):
        a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; k=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); d=CT[a['componentType']]; return np.frombuffer(B[o:o+a['count']*k*np.dtype(d).itemsize].tobytes(),d).reshape(-1,k)
    ov={}
    for an in g.get('animations',[]):
        if an['name'] in anim:
            for c in an['channels']:
                s=an['samplers'][c['sampler']]; t=acc(s['input'])[:,0]; v=acc(s['output']); q=np.array([np.interp(anim[an['name']]*100/24,t,v[:,k]) for k in range(v.shape[1])]); ov[(c['target']['node'],c['target']['path'])]=q/np.linalg.norm(q) if len(q)==4 else q
    TX=[];tk={}
    def tex(i):
        if i is None: return -1
        u=g['images'][g['textures'][i['index']]['source']]['uri']
        if u not in tk:
            im=Image.open(os.path.join(D,u)).convert('RGBA'); im=im.resize((min(im.width,txmax),min(im.height,txmax))) if max(im.size)>txmax else im; tk[u]=len(TX); TX.append(np.asarray(im))
        return tk[u]
    Ml=[]
    use=set(); VV=[];MI=[]
    cam=np.array(cam,float);tgt=np.array(tgt,float); f=tgt-cam; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,f)
    def ec(i,M):
        n=N[i]; m=np.eye(4); m[:3,:3]=Rq(ov.get((i,'rotation'),n.get('rotation',(0,0,0,1))))*np.array(ov.get((i,'scale'),n.get('scale',(1,1,1)))); m[:3,3]=ov.get((i,'translation'),n.get('translation',(0,0,0))); M=M@m
        if 'mesh' in n and not(jo and re.search(jo,n['name'])) and (not vetem or re.search(vetem,n['name'])):
            for p in g['meshes'][n['mesh']]['primitives']:
                A=p['attributes']; P=acc(A['POSITION'])@M[:3,:3].T+M[:3,3]; I=acc(p['indices']).ravel().astype(np.int64); z=(P-cam)@f
                if z.max()<.03: continue
                Q=acc(A['NORMAL'])[:,:3]@M[:3,:3].T; U=acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(P),2)); a=np.hstack([P,Q,U]).astype(np.float32)[I].reshape(-1,3,8); a=a[z[I].reshape(-1,3).max(1)>.03]; VV.append(a); MI.append(np.full(len(a),p['material'],np.int32)); use.add(p['material'])
        for c in n.get('children',[]): ec(c,M)
    for i in g['scenes'][0]['nodes']: ec(i,np.eye(4))
    mm=[]
    for i,m in enumerate(g['materials']):
        b=m.get('pbrMetallicRoughness',{}); x=i in use; rec=np.zeros(1,np.dtype([('i','<i4',5),('f','<f4',7)])); ef=np.array(m.get('emissiveFactor',[0,0,0]),float); ef=ef/120 if ef.max()>2 else ef*(ef.max()>0)
        rec['i']=[tex(b.get('baseColorTexture')) if x else -1,tex(m.get('emissiveTexture')) if x else -1,tex(m.get('occlusionTexture')) if x else -1,m.get('alphaMode')in('MASK','BLEND'),bool(m.get('doubleSided'))]; rec['f']=[*b.get('baseColorFactor',[1,1,1,1])[:3],*ef,b.get('roughnessFactor',1)]; mm.append(rec.tobytes())
    V=np.concatenate(VV);MI=np.concatenate(MI); l=np.array([.35,.8,.45]); l/=np.linalg.norm(l); W2,H2=W*2,H*2
    # radha e trekëndëshave: glTF CCW nga jashtë; vizatuesi me y poshtë e kthen
    with open(T+'/viz.bin','wb') as o:
        o.write(np.array([len(V),len(TX),len(mm)],np.int32).tobytes()); o.write(np.array([*cam,*r,*u,*f,1/np.tan(np.radians(fov/2)),0,0,0],np.float32).tobytes()); o.write(np.array([W2,H2],np.int32).tobytes()); o.write(np.array([*l,drite,amb,emis,0,0],np.float32).tobytes())
        for t in TX: o.write(np.array([t.shape[1],t.shape[0]],np.int32).tobytes()); o.write(t.tobytes())
        for m in mm: o.write(m)
        o.write(V.tobytes()); o.write(MI.tobytes())
    if not os.path.exists(T+'/viz'): subprocess.run(['g++','-O3','-march=native','-ffast-math','-o',T+'/viz',os.path.dirname(os.path.abspath(__file__))+'/viz.cpp'],check=True)
    subprocess.run([T+'/viz',T+'/viz.bin',T+'/viz.ppm'],check=True); Image.open(T+'/viz.ppm').save(dal); os.remove(T+'/viz.bin'); return len(V)
if __name__=='__main__':
    a=sys.argv[1:]; v=lambda s:[float(x) for x in s.split(',')]; k=dict(q.split('=') for q in a[8].split(',')) if len(a)>8 and a[8] else {}
    print('trekëndësha',pamje(a[0],a[1],v(a[2]),v(a[3]),*(float(x) for x in a[4:7] or [65]),jo=a[7] if len(a)>7 and a[7] else None,anim={x:float(y) for x,y in k.items()}))
