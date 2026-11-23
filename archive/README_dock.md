# TACH DOCK v1 — docking tach carrier for RP2040-LCD-1.28

Disc D36.5 (same outline as the Waveshare board), docks onto the board's two
back headers. Tach circuit only (v1 topology: R1 100k -> D1 zener 3.3V +
C1 1nF -> R3 10k -> GP15). No power needed (passive circuit; the headers
have no 3V3 anyway, only VSYS).

- Generator: `gen_pcb_v3.py` (clearance self-check passed, >= 0.3 mm)
- Gerbers: `tach_dock_v1_gerber.zip` (JLCPCB: 2-layer / 1.6 mm / 36.5x36.5 / 5 pcs / green)
- Pinout basis: `PINOUT.md` (odd pins = OUTER column, even = INNER column;
  rows centred 1.65 mm toward USB from disc centre)

## Selective drilling (important)

A full 40-hole field at 1.27 mm pitch would need ~D1.15 pads with ~0.12 mm
gaps — at the fab's limit. So only 7 holes are drilled:

- H1 (right): pin 15 = GP15 (signal), pin 20 = GND, pins 3 + 12 = mechanical dummies
- H2 (left): pin 20 = GND, pins 1 + 10 = mechanical dummies

Solder pin-header pins only in those 7 positions (or snip a 2x10 header).
Silk outlines mark both fields; silk dots mark each field's pin-1 position.

## Notes

- J1 (bike input, JST-XH 2P) sits at the bottom rim; the connector body may
  overhang the rim slightly — intended, so the cable exits straight out.
- Circuit parts mount on the BOTTOM face (away from the Waveshare board);
  header pins go through and protrude from the top face into the sockets.
- When docking, the Waveshare's back components (battery connector, buttons)
  may keep the two boards from sitting perfectly flat; the pins only need a
  few mm of engagement. Check the fit when the board arrives.
- Row-centre offset (1.65 mm toward USB) comes from a photo estimate —
  verify against the real board before ordering if possible.

