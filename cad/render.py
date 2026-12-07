"""Renders for Skyhook: standing assembly, side view, exploded, cross-section."""
import math, os, sys
import numpy as np
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(__file__))
import skyhook as sk

OUT = os.path.join(os.path.dirname(__file__), "..", "export", "renders")
os.makedirs(OUT, exist_ok=True)

c, s = math.cos(math.radians(-45)), math.sin(math.radians(-45))
R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])  # local -> standing pose
FOOT = R @ np.array([sk.T / 2, 0, sk.T / 2])
HOLE_W = R @ np.array([sk.HOLE_S, 0, sk.T / 2]) - FOOT


def tris(shape, pose=True, offset=(0, 0, 0)):
    v, f = shape.tessellate(0.2, 0.2)
    v = np.array([(p.x, p.y, p.z) for p in v])
    if pose:
        v = (R @ v.T).T - FOOT
    v = v + np.array(offset)
    return v[np.array(f)]


def bottle():
    """Ghost wine bottle, horizontal along +X through the hole (for context)."""
    h = cq.Vector(*HOLE_W)
    a = cq.Vector(*(R @ np.array(sk.AXIS.toTuple())))  # body -> tip
    parts = [
        cq.Solid.makeCylinder(13, 55, h - a * 25, a),          # neck
        cq.Solid.makeCylinder(16.5, 3, h - a * 22, a),          # support ring
        cq.Solid.makeCone(33, 13, 35, h - a * 60, a),          # shoulder
        cq.Solid.makeCylinder(33, 170, h - a * 230, a),        # body (1 L PET)
    ]
    return [tris(p, pose=False) for p in parts]


def shade(t, base):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    k = 0.45 + 0.55 * np.abs(n @ light)
    return np.clip(np.outer(k, base), 0, 1)


def draw(meshes, name, elev=18, azim=-60, title="", lim=None):
    fig = plt.figure(figsize=(10, 8), dpi=150)
    ax = fig.add_subplot(111, projection="3d")
    allv = []
    for t, col, alpha in meshes:
        pc = Poly3DCollection(t, facecolors=shade(t, np.array(col)), edgecolors="none", alpha=alpha)
        ax.add_collection3d(pc)
        allv.append(t.reshape(-1, 3))
    allv = np.vstack(allv)
    lo, hi = allv.min(0), allv.max(0)
    ctr, r = (lo + hi) / 2, (hi - lo).max() / 2
    ax.set_xlim(ctr[0] - r, ctr[0] + r); ax.set_ylim(ctr[1] - r, ctr[1] + r); ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.patch.set_facecolor("#0e1726")
    ax.set_facecolor("#0e1726")
    if title:
        fig.suptitle(title, color="white", fontsize=18, y=0.93)
    fig.savefig(os.path.join(OUT, name), facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


ORANGE, DARK, GLASS, TABLE = (0.98, 0.5, 0.12), (0.22, 0.24, 0.3), (0.35, 0.75, 0.45), (0.5, 0.5, 0.55)

spine = sk.make_spine().val()
collar = sk.make_collar(sk.COLLARS["glass"]).val()
collar_soda = sk.make_collar(sk.COLLARS["pet"]).val()
table = cq.Workplane("XY").box(420, 200, 4, centered=(True, True, False)).translate((0, 0, -4)).val()

S, C = tris(spine), tris(collar)
B = bottle()
TB = tris(table, pose=False)

# 1 hero: floating bottle
draw([(TB, TABLE, 0.35), (S, ORANGE, 1), (C, DARK, 1)] + [(b, GLASS, 0.35) for b in B],
     "01_hero_floating_bottle.png", elev=15, azim=-70, title="SKYHOOK - the bottle that floats")
# 2 holder alone, iso
draw([(S, ORANGE, 1), (C, DARK, 1)], "02_holder_iso.png", elev=25, azim=-130, title="Spine + glass collar (standing pose)")
# 3 side view: shows 45 deg lean and horizontal neck axis
draw([(TB, TABLE, 0.35), (S, ORANGE, 1), (C, DARK, 1)] + [(b, GLASS, 0.3) for b in B],
     "03_side_view.png", elev=0, azim=-90, title="Side view: 45 deg spine, bottle body clears the spine")
# 4 exploded: collars pulled out along the neck axis
ax_w = R @ np.array(sk.AXIS.toTuple())
draw([(S, ORANGE, 1), (tris(collar, offset=-ax_w * 70), DARK, 1),
      (tris(collar_soda, offset=-ax_w * 70 + np.array([0, 90, 0])), (0.15, 0.45, 0.85), 1)],
     "04_exploded.png", elev=22, azim=-115, title="Exploded: snap-fit collars + warren-truss spine")
# 5 cross-section: see section.py (2D engineering section)
