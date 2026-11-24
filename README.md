# TACH DOCK V2 — docking carrier with bike power (RP2040-LCD-1.28)
Handover notes for the next designer (Fable 5.2): RUNBOOK.md.

Ø36.5mm disc that docks onto the back of the Waveshare board, same outline
and header positions as TACH DOCK V1. Two circuits on one disc:

- **Tach input** (v1 topology): J1 -> R1 100k -> node A (D1 zener 3.3V +
  C1 1nF to GND) -> R3 10k -> GP15 (header H1 pin 15).
- **Bike power**: J2 (key-switched +12V) -> F1 PTC polyfuse -> D2 1N4007
  (reverse protection) -> VIN rail (D3 TVS P4KE15A + C2 100µF/35V to GND)
  -> U1 BP5293-50 -> +5V straight into the Waveshare's **VSYS pin
  (H2 pin 18)**. C3 100µF sits on the 5V output. **No USB cable needed** —
  the disc's only inputs are the tach signal and key-on 12V.
  GND is common on-board: H1-20 + H2-19 + J1-2 + J2-2.

Generators: `gen_dock.py` (geometry/Gerbers), KiCad project in
`kicad/tach_dock/` (via `kicad/to_kicad.py`). Assembly maps:
`schematic_dock.png`, `placement_dock.png`.

## Header holes — only 8 drilled

Solder pin-header pins in these positions ONLY (all other positions have
no hole; a full 40-hole field at 1.27mm pitch is not manufacturable):

- H1 (right): pin 3 (dummy), 12 (dummy), **15 = GP15**, **20 = GND**
- H2 (left): pin 1 (dummy), 10 (dummy), **18 = VSYS (+5V in)**, **19 = GND**

(H2-20 is not used: its pad would touch H2-18's. GND uses H2-19 instead.)

## Parts

| Ref | Part | Notes |
|---|---|---|
| J1 | JST-XH 2P (or solder wires) | 1: tach signal (VTR: yellow/green), 2: GND |
| J2 | JST-XH 2P (or solder wires) | 1: key +12V (VTR: black/brown), 2: GND |
| R1 | 100kΩ (kit) | axial |
| R3 | 10kΩ (kit) | axial, vertical mount |
| D1 | zener 3.3V (buy) | DO-35 preferred; **band (cathode) = north / signal side** |
| C1 | 1nF ceramic "102" (kit) | |
| F1 | PTC polyfuse RHEF100 (buy) | lead pitch 5.8mm vs board 5.08 — bend leads slightly |
| D2 | 1N4007 (kit) | vertical; **band (cathode) = south (VIN side)** |
| D3 | TVS P4KE15A (buy) | vertical; **band (cathode) = south (VIN side)** |
| U1 | ROHM BP5293-50 (Akizuki ¥240) | pins west->east: 1 VIN, 2 GND, 3 VOUT; body extends north of the pin row |
| C2 | 100µF/35V electrolytic Ø6.3×11, pitch 2.5 (buy) | **+ = north** (silk '+' mark). NOT the 470µF of the standalone power board — see rev2 note |
| C3 | 100µF/16V electrolytic Ø6.3×11, pitch 2.5 (buy) | **+ = north** (silk '+' mark) |

Assembly notes:
- Parts mount on the face AWAY from the Waveshare board; header pins
  protrude from the other face into the board's sockets.
- F1's PTC disc stands close to U1's body — solder it leaning a few
  degrees south if it touches.
- R3's lower half sits under U1's overhang: the module floats ~3mm above
  the board on its pins and the resistor is ~2.5mm tall, so it fits.
- Tall stack: U1 is 16.8mm tall, so this disc needs a deeper case cup
  than case v4.1 (roughly +14mm). Case variant not yet designed.

## rev2 note (2026-11-22)

The first 3D render showed the planned 220µF Ø8 input can physically
colliding with the BP5293 body. Fix: U1/F1/D2 shifted one pin pitch
(2.54mm) east, C2 changed to **100µF/35V Ø6.3**. The TVS does the spike
duty and the module has internal caps, so 100µF in is enough for the
~200mA meter load. The standalone BIKE POWER V1 keeps its 470µF.

## Before ordering — verify against the real board

The header rows' centre offset (1.65mm toward USB from disc centre) is a
PHOTO ESTIMATE, same as dock v1. Before ordering either dock board,
check it against the real board (1:1 printout overlay or calipers).

## Verification (2026-11-22)

- Python model self-check: all clearances >= 0.3mm.
- KiCad DRC: **0 unconnected pads, 0 footprint errors, 0 silk errors**
  (5 cosmetic courtyard-overlap warnings: packed top band + PTC/module).
- Gerbers: `tach_dock_gerber.zip` (Python) and
  `kicad/tach_dock/tach_dock_kicad_gerber.zip` (final silkscreen —
  prefer this one for ordering).
- JLCPCB: 2-layer / 1.6mm / Ø36.5 round / 5 pcs / green. Check the
  uploader's viewer against the renders before paying. Order click = his.
