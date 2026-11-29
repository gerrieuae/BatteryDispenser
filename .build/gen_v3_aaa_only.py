# Writes dispenser.json: the SolidCraft build script for AAA_Dispenser.sc.
#   solidcraft-cli run dispenser.json --in empty.sc --save ..\AAA_Dispenser.sc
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
import json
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
P("count_upper", "10", "Rechargeable (NiMH) batteries: front column + upper tray", unit="")
P("count_lower", "10", "Alkaline batteries: rear column + lower tray (at least this many)", unit="")
P("label_upper", "NiMH", "Text on the front", unit="text")
P("label_lower", "ALK", "Text on the rear step", unit="text")
# battery and fit
P("battery_d", "10.5 mm", "AAA diameter (max per IEC; NiMH often the full 10.5)")
P("battery_l", "44.5 mm", "AAA length (alkaline 43.6..44.5, NiMH up to ~44.5)")
P("clear_d", "0.8 mm", "Clearance on the diameter: raise if batteries stick in the columns")
P("clear_l", "1.5 mm", "Clearance on the length")
P("tray_clear", "0.5 mm", "Extra room in each tray position")
P("slope", "6 deg", "Floor slope towards the front: raise if batteries do not roll into the tray", unit="deg")
P("lip_h", "3 mm", "Tray lip height: stops the battery rolling off")
# body
P("wall", "2 mm", "Wall thickness")
P("floor_t", "2 mm", "Floor between the tunnel and the front column")
P("base_t", "2 mm", "Base thickness at the front (thinnest point)")
P("load_headroom", "6 mm", "Free height above a full column, for loading")
P("rear_step", "14 mm", "Rear (alkaline) column sticks up this much above the front one")
P("top_chamfer", "0.8 mm", "45 deg lead-in at the loading openings (inside; the outside top edge is rounded)")
P("round_r", "1 mm", "Radius of the rounded edges (all made in sketches)")
P("slit_w", "3 mm", "View slits in the side walls: width")
P("label_size", "8 mm", "Label capital height")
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
P("s", "battery_d + clear_d", "Slot depth and tunnel height")
P("w_in", "battery_l + clear_l", "Inner width (along the battery)")
P("w_out", "w_in + rib_h + 2*wall", "Outer width (X), body + plate")
P("X_l", "-w_in/2 - wall", "Body outer left face (bed side when printing)")
P("Xp", "w_in/2 + rib_h", "Joint face: body open side = plate inner face")
P("X_t", "Xp - hook_l", "Snap hook tips")
P("Y_back", "3*wall + 2*s", "Back face")
P("Y_rc0", "2*wall + 2*s", "Rear column: back of the slot")
P("Y_rc1", "2*wall + s", "Rear column: front of the slot (divider)")
P("Y_fc0", "wall + s", "Front column: back of the slot (divider)")
P("Y_fc1", "wall", "Front column: front of the slot (front wall)")
P("Y_uli", "-(s + tray_clear)", "Upper tray lip, inner face (room for 1 battery)")
P("Y_ulo", "Y_uli - wall", "Upper tray lip, outer face")
P("Y_lli", "Y_ulo - s - tray_clear", "Lower tray lip, inner face (1 battery past the upper lip)")
P("Y_llo", "Y_lli - wall", "Lower tray lip, outer face")
P("rise", "tan(slope)", "Floor rise per mm towards the back", unit="")
def zlo(Y): return f"(base_t + ({Y} - Y_lli)*rise)"
P("zl_rc0", zlo("Y_rc0"), "Lower path floor at the rear column back")
P("zl_rc1", zlo("Y_rc1"), "Lower path floor under the divider")
P("zl_ulo", zlo("Y_ulo"), "Lower path floor under the upper lip")
P("zl_lli", zlo("Y_lli"), "Lower path floor at the lower lip")
P("zu_fc0", zlo("Y_fc0") + " + s + floor_t", "Upper path floor at the front column back")
P("zu_fc1", zlo("Y_fc1") + " + s + floor_t", "Upper path floor at the front wall")
P("zu_0", zlo("0 mm") + " + s + floor_t", "Upper path floor at the front face")
P("zu_uli", zlo("Y_uli") + " + s + floor_t", "Upper path floor at the upper lip")
P("in_row", "floor((Y_rc1 - Y_lli) / battery_d)", "Alkaline batteries lying in the tunnel and lower tray", unit="")
P("z_front_top", "zu_fc0 + (count_upper - 1)*battery_d + load_headroom", "Front column top (1 battery is in the tray)")
P("z_rear_top", "max(zl_rc0 + max(count_lower - in_row, 1)*battery_d + load_headroom, z_front_top + rear_step)", "Rear column top")
P("cap_lower", "in_row + floor((z_rear_top - load_headroom - zl_rc0) / battery_d)", "Alkaline capacity (can be more than count_lower: the rear column is taller)", unit="")
P("z_big", "z_rear_top + 10 mm", "Above everything (open tops)")

# ---- body and plate: same outer side profile
poly("Sk_Outer", [["Y_back", "0 mm"], ["Y_llo", "0 mm"], ["Y_llo", "zl_lli + lip_h"],
                  ["Y_ulo", "zl_lli + lip_h"], ["Y_ulo", "zu_uli + lip_h"], ["0 mm", "zu_uli + lip_h"],
                  ["0 mm", "z_front_top"], ["Y_fc0", "z_front_top"], ["Y_fc0", "z_rear_top"],
                  ["Y_back", "z_rear_top"]], fillet=["l10.end", "l1.end", "l2.end", "l4.end", "l6.end", "l8.end", "l9.end"])
A("solid.extrude", name="Body_Block", sketch="Sk_Outer", start_offset="X_l", distance="Xp - X_l",
  profiles="all", operation="new", body_name="Body")
A("solid.extrude", name="Plate_Block", sketch="Sk_Outer", start_offset="Xp", distance="wall",
  profiles="all", operation="new", body_name="Plate")
# lower path: rear column, tunnel under the front column, lower tray
# (the polygon runs over the lip top, so the lip's inner top edge is a sketch corner;
#  rounded corners: lip inner top, underside of the upper tray front, divider bottom)
poly("Sk_Lower_Path", [["Y_rc0", "zl_rc0"], ["Y_lli", "zl_lli"], ["Y_lli", "zl_lli + lip_h"],
                       ["Y_llo - 1 mm", "zl_lli + lip_h"], ["Y_llo - 1 mm", "z_big"],
                       ["Y_ulo", "z_big"], ["Y_ulo", "zl_ulo + s"], ["Y_rc1", "zl_rc1 + s"],
                       ["Y_rc1", "z_big"], ["Y_rc0", "z_big"]], fillet=["l2.end", "l6.end", "l7.end"])
A("solid.extrude", name="Lower_Path", sketch="Sk_Lower_Path", start_offset="-w_in/2", distance="w_in + rib_h",
  profiles="all", operation="cut", targets=["Body"])
# upper path: front column, exit under the front wall, upper tray
# (rounded corners: lip inner top, both bottom edges of the front wall)
poly("Sk_Upper_Path", [["Y_fc0", "zu_fc0"], ["Y_uli", "zu_uli"], ["Y_uli", "zu_uli + lip_h"],
                       ["Y_ulo - 1 mm", "zu_uli + lip_h"], ["Y_ulo - 1 mm", "z_big"],
                       ["0 mm", "z_big"], ["0 mm", "zu_0 + s"], ["Y_fc1", "zu_fc1 + s"],
                       ["Y_fc1", "z_big"], ["Y_fc0", "z_big"]], fillet=["l2.end", "l6.end", "l7.end"])
A("solid.extrude", name="Upper_Path", sketch="Sk_Upper_Path", start_offset="-w_in/2", distance="w_in + rib_h",
  profiles="all", operation="cut", targets=["Body"])

# lead-in chamfers: tapered cuts. The front column's back side is not chamfered
# (that wall carries on up as the rear step).
def funnel(name, z0, y_front, y_back, dist):
    A("sketch.create", name="Sk_" + name, plane="XY", offset=z0)
    A("sketch.line", closed=True, points=[["-w_in/2", y_front], ["Xp", y_front],
                                          ["Xp", y_back], ["-w_in/2", y_back]])
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance=dist, taper="45 deg",
      profiles="all", operation="cut", targets=["Body", "Plate"])
funnel("Rear_Lead_In", "z_rear_top - top_chamfer", "Y_rc1", "Y_rc0", "top_chamfer + 1 mm")
funnel("Front_Lead_In", "z_front_top - top_chamfer", "Y_fc1", "Y_fc0 - top_chamfer - 0.05 mm", "top_chamfer")

# view slits through both side walls
A("solid.box", name="Rear_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_rear_top - 8 mm - (zl_rc0 + s + 4 mm)",
  corner=["X_l - 1 mm", "(Y_rc0 + Y_rc1)/2 - slit_w/2", "zl_rc0 + s + 4 mm"],
  operation="cut", targets=["Body", "Plate"])
A("solid.box", name="Front_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_front_top - 8 mm - (zu_fc0 + s + 4 mm)",
  corner=["X_l - 1 mm", "(Y_fc0 + Y_fc1)/2 - slit_w/2", "zu_fc0 + s + 4 mm"],
  operation="cut", targets=["Body", "Plate"])

# labels: XZ plane turned to face the front (-Y); offset moves along +Y
def label(name, text_param, offset, z_base):
    A("sketch.create", name="Sk_" + name, plane="XZ", flip="x", offset=offset)
    A("sketch.text", text_expression=text_param, at=["rib_h/2", z_base], height="label_size",
      align="center", font="Arial", bold=True)
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance="label_depth", direction="negative",
      profiles="all", operation="cut", targets=["Body"])
label("Label_Upper", "label_upper", "0 mm", "z_front_top - label_size - 5 mm")
label("Label_Lower", "label_lower", "Y_fc0", "(z_front_top + z_rear_top)/2 - label_size/2")

# ---- rounded outer edges of the two side faces (body left face, plate outer face):
# a sketched cutter (square minus quarter circle) along each straight edge of the outline.
# It stops round_r short of the rounded profile corners; plain corners keep the full length.
# Arc centre 2 % of round_r further in than a tangent round, so the arc crosses the
# faces at a small angle (a tangent touch defeats the boolean); the cutter also
# reaches 0.05 mm outside both faces. Arc ends: 0.781*r from the corner, mid 0.2729*r.
def edge_cutter(name, target, cx, ux, along, face, inward, lo, hi):
    """cx: side face X, ux: +1/-1 into the part; along: 'Y' or 'Z' (edge direction);
    face: the other face's coordinate (Z for along Y, Y for along Z); inward: +1/-1 into the part."""
    if along == "Y":     # sketch on XZ: x = X, y = -Z, extrude along +Y
        plane, cy, vy = "XZ", f"-({face})", -inward
    else:                # sketch on XY: x = X, y = Y, extrude along +Z
        plane, cy, vy = "XY", f"({face})", inward
    pt = lambda u, v: [f"({cx}) + ({ux})*({u})", f"{cy} + ({vy})*({v})"]
    e = "0.05 mm"
    A("sketch.create", name="Sk_" + name, plane=plane, offset=lo)
    A("sketch.line", points=[pt("0 mm", "0.781*round_r"), pt("-" + e, "0.781*round_r"),
                             pt("-" + e, "-" + e), pt("0.781*round_r", "-" + e), pt("0.781*round_r", "0 mm")])
    A("sketch.arc.three_point", start=pt("0.781*round_r", "0 mm"), end=pt("0 mm", "0.781*round_r"),
      through=pt("0.2729*round_r", "0.2729*round_r"))
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance=f"({hi}) - ({lo})",
      profiles="all", operation="cut", targets=[target])
zll, zul = "zl_lli + lip_h", "zu_uli + lip_h"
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
zu = lambda Y: zlo(Y) + " + s + floor_t"
ribs = [
    rect("Y_rc0 - fit_c - rib_t", "Y_rc0 - fit_c", "zl_rc0 + s + 5 mm", "z_rear_top - 10 mm"),   # rear column, back wall
    rect("Y_rc1 + fit_c", "Y_rc1 + fit_c + rib_t", "zl_rc1 + s + 5 mm", "z_rear_top - 10 mm"),   # rear column, divider
    rect("Y_fc1 + fit_c", "Y_fc1 + fit_c + rib_t", "zu_fc1 + s + 5 mm", "z_front_top - 10 mm"),  # front column, front wall
    rect("Y_fc0 - fit_c - rib_t", "Y_fc0 - fit_c", "zu_fc0 + 5 mm", "z_front_top - 10 mm"),      # front column, divider
    floor_rib("(Y_rc1 + 2*fit_c + rib_t + 1 mm)", "(Y_rc0 - 2*fit_c - rib_t - 1 mm)", zlo),      # rear column floor
    floor_rib("(Y_fc1 + 2*fit_c + rib_t + 1 mm)", "(Y_fc0 - 2*fit_c - rib_t - 1 mm)", zu),       # front column floor
]
A("sketch.create", name="Sk_Ribs", plane="YZ")
for pts in ribs:
    A("sketch.line", closed=True, points=pts)
A("sketch.finish")
A("solid.extrude", name="Ribs", sketch="Sk_Ribs", start_offset="w_in/2", distance="rib_h + 0.01 mm",
  profiles="all", operation="join", targets=["Plate"])

# ---- snap hooks: arm from the plate along the body's outer face, barb at the
# tip (45 deg lead-in) catching in a notch in the body
P("hook_z1", "zl_rc0 + 12 mm", "Back hooks: lower height")
P("hook_z2", "z_rear_top - 12 mm", "Back hooks: upper height")
P("hook_y1", "(Y_fc0 + Y_fc1)/2", "Bottom hooks: under the front column")
P("hook_y2", "(Y_rc0 + Y_rc1)/2", "Bottom hooks: under the rear column")
P("hook_lift", "0.3 mm", "Bottom hooks: arm sits this far above the base underside (keeps it off the bottom face)")

def back_hook(n, zc):
    zb = f"{zc} - hook_w/2"
    A("solid.box", name=f"Back_Hook{n}_Root", length="wall", width="1 mm + fit_c + hook_t", height="hook_w",
      corner=["Xp", "Y_back - 1 mm", zb], operation="join", targets=["Plate"])
    A("solid.box", name=f"Back_Hook{n}_Arm", length="hook_l + wall", width="hook_t", height="hook_w",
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
    A("solid.box", name=f"Bottom_Pocket{n}", length="hook_l + 2 mm", width="hook_w + 2*fit_c",
      height="hook_lift + hook_t + fit_c + 1 mm", corner=["X_t - 1 mm", f"{yb} - fit_c", "-1 mm"],
      operation="cut", targets=["Body"])
    A("solid.box", name=f"Bottom_Notch{n}", length="barb_l + 2*fit_c", width="hook_w + 2*fit_c",
      height="hook_lift + hook_t + barb_d + fit_c + 1 mm", corner=["X_t - fit_c", f"{yb} - fit_c", "-1 mm"],
      operation="cut", targets=["Body"])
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

back_hook(1, "hook_z1")
back_hook(2, "hook_z2")
bottom_hook(1, "hook_y1")
bottom_hook(2, "hook_y2")

# ---- clip test: the back-bottom corner of both parts (one back hook, one bottom
# hook, ribs), cut out of the real parts so it always matches the parameters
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
json.dump({"commands": C}, open("dispenser.json", "w"), indent=1)
print(len(C), "commands")
