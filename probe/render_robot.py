import bpy, math, os
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def mat(name,c,metal=0,rough=.35):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    return m
blue=mat('Petrol enamel',(.035,.39,.49),.18,.24)
cream=mat('Ivory ceramic',(.92,.74,.43),.05,.32)
orange=mat('Tangerine',(.95,.21,.035),.12,.28)
dark=mat('Graphite',(.023,.042,.058),.25,.33)
steel=mat('Brushed titanium',(.45,.58,.65),.72,.24)
floor=mat('Studio sand',(.22,.29,.32),0,.6)
def cube(name,loc,dim,m,bevel=.12):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Rounded tooling','BEVEL'); mod.width=bevel; mod.segments=5
        if hasattr(o.data, 'use_auto_smooth'): o.data.use_auto_smooth=True
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def cyl(name,loc,r,d,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.data.materials.append(m)
    mod=o.modifiers.new('Edge fillet','BEVEL'); mod.width=min(.045,d*.2); mod.segments=3
    if hasattr(o.data, 'use_auto_smooth'): o.data.use_auto_smooth=True
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    for p in o.data.polygons:p.use_smooth=True
    return o
def bolt(x,z):
    cyl('Removable screw',(x,-.78,z),.09,.1,steel,(math.pi/2,0,0))
    cube('Screw slot',(x,-.837,z),(.11,.014,.025),dark,.008)
cube('Body',(0,0,1.3),(1.5,1.2,1.45),blue,.22)
cube('Removable chest panel',(0,-.65,1.3),(1.19,.23,.91),cream,.13)
for x in [-.43,.43]:
    for z in [1.02,1.59]:bolt(x,z)
cube('Head',(0,0,2.45),(1.6,1.12,.94),blue,.27)
cube('Face glass',(0,-.55,2.45),(1.23,.15,.63),dark,.16)
for x in [-.29,.29]:
    cube('Eye',(x,-.64,2.5),(.2,.07,.26),cream,.09)
cube('Smile',(0,-.64,2.25),(.31,.055,.065),cream,.025)
for s in [-1,1]:
    cyl('Headphone',(s*.84,0,2.44),.24,.22,orange,(0,math.pi/2,0))
    cube('Arm',(s*1.04,0,1.4),(.39,.56,.91),orange,.14)
    cube('Foot',(s*.44,-.08,.28),(.58,.88,.39),blue,.13)
    cube('Ankle',(s*.44,0,.61),(.31,.38,.48),steel,.08)
cyl('Antenna',(0,0,3.06),.065,.38,steel)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.14,location=(0,0,3.29))
bpy.context.object.data.materials.append(orange)
# Save original model without studio fixtures
os.makedirs('out',exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/robot.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/robot.glb'),export_format='GLB')
cube('Studio floor',(0,0,-.03),(200,200,.1),floor,0)
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,energy,size,color):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color;point(o,(0,0,1.5))
light('Key',(-3,-4,6),850,4,(1,.83,.65))
light('Fill',(4,-2,4),500,3,(.55,.8,1))
light('Rim',(1,4,5),1050,3,(1,.65,.35))
bpy.ops.object.camera_add(location=(4.7,-7.8,4.0));cam=bpy.context.object;point(cam,(0,0,1.65));cam.data.type='ORTHO';cam.data.ortho_scale=4.65
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=96;scene.cycles.use_denoising=False
# Ubuntu Blender 4.0.2 is compiled without OpenImageDenoiser.
# Use more CPU samples and disable both scene and view-layer denoising.
for layer in scene.view_layers:
    if hasattr(layer.cycles, 'use_denoising'): layer.cycles.use_denoising=False
scene.world.color=(.25,.25,.25)
scene.render.resolution_x=640;scene.render.resolution_y=640;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('out/robot.png')
bpy.ops.render.render(write_still=True)
assert os.path.getsize('out/robot.png')>1000
print('BLENDER_RENDER_OK',bpy.app.version_string)
