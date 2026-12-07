"""2D engineering cross-section through the neck axis (plane y = 0), standing pose, with callouts."""
import os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import cadquery as cq

sys.path.insert(0, os.path.dirname(__file__))
import skyhook as sk

OUT = os.path.join(os.path.dirname(__file__), "..", "export", "renders", "05_cross_section.png")
plane = cq.Face.makePlane(600, 600, basePnt=(100, 2.0, 0), dir=(0, 1, 0))
c, s = math.cos(math.radians(-45)), math.sin(math.radians(-45))


def section(solid):
    polys = []
    for f in solid.intersect(plane).Faces():
        for w in [f.outerWire()] + f.innerWires():
            pts = [w.positionAt(t) for t in np.linspace(0, 1, 400)]
            xy = np.array([(c * p.x + s * p.z, -s * p.x + c * p.z) for p in pts])  # rotate into standing pose
            polys.append((xy, w.isSame(f.outerWire())))
    return polys


spine = sk.make_spine().val()
collar = sk.make_collar(sk.COLLARS["glass"]).val()

fig, ax = plt.subplots(figsize=(14, 10), dpi=130)
BG = "#0e1726"; fig.patch.set_facecolor(BG); ax.set_facecolor(BG)
for solid, col in ((spine, "#f7801f"), (collar, "#3a8dff")):
    for xy, outer in section(solid):
        ax.add_patch(Polygon(xy, closed=True, fc=col if outer else BG, ec="white", lw=0.8, hatch=None if not outer else "//", alpha=1))

# neck axis
h = np.array([c * sk.CENTER.x + s * sk.CENTER.z, -s * sk.CENTER.x + c * sk.CENTER.z])
a = np.array([c * sk.AXIS.x + s * sk.AXIS.z, -s * sk.AXIS.x + c * sk.AXIS.z])
ax.plot(*np.array([h - a * 45, h + a * 45]).T, "--", color="#9fb3c8", lw=1)
ax.text(*(h - a * 47), "neck axis (25° down)", color="#9fb3c8", fontsize=12, ha="right")

ax.set_xlim(h[0] - 42, h[0] + 42); ax.set_ylim(h[1] - 30, h[1] + 30); ax.set_aspect("equal"); ax.axis("off")
legend = "\n".join([
    "ORANGE  spine (boss on top, socket through)",
    "BLUE    snap-fit collar",
    "",
    "- flange stops on the 3 mm boss",
    "- 1.6 mm cantilever fingers (x4)",
    "- 0.8 mm barb clicks under the spine",
    "- 0.2 mm radial clearance in the socket",
    "- inner relief lets fingers flex inward"])
fig.text(0.70, 0.5, legend, color="white", fontsize=14, family="monospace", va="center",
         bbox=dict(fc="#14233d", ec="#3a8dff", boxstyle="round,pad=0.8"))
fig.subplots_adjust(right=0.68)
ax.set_title("Cross-section through the neck axis (glass collar, standing pose)", color="white", fontsize=18)
fig.savefig(OUT, facecolor=BG, bbox_inches="tight")
print("saved", OUT)
