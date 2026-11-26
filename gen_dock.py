#!/usr/bin/env python3
"""TACH DOCK -- docking carrier for Waveshare RP2040-LCD-1.28, laid out
from RUNBOOK.md: tach input (J1-3 -> R1 -> node A [D1, C1] -> R3 -> GP15)
+ bike power (J1-1 -> F1 -> D2 -> VIN [D3, C2] -> U1 R-78E5.0-0.5 -> VSYS).
Frame: origin at square corner, disc centre (18.25,18.25), USB toward -y.
Parts face = F.Cu (away from the Waveshare board).
Every part sits directly on the board: J1 at the USB rim, F1 lying in the
west column, D2/D3 lying side by side, C2 and U1 standing, tach parts in
the south-east. Tallest part: C2, 11.5.
"""
import math, os, zipfile

OUT = os.path.dirname(os.path.abspath(__file__))
NAME = "tach_dock"
CX, CY, R = 18.25, 18.25, 18.25
HDR_OFFSET = 1.65   # header row centre toward USB: photo estimate (RUNBOOK open item 1), swap in the measured value
MAX_HEIGHT = 11.5   # above the parts face: the standing C2
PIN_STICKOUT = 2.0  # header pins are cut to this on the parts face before anything is floated over them

P = []   # pads: (x, y, net, radius, drill_tool)
T = []   # traces: (x1,y1,x2,y2,w,net,layer)
def tr(x1, y1, x2, y2, w, net, layer='B'): T.append((x1, y1, x2, y2, w, net, layer))
V = []   # vias (x, y, net): none needed
PARTS = {}  # ref -> (value, kicad footprint class, [(num, x, y, net)])
def part(ref, value, cls, pads, r=0.85, tool=2):
    PARTS[ref] = (value, cls, pads)
    for (num, x, y, net) in pads: P.append((x, y, net, r, tool))
BODY = []  # real part outlines: (ref, x0, y0, x1, y1, corner_radius, top height); a circle is a zero-size rect + radius
BODY_Z0 = {}  # ref -> height of the body's underside, for a part floated over others (default 0 = on the board)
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

# ---- connector at the USB rim (JST-XH B3B: 9.9 x 5.75; with pin 1 on the west the pin row is
# 3.4 from the south wall and 2.35 from the north wall). GND in the middle keeps +12V off the tach pin. ----
part('J1', 'XH-3P 12V/GND/TACH', 'CONN_3P_H', [('1', 15.75, 5.35, 'VIN_RAW'), ('2', 18.25, 5.35, 'GND'), ('3', 20.75, 5.35, 'TACH_IN')])
body('J1', 13.3, 1.95, 23.2, 7.7, 0, 7.0)

# ---- power ----
# F1 MF-RX040/72: 7.4 wide x 13.7 long (lead-coating run-down included) x 3.1, lying on the board with the
# disc toward the USB side; the leads bend down 1.5 past the run-down. Lead D0.51.
part('F1', 'PTC MF-RX040/72', 'PTC_5.1_H', [('1', 7.55, 25.6, 'VIN_RAW'), ('2', 12.65, 25.6, 'MID')], 0.95, 1)
body('F1', 6.4, 10.4, 13.8, 24.1, 0, 3.1)
# DO-41 lying north-south on a 10.16 pitch, cathode = north pad; lead up to D0.86 -> 1.0 drill
part('D2', '1N4007', 'DO41_10.16_V', [('1', 15.5, 20.16, 'VIN'), ('2', 15.5, 10.0, 'MID')], 0.9, 1)
part('D3', 'TVS P4KE15A', 'DO41_10.16_V', [('1', 18.55, 20.16, 'VIN'), ('2', 18.55, 10.0, 'GND')], 0.9, 1)
for ref, x in (('D2', 15.5), ('D3', 18.55)): body(ref, x - 1.35, 12.48, x + 1.35, 17.68, 0, 2.7)
part('C2', '100uF 35V', 'RADIAL_2.54', [('1', 23.4, 19.37, 'VIN'), ('2', 23.4, 16.83, 'GND')])
body('C2', 23.4, 18.1, 23.4, 18.1, 3.15, 11.5)
# U1 R-78E5.0-0.5: 11.6 x 8.5 x 10.4 on a 0.5 standoff, pin 1 3.2 from the west end. The pin row is 2.0
# from one face; which face is not confirmed (RUNBOOK open item), so 6.5 is kept clear on both sides.
# MINMAX M78AR05-0.5 (11.5 x 7.55 x 10.2, same pins) fits the same outline.
part('U1', 'R-78E5.0-0.5', 'SIP3_2.54', [('1', 17.3, 28.1, 'VIN'), ('2', 19.84, 28.1, 'GND'), ('3', 22.38, 28.1, 'VSYS')])
body('U1', 17.3 - 3.2, 28.1 - 6.5, 17.3 - 3.2 + 11.6, 28.1 + 6.5, 0, 0.5 + 10.4)

# ---- tach input (south-east, away from U1) ----
part('R1', '22k', 'AXIAL_7.62_V', [('1', 25.0, 11.22, 'NODE_A'), ('2', 25.0, 3.6, 'TACH_IN')])
body('R1', 23.75, 4.26, 26.25, 10.56, 0, 2.5)
part('D1', 'ZENER 3.3V', 'AXIAL_7.62_V', [('1', 28.3, 13.0, 'NODE_A'), ('2', 28.3, 5.38, 'GND')])   # cathode = north pad
body('D1', 27.35, 7.24, 29.25, 11.14, 0, 1.9)
part('C1', '1nF', 'VERT_5.08', [('1', 21.9, 13.98, 'NODE_A'), ('2', 21.9, 8.9, 'GND')])
body('C1', 20.65, 8.94, 23.15, 13.94, 0, 6.0)
part('R3', '10k', 'AXIAL_7.62_V', [('1', 28.7, 23.12, 'GP15'), ('2', 28.7, 15.5, 'NODE_A')])
body('R3', 27.45, 16.16, 29.95, 22.46, 0, 2.5)

# ---- routing: F = parts face, B = Waveshare face ----
tr(15.75, 5.35, 13.5, 7.6, 1.0, 'VIN_RAW')                # J1-1 -> west column -> F1-1
tr(13.5, 7.6, 9.5, 7.6, 1.0, 'VIN_RAW')
tr(9.5, 7.6, 7.55, 9.55, 1.0, 'VIN_RAW')
tr(7.55, 9.55, 7.55, 25.6, 1.0, 'VIN_RAW')
tr(12.65, 25.6, 12.65, 12.85, 0.8, 'MID')                 # F1-2 -> D2 anode
tr(12.65, 12.85, 15.5, 10.0, 0.8, 'MID')
tr(15.5, 20.16, 18.55, 20.16, 1.0, 'VIN', 'F')            # D2 / D3 cathodes
tr(17.3, 20.16, 17.3, 28.1, 1.0, 'VIN', 'F')              # -> U1-1
tr(18.55, 20.16, 22.61, 20.16, 1.0, 'VIN', 'F')           # -> C2+
tr(22.61, 20.16, 23.4, 19.37, 1.0, 'VIN', 'F')
tr(22.38, 28.1, 22.38, 30.4, 0.8, 'VSYS', 'F')            # U1-3 -> round the north of U1 -> H2-18
tr(22.38, 30.4, 10.1, 30.4, 0.8, 'VSYS', 'F')
tr(10.1, 30.4, 10.1, 14.0, 0.8, 'VSYS', 'F')              # between the F1 pads, under F1
tr(10.1, 14.0, 10.1 - (14.0 - VSY), VSY, 0.8, 'VSYS', 'F')
tr(10.1 - (14.0 - VSY), VSY, VSX, VSY, 0.8, 'VSYS', 'F')
tr(18.25, 5.35, 18.55, 10.0, 1.0, 'GND', 'F')             # J1-2 -> D3 anode
tr(18.55, 10.0, 21.9, 8.9, 0.8, 'GND', 'F')               # -> C1
tr(21.9, 8.9, 23.7, 7.1, 0.8, 'GND', 'F')                 # -> D1 anode
tr(23.7, 7.1, 26.58, 7.1, 0.8, 'GND', 'F')
tr(26.58, 7.1, 28.3, 5.38, 0.8, 'GND', 'F')
tr(18.25, 5.35, 18.25, 3.4, 0.8, 'GND', 'F')              # -> H2-19, under the connector
tr(18.25, 3.4, 11.6, 3.4, 0.8, 'GND', 'F')
tr(11.6, 3.4, 5.4, 9.6, 0.8, 'GND', 'F')
tr(5.4, 9.6, G19X, G19Y, 0.8, 'GND', 'F')
tr(18.55, 10.0, 20.3, 11.75, 0.8, 'GND')                  # GND spine on B: D3 anode -> U1-2
tr(20.3, 11.75, 20.3, 22.54, 0.8, 'GND')
tr(20.3, 22.54, 19.84, 23.0, 0.8, 'GND')
tr(19.84, 23.0, 19.84, 28.1, 0.8, 'GND')
tr(23.4, 16.83, 20.3, 16.83, 0.8, 'GND')                  # C2-
tr(23.4, 16.83, 26.0, 19.43, 0.8, 'GND', 'F')             # C2- -> H1-20, between the R3 pads
tr(26.0, 19.43, 27.6, 19.43, 0.8, 'GND', 'F')
tr(27.6, 19.43, 30.0, 21.2, 0.8, 'GND', 'F')
tr(30.0, 21.2, G20X, G20Y, 0.8, 'GND', 'F')
tr(20.75, 5.35, 22.5, 3.6, 0.7, 'TACH_IN')                # J1-3 -> R1
tr(22.5, 3.6, 25.0, 3.6, 0.7, 'TACH_IN')
tr(21.9, 13.98, 25.0, 11.22, 0.7, 'NODE_A')               # node A: C1 - R1 - D1 - R3
tr(25.0, 11.22, 26.78, 13.0, 0.7, 'NODE_A')
tr(26.78, 13.0, 28.3, 13.0, 0.7, 'NODE_A')
tr(28.3, 13.0, 28.7, 15.5, 0.7, 'NODE_A')
tr(28.7, 23.12, 29.6, 22.22, 0.6, 'GP15')                 # R3 -> H1-15
tr(29.6, 22.22, 29.6, GPY, 0.6, 'GP15')
tr(29.6, GPY, GPX, GPY, 0.6, 'GP15')

# ---- silk: real part outlines, "ref value" labels, orientation marks ----
# Text is (x, y of the lower-left corner, string, scale); a glyph cell is 6 x 7 scale units.
SILK_TEXT = [(26.3, 29.5, 'TACH', 0.15), (26.3, 28.0, 'DOCK', 0.15),
             (8.0, 6.4, 'J1 XH3', 0.15), (6.9, 5.0, '12V/G/T', 0.15),
             (15.0, 31.5, 'U1 R-78E5.0', 0.15), (15.3, 27.6, '1', 0.15),      # '1' = U1 pin 1 (VIN)
             (16.5, 25.9, 'IN', 0.15), (21.2, 25.9, 'OUT', 0.15),
             (7.0, 20.0, 'F1 PTC', 0.15), (7.0, 18.5, 'RX040', 0.15), (7.0, 12.0, 'GLUE', 0.15),
             (14.6, 7.8, 'D2', 0.15), (17.65, 7.8, 'D3', 0.15),
             (20.75, 17.7, 'C2', 0.12), (23.3, 13.75, '100u', 0.12), (24.6, 19.0, '+', 0.15),   # + = north pad of C2
             (29.6, 8.6, 'D1', 0.15), (29.6, 7.2, '3V3', 0.15),
             (20.95, 11.6, 'C1', 0.12), (20.95, 10.5, '1n', 0.12)]
SILK_VTEXT = [(15.08, 12.65, '1N4007', 0.12), (18.13, 12.65, 'TVS 15A', 0.12),   # read upward; (x, y) = lower-left of the box
              (24.58, 5.3, 'R1 22k', 0.12), (28.28, 17.2, 'R3 10k', 0.12)]
SILK_BAR = [(15.5, 18.3, 2.7, 0.4), (18.55, 18.3, 2.7, 0.4),            # cathode side of D2 / D3 (north)
            (28.3, 11.5, 1.9, 0.3)]                                     # cathode side of D1 (north)
SILK_DOT = [(15.75, 3.4, 1.0)]                                          # J1 pin 1
SILK_RING = []                                                          # (x, y, diameter), 0.15 line
# outlines from BODY, pulled in where the real edge would run over a pad's mask opening
INSET = {'J1': (0.15, 0.15), 'U1': (0.15, 0.15), 'F1': (0.2, 0), 'R1': (0, 0.6), 'R3': (0, 0.6), 'C1': (0, 1.2)}
for (ref, x0, y0, x1, y1, r, h) in BODY:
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
def zgap(a, b):  # vertical gap between two bodies: (underside, top) each
    (a0, a1), (b0, b1) = (BODY_Z0.get(a[0], 0), a[6]), (BODY_Z0.get(b[0], 0), b[6])
    return max(a0 - b1, b0 - a1)
owner = {(x, y): ref for ref, (value, cls, pads) in PARTS.items() for (num, x, y, net) in pads}
for i in range(len(BODY)):
    a = BODY[i]; az0 = BODY_Z0.get(a[0], 0)
    for b in BODY[i + 1:]:  # side by side, or one floated clear of the other
        if a[0] != b[0] and bdist(a, b) < 0.3 - 1e-9 and zgap(a, b) < 0.3 - 1e-9:
            errs.append(f"body-body {a[0]} vs {b[0]}: plan {bdist(a, b):.2f}, vertical {zgap(a, b):.2f}")
    for (x, y, n, r, t) in P[:8]:  # header pin + solder fillet, unless the body floats over the cut pin
        if bdist(a, ('pin', x, y, x, y, r, 0)) < 0.3 and az0 < PIN_STICKOUT + 0.3: errs.append(f"body-pin {a[0]} vs header ({x},{y})")
    for (x, y, n, r, t) in P[8:]:  # a body resting on the board must not sit on another part's solder joint
        if owner[(x, y)] != a[0] and az0 < 1.0 and bdist(a, ('pad', x, y, x, y, r, 0)) < 0:
            errs.append(f"body-on-pad {a[0]} over {owner[(x, y)]} ({x},{y})")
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
