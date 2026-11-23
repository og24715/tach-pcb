#!/usr/bin/env python3
"""Schematics + placement maps v2 (matplotlib only, hand-placed symbols)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

# ---------- placement maps with manual label offsets ----------
def placement(size, parts, conns, title, fname, disc=False):
    fig, ax = plt.subplots(figsize=size)
    if disc:
        ax.add_patch(Circle((18.25, 18.25), 18.25, facecolor='#0b5d1e', edgecolor='white', lw=2))
        ax.set_xlim(-2, 38.5); ax.set_ylim(-2, 38.5)
    else:
        ax.add_patch(Rectangle((0, 0), 72, 42, facecolor='#0b5d1e', edgecolor='white', lw=2))
        ax.set_xlim(-2, 74); ax.set_ylim(-2, 44)
    for (x, y) in conns:
        ax.add_patch(Circle((x, y), 0.85, facecolor='#e8c33a', edgecolor='black', lw=0.4))
    for (ref, val, x1, y1, x2, y2, kind, lox, loy) in parts:
        ax.plot([x1, x2], [y1, y2], color='white', lw=1.0, alpha=0.55)
        for (x, y) in ((x1, y1), (x2, y2)):
            ax.add_patch(Circle((x, y), 0.85, facecolor='#e8c33a', edgecolor='black', lw=0.4))
        mx, my = (x1 + x2) / 2 + lox, (y1 + y2) / 2 + loy
        c = '#ffd76a' if kind == 'zener' else 'white'
        w = 'bold' if kind == 'zener' else 'normal'
        extra = '\n(band = signal side)' if kind == 'zener' else ''
        ax.annotate(f'{ref} {val}{extra}', (mx, my), color=c, fontsize=7.5, ha='center', weight=w)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, color='white', fontsize=11)
    fig.patch.set_facecolor('#222')
    plt.tight_layout(); plt.savefig(fname, dpi=150, facecolor='#222'); plt.close()
    print('wrote', fname)

v2_parts = [
 ('R1','100k', 8,34, 18.16,34,'r', 0,3),
 ('D1','ZENER 3.3V', 22,34, 22,28.92,'zener', -4.5,0),
 ('C1','1nF', 26,34, 26,28.92,'c', 0,3.4),
 ('C2','spare cap', 30,34, 30,28.92,'c', 0,-3.6),
 ('R3','10k', 34,34, 44.16,34,'r', 0,3),
 ('R4','spare 100k', 48,34, 48,28.92,'r', 4.6,0),
 ('R5','100k', 8,26, 18.16,26,'r', 0,3),
 ('R6','27k', 22,26, 22,20.92,'r', -3.4,0),
 ('C3','100nF', 26,26, 26,20.92,'c', 0,-3.8),
 ('D2','ZENER 3.3V', 30,26, 30,20.92,'zener', 5.8,3.4),
 ('R7','1k', 38,26, 48.16,26,'r', 0,3),
 ('C4','100nF', 50,26, 50,20.92,'c', 3.8,0),
 ('R8','PU 3.3k', 24,18, 24,23.08,'r', -4.2,0),
 ('R9','PU spare 10k', 28,18, 28,23.08,'r', 5.0,0),
 ('C5','100nF', 36,18, 36,12.92,'c', -4.0,0),
 ('D3','ZENER 3.3V', 40,18, 40,12.92,'zener', 5.4,0),
 ('R10','1k', 44,18, 54.16,18,'r', 0,-3.6),
 ('R11','10k', 10,10.5, 20.16,10.5,'r', 0,3),
 ('R12','10k', 24,10.5, 24,5.42,'r', -3.6,0),
 ('C6','100nF', 28,10.5, 28,5.42,'c', 4.2,0),
 ('R13','1k', 32,10.5, 42.16,10.5,'r', 0,3),
]
v2_conns = [(4,34),(4,31.5),(4,26),(4,23.5),(4,18),(4,15.5),(6,10.5),(6,7.5),
            (67,34),(67,31.5),(67,29),(67,26.5),(67,24),(67,21.5)]
placement((11,7), v2_parts, v2_conns, 'BIKE INPUT v2 - placement', 'placement_v2.png')

dock_parts = [
 ('R1','100k', 12,29, 22.16,29,'r', 0,2.8),
 ('D1','ZENER 3.3V', 23.5,29, 23.5,23.92,'zener', -5.2,0),
 ('C1','1nF', 26,29, 26,23.92,'c', 3.4,1.2),
 ('R3','10k', 28.5,29, 28.5,18.84,'r', 3.6,0),
]
dock_conns = [(12,3.6),(14.5,3.6),(32.385,12.155),(31.115,17.235),(32.385,19.775),
              (31.115,22.315),(4.115,22.315),(5.385,17.235),(5.385,10.885)]
placement((7.5,7.5), dock_parts, dock_conns, 'TACH DOCK v1 - placement (small rings = header pins)', 'placement_dock.png', disc=True)

# ---------- schematics (hand-drawn symbols) ----------
def wire(ax, x1, y1, x2, y2): ax.plot([x1, x2], [y1, y2], 'k-', lw=1.2)
def dot(ax, x, y): ax.add_patch(Circle((x, y), 0.14, facecolor='black'))
def gnd(ax, x, y):
    wire(ax, x, y, x, y - 0.7)
    for i, w in enumerate((0.55, 0.36, 0.17)):
        wire(ax, x - w, y - 0.7 - i * 0.18, x + w, y - 0.7 - i * 0.18)
def res_h(ax, x, y, label, labove=True):
    pts = [(x, y)]
    for i in range(6):
        pts.append((x + 0.25 + i * 0.42, y + (0.32 if i % 2 == 0 else -0.32)))
    pts.append((x + 2.75, y))
    ax.plot([p[0] for p in pts], [p[1] for p in pts], 'k-', lw=1.2)
    ax.annotate(label, (x + 1.37, y + (0.55 if labove else -1.0)), fontsize=8.5, ha='center')
    return x + 2.75
def res_v(ax, x, y, label):
    pts = [(x, y)]
    for i in range(6):
        pts.append((x + (0.32 if i % 2 == 0 else -0.32), y - 0.25 - i * 0.42))
    pts.append((x, y - 2.75))
    ax.plot([p[0] for p in pts], [p[1] for p in pts], 'k-', lw=1.2)
    ax.annotate(label, (x + 0.5, y - 1.37), fontsize=8.5, va='center')
    return y - 2.75
def cap_v(ax, x, y, label):
    wire(ax, x, y, x, y - 0.55)
    wire(ax, x - 0.55, y - 0.55, x + 0.55, y - 0.55)
    wire(ax, x - 0.55, y - 0.8, x + 0.55, y - 0.8)
    wire(ax, x, y - 0.8, x, y - 1.35)
    ax.annotate(label, (x + 0.7, y - 0.67), fontsize=8.5, va='center')
    return y - 1.35
def zener_v(ax, x, y, label):
    # cathode (bar, zener bent ends) UP toward the signal line; anode triangle below, apex up
    wire(ax, x, y, x, y - 0.45)
    wire(ax, x - 0.62, y - 0.45, x + 0.62, y - 0.45)
    wire(ax, x - 0.62, y - 0.45, x - 0.62, y - 0.28); wire(ax, x + 0.62, y - 0.45, x + 0.62, y - 0.62)
    ax.plot([x, x - 0.55, x + 0.55, x], [y - 0.55, y - 1.15, y - 1.15, y - 0.55], 'k-', lw=1.2)
    wire(ax, x, y - 1.15, x, y - 1.7)
    ax.annotate(label, (x + 0.7, y - 0.85), fontsize=8.5, va='center')
    return y - 1.7
def io(ax, x, y, label, side='l'):
    dot(ax, x, y)
    ax.annotate(label, (x + (-0.3 if side == 'l' else 0.3), y), fontsize=9,
                ha='right' if side == 'l' else 'left', va='center', weight='bold')

def schematic(fname, title, blocks):
    fig, ax = plt.subplots(figsize=(9.5, 2.6 * len(blocks) + 0.8))
    ytop = 0
    for (inlab, parts, outlab) in blocks:
        y = -ytop * 4.4
        io(ax, 0, y, inlab, 'l')
        x = 0
        node_x = None
        for (kind, label) in parts:
            if kind == 'r':
                x = res_h(ax, x, y, label)
            elif kind == 'node':
                dot(ax, x, y); node_x = x
            elif kind == 'z':
                yy = zener_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
            elif kind == 'c':
                yy = cap_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
            elif kind == 'rv':
                yy = res_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
            elif kind == 'pu':
                yy = res_v(ax, node_x + label[1], y + 3.4, label[0])
                wire(ax, node_x + label[1], y + 3.4, node_x + label[1], y + 3.9)
                io(ax, node_x + label[1], y + 3.9, '3V3 (J5-5)', 'r')
                wire(ax, node_x + label[1], yy, node_x + label[1], y)
        io(ax, x, y, outlab, 'r')
        ytop += 1
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=12)
    plt.tight_layout(); plt.savefig(fname, dpi=150); plt.close()
    print('wrote', fname)

schematic('schematic_dock.png', 'TACH DOCK v1 schematic', [
    ('J1 from bike', [('r', 'R1 100k'), ('node', ''), ('r', 'R3 10k')], 'GP15 (header)'),
])
# shunt parts need the node BEFORE R3; rebuild dock schematic manually below instead
fig, ax = plt.subplots(figsize=(9.5, 3.2))
y = 0
io(ax, 0, y, 'J1 from bike', 'l')
x = res_h(ax, 0, y, 'R1 100k'); dot(ax, x, y)
yy = zener_v(ax, x + 0.9, y, 'D1 ZENER 3.3V'); gnd(ax, x + 0.9, yy)
yy = cap_v(ax, x + 3.6, y, 'C1 1nF'); gnd(ax, x + 3.6, yy)
wire(ax, x, y, x + 4.6, y)
x2 = res_h(ax, x + 4.6, y, 'R3 10k')
io(ax, x2, y, 'GP15 (header pin)', 'r')
ax.set_xlim(-3.4, x2 + 3.6); ax.set_ylim(-3.6, 1.6)
ax.set_aspect('equal'); ax.axis('off'); ax.set_title('TACH DOCK v1 schematic', fontsize=12)
plt.tight_layout(); plt.savefig('schematic_dock.png', dpi=150); plt.close()
print('wrote schematic_dock.png (manual)')

fig, ax = plt.subplots(figsize=(10, 11))
rows = [
 ('J1 TACH IN', [('r', 'R1 100k'), ('z', ('D1 ZENER 3.3V', 0.9)), ('c', ('C1 1nF', 2.6)), ('r', 'R3 10k')], 'J5-1 -> GP15'),
 ('J2 +12V', [('r', 'R5 100k'), ('rv', ('R6 27k', 0.9)), ('c', ('C3 100nF', 2.6)), ('z', ('D2 ZENER 3.3V', 4.3)), ('r', 'R7 1k')], 'J5-2 -> GP26'),
 ('J3 SENSOR', [('pu', ('R8 PU 3.3k (R9 10k spare)', 0.9)), ('c', ('C5 100nF', 2.6)), ('z', ('D3 ZENER 3.3V', 4.3)), ('r', 'R10 1k')], 'J5-3 -> GP27'),
 ('J4 YPVS', [('r', 'R11 10k'), ('rv', ('R12 10k', 0.9)), ('c', ('C6 100nF', 2.6)), ('r', 'R13 1k')], 'J5-4 -> GP28'),
]
for i, (inlab, parts, outlab) in enumerate(rows):
    y = -i * 5.2
    io(ax, 0, y, inlab, 'l')
    x = 0; node_x = None
    if parts[0][0] in ('pu', 'z', 'c', 'rv'): node_x = 0
    for (kind, label) in parts:
        if kind == 'r':
            if node_x is None:
                x = res_h(ax, x, y, label); dot(ax, x, y); node_x = x
            else:
                wire(ax, node_x, y, node_x + 5.6, y)
                x = res_h(ax, node_x + 5.6, y, label)
        elif kind == 'z':
            yy = zener_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
        elif kind == 'c':
            yy = cap_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
        elif kind == 'rv':
            yy = res_v(ax, node_x + label[1], y, label[0]); gnd(ax, node_x + label[1], yy)
        elif kind == 'pu':
            xx = node_x + label[1]
            yy = res_v(ax, xx, y + 3.3, label[0])
            wire(ax, xx, y + 3.3, xx, y + 3.8); io(ax, xx, y + 3.8, '3V3 (J5-5)', 'r')
            wire(ax, xx, yy, xx, y)
    io(ax, x, y, outlab, 'r')
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('BIKE INPUT v2 schematic (GND common -> J5-6)', fontsize=12)
plt.tight_layout(); plt.savefig('schematic_v2.png', dpi=150); plt.close()
print('wrote schematic_v2.png (manual)')
