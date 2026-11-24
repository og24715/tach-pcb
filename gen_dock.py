#!/usr/bin/env python3
"""TACH DOCK -- docking carrier for Waveshare RP2040-LCD-1.28, laid out
from RUNBOOK.md: tach input (J1 -> R1 -> node A [D1, C1] -> R3 -> GP15)
+ bike power (J2 -> F1 -> D2 -> VIN [D3, C2] -> U1 BP5293-50 -> VSYS).
Frame: origin at square corner, disc centre (18.25,18.25), USB toward -y.
Parts face = F.Cu (away from the Waveshare board).
Bands south -> north: J2/J1 at the USB rim, F1 lying E-W, C3/C2 cans,
D3/D2 standing, U1 across the north cap; tach parts in the east column.
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "tach_dock"
CX, CY, R = 18.25, 18.25, 18.25
HDR_OFFSET = 1.65   # header row centre toward USB: photo estimate (RUNBOOK open item 1), swap in the measured value
MAX_HEIGHT = 19.8   # below the parts face; the case assumes this (RUNBOOK)

P = []   # pads: (x, y, net, radius, drill_tool)
T = []   # traces: (x1,y1,x2,y2,w,net,layer)
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
V = []   # vias (x, y, net): none needed
PARTS = {}  # ref -> (value, kicad footprint class, [(num, x, y, net)])
def part(ref, value, cls, pads, r=0.85, tool=2):
    PARTS[ref] = (value, cls, pads)
    for (num, x, y, net) in pads: P.append((x, y, net, r, tool))
BODY = []  # real part outlines: (ref, x0, y0, x1, y1, corner_radius, height); a circle is a zero-size rect + radius
def body(ref, x0, y0, x1, y1, r, h): BODY.append((ref, x0, y0, x1, y1, r, h))

# ---- header holes (8 drilled; a full 1.27mm field is not manufacturable) ----
ROW0 = CY - HDR_OFFSET - 4.5 * 1.27
def h1pos(p):
    k = (p - 1) // 2
    return (32.385 if p % 2 else 31.115), ROW0 + k * 1.27
def h2pos(p):
    k = (19 - p) // 2 if p % 2 else (20 - p) // 2
    return (4.115 if p % 2 else 5.385), ROW0 + k * 1.27
part('H1', 'HDR RIGHT', 'HDR_H1', [('3', *h1pos(3), 'NC_H1_3'), ('12', *h1pos(12), 'NC_H1_12'),
                                   ('15', *h1pos(15), 'GP15'), ('20', *h1pos(20), 'GND')], 0.65, 1)
part('H2', 'HDR LEFT', 'HDR_H2B', [('1', *h2pos(1), 'NC_H2_1'), ('10', *h2pos(10), 'NC_H2_10'),
                                   ('18', *h2pos(18), 'VSYS'), ('19', *h2pos(19), 'GND')], 0.65, 1)
GPX, GPY = h1pos(15); G20X, G20Y = h1pos(20); VSX, VSY = h2pos(18); G19X, G19Y = h2pos(19)

# ---- connectors at the USB rim (JST-XH B2B: 7.4 x 5.75; with pin 1 on the west the pin row is
# 3.4 from the south wall and 2.35 from the north wall) ----
part('J2', 'XH-2P +12V', 'CONN_2P_H', [('1', 13.15, 5.35, 'VIN_RAW'), ('2', 15.65, 5.35, 'GND')])
part('J1', 'XH-2P TACH', 'CONN_2P_H', [('1', 20.85, 5.35, 'TACH_IN'), ('2', 23.35, 5.35, 'GND')])
body('J2', 10.7, 1.95, 18.1, 7.7, 0, 7.0)
body('J1', 18.4, 1.95, 25.8, 7.7, 0, 7.0)

# ---- power ----
# F1 MF-RX135/72: disc D12.26 x 3.1 standing on a 5.1 pitch, 18.26 tall, lead D0.81 -> 1.0 drill
part('F1', 'PTC MF-RX135/72', 'PTC_5.1_H', [('1', 10.18, 9.7, 'VIN_RAW'), ('2', 15.28, 9.7, 'MID')], 0.95, 1)
body('F1', 6.6, 8.15, 18.86, 11.25, 0, 18.26)
# DO-41 standing, body on the south (cathode) pad; lead up to D0.86 -> 1.0 drill
part('D3', 'TVS P4KE15A', 'DO41_V', [('1', 8.6, 19.6, 'VIN'), ('2', 8.6, 24.68, 'GND')], 0.9, 1)
part('D2', '1N4007', 'DO41_V', [('1', 12.6, 19.6, 'VIN'), ('2', 12.6, 24.68, 'MID')], 0.9, 1)
for ref, x in (('D3', 8.6), ('D2', 12.6)):
    body(ref, x, 19.6, x, 19.6, 1.35, 9.0); body(ref, x, 24.68, x, 24.68, 0.45, 9.0)
part('C3', '100uF 16V', 'RADIAL_2.54', [('1', 10, 16.07, 'VSYS'), ('2', 10, 13.53, 'GND')])
part('C2', '100uF 35V', 'RADIAL_2.54', [('1', 16.8, 16.07, 'VIN'), ('2', 16.8, 13.53, 'GND')])
body('C3', 10, 14.8, 10, 14.8, 3.15, 11.5); body('C2', 16.8, 14.8, 16.8, 14.8, 3.15, 11.5)
# U1 BP5293-50 (datasheet Fig.31): 17.0 wide with pin 1 6.7 from the west edge,
# 7.2 thick = 1.75 on the marking (south) side of the pins + 5.45 north.
# Height uses the RUNBOOK figure (3.0 float + 16.8).
part('U1', 'BP5293-50', 'SIP3_2.54', [('1', 16.8, 28.3, 'VIN'), ('2', 19.34, 28.3, 'GND'), ('3', 21.88, 28.3, 'VSYS')])
body('U1', 16.8 - 6.7, 28.3 - 1.75, 16.8 - 6.7 + 17.0, 28.3 + 5.45, 0, 3.0 + 16.8)

# ---- tach input (east column) ----
part('R1', '100k', 'AXIAL_10.16_V', [('1', 21.9, 19.56, 'NODE_A'), ('2', 21.9, 9.4, 'TACH_IN')])
body('R1', 20.65, 11.33, 23.15, 17.63, 0, 2.5)
part('D1', 'ZENER 3.3V', 'VERT_5.08', [('1', 24.6, 19.56, 'NODE_A'), ('2', 24.6, 14.48, 'GND')])
body('D1', 24.6, 14.48, 24.6, 19.56, 0.95, 7.0)
part('C1', '1nF', 'VERT_5.08', [('1', 27.5, 19.56, 'NODE_A'), ('2', 27.5, 14.48, 'GND')])
body('C1', 26.0, 14.52, 29.0, 19.52, 0, 6.0)
part('R3', '10k', 'AXIAL_7.62_H', [('1', 21.2, 23.2, 'NODE_A'), ('2', 28.82, 23.2, 'GP15')])
body('R3', 21.86, 21.95, 28.16, 24.45, 0, 2.5)

# ---- routing: F = parts face, B = Waveshare face ----
tr(13.15, 5.35, 13.15, 6.73, 1.0, 'VIN_RAW', 'F')          # J2-1 -> F1
tr(13.15, 6.73, 10.18, 9.7, 1.0, 'VIN_RAW', 'F')
tr(15.28, 9.7, 14.4, 10.58, 0.8, 'MID')                   # F1 -> D2 anode, up between the two cans
tr(14.4, 10.58, 14.4, 24.68, 0.8, 'MID')
tr(14.4, 24.68, 12.6, 24.68, 0.8, 'MID')
tr(8.6, 19.6, 16.8, 19.6, 1.0, 'VIN', 'F')                # D3/D2 cathodes -> VIN column
tr(16.8, 16.07, 16.8, 28.3, 1.0, 'VIN', 'F')              # C2+ -> U1-1
tr(21.88, 28.3, 21.88, 26.4, 0.8, 'VSYS')                 # U1-3 -> west -> C3+ / H2-18
tr(21.88, 26.4, 6.9, 26.4, 0.8, 'VSYS')
tr(6.9, 26.4, 6.9, 15.2, 0.8, 'VSYS')
tr(6.9, 15.2, VSX, 15.2 - (6.9 - VSX), 0.8, 'VSYS')
tr(VSX, 15.2 - (6.9 - VSX), VSX, VSY, 0.8, 'VSYS')
tr(6.9, 16.07, 10, 16.07, 0.8, 'VSYS')
tr(8.2, 12.0, 27.5, 12.0, 1.0, 'GND', 'F')                # GND bus under the cans
for x, y in ((10, 13.53), (16.8, 13.53), (24.6, 14.48), (27.5, 14.48)):
    tr(x, y, x, 12.0, 1.0, 'GND', 'F')
tr(19.34, 28.3, 19.34, 12.0, 1.0, 'GND', 'F')             # U1-2 spine
tr(8.2, 12.0, 6.6, 10.2, 0.8, 'GND', 'F')                 # -> H2-19
tr(6.6, 10.2, G19X, G19Y, 0.8, 'GND', 'F')
tr(8.6, 24.68, 10.6, 26.68, 0.8, 'GND', 'F')              # D3 anode: loop north of the U1 pins
tr(10.6, 26.68, 10.6, 29.2, 0.8, 'GND', 'F')
tr(10.6, 29.2, 11.5, 30.1, 0.8, 'GND', 'F')
tr(11.5, 30.1, 19.34, 30.1, 0.8, 'GND', 'F')
tr(19.34, 30.1, 19.34, 28.3, 0.8, 'GND', 'F')
tr(27.5, 14.48, 29.3, 16.28, 0.8, 'GND', 'F')             # -> H1-20
tr(29.3, 16.28, 29.3, 20.5, 0.8, 'GND', 'F')
tr(29.3, 20.5, G20X, G20Y, 0.8, 'GND', 'F')
tr(15.65, 5.35, 15.65, 7.1, 1.0, 'GND')                   # J2-2 / J1-2 -> D1 anode
tr(15.65, 7.1, 23.35, 7.1, 1.0, 'GND')
tr(23.35, 5.35, 23.35, 7.1, 1.0, 'GND')
tr(23.35, 7.1, 24.6, 8.35, 1.0, 'GND')
tr(24.6, 8.35, 24.6, 14.48, 1.0, 'GND')
tr(20.85, 5.35, 20.85, 8.35, 0.7, 'TACH_IN', 'F')          # J1-1 -> R1
tr(20.85, 8.35, 21.9, 9.4, 0.7, 'TACH_IN', 'F')
tr(21.9, 19.56, 27.5, 19.56, 0.7, 'NODE_A')               # node A rail
tr(21.2, 23.2, 21.2, 20.26, 0.7, 'NODE_A')
tr(21.2, 20.26, 21.9, 19.56, 0.7, 'NODE_A')
tr(28.82, 23.2, 29.6, 22.42, 0.6, 'GP15')                 # R3 -> H1-15
tr(29.6, 22.42, 29.6, GPY, 0.6, 'GP15')
tr(29.6, GPY, GPX, GPY, 0.6, 'GP15')

# ---- silk: real part outlines, "ref value" labels, orientation marks ----
# Text is (x, y of the lower-left corner, string, scale); a glyph cell is 6 x 7 scale units.
SILK_TEXT = [(13.95, 34.4, 'TACH DOCK', 0.16),
             (5.3, 6.3, 'J2 12V', 0.15), (26.3, 7.6, 'J1', 0.15), (26.3, 6.3, 'TACH', 0.15),
             (11.6, 31.0, 'U1 BP5293-50', 0.2), (14.7, 27.7, '1', 0.15),      # '1' = U1 pin 1 (VIN)
             (6.95, 9.2, 'F1', 0.15), (11.45, 9.2, 'PTC', 0.15),
             (7.1, 14.3, 'C3', 0.15), (2.9, 14.9, '100u', 0.15), (2.9, 13.5, '16V', 0.15),
             (18.05, 14.3, 'C2', 0.15), (15.5, 24.4, 'C2', 0.15), (15.5, 23.0, '100u', 0.15), (15.5, 21.6, '35V', 0.15),
             (11.2, 15.55, '+', 0.15), (14.4, 15.55, '+', 0.15),              # + = north pad of C3 / C2
             (7.78, 22.35, 'D3', 0.15), (7.33, 21.1, 'TVS', 0.15), (11.78, 22.35, 'D2', 0.15), (10.88, 21.1, '4007', 0.15),
             (23.78, 12.0, 'D1', 0.15), (23.33, 10.6, '3V3', 0.15), (26.68, 12.0, 'C1', 0.15), (26.68, 10.6, '1n', 0.15),
             (22.55, 22.7, 'R3 10k', 0.14)]
SILK_VTEXT = [(21.41, 11.6, 'R1 100k', 0.14)]                           # reads upward; (x, y) = lower-left of its box
SILK_BAR = [(8.6, 18.25, 2.0, 0.3), (12.6, 18.25, 2.0, 0.3),            # cathode side of D3 / D2 (south)
            (24.6, 20.85, 2.0, 0.3)]                                    # cathode side of D1 (north)
SILK_DOT = [(13.15, 3.4, 1.0), (20.85, 3.4, 1.0)]                       # J2 / J1 pin 1
SILK_RING = []                                                          # (x, y, diameter), 0.15 line
# outlines from BODY, pulled in where the real edge would run over a pad's mask opening.
# J2 / J1: the housing only fits one way round. D1 and the diode lead ends sit on pads: no outline.
INSET = {'J1': (0.15, 0.15), 'J2': (0.15, 0.15), 'R3': (0.55, 0), 'C1': (0, 1.2)}
for (ref, x0, y0, x1, y1, r, h) in BODY:
    if ref == 'D1' or 0 < r < 1: continue
    if x0 == x1 and y0 == y1: SILK_RING.append((x0, y0, 2 * r)); continue
    ix, iy = INSET.get(ref, (0, 0))
    x0, y0, x1, y1 = x0 + ix, y0 + iy, x1 - ix, y1 - iy
    SILK_BAR += [((x0 + x1) / 2, y0, x1 - x0, 0.15), ((x0 + x1) / 2, y1, x1 - x0, 0.15),
                 (x0, (y0 + y1) / 2, 0.15, y1 - y0), (x1, (y0 + y1) / 2, 0.15, y1 - y0)]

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
# connectivity: every pad of a net must be joined by that net's traces
grp = list(range(len(P) + len(T)))
def find(i):
    while grp[i] != i: i = grp[i]
    return i
for ti, t in enumerate(T):
    for pi, p in enumerate(P):  # a pad anywhere on the trace is joined (THT: both layers)
        if p[2] == t[5] and pt_seg(p[0], p[1], *t[:4]) < 0.05: grp[find(pi)] = find(len(P) + ti)
    for oi, o in enumerate(T):
        if oi != ti and o[5] == t[5] and o[6] == t[6] and min(pt_seg(t[0], t[1], *o[:4]), pt_seg(t[2], t[3], *o[:4])) < 0.05:
            grp[find(len(P) + oi)] = find(len(P) + ti)
for net in sorted({p[2] for p in P if not p[2].startswith('NC_')}):
    if len({find(pi) for pi, p in enumerate(P) if p[2] == net}) != 1:
        errs.append(f"unconnected net {net}")
# real part outlines: body-body, body-edge, body vs header pins, height
def bdist(a, b):
    dx = max(a[1] - b[3], b[1] - a[3], 0); dy = max(a[2] - b[4], b[2] - a[4], 0)
    return math.hypot(dx, dy) - a[5] - b[5]
for i in range(len(BODY)):
    a = BODY[i]
    for b in BODY[i + 1:]:
        if a[0] != b[0] and bdist(a, b) < 0.3 - 1e-9: errs.append(f"body-body {a[0]} vs {b[0]}: {bdist(a, b):.2f}")
    for (x, y, n, r, t) in P[:8]:  # header pin + solder fillet
        if bdist(a, ('pin', x, y, x, y, r, 0)) < 0.3: errs.append(f"body-pin {a[0]} vs header ({x},{y})")
    if max(math.hypot(x - CX, y - CY) for x in (a[1], a[3]) for y in (a[2], a[4])) + a[5] > R - 0.2:
        errs.append(f"body-edge {a[0]}")
    if a[6] > MAX_HEIGHT: errs.append(f"height {a[0]} {a[6]} > {MAX_HEIGHT}")
# silk must stay off the pad mask openings and inside the disc
silk_boxes = [(x, y, x + 6 * sc * len(s) - sc, y + 7 * sc) for (x, y, s, sc) in SILK_TEXT]
silk_boxes += [(x, y, x + 7 * sc, y + 6 * sc * len(s) - sc) for (x, y, s, sc) in SILK_VTEXT]
silk_boxes += [(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for (x, y, w, h) in SILK_BAR]
silk_boxes += [(x - d / 2, y - d / 2, x + d / 2, y + d / 2) for (x, y, d) in SILK_DOT]
for sb in silk_boxes:
    for (x, y, n, r, t) in P:
        if bdist(('silk', *sb, 0, 0), ('pad', x, y, x, y, r + 0.2, 0)) < 0.05: errs.append(f"silk {sb} on pad ({x},{y})")
    if max(math.hypot(x - CX, y - CY) for x in (sb[0], sb[2]) for y in (sb[1], sb[3])) > R - 0.3:
        errs.append(f"silk-edge {sb}")
for (rx, ry, d) in SILK_RING:
    for (x, y, n, r, t) in P:
        if abs(math.hypot(x - rx, y - ry) - d / 2) < r + 0.2 + 0.075 + 0.05: errs.append(f"silk ring ({rx},{ry}) on pad ({x},{y})")
    if math.hypot(rx - CX, ry - CY) + d / 2 > R - 0.3: errs.append(f"silk-edge ring ({rx},{ry})")
print("SELF-CHECK:", "OK - copper/body clearances >= 0.3mm, all nets connected" if not errs else "FAIL")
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
    for (x, y, t, sc) in SILK_TEXT: s += text(x, y, t, sc)
    for (x, y, t, sc) in SILK_VTEXT:   # same glyphs turned 90 deg: tops to the west, reading upward
        for i, ch in enumerate(t.upper()):
            g = CHARS.get(ch, CHARS[' '])
            s += ''.join(poly(rect(x + r * sc, y + (6 * i + c) * sc, sc * 0.92, sc * 0.92))
                         for r in range(7) for c in range(5) if g[r][c] == '#')
    for (x, y, d) in SILK_RING:
        pts = [(x + d / 2 * math.cos(math.radians(a)), y + d / 2 * math.sin(math.radians(a))) for a in range(0, 361, 15)]
        s += ''.join(trace_poly((*p, *q, 0.15)) for p, q in zip(pts, pts[1:]))
    for (x, y, w, h) in SILK_BAR: s += poly(rect(x, y, w, h))
    for (x, y, d) in SILK_DOT: s += circle(x, y, d)
    return s + "M02*\n"
def layer_edge():
    pts = [(CX + R * math.cos(math.radians(a)), CY + R * math.sin(math.radians(a))) for a in range(0, 360, 5)]
    return HDR + poly(pts) + "M02*\n"
def drill_file():
    lines = ["M48", "METRIC,TZ,000.000", "T1C1.000", "T2C0.900", "%", "G90", "G05"]
    for tool in (1, 2):
        lines.append(f"T{tool}")
        lines += [f"X{x:.3f}Y{y:.3f}" for (x, y, n, r, t) in P if t == tool]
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

# ---------------- placement map (parts face, real outlines) ----------------
def svg_placement():
    k = 20; Y = lambda y: (2 * CY - y) * k
    col = {'F': '#d9534f', 'B': '#4a90d9'}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{2 * CX * k}" height="{2 * CY * k}" font-family="Helvetica" font-size="13">',
         f'<circle cx="{CX * k}" cy="{CY * k}" r="{R * k}" fill="#0b5d1e"/>']
    for layer in 'BF':
        for (x1, y1, x2, y2, w, n, l) in T:
            if l == layer: s.append(f'<line x1="{x1 * k}" y1="{Y(y1)}" x2="{x2 * k}" y2="{Y(y2)}" stroke="{col[l]}" stroke-width="{w * k}" stroke-linecap="round" opacity="0.8"/>')
    for (x, y, n, r, t) in P: s.append(f'<circle cx="{x * k}" cy="{Y(y)}" r="{r * k}" fill="#e8c33a" stroke="black"/>')
    for (ref, x0, y0, x1, y1, r, h) in BODY:
        s.append(f'<rect x="{(x0 - r) * k}" y="{Y(y1 + r)}" width="{(x1 - x0 + 2 * r) * k}" height="{(y1 - y0 + 2 * r) * k}" rx="{r * k}" fill="white" fill-opacity="0.25" stroke="white" stroke-width="2"/>')
    for ref, (value, cls, pads) in PARTS.items():
        x = sum(p[1] for p in pads) / len(pads); y = sum(p[2] for p in pads) / len(pads)
        s.append(f'<text x="{x * k}" y="{Y(y)}" fill="white" text-anchor="middle" stroke="black" stroke-width="3" paint-order="stroke">{ref} {value}</text>')
    s.append(f'<text x="{CX * k}" y="{Y(0.4)}" fill="black" text-anchor="middle">USB side / red = F (parts face), blue = B</text></svg>')
    return "\n".join(s)
open(os.path.join(OUT, "placement_dock.svg"), 'w').write(svg_placement())
print("wrote placement_dock.svg")
