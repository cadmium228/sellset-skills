"""Build an original editable soil cutaway and export its post-animation screen anchors."""
import json
import math
import random
import runpy
from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
plan = json.loads((root / 'src/timing.json').read_text(encoding='utf-8'))
project = root / 'soil.blend'
if project.exists() or bpy.data.filepath:
    raise RuntimeError('Work in the saved project, or create the example in an empty folder.')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.eevee.taa_render_samples = 12
sc.eevee.shadow_ray_count = 2
sc.render.fps = plan['fps']
sc.render.resolution_x = plan['width']
sc.render.resolution_y = plan['height']
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.compression = 18
sc.render.film_transparent = True
sc.render.filepath = '//public/plate/soil_####'
sc.render.use_file_extension = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.frame_start, sc.frame_end = plan['plate']['first'], plan['plate']['last']
(root / 'public/plate').mkdir(parents=True,exist_ok=True)
sc.world = bpy.data.worlds.new('Studio')
sc.world.color = (0.42,0.44,0.47)
rng = random.Random(137)
colors = {}


def material(code):
    if code not in colors:
        mat = bpy.data.materials.new(code)
        rgb = tuple((int(code[i:i+2],16)/255)**2.2 for i in (0,2,4))
        mat.diffuse_color = (*rgb,1)
        mat.roughness = 0.79
        shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value = mat.diffuse_color
        shader.inputs['Roughness'].default_value = mat.roughness
        colors[code] = mat
    return colors[code]


def empty(name, parent=None, at=(0,0,0)):
    obj = bpy.data.objects.new(name, None)
    sc.collection.objects.link(obj)
    obj.parent = parent
    obj.location = at
    obj.empty_display_size = .14
    return obj


def block(name, parent, at, size, color, bevel=.03, turn=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name, obj.parent, obj.location, obj.dimensions = name,parent,at,size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler.z = turn
    obj.data.materials.append(material(color))
    if bevel:
        mod = obj.modifiers.new('Edge softening','BEVEL')
        mod.width,mod.segments,mod.harden_normals = bevel, 3, True
        obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
    return obj


def stone(parent, at, size, color, detail=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail,radius=1)
    ob = bpy.context.object
    ob.name, ob.parent, ob.location, ob.scale = 'Pebble',parent,at,size
    ob.rotation_euler = (rng.uniform(-.25,.25),rng.uniform(-.25,.25),rng.uniform(0,1))
    ob.data.materials.append(material(color))
    return ob


def lamp(name, at, strength, width):
    data=bpy.data.lights.new(name,'AREA')
    data.shape, data.energy, data.size = 'DISK',strength,width
    obj=bpy.data.objects.new(name, data)
    sc.collection.objects.link(obj)
    obj.location=at
    obj.rotation_euler=(-Vector(at)).to_track_quat('-Z','Y').to_euler()


def key(obj, attr, f, value):
    setattr(obj, attr, value)
    obj.keyframe_insert(data_path=attr,frame=f)


def smooth(t):
    t=min(1.,max(0.,t))
    return t*t*t*(10+t*(6*t-15))


camdata=bpy.data.cameras.new('Orthographic')
cam=bpy.data.objects.new('Reveal', camdata)
sc.collection.objects.link(cam)
sc.camera=cam
camdata.type='ORTHO'
camdata.shift_x=.115
focus=Vector((0,0,.40))
cam.location=focus+Vector((6.6,-10.2,4.2))
cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
lamp('Key', (-3.8,-4.2,7.0),730,5.0)
lamp('Fill', (5,-2.5,3.4),285,4.5)
lamp('Back', (2,5,5.5),475,3.2)

upper=empty('Turf')
middle=empty('Earth')
lower=empty('Rock')
block('Turf edge',upper,(0,0,-.045),(3.00,3.00,.29),'568A3B',.065)
block('Lawn',upper,(0,0,.092),(3.05,3.05,.18),'83B94B',.074)
block('Soil',middle,(0,0,0),(2.98,2.98,.70),'A95F36',.073)
block('Bedrock',lower,(0,0,0),(3.0,3.0,.55),'676474',.072)

# Distinct patches across the lawn and short clumps of grass.
for i in range(26):
    x,y = (rng.uniform(-1.32,1.32) for _ in range(2))
    if abs(x+.68)<.43 and abs(y-.50)<.48:
        continue
    block('Patch',upper,(x,y,.183),(rng.uniform(.09,.32),rng.uniform(.11,.23),.014),rng.choice(['90BF53','98C350','75AA45']),.006)
    if i%3==0:
        for k in range(3):
            obj=block('Grass',upper,(x+.047*(k-1),y,.233),(.024,.047,.12+.035*(k%2)),rng.choice(['598E32','6BA632']),.006)
            obj.rotation_euler.y = .30*(k-1)

# A small leaning fruit tree with modular dense foliage and a second sapling.
for x,y,s in [(-.69,.56,1.0),(.54,.82,.65)]:
    block('Trunk',upper,(x,y,.18+.37*s),(.17*s,.17*s,.76*s),'78452D',.022)
    for dx,dy,dz,w,c in [(-.18,-.045,.84,.54,'397937'),(.17,.04,.90,.58,'4A9238'),(0,.02,1.17,.53,'71AA38'),(.12,-.19,1.04,.39,'5F9B32')]:
        block('Crown',upper,(x+dx*s,y+dy*s,.18+dz*s),(w*s,.51*s,.50*s),c,.085*s)
    for dx,dz in [(-.2,.86),(.12,1.1)]:
        stone(upper,(x+dx*s,y-.32*s,.18+dz*s),(.074*s,)*3,'DD5431',2)

for i,(x,y) in enumerate([(-.92,-.84),(-.64,-.77),(.64,-.56),(.91,-.37),(.76,-.21)]):
    block('Stem',upper,(x,y,.262),(.036,.036,.18),'477D32',.009)
    for k in range(5):
        a=k*math.tau/5
        stone(upper,(x+.048*math.cos(a),y+.048*math.sin(a),.35),(.043,.043,.043),'FFF8DC' if i%2 else 'FFD537')
    stone(upper,(x,y,.377),(.044,.044,.035),'E37820')
for x,y,r in [(1.12,.42,.21),(.89,.27,.14),(-1.2,-.2,.15),(-1.02,-.33,.076),(.34,-1.14,.092)]:
    stone(upper,(x,y,.20),(1.17*r,.88*r,.79*r),'9B9586',2)

# Narrow strata, buried pebbles and offset joints make the exposed sides readable.
for parent, d, h, palette in [(middle,1.49,.70,['814023','D49354','BA7446','7A452E']), (lower,1.5,.55,['918D92','827986','534F60','A09996'])]:
    for i in range(26):
        v=rng.uniform(-1.29,1.29)
        z=rng.uniform(-.28,.28)*h
        r=rng.uniform(.038,.108)
        pt=(v,-d+.008,z) if i%2==0 else (d-.008,v,z)
        stone(parent,pt,(r,.84*r,.7*r),rng.choice(palette))
    for i in range(14):
        x,y = rng.uniform(-1.25,1.25),rng.uniform(-1.25,1.25)
        rock=parent==lower
        block('Grain',parent,(x,y,h/2+.002),(.19 if rock else .09,.125 if rock else .075,.015),rng.choice(palette),.006,turn=rng.choice([0,.18,-.12]))
for i in range(9):
    x=(i-4)*.319
    z=rng.uniform(-.255,-.19)
    block('Sod lip',upper,(x,-1.465,z+.09),(.30,.086,.18),'5D963A',.03)
for i in range(3):
    block('Rock joint',lower,(-.91+i*.87,-1.5,.014),(.028,.018,.34),'514C5A',.008).rotation_euler.y=(-.26 if i%2 else .32)

anchors={name:empty(name,group,(1.51,1.46,0)) for name,group in [('top',upper),('middle',middle),('bottom',lower)]}
# Sample the same easing into native Blender keys. The .blend plays without a Python handler.
start,stop=plan['pullback']
split,opened=plan['separate']
for frame in range(sc.frame_start,sc.frame_end+1):
    p=smooth((frame-start)/(stop-start))
    key(camdata,'ortho_scale',frame,8.52*(14.28/8.52)**p)
    q=smooth((frame-split)/(opened-split-11))
    r=smooth((frame-split-10)/(opened-split-10))
    key(upper,'location',frame,(0,0,.542+1.53*q))
    key(lower,'location',frame,(0,0,-.632-1.58*r))
for f,n in [(start,'Whole'),(split,'Open'),(opened,'Read')]:
    sc.timeline_markers.new(n,frame=f)
sc.frame_set(sc.frame_end)
runpy.run_path(str(root/'tracks.py'))['export_tracks'](sc,anchors,root/'src/tracks.json')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(project),relative_remap=False)
print('Plate ready:',sc.render.filepath,sc.frame_start,sc.frame_end)
