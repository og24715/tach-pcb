# KiCad projects (converted 2026-11-22)

Both boards were converted from the Python Gerber generators into native
KiCad 10 projects with identical geometry and nets.

- bike_input_v2/  -- integrated input board (72x42)
- tach_dock_v1/   -- docking disc for the Waveshare RP2040-LCD-1.28
- TachPCB.pretty/ -- shared custom footprint library (10 footprints);
  each project links it via its fp-lib-table.
- to_kicad.py     -- the converter (reruns the conversion from
  ../gen_pcb_v2.py and ../gen_pcb_v3.py models). Edit the Gerber-side
  generators or edit in KiCad directly; do not expect both to stay in
  sync automatically.

DRC (kicad-cli, 2026-11-22): 0 unconnected pads, no clearance/short
errors on either board. Remaining warnings are cosmetic: courtyard
overlaps where parts sit 2mm apart (dense shunt cluster / dock top
band) and, on v2, the two GND bus bars whose ends terminate in open
copper (by design).

KiCad-exported Gerbers for ordering: <board>/<board>_kicad_gerber.zip
(the older Python-generated zips in ../ also remain valid).

Open in KiCad: open the .kicad_pro (or the .kicad_pcb) inside each
folder. Footprint Reference/Value texts live on the Fab layer, so the
silkscreen matches the original Gerber design (titles + labels only);
see ../archive/placement_v2.png and ../placement_dock.svg for the assembly map.

## Silkscreen & 3D models (2026-11-22)
- Silk now carries: wiring legend along the bottom edge of bike_input_v2, pin-1 dots, and a ref+value label next to every part (both boards). DRC silk violations: 0.
- 3D: footprints use the KiCad library STEP models via  (DIN0207 horizontal/vertical resistors, DO-35 vertical cathode-up zeners, C_Disc caps, JST XH connectors; J5 and the dock J1/R3 are rotated 90 deg). Only the dock header pins remain custom VRML boxes (kicad_models.py). Renders: <board>/render.png via kicad-cli pcb render.

- bike_power_v1/ (added 2026-11-22): 64x32 bike 12V->5V supply, ROHM BP5293-50 module (he chose it over OKI-78SR-5 on price, Akizuki 240 yen). DRC 0 violations / 0 unconnected. Gerber: bike_power_v1/bike_power_v1_kicad_gerber.zip. See ../README_pwr.md.
- tach_dock/ (added 2026-11-22): O36.5 docking disc, tach input + bike power on one board; BP5293-50 5V feeds VSYS (H2-18), no USB cable. Rev2: 220uF D8 input can collided with the module body in the 3D render -> U1/F1/D2 shifted +2.54 east, C2 = 100uF/35V D6.3. DRC 0 unconnected / 0 silk errors (5 cosmetic courtyard warnings). Gerber: tach_dock/tach_dock_kicad_gerber.zip. See ../README.md.
- tach_dock/ (2026-11-24): layout redone from ../RUNBOOK.md; the board file is generated from ../gen_dock.py (parts, nets, routing, silk). Outputs via kicad_out.sh (run inside tach_dock/): DRC 0 violations / 0 unconnected, Gerber zip, renders. Library 3D models are placed from pad 1 -> pad 2 of each footprint, so the render matches the pads. Both copper layers carry a GND zone; kicad_out.sh refills it and saves the board before plotting, so tach_dock.kicad_pcb in git is the filled board.
- tach_dock/ (2026-11-26): redesigned from ../RUNBOOK.md (one XH 3P connector, U1 = R-78E5.0-0.5 standing, F1 = MF-RX040/72 lying, no C3; tallest part 11.5). New footprints CONN_3P_H, AXIAL_7.62_V, DO41_10.16_V; custom models r78e.wrl / f1.wrl. DRC 0 violations / 0 unconnected / 0 footprint errors.
