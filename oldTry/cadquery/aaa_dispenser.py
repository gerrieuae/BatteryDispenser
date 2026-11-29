"""
AAA battery dispenser - parametric CadQuery model.

Two gravity columns in one body, both loaded from the top:

  * front column  -> UPPER tray  (rechargeable NiMH)
  * rear column   -> LOWER tray  (alkaline); its batteries roll forward
                     through a tunnel under the front column

The batteries lie flat (axis left-right). The floors slope towards the
front, so the bottom battery rolls into its tray and stops at the lip.
Take the battery from the tray and the next one rolls in. The lower tray
sticks out further than the upper one, so both are easy to grab by the
battery ends.

Side view (front on the right):

          ┌──┐
     rear │  │ front
    (ALK) │  ├──┐ (NiMH)
          │  │  │
          │  │  │
          │  │  ├┐  upper tray
          │  ├══╪╧╗
          └──────────╧┐ lower tray

Print upright (as used), PLA or PETG, no supports needed (bridges only).

Run:
    python aaa_dispenser.py           full dispenser
    python aaa_dispenser.py --test    short test piece (check fit and rolling)

Output (next to this script): <name>.step, <name>.stl, <name>.3mf, <name>_section.png
"""

import math
import sys
from pathlib import Path

import cadquery as cq

# =============================================================================
# Parameters (mm, degrees)
# =============================================================================
battery_d      = 10.5    # AAA diameter (max per IEC; NiMH often full 10.5)
battery_l      = 44.5    # AAA length (alkaline 43.6..44.5, NiMH up to ~44.5)
clear_d        = 0.8     # clearance on the diameter (slot = d + clear_d)
clear_l        = 1.5     # clearance on the length  (inner width = l + clear_l)
tray_clear     = 0.5     # extra room in each tray position

count_upper    = 10      # NiMH, front column + upper tray
count_lower    = 10      # alkaline, rear column + lower tray

wall           = 2.0     # all walls
floor_t        = 2.0     # floor between the tunnel and the front column
base_t         = 2.0     # base thickness at its thinnest (front)
slope_deg      = 6.0     # floor slope towards the front (rolling)
lip_h          = 3.0     # tray lip height above the tray floor
load_headroom  = 6.0     # free height above a full column for loading
rear_step      = 14.0    # rear column sticks up this much above the front one

view_slit_w    = 3.0     # vertical view slits in the side walls (0 = none)
top_chamfer    = 1.2     # lead-in chamfer at the loading openings

label_upper    = "NiMH"
label_lower    = "ALK"
label_size     = 8.0
label_depth    = 0.6     # engraving depth
font_path      = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

name           = "aaa_dispenser"

if "--test" in sys.argv:            # short version to test fit and rolling
    count_upper, count_lower = 3, 6
    rear_step = 8.0
    label_size = 6.0
    name = "aaa_dispenser_test"

# =============================================================================
# Derived geometry, side profile in the Y-Z plane (built with +Y = front,
# turned to Bambu's front (-Y) at the end). X is the battery axis.
# =============================================================================
s      = battery_d + clear_d                 # slot depth / tunnel height
w_in   = battery_l + clear_l                 # inner width (along the battery)
w_out  = w_in + 2 * wall
tan_a  = math.tan(math.radians(slope_deg))
BIG    = 1000.0                              # "open to the top"

# Y positions (front face of the column block at y = 0)
y_back       = -(3 * wall + 2 * s)           # outer back face
y_rear_c0    = -(2 * wall + 2 * s)           # rear column cavity, back
y_rear_c1    = -(2 * wall + s)               # rear column cavity, front (divider back face)
y_front_c0   = -(wall + s)                   # front column cavity, back (divider front face)
y_front_c1   = -wall                         # front column cavity, front (front wall back face)
y_up_lip_in  = s + tray_clear                # upper tray: room for 1 battery
y_up_lip_out = y_up_lip_in + wall
y_lo_lip_in  = y_up_lip_out + s + tray_clear  # lower tray reaches 1 battery past the upper lip
y_lo_lip_out = y_lo_lip_in + wall


def z_lo(y):
    """Floor of the lower path (rear column, tunnel, lower tray)."""
    return base_t + (y_lo_lip_in - y) * tan_a


def z_up(y):
    """Floor of the upper path (front column, upper tray)."""
    return z_lo(y) + s + floor_t


# Capacity -> column heights
pitch = battery_d
# upper: 1 battery in the tray, the rest stacked in the front column
z_front_top = z_up(y_front_c0) + (count_upper - 1) * pitch + load_headroom
# lower: batteries lying in a row between the lower lip and the rear column
in_row = int((y_lo_lip_in - y_rear_c1) // pitch)
z_rear_need = z_lo(y_rear_c0) + max(count_lower - in_row, 1) * pitch + load_headroom
z_rear_top = max(z_rear_need, z_front_top + rear_step)

cap_upper = 1 + int((z_front_top - load_headroom - z_up(y_front_c0)) // pitch)
cap_lower = in_row + int((z_rear_top - load_headroom - z_lo(y_rear_c0)) // pitch)


# =============================================================================
# Solid
# =============================================================================
def profile(points, width):
    """Extrude a Y-Z polygon symmetrically along X."""
    return (cq.Workplane("YZ")
            .polyline(points).close()
            .extrude(width / 2, both=True))


z_lo_lip = z_lo(y_lo_lip_in) + lip_h
z_up_lip = z_up(y_up_lip_in) + lip_h

outer_pts = [
    (y_back, 0),
    (y_lo_lip_out, 0),
    (y_lo_lip_out, z_lo_lip),
    (y_up_lip_out, z_lo_lip),
    (y_up_lip_out, z_up_lip),
    (0, z_up_lip),
    (0, z_front_top),
    (y_front_c0, z_front_top),
    (y_front_c0, z_rear_top),
    (y_back, z_rear_top),
]

lower_path_pts = [
    (y_rear_c0, z_lo(y_rear_c0)),
    (y_lo_lip_in, z_lo(y_lo_lip_in)),
    (y_lo_lip_in, BIG),
    (y_up_lip_out, BIG),
    (y_up_lip_out, z_lo(y_up_lip_out) + s),      # underside of the upper tray
    (y_rear_c1, z_lo(y_rear_c1) + s),            # bottom edge of the divider
    (y_rear_c1, BIG),
    (y_rear_c0, BIG),
]

upper_path_pts = [
    (y_front_c0, z_up(y_front_c0)),
    (y_up_lip_in, z_up(y_up_lip_in)),
    (y_up_lip_in, BIG),
    (0, BIG),
    (0, z_up(0) + s),                            # bottom edge of the front wall
    (y_front_c1, z_up(y_front_c1) + s),
    (y_front_c1, BIG),
    (y_front_c0, BIG),
]

body = (profile(outer_pts, w_out)
        .cut(profile(lower_path_pts, w_in))
        .cut(profile(upper_path_pts, w_in)))

# Lead-in chamfers at the top of both loading openings
if top_chamfer > 0:
    # (cavity back, cavity front, top, chamfer the back edge too?)
    # The front column's back wall continues upwards as the rear step, so it
    # gets no chamfer there.
    for (c0, c1, ztop, back) in ((y_rear_c0, y_rear_c1, z_rear_top, True),
                                 (y_front_c0, y_front_c1, z_front_top, False)):
        cb = top_chamfer if back else 0.0
        bot = cq.Workplane("XY").workplane(offset=ztop - top_chamfer).center(0, (c0 + c1) / 2).rect(w_in, c1 - c0)
        funnel = (bot.workplane(offset=top_chamfer)
                  .center(0, (top_chamfer - cb) / 2)
                  .rect(w_in + 2 * top_chamfer, c1 - c0 + top_chamfer + cb)
                  .loft())
        body = body.cut(funnel)

# View slits in both side walls, one per column
if view_slit_w > 0:
    for (c0, c1, zf, ztop) in ((y_rear_c0, y_rear_c1, z_lo(y_rear_c0) + s + 4, z_rear_top - 8),
                               (y_front_c0, y_front_c1, z_up(y_front_c0) + s + 4, z_front_top - 8)):
        h = ztop - zf
        if h > 5:
            slit = (cq.Workplane("XY")
                    .box(w_out + 2, view_slit_w, h)
                    .edges("|X").fillet(view_slit_w / 2 - 0.01)
                    .translate((0, (c0 + c1) / 2, zf + h / 2)))
            body = body.cut(slit)


def engrave(wp, text, y_face, z_center):
    """Engrave text into a front-facing (+Y) face at y = y_face."""
    plane = cq.Plane(origin=(0, y_face, z_center), xDir=(1, 0, 0), normal=(0, 1, 0))
    kw = {"fontPath": font_path} if Path(font_path).exists() else {}
    txt = (cq.Workplane(plane)
           .text(text, label_size, -label_depth, combine=False,
                 halign="center", valign="center", **kw))
    return wp.cut(txt)


# NiMH on the front wall above the upper exit, ALK on the front of the rear step
body = engrave(body, label_upper, 0, z_front_top - label_size)
if z_rear_top - z_front_top >= label_size + 3:
    body = engrave(body, label_lower, y_front_c0, (z_front_top + z_rear_top) / 2)

# Turn so the trays face Bambu Studio's front (-Y), and put the back on Y = 0
body = body.rotate((0, 0, 0), (0, 0, 1), 180)
bb = body.val().BoundingBox()
body = body.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))

# =============================================================================
# Export
# =============================================================================
out = Path(__file__).resolve().parent
cq.exporters.export(body, str(out / f"{name}.step"))
cq.exporters.export(body, str(out / f"{name}.stl"), tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(body, str(out / f"{name}.3mf"), tolerance=0.02, angularTolerance=0.1)

bb = body.val().BoundingBox()
print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm (W x D x H)")
print(f"  capacity: {label_upper} {cap_upper} (asked {count_upper}), "
      f"{label_lower} {cap_lower} (asked {count_lower})")
print(f"  volume: {body.val().Volume() / 1000:.1f} cm3")

# Section drawing with batteries, to check the geometry
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Polygon

    fig, ax = plt.subplots(figsize=(6, 9))
    clip = lambda pts, zt: [(y, min(z, zt)) for y, z in pts]
    ax.add_patch(Polygon(outer_pts, closed=True, fc="#c9d6e3", ec="k"))
    ax.add_patch(Polygon(clip(lower_path_pts, z_rear_top), closed=True, fc="white", ec="none"))
    ax.add_patch(Polygon(clip(upper_path_pts, z_front_top), closed=True, fc="white", ec="none"))
    ax.add_patch(Polygon(outer_pts, closed=True, fc="none", ec="k"))
    r = battery_d / 2
    # lower row: from the lip backwards, then up the rear column
    y = y_lo_lip_in - r
    n = 0
    while y - r >= y_rear_c1 - 0.01 and n < count_lower:
        ax.add_patch(Circle((y, z_lo(y) + r), r, fc="#e07b39", ec="k")); y -= battery_d; n += 1
    yc = (y_rear_c0 + y_rear_c1) / 2
    z = z_lo(yc) + r
    while n < count_lower:
        ax.add_patch(Circle((yc, z), r, fc="#e07b39", ec="k")); z += battery_d; n += 1
    # upper: one in the tray, rest in the front column
    yt = y_up_lip_in - r
    ax.add_patch(Circle((yt, z_up(yt) + r), r, fc="#3fa34d", ec="k"))
    yc = (y_front_c0 + y_front_c1) / 2
    z = z_up(yc) + r
    for _ in range(count_upper - 1):
        ax.add_patch(Circle((yc, z), r, fc="#3fa34d", ec="k")); z += battery_d
    ax.set_xlim(y_back - 5, y_lo_lip_out + 5)
    ax.set_ylim(-5, z_rear_top + 8)
    ax.set_aspect("equal")
    ax.set_title(f"Section (front on the right)\norange = {label_lower}, green = {label_upper}")
    ax.grid(alpha=0.3)
    fig.savefig(out / f"{name}_section.png", dpi=110, bbox_inches="tight")
except ImportError:
    pass
