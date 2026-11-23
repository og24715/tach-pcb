#!/usr/bin/env python3
"""Schematics + placement maps for BIKE INPUT v2 and TACH DOCK v1."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
import schemdraw
import schemdraw.elements as elm

# ---------------- placement maps ----------------
def placement(size, parts, conns, title, fname, disc=False):
    fig, ax = plt.subplots(figsize=(size[0], size[1]))
    if disc:
        ax.add_patch(Circle((18.25, 18.25), 18.25, facecolor='#0b5d1e', edgecolor='white', lw=2))
        ax.set_xlim(-2, 38.5); ax.set_ylim(-2, 38.5)
    else:
        ax.add_patch(Rectangle((0, 0), 72, 42, facecolor='#0b5d1e', edgecolor='white', lw=2))
        ax.set_xlim(-2, 74); ax.set_ylim(-2, 44)
    for (x, y) in conns:
        ax.add_patch(Circle((x, y), 0.85, facecolor='#e8c33a', edgecolor='black', lw=0.4))
    for (ref, val, x1, y1, x2, y2, kind) in parts:
        ax.plot([x1, x2], [y1, y2], color='white', lw=1.0, alpha=0.6)
        for (x, y) in ((x1, y1), (x2, y2)):
            ax.add_patch(Circle((x, y), 0.85, facecolor='#e8c33a', edgecolor='black', lw=0.4))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dy = 2.6 if y1 == y2 else 0
        dx = 0 if x1 == x2 else 0
        if kind == 'zener':
            ax.annotate(f'{ref} {val}\n(band=signal side)', (mx + dx, my + dy), color='#ffd76a',
                        fontsize=7.5, ha='center', weight='bold')
        else:
            ax.annotate(f'{ref}\n{val}', (mx + dx, my + dy), color='white', fontsize=7.5, ha='center')
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, color='white', fontsize=11)
    fig.patch.set_facecolor('#222')
    plt.tight_layout(); plt.savefig(fname, dpi=150, facecolor='#222'); plt.close()
    print('wrote', fname)

v2_parts = [
 ('R1','100k', 8,34, 18.16,34,'r'), ('D1','ZENER 3.3V', 22,34, 22,28.92,'zener'),
 ('C1','1nF', 26,34, 26,28.92,'c'), ('C2','spare cap', 30,34, 30,28.92,'c'),
 ('R3','10k', 34,34, 44.16,34,'r'), ('R4','spare 100k', 48,34, 48,28.92,'r'),
 ('R5','100k', 8,26, 18.16,26,'r'), ('R6','27k', 22,26, 22,20.92,'r'),
 ('C3','100nF', 26,26, 26,20.92,'c'), ('D2','ZENER 3.3V', 30,26, 30,20.92,'zener'),
 ('R7','1k', 38,26, 48.16,26,'r'), ('C4','100nF', 50,26, 50,20.92,'c'),
 ('R8','PU 3.3k', 24,18, 24,23.08,'r'), ('R9','PU spare 10k', 28,18, 28,23.08,'r'),
 ('C5','100nF', 36,18, 36,12.92,'c'), ('D3','ZENER 3.3V', 40,18, 40,12.92,'zener'),
 ('R10','1k', 44,18, 54.16,18,'r'),
 ('R11','10k', 10,10.5, 20.16,10.5,'r'), ('R12','10k', 24,10.5, 24,5.42,'r'),
 ('C6','100nF', 28,10.5, 28,5.42,'c'), ('R13','1k', 32,10.5, 42.16,10.5,'r'),
]
v2_conns = [(4,34),(4,31.5),(4,26),(4,23.5),(4,18),(4,15.5),(6,10.5),(6,7.5),
            (67,34),(67,31.5),(67,29),(67,26.5),(67,24),(67,21.5)]
placement((11,7), v2_parts, v2_conns, 'BIKE INPUT v2 - placement (connectors = gold rings)', 'placement_v2.png')

dock_parts = [
 ('R1','100k', 12,29, 22.16,29,'r'), ('D1','ZENER 3.3V', 23.5,29, 23.5,23.92,'zener'),
 ('C1','1nF', 26,29, 26,23.92,'c'), ('R3','10k', 28.5,29, 28.5,18.84,'r'),
]
dock_conns = [(12,3.6),(14.5,3.6),(32.385,12.155),(31.115,17.235),(32.385,19.775),
              (31.115,22.315),(4.115,22.315),(5.385,17.235),(5.385,10.885)]
placement((7.5,7.5), dock_parts, dock_conns, 'TACH DOCK v1 - placement (small rings = header pins)', 'placement_dock.png', disc=True)

# ---------------- schematics ----------------
def tach_block(d, x0, title, in_label, out_label):
    with d.hold():
        pass
    return None

def draw_tach(fname, out_label, title):
    with schemdraw.Drawing(show=False) as d:
        d.config(fontsize=11)
        d.add(elm.Dot().label('J1 from bike', loc='left'))
        d.add(elm.Resistor().right().label('R1\n100k'))
        n = d.add(elm.Dot())
        d.add(elm.Resistor().right().label('R3\n10k'))
        d.add(elm.Dot().label(out_label, loc='right'))
        d.move_from(n.end, 0, 0)
        d.add(elm.Diode().down().label('D1\nZENER 3.3V', loc='right'))
        d.add(elm.Ground())
        d.move_from(n.end, 0, 0)
        d.move(1.2, 0)
        d.add(elm.Capacitor().down().label('C1\n1nF', loc='right'))
        d.add(elm.Ground())
        d.add(elm.Label().at((1.5, 1.6)).label(title))
    d.save(fname); print('wrote', fname)

draw_tach('schematic_dock.png', 'to GP15', 'TACH DOCK v1 - tach input (from bike J1)')

with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=10)
    # TACH
    d.add(elm.Dot().label('J1 TACH IN', loc='left'))
    d.add(elm.Resistor().right().label('R1 100k'))
    n = d.add(elm.Dot())
    d.add(elm.Resistor().right().label('R3 10k'))
    d.add(elm.Dot().label('J5-1 GP15', loc='right'))
    d.move_from(n.end, 0, 0); d.add(elm.Diode().down().label('D1 Z3.3V', loc='right')); d.add(elm.Ground())
    d.move_from(n.end, 0, 0); d.move(1.0, 0); d.add(elm.Capacitor().down().label('C1 1nF', loc='right')); d.add(elm.Ground())
    d.move(0, -3.2)
    # VBAT
    d.add(elm.Dot().label('J2 +12V', loc='left'))
    d.add(elm.Resistor().right().label('R5 100k'))
    n2 = d.add(elm.Dot())
    d.add(elm.Resistor().right().label('R7 1k'))
    d.add(elm.Dot().label('J5-2 GP26', loc='right'))
    d.move_from(n2.end, 0, 0); d.add(elm.Resistor().down().label('R6 27k', loc='right')); d.add(elm.Ground())
    d.move_from(n2.end, 0, 0); d.move(1.0, 0); d.add(elm.Capacitor().down().label('C3 100nF', loc='right')); d.add(elm.Ground())
    d.move_from(n2.end, 0, 0); d.move(2.0, 0); d.add(elm.Diode().down().label('D2 Z3.3V', loc='right')); d.add(elm.Ground())
    d.move(0, -3.2)
    # TEMP
    d.add(elm.Dot().label('J3 SENSOR', loc='left'))
    n3 = d.add(elm.Dot())
    d.add(elm.Resistor().right().label('R10 1k'))
    d.add(elm.Dot().label('J5-3 GP27', loc='right'))
    d.move_from(n3.end, 0, 0); d.add(elm.Resistor().up().label('R8 PU 3.3k\n(R9 10k spare)', loc='right')); d.add(elm.Dot().label('3V3 from J5-5', loc='right'))
    d.move_from(n3.end, 0, 0); d.move(1.0, 0); d.add(elm.Capacitor().down().label('C5 100nF', loc='right')); d.add(elm.Ground())
    d.move_from(n3.end, 0, 0); d.move(2.0, 0); d.add(elm.Diode().down().label('D3 Z3.3V', loc='right')); d.add(elm.Ground())
    d.move(0, -3.4)
    # YPVS
    d.add(elm.Dot().label('J4 YPVS', loc='left'))
    d.add(elm.Resistor().right().label('R11 10k'))
    n4 = d.add(elm.Dot())
    d.add(elm.Resistor().right().label('R13 1k'))
    d.add(elm.Dot().label('J5-4 GP28', loc='right'))
    d.move_from(n4.end, 0, 0); d.add(elm.Resistor().down().label('R12 10k', loc='right')); d.add(elm.Ground())
    d.move_from(n4.end, 0, 0); d.move(1.0, 0); d.add(elm.Capacitor().down().label('C6 100nF', loc='right')); d.add(elm.Ground())
    d.add(elm.Label().at((1.5, 1.8)).label('BIKE INPUT v2 - all inputs (GND common, J5-6)'))
d.save('schematic_v2.png'); print('wrote schematic_v2.png')
