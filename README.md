# TACH DOCK — docking carrier with bike power (RP2040-LCD-1.28)
Design spec: RUNBOOK.md.

Versions (2026-12-26):
- **R-78E version** (`kicad/tach_dock/`): through-hole, RECOM R-78E5.0-0.5.
  Header field centred on the board centre, all 40 holes drilled.
- **SMD version** (`kicad/tach_dock_smd/`): surface-mount buck regulator
  (LMR36510) designed with HeyPCB. Same centred 40-hole interface.
- The fabricated boards on hand are the older BP5293-50 version with the
  header field offset 1.65mm toward USB and only 8 holes; superseded.

Ø36.5mm disc that docks onto the back of the Waveshare board. Two
circuits on one disc, one 3-pin connector (J1: +12V / GND / tach):

- **Tach input**: J1-3 -> R1 22k -> node A (D1 zener 3.3V +
  C1 1nF to GND) -> R3 10k -> GP15 (header H1 pin 15).
- **Bike power**: J1-1 (key-switched +12V) -> F1 PTC polyfuse -> D2 1N4007
  (reverse protection) -> VIN rail (D3 TVS P4KE15A + C2 100µF/35V to GND)
  -> U1 R-78E5.0-0.5 -> +5V straight into the Waveshare's **VSYS pin
  (H2 pin 18)**. **No USB cable needed** — the disc's only inputs are
  the tach signal and key-on 12V.
  GND is common on-board: H1-20 + H2-19 + J1-2.

`gen_dock.py` is the single source: parts, real outlines, routing, silk,
self-check and the assembly map `placement_dock.svg`.
`kicad/to_kicad.py` converts the same model into `kicad/tach_dock/`.
Schematic: `schematic.png` (`draw_docs_dock.py`).

Every part sits directly on the board; nothing is stacked. The tallest
part is C2 at 11.5mm (U1 is 10.9). Placement: J1 at the USB rim (south);
F1 lying in the west column; D2 and D3 lying side by side in the middle;
C2 standing east of them; U1 standing across the north. Tach parts
(R1, C1, D1, R3) are in the south-east, away from U1.

## Header holes — all 40 drilled

All 40 positions are drilled so a full 2x10 pin header passes through
uncut. Only these 8 positions have copper pads; the other 32 are
copper-free clearance holes:

- H1 (right): pin 3 (dummy), 12 (dummy), **15 = GP15**, **20 = GND**
- H2 (left): pin 1 (dummy), 10 (dummy), **18 = VSYS (+5V in)**, **19 = GND**

(H2-20 is a clearance hole only. GND uses H2-19.)

## Parts

| Ref | Part | Notes |
|---|---|---|
| J1 | JST-XH 3P top entry (B3B-XH-A) | pin 1 (west, silk dot): key +12V (VTR: black/brown); 2: GND; 3 (east): tach signal (VTR: yellow/green) |
| R1 | 22kΩ | axial, lying north-south, 7.62 pitch |
| R3 | 10kΩ (kit) | axial, lying north-south, 7.62 pitch |
| D1 | BZX55C3V3 (DO-35) | lying, 7.62 pitch; **band (cathode) = north** (silk bar) |
| C1 | 1nF ceramic "102" (kit) | 5.08 pitch |
| F1 | PTC MF-RX040/72 (hold 0.40A) | lying flat, disc toward the USB side; 5.1 pitch |
| D2 | 1N4007 (kit) | lying, 10.16 pitch; **band (cathode) = north** (silk bar) |
| D3 | TVS P4KE15A | lying, 10.16 pitch; **band (cathode) = north** (silk bar) |
| U1 | RECOM R-78E5.0-0.5 | standing; pins west->east: 1 VIN, 2 GND, 3 VOUT. MINMAX M78AR05-0.5 fits the same holes |
| C2 | 100µF/35V electrolytic Ø6.3×11 | standing; **+ = north pad** (silk '+') |

Assembly notes:
- Parts mount on the face AWAY from the Waveshare board; header pins
  protrude from the other face into the board's sockets.
- Trim the leads flush on the Waveshare face: the gap to that board is 3.0mm.
- The silkscreen carries each part's real outline with its ref and value
  (bar = diode cathode side, + = capacitor positive pad, dot = connector pin 1).
- F1: bend both leads 90° about 1.5mm past the end of the coating, lay the
  disc flat on the board inside its outline, and fix it with a dab of
  adhesive (silk "GLUE") so vibration does not work the leads.
- U1: pin 1 (VIN) goes in the west hole (silk "1"). The silk box is larger
  than the module: it keeps both sides of the pin row clear, because which
  face the pins are nearer to has not been checked on a real part.
- J1 housing must sit inside its silk outline (pin 1 = west pin, wide wall
  toward the USB rim). Turned round, the corners overhang the board edge.

## Before ordering — verify against the real board

The header rows' centre offset (1.65mm toward USB from disc centre) is a
PHOTO ESTIMATE. Before ordering, check it against the real board
(1:1 printout overlay `header_check.pdf` or calipers), then set
`HDR_OFFSET` in `gen_dock.py` and regenerate. Other assumptions not yet
checked on real parts are listed in RUNBOOK.md (open items).

## Verification (2026-11-26)

- `python3 gen_dock.py` self-check passes: copper clearances >= 0.3mm,
  every net connected, real part outlines >= 0.3mm apart and inside the
  disc, no part resting on another part's pads, heights within 11.5mm.
- KiCad 10.0.8 (`kicad/kicad_out.sh`, run on omoikane): DRC **0 violations,
  0 unconnected pads, 0 footprint errors** (`kicad/tach_dock/drc_report.txt`);
  Gerbers and renders regenerated with the pour filled; in the renders
  `kicad/tach_dock/render*.png` every 3D model sits on its pads.
- `assembly/` (docked 3D model with the Waveshare board) rebuilt; it now
  reads the part outlines from gen_dock.py. Nothing but the header pins is
  on the Waveshare face.
- Not built or powered yet: no real part has been fitted to this layout.
- **Order with `kicad/tach_dock/tach_dock_kicad_gerber.zip`.** Both copper layers
  carry a GND pour (0.3mm clearance, thermal reliefs on GND pads) that KiCad
  fills; the Gerbers `gen_dock.py` writes for itself have no pour and are
  not tracked.
- JLCPCB: 2-layer / 1.6mm / Ø36.5 round / 5 pcs / white (his choice
  2026-11-24). Check the
  uploader's viewer against `placement_dock.svg` before paying.
