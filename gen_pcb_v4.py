#!/usr/bin/env python3
"""TACH DOCK v2 -- docking carrier for Waveshare RP2040-LCD-1.28:
tach input circuit (v1 topology) + bike power (PTC + 1N4007 + TVS +
100uF + BP5293-50 -> 5V into the board's VSYS header pin, no USB cable).
Disc D36.5, same outline/headers as dock v1. Selective drilling as v1;
VSYS = H2-18, GND = H2-19 + H1-20 (H2-20 dropped: its pad would touch
H2-18's). C2 is 100uF/35V D6.3: a 220uF D8 can does not fit between the
H2 header field and the BP5293 body (verified in the 3D render,
2026-11-22 rev2: U1/F1/D2 shifted +2.54 east, C2 shrunk to D6.3).
Frame: origin at square corner, disc centre (18.25,18.25),
USB toward -y. Parts face = F.Cu side (away from the Waveshare board).
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "tach_dock_v2"
CX, CY, R = 18.25, 18.25, 18.25

P = []   # pads: (x, y, net, radius, drill_tool)
def pad(x, y, net, r=0.85, tool=2): P.append((x, y, net, r, tool))
T = []   # traces: (x1,y1,x2,y2,w,net,layer)
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
V = [(29.6, 23.92, 'GND'), (23.9, 10.75, 'VSYS'), (8.6, 6.6, 'GND'),
     (17, 9.3, 'VSYS'), (20, 27.2, 'GND')]  # vias r0.75 drill 0.8

# ---- header holes (selective drilling, as v1) ----
ROW0 = 10.885
def h1pos(p):
    k = (p - 1) // 2
    return (32.385 if p % 2 else 31.115), ROW0 + k * 1.27
def h2pos(p):
    k = (19 - p) // 2 if p % 2 else (20 - p) // 2
    return (4.115 if p % 2 else 5.385), ROW0 + k * 1.27
for p in (3, 12):   # H1 mechanical dummies
    x, y = h1pos(p); pad(x, y, f'NC_H1_{p}', 0.65, 1)
x, y = h1pos(15); pad(x, y, 'GP15', 0.65, 1)
x, y = h1pos(20); pad(x, y, 'GND', 0.65, 1)
for p in (1, 10):   # H2 mechanical dummies
    x, y = h2pos(p); pad(x, y, f'NC_H2_{p}', 0.65, 1)
x, y = h2pos(18); pad(x, y, 'VSYS', 0.65, 1)   # 5V in from U1 output
x, y = h2pos(19); pad(x, y, 'GND', 0.65, 1)

# ---- tach circuit (v1 topology, top band) ----
pad(12, 3.6, 'TACH_IN'); pad(14.5, 3.6, 'GND')            # J1 JST-XH 2P at rim
pad(12, 29, 'TACH_IN'); pad(22.16, 29, 'NODE_A')          # R1 100k
pad(23.5, 29, 'NODE_A'); pad(23.5, 23.92, 'GND')          # D1 zener 3.3V (cathode top)
pad(26, 29, 'NODE_A'); pad(26, 23.92, 'GND')              # C1 1nF
pad(28.5, 29, 'NODE_A'); pad(28.5, 18.84, 'GP15')         # R3 10k
tr(12, 3.6, 12.8, 5.4, 0.7, 'TACH_IN')                    # input riser (B, jogged east for C2 room)
tr(12.8, 5.4, 12.8, 26.6, 0.7, 'TACH_IN')
tr(12.8, 26.6, 12, 29, 0.7, 'TACH_IN')
tr(22.16, 29, 28.5, 29, 0.7, 'NODE_A')                    # node A rail
tr(23.5, 23.92, 29.6, 23.92, 1.0, 'GND')                  # GND stub to via
tr(29.6, 23.92, 29.6, 22.315, 0.5, 'GND', 'F')            # GND jog to H1-20
tr(29.6, 22.315, 31.115, 22.315, 0.5, 'GND', 'F')
tr(28.5, 18.84, 30.6, 18.84, 0.6, 'GP15')                 # GP15 escape (short, direct)
tr(30.6, 18.84, 30.6, 19.775, 0.6, 'GP15')
tr(30.6, 19.775, 32.385, 19.775, 0.6, 'GP15')

# ---- power circuit ----
pad(23.5, 3.6, 'VIN_RAW'); pad(26, 3.6, 'GND')            # J2 JST-XH 2P at rim (key +12V)
pad(26, 9, 'VIN_RAW'); pad(26, 14.08, 'MID')              # F1 PTC polyfuse
pad(28.3, 14.08, 'MID'); pad(28.3, 9, 'VIN')              # D2 1N4007 vertical (cathode = VIN, south)
pad(19.04, 15.5, 'VIN'); pad(21.58, 15.5, 'GND'); pad(24.12, 15.5, 'VSYS')  # U1 BP5293-50
pad(9.6, 18.77, 'VIN'); pad(9.6, 16.23, 'GND')            # C2 100uF/35V D6.3 (+ north)
pad(18.5, 9, 'VSYS'); pad(18.5, 6.46, 'GND')              # C3 100uF (+ north; - pad merges into GND bus)
pad(6.8, 19.92, 'VIN'); pad(6.8, 25, 'GND')               # D3 TVS P4KE15A vertical (band = VIN, south)
# VIN_RAW: J2 -> F1 (F)
tr(23.5, 3.6, 23.5, 9, 1.0, 'VIN_RAW', 'F')
tr(23.5, 9, 26, 9, 1.0, 'VIN_RAW', 'F')
# MID: F1 -> D2 (B)
tr(26, 14.08, 28.3, 14.08, 0.7, 'MID')
# VIN: D2 -> F run west -> drop into U1; F column west to C2+ / D3
tr(28.3, 9, 28.5, 9, 1.0, 'VIN', 'F')
tr(28.5, 9, 28.5, 12.4, 1.0, 'VIN', 'F')
tr(28.5, 12.4, 13, 12.4, 1.0, 'VIN', 'F')
tr(19.04, 12.4, 19.04, 15.5, 1.0, 'VIN', 'F')
tr(13, 12.4, 13, 15.5, 1.0, 'VIN', 'F')
tr(13, 15.5, 13, 19.25, 0.8, 'VIN', 'F')
tr(13, 19.25, 6.8, 19.25, 0.8, 'VIN', 'F')
tr(9.6, 19.25, 9.6, 18.77, 0.8, 'VIN', 'F')
tr(6.8, 19.25, 6.8, 19.92, 0.8, 'VIN', 'F')
# VSYS: U1 -> B stub west -> via -> F run west -> VSYS hole; C3+ via B jog
tr(24.12, 15.5, 23.9, 14.9, 0.8, 'VSYS')
tr(23.9, 14.9, 23.9, 10.75, 0.8, 'VSYS')
tr(23.9, 10.75, 7.1, 10.75, 0.8, 'VSYS', 'F')
tr(7.1, 10.75, 7.1, 14.5, 0.8, 'VSYS', 'F')
tr(7.1, 14.5, 5.385, 14.5, 0.8, 'VSYS', 'F')
tr(5.385, 14.5, 5.385, 12.155, 0.8, 'VSYS', 'F')
tr(18.5, 9, 17, 9, 0.6, 'VSYS')
tr(17, 9, 17, 9.3, 0.6, 'VSYS')
tr(17, 9.3, 13, 9.3, 0.6, 'VSYS', 'F')
tr(13, 9.3, 13, 10.75, 0.6, 'VSYS', 'F')
# GND: south bus (B) -- J2 drop, U1 scenic drop, J1 drop
tr(26, 3.6, 26, 6.6, 1.0, 'GND')
tr(26, 6.6, 14.5, 6.6, 1.0, 'GND')
tr(14.5, 3.6, 14.5, 6.6, 1.0, 'GND')
tr(21.58, 15.5, 21.58, 13.85, 1.0, 'GND')
tr(21.58, 13.85, 14, 13.85, 1.0, 'GND')
tr(14, 13.85, 14, 6.6, 1.0, 'GND')
# GND: H2-19 feed (B diagonal direct from the PTH pad) -> west column -> bus
tr(4.115, 10.885, 8.6, 8.0, 1.0, 'GND')
tr(8.6, 8.0, 8.6, 6.6, 1.0, 'GND')
# GND: C2- stub + west column down (B); the column bottom hops to F via
# (8.6,6.6) to cross over the B TACH_IN riser, F bridge -> J1 GND pad -> bus
tr(9.6, 16.23, 8.6, 16.23, 0.8, 'GND')
tr(8.6, 16.23, 8.6, 13.8, 0.8, 'GND')
tr(8.6, 13.8, 8.6, 8.0, 0.8, 'GND')
tr(8.6, 6.6, 14.5, 6.6, 1.0, 'GND', 'F')
tr(14.5, 6.6, 14.5, 3.6, 1.0, 'GND', 'F')
# GND: D3 over the top (F) -> via -> B into the top stub
tr(6.8, 25, 10, 25, 0.8, 'GND', 'F')
tr(10, 25, 10, 27.2, 0.8, 'GND', 'F')
tr(10, 27.2, 20, 27.2, 0.8, 'GND', 'F')
tr(20, 27.2, 20, 23.92, 0.8, 'GND')
tr(20, 23.92, 23.5, 23.92, 0.8, 'GND')
# GND: bridge from the top stub down to U1 GND (B) -- joins the two GND areas on-board
tr(23.5, 23.92, 23.5, 20, 0.8, 'GND')
tr(23.5, 20, 21.58, 20, 0.8, 'GND')
tr(21.58, 20, 21.58, 15.5, 0.8, 'GND')

# ---------------- self-check ----------------
def pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
def seg_seg(a, b):
    def cr(o, p, q): return (p[0]-o[0])*(q[1]-o[1]) - (p[1]-o[1])*(q[0]-o[0])
    p1, p2, p3, p4 = (a[0], a[1]), (a[2], a[3]), (b[0], b[1]), (b[2], b[3])
    d1, d2 = cr(p3, p4, p1), cr(p3, p4, p2); d3, d4 = cr(p1, p2, p3), cr(p1, p2, p4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)): return 0.0
    return min(pt_seg(p1[0], p1[1], *p3, *p4), pt_seg(p2[0], p2[1], *p3, *p4),
               pt_seg(p3[0], p3[1], *p1, *p2), pt_seg(p4[0], p4[1], *p1, *p2))
errs = []
allpads = [(x, y, n, r) for (x, y, n, r, t) in P] + [(x, y, n, 0.75) for (x, y, n) in V]
for i in range(len(allpads)):
    for j in range(i + 1, len(allpads)):
        (x1, y1, n1, r1), (x2, y2, n2, r2) = allpads[i], allpads[j]
        if n1 != n2 and math.hypot(x1 - x2, y1 - y2) < r1 + r2 + 0.3:
            errs.append(f"pad-pad {n1}@({x1},{y1}) vs {n2}@({x2},{y2})")
for (x, y, n, r) in allpads:
    if math.hypot(x - CX, y - CY) + r > R - 0.2:
        errs.append(f"pad-edge {n}@({x},{y})")
    for t in T:
        if t[5] != n and pt_seg(x, y, t[0], t[1], t[2], t[3]) < r + t[4] / 2 + 0.3:
            errs.append(f"pad-trace {n}@({x},{y}) vs {t[5]} {t[:4]} L{t[6]}")
for i in range(len(T)):
    for j in range(i + 1, len(T)):
        a, b = T[i], T[j]
        if a[6] == b[6] and a[5] != b[5] and seg_seg(a, b) < a[4] / 2 + b[4] / 2 + 0.3:
            errs.append(f"trace-trace {a[5]} {a[:4]} vs {b[5]} {b[:4]} L{a[6]}")
for t in T:  # trace edge vs disc edge (sampled)
    for s in range(21):
        x = t[0] + (t[2] - t[0]) * s / 20; y = t[1] + (t[3] - t[1]) * s / 20
        if math.hypot(x - CX, y - CY) + t[4] / 2 > R - 0.1:
            errs.append(f"trace-edge {t[5]} near ({x:.1f},{y:.1f})"); break
print("SELF-CHECK:", "OK - all clearances >= 0.3mm" if not errs else "FAIL")
for e in errs: print("  !!", e)
if errs: raise SystemExit(1)

# ---------------- gerber writers ----------------
def F(v): return f"{v * 10000:.0f}"
def rect(x, y, w, h): return [(x - w/2, y - h/2), (x + w/2, y - h/2), (x + w/2, y + h/2), (x - w/2, y + h/2)]
def poly(pts):
    s = f"G54D11*G36*X{F(pts[0][0])}Y{F(pts[0][1])}D02*"
    for (x, y) in pts[1:]: s += f"X{F(x)}Y{F(y)}D01*"
    return s + f"X{F(pts[0][0])}Y{F(pts[0][1])}D01*G37*"
def circle(x, y, d):
    return poly([(x + d/2 * math.cos(math.radians(a)), y + d/2 * math.sin(math.radians(a))) for a in range(0, 360, 15)])
HDR = "%FSLAX34Y34*%\n%MOMM*%\n%ADD11R,0.100X0.100*%\n"
def trace_poly(t):
    x1, y1, x2, y2, w = t[:5]
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    return poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)]) + circle(x1, y1, w) + circle(x2, y2, w)
def layer_copper(layer):
    s = HDR
    for (x, y, n, r, t) in P: s += circle(x, y, r * 2)
    for (x, y, n) in V: s += circle(x, y, 1.5)
    for t in T:
        if t[6] == layer: s += trace_poly(t)
    return s + "M02*\n"
def layer_mask():
    s = HDR
    for (x, y, n, r, t) in P: s += circle(x, y, r * 2 + 0.4)
    for (x, y, n) in V: s += circle(x, y, 1.9)
    return s + "M02*\n"
CHARS = {
 'A': [" ### ","#   #","#   #","#####","#   #","#   #","#   #"], 'B': ["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
 'C': [" ####","#    ","#    ","#    ","#    ","#    "," ####"], 'D': ["#### ","#   #","#   #","#   #","#   #","#   #","#### "],
 'E': ["#####","#    ","#    ","#### ","#    ","#    ","#####"], 'F': ["#####","#    ","#    ","#### ","#    ","#    ","#    "],
 'G': [" ####","#    ","#    ","#  ##","#   #","#   #"," ####"], 'H': ["#   #","#   #","#   #","#####","#   #","#   #","#   #"],
 'I': ["#####","  #  ","  #  ","  #  ","  #  ","  #  ","#####"], 'J': ["#####","    #","    #","    #","    #","#   #"," ### "],
 'K': ["#   #","#  # ","# #  ","##   ","# #  ","#  # ","#   #"], 'L': ["#    ","#    ","#    ","#    ","#    ","#    ","#####"],
 'M': ["#   #","## ##","# # #","# # #","#   #","#   #","#   #"], 'N': ["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
 'O': [" ### ","#   #","#   #","#   #","#   #","#   #"," ### "], 'P': ["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
 'Q': [" ### ","#   #","#   #","#   #","# # #","#  # "," ## #"], 'R': ["#### ","#   #","#   #","#### ","# #  ","#  # ","#   #"],
 'S': [" ####","#    ","#    "," ### ","    #","    #","#### "], 'T': ["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
 'U': ["#   #","#   #","#   #","#   #","#   #","#   #"," ### "], 'V': ["#   #","#   #","#   #","#   #","#   #"," # # ","  #  "],
 'W': ["#   #","#   #","#   #","# # #","# # #","## ##","#   #"], 'X': ["#   #"," # # ","  #  ","  #  ","  #  "," # # ","#   #"],
 'Y': ["#   #","#   #"," # # ","  #  ","  #  ","  #  ","  #  "], 'Z': ["#####","    #","   # ","  #  "," #   ","#    ","#####"],
 '0': [" ### ","#  ##","# # #","##  #","#   #","#   #"," ### "], '1': ["  #  "," ##  ","# #  ","  #  ","  #  ","  #  ","#####"],
 '2': [" ### ","#   #","    #","  ## "," #   ","#    ","#####"], '3': ["#### ","    #","    #"," ### ","    #","    #","#### "],
 '4': ["   # ","  ## "," # # ","#  # ","#####","   # ","   # "], '5': ["#####","#    ","#### ","    #","    #","#   #"," ### "],
 '6': [" ### ","#    ","#    ","#### ","#   #","#   #"," ### "], '7': ["#####","    #","   # ","   # ","  #  ","  #  ","  #  "],
 '8': [" ### ","#   #","#   #"," ### ","#   #","#   #"," ### "], '9': [" ### ","#   #","#   #"," ####","    #","    #"," ### "],
 '.': ["     ","     ","     ","     ","     ","     ","  #  "], '-': ["     ","     ","     ","#####","     ","     ","     "],
 '+': ["     ","  #  ","  #  ","#####","  #  ","  #  ","     "], '/': ["    #","    #","   # ","  #  "," #   ","#    ","#    "],
 ' ': ["     ","     ","     ","     ","     ","     ","     "],
}
def text(x, y, s, scale=0.16):
    out = ""; cx = x
    for ch in s.upper():
        g = CHARS.get(ch, CHARS[' '])
        for r in range(7):
            for c in range(5):
                if g[r][c] == '#': out += poly(rect(cx + c * scale, y + (6 - r) * scale, scale * 0.92, scale * 0.92))
        cx += 6 * scale
    return out

def layer_silk():
    s = HDR
    s += text(9.0, 33.2, "TACH DOCK V2", 0.17)
    s += text(10.4, 1.2, "TACH", 0.12)
    s += text(23.2, 1.2, "12V", 0.12)
    for (fx0, fx1) in ((3.2, 6.3), (30.2, 33.3)):  # header field outlines
        s += poly(rect((fx0 + fx1) / 2, 10.0, fx1 - fx0, 0.25))
        s += poly(rect((fx0 + fx1) / 2, 23.2, fx1 - fx0, 0.25))
        s += poly(rect(fx0, 16.6, 0.25, 13.45))
        ey = 18.4 if fx1 < 10 else 23.2  # H2 east line stops below the D3 pad
        s += poly(rect(fx1, (10.0 + ey) / 2, 0.25, ey - 10.0))
    s += circle(32.385, 10.885, 1.6)  # H1 pin-1 position dot
    s += circle(4.115, 22.315, 1.6)   # H2 pin-1 position dot
    s += circle(12, 5.9, 1.0)         # J1 pin-1 dot (SIG)
    s += circle(23.5, 5.9, 1.0)       # J2 pin-1 dot (+12V)
    return s + "M02*\n"
def layer_edge():
    pts = [(CX + R * math.cos(math.radians(a)), CY + R * math.sin(math.radians(a))) for a in range(0, 360, 5)]
    return HDR + poly(pts) + "M02*\n"
def drill_file():
    lines = ["M48", "METRIC,TZ,000.000", "T1C1.000", "T2C0.900", "T3C0.800", "%", "G90", "G05", "T1"]
    for (x, y, n, r, t) in P:
        if t == 1: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T2")
    for (x, y, n, r, t) in P:
        if t == 2: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T3")
    for (x, y, n) in V: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines += ["T0", "M30"]
    return "\n".join(lines) + "\n"
files = {f"{NAME}.GTL": layer_copper('F'), f"{NAME}.GBL": layer_copper('B'),
         f"{NAME}.GTS": layer_mask(), f"{NAME}.GBS": layer_mask(),
         f"{NAME}.GTO": layer_silk(), f"{NAME}.GKO": layer_edge(), f"{NAME}.TXT": drill_file()}
for fn, data in files.items(): open(os.path.join(OUT, fn), 'w').write(data)
zip_path = os.path.join(OUT, f"{NAME}_gerber.zip")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for fn, data in files.items(): z.writestr(fn, data)
print("wrote", zip_path)
