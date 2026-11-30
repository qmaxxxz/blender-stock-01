import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

a = parse()
sc = reset()
setup_render(sc, a)
world((0.004, 0.005, 0.012), 1.0)
camera((0, -10, 1.5), (0, 0, 1.5), lens=35, fstop=1.4)

palette = [
    (1.0, 0.72, 0.36), (1.0, 0.78, 0.45), (1.0, 0.6, 0.25), (1.0, 0.72, 0.36),
    (1.0, 0.35, 0.5), (0.4, 0.65, 1.0), (0.5, 0.95, 1.0), (0.75, 0.5, 1.0),
]
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0, 0, -80))
tpl = bpy.context.active_object
bpy.ops.object.shade_smooth()
tpl.data.materials.append(mat('tpl', (1, 1, 1), 0, 0.5, 1.0))

EMIT = 25.0
ys = [-3, 0, 3, 7, 11]
bulbs = []
n = 24
for k, y in enumerate(ys):
    d = y + 10
    halfw = d * 0.6
    zt = 1.5 + d * 0.22
    sag = d * 0.2
    r = 0.012 * d
    for j in range(n):
        u = (j / (n - 1)) * 2 - 1
        col = palette[(j * 3 + k * 2) % len(palette)]
        o = tpl.copy()
        sc.collection.objects.link(o)
        m = mat('b', col, 0.0, 0.4, EMIT, col)
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = m
        o.scale = (r, r, r)
        bulbs.append((o, m, u * halfw, y, zt - sag * (1 - u * u), k, j))

def update(f):
    ph = 2 * math.pi * f / N
    for o, m, x0, y, z0, k, j in bulbs:
        o.location = (x0 + 0.12 * math.sin(ph + k * 1.3), y, z0 + 0.05 * math.sin(2 * ph + j * 0.5))
        tw = 0.65 + 0.35 * math.sin(2 * ph + j * 0.9 + k)
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = EMIT * tw

on_frame(update)
update(a['start'])
glare(sc, 0.8, 7)
run()
