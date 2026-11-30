import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

a = parse()
sc = reset()
setup_render(sc, a)
world((0.004, 0.008, 0.016), 1.0)

gold = mat('gold', (1.0, 0.62, 0.18), 1.0, 0.2)
teal = mat('teal', (0.04, 0.5, 0.52), 1.0, 0.22)
meshes = []
for m in (gold, teal):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.2, location=(0, 0, -50))
    o = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    meshes.append(o)

cols, rows, gap = 26, 14, 0.48
items = []
for i in range(cols):
    for j in range(rows):
        o = meshes[(i + j) % 2].copy()
        sc.collection.objects.link(o)
        x = (i - (cols - 1) / 2) * gap
        y = (j - (rows - 1) / 2) * gap
        items.append((o, x, y, math.hypot(x, y)))

def update(f):
    ph = 2 * math.pi * f / N
    for o, x, y, d in items:
        s = 0.5 + 0.5 * math.sin(ph - d * 1.1)
        o.location = (x, y, 0.45 * math.sin(ph - d * 1.1))
        k = 0.7 + 0.6 * s
        o.scale = (k, k, k)

on_frame(update)
update(a['start'])
camera((0, -7.5, 6.5), (0, 0, 0), lens=30, fstop=2.0)
softbox((-7, -3, 6), (0, 0, 0), 6, 4, (1.0, 0.75, 0.5), 25)
softbox((7, -3, 5), (0, 0, 0), 6, 4, (0.4, 0.9, 1.0), 25)
softbox((0, 6, 8), (0, 0, 0), 8, 3, (1, 1, 1), 18)
glare(sc, 0.9, 6)
run()
