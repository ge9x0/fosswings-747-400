"""Blender: blender -b -P decimo.py -- hyrja.npz dalja.npz raporti   (P,N,U,I) -> e njëjta me më pak trekëndësha"""
import bpy,sys,numpy as np
a,b,r=sys.argv[sys.argv.index('--')+1:]; d=np.load(a); P,U,I=d['P'],d['U'],d['I'].reshape(-1,3)
q,inv=np.unique(np.round(P,5),axis=0,return_inverse=True); inv=inv.reshape(-1); F=inv[I]
ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]); I,F=I[ok],F[ok]
m=bpy.data.meshes.new('m'); m.from_pydata(q.tolist(),[],F.tolist()); uv=m.uv_layers.new(name='u')
if len(m.loops)==I.size: uv.data.foreach_set('uv',U[I.reshape(-1)].astype(np.float32).ravel())
o=bpy.data.objects.new('o',m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o
k=o.modifiers.new('d','DECIMATE'); k.ratio=float(r); k.use_collapse_triangulate=True
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.shade_smooth() if hasattr(e,'shade_smooth') else None
try: e.set_sharp_from_angle(angle=.7)
except Exception as x: print('kend',x)
e.calc_loop_triangles(); n=len(e.loops); v=np.zeros(n,int); e.loops.foreach_get('vertex_index',v)
co=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',co); co=co.reshape(-1,3)
uu=np.zeros(n*2,np.float32); e.uv_layers[0].data.foreach_get('uv',uu); nn=np.zeros(n*3); e.corner_normals.foreach_get('vector',nn.astype(np.float32)) if 0 else None
nn=np.array([c.vector[:] for c in e.corner_normals])
t=np.zeros(len(e.loop_triangles)*3,int); e.loop_triangles.foreach_get('loops',t)
A=np.c_[co[v],nn,uu.reshape(-1,2)].round(5); A,i=np.unique(A,axis=0,return_inverse=True)
np.savez(b,P=A[:,:3],N=A[:,3:6],U=A[:,6:],I=i.reshape(-1)[t]); print('DECIMO',len(F),len(t)//3)
