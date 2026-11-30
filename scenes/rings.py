import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

a = parse()
sc = reset()
setup_render(sc, a)
world((0.01, 0.012, 0.03), 1.0)
camera((0, -11, 0), (0, 0, 0), lens=40, fstop=5.6)

gold = mat('gold', (1.0, 0.62, 0.2), 1.0, 0.18)
teal = mat('teal', (0.05, 0.55, 0.6), 1.0, 0.2)
chrome = mat('chrome', (0.9, 0.9, 0.95), 1.0, 0.08)
rose = mat('rose', (1.0, 0.35, 0.3), 1.0, 0.2)
mats = [gold, chrome, teal, rose, gold, chrome, teal]

rings = []
for k in range(7):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.9 + k * 0.28, minor_radius=0.04 + 0.003 * k, major_segments=128, minor_segments=24)
    o = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mats[k])
    rings.append(o)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.4, segments=48, ring_count=24)
core = bpy.context.active_object
bpy.ops.object.shade_smooth()
core.data.materials.append(mat('core', (1, 0.85, 0.6), 0, 0.5, 40, (1, 0.8, 0.5)))

def update(f):
    ph = 2 * math.pi * f / N
    for k, o in enumerate(rings):
        m = (k % 3) + 1
        s = 1 if k % 2 else -1
        o.rotation_euler = (ph * m * s + k * 0.5, ph * (1 + k % 2) * -s, k * 0.4)

on_frame(update)
update(a['start'])
softbox((-6, -6, 4), (0, 0, 0), 5, 3, (1.0, 0.75, 0.5), 30)
softbox((6, -6, 3), (0, 0, 0), 5, 3, (0.4, 0.9, 1.0), 30)
softbox((0, -4, 7), (0, 0, 0), 8, 3, (1, 1, 1), 20)
glare(sc, 0.9, 6)
run()
