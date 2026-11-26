#!/usr/bin/env python3
"""Docked assembly model: TACH DOCK + Waveshare RP2040-LCD-1.28.

Geometry sources:
- Dock disc, header holes, part outlines: gen_dock.py (gerber frame,
  origin at disc corner, centre 18.25/18.25). Model frame: X = gx-18.25
  (east+), Y = gy-18.25 (north+), USB side = south (-Y).
- Dock parts mount on the face AWAY from the Waveshare board (-Z here);
  header pins protrude +Z into the Waveshare sockets (README.md).
- Waveshare board: disc D36.5, glass D37.40 (measured), USB-C on the
  south edge. Socket strips at the H1/H2 field centres.
All mm. Small-part shapes are simplified solids at datasheet sizes.
"""
import os
from build123d import *

OUT = os.path.dirname(os.path.abspath(__file__))

def G(gx, gy):
    return gx - 18.25, gy - 18.25

parts = []  # (name, color(rgb), shape)

def add(name, color, shape):
    parts.append((name, color, shape))

# ---------------- dock PCB ----------------
add("dock_pcb", (0.05, 0.42, 0.16), Pos(0, 0, 0.8) * Cylinder(18.25, 1.6))

# header pins (8 drilled positions, from gen_dock h1pos/h2pos)
def h1(p):
    k = (p - 1) // 2
    return G(32.385 if p % 2 else 31.115, 10.885 + k * 1.27)
def h2(p):
    k = (19 - p) // 2 if p % 2 else (20 - p) // 2
    return G(4.115 if p % 2 else 5.385, 10.885 + k * 1.27)
for p in (3, 12, 15, 20):
    x, y = h1(p)
    add(f"pin_h1_{p}", (0.85, 0.65, 0.2), Pos(x, y, 3.0) * Box(0.64, 0.64, 4.2))
for p in (1, 10, 18, 19):
    x, y = h2(p)
    add(f"pin_h2_{p}", (0.85, 0.65, 0.2), Pos(x, y, 3.0) * Box(0.64, 0.64, 4.2))

# ---------------- dock parts (hang below, -Z) ----------------
# Real outlines and heights straight from gen_dock.py's BODY (the part before its self-check),
# so this model cannot drift from the layout. U1's box is the both-sides keep-out, not the module.
_src = open(os.path.join(OUT, '..', 'gen_dock.py')).read().split('# ---------------- self-check')[0]
_ns = {'__file__': os.path.join(OUT, '..', 'gen_dock.py')}
exec(_src, _ns)
COLOR = {'J1': (0.92, 0.92, 0.90), 'F1': (0.85, 0.60, 0.10), 'U1': (0.06, 0.06, 0.07), 'C2': (0.10, 0.10, 0.32),
         'C1': (0.75, 0.55, 0.25), 'D1': (0.30, 0.08, 0.08), 'D2': (0.05, 0.05, 0.05), 'D3': (0.05, 0.05, 0.05)}
for (ref, x0, y0, x1, y1, r, h) in _ns['BODY']:
    z0 = _ns['BODY_Z0'].get(ref, 0)
    cx, cy = G((x0 + x1) / 2, (y0 + y1) / 2)
    if x0 == x1 and y0 == y1:
        shape = Pos(cx, cy, -(z0 + h) / 2) * Cylinder(r, h - z0)
    else:
        shape = Pos(cx, cy, -(z0 + h) / 2) * Box(x1 - x0 + 2 * r, y1 - y0 + 2 * r, h - z0)
    add(ref.lower(), COLOR.get(ref, (0.80, 0.70, 0.50)), shape)

# ---------------- Waveshare board ----------------
WZ0 = 4.6            # back face height (socket gap 3.0 above dock top 1.6)
# socket strips on the back, centred on the header fields
for tag, sx in (("h1", 13.5), ("h2", -13.5)):
    add(f"socket_{tag}", (0.10, 0.10, 0.11),
        Pos(sx, -1.15, WZ0 - 1.25) * Box(3.4, 14.6, 2.5))
# battery connector MX1.25 (approx. position: 5.5mm toward USB from centre)
add("batt_conn", (0.95, 0.95, 0.95), Pos(0, -5.5, WZ0 - 1.5) * Box(6.4, 3.5, 3.0))
# PCB
add("ws_pcb", (0.07, 0.07, 0.09), Pos(0, 0, WZ0 + 0.8) * Cylinder(18.25, 1.6))
# USB-C on the south edge
add("usbc", (0.78, 0.78, 0.80), Pos(0, -17.6, WZ0 + 0.8) * Box(8.9, 7.4, 3.2))
# LCD glass D37.40 + display face
add("glass", (0.10, 0.12, 0.18), Pos(0, 0, WZ0 + 1.6 + 0.7) * Cylinder(18.70, 1.4))
add("screen", (0.03, 0.16, 0.38), Pos(0, 0, WZ0 + 1.6 + 1.45) * Cylinder(16.3, 0.1))

os.makedirs(OUT, exist_ok=True)
for name, color, shape in parts:
    export_stl(shape, os.path.join(OUT, f"part_{name}.stl"))
asm = Compound(children=[s for _, _, s in parts])
export_step(asm, os.path.join(OUT, "dock_assembly.step"))
export_stl(asm, os.path.join(OUT, "dock_assembly.stl"))
with open(os.path.join(OUT, "parts.txt"), "w") as f:
    for name, color, _ in parts:
        f.write(f"{name} {color[0]} {color[1]} {color[2]}\n")
print("parts:", len(parts), "->", OUT)
