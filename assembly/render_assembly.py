#!/usr/bin/env python3
"""Angled renders of the docked assembly with PyVista (z-buffered,
shadowed). World: Z up, -Y = front (USB side). Run under xvfb-run."""
import os
import pyvista as pv

HERE = os.path.dirname(os.path.abspath(__file__))
pv.OFF_SCREEN = True

meshes = []
with open(os.path.join(HERE, 'parts.txt')) as f:
    for line in f:
        t = line.split()
        m = pv.read(os.path.join(HERE, f'part_{t[0]}.stl'))
        meshes.append((t[0], m, tuple(float(x) for x in t[1:4])))
print('loaded', len(meshes), 'parts')

CENTRE = (0, 0, -6)

def shot(filename, pos, up=(0, 0, 1), with_floor=True, zoom=1.05):
    p = pv.Plotter(off_screen=True, window_size=(900, 760))
    p.set_background('white')
    if with_floor:
        floor = pv.Plane(center=(0, 0, -21.6), direction=(0, 0, 1), i_size=520, j_size=520)
        p.add_mesh(floor, color=(0.93, 0.93, 0.94))
    for _, m, rgb in meshes:
        p.add_mesh(m, color=rgb, smooth_shading=False)
    light = pv.Light(position=(70, -55, 130), focal_point=CENTRE, intensity=1.0)
    p.add_light(light)
    p.add_light(pv.Light(position=(-80, 60, 40), intensity=0.35))
    try:
        p.enable_shadows()
    except Exception as e:
        print('shadows unavailable:', e)
    p.camera_position = [pos, CENTRE, up]
    p.camera.zoom(zoom)
    p.screenshot(os.path.join(HERE, filename))
    p.close()
    print('wrote', filename)

shot('view_front_iso.png', (92, -98, 74), zoom=1.3)
shot('view_back_iso.png', (-88, 96, -62), with_floor=False, zoom=1.3)
shot('view_side.png', (150, -6, 2), zoom=1.3)
