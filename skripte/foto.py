"""blender -b -P foto.py -- model.gltf dalja.png fov px py pz tx ty tz ekrani.png : kabina me tabletin e ndezur"""
import bpy,sys,os
a=sys.argv[sys.argv.index('--')+1:]; png=a.pop()
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kabina_render.py')).read()
extra='''
for m in bpy.data.materials:
    if m.name.startswith('SCREEN_EFB'):
        t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(PNG); t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
s.view_settings.view_transform='Standard'
'''
i=src.index('s.frame_set(0)'); sys.argv=sys.argv[:sys.argv.index('--')+1]+a; exec(src[:i]+extra.replace('PNG',repr(png))+src[i:])
