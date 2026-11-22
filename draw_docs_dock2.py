#!/usr/bin/env python3
"""TACH DOCK V2 schematic + placement (matplotlib, style of draw_docs2.py)."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

# ---------- placement ----------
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

dock2_parts = [
 ('R1', '100k', 12, 29, 22.16, 29, 'r', 0, 2.8),
 ('D1', 'ZENER 3.3V', 23.5, 29, 23.5, 23.92, 'zener', -5.4, 0),
 ('C1', '1nF', 26, 29, 26, 23.92, 'c', 3.6, 1.2),
 ('R3', '10k', 28.5, 29, 28.5, 18.84, 'r', 3.8, 0),
 ('F1', 'PTC FUSE', 26, 9, 26, 14.08, 'r', 4.6, 0),
 ('D2', '1N4007 (band = south)', 28.3, 9, 28.3, 14.08, 'r', 0, -4.2),
 ('U1', 'BP5293-50', 19.04, 15.5, 24.12, 15.5, 'r', 0, 3.4),
 ('C2', '100uF 35V', 9.6, 18.77, 9.6, 16.23, 'c', -0.6, -4.8),
 ('C3', '100uF', 18.5, 9, 18.5, 6.46, 'c', -5.6, 0),
 ('D3', 'TVS P6KE18A', 6.8, 19.92, 6.8, 25, 'zener', 0, 3.8),
]
dock2_conns = [(12, 3.6), (14.5, 3.6), (23.5, 3.6), (26, 3.6),
               (32.385, 12.155), (31.115, 17.235), (32.385, 19.775), (31.115, 22.315),
               (4.115, 22.315), (5.385, 17.235), (5.385, 12.155), (4.115, 10.885),
               (21.58, 15.5)]
placement((7.5, 7.5), dock2_parts, dock2_conns,
          'TACH DOCK V2 - placement (small rings = header pins)', 'placement_dock2.png', disc=True)

# ---------- schematic ----------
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
def cap_v(ax, x, y, label):
    wire(ax, x, y, x, y - 0.55)
    wire(ax, x - 0.55, y - 0.55, x + 0.55, y - 0.55)
    wire(ax, x - 0.55, y - 0.8, x + 0.55, y - 0.8)
    wire(ax, x, y - 0.8, x, y - 1.35)
    ax.annotate(label, (x + 0.7, y - 0.67), fontsize=8.5, va='center')
    return y - 1.35
def zener_v(ax, x, y, label):
    wire(ax, x, y, x, y - 0.45)
    wire(ax, x - 0.62, y - 0.45, x + 0.62, y - 0.45)
    wire(ax, x - 0.62, y - 0.45, x - 0.62, y - 0.28); wire(ax, x + 0.62, y - 0.45, x + 0.62, y - 0.62)
    ax.plot([x, x - 0.55, x + 0.55, x], [y - 0.55, y - 1.15, y - 1.15, y - 0.55], 'k-', lw=1.2)
    wire(ax, x, y - 1.15, x, y - 1.7)
    ax.annotate(label, (x + 0.7, y - 0.85), fontsize=8.5, va='center')
    return y - 1.7
def diode_h(ax, x, y, label):
    wire(ax, x, y, x + 0.4, y)
    ax.plot([x + 0.4, x + 0.4, x + 1.4, x + 0.4], [y - 0.55, y + 0.55, y, y - 0.55], 'k-', lw=1.2)
    wire(ax, x + 1.4, y - 0.55, x + 1.4, y + 0.55)
    wire(ax, x + 1.4, y, x + 1.8, y)
    ax.annotate(label, (x + 0.9, y + 0.85), fontsize=8.5, ha='center')
    return x + 1.8
def io(ax, x, y, label, side='l'):
    dot(ax, x, y)
    ax.annotate(label, (x + (-0.3 if side == 'l' else 0.3), y), fontsize=9,
                ha='right' if side == 'l' else 'left', va='center', weight='bold')

fig, ax = plt.subplots(figsize=(10.5, 6.6))
# --- tach row ---
y = 0
io(ax, 0, y, 'J1 TACH IN', 'l')
x = res_h(ax, 0, y, 'R1 100k'); dot(ax, x, y)
yy = zener_v(ax, x + 0.9, y, 'D1 ZENER 3.3V'); gnd(ax, x + 0.9, yy)
yy = cap_v(ax, x + 3.6, y, 'C1 1nF'); gnd(ax, x + 3.6, yy)
wire(ax, x, y, x + 4.6, y)
x2 = res_h(ax, x + 4.6, y, 'R3 10k')
io(ax, x2, y, 'GP15 (H1-15)', 'r')
ax.annotate('TACH', (-4.3, y + 1.15), fontsize=10, weight='bold')
# --- power row ---
y = -5.8
io(ax, 0, y, 'J2 +12V (key)', 'l')
x = res_h(ax, 0, y, 'F1 PTC'); dot(ax, x, y)
x = diode_h(ax, x, y, 'D2 1N4007'); dot(ax, x, y)
ax.annotate('VIN', (x - 0.4, y + 0.55), fontsize=8.5, ha='center')
yy = zener_v(ax, x + 0.9, y, 'D3 TVS P6KE18A'); gnd(ax, x + 0.9, yy)
yy = cap_v(ax, x + 3.6, y, 'C2 100uF/35V'); gnd(ax, x + 3.6, yy)
wire(ax, x, y, x + 4.6, y)
ax.add_patch(Rectangle((x + 4.6, y - 0.9), 3.6, 1.8, facecolor='white', edgecolor='black', lw=1.2))
ax.annotate('U1\nBP5293-50', (x + 6.4, y), fontsize=8.5, ha='center', va='center')
x3 = x + 8.2; dot(ax, x3, y)
ax.annotate('VSYS +5V', (x3 - 0.4, y + 0.55), fontsize=8.5, ha='center')
yy = cap_v(ax, x3 + 0.9, y, 'C3 100uF'); gnd(ax, x3 + 0.9, yy)
wire(ax, x3, y, x3 + 2.2, y)
io(ax, x3 + 2.2, y, 'VSYS -> H2-18 (RP2040)', 'r')
ax.annotate('POWER', (-4.3, y + 1.15), fontsize=10, weight='bold')
ax.annotate('GND: J1-2 / J2-2 / H1-20 / H2-19 (common on board)', (0, -10.6), fontsize=8.5)
ax.set_xlim(-4.6, 21.5); ax.set_ylim(-11.2, 1.9)
ax.set_aspect('equal'); ax.axis('off'); ax.set_title('TACH DOCK V2 schematic', fontsize=12)
plt.tight_layout(); plt.savefig('schematic_dock2.png', dpi=150); plt.close()
print('wrote schematic_dock2.png')
