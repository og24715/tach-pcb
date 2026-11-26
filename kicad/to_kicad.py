#!/usr/bin/env python3
"""Convert the Python Gerber models (gen_pcb_v2 / gen_pcb_v3) into native
KiCad 10 projects: shared TachPCB.pretty library + per-board projects.
Geometry and nets are identical to the Gerber versions.
Run on omoikane inside ~/workspace/tach-pcb/kicad/."""
import json, math, os, uuid
from kicad_models import MODELS, hdr_pins

ACTIVE_MODELS = {}
MODEL_SCALE = 0.3937

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)

def uid(): return str(uuid.uuid4())
def n2(v):
    s = f"{v:.4f}".rstrip('0').rstrip('.')
    return s if s not in ('', '-0') else '0'

ref = open(os.path.join(HERE, 'ref.kicad_pcb')).read()
cut = len(ref)
for pat in ('\n\t(footprint', '\n\t(segment', '\n\t(via', '\n\t(gr_', '\n\t(zone', '\n\t(group', '\n\t(arc', '\n\t(dimension'):
    i = ref.find(pat)
    if i >= 0: cut = min(cut, i)
SKELETON = ref[:cut]
assert '(layers' in SKELETON and '(setup' in SKELETON

# ---- footprint geometry classes: name -> {num: (dx, dy, size, drill, npth)} ----
CLASSES = {
 'CONN_2P_V': {'1': (0, -1.25, 1.7, 0.9, False), '2': (0, 1.25, 1.7, 0.9, False)},
 'PADS_2P_V30': {'1': (0, -1.5, 1.7, 0.9, False), '2': (0, 1.5, 1.7, 0.9, False)},
 'CONN_2P_H': {'1': (-1.25, 0, 1.7, 0.9, False), '2': (1.25, 0, 1.7, 0.9, False)},
 'CONN_3P_H': {'1': (-2.5, 0, 1.7, 0.9, False), '2': (0, 0, 1.7, 0.9, False), '3': (2.5, 0, 1.7, 0.9, False)},
 'XH_6P_V': {str(i + 1): (0, -6.25 + 2.5 * i, 1.7, 0.9, False) for i in range(6)},
 'AXIAL_10.16_H': {'1': (-5.08, 0, 1.7, 0.9, False), '2': (5.08, 0, 1.7, 0.9, False)},
 'AXIAL_10.16_V': {'1': (0, -5.08, 1.7, 0.9, False), '2': (0, 5.08, 1.7, 0.9, False)},
 'VERT_5.08': {'1': (0, -2.54, 1.7, 0.9, False), '2': (0, 2.54, 1.7, 0.9, False)},
 'SIP3_2.54': {'1': (-2.54, 0, 1.7, 0.9, False), '2': (0, 0, 1.7, 0.9, False), '3': (2.54, 0, 1.7, 0.9, False)},
 'AXIAL_7.62_H': {'1': (-3.81, 0, 1.7, 0.9, False), '2': (3.81, 0, 1.7, 0.9, False)},
 'AXIAL_7.62_V': {'1': (0, -3.81, 1.7, 0.9, False), '2': (0, 3.81, 1.7, 0.9, False)},  # 1 = north pad
 'DO41_10.16_V': {'1': (0, -5.08, 1.8, 1.0, False), '2': (0, 5.08, 1.8, 1.0, False)},  # lying; 1 = north pad = cathode
 'DO41_V': {'1': (0, 2.54, 1.8, 1.0, False), '2': (0, -2.54, 1.8, 1.0, False)},  # 1 = south pad = cathode
 'PTC_5.1_H': {'1': (-2.55, 0, 1.9, 1.0, False), '2': (2.55, 0, 1.9, 1.0, False)},
 'RADIAL_2.54': {'1': (0, -1.27, 1.7, 0.8, False), '2': (0, 1.27, 1.7, 0.8, False)},
 'RADIAL_3.5': {'1': (0, -1.75, 1.7, 0.8, False), '2': (0, 1.75, 1.7, 0.8, False)},
 'MH_3.2': {'': (0, 0, 3.2, 3.2, True)},
 'HDR_H1': {'3': (0.635, 5.715, 1.3, 1.0, False), '12': (-0.635, 0.635, 1.3, 1.0, False),
            '15': (0.635, -1.905, 1.3, 1.0, False), '20': (-0.635, -4.445, 1.3, 1.0, False)},
 'HDR_H2': {'1': (-0.847, -5.503, 1.3, 1.0, False), '10': (0.423, -0.423, 1.3, 1.0, False),
            '20': (0.423, 5.927, 1.3, 1.0, False)},
 'HDR_H2B': {'1': (-0.847, -5.503, 1.3, 1.0, False), '10': (0.423, -0.423, 1.3, 1.0, False),
             '18': (0.423, 4.657, 1.3, 1.0, False), '19': (-0.847, 5.927, 1.3, 1.0, False)},
}
NO_BODY = {'MH_3.2', 'HDR_H1', 'HDR_H2', 'HDR_H2B'}

def class_graphics(cls):
    pads = CLASSES[cls]
    xs = [p[0] for p in pads.values()]; ys = [p[1] for p in pads.values()]
    rs = [p[2] / 2 for p in pads.values()]
    x0, x1 = min(x - r for x, r in zip(xs, rs)), max(x + r for x, r in zip(xs, rs))
    y0, y1 = min(y - r for y, r in zip(ys, rs)), max(y + r for y, r in zip(ys, rs))
    s = ''
    if cls == 'MH_3.2':
        s += (f'\t(fp_circle\n\t\t(center 0 0)\n\t\t(end 2.1 0)\n\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type solid)\n\t\t)\n'
              f'\t\t(fill no)\n\t\t(layer "F.CrtYd")\n\t\t(uuid "{uid()}")\n\t)\n')
    else:
        s += (f'\t(fp_rect\n\t\t(start {n2(x0 - 0.25)} {n2(y0 - 0.25)})\n\t\t(end {n2(x1 + 0.25)} {n2(y1 + 0.25)})\n'
              f'\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "F.CrtYd")\n\t\t(uuid "{uid()}")\n\t)\n')
        if False and cls not in NO_BODY:
            s += (f'\t(fp_rect\n\t\t(start {n2(x0 - 0.3)} {n2(y0 - 0.3)})\n\t\t(end {n2(x1 + 0.3)} {n2(y1 + 0.3)})\n'
                  f'\t\t(stroke\n\t\t\t(width 0.12)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{uid()}")\n\t)\n')
    return s

def prop(name, value, x, y, layer, size=1.0, hide=False, indent='\t\t'):
    s = f'{indent}(property "{name}" "{value}"\n{indent}\t(at {n2(x)} {n2(y)})\n{indent}\t(layer "{layer}")\n'
    if hide: s += f'{indent}\t(hide yes)\n'
    s += (f'{indent}\t(uuid "{uid()}")\n{indent}\t(effects\n{indent}\t\t(font\n{indent}\t\t\t(size {n2(size)} {n2(size)})\n'
          f'{indent}\t\t\t(thickness {n2(size * 0.15)})\n{indent}\t\t)\n{indent}\t)\n{indent})\n')
    return s

def pad_str(num, dx, dy, size, drill, npth, net=None, indent='\t\t'):
    typ = 'np_thru_hole' if npth else 'thru_hole'
    s = (f'{indent}(pad "{num}" {typ} circle\n{indent}\t(at {n2(dx)} {n2(dy)})\n{indent}\t(size {n2(size)} {n2(size)})\n'
         f'{indent}\t(drill {n2(drill)})\n{indent}\t(layers "*.Cu" "*.Mask")\n{indent}\t(remove_unused_layers no)\n')
    if net: s += f'{indent}\t(net "{net}")\n'
    if not npth: s += f'{indent}\t(pintype "passive")\n'
    s += f'{indent}\t(uuid "{uid()}")\n{indent})\n'
    return s

def write_library():
    libdir = os.path.join(HERE, 'TachPCB.pretty')
    os.makedirs(libdir, exist_ok=True)
    for cls, pads in CLASSES.items():
        s = (f'(footprint "{cls}"\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "9.0")\n'
             f'\t(layer "F.Cu")\n\t(descr "TachPCB generated footprint {cls}")\n\t(tags "tachpcb")\n')
        s += prop('Reference', 'REF**', 0, -3.4, 'F.Fab', 1.0)
        s += prop('Value', cls, 0, 3.4, 'F.Fab', 1.0)
        s += prop('Datasheet', '', 0, 0, 'F.Fab', 1.27, hide=True)
        s += prop('Description', '', 0, 0, 'F.Fab', 1.27, hide=True)
        if cls == 'MH_3.2': s += '\t(attr exclude_from_pos_files exclude_from_bom)\n'
        else: s += '\t(attr through_hole)\n'
        s += class_graphics(cls)
        for num, (dx, dy, size, drill, npth) in pads.items():
            s += pad_str(num, dx, dy, size, drill, npth)
        s += '\t(embedded_fonts no)\n)\n'
        open(os.path.join(libdir, f'{cls}.kicad_mod'), 'w').write(s)
    print('library written:', len(CLASSES), 'footprints')

def board_footprint(ref_name, value, cls, pads_g):
    """pads_g: {num: (gx, gy, net)} gerber coords. Returns board footprint text."""
    cpads = CLASSES[cls]
    origins = set()
    for num, (gx, gy, net) in pads_g.items():
        dx, dy = cpads[num][0], cpads[num][1]
        origins.add((round(gx - dx, 3), round(gy + dy, 3)))
    assert len(origins) == 1, f'{ref_name}: inconsistent origin {origins}'
    (ox, oy) = origins.pop()
    s = f'\t(footprint "TachPCB:{cls}"\n\t\t(layer "F.Cu")\n\t\t(uuid "{uid()}")\n\t\t(at {n2(ox)} {n2(BH - oy)})\n'
    s += '\t\t(attr exclude_from_pos_files exclude_from_bom)\n' if cls == 'MH_3.2' else '\t\t(attr through_hole)\n'
    s += prop('Reference', ref_name, 0, -3.4, 'F.Fab', 1.0)
    s += prop('Value', value, 0, 3.4, 'F.Fab', 1.0)
    s += prop('Datasheet', '', 0, 0, 'F.Fab', 1.27, hide=True)
    s += prop('Description', '', 0, 0, 'F.Fab', 1.27, hide=True)
    s += class_graphics(cls).replace('\n\t(', '\n\t\t(').replace('\t(fp_', '\t\t(fp_')
    for num, (dx, dy, size, drill, npth) in cpads.items():
        net = pads_g[num][2] if num in pads_g else None
        s += pad_str(num, dx, dy, size, drill, npth, net)
    mf = ACTIVE_MODELS.get(ref_name)
    if mf:
        mpath, msc, mrz = mf[:3]
        mox = moy = 0
        if len(mf) > 3:  # 'pin1': library model (pin 1 at its origin, pin 2 toward +x) laid onto pads 1 -> 2
            (x1, y1), (x2, y2) = cpads['1'][:2], cpads['2'][:2]
            mox, moy, mrz = x1, -y1, round(math.degrees(math.atan2(y2 - y1, x2 - x1)))
        s += (f'\t\t(model "{mpath}"\n\t\t\t(offset\n\t\t\t\t(xyz {n2(mox)} {n2(moy)} 0)\n\t\t\t)\n'
              f'\t\t\t(scale\n\t\t\t\t(xyz {msc} {msc} {msc})\n\t\t\t)\n'
              f'\t\t\t(rotate\n\t\t\t\t(xyz 0 0 {mrz})\n\t\t\t)\n\t\t)\n')
    s += '\t\t(embedded_fonts no)\n\t)\n'
    return s

def segment(t):
    x1, y1, x2, y2, w, net, layer = t
    return (f'\t(segment\n\t\t(start {n2(x1)} {n2(BH - y1)})\n\t\t(end {n2(x2)} {n2(BH - y2)})\n'
            f'\t\t(width {n2(w)})\n\t\t(layer "{"F" if layer == "F" else "B"}.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{uid()}")\n\t)\n')

def via(v):
    x, y, net = v
    return (f'\t(via\n\t\t(at {n2(x)} {n2(BH - y)})\n\t\t(size 1.5)\n\t\t(drill 0.8)\n'
            f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{uid()}")\n\t)\n')

def gr_text(x, y_top, s, size, layer='F.SilkS', angle=0):
    return (f'\t(gr_text "{s}"\n\t\t(at {n2(x)} {n2(y_top)}{" " + str(angle) if angle else ""})\n\t\t(layer "{layer}")\n\t\t(uuid "{uid()}")\n'
            f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {n2(size)} {n2(size)})\n\t\t\t\t(thickness {n2(size * 0.16)})\n\t\t\t)\n\t\t\t(justify left top)\n\t\t)\n\t)\n')

def part_labels(vals, positions, scale=0.14):
    out = ''
    for ref, (gx, gy) in positions.items():
        out += silk_text(gx, gy, f'{ref} {vals[ref]}', scale)
    return out

def silk_text(gx, gy, s, scale):
    return gr_text(gx, BH - (gy + 7 * scale), s, max(0.6, 5.0 * scale))

def gr_rect_frame(gx0, gy0, gx1, gy1, layer, w=0.25):
    return (f'\t(gr_rect\n\t\t(start {n2(gx0)} {n2(BH - gy1)})\n\t\t(end {n2(gx1)} {n2(BH - gy0)})\n'
            f'\t\t(stroke\n\t\t\t(width {n2(w)})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "{layer}")\n\t\t(uuid "{uid()}")\n\t)\n')

def gr_circle(cx, cy, d, layer, w=0.25, fill='no'):
    return (f'\t(gr_circle\n\t\t(center {n2(cx)} {n2(BH - cy)})\n\t\t(end {n2(cx + d / 2)} {n2(BH - cy)})\n'
            f'\t\t(stroke\n\t\t\t(width {n2(w)})\n\t\t\t(type solid)\n\t\t)\n\t\t(fill {fill})\n\t\t(layer "{layer}")\n\t\t(uuid "{uid()}")\n\t)\n')

FP_TABLE = '(fp_lib_table\n\t(version 7)\n\t(lib (name "TachPCB") (type "KiCad") (uri "${KIPRJMOD}/../TachPCB.pretty") (options "") (descr ""))\n)\n'

def write_project(name, title, body, subdir=''):
    outdir = os.path.join(HERE, subdir, name)
    os.makedirs(outdir, exist_ok=True)
    skel = SKELETON.replace('(title "SERIAL PIC PROGRAMMER")', f'(title "{title}")')
    open(os.path.join(outdir, f'{name}.kicad_pcb'), 'w').write(skel + body + ')\n')
    open(os.path.join(outdir, 'fp-lib-table'), 'w').write(FP_TABLE if not subdir else FP_TABLE.replace('${KIPRJMOD}/../TachPCB.pretty', '${KIPRJMOD}/../../../kicad/TachPCB.pretty'))
    mdir = os.path.join(outdir, 'models'); os.makedirs(mdir, exist_ok=True)
    all_models = dict(MODELS)
    all_models['hdr_h1.wrl'] = hdr_pins(CLASSES, 'HDR_H1')
    all_models['hdr_h2.wrl'] = hdr_pins(CLASSES, 'HDR_H2')
    for fn, txt in all_models.items():
        open(os.path.join(mdir, fn), 'w').write(txt)
    pro = json.load(open(os.path.join(HERE, 'ref.kicad_pro')))
    pro['meta']['filename'] = f'{name}.kicad_pro'
    rules = pro['board']['design_settings']['rules']
    rules['min_clearance'] = 0.2
    rules['min_copper_edge_clearance'] = 0.15
    rules['min_text_height'] = 0.5
    rules['min_text_thickness'] = 0.08
    json.dump(pro, open(os.path.join(outdir, f'{name}.kicad_pro'), 'w'), indent=2)
    print('wrote', outdir)

def load_model(fname):
    src = open(os.path.join(BASE, fname)).read()
    ns = {'__file__': os.path.join(BASE, fname)}
    exec(src.split('# ---------------- self-check')[0], ns)
    return ns

def P(ref_name, value, cls, pads):
    """pads: [(num, gx, gy, net)]"""
    return board_footprint(ref_name, value, cls, {num: (gx, gy, net) for (num, gx, gy, net) in pads})

write_library()

# ================= BIKE INPUT v2 =================
BH = 42.0
_3D = '${KICAD10_3DMODEL_DIR}'
RES_H = (f'{_3D}/Resistor_THT.3dshapes/R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal.step', 1.0, 0)
RES_V = (f'{_3D}/Resistor_THT.3dshapes/R_Axial_DIN0207_L6.3mm_D2.5mm_P5.08mm_Vertical.step', 1.0, 0)
DIO_V = (f'{_3D}/Diode_THT.3dshapes/D_DO-35_SOD27_P5.08mm_Vertical_CathodeUp.step', 1.0, 0)
DISC = (f'{_3D}/Capacitor_THT.3dshapes/C_Disc_D7.5mm_W4.4mm_P5.00mm.step', 1.0, 0)
XH2 = (f'{_3D}/Connector_JST.3dshapes/JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical.step', 1.0, 0)
XH6 = (f'{_3D}/Connector_JST.3dshapes/JST_XH_B6B-XH-A_1x06_P2.50mm_Vertical.step', 1.0, 0)
ACTIVE_MODELS = {'J1': XH2, 'J2': XH2, 'J3': XH2, 'J5': (XH6[0], 1.0, 90),
                 'R1': RES_H, 'D1': DIO_V, 'C1': DISC, 'R3': RES_H,
                 'R5': RES_H, 'R6': RES_V, 'C3': DISC, 'D2': DIO_V,
                 'R7': RES_H, 'C4': DISC, 'R8': RES_V, 'C5': DISC,
                 'D3': DIO_V, 'R10': RES_H, 'R11': RES_H, 'R12': RES_V,
                 'C6': DISC, 'R13': RES_H}
m = load_model('archive/gen_pcb_v2.py')
body = ''
body += P('J1', 'XH-2P TACH', 'CONN_2P_V', [('1', 4, 34, 'TACH_IN'), ('2', 4, 31.5, 'GND')])
body += P('J2', 'XH-2P VBAT', 'CONN_2P_V', [('1', 4, 26, 'VBAT_IN'), ('2', 4, 23.5, 'GND')])
body += P('J3', 'XH-2P TEMP', 'CONN_2P_V', [('1', 4, 18, 'TEMP_IN'), ('2', 4, 15.5, 'GND')])
body += P('J4', 'YPVS PADS', 'PADS_2P_V30', [('1', 6, 10.5, 'YPVS_IN'), ('2', 6, 7.5, 'GND')])
body += P('J5', 'XH-6P TO METER', 'XH_6P_V', [('1', 67, 34, 'TACH_OUT'), ('2', 67, 31.5, 'VBAT_ADC'), ('3', 67, 29, 'TEMP_ADC'),
                                              ('4', 67, 26.5, 'YPVS_ADC'), ('5', 67, 24, '3V3'), ('6', 67, 21.5, 'GND')])
body += P('R1', '100k', 'AXIAL_10.16_H', [('1', 8, 34, 'TACH_IN'), ('2', 18.16, 34, 'NODE_A')])
body += P('D1', 'ZENER 3.3V', 'VERT_5.08', [('1', 22, 34, 'NODE_A'), ('2', 22, 28.92, 'GND')])
body += P('C1', '1nF', 'VERT_5.08', [('1', 26, 34, 'NODE_A'), ('2', 26, 28.92, 'GND')])
body += P('C2', 'SPARE CAP', 'VERT_5.08', [('1', 30, 34, 'NODE_A'), ('2', 30, 28.92, 'GND')])
body += P('R3', '10k', 'AXIAL_10.16_H', [('1', 34, 34, 'NODE_A'), ('2', 44.16, 34, 'TACH_OUT')])
body += P('R4', 'SPARE PD 100k', 'VERT_5.08', [('1', 48, 34, 'TACH_OUT'), ('2', 48, 28.92, 'GND')])
body += P('R5', '100k', 'AXIAL_10.16_H', [('1', 8, 26, 'VBAT_IN'), ('2', 18.16, 26, 'NODE_B')])
body += P('R6', '27k', 'VERT_5.08', [('1', 22, 26, 'NODE_B'), ('2', 22, 20.92, 'GND')])
body += P('C3', '100nF', 'VERT_5.08', [('1', 26, 26, 'NODE_B'), ('2', 26, 20.92, 'GND')])
body += P('D2', 'ZENER 3.3V', 'VERT_5.08', [('1', 30, 26, 'NODE_B'), ('2', 30, 20.92, 'GND')])
body += P('R7', '1k', 'AXIAL_10.16_H', [('1', 38, 26, 'NODE_B'), ('2', 48.16, 26, 'VBAT_ADC')])
body += P('C4', '100nF', 'VERT_5.08', [('1', 50, 26, 'VBAT_ADC'), ('2', 50, 20.92, 'GND')])
body += P('R8', 'PU 3.3k', 'VERT_5.08', [('1', 24, 23.08, '3V3'), ('2', 24, 18, 'TEMP_IN')])
body += P('R9', 'PU SPARE 10k', 'VERT_5.08', [('1', 28, 23.08, '3V3'), ('2', 28, 18, 'TEMP_IN')])
body += P('C5', '100nF', 'VERT_5.08', [('1', 36, 18, 'TEMP_IN'), ('2', 36, 12.92, 'GND')])
body += P('D3', 'ZENER 3.3V', 'VERT_5.08', [('1', 40, 18, 'TEMP_IN'), ('2', 40, 12.92, 'GND')])
body += P('R10', '1k', 'AXIAL_10.16_H', [('1', 44, 18, 'TEMP_IN'), ('2', 54.16, 18, 'TEMP_ADC')])
body += P('R11', '10k', 'AXIAL_10.16_H', [('1', 10, 10.5, 'YPVS_IN'), ('2', 20.16, 10.5, 'NODE_Y')])
body += P('R12', '10k', 'VERT_5.08', [('1', 24, 10.5, 'NODE_Y'), ('2', 24, 5.42, 'GND')])
body += P('C6', '100nF', 'VERT_5.08', [('1', 28, 10.5, 'NODE_Y'), ('2', 28, 5.42, 'GND')])
body += P('R13', '1k', 'AXIAL_10.16_H', [('1', 32, 10.5, 'NODE_Y'), ('2', 42.16, 10.5, 'YPVS_ADC')])
for i, (hx, hy, hd) in enumerate(m['HOLES'], 1):
    body += P(f'H{i}', 'MountingHole', 'MH_3.2', [('', hx, hy, None)])
    body += gr_circle(hx, hy, hd + 0.8, 'F.SilkS', 0.25)
for t in m['T']: body += segment(t)
for v in m['V']: body += via(v)
body += gr_rect_frame(0, 0, 72, 42, 'Edge.Cuts', 0.1)
for (gx, gy, s, sc) in [(6, 37.6, 'BIKE INPUT V2', 0.22), (8, 36.3, 'TACH IN', 0.15), (8, 28.3, 'VBAT IN', 0.15),
                        (8, 20.3, 'TEMP IN', 0.15), (10, 13.3, 'YPVS', 0.15), (52, 35.3, 'TO METER', 0.15),
                        (56, 32.9, 'TACH', 0.11), (56, 30.4, 'VBAT', 0.11), (56, 27.9, 'TEMP', 0.11), (56, 25.4, 'YPVS', 0.11)]:
    body += silk_text(gx, gy, s, sc)
for (dx, dy) in [(6.3, 34), (6.3, 26), (6.3, 18), (8.3, 10.5), (64.7, 34)]:  # pin-1 dots
    body += gr_circle(dx, dy, 1.0, 'F.SilkS', 0.1, 'solid')
body += silk_text(2, 1.9, 'J1 TACH 1:SIG 2:GND   J2 VBAT 1:+12V 2:GND   J3 TEMP 1:SIG 2:GND   J4 YPVS 1:SIG 2:GND', 0.16)
body += silk_text(2, 0.5, 'J5 TO METER 1:TACH 2:VBAT 3:TEMP 4:YPVS 5:3V3 6:GND    (DOT = PIN 1)', 0.16)
body += part_labels({'R1': '100k', 'D1': '3.3V', 'C1': '1nF', 'C2': 'SPARE', 'R3': '10k', 'R4': 'SPARE',
                     'R5': '100k', 'R6': '27k', 'C3': '100nF', 'D2': '3.3V', 'R7': '1k', 'C4': '100nF',
                     'R8': '3.3k', 'R9': 'SPARE 10k', 'C5': '100nF', 'D3': '3.3V', 'R10': '1k',
                     'R11': '10k', 'R12': '10k', 'C6': '100nF', 'R13': '1k'},
                    {'R1': (9.5, 34.95), 'D1': (23.9, 30.5), 'C1': (28.9, 30.5), 'C2': (33.3, 30.5), 'R3': (35, 35.0), 'R4': (45.8, 35.0),
                     'R5': (9.5, 26.95), 'R6': (17.8, 22), 'C3': (27.6, 27.0), 'D2': (31.6, 22.5), 'R7': (39, 26.95), 'C4': (44.5, 22.5),
                     'R8': (21.3, 15.9), 'R9': (26.5, 15.9), 'C5': (34.6, 20), 'D3': (38.6, 14.6), 'R10': (45.2, 20),
                     'R11': (11, 11.45), 'R12': (25, 11.45), 'C6': (29.6, 11.45), 'R13': (43.6, 7.5)})
write_project('bike_input_v2', 'BIKE INPUT V2', body, '../archive/kicad')

# ================= TACH DOCK v1 =================
BH = 36.5
ACTIVE_MODELS = {'J1': (XH2[0], 1.0, 90), 'R1': RES_H, 'D1': DIO_V, 'C1': DISC,
                 'R3': (RES_H[0], 1.0, 90), 'H1': ('models/hdr_h1.wrl', 0.3937, 0), 'H2': ('models/hdr_h2.wrl', 0.3937, 0)}
m3 = load_model('archive/gen_pcb_v3.py')
h1, h2 = m3['h1pos'], m3['h2pos']
body = ''
body += P('J1', 'XH-2P FROM BIKE', 'CONN_2P_H', [('1', 12, 3.6, 'TACH_IN'), ('2', 14.5, 3.6, 'GND')])
body += P('R1', '100k', 'AXIAL_10.16_H', [('1', 12, 29, 'TACH_IN'), ('2', 22.16, 29, 'NODE_A')])
body += P('D1', 'ZENER 3.3V', 'VERT_5.08', [('1', 23.5, 29, 'NODE_A'), ('2', 23.5, 23.92, 'GND')])
body += P('C1', '1nF', 'VERT_5.08', [('1', 26, 29, 'NODE_A'), ('2', 26, 23.92, 'GND')])
body += P('R3', '10k', 'AXIAL_10.16_V', [('1', 28.5, 29, 'NODE_A'), ('2', 28.5, 18.84, 'GP15')])
body += P('H1', 'HDR RIGHT', 'HDR_H1', [('3', *h1(3), 'NC_H1_3'), ('12', *h1(12), 'NC_H1_12'),
                                        ('15', *h1(15), 'GP15'), ('20', *h1(20), 'GND')])
body += P('H2', 'HDR LEFT', 'HDR_H2', [('1', *h2(1), 'NC_H2_1'), ('10', *h2(10), 'NC_H2_10'), ('20', *h2(20), 'GND')])
for t in m3['T']: body += segment(t)
for v in m3['V']: body += via(v)
body += gr_circle(18.25, 18.25, 36.5, 'Edge.Cuts', 0.1)
body += silk_text(9.5, 33.2, 'TACH DOCK V1', 0.17)
body += silk_text(12.6, 1.3, 'IN', 0.13)
for (fx0, fx1) in ((3.2, 6.3), (30.2, 33.3)):
    body += gr_rect_frame(fx0, 10.0, fx1, 23.2, 'F.SilkS', 0.25)
body += gr_circle(32.385, 9.55, 1.2, 'F.SilkS', 0.1, 'solid')
body += gr_circle(2.55, 22.315, 1.2, 'F.SilkS', 0.1, 'solid')
body += gr_circle(12, 5.9, 1.0, 'F.SilkS', 0.1, 'solid')
body += silk_text(8.4, 7.4, 'J1 1:SIG 2:GND', 0.13)
body += part_labels({'R1': '100k', 'D1': '3.3V', 'C1': '1nF', 'R3': '10k'},
                    {'R1': (13, 29.95), 'D1': (25.1, 26), 'C1': (24.6, 21.6), 'R3': (24.2, 20.5)})
write_project('tach_dock_v1', 'TACH DOCK V1', body, '../archive/kicad')

# ================= BIKE POWER v1 =================
BH = 32.0
CAP10 = (f'{_3D}/Capacitor_THT.3dshapes/CP_Radial_D10.0mm_P5.00mm.step', 1.0, 0)
CAP63 = (f'{_3D}/Capacitor_THT.3dshapes/CP_Radial_D6.3mm_P2.50mm.step', 1.0, 0)
DIO_H = (f'{_3D}/Diode_THT.3dshapes/D_DO-41_SOD81_P10.16mm_Horizontal.step', 1.0, 0)
ACTIVE_MODELS = {'J1': XH2, 'J2': XH2, 'F1': DISC, 'D1': DIO_H, 'C1': CAP10,
                 'D2': DIO_V, 'U1': ('models/bp5293.wrl', 0.3937, 0), 'C2': CAP63}
mp = load_model('archive/gen_pcb_pwr.py')
body = ''
body += P('J1', 'XH-2P IN 12V', 'CONN_2P_V', [('1', 3, 25, 'VIN_RAW'), ('2', 3, 22.5, 'GND')])
body += P('F1', 'PTC FUSE', 'VERT_5.08', [('1', 10.5, 25, 'VIN_RAW'), ('2', 10.5, 19.92, 'MID')])
body += P('D1', '1N4007', 'AXIAL_10.16_H', [('1', 14, 19.92, 'MID'), ('2', 24.16, 19.92, 'VIN')])
body += P('C1', '470uF 35V', 'VERT_5.08', [('1', 28, 19.92, 'VIN'), ('2', 28, 14.84, 'GND')])
body += P('D2', 'TVS P4KE15A', 'VERT_5.08', [('1', 36, 21, 'VIN'), ('2', 36, 15.92, 'GND')])
body += P('U1', 'BP5293-50', 'SIP3_2.54', [('1', 38, 11, 'VIN'), ('2', 40.54, 11, 'GND'), ('3', 43.08, 11, 'OUT5V')])
body += P('C2', '100uF 10V', 'RADIAL_2.54', [('1', 54, 11, 'OUT5V'), ('2', 54, 8.46, 'GND')])
body += P('J2', 'XH-2P OUT 5V', 'CONN_2P_V', [('1', 60.5, 11, 'OUT5V'), ('2', 60.5, 8.5, 'GND')])
for i, (hx, hy, hd) in enumerate(mp['HOLES'], 1):
    body += P(f'H{i}', 'MountingHole', 'MH_3.2', [('', hx, hy, None)])
    body += gr_circle(hx, hy, hd + 0.8, 'F.SilkS', 0.25)
for t in mp['T']: body += segment(t)
for v in mp['V']: body += via(v)
body += gr_rect_frame(0, 0, 64, 32, 'Edge.Cuts', 0.1)
body += silk_text(8, 29.6, 'BIKE POWER V1', 0.17)
body += silk_text(6.5, 26.3, 'IN +12V KEY', 0.13)
body += silk_text(52, 13.0, 'OUT +5V', 0.13)
body += silk_text(2, 1.6, 'J1 IN 1:+12V(KEY) 2:GND    J2 OUT 1:+5V 2:GND    (DOT = PIN 1)', 0.15)
for (dx, dy) in [(5.6, 25), (58.2, 11)]:  # pin-1 dots
    body += gr_circle(dx, dy, 1.0, 'F.SilkS', 0.1, 'solid')
body += silk_text(21.8, 20.8, '+', 0.18)   # C1 polarity
body += silk_text(50.3, 12.2, '+', 0.15)   # C2 polarity
body += part_labels({'F1': 'PTC', 'D1': '1N4007', 'C1': '470uF', 'D2': 'TVS', 'U1': 'BP5293-50', 'C2': '100uF'},
                    {'F1': (7, 16.3), 'D1': (16.0, 22.8), 'C1': (24.5, 10.6), 'D2': (38.3, 17.5),
                     'U1': (33, 5.9), 'C2': (48.5, 5.6)})
write_project('bike_power_v1', 'BIKE POWER V1', body, '../archive/kicad')

# ================= TACH DOCK =================
# Parts, nets, routing and silk all come from ../gen_dock.py.
BH = 36.5
XH3 = (f'{_3D}/Connector_JST.3dshapes/JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical.step', 1.0, 0)
DIO41_H = (f'{_3D}/Diode_THT.3dshapes/D_DO-41_SOD81_P10.16mm_Horizontal.step', 1.0, 0)
DIO35_H = (f'{_3D}/Diode_THT.3dshapes/D_DO-35_SOD27_P7.62mm_Horizontal.step', 1.0, 0)
RES_H762 = (f'{_3D}/Resistor_THT.3dshapes/R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal.step', 1.0, 0)
_pin1 = lambda m: (m[0], 1.0, 0, 'pin1')
ACTIVE_MODELS = {'J1': _pin1(XH3), 'R1': _pin1(RES_H762), 'R3': _pin1(RES_H762),
                 'D1': _pin1(DIO35_H), 'D2': _pin1(DIO41_H), 'D3': _pin1(DIO41_H), 'C2': _pin1(CAP63),
                 'C1': ('models/c1.wrl', 0.3937, 0), 'F1': ('models/f1.wrl', 0.3937, 0),
                 'U1': ('models/r78e.wrl', 0.3937, 0),
                 'H1': ('models/hdr_h1.wrl', 0.3937, 0), 'H2': ('models/hdr_h2b.wrl', 0.3937, 0)}
m4 = load_model('gen_dock.py')
def _sline(x0, y0, x1, y1, w=0.25):
    return (f'\t(gr_line\n\t\t(start {n2(x0)} {n2(BH - y0)})\n\t\t(end {n2(x1)} {n2(BH - y1)})\n'
            f'\t\t(stroke\n\t\t\t(width {n2(w)})\n\t\t\t(type solid)\n\t\t)\n'
            f'\t\t(layer "F.SilkS")\n\t\t(uuid "{uid()}")\n\t)\n')
body = ''
for _ref, (_value, _cls, _pads) in m4['PARTS'].items(): body += P(_ref, _value, _cls, _pads)
for t in m4['T']: body += segment(t)
for v in m4['V']: body += via(v)
body += gr_circle(18.25, 18.25, 36.5, 'Edge.Cuts', 0.1)
# text height 6 x scale (0.9mm at scale 0.15): KiCad's glyphs then stay inside the model's 6 x 7 cells
for (gx, gy, txt, sc) in m4['SILK_TEXT']: body += gr_text(gx, BH - (gy + 7 * sc), txt, 6.0 * sc)
for (gx, gy, txt, sc) in m4['SILK_VTEXT']: body += gr_text(gx, BH - gy, txt, 6.0 * sc, angle=90)
for (gx, gy, d) in m4['SILK_RING']: body += gr_circle(gx, gy, d, 'F.SilkS', 0.15)
for (gx, gy, w, h) in m4['SILK_BAR']:
    body += _sline(gx - w / 2, gy, gx + w / 2, gy, h) if w >= h else _sline(gx, gy - h / 2, gx, gy + h / 2, w)
for (gx, gy, d) in m4['SILK_DOT']: body += gr_circle(gx, gy, d, 'F.SilkS', 0.1, 'solid')
# GND pour on both faces. kicad_out.sh fills it (gen_dock.py's own Gerbers carry no pour).
# The GND traces stay, so every GND pad is joined even where the pour is cut off.
body += ('\t(zone\n\t\t(net "GND")\n\t\t(layers "F.Cu" "B.Cu")\n' f'\t\t(uuid "{uid()}")\n' '\t\t(hatch edge 0.5)\n'
         '\t\t(connect_pads\n\t\t\t(clearance 0.3)\n\t\t)\n\t\t(min_thickness 0.25)\n\t\t(filled_areas_thickness no)\n'
         '\t\t(fill yes\n\t\t\t(thermal_gap 0.4)\n\t\t\t(thermal_bridge_width 0.5)\n\t\t\t(island_removal_mode 0)\n\t\t)\n'
         '\t\t(polygon\n\t\t\t(pts\n\t\t\t\t(xy -1 -1) (xy 37.5 -1) (xy 37.5 37.5) (xy -1 37.5)\n\t\t\t)\n\t\t)\n\t)\n')
write_project('tach_dock', 'TACH DOCK', body)
open(os.path.join(HERE, 'tach_dock', 'models', 'hdr_h2b.wrl'), 'w').write(hdr_pins(CLASSES, 'HDR_H2B'))
from kicad_models import _box, _wrl, BLACK, GRAY, LEAD, TAN
# Custom models in the footprint frame (+x east, +y north, origin = footprint origin).
# U1 R-78E5.0-0.5, origin = pin 2: 11.6 x 8.5 x 10.4 on a 0.5 standoff, drawn with the pin row
# 2.0 from the south face (the face is not confirmed; gen_dock.py keeps both sides clear).
_u1 = [_box(11.6, 8.5, 10.4, BLACK, 0.06, 2.25, 0.5 + 5.2)]
for _px in (-2.54, 0, 2.54):
    _u1.append(_box(0.5, 0.25, 0.5, LEAD, _px, 0, 0.25))
open(os.path.join(HERE, 'tach_dock', 'models', 'r78e.wrl'), 'w').write(_wrl(_u1))
# F1 lying flat, origin = pad midpoint: body from gen_dock.py's outline, leads run 1.5 to the pads
(_r, _x0, _y0, _x1, _y1, _rr, _h) = [b for b in m4['BODY'] if b[0] == 'F1'][0]
_fo = [p for p in m4['PARTS']['F1'][2]]
_fx, _fy = (_fo[0][1] + _fo[1][1]) / 2, _fo[0][2]
_f1 = [_box(_x1 - _x0, _y1 - _y0, _h, TAN, (_x0 + _x1) / 2 - _fx, (_y0 + _y1) / 2 - _fy, _h / 2)]
for _px in (-2.55, 2.55):
    _f1.append(_box(0.5, _fy - _y1, 0.5, LEAD, _px, (_y1 - _fy) / 2, _h / 2))
    _f1.append(_box(0.5, 0.5, _h / 2, LEAD, _px, 0, _h / 4))
open(os.path.join(HERE, 'tach_dock', 'models', 'f1.wrl'), 'w').write(_wrl(_f1))
# C1 as a box from the gen_dock.py outline (footprint origin = pad midpoint)
(_r, _x0, _y0, _x1, _y1, _rr, _h) = [b for b in m4['BODY'] if b[0] == 'C1'][0]
open(os.path.join(HERE, 'tach_dock', 'models', 'c1.wrl'), 'w').write(
    _wrl([_box(_x1 - _x0, _y1 - _y0, _h - 2.0, GRAY, 0, 0, 2.0 + (_h - 2.0) / 2)]))
print('done')
