#!/usr/bin/env python3
"""BIKE INPUT v2 -- integrated bike input board (NOT docked; harness to meter).
Circuits: TACH (proven v1 topology), VBAT divider, TEMP thermistor input,
YPVS divider (spare). 2-layer, all through-hole, traces hand-routed:
B.Cu = horizontal runs + GND buses, F.Cu = vertical jogs + 3V3 rail.
Outputs JLCPCB-ready Gerbers + drill in this directory.
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "bike_input_v2"
W, H = 72.0, 42.0

# ---------------- geometry model ----------------
# pads: (x, y, net)  all component holes drill 0.9 / pad 1.7
P = []
def pad(x, y, net): P.append((x, y, net))
# traces: (x1, y1, x2, y2, width, net, layer) layer 'B' or 'F'
T = []
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
# vias: (x, y, net) drill 0.8 / pad 1.5 both layers
V = []
def via(x, y, net): V.append((x, y, net))
# NPTH mounting holes (x, y, drill)
HOLES = [(3.5, 39.0, 3.2), (36.0, 39.5, 3.2), (68.5, 39.0, 3.2), (69.0, 8.0, 3.2)]

# ---- connectors ----
# J1 TACH in (JST-XH 2P) x=4: SIG 33 / GND 30.5
pad(4, 34, 'TACH_IN'); pad(4, 31.5, 'GND')
# J2 VBAT in x=4: 12V 26 / GND 23.5
pad(4, 26, 'VBAT_IN'); pad(4, 23.5, 'GND')
# J3 TEMP in x=4: SENS 18 / GND 15.5
pad(4, 18, 'TEMP_IN'); pad(4, 15.5, 'GND')
# J4 YPVS in (plain pads) : SIG (6,10.5) / GND (6,7.5)
pad(6, 10.5, 'YPVS_IN'); pad(6, 7.5, 'GND')
# J5 to meter (JST-XH 6P) x=67: TACH 33 / VBAT 30.5 / TEMP 28 / YPVS 25.5 / 3V3 23 / GND 20.5
pad(67, 34, 'TACH_OUT'); pad(67, 31.5, 'VBAT_ADC'); pad(67, 29, 'TEMP_ADC')
pad(67, 26.5, 'YPVS_ADC'); pad(67, 24, '3V3'); pad(67, 21.5, 'GND')

# ---- TACH row y=33 (same topology as v1) ----
pad(8, 34, 'TACH_IN'); pad(18.16, 34, 'NODE_A')          # R1 100k axial
pad(22, 34, 'NODE_A'); pad(22, 28.92, 'GND')             # D1 zener 3.3V
pad(26, 34, 'NODE_A'); pad(26, 28.92, 'GND')             # C1 1nF
pad(30, 34, 'NODE_A'); pad(30, 28.92, 'GND')             # C2 spare cap
pad(34, 34, 'NODE_A'); pad(44.16, 34, 'TACH_OUT')        # R3 10k axial
pad(48, 34, 'TACH_OUT'); pad(48, 28.92, 'GND')           # R4 spare pull-down
tr(4, 34, 8, 34, 0.7, 'TACH_IN'); tr(18.16, 34, 34, 34, 0.7, 'NODE_A')
tr(44.16, 34, 67, 34, 0.7, 'TACH_OUT')
tr(22, 28.92, 52, 28.92, 1.0, 'GND')                     # tach GND stub -> trunk

# ---- VBAT row y=26 ----
pad(8, 26, 'VBAT_IN'); pad(18.16, 26, 'NODE_B')          # R5 100k axial
pad(22, 26, 'NODE_B'); pad(22, 20.92, 'GND')             # R6 27k divider bottom
pad(26, 26, 'NODE_B'); pad(26, 20.92, 'GND')             # C3 100nF filter
pad(30, 26, 'NODE_B'); pad(30, 20.92, 'GND')             # D2 zener 3.3V clamp
pad(38, 26, 'NODE_B'); pad(48.16, 26, 'VBAT_ADC')        # R7 1k series
pad(50, 26, 'VBAT_ADC'); pad(50, 20.92, 'GND')           # C4 100nF at ADC side
tr(4, 26, 8, 26, 0.7, 'VBAT_IN'); tr(18.16, 26, 38, 26, 0.7, 'NODE_B')
tr(48.16, 26, 57.5, 26, 0.7, 'VBAT_ADC')
tr(22, 20.92, 52, 20.92, 1.0, 'GND')                     # vbat GND stub -> trunk
via(57.5, 26, 'VBAT_ADC'); via(57.5, 31.5, 'VBAT_ADC')
tr(57.5, 26, 57.5, 31.5, 0.7, 'VBAT_ADC', 'F')
tr(57.5, 31.5, 67, 31.5, 0.7, 'VBAT_ADC')

# ---- TEMP row y=18 ----
pad(24, 18, 'TEMP_IN'); pad(24, 23.08, '3V3')            # R8 pull-up A 3.3k
pad(28, 18, 'TEMP_IN'); pad(28, 23.08, '3V3')            # R9 pull-up B spare (10k)
pad(36, 18, 'TEMP_IN'); pad(36, 12.92, 'GND')            # C5 100nF filter
pad(40, 18, 'TEMP_IN'); pad(40, 12.92, 'GND')            # D3 zener 3.3V clamp
pad(44, 18, 'TEMP_IN'); pad(54.16, 18, 'TEMP_ADC')       # R10 1k series
tr(4, 18, 44, 18, 0.7, 'TEMP_IN')
tr(54.16, 18, 61, 18, 0.7, 'TEMP_ADC')
tr(36, 12.92, 52, 12.92, 1.0, 'GND')                     # temp GND stub -> trunk
via(61, 18, 'TEMP_ADC'); via(61, 29, 'TEMP_ADC')
tr(61, 18, 61, 29, 0.7, 'TEMP_ADC', 'F')
tr(61, 29, 67, 29, 0.7, 'TEMP_ADC')
# 3V3 rail: J5 pin -> B.Cu y=23 -> via up -> F.Cu y=24.08 across pull-up tops
tr(50, 24, 67, 24, 0.7, '3V3'); tr(50, 24, 50, 24.08, 0.7, '3V3')
via(50, 24.08, '3V3')
tr(24, 24.08, 50, 24.08, 0.7, '3V3', 'F')

# ---- YPVS row y=10.5 ----
pad(10, 10.5, 'YPVS_IN'); pad(20.16, 10.5, 'NODE_Y')     # R11 10k axial
pad(24, 10.5, 'NODE_Y'); pad(24, 5.42, 'GND')            # R12 10k divider bottom
pad(28, 10.5, 'NODE_Y'); pad(28, 5.42, 'GND')            # C6 100nF filter
pad(32, 10.5, 'NODE_Y'); pad(42.16, 10.5, 'YPVS_ADC')    # R13 1k series
tr(6, 10.5, 10, 10.5, 0.7, 'YPVS_IN'); tr(20.16, 10.5, 32, 10.5, 0.7, 'NODE_Y')
tr(42.16, 10.5, 64, 10.5, 0.7, 'YPVS_ADC')
tr(24, 5.42, 28, 5.42, 1.0, 'GND'); tr(26, 5.42, 26, 4.6, 1.0, 'GND')  # into bus
via(64, 10.5, 'YPVS_ADC'); via(64, 26.5, 'YPVS_ADC')
tr(64, 10.5, 64, 26.5, 0.7, 'YPVS_ADC', 'F')
tr(64, 26.5, 67, 26.5, 0.7, 'YPVS_ADC')

# ---- GND system ----
tr(1, 4, 71, 4, 1.6, 'GND')                              # bottom bus
tr(1.6, 4.8, 1.6, 36, 1.2, 'GND')                        # left trunk (bike-side GNDs)
for gy in (31.5, 23.5, 15.5):
    tr(2.2, gy, 4, gy, 1.0, 'GND')
tr(2.2, 7.5, 6, 7.5, 1.0, 'GND')                         # J4 GND stub
tr(52, 6, 52, 28.92, 1.2, 'GND', 'F')                    # right trunk (top layer)
via(52, 6, 'GND'); via(52, 12.92, 'GND'); via(52, 20.92, 'GND'); via(52, 28.92, 'GND')
tr(52, 4.6, 52, 6, 1.2, 'GND')        # trunk down to bus
tr(66, 4.8, 66, 21.5, 1.2, 'GND')                        # J5 GND pin down to bus

# ---------------- self-check ----------------
def pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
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
allpads = [(x, y, n, 0.85) for (x, y, n) in P] + [(x, y, n, 0.75) for (x, y, n) in V]
for i in range(len(allpads)):
    for j in range(i + 1, len(allpads)):
        (x1, y1, n1, r1), (x2, y2, n2, r2) = allpads[i], allpads[j]
        if n1 != n2 and math.hypot(x1 - x2, y1 - y2) < r1 + r2 + 0.3:
            errs.append(f"pad-pad {n1}@({x1},{y1}) vs {n2}@({x2},{y2})")
for (x, y, n, r) in allpads:
    for t in T:
        if t[5] != n and pt_seg(x, y, t[0], t[1], t[2], t[3]) < r + t[4] / 2 + 0.3:
            errs.append(f"pad-trace {n}@({x},{y}) vs {t[5]} {t[:4]} L{t[6]}")
for i in range(len(T)):
    for j in range(i + 1, len(T)):
        a, b = T[i], T[j]
        if a[6] == b[6] and a[5] != b[5] and seg_seg(a, b) < a[4] / 2 + b[4] / 2 + 0.3:
            errs.append(f"trace-trace {a[5]} {a[:4]} vs {b[5]} {b[:4]} L{a[6]}")
for (hx, hy, hd) in HOLES:
    for (x, y, n, r) in allpads:
        if math.hypot(hx - x, hy - y) < hd / 2 + r + 0.3:
            errs.append(f"hole-pad {n}@({x},{y}) vs hole@({hx},{hy})")
    for t in T:
        if pt_seg(hx, hy, t[0], t[1], t[2], t[3]) < hd / 2 + t[4] / 2 + 0.3:
            errs.append(f"hole-trace {t[5]} {t[:4]} vs hole@({hx},{hy})")
print("SELF-CHECK:", "OK - all clearances >= 0.3mm" if not errs else "FAIL")
for e in errs: print("  !!", e)
if errs: raise SystemExit(1)

# ---------------- gerber writers (same core as v1) ----------------
def F(v): return f"{v * 10000:.0f}"
def rect(x, y, w, h): return [(x - w/2, y - h/2), (x + w/2, y - h/2), (x + w/2, y + h/2), (x - w/2, y + h/2)]
def poly(pts):
    s = f"G54D11*G36*X{F(pts[0][0])}Y{F(pts[0][1])}D02*"
    for (x, y) in pts[1:]: s += f"X{F(x)}Y{F(y)}D01*"
    return s + f"X{F(pts[0][0])}Y{F(pts[0][1])}D01*G37*"
def circle(x, y, d):
    pts = [(x + d/2 * math.cos(math.radians(a)), y + d/2 * math.sin(math.radians(a))) for a in range(0, 360, 15)]
    return poly(pts)
HDR = "%FSLAX34Y34*%\n%MOMM*%\n%ADD11R,0.100X0.100*%\n"
def trace_poly(t):
    x1, y1, x2, y2, w = t[:5]
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    s = poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)])
    return s + circle(x1, y1, w) + circle(x2, y2, w)
def layer_copper(layer):
    s = HDR
    for (x, y, n) in P: s += circle(x, y, 1.7)
    for (x, y, n) in V: s += circle(x, y, 1.5)
    for t in T:
        if t[6] == layer: s += trace_poly(t)
    return s + "M02*\n"
def layer_mask():
    s = HDR
    for (x, y, n) in P: s += circle(x, y, 2.1)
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
 ' ': ["     ","     ","     ","     ","     ","     ","     "], '>': ["#    "," #   ","  #  ","   # ","  #  "," #   ","#    "],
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
    s += text(6, 37.6, "BIKE INPUT V2", 0.22)
    s += text(8, 36.3, "TACH IN", 0.15); s += text(8, 28.3, "VBAT IN", 0.15)
    s += text(8, 20.3, "TEMP IN", 0.15); s += text(10, 13.3, "YPVS", 0.15)
    s += text(52, 35.3, "TO METER", 0.15)
    s += text(9.5, 36.0, "R1", 0.11); s += text(20.6, 35.6, "D1", 0.11)
    s += text(56, 32.9, "TACH", 0.11); s += text(56, 30.4, "VBAT", 0.11)
    s += text(56, 27.9, "TEMP", 0.11); s += text(56, 25.4, "YPVS", 0.11)
    for (hx, hy, hd) in HOLES: s += circle(hx, hy, hd + 0.8)
    return s + "M02*\n"
def layer_edge():
    return HDR + poly([(0, 0), (W, 0), (W, H), (0, H)]) + "M02*\n"
def drill_file():
    lines = ["M48", "METRIC,TZ,000.000", "T1C0.800", "T2C0.900", "T3C3.200", "%", "G90", "G05", "T1"]
    for (x, y, n) in V: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T2")
    for (x, y, n) in P: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T3")
    for (hx, hy, hd) in HOLES: lines.append(f"X{hx:.3f}Y{hy:.3f}")
    lines += ["T0", "M30"]
    return "\n".join(lines) + "\n"
files = {f"{NAME}.GTL": layer_copper('F'), f"{NAME}.GBL": layer_copper('B'),
         f"{NAME}.GTS": layer_mask(), f"{NAME}.GBS": layer_mask(),
         f"{NAME}.GTO": layer_silk(), f"{NAME}.GKO": layer_edge(), f"{NAME}.TXT": drill_file()}
for fn, data in files.items():
    open(os.path.join(OUT, fn), 'w').write(data)
zip_path = os.path.join(OUT, f"{NAME}_gerber.zip")
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for fn, data in files.items(): z.writestr(fn, data)
print("wrote", zip_path)
