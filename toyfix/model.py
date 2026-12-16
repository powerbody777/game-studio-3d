import bpy, math, os
from mathutils import Vector
from math import pi,sin,cos
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
os.makedirs('out',exist_ok=True)
def material(n,c,metal=0,rough=.34,em=0):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if em:
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
    return m
teal=material('Lagoon enamel',(.025,.40,.43),.22,.25)
ivory=material('Warm porcelain',(.92,.78,.56),.04,.26)
red=material('Persimmon lacquer',(.83,.12,.055),.18,.28)
navy=material('Deep marine rubber',(.018,.04,.065),.08,.43)
gold=material('Satin brass',(.83,.49,.12),.65,.28)
silver=material('Machined steel',(.48,.59,.65),.75,.25)
cyan=material('Aqua light',(.02,.74,.83),.12,.23,.6)
amber=material('Amber indicator',(.95,.42,.035),0,.25,.5)
def finish(o,n,m,b=.04,smooth=True):
    o.name=n;o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
        if hasattr(o.data,'use_auto_smooth'):o.data.use_auto_smooth=True
    if b:
        mod=o.modifiers.new('Machined bevel','BEVEL');mod.width=b;mod.segments=4
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def box(n,loc,size,m,b=.07):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,n,m,b)
def ball(n,loc,size,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc)
    o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,n,m,0)
def cyl(n,loc,r,h,m,rot=(0,0,0),v=64,b=.035):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=h,location=loc,rotation=rot)
    return finish(bpy.context.object,n,m,min(b,h*.22))
def torus(n,loc,r,t,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=12,location=loc,rotation=rot,major_radius=r,minor_radius=t)
    return finish(bpy.context.object,n,m,0)
def group(n,loc):
    o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.location=loc;return o
def attach(o,p):
    bpy.context.view_layer.update();w=o.matrix_world.copy();o.parent=p;o.matrix_world=w
    return o
def label(n,s,loc,size,m,parent=None):
    cu=bpy.data.curves.new(n,'FONT');cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.0008
    o=bpy.data.objects.new(n,cu);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(pi/2,0,0);cu.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
    if parent:attach(bpy.context.object,parent)
    return bpy.context.object
front=(pi/2,0,0)
# Sculpted toy silhouette, arm joints and ceramic shell
box('Torso inner frame',(0,0,1.49),(1.67,1.08,1.43),navy,.24)
box('Torso enamel shell',(0,.13,1.50),(1.85,1.10,1.57),teal,.27)
box('Belly face inset',(0,-.48,1.48),(1.65,.26,1.34),navy,.20)
cyl('Neck swivel',(0,0,2.28),.33,.34,gold)
box('Head shell',(0,0,2.82),(1.96,1.27,1.08),ivory,.33)
box('Visor rim',(0,-.60,2.82),(1.63,.20,.73),teal,.21)
box('Visor glass',(0,-.72,2.82),(1.44,.14,.57),navy,.19)
for s in [-1,1]:
    ball('Eye luminous',(s*.34,-.802,2.87),(.145,.032,.18),cyan)
    ball('Eye glint',(s*.34-.035,-.833,2.93),(.036,.009,.042),ivory)
    ball('Cheek',(s*.57,-.791,2.68),(.071,.018,.035),red)
    cyl('Ear axle',(s*1.00,0,2.80),.28,.20,gold,(0,pi/2,0))
    cyl('Ear enamel',(s*1.12,0,2.80),.23,.17,red,(0,pi/2,0))
    torus('Ear accent',(s*1.22,0,2.80),.14,.022,ivory,(0,pi/2,0))
    ball('Shoulder ball',(s*1.04,0,1.90),(.29,.31,.30),gold)
    box('Upper arm',(s*1.20,0,1.65),(.37,.56,.63),teal,.15)
    cyl('Elbow joint',(s*1.24,0,1.36),.21,.28,silver,(0,pi/2,0))
    box('Gauntlet',(s*1.28,-.02,1.10),(.45,.57,.48),ivory,.17)
    for j in [-1,1]:
        box('Claw finger',(s*1.28+j*.12,-.02,.82),(.12,.31,.21),red,.045)
    cyl('Hip socket',(s*.48,0,.72),.24,.25,navy)
    cyl('Leg piston',(s*.48,0,.52),.17,.29,silver)
    box('Boot',(s*.48,-.13,.25),(.67,.96,.40),teal,.17)
    box('Boot bumper',(s*.48,-.50,.22),(.59,.24,.25),ivory,.07)
    box('Sole',(s*.48,-.12,.07),(.68,.94,.12),navy,.04)
box('Smile',(0,-.797,2.67),(.25,.036,.055),cyan,.025)
cyl('Antenna stem',(0,0,3.51),.065,.36,gold)
ball('Antenna tip',(0,0,3.72),(.15,.15,.15),red)
# Hidden core: exposed after both covers come away
cyl('Core backing',(0,-.64,1.49),.48,.13,gold,front)
torus('Core luminous ring',(0,-.735,1.49),.35,.045,cyan,front)
cyl('Core cap',(0,-.75,1.49),.26,.15,teal,front)
for i in range(12):
    a=2*pi*i/12;o=box('Core cooling fin',(.40*cos(a),-.742,1.49+.40*sin(a)),(.12,.10,.06),silver,.018);o.rotation_euler.y=-a
for s in [-1,1]:
    for j in range(3):
        box('Circuit trace',(s*(.53+j*.055),-.65,1.30+j*.15),(.12,.05,.045),gold,.008)
        ball('Status diode',(s*.69,-.70,1.3+j*.15),(.035,.025,.035),amber)
# Each screw is a transform hierarchy with a threaded shaft and engraved cross
def screw(id,x,y,z):
    p=group('Screw_'+id,(x,y,z))
    attach(cyl('Bolt head',(x,y-.04,z),.115,.095,gold,front,48,.014),p)
    attach(cyl('Bolt shaft',(x,y+.075,z),.048,.18,silver,front,32,.01),p)
    for i in range(4):attach(torus('Thread',(x,y+.013+i*.037,z),.048,.009,silver,front),p)
    for a in [0,pi/2]:
        o=box('Drive cross',(x,y-.094,z),(.132,.012,.030),navy,.006);o.rotation_euler.y=a;attach(o,p)
    return p
def cover(id,loc,dim,m):
    p=group('Cover_'+id,loc)
    attach(box('Shell plate',loc,dim,m,.11),p);return p
# Independent plates and inner module. Name contract shared with Godot.
for id,s in [('A',-1),('B',1)]:
    x=s*.405;p=cover(id,(x,-.83,1.49),(.79,.22,1.19),ivory if s<0 else red)
    attach(box('Raised accent',(x,-.955,1.49),(.22,.035,.65),teal if s<0 else gold,.045),p)
    label('Panel marking',id,(x,-.981,1.48),.15,navy,p)
    for z,k in [(1.09,'1'),(1.89,'2')]:screw(id+k,x,-.97,z)
# two interior screws only exposed after A+B
for s,k in [(-1,'1'),(1,'2')]:screw('C'+k,s*.61,-.69,1.49)
label('Forehead insignia','T-01',(0,-.623,3.19),.10,navy)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('out/toby.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/toby.glb'),export_format='GLB',export_draco_mesh_compression_enable=False)
# Studio quality reference render only
floor=material('Midnight studio',(.055,.11,.15),0,.5)
box('Studio stage',(0,0,-.14),(5,5,.22),floor,.15)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,loc,energy,size,color):
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=n;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,1.9))
light('Softbox key',(-3,-4,6),1100,4,(1,.84,.67))
light('Sky fill',(4,-2,4),700,3,(.48,.77,1))
light('Golden rim',(1,3,5),1300,3,(1,.52,.22))
bpy.ops.object.camera_add(location=(3.6,-8,4.4));cam=bpy.context.object;aim(cam,(0,0,1.9));cam.data.type='ORTHO';cam.data.ortho_scale=4.9
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=96;scene.cycles.use_denoising=False
for layer in scene.view_layers:
    if hasattr(layer.cycles,'use_denoising'):layer.cycles.use_denoising=False
scene.world.color=(.24,.24,.24)
scene.render.resolution_x=720;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('out/toby.png')
bpy.ops.render.render(write_still=True)
assert os.path.getsize('out/toby.png')>1000
print('TOBY_RENDER_OK')
