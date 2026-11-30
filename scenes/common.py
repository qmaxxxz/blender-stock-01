import bpy, sys, math, os

# Panjang loop = jumlah frame total, supaya video selalu loop mulus
N = int(os.environ.get('TOTAL', 144))

def parse():
    argv = sys.argv
    argv = argv[argv.index('--') + 1:] if '--' in argv else []
    a = {'start': 1, 'end': N, 'out': '/tmp/frames/f_', 'res': 50, 'samples': 40}
    i = 0
    while i < len(argv) - 1:
        k = argv[i].lstrip('-')
        v = argv[i + 1]
        a[k] = v if k == 'out' else int(v)
        i += 2
    return a

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def setup_render(sc, a):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = a['samples']
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 2
    sc.cycles.sample_clamp_indirect = 5.0
    sc.render.resolution_x = 3840
    sc.render.resolution_y = 2160
    sc.render.resolution_percentage = a['res']
    sc.render.fps = 24
    sc.frame_start = a['start']
    sc.frame_end = a['end']
    sc.render.filepath = a['out']
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'

def mat(name, color, metallic=0.0, rough=0.3, emit=0.0, emit_color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (color[0], color[1], color[2], 1)
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough
    ec = emit_color or color
    b.inputs['Emission Color'].default_value = (ec[0], ec[1], ec[2], 1)
    b.inputs['Emission Strength'].default_value = emit
    return m

def world(color=(0.01, 0.012, 0.03), strength=1.0):
    w = bpy.data.worlds.new('W')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (color[0], color[1], color[2], 1)
    bg.inputs['Strength'].default_value = strength

def aim(obj, target, axis='TRACK_NEGATIVE_Z'):
    sc = bpy.context.scene
    t = bpy.data.objects.new('T', None)
    sc.collection.objects.link(t)
    t.location = target
    c = obj.constraints.new('TRACK_TO')
    c.target = t
    c.track_axis = axis
    c.up_axis = 'UP_Y'
    return t

def camera(loc, target, lens=50, fstop=2.8):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('Cam')
    cam = bpy.data.objects.new('Cam', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = loc
    t = aim(cam, target)
    cd.lens = lens
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.focus_object = t
    cd.dof.aperture_fstop = fstop
    return cam

def softbox(loc, target, w, h, color, strength):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object
    o.scale = (w, h, 1)
    o.data.materials.append(mat('SB', (0, 0, 0), 0.0, 1.0, strength, color))
    o.visible_camera = False
    aim(o, target, 'TRACK_Z')
    return o

def glare(sc, threshold=0.9, size=6):
    sc.use_nodes = True
    nt = sc.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    rl = nt.nodes.new('CompositorNodeRLayers')
    gl = nt.nodes.new('CompositorNodeGlare')
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'MEDIUM'
    gl.threshold = threshold
    gl.size = size
    gl.mix = 0
    co = nt.nodes.new('CompositorNodeComposite')
    nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
    nt.links.new(gl.outputs['Image'], co.inputs['Image'])

def on_frame(fn):
    def h(scene, *args):
        fn(scene.frame_current)
    bpy.app.handlers.frame_change_pre.append(h)
    bpy.app.handlers.render_pre.append(h)

def run():
    bpy.ops.render.render(animation=True)
