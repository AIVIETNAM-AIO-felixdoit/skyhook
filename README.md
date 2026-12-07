<p align="center">
  <img src="docs/banner.jpg" alt="Skyhook: a clay-style illustration of an orange truss holding a bottle in mid-air" width="100%">
</p>

# Skyhook

**A two-part, snap-fit, 3D-printed holder that keeps a bottle floating sideways in mid-air, with no screws, no glue and no supports.**

![Zero-G Hacks 2026](https://img.shields.io/badge/Zero--G%20Hacks-2026-f5731a)
![Theme](https://img.shields.io/badge/theme-Defying%20Gravity-2e73f2)
![CadQuery](https://img.shields.io/badge/CAD-CadQuery%202.8-1f2430)
![PrusaSlicer](https://img.shields.io/badge/slicer-PrusaSlicer%202.9.7-fa6831)
![Files](https://img.shields.io/badge/files-STEP%20%C2%B7%20STL%20%C2%B7%203MF-3f9d6b)

- 🎬 **[46-second walkthrough](docs/skyhook_walkthrough.mp4)**: how it balances, the snap-fit and the print orientation
- 📦 **[Print files](export/)**: STEP, STL and PrusaSlicer 3MF for every part
- 🧩 **[Parametric CAD source](cad/skyhook.py)**: every dimension is a parameter
- 🏆 Built during **[Zero-G Hacks](https://zero-g-hacks.devpost.com/)** (Devpost, December 2026), modeled and sliced from scratch inside the 72-hour window

## The problem

The theme was *Defying Gravity*: design a printable object that holds, balances or suspends something off the ground, using printed geometry alone. No screws, tape or glue.

A balancing bottle holder sounds simple, but the first version I modeled did not work. When I held the bottle horizontal, the side view showed the bottle's shoulder crashing into the spine, and its center of mass landed past the foot. So the whole design is driven by one question: where does the center of mass sit over a 20 mm contact strip?

## What it does

| Part | What it is | Why |
|---|---|---|
| Spine | 215 × 70 × 14 mm plate, leans 45° on a flat foot cut | The foot cut sits flush on the table when the spine leans |
| Socket | Angled bore near the top | Holds the bottle neck-down at 25°, so the body clears the spine |
| Truss | 9 rounded triangular cutouts, 9 mm rails, 5 mm webs | Less filament where stress is low, rails carry the load |
| Boss | 3 mm raised ring around the socket | Spreads the bottle's load and gives the collar a flat seat |
| Collar | Swappable, snaps into the socket | One spine fits different bottles |
| Label | "SKYHOOK" engraved 0.6 mm deep on the side rail | Prints crisp on a vertical wall |

Two collars ship with it:

| Collar | Neck bore | Bottles |
|---|---|---|
| Glass | 32 mm | 330 ml glass soda / beer bottles |
| PET | 27 mm | 0.5–1 L PET soda / water bottles |

You balance it the way you balance a classic wooden wine holder: slide the bottle deeper or shallower through the collar until it settles.

| | |
|---|---|
| ![Hero render](export/renders/01_hero_floating_bottle.png) | ![Side view](export/renders/03_side_view.png) |
| Hero render, 1 L bottle in mid-air | Side view: 45° spine, neck 25° down, body clears the spine |
| ![Holder](export/renders/02_holder_iso.png) | ![Exploded](export/renders/04_exploded.png) |
| Truss spine + boss + collar, standing pose | Exploded: spine and the two snap-fit collars |

## How it works

```mermaid
flowchart LR
    P[Parameters<br/>L, W, T, socket, clearance, tilt] --> S[make_spine<br/>F1 plate → F7 label]
    P --> C[make_collar<br/>F1 sleeve → F6 snap slits]
    S --> E[STEP / STL export]
    C --> E
    E --> PS[PrusaSlicer CLI<br/>3MF + G-code]
    E --> R[Renders + cross-section]
    PS --> G[Toolpath preview<br/>from G-code]
```

The whole model is one Python file, [cad/skyhook.py](cad/skyhook.py), built with CadQuery. The collar is modeled in the spine's own coordinate frame: its sleeve is an angled cylinder trimmed by the spine's top and bottom planes, so it matches the socket exactly.

**Spine feature history:** F1 base plate → F2 edge fillets → F3 45° foot cut → F4 reinforcement boss → F5 angled socket → F6 warren-truss cutouts → F7 engraved label.

**Collar feature history:** F1 trimmed sleeve → F2 flange → F3 snap barb → F4 neck bore → F5 inner relief → F6 four snap slits.

![CAD feature history](export/cad_feature_history.png)

## Judging criteria

### Theme alignment and functionality

The object holds a bottle off the ground using printed geometry only. The neck axis sits 25° below horizontal. That tilt was the fix for the bottle's shoulder hitting the spine. The spine is 215 mm long so the center of mass of a 1 L PET bottle lands over the foot. The design is hardware-free: two printed parts, no screws, no glue, no magnets, no hidden weights.

### CAD modeling and engineering quality

![Cross-section](export/renders/05_cross_section.png)

- **0.2 mm radial clearance** between the collar sleeve and the socket: an FDM slip fit.
- **Snap-fit:** four 1.6 mm cantilever fingers with a 0.8 mm barb. They flex inward through the socket and click under the spine's bottom face. The flange stops the collar on the other side, so it is locked both ways and can still be squeezed out to swap bottles.
- **Inner relief** behind the fingers gives them room to flex. The finger length keeps bending strain around 2% (my hand estimate, not FEA).
- **Fillets** on the outer edges and **rounded corners** on every truss cutout, so there are no sharp stress raisers.

### Slicer readiness and printability

| Setting | Spine | Collars |
|---|---|---|
| Orientation | Flat, 14 mm tall | Flange down |
| Layer height | 0.2 mm | 0.2 mm |
| Perimeters | 4 | 4 |
| Top / bottom layers | 5 / 4 | 5 / 4 |
| Infill | 30% gyroid | 30% gyroid |
| Supports | None | None |
| Est. time (PrusaSlicer default speeds) | 8 h 36 m | 1 h 12 m (glass) / 1 h 20 m (PET) |
| Filament (PLA) | 100.5 g | 13.8 g / 15.0 g |
| Bed needed | 250 × 210 mm | Any |

- **Orientation follows the load.** The spine prints flat, so layer lines run along its full 215 mm length, the same direction as the compressive and bending load from the bottle.
- **No supports anywhere.** In print orientation the angled socket is only 20° off vertical. The truss cutouts are vertical through-cuts. The engraved label sits on a vertical wall.
- **Collar prints flange-down.** The biggest flat face goes on the bed, and the bore rises at 20° from vertical.

![Slicer proof](export/slicer_proof.png)

The slicer image is drawn from the G-code that PrusaSlicer exported ([cad/proof_images.py](cad/proof_images.py)). It is not a screenshot of the PrusaSlicer window. Open the `.3mf` files in [export/](export/) to see the same settings in PrusaSlicer.

### Creativity and presentation

Most balance holders are a solid wooden board. This one is a truss you can see through, with collars that click in so one spine fits more than one bottle. The walkthrough video explains the balance with a to-scale side diagram: spine, 45° angle, bottle, center of mass, plumb line to the foot.

## Run it yourself

Requirements: Python 3.10+, [CadQuery](https://cadquery.readthedocs.io/) 2.8, matplotlib, and PrusaSlicer 2.9 for slicing.

```bash
pip install cadquery matplotlib pygments

# rebuild every STEP / STL from the parameters
python cad/skyhook.py

# renders (hero, side, iso, exploded) and the 2D cross-section
python cad/render.py
python cad/section.py

# slice with the PrusaSlicer CLI (path set for Windows; edit PS= in the script for your OS)
sh cad/slice.sh
```

To change the design, edit the parameter block at the top of [cad/skyhook.py](cad/skyhook.py): `L`, `W`, `T`, `SOCKET_D`, `CLEAR`, `TILT`, `COLLARS`, `FINGER_T`, `BARB` and so on.

## What I fixed along the way

| Problem | What I saw | Fix |
|---|---|---|
| Bottle hit the spine | The side view showed the shoulder going through the plate | Tilted the neck 25° down |
| Center of mass past the foot | Hand calculation with a 190 mm spine | Lengthened the spine to 215 mm, moved the socket to 175 mm |
| Wine bottles don't balance | The center of mass is too far out for a 215 mm spine | Dropped wine bottles from scope, collars for PET and 330 ml glass instead |
| Sliding dovetail idea would slip | The load pushes along the spine | Replaced it with a fixed socket and snap-fit collars |
| Cross-section hid the fingers | The section plane ran through a slit | Moved the section plane 2 mm off the axis |

## Scope and limitations

| Item | Status |
|---|---|
| CAD geometry, exports, slicing | Done; slicing ran in PrusaSlicer 2.9.7 |
| Balance point | Estimated by hand from bottle dimensions, not measured |
| Snap-fit strain | Hand estimate, no FEA (not required by the rules) |
| Physical test print | Not printed yet; no printer available |
| Wine bottles (750 ml) | Not supported; needs a longer spine |

## Built with

CadQuery 2.8 · Python · PrusaSlicer 2.9.7 · matplotlib · ffmpeg · HyperFrames (video)
