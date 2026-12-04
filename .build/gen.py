# Writes the SolidCraft build script for one of two variants:
#   python gen.py      -> dispenser.json     AAA in front (NiMH), AAA at the back (alkaline)
#   python gen.py aa   -> dispenser_aa.json  AAA in front, AA at the back
#   python gen.py aatest -> dispenser_aa_test.json  short AAA + AA test piece (3 AAA, 5 AA)
#   python gen.py cliptest -> dispenser_cliptest.json  main design + clip test bodies
#   python gen.py test -> dispenser_test.json  short AAA test piece v2
#   python gen.py aaa  -> dispenser_aaa.json  main design with both labels "AAA" (no rechargeables)
#   solidcraft-cli run dispenser.json    --in empty.sc --save ..\AAA_Dispenser.sc
#   solidcraft-cli run dispenser_aa.json --in empty.sc --save ..\AAA_AA_Dispenser.sc
#
# Each column has its own battery size. Both slots end at the plate side, so
# a shorter battery in one column just gives that column a thicker left wall.
#
# Two gravity columns in one body, both loaded from the top. Batteries lie
# flat (axis along X). Front = -Y (Bambu Studio's front).
#   front column -> upper tray (NiMH)
#   rear column  -> lower tray (alkaline), rolling forward through a tunnel
#                   under the front column
# Side profiles are sketched on the YZ plane and extruded along X.
#
# Two parts, both printed flat without supports:
#   Body  - one side wall + all walls; lies on that side wall, open on top
#   Plate - the other side wall (+X, right seen from the front), clips on:
#           1.5 mm locating ribs into the columns, snap hooks on the back
#           and under the base. The slots are rib_h wider on the plate side,
#           so the ribs sit beyond the battery ends and act as end stops.
import json, sys
ARG = sys.argv[1].lower() if len(sys.argv) > 1 else ""
AATEST = ARG == "aatest"   # AAA + AA short test piece: 3 AAA, 5 AA
AA = ARG == "aa" or AATEST
TEST = ARG == "test"   # AAA test piece v2: shorter lower tray, higher lower lip
LABEL_AAA = ARG == "aaa"   # main design, both columns labelled AAA
CLIPTEST = ARG == "cliptest"   # main design + the clip test cut out of it (SolidCraft currently fails that cut)
SHORT = TEST or AATEST  # short test pieces: fewer batteries, lower rear step, smaller labels, 2 back hooks
C = []
def P(n, e, c, unit=None):
    p = {"name": n, "expression": e, "comment": c}
    if unit is not None:
        p["unit"] = unit
    C.append({"command": "parameters.add", "params": p})
def A(cmd, **p): C.append({"command": cmd, "params": p})

def poly(name, pts, offset="0 mm", fillet=None):
    """Closed polygon on the YZ plane; fillet: corners (l<k>.end = end of the k-th line) rounded by round_r."""
    A("sketch.create", name=name, plane="YZ", offset=offset)
    A("sketch.line", closed=True, points=[[y, z] for y, z in pts])
    if fillet:
        A("sketch.fillet", points=fillet, radius="round_r")
    A("sketch.finish")

# ---- parameters: what you normally change
P("count_upper", "3" if SHORT else "10", "Batteries in the front column + upper tray", unit="")
P("count_lower", "6" if TEST else "5" if AATEST else "10", "Batteries in the rear column + lower tray (at least this many)", unit="")
P("label_upper", "AAA" if AA or LABEL_AAA else "NiMH", "Text on the front", unit="text")
P("label_lower", "AA" if AA else "AAA" if LABEL_AAA else "ALK", "Text on the rear step", unit="text")
# batteries and fit
P("front_d", "10.5 mm", "Front column battery diameter (AAA: 10.5 max per IEC)")
P("front_l", "44.5 mm", "Front column battery length (AAA: 43.6..44.5)")
if AA:
    P("rear_d", "14.5 mm", "Rear column battery diameter (AA: 14.5 max per IEC)")
    P("rear_l", "50.5 mm", "Rear column battery length (AA: 49.2..50.5)")
else:
    P("rear_d", "front_d", "Rear column battery diameter (same as the front)")
    P("rear_l", "front_l", "Rear column battery length (same as the front)")
P("clear_d", "0.8 mm", "Clearance on the diameter: raise if batteries stick in the columns")
P("clear_l_up", "0.5 mm", "Front column: clearance on the battery length")
P("clear_l_lo", "0 mm" if AA else "0.5 mm", "Rear column: clearance on the battery length (the plate ribs add a little play)")
P("tray_clear", "0.5 mm", "Extra room in each tray position")
P("tray_gap", "0.5 mm", "Tray opening = battery diameter + this: exactly one battery lies in the open, the next waits under the overhang")
P("slope", "6 deg", "Floor slope towards the front: raise if batteries do not roll into the tray", unit="deg")
P("lip_h", "4.5 mm", "Upper tray lip height: stops the battery rolling off")
P("lip_h_lower", "6 mm" if AA else "5.5 mm", "Lower tray lip height (above the battery centre: the column cannot push it over)")
P("tray_short", "0 mm", "Lower tray made this much shorter (the battery tucks under the upper tray)")
# body
P("wall", "2 mm", "Wall thickness")
P("floor_t", "2 mm", "Floor between the tunnel and the front column")
P("base_t", "4.5 mm", "Base thickness at the front (thinnest point): thick enough for the bottom hook notches under the lower tray")
P("load_headroom", "6 mm", "Free height above a full column, for loading")
P("rear_step", "8 mm" if SHORT else "14 mm", "Rear column sticks up this much above the front one")
P("top_chamfer", "0.8 mm", "45 deg lead-in at the loading openings (inside; the outside top edge is rounded)")
P("round_r", "1 mm", "Radius of the rounded edges (all made in sketches)")
P("slit_w", "3 mm", "View slits in the side walls: width")
P("label_size", "6 mm" if SHORT else "8 mm", "Label capital height")
P("label_depth", "0.6 mm", "Label engraving depth")
# clip-on side plate
P("rib_h", "1.5 mm", "Plate locating ribs: how far they reach into the body")
P("rib_t", "1.2 mm", "Plate locating ribs: thickness")
P("fit_c", "0.2 mm", "Clearance of the ribs and hooks: raise if the plate is too tight")
P("hook_l", "8 mm", "Snap hook arm length (longer = softer)")
P("hook_t", "1.6 mm", "Snap hook arm thickness (thicker = stiffer)")
P("hook_w", "8 mm", "Snap hook width")
P("barb_d", "0.8 mm", "Snap hook barb depth (deeper = holds harder)")
P("barb_l", "2 mm", "Snap hook barb length")
# ---- derived (Y = 0 is the front face of the columns, trays at -Y)
P("s_up", "front_d + clear_d", "Front column slot depth")
P("s_lo", "rear_d + clear_d", "Rear column slot depth and tunnel height")
P("w_up", "front_l + clear_l_up", "Front column inner width (along the battery)")
P("w_lo", "rear_l + clear_l_lo", "Rear column and tunnel inner width (along the battery)")
P("w_max", "max(w_up, w_lo)", "Widest slot")
P("w_out", "w_max + rib_h + 2*wall", "Outer width (X), body + plate")
P("X_l", "-w_max/2 - wall", "Body outer left face (bed side when printing)")
P("Xp", "w_max/2 + rib_h", "Joint face: body open side = plate inner face")
P("X_up0", "Xp - rib_h - w_up", "Front slot: left end (battery end stop)")
P("X_lo0", "Xp - rib_h - w_lo", "Rear slot and tunnel: left end (battery end stop)")
P("X_t", "Xp - hook_l", "Snap hook tips")
P("Y_back", "3*wall + s_up + s_lo", "Back face")
P("Y_rc0", "2*wall + s_up + s_lo", "Rear column: back of the slot")
P("Y_rc1", "2*wall + s_up", "Rear column: front of the slot (divider)")
P("Y_fc0", "wall + s_up", "Front column: back of the slot (divider)")
P("Y_fc1", "wall", "Front column: front of the slot (front wall)")
P("Y_uli", "-(front_d + tray_gap)", "Upper tray lip, inner face (room for 1 front battery)")
P("Y_ulo", "Y_uli - wall", "Upper tray lip, outer face")
P("Y_lli", "Y_ulo - rear_d - tray_gap + tray_short", "Lower tray lip, inner face (1 rear battery past the upper lip)")
P("Y_llo", "Y_lli - wall", "Lower tray lip, outer face")
P("rise", "tan(slope)", "Floor rise per mm towards the back", unit="")
def zlo(Y): return f"(base_t + ({Y} - Y_lli)*rise)"
P("zl_rc0", zlo("Y_rc0"), "Lower path floor at the rear column back")
P("zl_rc1", zlo("Y_rc1"), "Lower path floor under the divider")
P("zl_ulo", zlo("Y_ulo"), "Lower path floor under the upper lip")
P("zl_lli", zlo("Y_lli"), "Lower path floor at the lower lip")
P("zu_fc0", zlo("Y_fc0") + " + s_lo + floor_t", "Upper path floor at the front column back")
P("zu_fc1", zlo("Y_fc1") + " + s_lo + floor_t", "Upper path floor at the front wall")
P("zu_0", zlo("0 mm") + " + s_lo + floor_t", "Upper path floor at the front face")
P("zu_uli", zlo("Y_uli") + " + s_lo + floor_t", "Upper path floor at the upper lip")
P("in_row", "floor((Y_rc1 - Y_lli) / rear_d)", "Rear batteries lying in the tunnel and lower tray", unit="")
P("z_front_top", "zu_fc0 + (count_upper - 1)*front_d + load_headroom", "Front column top (1 battery is in the tray)")
P("z_rear_top", "max(zl_rc0 + max(count_lower - in_row, 1)*rear_d + load_headroom, z_front_top + rear_step)", "Rear column top")
P("cap_lower", "in_row + floor((z_rear_top - load_headroom - zl_rc0) / rear_d)", "Rear capacity (can be more than count_lower: the rear column is taller)", unit="")
P("z_big", "z_rear_top + 10 mm", "Above everything (open tops)")

# ---- body and plate: same outer side profile
poly("Sk_Outer", [["Y_back", "0 mm"], ["Y_llo", "0 mm"], ["Y_llo", "zl_lli + lip_h_lower"],
                  ["Y_ulo", "zl_lli + lip_h_lower"], ["Y_ulo", "zu_uli + lip_h"], ["0 mm", "zu_uli + lip_h"],
                  ["0 mm", "z_front_top"], ["Y_fc0", "z_front_top"], ["Y_fc0", "z_rear_top"],
                  ["Y_back", "z_rear_top"]], fillet=["l10.end", "l1.end", "l2.end", "l4.end", "l6.end", "l8.end", "l9.end"])
A("solid.extrude", name="Body_Block", sketch="Sk_Outer", start_offset="X_l", distance="Xp - X_l",
  profiles="all", operation="new", body_name="Body")
A("solid.extrude", name="Plate_Block", sketch="Sk_Outer", start_offset="Xp", distance="wall",
  profiles="all", operation="new", body_name="Plate")
# lower path: rear column, tunnel under the front column, lower tray
# (the polygon runs over the lip top, so the lip's inner top edge is a sketch corner;
#  rounded corners: lip inner top, underside of the upper tray front, divider bottom)
poly("Sk_Lower_Path", [["Y_rc0", "zl_rc0"], ["Y_lli", "zl_lli"], ["Y_lli", "zl_lli + lip_h_lower"],
                       ["Y_llo - 1 mm", "zl_lli + lip_h_lower"], ["Y_llo - 1 mm", "z_big"],
                       ["Y_ulo", "z_big"], ["Y_ulo", "zl_ulo + s_lo"], ["Y_rc1", "zl_rc1 + s_lo"],
                       ["Y_rc1", "z_big"], ["Y_rc0", "z_big"]], fillet=["l2.end", "l6.end", "l7.end"])
A("solid.extrude", name="Lower_Path", sketch="Sk_Lower_Path", start_offset="X_lo0", distance="w_lo + rib_h",
  profiles="all", operation="cut", targets=["Body"])
# upper path: front column, exit under the front wall, upper tray
# (rounded corners: lip inner top, both bottom edges of the front wall)
poly("Sk_Upper_Path", [["Y_fc0", "zu_fc0"], ["Y_uli", "zu_uli"], ["Y_uli", "zu_uli + lip_h"],
                       ["Y_ulo - 1 mm", "zu_uli + lip_h"], ["Y_ulo - 1 mm", "z_big"],
                       ["0 mm", "z_big"], ["0 mm", "zu_0 + s_up"], ["Y_fc1", "zu_fc1 + s_up"],
                       ["Y_fc1", "z_big"], ["Y_fc0", "z_big"]], fillet=["l2.end", "l6.end", "l7.end"])
A("solid.extrude", name="Upper_Path", sketch="Sk_Upper_Path", start_offset="X_up0", distance="w_up + rib_h",
  profiles="all", operation="cut", targets=["Body"])

# lead-in chamfers: tapered cuts. The front column's back side is not chamfered
# (that wall carries on up as the rear step). Each cutter starts e below the chamfer
# with its outline e inside the slot (the same 45 deg planes), and ends 1 mm above the
# top, so none of its faces lies on a face of the body (that makes the boolean retry).
def funnel(name, x0, z0, y_front, y_back, dist, e="0.1 mm"):
    A("sketch.create", name="Sk_" + name, plane="XY", offset=f"({z0}) - {e}")
    A("sketch.line", closed=True, points=[[f"({x0}) + {e}", f"({y_front}) + {e}"], [f"Xp - {e}", f"({y_front}) + {e}"],
                                          [f"Xp - {e}", y_back], [f"({x0}) + {e}", y_back]])
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance=f"({dist}) + {e}", taper="45 deg",
      profiles="all", operation="cut", targets=["Body", "Plate"])
funnel("Rear_Lead_In", "X_lo0", "z_rear_top - top_chamfer", "Y_rc1", "Y_rc0 - 0.1 mm", "top_chamfer + 1 mm")
# back side 1.05 mm short of the divider: 1 mm above the top it is still 0.05 mm in front of the rear step
funnel("Front_Lead_In", "X_up0", "z_front_top - top_chamfer", "Y_fc1", "Y_fc0 - top_chamfer - 1.05 mm", "top_chamfer + 1 mm")

# view slits through both side walls
A("solid.box", name="Rear_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_rear_top - 8 mm - (zl_rc0 + s_lo + 4 mm)",
  corner=["X_l - 1 mm", "(Y_rc0 + Y_rc1)/2 - slit_w/2", "zl_rc0 + s_lo + 4 mm"],
  operation="cut", targets=["Body", "Plate"])
A("solid.box", name="Front_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_front_top - 8 mm - (zu_fc0 + s_up + 4 mm)",
  corner=["X_l - 1 mm", "(Y_fc0 + Y_fc1)/2 - slit_w/2", "zu_fc0 + s_up + 4 mm"],
  operation="cut", targets=["Body", "Plate"])

# labels: XZ plane turned to face the front (-Y); offset moves along +Y
def label(name, text_param, offset, z_base):
    A("sketch.create", name="Sk_" + name, plane="XZ", flip="x", offset=f"({offset}) - 0.05 mm")   # 0.05 mm in front of the face: a flush start makes the cut retry
    A("sketch.text", text_expression=text_param, at=["rib_h/2", z_base], height="label_size",
      align="center", font="Arial", bold=True)
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance="label_depth + 0.05 mm", direction="negative",
      profiles="all", operation="cut", targets=["Body"])
label("Label_Upper", "label_upper", "0 mm", "z_front_top - label_size - 5 mm")
# centred on the flat part of the step face (below its rounded top edge): on the short test
# pieces a label reaching exactly to the start of the round made the cut retry
label("Label_Lower", "label_lower", "Y_fc0", "(z_front_top + z_rear_top - round_r)/2 - label_size/2")

# ---- rounded outer edges of the two side faces (body left face, plate outer face):
# a sketched cutter (square minus quarter circle) along each straight edge of the outline.
# It stops round_r short of the rounded profile corners; plain corners keep the full length.
# Arc centre 2 % of round_r further in than a tangent round, so the arc crosses the
# faces at a small angle (a tangent touch defeats the boolean). The arc runs on 0.01 mm
# past both faces (ends at v_arc = 0.839*r from the corner, mid 0.2729*r) and the cutter
# reaches 0.1 mm outside them, and each cutter stops 0.05 mm short of its ends: a cutter
# vertex or end face lying exactly on a face of the part makes the boolean retry.
def edge_cutter(name, target, cx, ux, along, face, inward, lo, hi):
    """cx: side face X, ux: +1/-1 into the part; along: 'Y' or 'Z' (edge direction);
    face: the other face's coordinate (Z for along Y, Y for along Z); inward: +1/-1 into the part."""
    if along == "Y":     # sketch on XZ: x = X, y = -Z, extrude along +Y
        plane, cy, vy = "XZ", f"-({face})", -inward
    else:                # sketch on XY: x = X, y = Y, extrude along +Z
        plane, cy, vy = "XY", f"({face})", inward
    pt = lambda u, v: [f"({cx}) + ({ux})*({u})", f"{cy} + ({vy})*({v})"]
    e, d, gap = "0.1 mm", "0.01 mm", "0.05 mm"   # e != gap: where two cutters meet at an inside corner their faces must not coincide
    va = f"(0.98*round_r - sqrt(round_r^2 - (0.98*round_r + {d})^2))"   # arc crosses u = -d (and v = -d) here
    A("sketch.create", name="Sk_" + name, plane=plane, offset=f"({lo}) + {gap}")
    A("sketch.line", points=[pt("-" + d, va), pt("-" + e, va),
                             pt("-" + e, "-" + e), pt(va, "-" + e), pt(va, "-" + d)])
    A("sketch.arc.three_point", start=pt(va, "-" + d), end=pt("-" + d, va),
      through=pt("0.2729*round_r", "0.2729*round_r"))
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance=f"({hi}) - ({lo}) - 2*{gap}",
      profiles="all", operation="cut", targets=[target])
zll, zul = "zl_lli + lip_h_lower", "zu_uli + lip_h"
outline_edges = [   # (name, along, face, inward, lo, hi): lo/hi shortened by round_r at rounded corners
    ("Bottom",      "Y", "0 mm",        +1, "Y_llo + round_r", "Y_back - round_r"),
    ("Lip_Front",   "Z", "Y_llo",       +1, "round_r",         f"{zll} - round_r"),
    ("Lower_Rail",  "Y", zll,           -1, "Y_llo + round_r", "Y_ulo"),
    ("Upper_Lip",   "Z", "Y_ulo",       +1, zll,               f"{zul} - round_r"),
    ("Upper_Rail",  "Y", zul,           -1, "Y_ulo + round_r", "0 mm"),
    ("Front",       "Z", "0 mm",        +1, zul,               "z_front_top - round_r"),
    ("Front_Top",   "Y", "z_front_top", -1, "round_r",         "Y_fc0"),
    ("Step",        "Z", "Y_fc0",       +1, "z_front_top",     "z_rear_top - round_r"),
    ("Rear_Top",    "Y", "z_rear_top",  -1, "Y_fc0 + round_r", "Y_back - round_r"),
    ("Back",        "Z", "Y_back",      -1, "round_r",         "z_rear_top - round_r"),
]
for nm, along, face, inward, lo, hi in outline_edges:
    edge_cutter(f"Round_Body_{nm}", "Body", "X_l", +1, along, face, inward, lo, hi)
    edge_cutter(f"Round_Plate_{nm}", "Plate", "Xp + wall", -1, along, face, inward, lo, hi)

# ---- plate locating ribs: along the column walls and on the column floors,
# fit_c away from the walls, reaching rib_h into the body
def rect(y0, y1, z0, z1):
    return [[y0, z0], [y1, z0], [y1, z1], [y0, z1]]
def floor_rib(y0, y1, zfloor):           # zfloor: function of a Y expression
    za, zb = zfloor(y0), zfloor(y1)
    return [[y0, f"{za} + fit_c"], [y1, f"{zb} + fit_c"], [y1, f"{zb} + fit_c + rib_t"], [y0, f"{za} + fit_c + rib_t"]]
zu = lambda Y: zlo(Y) + " + s_lo + floor_t"
ribs = [
    rect("Y_rc0 - fit_c - rib_t", "Y_rc0 - fit_c", "zl_rc0 + s_lo + 5 mm", "z_rear_top - 10 mm"),   # rear column, back wall
    rect("Y_rc1 + fit_c", "Y_rc1 + fit_c + rib_t", "zl_rc1 + s_lo + 5 mm", "z_rear_top - 10 mm"),   # rear column, divider
    rect("Y_fc1 + fit_c", "Y_fc1 + fit_c + rib_t", "zu_fc1 + s_up + 5 mm", "z_front_top - 10 mm"),  # front column, front wall
    rect("Y_fc0 - fit_c - rib_t", "Y_fc0 - fit_c", "zu_fc0 + 5 mm", "z_front_top - 10 mm"),      # front column, divider
    floor_rib("(Y_rc1 + 2*fit_c + rib_t + 1 mm)", "(Y_rc0 - 2*fit_c - rib_t - 1 mm)", zlo),      # rear column floor
    floor_rib("(Y_fc1 + 2*fit_c + rib_t + 1 mm)", "(Y_fc0 - 2*fit_c - rib_t - 1 mm)", zu),       # front column floor
]
A("sketch.create", name="Sk_Ribs", plane="YZ")
for pts in ribs:
    A("sketch.line", closed=True, points=pts)
A("sketch.finish")
A("solid.extrude", name="Ribs", sketch="Sk_Ribs", start_offset="Xp - rib_h", distance="rib_h + 0.01 mm",
  profiles="all", operation="join", targets=["Plate"])

# ---- snap hooks: arm from the plate along the body's outer face, barb at the
# tip (45 deg lead-in) catching in a notch in the body
N_BACK = 2 if SHORT else 5     # the full-height parts are tall: more back hooks
N_BOTTOM = 5
P("hook_z1", "zl_rc0 + 12 mm", "Back hooks: lowest centre")
P("hook_zt", "z_rear_top - 12 mm", "Back hooks: highest centre")
P("hook_zpitch", f"max((hook_zt - hook_z1) / {N_BACK - 1}, hook_w + 2 mm)",
  "Back hooks: centre-to-centre spacing, even (at least hook_w + 2 mm apart)")
for i in range(1, N_BACK):
    P(f"hook_z{i + 1}", f"hook_z1 + {i}*hook_zpitch", f"Back hook {i + 1} centre")
P("hook_yf", "Y_llo + round_r + 1 mm + fit_c + hook_w/2", "Bottom hooks: frontmost centre (just behind the lower tray lip)")
P("hook_yr", "Y_back - round_r - 1 mm - fit_c - hook_w/2", "Bottom hooks: rearmost centre (under the back wall)")
P("hook_pitch", f"(hook_yr - hook_yf) / {N_BOTTOM - 1}", "Bottom hooks: centre-to-centre spacing, even")
for i in range(N_BOTTOM):
    P(f"hook_y{i + 1}", f"hook_yf + {i}*hook_pitch", f"Bottom hook {i + 1} centre (1 = front)")
P("hook_lift", "0.3 mm", "Bottom hooks: arm sits this far above the base underside (keeps it off the bottom face)")

def back_hook(n, zc):
    zb = f"{zc} - hook_w/2"
    A("solid.box", name=f"Back_Hook{n}_Root", length="wall - 0.1 mm", width="1 mm + fit_c + hook_t", height="hook_w",
      corner=["Xp + 0.05 mm", "Y_back - 1 mm", zb], operation="join", targets=["Plate"])
    A("solid.box", name=f"Back_Hook{n}_Arm", length="hook_l + wall - 0.05 mm", width="hook_t", height="hook_w",
      corner=["X_t", "Y_back + fit_c", zb], operation="join", targets=["Plate"])
    A("sketch.create", name=f"Sk_Back_Barb{n}", plane="XY", offset=zb)
    A("sketch.line", closed=True, points=[["X_t", "Y_back + fit_c"], ["X_t + barb_d", "Y_back + fit_c - barb_d"],
                                          ["X_t + barb_l", "Y_back + fit_c - barb_d"], ["X_t + barb_l", "Y_back + fit_c"]])
    A("sketch.finish")
    A("solid.extrude", name=f"Back_Barb{n}", sketch=f"Sk_Back_Barb{n}", distance="hook_w",
      profiles="all", operation="join", targets=["Plate"])
    A("solid.box", name=f"Back_Notch{n}", length="barb_l + 2*fit_c", width="barb_d + fit_c + 1 mm",
      height="hook_w + 2*fit_c", corner=["X_t - fit_c", "Y_back - barb_d - fit_c", f"{zb} - fit_c"],
      operation="cut", targets=["Body"])

def bottom_hook(n, yc):
    yb = f"{yc} - hook_w/2"
    # pocket for the arm + notch for the barb, cut as one L-shaped profile (two
    # separate boxes leave flush or sliver faces that make later booleans fail);
    # XZ sketch: x = X, y = -Z, extruded along +Y
    zp, zn = "-(hook_lift + hook_t + fit_c)", "-(hook_lift + hook_t + barb_d + fit_c)"
    A("sketch.create", name=f"Sk_Bottom_Pocket{n}", plane="XZ", offset=f"{yb} - fit_c")
    A("sketch.line", closed=True, points=[["X_t - 1 mm", "1 mm"], ["Xp + 1 mm", "1 mm"], ["Xp + 1 mm", zp],
                                          ["X_t + barb_l + fit_c", zp], ["X_t + barb_l + fit_c", zn],
                                          ["X_t - fit_c", zn], ["X_t - fit_c", zp], ["X_t - 1 mm", zp]])
    A("sketch.finish")
    A("solid.extrude", name=f"Bottom_Pocket{n}", sketch=f"Sk_Bottom_Pocket{n}", distance="hook_w + 2*fit_c",
      profiles="all", operation="cut", targets=["Body"])
    # (the arm stops round_r short of the plate's outer face, clear of the rounded edge)
    A("solid.box", name=f"Bottom_Hook{n}_Arm", length="hook_l + wall - round_r", width="hook_w", height="hook_t",
      corner=["X_t", yb, "hook_lift"], operation="join", targets=["Plate"])
    # barb on top of the arm; XZ sketch: x = X, y = -Z, offset along +Y
    A("sketch.create", name=f"Sk_Bottom_Barb{n}", plane="XZ", offset=yb)
    A("sketch.line", closed=True, points=[["X_t", "-(hook_lift + hook_t)"], ["X_t + barb_d", "-(hook_lift + hook_t + barb_d)"],
                                          ["X_t + barb_l", "-(hook_lift + hook_t + barb_d)"], ["X_t + barb_l", "-(hook_lift + hook_t)"]])
    A("sketch.finish")
    A("solid.extrude", name=f"Bottom_Barb{n}", sketch=f"Sk_Bottom_Barb{n}", distance="hook_w",
      profiles="all", operation="join", targets=["Plate"])

for i in range(N_BACK):
    back_hook(i + 1, f"hook_z{i + 1}")
for i in range(N_BOTTOM):
    bottom_hook(i + 1, f"hook_y{i + 1}")

# ---- clip test: the back-bottom corner of both parts (one back hook, one bottom
# hook, ribs), cut out of the real parts so it always matches the parameters.
# Only in the AAA variant: the clips are identical in both, and in the AA variant
# SolidCraft's partial intersect of the body fails ("operation failed: no result").
if CLIPTEST:
    P("ct_x0", "X_t - 4 mm", "Clip test: body slice starts here (X)")
    P("ct_y0", "Y_rc1 + fit_c + rib_t + 0.5 mm", "Clip test: front end (Y), just behind the divider and its rib")
    P("ct_z1", "hook_z1 + hook_w/2 + 5 mm", "Clip test: top (Z)")
    for nm, src, x0, x1 in (("ClipTest_Frame", "Body", "ct_x0", "Xp"),
                            ("ClipTest_Side", "Plate", "X_t - 1 mm", "Xp + wall + 1 mm")):
        A("solid.box", name=nm + "_Region", length=f"({x1}) - ({x0})", width="Y_back + hook_t + 3 mm - ct_y0",
          height="ct_z1 + 1 mm", corner=[x0, "ct_y0", "-1 mm"], operation="new", body_name=nm)
        A("solid.combine", target=nm, tools=[src], operation="intersect", keep_tools=True)
    A("solid.move", bodies=["ClipTest_Frame", "ClipTest_Side"], translate=["0 mm", "-100 mm", "0 mm"])
    A("appearance.assign", bodies=["ClipTest_Frame"], color="#4f8fd6")
    A("appearance.assign", bodies=["ClipTest_Side"], color="#e8913a")

A("appearance.assign", bodies=["Body"], color="#4f8fd6")
A("appearance.assign", bodies=["Plate"], color="#e8913a")
json.dump({"commands": C}, open("dispenser_aa_test.json" if AATEST else "dispenser_aa.json" if AA else "dispenser_test.json" if TEST else "dispenser_cliptest.json" if CLIPTEST else "dispenser_aaa.json" if LABEL_AAA else "dispenser.json", "w"), indent=1)
print(len(C), "commands")
