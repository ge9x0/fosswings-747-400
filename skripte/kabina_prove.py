"""Pamje prove e materialeve të glTF me Cycles CPU dhe ekranet nga prova/."""
import subprocess, sys
if subprocess.run(['pgrep','-f','FlightSimulator2024.exe'],capture_output=True).stdout:
    raise SystemExit('MSFS është hapur')
from pathlib import Path
import bpy, mathutils, math, json
root = Path(__file__).resolve().parents[1]
src = root/'projekti/PackageSources/SimObjects/Airplanes/FossWings_B744/model/B744_Interior.gltf'
out = root/'pamje'
model = json.loads(src.read_text())
details = {m['name']:m.get('extensions',{}).get('ASOBO_material_detail_map') for m in model['materials']}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
s=bpy.context.scene
s.frame_set(0)
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=12
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.render.resolution_x=1440
s.render.resolution_y=900
s.render.resolution_percentage=100
s.render.filepath=str(out/'kabina_prove.png')
def vec(x,y,z):
    return mathutils.Vector((x,-z,y))
def obj(data, pos):
    o=bpy.data.objects.new(data.name,data)
    s.collection.objects.link(o)
    o.location=vec(*pos)
    return o
def aim(o,p):
    o.rotation_euler=(vec(*p)-o.location).to_track_quat('-Z','Y').to_euler()
screens={'SCREEN_PFD1':'ekr_PFD.png','SCREEN_ND1':'ekr_MFD.png','SCREEN_EICAS1':'eng_siper.png',
         'SCREEN_CDU1':'cdu_ident.png','SCREEN_CDU2':'cdu_prog2.png','SCREEN_EICAS2':'eng_poshte.png'}
for o in bpy.data.objects:
    if o.type=="MESH" and any(m and m.name.startswith(("KLIKO","Cockpit_Yoke")) for m in o.data.materials):
        o.hide_render=True
for mat in bpy.data.materials:
    if not mat.use_nodes: continue
    tree=mat.node_tree
    bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not bs: continue
    bs.inputs['Emission Strength'].default_value=0
    if mat.name in screens:
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(out/screens[mat.name]))
        tree.links.new(tex.outputs[0],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=1.5
    cfg=details.get(mat.name)
    if not cfg: continue
    # Blender nuk lexon shtesën ASOBO. Përdorim po të njëjtin UVScale dhe intensitet.
    detail=cfg['detailNormalTexture']
    uri=model['images'][model['textures'][detail['index']]['source']]['uri']
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(src.parent/uri),check_existing=True)
    tex.image.colorspace_settings.name='Non-Color'
    scale=tree.nodes.new('ShaderNodeVectorMath')
    scale.operation='SCALE'
    scale.inputs['Scale'].default_value=cfg['UVScale']
    uv=tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(uv.outputs['UV'],scale.inputs[0])
    tree.links.new(scale.outputs[0],tex.inputs[0])
    # Kthejmë Y DirectX në OpenGL në shader.
    flip=tree.nodes.new('ShaderNodeVectorMath')
    flip.operation='MULTIPLY_ADD'
    flip.inputs[1].default_value=(1,-1,1)
    flip.inputs[2].default_value=(0,1,0)
    tree.links.new(tex.outputs[0],flip.inputs[0])
    norm=tree.nodes.new('ShaderNodeNormalMap')
    norm.inputs['Strength'].default_value=detail['scale']
    tree.links.new(flip.outputs[0],norm.inputs['Color'])
    socket=bs.inputs['Normal']
    if socket.is_linked:
        delta=tree.nodes.new('ShaderNodeVectorMath')
        delta.operation='SUBTRACT'
        geom=tree.nodes.new('ShaderNodeNewGeometry')
        tree.links.new(norm.outputs[0],delta.inputs[0])
        tree.links.new(geom.outputs['Normal'],delta.inputs[1])
        add=tree.nodes.new('ShaderNodeVectorMath')
        add.operation='ADD'
        tree.links.new(socket.links[0].from_socket,add.inputs[0])
        tree.links.new(delta.outputs[0],add.inputs[1])
        tree.links.new(add.outputs[0],socket)
    else:
        tree.links.new(norm.outputs[0],socket)
s.world=bpy.data.worlds.new('Dita')
s.world.color=(.55,.65,.82)
for pos,energy in [((.85,3.54,26.35),12), ((-.48,3.45,26.25),8)]:
    light=bpy.data.lights.new('Fill','AREA')
    light.energy=energy
    light.size=.65
    aim(obj(light,pos),(.28,2.95,26.9))
cam=bpy.data.cameras.new('Panel')
cam.angle=math.radians(58)
cam.clip_start=.01
s.camera=obj(cam,(.30,3.38,26.24))
aim(s.camera,(.29,2.96,26.91))
bpy.ops.render.render(write_still=True)
