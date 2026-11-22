#!/usr/bin/env python3
"""TACH INPUT v1 schematic (schemdraw). Labels in English (schematic convention)."""
import schemdraw
import schemdraw.elements as elm
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schematic.png')

d = schemdraw.Drawing()
d.config(unit=2.0, fontsize=13)

Y = 0.0
RAIL = -4.5

# ---- main line: J1 -> R1 -> node A -> R3 -> J2 ----
d += elm.Dot().at((0.5, Y))
d += elm.Line().right().length(0.5)
d += elm.Resistor().right().label('R1  100k', loc='top', ofst=(0, 0.3))
d += elm.Line().right().length(1.2)
d += elm.Dot()
nodeA = d.here
d += elm.Line().right().length(1.7)
d += elm.Dot()
nodeB = d.here
d += elm.Line().right().length(1.7)
d += elm.Dot()
nodeC = d.here
d += elm.Line().right().length(1.2)
d += elm.Resistor().right().label('R3  10k', loc='top', ofst=(0, 0.3))
out_node = d.here
d += elm.Line().right().length(0.9)
d += elm.Dot()
out_dot = d.here

# ---- shunts ----
def shunt(x, kind, label, spare=False):
    col = 'gray' if spare else 'black'
    d.add(elm.Line().at((x, Y)).down().length(1.5).color(col))
    if kind == 'zener':
        d.add(elm.Zener().at((x, RAIL)).up().length(3.0).color(col))
    elif kind == 'cap':
        d.add(elm.Capacitor().at((x, Y - 1.5)).down().length(3.0).color(col))
    elif kind == 'res':
        d.add(elm.Resistor().at((x, Y - 1.5)).down().length(3.0).color(col))
    d.add(elm.Label().at((x + 0.35, -1.1)).label(label, loc='right', ofst=(0.05, 0)).color(col))

shunt(nodeA[0], 'zener', 'D1\nZENER\n3.3V')
shunt(nodeB[0], 'cap', 'C1\n1nF')
shunt(nodeC[0], 'cap', 'C2 (SPARE)\nextra cap', spare=True)
shunt(out_node[0], 'res', 'R4 (SPARE)\npull-down', spare=True)

# ---- GND rail ----
d += elm.Line().at((0.5, RAIL)).right().length(out_dot[0] - 0.5)
d += elm.Dot().at((0.5, RAIL))
d += elm.Dot().at((out_dot[0], RAIL))
d += elm.Ground().at(((nodeB[0] + nodeC[0]) / 2, RAIL))

# ---- labels ----
d += elm.Label().at((0.5, Y + 0.7)).label('J1-1  SIG IN\nfrom 6P coupler  YEL/GRN', loc='left')
d += elm.Label().at((0.5, RAIL - 0.7)).label('J1-2  GND', loc='left')
d += elm.Label().at((out_dot[0], Y + 0.7)).label('J2-1  OUT\nto RP2040 GP15', loc='right')
d += elm.Label().at((out_dot[0], RAIL - 0.7)).label('J2-2  GND', loc='right')
d += elm.Label().at(((nodeA[0] + nodeB[0]) / 2, Y + 0.55)).label('NODE A', loc='top')

d.save(OUT, dpi=200)
print('wrote', OUT)
