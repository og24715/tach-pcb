# RP2040-LCD-1.28 header pinout (from Waveshare wiki pinout diagram, read 2026-11-22)
Source image: https://www.waveshare.com/w/upload/3/37/RP2040-LCD-1.28_Spec01.png
Orientation below: board BACK facing you, USB-C at the BOTTOM.
Left header = H2, right header = H1. Each 2x10, 1.27mm pitch, centerlines 27.00mm apart.
Numbering: H1 pin 1 is at the USB-C end, increasing away from USB.
           H2 pin 1 is at the FAR end, increasing toward USB (opposite direction!).
Odd pins in one column, even pins in the other.

## H1 (right header), far end (top) -> USB end (bottom)
(20 GND / 19 SWDIO), (18 VSYS / 17 SWCLK), (16 GP7 / 15 GP15), (14 GP6 / 13 GP14),
(12 GP5 / 11 GP13), (10 GP4 / 9 GP12), (8 GP3 / 7 GP11), (6 GP2 / 5 GP10),
(4 GP1 / 3 GP9), (2 GP0 / 1 GP8)

## H2 (left header), far end (top) -> USB end (bottom)
(1 GP24 / 2 GP16), (3 GP25 / 4 GP17), (5 GP26 / 6 GP18), (7 GP27 / 8 GP19),
(9 GP28 / 10 GP20), (11 GP29 / 12 GP21), (13 RUN / 14 GP22), (15 BOOT / 16 GP23),
(17 ADC_AVDD / 18 VSYS), (19 GND / 20 GND)

## Key facts for carrier-board design
- All GP0-GP29 are present (H1: GP0-15, H2: GP16-29).
- NO 3V3 pin and NO 5V/VBUS pin on the headers. Power pins are only:
  VSYS (H1-18, H2-18), GND (H1-20, H2-19, H2-20), ADC_AVDD (H2-17).
  A docked carrier needing 3.3V must regulate it from VSYS itself.
- Meter firmware pins: GP15 = tach (H1-15), GP26 = VBAT (H2-5),
  GP27 = TEMP (H2-7), GP28 = YPVS (H2-9).
Column rule (confirmed from the diagram 2026-11-22): ODD pins are always in
the OUTER column, EVEN pins in the INNER column, on BOTH headers.
