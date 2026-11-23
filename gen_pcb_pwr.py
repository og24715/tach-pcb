#!/usr/bin/env python3
"""BIKE POWER v1 -- bike 12V -> 5V supply board for the RP2040 meter.
64x32mm, all through-hole. Key-switched +12V in (J1) -> PTC polyfuse (F1)
-> reverse-polarity diode (D1 1N4007) -> VIN rail with 470uF (C1) and
TVS P4KE15A (D2) to GND -> ROHM BP5293-50 module (U1, 5V/1A) -> 5V out
(J2) with 100uF (C2). Frame: origin bottom-left, x right, y up (Gerber).
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "bike_power_v1"
BW, BH = 64.0, 32.0

P = []   # pads: (x, y, net, radius, drill_tool)
def pad(x, y, net, r=0.85, tool=2): P.append((x, y, net, r, tool))
T = []   # traces: (x1,y1,x2,y2,w,net,layer)
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
V = []   # vias (x, y, net) -- none needed; layer changes happen at TH pads
HOLES = [(3, 29.5, 3.2), (61, 29.5, 3.2)]  # NPTH mounting holes (x, y, drill)

# ---- parts (pad 1 = upper / left, as in the KiCad classes) ----
pad(3, 25, 'VIN_RAW'); pad(3, 22.5, 'GND')            # J1 JST-XH IN (+12V key / GND)
pad(10.5, 25, 'VIN_RAW'); pad(10.5, 19.92, 'MID')     # F1 PTC polyfuse
pad(14, 19.92, 'MID'); pad(24.16, 19.92, 'VIN')       # D1 1N4007 (anode -> cathode)
pad(28, 19.92, 'VIN'); pad(28, 14.84, 'GND')          # C1 470uF/35V (+ / -)
pad(36, 21, 'VIN'); pad(36, 15.92, 'GND')             # D2 TVS P4KE15A (cathode / anode)
pad(38, 11, 'VIN'); pad(40.54, 11, 'GND'); pad(43.08, 11, 'OUT5V')  # U1 BP5293-50 (IN/GND/OUT)
pad(54, 11, 'OUT5V'); pad(54, 8.46, 'GND')            # C2 100uF/10V (+ / -)
pad(60.5, 11, 'OUT5V'); pad(60.5, 8.5, 'GND')         # J2 JST-XH OUT (+5V / GND)

# ---- traces ----
tr(3, 25, 10.5, 25, 1.0, 'VIN_RAW')                   # J1 -> F1
tr(10.5, 19.92, 14, 19.92, 1.0, 'MID')                # F1 -> D1
tr(24.16, 19.92, 38, 19.92, 1.2, 'VIN')               # VIN rail (C1 on it)
tr(36, 19.92, 36, 21, 1.0, 'VIN')                     # VIN stub up to D2 cathode
tr(38, 19.92, 38, 11, 1.0, 'VIN', 'F')                # VIN drop to U1 IN
tr(43.08, 11, 60.5, 11, 1.0, 'OUT5V')                 # U1 OUT -> C2 -> J2
tr(3, 4.5, 60.5, 4.5, 1.6, 'GND')                     # GND bus
tr(3, 22.5, 3, 4.5, 1.0, 'GND')                       # J1 GND drop
tr(28, 14.84, 28, 4.5, 1.0, 'GND')                    # C1 GND drop
tr(36, 15.92, 36, 4.5, 1.0, 'GND')                    # D2 GND drop
tr(40.54, 11, 40.54, 4.5, 1.0, 'GND')                 # U1 GND drop
tr(54, 8.46, 54, 4.5, 1.0, 'GND')                     # C2 GND drop
tr(60.5, 8.5, 60.5, 4.5, 1.0, 'GND')                  # J2 GND drop
V.append((38, 19.92, 'VIN'))                          # layer change B->F at the rail end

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
    if x - r < 0.2 or x + r > BW - 0.2 or y - r < 0.2 or y + r > BH - 0.2:
        errs.append(f"pad-edge {n}@({x},{y})")
    for t in T:
        if t[5] != n and pt_seg(x, y, t[0], t[1], t[2], t[3]) < r + t[4] / 2 + 0.3:
            errs.append(f"pad-trace {n}@({x},{y}) vs {t[5]} {t[:4]} L{t[6]}")
for i in range(len(T)):
    for j in range(i + 1, len(T)):
        a, b = T[i], T[j]
        if a[6] == b[6] and a[5] != b[5] and seg_seg(a, b) < a[4] / 2 + b[4] / 2 + 0.3:
            errs.append(f"trace-trace {a[5]} {a[:4]} vs {b[5]} {b[:4]} L{a[6]}")
for t in T:
    for s in range(21):
        x = t[0] + (t[2] - t[0]) * s / 20; y = t[1] + (t[3] - t[1]) * s / 20
        if x - t[4] / 2 < 0.1 or x + t[4] / 2 > BW - 0.1 or y - t[4] / 2 < 0.1 or y + t[4] / 2 > BH - 0.1:
            errs.append(f"trace-edge {t[5]} near ({x:.1f},{y:.1f})"); break
for (hx, hy, hd) in HOLES:
    hr = hd / 2
    for (x, y, n, r) in allpads:
        if math.hypot(x - hx, y - hy) < r + hr + 0.3:
            errs.append(f"hole-pad {n}@({x},{y}) vs hole@({hx},{hy})")
    for t in T:
        if pt_seg(hx, hy, t[0], t[1], t[2], t[3]) < hr + t[4] / 2 + 0.3:
            errs.append(f"hole-trace {t[5]} {t[:4]} vs hole@({hx},{hy})")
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
    s += text(8, 29.6, "BIKE POWER V1", 0.17)
    s += text(6.5, 23.3, "IN", 0.13)
    s += text(52, 13.2, "OUT", 0.13)
    for (hx, hy, hd) in HOLES: s += circle(hx, hy, hd + 0.8)
    return s + "M02*\n"
def layer_edge():
    return HDR + poly([(0, 0), (BW, 0), (BW, BH), (0, BH)]) + "M02*\n"
def drill_file():
    lines = ["M48", "METRIC,TZ,000.000", "T1C0.900", "T2C3.200", "T3C0.800", "%", "G90", "G05", "T1"]
    for (x, y, n, r, t) in P: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T3")
    for (x, y, n) in V: lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("T2")
    for (hx, hy, hd) in HOLES: lines.append(f"X{hx:.3f}Y{hy:.3f}")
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
