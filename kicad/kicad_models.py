"""Simple VRML 3D models for the tach boards (box-based; KiCad's VRML
loader renders boxes reliably). Authored in each footprint's local frame:
pad 1 at origin; in model space pad 2 lies toward -Y for vertical parts
(KiCad flips model Y vs the editor) and +X for horizontal parts.
Board surface at z=0, up is +Z. Units: mm (footprints scale by 0.3937)."""


def _box(sx, sy, sz, rgb, tx, ty, tz):
    return (f'Transform {{ translation {tx} {ty} {tz} children [ Shape {{ appearance Appearance '
            f'{{ material Material {{ diffuseColor {rgb[0]} {rgb[1]} {rgb[2]} }} }} '
            f'geometry Box {{ size {sx} {sy} {sz} }} }} ] }}')


def _wrl(shapes):
    return '#VRML V2.0 utf8\n' + '\n'.join(shapes) + '\n'


BEIGE = (0.85, 0.72, 0.5)
LEAD = (0.8, 0.8, 0.85)
WHITE = (0.95, 0.95, 0.95)
GRAY = (0.75, 0.75, 0.78)
GLASS = (0.9, 0.3, 0.1)
BLACK = (0.05, 0.05, 0.05)
TAN = (0.8, 0.6, 0.3)
BLUE = (0.1, 0.3, 0.8)
BRASS = (0.85, 0.65, 0.2)
GOLD = (0.85, 0.65, 0.2)
DIGIT = {'0': (0.05, 0.05, 0.05), '1': (0.4, 0.2, 0.05), '2': (0.85, 0.1, 0.1),
         '3': (0.95, 0.5, 0.1), '4': (0.95, 0.85, 0.1), '5': (0.1, 0.6, 0.2),
         '6': (0.1, 0.2, 0.8), '7': (0.5, 0.2, 0.7), '8': (0.5, 0.5, 0.5),
         '9': (0.95, 0.95, 0.95)}


def axial_x(d1, d2, mult):
    sh = [_box(10.16, 0.5, 0.5, LEAD, 5.08, 0, 1.5),
          _box(6.3, 2.5, 2.5, BEIGE, 5.08, 0, 1.5)]
    for bx, c in ((3.2, DIGIT[d1]), (4.5, DIGIT[d2]), (5.8, DIGIT[mult]), (7.5, GOLD)):
        sh.append(_box(0.75, 2.56, 2.56, c, bx, 0, 1.5))
    return _wrl(sh)


def axial_y(d1, d2, mult):
    sh = [_box(0.5, 10.16, 0.5, LEAD, 0, -5.08, 1.5),
          _box(2.5, 6.3, 2.5, BEIGE, 0, -5.08, 1.5)]
    for by, c in ((3.2, DIGIT[d1]), (4.5, DIGIT[d2]), (5.8, DIGIT[mult]), (7.5, GOLD)):
        sh.append(_box(2.56, 0.75, 2.56, c, 0, -by, 1.5))
    return _wrl(sh)


def standing_res():
    return _wrl([_box(0.5, 0.5, 1.7, LEAD, 0, 0, 0.85),
                 _box(0.5, 0.5, 6.7, LEAD, 0, -5.08, 3.35),
                 _box(0.5, 2.54, 0.5, LEAD, 0, -3.81, 6.7),
                 _box(3.2, 3.2, 5.0, BEIGE, 0, -2.54, 4.2)])


def zener_m():
    return _wrl([_box(0.5, 0.5, 1.7, LEAD, 0, 0, 0.85),
                 _box(0.5, 0.5, 6.2, LEAD, 0, -5.08, 3.1),
                 _box(0.5, 2.54, 0.5, LEAD, 0, -3.81, 6.2),
                 _box(2.6, 2.6, 4.5, GLASS, 0, -2.54, 3.95),
                 _box(2.7, 2.7, 0.8, BLACK, 0, -2.54, 5.9)])


def disc(rgb):
    return _wrl([_box(0.5, 0.5, 1.5, LEAD, 0, 0, 0.75),
                 _box(0.5, 0.5, 1.5, LEAD, 0, -5.08, 0.75),
                 _box(2.0, 7.4, 7.4, rgb, 0, -2.54, 4.6)])


def conn(sx, sy, cx, cy):
    return _wrl([_box(sx, sy, 6.5, WHITE, cx, cy, 3.25),
                 _box(sx - 1.6, sy - 1.6, 1.2, GRAY, cx, cy, 6.9)])


def hdr_pins(classes, cls):
    sh = [_box(0.64, 0.64, 15.0, BRASS, dx, -dy, -4.0)
          for (dx, dy, _s, _d, _n) in classes[cls].values()]
    return _wrl(sh)


def bp5293_module():
    """ROHM BP5293-50 SIP module: black box 16.0 x 7.2 x 16.8 standing on
    3 pins (IN/GND/OUT at x=-2.54/0/+2.54, origin at GND pin)."""
    sh = [_box(16.0, 7.2, 16.8, BLACK, 0, 0, 3.2 + 8.4),
          _box(16.1, 7.3, 1.2, GRAY, 0, 0, 3.8)]
    for px in (-2.54, 0, 2.54):
        sh.append(_box(0.64, 0.35, 3.2, LEAD, px, 0, 1.6))
    return _wrl(sh)


MODELS = {
    'bp5293.wrl': bp5293_module(),
    'axial_100k.wrl': axial_x('1', '0', '4'),
    'axial_10k.wrl': axial_x('1', '0', '3'),
    'axial_1k.wrl': axial_x('1', '0', '2'),
    'axialY_10k.wrl': axial_y('1', '0', '3'),
    'stand.wrl': standing_res(),
    'zener.wrl': zener_m(),
    'disc_tan.wrl': disc(TAN),
    'disc_blue.wrl': disc(BLUE),
    'conn2v.wrl': conn(6.0, 7.4, 0, -1.25),
    'conn2h.wrl': conn(7.4, 6.0, 1.25, 0),
    'conn6v.wrl': conn(6.0, 17.4, 0, -6.25),
}
