# BIKE INPUT v2 — integrated input board (tach / battery voltage / water temp / YPVS spare)

Successor to the v1 tach-only board. NOT docked to the meter board: it sits
wherever convenient (e.g. under the seat) and connects to the RP2040 meter
with one harness (J5). Direction decided 2026-11-22; he does not ride in the
rain, so no serious waterproofing is planned.

- Board: 72 x 42 mm, 2-layer, all through-hole (drill 0.9, vias 0.8)
- Generator: `gen_pcb_v2.py` (geometry model + clearance self-check, all >= 0.3 mm)
- Gerbers: `bike_input_v2_gerber.zip` (JLCPCB: 2-layer / 1.6 mm / 72x42 / 5 pcs / green)

## Circuits

| Input | Circuit | Output |
|---|---|---|
| TACH (J1) | R1 100k -> node A: D1 zener 3.3V + C1 1nF (+C2 spare) -> R3 10k; R4 spare pull-down 100k | J5-1 -> GP15 |
| VBAT (J2, key-switched 12V) | R5 100k / R6 27k divider (x0.2126; 15V -> 3.19V), C3 100nF, D2 zener 3.3V, R7 1k, C4 100nF | J5-2 -> GP26 (scale back x4.704) |
| TEMP (J3, thermistor to GND) | pull-up to 3V3: R8 3.3k fitted / R9 10k spare (fit ONE), C5 100nF, D3 zener 3.3V, R10 1k | J5-3 -> GP27 |
| YPVS (J4, spare) | R11 10k / R12 10k divider (5V -> 2.5V), C6 100nF, R13 1k | J5-4 -> GP28 |

J5 (to meter, JST-XH 6P), top to bottom: 1 TACH, 2 VBAT, 3 TEMP, 4 YPVS, 5 3V3, 6 GND.
J1/J2/J3 (JST-XH 2P): pin1 = signal, pin2 = GND. J4 is plain pads.
3V3 comes FROM the meter board through J5-5 (powers the TEMP pull-ups only).

## Notes

- Values not yet measured on a real bike: tach pulses/rev and the stock
  thermistor curve. The tach topology is unchanged from v1; the TEMP
  pull-up is swappable (R8/R9) because the sensor curve is unknown.
- Zener D1/D2/D3 = 3.3V (BZX55C3V3 class) — the one part not in his kit.
- Routing: B.Cu horizontal runs + GND buses; F.Cu vertical jogs + 3V3 rail;
  GND stubs join the F.Cu trunk through vias at x=52.
