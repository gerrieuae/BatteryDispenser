# Writes dispenser.json: the SolidCraft build script for AAA_Dispenser.sc.
#   solidcraft-cli run dispenser.json --in empty.sc --save ..\AAA_Dispenser.sc
#
# Two gravity columns in one body, both loaded from the top. Batteries lie
# flat (axis along X). Front = -Y (Bambu Studio's front).
#   front column -> upper tray (NiMH)
#   rear column  -> lower tray (alkaline), rolling forward through a tunnel
#                   under the front column
# Side profiles are sketched on the YZ plane and extruded symmetric along X.
import json
C = []
def P(n, e, c, unit=None):
    p = {"name": n, "expression": e, "comment": c}
    if unit is not None:
        p["unit"] = unit
    C.append({"command": "parameters.add", "params": p})
def A(cmd, **p): C.append({"command": cmd, "params": p})

def poly(name, pts):
    A("sketch.create", name=name, plane="YZ")
    A("sketch.line", closed=True, points=[[y, z] for y, z in pts])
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
P("top_chamfer", "1.2 mm", "45 deg lead-in at the loading openings")
P("slit_w", "3 mm", "View slits in the side walls: width")
P("label_size", "8 mm", "Label capital height")
P("label_depth", "0.6 mm", "Label engraving depth")
# ---- derived (Y = 0 is the front face of the columns, trays at -Y)
P("s", "battery_d + clear_d", "Slot depth and tunnel height")
P("w_in", "battery_l + clear_l", "Inner width (along the battery)")
P("w_out", "w_in + 2*wall", "Outer width (X)")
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

# ---- body: outer side profile
poly("Sk_Outer", [["Y_back", "0 mm"], ["Y_llo", "0 mm"], ["Y_llo", "zl_lli + lip_h"],
                  ["Y_ulo", "zl_lli + lip_h"], ["Y_ulo", "zu_uli + lip_h"], ["0 mm", "zu_uli + lip_h"],
                  ["0 mm", "z_front_top"], ["Y_fc0", "z_front_top"], ["Y_fc0", "z_rear_top"],
                  ["Y_back", "z_rear_top"]])
A("solid.extrude", name="Body", sketch="Sk_Outer", distance="w_out", direction="symmetric",
  profiles="all", operation="new", body_name="Dispenser")
# lower path: rear column, tunnel under the front column, lower tray
poly("Sk_Lower_Path", [["Y_rc0", "zl_rc0"], ["Y_lli", "zl_lli"], ["Y_lli", "z_big"],
                       ["Y_ulo", "z_big"], ["Y_ulo", "zl_ulo + s"], ["Y_rc1", "zl_rc1 + s"],
                       ["Y_rc1", "z_big"], ["Y_rc0", "z_big"]])
A("solid.extrude", name="Lower_Path", sketch="Sk_Lower_Path", distance="w_in", direction="symmetric",
  profiles="all", operation="cut", targets=["Dispenser"])
# upper path: front column, exit under the front wall, upper tray
poly("Sk_Upper_Path", [["Y_fc0", "zu_fc0"], ["Y_uli", "zu_uli"], ["Y_uli", "z_big"],
                       ["0 mm", "z_big"], ["0 mm", "zu_0 + s"], ["Y_fc1", "zu_fc1 + s"],
                       ["Y_fc1", "z_big"], ["Y_fc0", "z_big"]])
A("solid.extrude", name="Upper_Path", sketch="Sk_Upper_Path", distance="w_in", direction="symmetric",
  profiles="all", operation="cut", targets=["Dispenser"])

# lead-in chamfers: tapered cuts. The front column's back side is not chamfered
# (that wall carries on up as the rear step).
def funnel(name, z0, y_front, y_back, dist):
    A("sketch.create", name="Sk_" + name, plane="XY", offset=z0)
    A("sketch.line", closed=True, points=[["-w_in/2", y_front], ["w_in/2", y_front],
                                          ["w_in/2", y_back], ["-w_in/2", y_back]])
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance=dist, taper="45 deg",
      profiles="all", operation="cut", targets=["Dispenser"])
funnel("Rear_Lead_In", "z_rear_top - top_chamfer", "Y_rc1", "Y_rc0", "top_chamfer + 1 mm")
funnel("Front_Lead_In", "z_front_top - top_chamfer", "Y_fc1", "Y_fc0 - top_chamfer", "top_chamfer")

# view slits through both side walls
A("solid.box", name="Rear_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_rear_top - 8 mm - (zl_rc0 + s + 4 mm)",
  corner=["-w_out/2 - 1 mm", "(Y_rc0 + Y_rc1)/2 - slit_w/2", "zl_rc0 + s + 4 mm"],
  operation="cut", targets=["Dispenser"])
A("solid.box", name="Front_Slit", length="w_out + 2 mm", width="slit_w",
  height="z_front_top - 8 mm - (zu_fc0 + s + 4 mm)",
  corner=["-w_out/2 - 1 mm", "(Y_fc0 + Y_fc1)/2 - slit_w/2", "zu_fc0 + s + 4 mm"],
  operation="cut", targets=["Dispenser"])

# labels: XZ plane turned to face the front (-Y); offset moves along +Y
def label(name, text_param, offset, z_base):
    A("sketch.create", name="Sk_" + name, plane="XZ", flip="x", offset=offset)
    A("sketch.text", text_expression=text_param, at=["0 mm", z_base], height="label_size",
      align="center", font="Arial", bold=True)
    A("sketch.finish")
    A("solid.extrude", name=name, sketch="Sk_" + name, distance="label_depth", direction="negative",
      profiles="all", operation="cut", targets=["Dispenser"])
label("Label_Upper", "label_upper", "0 mm", "z_front_top - label_size - 5 mm")
label("Label_Lower", "label_lower", "Y_fc0", "(z_front_top + z_rear_top)/2 - label_size/2")

A("appearance.assign", bodies=["Dispenser"], color="#4f8fd6")
A("body.print_face", body="Dispenser", point=[0, 10, 0])
json.dump({"commands": C}, open("dispenser.json", "w"), indent=1)
print(len(C), "commands")
