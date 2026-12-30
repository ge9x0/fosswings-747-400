"""blender -b -P kabina_render.py -- model.gltf dalja.png fov  px py pz  tx ty tz  (glTF m)"""
import subprocess as _sp
if _sp.run(['pgrep','-f','FlightSimulator2024.exe'],capture_output=True).stdout: raise SystemExit('MSFS është hapur: renderimi do të mbushte RAM-in')
import bpy,sys,mathutils as mu
a=sys.argv[sys.argv.index('--')+1:]; f=[float(x) for x in a[2:]]; g=lambda v:mu.Vector((v[0],-v[2],v[1]))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0],bone_heuristic='BLENDER') if 0 else bpy.ops.import_scene.gltf(filepath=a[0])
s=bpy.context.scene
for m in bpy.data.materials:
    if m.name.startswith('KLIKO'):
        for o in bpy.data.objects:
            if o.type=='MESH' and m.name in o.data.materials: o.hide_render=True
    elif m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':
                n.inputs['Emission Strength'].default_value=0
                if m.name.startswith('SCREEN'): n.inputs['Emission Strength'].default_value=1; [m.node_tree.links.remove(l) for l in n.inputs['Emission Color'].links]; n.inputs['Emission Color'].default_value=(0,.15,.4,1)
s.frame_set(0); w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.9,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.2
c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; import math; c.angle=math.radians(f[0]); c.clip_start=.01; o.location=g(f[1:4]); o.rotation_euler=(g(f[4:7])-o.location).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('l','POINT'); l.energy=25; lo=bpy.data.objects.new('l',l); lo.location=g((0,3.9,25.6)); s.collection.objects.link(lo)
s.render.engine='BLENDER_EEVEE_NEXT'; s.eevee.taa_render_samples=24; s.render.resolution_x=1500; s.render.resolution_y=940; s.render.filepath=a[1]; bpy.ops.render.render(write_still=True)
