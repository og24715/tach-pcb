#!/usr/bin/env python3
"""TACH INPUT v1 - tachometer signal protection board.
Circuit: IN --R1 100k-- node A --R3 10k-- OUT(to RP2040 GP15)
         node A -- D1 zener 3.3V -> GND, C1 1nF -> GND
Spares:  C2 (parallel cap position, node A->GND), R4 (pull-down, OUT->GND)
Generates JLCPCB-ready Gerber (GTL/GBL/GTS/GBS/GTO/GKO) + Excellon drill,
plus a PNG preview rendered from the same geometry model.
Units: mm. Origin: board bottom-left. Board: 49 x 26.
"""
import math, zipfile, os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
BW, BH = 49.0, 26.0

# ---------------- geometry model ----------------
# pads: (x, y, pad_dia, drill, net)
PADS = []
def pad(x, y, dia, drill, net):
    PADS.append((x, y, dia, drill, net))

# J1 IN (JST-XH 2P): pin1 SIG, pin2 GND
pad(4.0, 16.0, 1.9, 1.0, 'IN')
pad(4.0, 13.5, 1.9, 1.0, 'GND')
# R1 100k axial 10.16 pitch
pad(9.0, 16.0, 1.7, 0.8, 'IN')
pad(19.16, 16.0, 1.7, 0.8, 'A')
# D1 zener DO-35 axial 7.62 pitch, vertical: cathode(top)=node A, anode=GND
pad(23.0, 16.0, 1.5, 0.7, 'A')
pad(23.0, 8.38, 1.5, 0.7, 'GND')
# C1 1nF disc 5.08 pitch, vertical
pad(27.0, 16.0, 1.5, 0.7, 'A')
pad(27.0, 10.92, 1.5, 0.7, 'GND')
# R3 10k axial 10.16 pitch
pad(31.0, 16.0, 1.7, 0.8, 'A')
pad(41.16, 16.0, 1.7, 0.8, 'OUT')
# J2 OUT (JST-XH 2P): pin1 SIG, pin2 GND
pad(45.0, 16.0, 1.9, 1.0, 'OUT')
pad(45.0, 13.5, 1.9, 1.0, 'GND')
# C2 spare cap: top node A (drop trace), bottom GND
pad(29.5, 10.5, 1.5, 0.7, 'A')
pad(29.5, 5.42, 1.5, 0.7, 'GND')
# R4 spare pull-down: top OUT (drop trace), bottom GND
pad(43.0, 10.5, 1.5, 0.7, 'OUT')
pad(43.0, 5.42, 1.5, 0.7, 'GND')
# mounting holes M3 (NPTH, no copper)
HOLES = [(3.0, 23.0, 3.2), (46.0, 23.0, 3.2)]

# traces on bottom copper: (x1,y1,x2,y2,width,net)
TRACES = []
def tr(x1, y1, x2, y2, w, net):
    TRACES.append((x1, y1, x2, y2, w, net))
tr(4.0, 16.0, 9.0, 16.0, 0.7, 'IN')          # J1 -> R1
tr(19.16, 16.0, 31.0, 16.0, 0.7, 'A')       # node A bus
tr(41.16, 16.0, 45.0, 16.0, 0.7, 'OUT')     # R3 -> J2
tr(4.0, 13.5, 4.0, 4.0, 1.0, 'GND')         # J1 GND stub
tr(23.0, 8.38, 23.0, 4.0, 1.0, 'GND')       # D1 stub
tr(27.0, 10.92, 27.0, 4.0, 1.0, 'GND')      # C1 stub
tr(29.5, 16.0, 29.5, 10.5, 0.6, 'A')        # C2 top drop
tr(29.5, 5.42, 29.5, 4.0, 1.0, 'GND')       # C2 bottom stub
tr(43.0, 16.0, 43.0, 10.5, 0.7, 'OUT')      # R4 top drop
tr(43.0, 5.42, 43.0, 4.0, 1.0, 'GND')       # R4 bottom stub
tr(45.0, 13.5, 45.0, 4.0, 1.0, 'GND')       # J2 GND stub
tr(4.0, 4.0, 45.0, 4.0, 1.6, 'GND')         # GND bus

# ---------------- tiny stroke font (grid 4x6) ----------------
GLYPHS = {
 'A': [(0,0),(2,6),(4,0), None, (1,3),(3,3)],
 'C': [(4,5),(2,6),(0,5),(0,1),(2,0),(4,1)],
 'D': [(0,0),(0,6),(2,6),(4,4),(4,2),(2,0),(0,0)],
 'G': [(4,5),(2,6),(0,5),(0,1),(2,0),(4,1),(4,3),(2,3)],
 'H': [(0,0),(0,6), None, (4,0),(4,6), None, (0,3),(4,3)],
 'I': [(2,0),(2,6), None, (0,0),(4,0), None, (0,6),(4,6)],
 'K': [(0,0),(0,6), None, (4,6),(0,2), None, (1,3),(4,0)],
 'N': [(0,0),(0,6),(4,0),(4,6)],
 'O': [(0,1),(0,5),(2,6),(4,5),(4,1),(2,0),(0,1)],
 'P': [(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3)],
 'R': [(0,0),(0,6),(3,6),(4,5),(4,4),(3,3),(0,3), None, (2,3),(4,0)],
 'S': [(4,5),(2,6),(0,5),(0,4),(4,2),(4,1),(2,0),(0,1)],
 'T': [(2,0),(2,6), None, (0,6),(4,6)],
 'U': [(0,6),(0,1),(2,0),(4,1),(4,6)],
 'V': [(0,6),(2,0),(4,6)],
 '0': [(0,1),(0,5),(2,6),(4,5),(4,1),(2,0),(0,1), None, (0,1),(4,5)],
 '1': [(1,5),(2,6),(2,0), None, (0,0),(4,0)],
 '2': [(0,5),(2,6),(4,5),(0,0),(4,0)],
 '3': [(0,5),(2,6),(4,5),(3,3),(2,3), None, (4,5),(4,1),(2,0),(0,1)],
 '4': [(0,6),(0,3),(4,3), None, (3,6),(3,0)],
 '5': [(4,6),(0,6),(0,3),(3,3),(4,2),(4,1),(2,0),(0,1)],
 '.': [(2,0)],
 '-': [(0,3),(4,3)],
 '+': [(2,1),(2,5), None, (0,3),(4,3)],
 ' ': [],
}
def text_strokes(s, x, y, scale=0.42):
    """Return list of polylines (lists of (x,y)) for string s, baseline y."""
    out, cx = [], x
    for ch in s.upper():
        g = GLYPHS.get(ch, [])
        cur = []
        for pt in g:
            if pt is None:
                if len(cur) > 1: out.append(cur)
                cur = []
            else:
                cur.append((cx + pt[0]*scale, y + pt[1]*scale))
        if len(cur) > 1: out.append(cur)
        elif len(cur) == 1: out.append([cur[0], (cur[0][0]+0.01, cur[0][1])])
        cx += 5.2 * scale
    return out

SILK = []  # polylines
def silk_text(s, x, y, scale=0.42):
    SILK.extend(text_strokes(s, x, y, scale))
def silk_line(x1, y1, x2, y2):
    SILK.append([(x1, y1), (x2, y2)])

silk_text('TACH INPUT V1', 10.5, 0.9, 0.42)
silk_text('IN', 0.8, 19.0, 0.42)
silk_text('OUT', 40.2, 19.6, 0.36)
silk_text('SIG', 5.6, 17.3, 0.30)
silk_text('GND', 5.6, 12.6, 0.30)
silk_text('SIG', 37.6, 17.3, 0.30)
silk_text('GND', 38.2, 12.6, 0.30)
silk_text('R1', 12.6, 18.6, 0.34)
silk_text('D1', 20.9, 18.6, 0.34)
silk_text('C1', 25.4, 18.6, 0.34)
silk_text('R3', 33.8, 18.8, 0.34)
silk_text('C2', 26.4, 6.8, 0.30)
silk_text('R4', 40.0, 6.4, 0.30)
# zener cathode bar (top pad side of D1)
silk_line(21.6, 17.6, 24.4, 17.6)
silk_line(21.6, 17.15, 24.4, 17.15)


# ---------------- gerber writer ----------------
def fmt(v):
    n = int(round(v * 1_000_000))
    return f"{n:010d}"

class Gerber:
    def __init__(self):
        self.aps = {}   # key -> aperture number
        self.body = []
        self.next_ap = 10
    def ap(self, key, defstr):
        if key not in self.aps:
            self.aps[key] = self.next_ap
            self.next_ap += 1
            self.body.append(f"%ADD{self.aps[key]}{defstr}*%")
        return self.aps[key]
    def select(self, n):
        self.body.append(f"D{n}*")
    def move(self, x, y):
        self.body.append(f"X{fmt(x)}Y{fmt(y)}D02*")
    def draw(self, x, y):
        self.body.append(f"X{fmt(x)}Y{fmt(y)}D01*")
    def flash(self, x, y):
        self.body.append(f"X{fmt(x)}Y{fmt(y)}D03*")
    def render(self):
        head = ["%FSLAX46Y46*%", "%MOMM*%", "%LPD*%"]
        return "\n".join(head + self.body + ["M02*", ""])

def gerber_copper(traces):
    g = Gerber()
    pad_ap = {}
    for (x, y, dia, drill, net) in PADS:
        key = ('C', dia)
        if key not in pad_ap:
            pad_ap[key] = g.ap(key, f"C,{dia:.3f}")
    trace_ap = {}
    for t in TRACES:
        key = ('C', t[4])
        if key not in trace_ap:
            trace_ap[key] = g.ap(key, f"C,{t[4]:.3f}")
    if traces:
        for (x1, y1, x2, y2, w, net) in TRACES:
            g.select(trace_ap[('C', w)])
            g.move(x1, y1); g.draw(x2, y2)
    for (x, y, dia, drill, net) in PADS:
        g.select(pad_ap[('C', dia)])
        g.flash(x, y)
    return g.render()

def gerber_mask():
    g = Gerber()
    apmap = {}
    for (x, y, dia, drill, net) in PADS:
        key = ('C', round(dia + 0.15, 3))
        if key not in apmap:
            apmap[key] = g.ap(key, f"C,{dia + 0.15:.3f}")
    for (x, y, dia, drill, net) in PADS:
        g.select(apmap[('C', round(dia + 0.15, 3))])
        g.flash(x, y)
    return g.render()

def gerber_silk():
    g = Gerber()
    n = g.ap(('C', 0.18), "C,0.180")
    g.select(n)
    for line in SILK:
        g.move(*line[0])
        for pt in line[1:]:
            g.draw(*pt)
    return g.render()

def gerber_outline():
    g = Gerber()
    n = g.ap(('C', 0.1), "C,0.100")
    g.select(n)
    g.move(0, 0); g.draw(BW, 0); g.draw(BW, BH); g.draw(0, BH); g.draw(0, 0)
    return g.render()

def drill_file():
    tools = {}
    for (x, y, dia, drill, net) in PADS:
        tools.setdefault(drill, []).append((x, y, True))
    for (hx, hy, hd) in HOLES:
        tools.setdefault(hd, []).append((hx, hy, False))
    lines = ["M48", "; TACH INPUT v1 drill", "METRIC,TZ"]
    for i, d in enumerate(sorted(tools), 1):
        lines.append(f"T{i}C{d:.3f}")
    lines.append("%")
    for i, d in enumerate(sorted(tools), 1):
        lines.append(f"T{i}")
        for (x, y, plated) in tools[d]:
            lines.append(f"X{x:.3f}Y{y:.3f}")
    lines.append("M30")
    return "\n".join(lines) + "\n"

# ---------------- preview ----------------
def preview():
    from PIL import Image, ImageDraw, ImageFont
    S = 22
    W, H = int(BW*S), int(BH*S)
    img = Image.new('RGB', (W, H), (18, 92, 44))  # solder-mask green
    dr = ImageDraw.Draw(img)
    def px(x, y): return (x*S, H - y*S)
    # traces (bottom copper seen through mask)
    for (x1, y1, x2, y2, w, net) in TRACES:
        dr.line([px(x1, y1), px(x2, y2)], fill=(26, 120, 58), width=int(w*S))
    # pads
    for (x, y, dia, drill, net) in PADS:
        cx, cy = px(x, y)
        r = dia/2*S
        dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(212, 175, 55))
        rd = drill/2*S
        dr.ellipse([cx-rd, cy-rd, cx+rd, cy+rd], fill=(30, 30, 30))
    for (hx, hy, hd) in HOLES:
        cx, cy = px(hx, hy)
        r = hd/2*S
        dr.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(30, 30, 30))
    # silk
    for line in SILK:
        pts = [px(x, y) for (x, y) in line]
        dr.line(pts, fill=(240, 240, 240), width=max(2, int(0.18*S)))
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
        font_s = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    notes = [
        'TACH INPUT v1 - TOP VIEW (preview, traces are on the back side)',
        'J1 IN (left): SIG/GND from 6P coupler yellow/green',
        'R1 100k | D1 zener 3.3V | C1 1nF | R3 10k',
        'J2 OUT (right): to RP2040 GP15 / GND',
        'C2, R4 = spare pads (unpopulated)',
    ]
    img2 = Image.new('RGB', (W, H + 30*len(notes) + 16), (24, 24, 24))
    img2.paste(img, (0, 0))
    dr2 = ImageDraw.Draw(img2)
    for i, t in enumerate(notes):
        dr2.text((10, H + 8 + i*30), t, fill=(230, 230, 230), font=font_s)
    img2.save(os.path.join(OUT_DIR, 'preview.png'))

def main():
    files = {
        'tach_input_v1.gtl': gerber_copper(False),
        'tach_input_v1.gbl': gerber_copper(True),
        'tach_input_v1.gts': gerber_mask(),
        'tach_input_v1.gbs': gerber_mask(),
        'tach_input_v1.gto': gerber_silk(),
        'tach_input_v1.gko': gerber_outline(),
        'tach_input_v1.drl': drill_file(),
    }
    zpath = os.path.join(OUT_DIR, 'tach_input_v1_gerber.zip')
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    preview()
    print('wrote', zpath)
    print('wrote', os.path.join(OUT_DIR, 'preview.png'))

if __name__ == '__main__':
    main()
