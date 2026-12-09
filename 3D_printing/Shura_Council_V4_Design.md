# Shura Council V4 Scaled Colon Phantom Design

## Council decision

Use the partner's 1.299 m modular V3 phantom as the mechanical starting point. Upgrade it into a
hybrid optical phantom instead of replacing it with another rigid printed tube.

This is a **scaled engineering colon**, not a life-size anatomical colon. The prototype camera and
electronics are larger than a real capsule, so the lumen, bends, folds and test lesions must be enlarged
enough for the complete rigid prototype to pass safely.

The final engineering system should contain:

1. An opaque, modular PETG structural shell.
2. A removable 1--2 mm pigmented silicone imaging liner.
3. Replaceable lesions with known dimensions.
4. Asymmetric folds that hide some lesions.
5. A light-tight external cover and sealed joints.
6. A camera-entry funnel and an exit catch cup.
7. Controlled capsule positioning for repeatable experiments.

The existing two-shell 247 mm model remains useful as a calibration fixture.

## Required measurement before final printing

Measure the real prototype, including protruding LEDs, lens, solder joints and any cable:

| Measurement | Symbol |
|---|---:|
| Maximum capsule/prototype diameter | D |
| Total length | L |
| Lens-to-LED plane position | P |
| Required rear space for tether or cable | T |
| Camera horizontal and vertical field of view | FOV |
| Minimum focusing distance | Fmin |

Do not finalize the bore or capsule holder using an assumed capsule size.

For a rectangular prototype that can rotate, use its cross-sectional diagonal rather than only its width:

```text
rotating_envelope = sqrt(width^2 + height^2)
normal_lumen = rotating_envelope + 10 to 15 mm
entry_diameter = normal_lumen + 15 to 20 mm
```

For example, a 42 x 42 mm camera board has a 59.4 mm diagonal. It therefore needs approximately a
70--75 mm normal lumen for free rotation, not a 42 mm lumen. If the complete camera, battery, LED board
or connector is larger, use the largest measured envelope instead.

## Recommended geometry

- Complete track centreline: approximately 1.0--1.3 m, or longer if the enlarged bends require it.
- Six to eight clamshell modules, approximately 150--200 mm long.
- Rigid shell wall: 4--5 mm for the enlarged model.
- Nominal lumen for an approximately 42 x 42 mm board: 70--75 mm.
- Wide test region: approximately 85--95 mm.
- Short challenge region: approximately 62--65 mm, but only after confirming the rotating envelope fits.
- Camera-entry funnel: approximately 85--95 mm tapering gradually to the normal lumen.
- Normal bend radius: at least 140--160 mm for a roughly 60--75 mm rigid prototype assembly.
- Use a centreline bend radius no smaller than the larger of twice the lumen diameter or twice the
  complete rigid prototype length.
- Do not add a tight-bend module until the actual hardware passes a printed bend-clearance gauge.
- Internal transition radius: at least 1 mm; no sharp edges or exposed support scars.
- Fold projection: approximately 10--20 mm in the scaled model, irregularly spaced and not fully
  circumferential.

If the prototype is held in a fixed orientation by a rear carrier, the lumen may be smaller than the
free-rotation values. Free-rotation tests must always use the diagonal envelope.

## Module plan

| Module | Purpose | Main features |
|---|---|---|
| Entry | Safe insertion | 85--95 mm funnel, rounded edge, tether slot and distance marks |
| Calibration | Controller calibration | Straight bore, dark/middle/bright removable patches and resolution target |
| Fold | Occlusion testing | Irregular crescent folds and one hidden lesion |
| Lesion A | Basic polyp visibility | Replaceable small, medium and large sessile lesions |
| Optical challenge | Illumination robustness | Matte dark, pale reflective and glossy wettable patches |
| Bend/constriction | Distance and shadow change | Normal bend, short narrow region and variable wall distance |
| Lesion B | Difficult morphology | Broad flat lesion and flexible pedunculated lesion |
| Exit | Retrieval | Rounded opening and removable soft catch cup or mesh |

## Replaceable lesion set

Use exterior-loaded keyed tiles or silicone press-fit inserts. The internal base must remain flush. Since
the phantom is enlarged for the prototype hardware, provide both anatomical-reference lesions and larger
engineering-test lesions.

| Lesion | Recommended dimensions |
|---|---|
| Small sessile | 4--6 mm diameter, 2--3 mm height |
| Medium sessile | 7--10 mm diameter, 3--6 mm height |
| Large sessile | 11--15 mm diameter, 5--8 mm height |
| Broad low-profile | 8--15 mm diameter, less than 3 mm height |
| Pedunculated | 6--12 mm head with a flexible 2--4 mm stalk |
| Flat color-only patch | No geometric height; changes only color/reflectance |
| Glossy lesion | Similar color to wall with higher specular reflection |

Add a scaled engineering set with approximately 1.5--2 times these diameters for PWM and visibility
testing at the larger camera-to-wall distance. Keep the anatomical-size set clearly labelled so results are
not confused.

Place at least two lesions on the hidden side of folds. Record every lesion's module, axial station,
angle, size, color and reflectance in a lesion map.

## Optical construction

Bare FDM plastic is acceptable for fit testing but is not a realistic final imaging surface.

1. Print the structural shell in opaque PETG.
2. Brush or cast a removable 1--2 mm platinum-silicone liner.
3. Use pale pink, beige and yellow-red silicone pigments instead of one uniform red.
4. Paint thin vascular patterns under the final translucent layer.
5. Keep the baseline wall mostly matte.
6. Add controlled glossy regions for reflection tests.
7. For wet tests, apply a measured quantity of silicone-compatible lubricant or glycerol/water film.
8. Do not use free liquid until the capsule electronics are sealed.

The wet-layer volume or mass must be recorded so repeated runs are comparable.

## Joint and seam design

- Male/female radial clearance: 0.20--0.35 mm per side for calibrated PETG printing.
- Axial clearance: 0.3--0.5 mm.
- Connector engagement: approximately 10--14 mm.
- Tongue/groove side clearance: 0.15--0.25 mm per side.
- Put all gaskets, clips and straps outside the lumen.
- Use a labyrinth seam plus 1--1.5 mm silicone cord or thin foam gasket.
- Add external clips approximately every 40--60 mm.
- Cover the full assembly with matte-black fabric or an opaque removable sleeve.

Joint steps, burrs and light leaks must be inspected before the capsule is inserted. A joint-only
control run should measure whether the joints create artificial brightness changes.

## Capsule positioning

Two operating modes are required.

### Repeatable controller mode

- Support or pull the capsule from behind the camera and LED plane.
- Use thin transparent monofilament or a clear rear carrier.
- Keep supports 15--20 mm behind the optical plane.
- Mark axial stations and 0, 90, 180 and 270 degree roll positions.
- Target repeatability: approximately +/-1 mm position and +/-2 degrees orientation.

### Free-movement mode

- Use gravity or gentle rear pulling only after controlled-position tests pass.
- Keep a retrieval line attached during early tests.
- Place a soft catch cup or mesh at the exit.
- Do not use a magnetic carriage until magnetic compatibility with the electronics is verified.

## Print settings

- Material: opaque PETG for the structure; PLA only for early fit coupons.
- Nozzle: 0.4 mm.
- Layer height: 0.16--0.20 mm.
- Walls: 4--5 perimeters.
- Top/bottom layers: at least 5.
- Infill: 15--25%.
- Scale: 100%; tune printer XY compensation using coupons instead of scaling modules.
- Keep support material away from the lumen and all mating surfaces.

## Minimum version before the complete track

Build and validate a three-module system first:

1. Entry/calibration module.
2. Fold and replaceable-lesion module.
3. Bend/constriction and optical-challenge module.

Target length: 600--800 mm with a nominal 70--75 mm lumen for a 42 x 42 mm class camera board. Include
an opaque outer cover, five lesion
inserts and an exit catch cup. Only build the complete 1.0--1.3 m phantom after this version passes.

## Required logging

For every frame, store:

- timestamp and frame number;
- module, axial position and capsule orientation;
- resolution, FPS, exposure, gain and white-balance state;
- duty cycle of every LED;
- supply voltage, total current and LED current;
- processor and external temperature;
- regional mean/median brightness;
- dark, bright and saturated pixel percentages;
- transmission rate and dropped frames.

Disable automatic exposure and gain during the first PWM-controller tests. Otherwise the camera and
LED control loops may fight each other.

## Image transmission and color recovery

Use grayscale brightness inside the processor for the PWM control loop, but do not permanently discard
all color information. A grayscale pixel stores only luminance. After RGB is converted to one grayscale
value, the original red, green and blue values cannot be recovered. AI colorization can only guess the
colors and is not reliable for medical interpretation.

Uncompressed 8-bit grayscale uses one byte per pixel, compared with three bytes per pixel for RGB888.
This can reduce the raw image payload by about 67%, but it does not reduce the total system power by the
same amount because the camera, LEDs and processor still consume power. The real saving depends on how
much energy the radio link uses. Color JPEG already compresses chroma strongly, so its saving relative to
grayscale JPEG is smaller and must be measured with the real images.

Recommended hybrid operation:

1. Capture color at the camera.
2. Calculate only the luminance value locally for regional brightness and PWM control.
3. Transmit compressed color key frames for tissue/polyp review.
4. Between key frames, transmit low-resolution grayscale frames or only brightness statistics when power
   and bandwidth are limited.
5. If approximate color must be reconstructed, transmit Y plus reduced-resolution Cb and Cr data (for
   example YCbCr 4:2:0 or color JPEG). Transmitting Y alone cannot restore the original color.

## Initial engineering acceptance targets

- Steady-state brightness error: within +/-10 grayscale levels or +/-8%.
- Dark pixels after settling: below 5%.
- Saturated pixels on matte surfaces: below 1--2%.
- Settling: no more than 3 frames or 0.5 s.
- Overshoot: below 10% of the brightness range.
- PWM oscillation after settling: below +/-3 duty-cycle percentage points.
- Five-run repeatability: coefficient of variation below 5%.
- Adaptive illumination energy reduction target: at least 20% versus fixed duty while keeping image
  limits satisfied.
- Continuous thermal and transmission test: 30 minutes.

These are starting engineering targets and must be calibrated for the actual camera and LEDs.

## Print order

1. Joint and seam fit coupons.
2. Actual-size capsule clearance gauge.
3. One lesion tile set.
4. One complete straight module.
5. One curved/fold module.
6. Three-module minimum phantom.
7. Silicone liner trial.
8. Complete modular phantom only after the previous stages pass.

## Scope statement

This phantom is for engineering validation of camera fit, illumination, PWM control, image transfer,
temperature and repeatability. It is not a clinically validated colon model. Printed or cast materials do
not reproduce living-tissue motion, perfusion, optical scattering, patient variability or peristalsis.

## Evidence used by the council

- High-fidelity silicone colon phantoms use printed molds, pigmented silicone, layered vascular painting
  and controlled camera trajectories: https://pmc.ncbi.nlm.nih.gov/articles/PMC13538448/
- A model-based colonoscopy study used 4--7.5 mm polyps and intentionally hid lesions behind folds:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC11518633/
- A physical 50 cm semi-open printed phantom used known 4--14.89 mm polyps:
  https://papers.neurips.cc/paper_files/paper/2025/file/7447a884f2e1f1284530bcbd03379624-Paper-Datasets_and_Benchmarks_Track.pdf
- A customizable optical colon phantom used removable lesions, silicone coloring and white-light imaging:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7901311/

