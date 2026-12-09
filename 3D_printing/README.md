# Colon Track 3D-Printing Phantom

This model is a reusable test track for the capsule-camera brightness and PWM system.

> **Important:** this original model has a 30 mm lumen and a 22 mm camera mock-up. It is now retained
> only as a small calibration fixture. The current prototype camera is larger. Use the scaled design in
> [`scaled_prototype_v4/README.md`](scaled_prototype_v4/README.md) and the generator
> [`scaled_colon_track_generator.py`](scaled_colon_track_generator.py) for the prototype track.

## Included files

- `colon_track_with_polyps.blend`: editable Blender project.
- `colon_track_lower.stl`: lower printable shell with three integrated polyps.
- `colon_track_upper.stl`: upper printable shell with two integrated polyps.
- `colon_track_complete_assembly.stl`: assembled reference model. Print the two shell files separately.
- `colon_track_assembled.png`: assembled preview.
- `colon_track_exploded.png`: open preview showing the internal track.
- `colon_track_generator.py`: source script used to generate the geometry.

## Main dimensions

- Inner diameter: 30 mm.
- Camera entry diameter: 34 mm.
- Wall thickness: 3 mm.
- Approximate footprint: 210 x 120 mm.
- Five integrated sessile polyps with different heights and widths.
- Camera mock-up in Blender: 22 mm diameter.

## Suggested print settings

- Print the upper and lower STL files separately.
- Both individual STL files are exported with the flat split surface facing the print bed.
- Material: white or light-pink PLA/PETG for the first prototype.
- Layer height: 0.20 mm.
- Walls: 3 or 4 perimeters.
- Infill: 15--25%.
- Supports: not required for the split shells.
- Join the shells with tape, reusable straps, small clamps, or a custom external holder.

## Test suggestions

1. Paint some regions matte dark red and others light pink to test brightness control.
2. Add a glossy clear coating to selected polyps to create specular reflections.
3. Test several polyp colors and sizes, not only one appearance.
4. Place removable liquid or gel inside a transparent liner to simulate difficult imaging conditions.
5. Record camera resolution, frame rate, exposure, LED duty cycle and temperature for every run.
6. Do not treat this printed phantom as a clinical validation model. It is an engineering test fixture.

## Why this step matters

3D printing is useful for prototype validation because it tests camera fit, lighting geometry, shadows,
reflections and regional PWM behaviour. It is not sufficient for clinical validation because rigid printed
plastic does not reproduce the color, movement, moisture or optical properties of real colon tissue.

