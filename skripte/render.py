import subprocess as _sp
if _sp.run(['pgrep','-f','FlightSimulator2024.exe'],capture_output=True).stdout: raise SystemExit('MSFS është hapur: renderimi do të mbushte RAM-in')
import bpy,sys,json,math; from mathutils import Vector
a=json.loads(sys.argv[sys.argv.index('--')+1]); bpy.ops.wm.read_factory_settings(use_empty=True)
for f in a['gltf']: bpy.ops.import_scene.gltf(filepath=f)
for o in list(bpy.data.objects):
    if a.get('fshih') and o.name.startswith(tuple(a['fshih'])): bpy.data.objects.remove(o)
for m in bpy.data.materials:
    for n in (m.node_tree.nodes if a.get('pa_drite') is not None and m.use_nodes else ()):
        if n.type=='BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value=a['pa_drite']
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples=16
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=a.get('amb',.8)
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.data.energy=a.get('sun',3); s.rotation_euler=(.7,.3,.6); sc.collection.objects.link(s)
for im in bpy.data.images:
    if max(im.size)>2048: im.scale(2048,2048*im.size[1]//im.size[0])
c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.clip_start=.02; c.data.clip_end=2000
sc.render.resolution_x,sc.render.resolution_y=a.get('res',[1500,850]); sc.view_settings.view_transform='Standard'
# koordinata glTF (x majtas,y lart,z para) -> Blender (x,-z,y)
G=lambda p:Vector((p[0],-p[2],p[1]))
for n,(p,t,f) in a['cams'].items():
    c.location=G(p); c.rotation_euler=(G(t)-G(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=f; sc.render.filepath=a['out']+n+'.png'; bpy.ops.render.render(write_still=True)
