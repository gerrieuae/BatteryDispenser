# AAA battery dispenser

A parametric desktop dispenser for AAA batteries, modelled in SolidCraft. Rechargeable (NiMH) and alkaline cells are kept apart in two gravity columns, both loaded from the top. Each column delivers one battery at a time to its own tray at the bottom: alkaline in the lower tray, NiMH in the tray just above it. Take the battery from a tray and the next one rolls in.

Two parts that clip together: the **body** and a **side plate**. Both print flat, with no supports and no bridges.

## Pictures

| AAA (NiMH + alkaline) | AAA + AAA | AAA + AA | AAA + AA test piece |
|---|---|---|---|
| ![AAA dispenser](pictures/AAA_Dispenser_iso.png) | ![AAA + AAA dispenser](pictures/AAA_Dispenser_AAA_AAA_iso.png) | ![AAA + AA dispenser](pictures/AAA_AA_Dispenser_iso.png) | ![AAA + AA test piece](pictures/AAA_AA_Dispenser_Test_iso.png) |

Blue is the body, orange the snap-on side plate.

### Test print: the two snap-on pieces as they print

Body on its left side wall, walls up; plate on its outer face, clips and ribs up. No supports.

**AAA test piece** (`AAA_Dispenser_Test_Body.3mf` + `AAA_Dispenser_Test_Plate.3mf`)

![AAA test piece, print layout](pictures/AAA_Dispenser_Test_print.png)

**AAA + AA test piece** (`AAA_AA_Dispenser_Test_Body.3mf` + `AAA_AA_Dispenser_Test_Plate.3mf`)

![AAA + AA test piece, print layout](pictures/AAA_AA_Dispenser_Test_print.png)

## Files

| File | What |
|---|---|
| `AAA_Dispenser.sc` | **Main design**, fully parametric (bodies `Body` and `Plate`) |
| `AAA_Dispenser_Body.3mf`, `AAA_Dispenser_Plate.3mf` | Print files, 10 NiMH + 10 (14) alkaline, already lying in print orientation |
| `AAA_Dispenser_Test.sc` | **Test piece v2** design (`python gen.py test` → `dispenser_test.json`): 3 NiMH, 6 alkaline, two back hooks; otherwise the same settings as the main design (approved test print). The previous version is in `backup/test_v3/` |
| `AAA_Dispenser_Test_Body.3mf`, `AAA_Dispenser_Test_Plate.3mf` | Test piece v2 print files (export: `solidcraft-cli run exp_test.json --in ..\AAA_Dispenser_Test.sc`). The first test piece is in `backup/test_v1/`, v2 with three bottom hooks in `backup/test_v2/`. All files from before the 5-hook change are in `backup/v_before_5clips/` |
| `AAA_Dispenser_Test_PrintPlate.3mf`, `AAA_AA_Dispenser_Test_PrintPlate.3mf` | Both test parts in one file, laid out side by side (10 mm apart) in print orientation: open and slice |
| `Clip_Test_Frame.3mf`, `Clip_Test_Side.3mf` | **Clip test** (about 10 minutes): the back-bottom corner of both parts with one back hook, one bottom hook and the ribs. `python gen.py cliptest` builds the main design with the clip test bodies (it builds again; it used to fail with "boolean Intersect: no result"); the files here match the current hooks |
| `AAA_Dispenser.step` | STEP export, assembled |
| `AAA_Dispenser_AAA_AAA.sc` (+ `_Body.3mf`, `_Plate.3mf`, `.step`), `parameters_AAA_AAA.csv` | **AAA + AAA**: the main design with both columns labelled AAA, for when there are no rechargeables (`python gen.py aaa` → `dispenser_aaa.json`, export with `exp_aaa_aaa.json`). The plate is the same as the main design's |
| `AAA_AA_Dispenser.sc` | **AAA + AA variant**: AAA in the front column, AA in the rear column (labels AAA / AA) |
| `AAA_AA_Dispenser_Body.3mf`, `AAA_AA_Dispenser_Plate.3mf` | Print files of the AAA + AA variant: 10 AAA + 10 (11) AA |
| `AAA_AA_Dispenser_Test.sc`, `AAA_AA_Dispenser_Test_Body.3mf`, `AAA_AA_Dispenser_Test_Plate.3mf` | Short test piece of the AAA + AA variant (3 AAA, 5 AA, two back hooks, otherwise the same as the AAA + AA design; `python gen.py aatest` → `dispenser_aa_test.json`, export with `exp_aa_test.json`) |
| `AAA_AA_Dispenser.step`, `parameters_AAA_AA.csv` | STEP and parameter table of the AAA + AA variant |
| `parameters.csv` | Parameter table exported from the design |
| `.build/` | `gen.py` writes `dispenser.json` (`gen.py aa`: `dispenser_aa.json`, exported with `exp_aa.json`; `gen.py test` / `gen.py aatest`: the two short test pieces), which rebuilds the design from `empty.sc`; `exp.json` exports the 3MF, STEP and CSV; `exp_test.json` exports the test piece; `p1..p5*.png` are pictures of the parts; `gen_v1_onepiece.py`, `gen_v2_noround.py` and `gen_v3_aaa_only.py` are earlier versions (one piece; two parts without rounded edges; one battery size only) |
| `oldTry/cadquery/` | First version, made in CadQuery (not used any more) |
| `pictures/` | The pictures above (`solidcraft-cli snapshot ..\X.sc --view iso --width 900 --height 1000 --no-grid --no-axes`; print layouts with `.build/view_print_test.json` / `view_print_aa_test.json`) |
| `backup/` | Local copies of earlier versions (not in the git repo; git history replaces them from here on) |

## How it works

- Batteries lie flat, their axis left-right, stacked in two slots.
- The **front column** (NiMH) drops onto a floor that slopes 6° to the front, rolls under the front wall into the **upper tray**, and stops at a 4.5 mm lip. The tray is open for exactly one battery (+ 0.5 mm); the next waits under the front wall. Lift the tray battery straight up by its ends.
- The **rear column** (alkaline) rolls forward through a **tunnel under the front column** into the **lower tray**, which reaches one battery further forward than the upper tray, so both are easy to pick up by the ends.
- The rear column stands `rear_step` higher than the front one, so both openings are easy to reach. Lead-in chamfers at the tops help loading.
- View slits in both side walls show how many are left. Labels are engraved on the front and on the rear step.

### Two parts, clipped together

Printed in one piece, the tunnel roof, the tray undersides and the exit edges would all be long overhangs. So the dispenser is split along its right side wall (seen from the front):

- **Body**: the left side wall and every other wall. It prints lying on that side wall; all walls stand straight up and the top is open, so there is nothing to bridge.
- **Plate**: the right side wall. It prints flat on its outer face.
- **Locating ribs** (1.5 mm high, 1.2 mm thick) on the inside of the plate fit just inside the column walls and on the column floors, with 0.2 mm clearance, and hold the plate in place. The slots are 1.5 mm wider on the plate side, so the ribs sit beyond the battery ends and also act as the end stops.
- **Rounded edges**: all outside edges and the edges the batteries roll over are rounded 1 mm (`round_r`). Everything is drawn in the sketches, no fillet features: the side profile corners with sketch fillets, the battery path edges (lip tops, front wall and divider bottoms, upper tray underside) in the cavity sketches, and the edges round the two side faces with sketched cutters (a square minus a quarter circle) along each edge. The cutter arcs sit 2 % of the radius further in than a perfect round, so they cross the faces at a slight angle (a 0.02 mm step, not visible), which keeps the booleans reliable.
- **Ten snap hooks** on the plate: five on the back, spaced evenly up the full height (the test pieces have two), and five under the base, spaced evenly from the lower tray lip to the back wall. The base is 4.5 mm thick, so the bottom notches have solid floor above them even at the front. The barbs snap into notches in the body; the bottom hooks lie in pockets, so the base still stands flat. Press a hook outwards to take the plate off.

## Parameters

Open `AAA_Dispenser.sc` and change the parameters (Modify → Parameters). The column heights follow automatically.

| Parameter | Default | Meaning |
|---|---|---|
| `count_upper` | 10 | NiMH batteries (front column + upper tray) |
| `count_lower` | 10 | Alkaline batteries, at least this many; `cap_lower` shows the real capacity (14, as the rear column is taller) |
| `label_upper` / `label_lower` | NiMH / ALK | Engraved texts |
| `front_d` / `front_l` | 10.5 / 44.5 mm | Battery size, front column (AAA) |
| `rear_d` / `rear_l` | = front (AAA + AA variant: 14.5 / 50.5 mm) | Battery size, rear column |
| `clear_d` / `clear_l_up` / `clear_l_lo` | 0.8 / 0.5 / 0.5 mm (AA column: 0) | Clearance on the diameter, and on the length of each column; raise if batteries stick |
| `tray_gap` | 0.5 mm | Tray opening = battery diameter + this |
| `slope` | 6° | Floor slope; raise if batteries do not roll into the tray |
| `lip_h` / `lip_h_lower` | 4.5 / 5.5 mm (AA: 6 mm) | Upper / lower tray lip height. The lower lip is at or near the battery centre, so the column behind cannot push the tray battery over it |
| `wall`, `floor_t` | 2 mm | Wall and tunnel roof thickness |
| `base_t` | 4.5 mm | Base thickness at the front (holds the bottom hook notches) |
| `rear_step` | 14 mm | Height of the alkaline column above the NiMH column (holds the ALK label) |
| `load_headroom` | 6 mm | Free room above a full column |
| `slit_w`, `label_size`, `label_depth` | 3, 8, 0.6 mm | Details |
| `rib_h` / `rib_t` | 1.5 / 1.2 mm | Plate locating ribs: height into the body, thickness |
| `fit_c` | 0.2 mm | Clearance of the ribs and hooks; raise if the plate is too tight |
| `hook_l` / `hook_t` / `hook_w` | 8 / 1.6 / 8 mm | Snap hook arm length (longer = softer), thickness (thicker = stiffer), width |
| `barb_d` / `barb_l` | 0.8 / 2 mm | Snap hook barb depth (deeper = holds harder) and length |
| `hook_z1` / `hook_zt` | | Lowest / highest back hook; the others are spaced evenly between (`hook_zpitch`) |
| `hook_yf` / `hook_yr` | | Front / rear bottom hook; the others are spaced evenly between (`hook_pitch`). The number of hooks is set in `gen.py` (`N_BACK`, `N_BOTTOM`) |
| `hook_lift` | 0.3 mm | Bottom hook arms sit this far above the base underside |
| `round_r` | 1 mm | Radius of all rounded edges |
| `top_chamfer` | 0.8 mm | Inside lead-in at the loading openings (the outside top edge is rounded) |

After a change, re-export the print files:

```
cd .build
solidcraft-cli run exp.json --in ..\AAA_Dispenser.sc
```

Or rebuild the whole design from the generator:

```
cd .build
python gen.py
python check.py dispenser.json --save ..\AAA_Dispenser.sc
solidcraft-cli run exp.json --in ..\AAA_Dispenser.sc
```

### Warnings are errors

Every variant builds without a single warning. `check.py` builds a script (on `empty.sc`) or opens a saved design, lists every feature with an error or a warning, and fails if there is one. With `--save` it saves the design only when the build is clean:

```
cd .build
python check.py dispenser.json --save ..\AAA_Dispenser.sc
python check.py ..\AAA_Dispenser.sc
```

The usual warning is "Boolean retry": a cutter face, edge or vertex lies exactly on a face of the part, so the kernel nudges the cutter and tries again. That is slow (a clean build takes about 16 s, the old one with 22 retries about 2 minutes) and can go wrong. In `gen.py` no cutter starts, ends or touches exactly on a face: the lead-in cutters start 0.1 mm lower and 0.1 mm inside the slot, the edge cutters stop 0.05 mm short of their ends and their arcs run 0.01 mm past the faces, and the rear step label stays clear of the step's rounded top edge.

## Printing (Bambu P1S)

- Open `AAA_Dispenser_Body.3mf` and `AAA_Dispenser_Plate.3mf` in Bambu Studio (they can go on one plate), P1S profile, 0.2 mm layers, PLA or PETG, **no supports**. Both are already in print orientation:
  - Body: lying on its left side wall, 136 × 55 × 49 mm.
  - Plate: outer face down, ribs and hooks up, 136 × 57 × 10 mm.
- The only overhangs are the snap-hook barbs (0.8 mm) and the notch tops (1 mm).
- About 68 cm³ together (about 85 g in PLA).

**First print the clip test** (`Clip_Test_Frame.3mf` + `Clip_Test_Side.3mf`, about 10 minutes): press the side onto the frame. It should click in, hold, and come off when you press the hook outwards. Change `fit_c`, `barb_d`, `hook_l` or `hook_t` until it does (see 1. below).

**Then print the test piece** and check with both battery types:

1. The plate clips on and holds. Too tight: raise `fit_c` (0.2 → 0.3). Too loose or the hooks do not hold: raise `barb_d`. Hooks too stiff: raise `hook_l` or lower `hook_t`.
2. Batteries drop freely in both columns. If not, raise `clear_d` (0.8 → 1.0) or `clear_l`.
3. Batteries roll into the trays by themselves. If not, raise `slope` (6° → 8°).
4. A tray battery does not get pushed out, and lifts out easily. Adjust `lip_h` / `lip_h_lower`.

## AAA + AA variant

`AAA_AA_Dispenser.sc` is the same design with AA cells (14.5 × 50.5 mm) in the rear column and tunnel. The front column stays AAA. Both slots end at the plate side, so the AAA column simply has a thicker left wall, and the plate, ribs and hooks work the same way. It is a little bigger: 141 × 56 × 63 mm (H × W × D), about 87 cm³.

- Capacity: 10 AAA in front (9 in the column, 1 in the tray) and 10 AA at the back (3 in the tunnel and tray, 7 in the column).
- The clips are identical to the AAA version, so the AAA clip test also checks these. There is no separate clip test: SolidCraft fails to cut the test piece out of this body ("boolean Intersect: the operation failed").
- Rebuild: `python gen.py aa`, then `solidcraft-cli run dispenser_aa.json --in empty.sc --save ..\AAA_AA_Dispenser.sc` and `solidcraft-cli run exp_aa.json --in ..\AAA_AA_Dispenser.sc`.
