#!/usr/bin/env python3
"""TACH DOCK v1 -- docking tach carrier for Waveshare RP2040-LCD-1.28.
Disc D36.5 (same outline as the Waveshare board). Two 2x10 hole fields match
the board's back headers (centerlines x=4.75 / 31.75 in board frame, rows
centred 1.65mm toward USB from disc centre). Only GP15 + GND are routed;
all other pins are no-connect pads. Tach circuit = v1 topology.
Pinout per PINOUT.md (odd pins = OUTER column, even = INNER column).
Frame: origin at square corner, disc centre (18.25,18.25), USB toward -y.
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "tach_dock_v1"
CX, CY, R = 18.25, 18.25, 18.25

P = []   # pads: (x, y, net, radius, drill_tool)
def pad(x, y, net, r=0.85, tool=2): P.append((x, y, net, r, tool))
T = []   # traces: (x1,y1,x2,y2,w,net,layer)
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
V = [(29.6, 23.92, 'GND')]  # vias (x, y, net) r0.75 drill 0.8

# ---- header hole fields (all 40 holes; drill 1.0, pad D1.3) ----
H1 = {1:'GP8',2:'GP0',3:'GP9',4:'GP1',5:'GP10',6:'GP2',7:'GP11',8:'GP3',9:'GP12',10:'GP4',
      11:'GP13',12:'GP5',13:'GP14',14:'GP6',15:'GP15',16:'GP7',17:'SWCLK',18:'VSYS',19:'SWDIO',20:'GND'}
H2 = {1:'GP24',2:'GP16',3:'GP25',4:'GP17',5:'GP26',6:'GP18',7:'GP27',8:'GP19',9:'GP28',10:'GP20',
      11:'GP29',12:'GP21',13:'RUN',14:'GP22',15:'BOOT',16:'GP23',17:'ADC_AVDD',18:'VSYS',19:'GND',20:'GND'}
ROW0 = 10.885  # bottom row y (USB side); rows k=0..9, pitch 1.27
# Selective drilling: full 40-hole fields at 1.27 pitch would force pads so
# small (D1.15 / 0.12mm gaps) that they sit at the fab limit. Only the pins
# actually used + spread-out mechanical dummy pins get holes (no two drilled
# holes orthogonally adjacent). Unused positions have no hole and no pad.
def h1pos(p):
    k = (p - 1) // 2
    return (32.385 if p % 2 else 31.115), ROW0 + k * 1.27
def h2pos(p):
    k = (19 - p) // 2 if p % 2 else (20 - p) // 2
    return (4.115 if p % 2 else 5.385), ROW0 + k * 1.27
for p in (3, 12):   # H1 mechanical dummies (no-connect)
    x, y = h1pos(p); pad(x, y, f'NC_H1_{p}', 0.65, 1)
x, y = h1pos(15); pad(x, y, 'GP15', 0.65, 1)
x, y = h1pos(20); pad(x, y, 'GND', 0.65, 1)
for p in (1, 10):   # H2 mechanical dummies (no-connect)
    x, y = h2pos(p); pad(x, y, f'NC_H2_{p}', 0.65, 1)
x, y = h2pos(20); pad(x, y, 'GND', 0.65, 1)

# ---- tach circuit (top band + bottom input) ----
pad(12, 3.6, 'TACH_IN'); pad(14.5, 3.6, 'GND')            # J1 JST-XH 2P at rim
pad(12, 29, 'TACH_IN'); pad(22.16, 29, 'NODE_A')          # R1 100k
pad(23.5, 29, 'NODE_A'); pad(23.5, 23.92, 'GND')          # D1 zener 3.3V
pad(26, 29, 'NODE_A'); pad(26, 23.92, 'GND')              # C1 1nF
pad(28.5, 29, 'NODE_A'); pad(28.5, 18.84, 'GP15')         # R3 10k (output net = GP15 hole)
tr(12, 3.6, 12, 29, 0.7, 'TACH_IN', 'F')                  # input riser (top layer)
tr(22.16, 29, 28.5, 29, 0.7, 'NODE_A')                    # node A rail
tr(23.5, 23.92, 29.6, 23.92, 1.0, 'GND')                  # GND stub to via
tr(29.6, 23.92, 29.6, 22.315, 0.5, 'GND', 'F')            # GND jog to H1-20
tr(29.6, 22.315, 31.115, 22.315, 0.5, 'GND', 'F')
tr(5.385, 10.885, 14.5, 10.885, 0.7, 'GND')              # H2-20 GND feed
tr(14.5, 10.885, 14.5, 3.6, 0.7, 'GND')                  # down to J1 GND pad
tr(14.5, 3.6, 14.5, 23.92, 0.7, 'GND', 'F')               # J1 GND riser
tr(14.5, 23.92, 23.5, 23.92, 0.7, 'GND', 'F')
# GP15 escape: R3 bottom -> south -> east under the field -> north up the outer corridor -> GP15 hole
tr(28.5, 18.84, 28.5, 9.9, 0.6, 'GP15')
tr(28.5, 9.9, 33.9, 9.9, 0.5, 'GP15')
tr(33.9, 9.9, 33.9, 19.775, 0.6, 'GP15')
tr(33.9, 19.775, 32.385, 19.775, 0.5, 'GP15')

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
    s += text(9.5, 33.2, "TACH DOCK V1", 0.17)
    s += text(12.6, 1.3, "IN", 0.13)
    for (fx0, fx1) in ((3.2, 6.3), (30.2, 33.3)):  # header field outlines
        s += poly(rect((fx0 + fx1) / 2, 10.0, fx1 - fx0, 0.25))
        s += poly(rect((fx0 + fx1) / 2, 23.2, fx1 - fx0, 0.25))
        s += poly(rect(fx0, 16.6, 0.25, 13.45))
        s += poly(rect(fx1, 16.6, 0.25, 13.45))
    s += circle(32.385, 10.885, 1.6)  # H1 pin-1 position dot
    s += circle(4.115, 22.315, 1.6)   # H2 pin-1 position dot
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
