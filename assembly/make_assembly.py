#!/usr/bin/env python3
"""Docked assembly model: TACH DOCK v2 + Waveshare RP2040-LCD-1.28.

Geometry sources:
- Dock disc, header holes, part pads: gen_pcb_v4.py (gerber frame,
  origin at disc corner, centre 18.25/18.25). Model frame: X = gx-18.25
  (east+), Y = gy-18.25 (north+), USB side = south (-Y).
- Dock parts mount on the face AWAY from the Waveshare board (-Z here);
  header pins protrude +Z into the Waveshare sockets (README_dock2.md).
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

# header pins (8 drilled positions, from gen_pcb_v4 h1pos/h2pos)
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
# U1 BP5293-50: pins at gerber y=15.5 (x 19.04..24.12), body 21.5 x 13,
# extends north of the pin row, floats 3mm off the face, 16.8 tall.
ux, uy = G(21.58, 15.5)
add("u1_bp5293", (0.06, 0.06, 0.07),
    Pos(ux, uy + 6.5 - 1.27, -3 - 8.4) * Box(21.5, 13.0, 16.8))
# C2 / C3 electrolytic D6.3 x 11
cx, cy = G(9.6, 17.5)
add("c2", (0.10, 0.10, 0.32), Pos(cx, cy, -5.5) * Cylinder(3.15, 11))
cx, cy = G(18.5, 7.73)
add("c3", (0.10, 0.10, 0.32), Pos(cx, cy, -5.5) * Cylinder(3.15, 11))
# F1 PTC disc (pads along Y at gerber x=26): vertical disc, axis = X
fx, fy = G(26, 11.54)
add("f1_ptc", (0.85, 0.60, 0.10),
    Pos(fx, fy, -6.2) * Rot(0, 90, 0) * Cylinder(6.5, 3.2))
# D2 1N4007 vertical
dx, dy = G(28.3, 11.54)
add("d2", (0.05, 0.05, 0.05), Pos(dx, dy, -4.0) * Cylinder(1.3, 8))
# D3 TVS vertical
dx, dy = G(6.8, 22.46)
add("d3", (0.05, 0.05, 0.05), Pos(dx, dy, -4.5) * Cylinder(1.7, 9))
# D1 zener vertical
dx, dy = G(23.5, 26.46)
add("d1", (0.30, 0.08, 0.08), Pos(dx, dy, -3.0) * Cylinder(1.0, 6))
# C1 ceramic small box
cx, cy = G(26, 26.46)
add("c1", (0.75, 0.55, 0.25), Pos(cx, cy, -1.5) * Box(3.0, 2.0, 3.0))
# R1 axial horizontal along the north band (gerber y=29, x 12..22.16)
rx, ry = G(17.08, 29)
add("r1", (0.80, 0.70, 0.50),
    Pos(rx, ry, -2.6) * Rot(0, 90, 0) * Cylinder(1.1, 10.2))
# R3 vertical (sits under U1 overhang)
rx, ry = G(28.5, 23.92)
add("r3", (0.80, 0.70, 0.50), Pos(rx, ry, -3.5) * Cylinder(1.1, 7))
# J1 / J2 JST-XH at the south rim
jx, jy = G(13.25, 3.6)
add("j1", (0.92, 0.92, 0.90), Pos(jx, jy - 0.6, -3.0) * Box(7.5, 4.6, 6.0))
jx, jy = G(24.75, 3.6)
add("j2", (0.92, 0.92, 0.90), Pos(jx, jy - 0.6, -3.0) * Box(7.5, 4.6, 6.0))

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
