#!/usr/bin/env python3
"""1:1 overlay sheet to verify the dock header positions against the real
Waveshare RP2040-LCD-1.28 board back (USB down). Geometry taken from
gen_pcb_v4.py (tach_dock_v2): disc D36.5, header fields 27.00mm apart,
rows centred 1.65mm toward USB from disc centre, 1.27mm pitch."""
import matplotlib
matplotlib.use("PDF")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle
from matplotlib import font_manager

for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
          "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"):
    try:
        font_manager.fontManager.addfont(f)
    except Exception:
        pass
plt.rcParams["font.family"] = "Noto Sans CJK JP"

# gerber-frame positions (mm), origin at disc centre, +y away from USB
def h1pos(p):
    k = (p - 1) // 2
    return (32.385 if p % 2 else 31.115) - 18.25, 10.885 + k * 1.27 - 18.25

def h2pos(p):
    k = (19 - p) // 2 if p % 2 else (20 - p) // 2
    return (4.115 if p % 2 else 5.385) - 18.25, 10.885 + k * 1.27 - 18.25

fig = plt.figure(figsize=(210 / 25.4, 297 / 25.4))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 210)
ax.set_ylim(0, 297)
ax.set_aspect("equal")
ax.axis("off")

CX, CY = 105, 185  # disc centre on page

def P(x, y):
    return (CX + x, CY + y)

# disc outline + centre cross
ax.add_patch(Circle(P(0, 0), 18.25, fill=False, lw=1.2, color="black"))
ax.plot([CX - 3, CX + 3], [CY, CY], color="black", lw=0.6)
ax.plot([CX, CX], [CY - 3, CY + 3], color="black", lw=0.6)

# USB-C protrusion landmark (bottom centre, sticks out ~5.5mm)
ax.add_patch(Rectangle(P(-4.5, -23.75), 9, 5.5, fill=False, lw=1.0, color="black"))
ax.text(CX, CY - 27.5, "USB-C（下）", ha="center", va="top", fontsize=9)

# all 40 socket centres: open circles
for p in range(1, 21):
    for fn in (h1pos, h2pos):
        x, y = fn(p)
        ax.add_patch(Circle(P(x, y), 0.6, fill=False, lw=0.5, color="0.35"))

# the 8 dock drill positions: filled red
drilled = [("H1", p, h1pos) for p in (3, 12, 15, 20)] + \
          [("H2", p, h2pos) for p in (1, 10, 18, 19)]
for name, p, fn in drilled:
    x, y = fn(p)
    ax.add_patch(Circle(P(x, y), 0.55, fill=True, color="red", zorder=5))
    ax.text(CX + x + (3.2 if x > 0 else -3.2), CY + y, f"{name}-{p}",
            ha="left" if x > 0 else "right", va="center", fontsize=6.5, color="red")

# pin-1 markers
for fn, lab in ((h1pos, "H1 pin1"), (h2pos, "H2 pin1")):
    x, y = fn(1)
    ax.add_patch(Circle(P(x, y), 1.6, fill=False, lw=0.9, color="blue"))
    ax.text(CX + x, CY + y - 3.4, lab, ha="center", va="top", fontsize=6.5, color="blue")

# title + instructions
ax.text(105, 282, "ドック ヘッダ位置 1:1 確認シート（TACH DOCK v2）", ha="center", fontsize=13)
ax.text(105, 274,
        "印刷は必ず 100%（実際のサイズ）。下の目盛りが 50.0mm になっているかノギスで確認してから使うこと。\n"
        "基板の裏面（USBを下）に重ね、全40個のソケット中心とグレーの円が合うかを見る。\n"
        "特に、列の中心が基板中心から USB 側へ 1.65mm ずれている点を確認。赤丸8か所がドックの穴位置。\n"
        "向きが合わない場合はシートを裏返して（透かして）試すこと。判定は変わらない。",
        ha="center", va="top", fontsize=8.5, linespacing=1.7)

# calibration bar: exactly 50.0mm
bx, by = 55, 30
ax.plot([bx, bx + 50], [by, by], color="black", lw=1.2)
ax.plot([bx, bx], [by - 2, by + 2], color="black", lw=1.2)
ax.plot([bx + 50, bx + 50], [by - 2, by + 2], color="black", lw=1.2)
ax.text(bx + 25, by + 4.5, "50.0 mm（校正用）", ha="center", fontsize=9)

fig.savefig("header_check.pdf")
print("wrote header_check.pdf")
