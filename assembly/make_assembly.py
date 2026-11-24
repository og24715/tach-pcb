#!/usr/bin/env python3
"""Docked assembly model: TACH DOCK + Waveshare RP2040-LCD-1.28.

Geometry sources:
- Dock disc, header holes, part pads: gen_dock.py (gerber frame,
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
# U1 BP5293-50: pins at gerber y=28.3 (x 16.8..21.88), body 17.0 x 7.2
# centred at gerber (18.6, 30.15), floats 3mm off the face, 16.8 tall.
ux, uy = G(18.6, 30.15)
add("u1_bp5293", (0.06, 0.06, 0.07),
    Pos(ux, uy, -3 - 8.4) * Box(17.0, 7.2, 16.8))
# C2 / C3 electrolytic D6.3 x 11.5 at gerber (16.8, 14.8) / (10, 14.8)
cx, cy = G(16.8, 14.8)
add("c2", (0.10, 0.10, 0.32), Pos(cx, cy, -5.75) * Cylinder(3.15, 11.5))
cx, cy = G(10, 14.8)
add("c3", (0.10, 0.10, 0.32), Pos(cx, cy, -5.75) * Cylinder(3.15, 11.5))
# F1 PTC disc (pads along X at gerber y=9.7): vertical disc D12.26 x 3.1,
# axis = Y, centre gerber (12.73, 9.7), disc bottom 6.0 below the face
fx, fy = G(12.73, 9.7)
add("f1_ptc", (0.85, 0.60, 0.10),
    Pos(fx, fy, -12.13) * Rot(90, 0, 0) * Cylinder(6.13, 3.1))
# D2 1N4007 vertical, body on the south pad (gerber (12.6, 19.6))
dx, dy = G(12.6, 19.6)
add("d2", (0.05, 0.05, 0.05), Pos(dx, dy, -4.5) * Cylinder(1.35, 9))
# D3 TVS vertical, body on the south pad (gerber (8.6, 19.6))
dx, dy = G(8.6, 19.6)
add("d3", (0.05, 0.05, 0.05), Pos(dx, dy, -4.5) * Cylinder(1.35, 9))
# D1 zener vertical, body on the south pad (gerber (24.6, 14.48))
dx, dy = G(24.6, 14.48)
add("d1", (0.30, 0.08, 0.08), Pos(dx, dy, -3.0) * Cylinder(1.0, 6))
# C1 ceramic disc D5 x 2.5, centre gerber (27.5, 17.0), 6.0 tall
cx, cy = G(27.5, 17.0)
add("c1", (0.75, 0.55, 0.25), Pos(cx, cy, -3.5) * Box(2.5, 5.0, 5.0))
# R1 axial lying along Y (pads gerber x=21.9, y 9.4..19.56; body centre
# (21.9, 14.48), D2.5 x 6.3)
rx, ry = G(21.9, 14.48)
add("r1", (0.80, 0.70, 0.50),
    Pos(rx, ry, -1.25) * Rot(90, 0, 0) * Cylinder(1.25, 6.3))
# R3 axial lying along X (pads gerber y=23.2, x 21.2..28.82; body centre
# (25.01, 23.2), D2.5 x 6.3)
rx, ry = G(25.01, 23.2)
add("r3", (0.80, 0.70, 0.50),
    Pos(rx, ry, -1.25) * Rot(0, 90, 0) * Cylinder(1.25, 6.3))
# J1 / J2 JST-XH at the south rim: body centres gerber (22.1, 4.83) /
# (14.4, 4.83), housings 7.4 x 5.75 x 7.0
jx, jy = G(22.1, 4.83)
add("j1", (0.92, 0.92, 0.90), Pos(jx, jy, -3.5) * Box(7.4, 5.75, 7.0))
jx, jy = G(14.4, 4.83)
add("j2", (0.92, 0.92, 0.90), Pos(jx, jy, -3.5) * Box(7.4, 5.75, 7.0))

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
