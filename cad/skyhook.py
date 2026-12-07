"""Skyhook - floating bottle balancer (Zero-G Hacks, theme: DEFYING GRAVITY).

Parametric CadQuery model. Every feature below is one step of the feature history.
Local frame: spine lies flat on the print bed (XY), thickness along Z.
When standing, the foot face is on the table, the spine leans 45 deg and the
neck hole axis is horizontal.
"""
import math
import cadquery as cq

# ---------------- parameters (mm) ----------------
L = 215.0          # spine length (fits 250 mm beds)
W = 70.0           # spine width
T = 14.0           # spine thickness (= print height)
HOLE_S = 175.0     # hole centre distance from foot along spine
SOCKET_D = 44.0    # socket bore in spine
CLEAR = 0.2        # radial clearance collar <-> socket (FDM slip fit)
FLANGE_D = 54.0    # collar flange diameter
FLANGE_T = 3.0     # collar flange thickness
EDGE_R = 3.0       # outer edge fillet
BOSS_D = 62.0      # reinforcement boss around the socket
BOSS_T = 3.0       # boss height above the spine face
RAIL = 9.0         # truss chord (side rail) width
WEB = 5.0          # truss web thickness
TRUSS_X = (22.0, 138.0)  # truss region along the spine
BAYS = 5           # warren truss bays
FINGER_T = 1.6     # snap finger wall thickness
BARB = 0.8         # snap barb radial height
BARB_H = 1.2       # barb height below the spine bottom face
LABEL = "SKYHOOK"
COLLARS = {"glass": 32.0, "pet": 27.0}  # neck bore: 330 ml glass bottles / 0.5-1 L PET bottles
TILT = 25.0        # bottle neck tilted down 25 deg so the body clears the spine

import math as _m
_a = _m.radians(45 + TILT)
AXIS = cq.Vector(_m.cos(_a), 0, -_m.sin(_a))  # neck axis (body -> tip), 25 deg below horizontal when standing
CENTER = cq.Vector(HOLE_S, 0, T / 2)


def slanted_cylinder(d, length=200.0):
    """Cylinder of diameter d along AXIS through CENTER."""
    start = CENTER - AXIS * (length / 2)
    return cq.Solid.makeCylinder(d / 2, length, start, AXIS)


def slab(z0, z1, size=400.0):
    return cq.Workplane("XY").box(size, size, z1 - z0, centered=(True, True, False)).translate((0, 0, z0)).val()


def axis_box(w, h, t0, t1, rot):
    """Thin box centred on the neck axis (for snap slits): w across, 2h radial, t0..t1 along AXIS."""
    b = cq.Workplane("XY").box(w, 2 * h, t1 - t0, centered=(True, True, False)).translate((0, 0, t0))
    b = b.rotate((0, 0, 0), (0, 0, 1), rot)
    tilt = _m.degrees(_m.atan2(AXIS.x, AXIS.z))
    return b.rotate((0, 0, 0), (0, 1, 0), tilt).translate(CENTER.toTuple())


def truss_cutouts():
    """Warren-truss triangles between the two rails, shrunk by half a web and corner-rounded."""
    x0, x1 = TRUSS_X
    p = (x1 - x0) / BAYS
    yb, yt = -(W / 2 - RAIL), (W / 2 - RAIL)
    tris = []
    for i in range(BAYS):
        a = x0 + i * p
        tris.append([(a, yt), (a + p, yt), (a + p / 2, yb)])            # down triangle
        if i < BAYS - 1:
            tris.append([(a + p / 2, yb), (a + 1.5 * p, yb), (a + p, yt)])  # up triangle
    cut = None
    for t in tris:
        w = cq.Workplane("XY").polyline(t).close().offset2D(-WEB / 2 - 1.5, "intersection").offset2D(1.5, "arc").extrude(T + 1)
        cut = w if cut is None else cut.union(w)
    return cut


def make_spine():
    # F1: base plate
    spine = cq.Workplane("XY").box(L, W, T, centered=(False, True, False))
    # F2: rounded vertical edges
    spine = spine.edges("|Z").fillet(EDGE_R * 2)
    # F3: 45 deg foot cut -> flat contact face on the table (x + z < T removed)
    cutter = (
        cq.Workplane("XZ")
        .polyline([(-10, -10), (T + 10, -10), (-10, T + 10)])
        .close()
        .extrude(W, both=True)
    )
    spine = spine.cut(cutter)
    # F4: reinforcement boss around the socket (spreads the bottle load)
    spine = spine.union(cq.Workplane().add(slanted_cylinder(BOSS_D).intersect(slab(T, T + BOSS_T))))
    # F5: angled socket bore for the collar (neck 25 deg below horizontal)
    spine = spine.cut(cq.Workplane().add(slanted_cylinder(SOCKET_D)))
    # F6: warren-truss lightening cutouts (rails carry the load, webs brace them)
    spine = spine.cut(truss_cutouts())
    # F7: engraved label on the side rail (0.6 mm deep)
    label = cq.Workplane(cq.Plane(origin=(80, W / 2, T / 2), xDir=(1, 0, 0), normal=(0, 1, 0))).text(LABEL, 9, -0.6, kind="bold")
    spine = spine.cut(label)
    return spine


def make_collar(neck_d):
    od = SOCKET_D - 2 * CLEAR
    top = T + BOSS_T
    # F1: sleeve = slanted cylinder trimmed to the plate + boss thickness (and finger length below)
    sleeve = slanted_cylinder(od).intersect(slab(-BARB_H, top))
    # F2: flange sitting on the boss (stops push-through)
    flange = slanted_cylinder(FLANGE_D).intersect(slab(top, top + FLANGE_T))
    # F3: snap barb ring that clicks under the spine's bottom face
    barb = slanted_cylinder(od + 2 * BARB).intersect(slab(-BARB_H, 0))
    body = sleeve.fuse(flange).fuse(barb)
    # F4: neck bore
    body = body.cut(slanted_cylinder(neck_d))
    col = cq.Workplane().add(body)
    # F5: inner relief -> thin cantilever fingers that can flex inward
    relief = slanted_cylinder(od - 2 * FINGER_T).intersect(slab(-BARB_H - 5, T * 0.55))
    col = col.cut(cq.Workplane().add(relief))
    # F6: four slits split the ring into snap fingers
    for rot in (0, 90):
        col = col.cut(axis_box(1.6, 40, -1.0, 20, rot))
    return col


if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(__file__), "..", "export")
    os.makedirs(out, exist_ok=True)
    spine = make_spine()
    cq.exporters.export(spine, os.path.join(out, "skyhook_spine.step"))
    cq.exporters.export(spine, os.path.join(out, "skyhook_spine.stl"), tolerance=0.02, angularTolerance=0.1)
    asm = cq.Assembly().add(spine, name="spine", color=cq.Color(0.95, 0.45, 0.1))
    for name, d in COLLARS.items():
        c = make_collar(d)
        # print orientation: flange face down on the bed
        printable = c.rotate((0, 0, 0), (1, 0, 0), 180)
        printable = printable.translate((0, 0, -printable.val().BoundingBox().zmin))
        cq.exporters.export(c, os.path.join(out, f"skyhook_collar_{name}_{int(d)}mm.step"))
        cq.exporters.export(printable, os.path.join(out, f"skyhook_collar_{name}_{int(d)}mm.stl"), tolerance=0.02, angularTolerance=0.1)
        if name == "glass":
            asm.add(c, name="collar_glass", color=cq.Color(0.2, 0.2, 0.25))
    asm.save(os.path.join(out, "skyhook_assembly.step"))
    print("ok", spine.val().Volume(), [make_collar(d).val().Volume() for d in COLLARS.values()])
