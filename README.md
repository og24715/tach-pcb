# TACH DOCK — docking carrier with bike power (RP2040-LCD-1.28)
Design spec: RUNBOOK.md. Layout redone from that spec on 2026-11-24.

Ø36.5mm disc that docks onto the back of the Waveshare board. Two
circuits on one disc:

- **Tach input**: J1 -> R1 100k -> node A (D1 zener 3.3V +
  C1 1nF to GND) -> R3 10k -> GP15 (header H1 pin 15).
- **Bike power**: J2 (key-switched +12V) -> F1 PTC polyfuse -> D2 1N4007
  (reverse protection) -> VIN rail (D3 TVS P4KE15A + C2 100µF/35V to GND)
  -> U1 BP5293-50 -> +5V straight into the Waveshare's **VSYS pin
  (H2 pin 18)**. C3 100µF sits on the 5V output. **No USB cable needed** —
  the disc's only inputs are the tach signal and key-on 12V.
  GND is common on-board: H1-20 + H2-19 + J1-2 + J2-2.

`gen_dock.py` is the single source: parts, real outlines, routing, silk,
self-check, Gerbers and the assembly map `placement_dock.svg`.
`kicad/to_kicad.py` converts the same model into `kicad/tach_dock/`.
Schematic: `schematic.png`.

Placement, USB side (south) to far side: J2 (+12V, west) and J1 (tach,
east) side by side at the USB rim; F1 lying east-west behind J2; C3 (5V)
and C2 (VIN) cans; D3 and D2 standing; U1 across the far cap. Tach parts
(R1, D1, C1, R3) fill the east column. Nothing sits under U1.

## Header holes — only 8 drilled

Solder pin-header pins in these positions ONLY (all other positions have
no hole; a full 40-hole field at 1.27mm pitch is not manufacturable):

- H1 (right): pin 3 (dummy), 12 (dummy), **15 = GP15**, **20 = GND**
- H2 (left): pin 1 (dummy), 10 (dummy), **18 = VSYS (+5V in)**, **19 = GND**

(H2-20 is not used: its pad would touch H2-18's. GND uses H2-19 instead.)

## Parts

| Ref | Part | Notes |
|---|---|---|
| J1 | JST-XH 2P (or solder wires) | east connector. 1 (west pin, silk dot): tach signal (VTR: yellow/green), 2: GND |
| J2 | JST-XH 2P (or solder wires) | west connector. 1 (west pin, silk dot): key +12V (VTR: black/brown), 2: GND |
| R1 | 100kΩ (kit) | axial, flat, 10.16 pitch, north-south |
| R3 | 10kΩ (kit) | axial, flat, 7.62 pitch, east-west |
| D1 | BZX55C3V3 (DO-35) | standing; **band (cathode) = north pad** (silk bar) |
| C1 | 1nF ceramic "102" (kit) | 5.08 pitch |
| F1 | PTC MF-RX135/72 | 5.1 pitch, 1.0 hole; disc Ø12.26 stands east-west, up to 18.26 tall |
| D2 | 1N4007 (kit) | standing, body on the south pad; **band (cathode) = south** (silk bar) |
| D3 | TVS P4KE15A | standing, body on the south pad; **band (cathode) = south** (silk bar) |
| U1 | ROHM BP5293-50 | pins west->east: 1 VIN, 2 GND, 3 VOUT; marking face toward USB, body extends north |
| C2 | 100µF/35V electrolytic Ø6.3×11 | east can; **+ = north pad** (silk '+') |
| C3 | 100µF/16V electrolytic Ø6.3×11 | west can; **+ = north pad** (silk '+') |

Assembly notes:
- Parts mount on the face AWAY from the Waveshare board; header pins
  protrude from the other face into the board's sockets.
- Trim the leads flush on the Waveshare face: the gap to that board is 3.0mm.
- The silkscreen carries each part's real outline with its ref and value
  (bar = diode cathode side, + = capacitor positive pad, dot = connector pin 1).
- J1 / J2 housings must sit inside their silk outlines (pin 1 = west pin,
  wide wall toward the USB rim). Turned round, the corners overhang the board edge.

## Before ordering — verify against the real board

The header rows' centre offset (1.65mm toward USB from disc centre) is a
PHOTO ESTIMATE. Before ordering, check it against the real board
(1:1 printout overlay `header_check.pdf` or calipers), then set
`HDR_OFFSET` in `gen_dock.py` and regenerate.

## Verification (2026-11-24)

- `python3 gen_dock.py` self-check passes: copper clearances >= 0.3mm,
  every net connected, real part outlines >= 0.3mm apart and inside the
  disc, heights within the 19.8mm the case assumes.
- KiCad 10.0.8 (`kicad/kicad_out.sh`, run on omoikane): DRC **0 violations,
  0 unconnected pads, 0 footprint errors** (`kicad/tach_dock/drc_report.txt`);
  Gerbers and renders regenerated with the pour filled; renders
  `kicad/tach_dock/render*.png` with every 3D model sitting on its pads.
- `assembly/` (docked 3D model with the Waveshare board) rebuilt on this
  layout: part positions/sizes taken from gen_dock.py. The connector
  pin-row fix did not move the housings, so the docked model stands.
- **Order with `kicad/tach_dock/tach_dock_kicad_gerber.zip`.** Both copper layers
  carry a GND pour (0.3mm clearance, thermal reliefs on GND pads) that KiCad
  fills; the Gerbers `gen_dock.py` writes for itself have no pour and are no
  longer tracked.
- JLCPCB: 2-layer / 1.6mm / Ø36.5 round / 5 pcs / white (his choice
  2026-11-24). Check the
  uploader's viewer against `placement_dock.svg` before paying.
