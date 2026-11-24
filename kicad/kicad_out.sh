#!/bin/bash
# Regenerate every KiCad output of tach_dock in the current directory.
set -e
K="flatpak run --command=kicad-cli org.kicad.KiCad"
B=tach_dock.kicad_pcb
# fill the GND pour and save it into the board before anything is plotted
$K pcb drc --refill-zones --save-board --severity-error --severity-warning -o drc_report.txt $B 2>&1 | tail -3
rm -f gerber/* tach_dock_kicad_gerber.zip
$K pcb export gerbers -o gerber/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts $B >/dev/null 2>&1
$K pcb export drill -o gerber/ $B >/dev/null 2>&1
(cd gerber && python3 -m zipfile -c ../tach_dock_kicad_gerber.zip *)
$K pcb render --preset follow_pcb_editor -o render.png --side top -w 1400 -h 1400 $B 2>&1 | tail -1
$K pcb render --preset follow_pcb_editor -o render_iso.png --rotate "-50,0,30" --perspective -w 1400 -h 1400 $B 2>&1 | tail -1
$K pcb render --preset follow_pcb_editor -o render_under.png --side bottom -w 1400 -h 1400 $B 2>&1 | tail -1
ls gerber | wc -l
