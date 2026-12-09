# V4 Scaled Prototype Colon Track

This is an **engineering test phantom for the large prototype camera**, not a life-size anatomical
colon. The old 30 mm model is kept as a small optical calibration fixture. This V4 model is the one to
use for the current camera-board prototype.

## Provisional hardware assumption

- Camera/PCB cross-section: 42 x 42 mm.
- Assumed rigid assembly length: 60 mm.
- Rotating cross-section diagonal: 59.4 mm.
- Normal lumen: 75 mm.
- Entry funnel: 95 mm, gradually reduced to 75 mm.
- Clearance around the rotating diagonal: about 15.6 mm total, or 7.8 mm per side when centred.

Measure the **complete** unit before printing all modules. Include the lens, LED board, solder joints,
battery, connector, heat sink and cable bend. If its maximum envelope is larger, regenerate the files.

```text
rotating_envelope = sqrt(max_width^2 + max_height^2)
normal_lumen = rotating_envelope + 10 to 15 mm
entry_diameter = normal_lumen + about 20 mm
```

## Main track dimensions

| Property | Value |
|---|---:|
| Centreline length | 701.6 mm |
| Normal internal diameter | 75 mm |
| Entry diameter | 95 mm |
| Shell wall | 4.5 mm |
| Minimum bend radius | 178.4 mm |
| Modules | 6 |
| Printable shell pieces | 12 |
| Largest module-half box | about 146 x 137 x 52 mm |

The folds are 7--10 mm asymmetric wall projections. They are placed away from the module joints so the
joints remain circular and do not create a false brightness feature.

## Important files

- `v4_scaled_colon_track.blend`: editable Blender assembly.
- `module_01_lower.stl` to `module_06_upper.stl`: the 12 printable shell halves.
- `joint_sleeve_upper_print_5.stl` and `joint_sleeve_lower_print_5.stl`: print five of each.
- `clearance_gauge_70mm_*`, `75mm_*`, `80mm_*`: small test rings to check the real camera first.
- `lesion_reference_*.stl`: 5, 9 and 14 mm reference lesions.
- `lesion_engineering_*.stl`: 18 and 24 mm scaled visibility/PWM lesions.
- `v4_scaled_complete_assembly_REFERENCE_ONLY.stl`: view only; do not print as one part.
- `v4_scaled_track_assembled.png` and `v4_scaled_track_exploded.png`: visual previews.
- `../scaled_colon_track_generator.py`: parametric Blender generator.

## Correct print order

1. Print the 70, 75 and 80 mm clearance gauges.
2. Put the complete powered-off camera assembly through them and test rotation plus cable movement.
3. Choose the smallest gauge with safe clearance. Keep at least 5 mm clearance on every side during
   motion; 75 mm is the current recommended starting value.
4. Print one lesion and Module 1 only. Check surface quality, entry fit and camera focus.
5. Print one joint sleeve pair and Module 2. Check the butt joint and light leakage.
6. Print the remaining modules only after those tests pass.

Do not scale the STL files in the slicer to fix camera clearance. Scaling also changes the wall,
lesions and joint clearance. Change the parameter values in the generator and rebuild instead.

## Suggested print settings

- Material: opaque PETG. PLA is acceptable only for early clearance coupons.
- Nozzle: 0.4 mm.
- Layer height: 0.16--0.20 mm.
- Perimeters: 4--5.
- Top/bottom layers: at least 5.
- Infill: 15--25%.
- Print each half with its open side upward and seam edges on the build plate.
- Supports: normally not required; inspect the slicer preview before printing.
- Add a brim if the curved part has weak bed contact.

## Assembly

1. Dry-fit each upper and lower half and remove burrs without sanding the imaging wall unevenly.
2. Place a thin opaque gasket or 1--1.5 mm silicone cord along the long split seam.
3. Butt adjacent modules together. Put the two sleeve halves around each joint.
4. Hold sleeves using reusable straps or cable ties. They are alignment covers, not structural snap
   locks.
5. Cover each joint with matte black tape and place the complete track inside a black fabric sleeve.
6. Attach lesion inserts with a very small amount of removable silicone adhesive while the shells are
   open. Record each lesion position and angle.

## Making the imaging surface more realistic

Bare PETG is useful for fit and basic PWM tests, but its optical response is not tissue-like. For the
better test surface:

- add a removable 1--2 mm pigmented platinum-silicone liner;
- use pale pink/beige with small red/yellow variation instead of uniform red;
- keep most surfaces matte;
- make only selected patches glossy for reflection tests;
- use a measured glycerol/water or compatible lubricant film only after sealing the electronics.

## Parameters to change after measurement

Edit the first parameter block in `scaled_colon_track_generator.py`:

```python
CAMERA_WIDTH = 42.0
CAMERA_HEIGHT = 42.0
CAMERA_RIGID_LENGTH = 60.0
INNER_DIAMETER = 75.0
ENTRY_DIAMETER = 95.0
```

Run the script with Blender 4.5 or later:

```powershell
& "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe" --background --python "3D_printing\scaled_colon_track_generator.py"
```

The final phantom must be described as a scaled engineering fixture. It is useful for camera fit,
lighting, PWM control, reflections, image transmission and temperature testing, but it is not a
clinically validated anatomical colon model.
