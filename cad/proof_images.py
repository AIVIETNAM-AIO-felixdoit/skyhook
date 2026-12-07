"""Proof images: (1) CadQuery feature history of the model, (2) G-code toolpath preview from PrusaSlicer output."""
import os, re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import ImageFormatter

ROOT = os.path.join(os.path.dirname(__file__), "..")
SUB = os.path.join(ROOT, "export")

# ---- 1. feature history (lines 11-71 of skyhook.py: parameters + make_spine + make_collar)
src = open(os.path.join(ROOT, "cad", "skyhook.py"), encoding="utf8").read().splitlines()
code = "\n".join(src[10:71])
fmt = ImageFormatter(style="monokai", font_size=20, line_numbers=True, line_number_start=11,
                     line_pad=4, image_pad=24, font_name="Consolas")
open(os.path.join(SUB, "cad_feature_history.png"), "wb").write(highlight(code, PythonLexer(), fmt))
print("feature history ok")


# ---- 2. G-code preview
def parse(path):
    meta, segs = {}, []
    x = y = z = e = 0.0
    feat = ""
    for ln in open(path, encoding="utf8", errors="ignore"):
        if ln.startswith(";TYPE:"):
            feat = ln[6:].strip(); continue
        if ln.startswith("; ") and " = " in ln:
            k, v = ln[2:].split(" = ", 1); meta[k.strip()] = v.strip(); continue
        if ln.startswith("G1") or ln.startswith("G0"):
            d = dict((m[0], float(m[1:])) for m in ln.split(";")[0].split()[1:] if m[0] in "XYZE")
            nx, ny, nz = d.get("X", x), d.get("Y", y), d.get("Z", z)
            if "E" in d and d["E"] > 0 and ("X" in d or "Y" in d):
                segs.append((x, y, nx, ny, nz, feat))
            x, y, z = nx, ny, nz
    return meta, segs


COL = {"External perimeter": "#ff8a1f", "Perimeter": "#ffb36b", "Internal infill": "#c0392b",
       "Solid infill": "#8e44ad", "Top solid infill": "#e74c3c", "Bridge infill": "#3498db", "Skirt/Brim": "#2ecc71"}

parts = [("skyhook_spine", "Spine"), ("skyhook_collar_pet_27mm", "PET collar"), ("skyhook_collar_glass_32mm", "Glass collar")]
fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
fig.patch.set_facecolor("#1b1f24")
fig.suptitle("PrusaSlicer 2.9.7 output - G-code toolpath preview (parsed from the exported G-code)", color="white", fontsize=20, y=0.97)
for i, (fn, label) in enumerate(parts):
    meta, segs = parse(os.path.join(ROOT, "export", fn + ".gcode"))
    zs = sorted(set(s[4] for s in segs))
    ax = fig.add_axes([0.02 + i * 0.33, 0.30, 0.31, 0.6], projection="3d")
    ax.set_facecolor("#1b1f24")
    step = max(1, len(zs) // 25)  # show every Nth layer so infill stays readable
    keep = set(zs[::step]) | {zs[-1]}
    for f, c in COL.items():
        S = [s for s in segs if s[5] == f and s[4] in keep]
        if not S: continue
        a = np.array([s[:5] for s in S])
        for (x0, y0, x1, y1, zz) in a[:: max(1, len(a) // 6000)]:
            ax.plot([x0, x1], [y0, y1], [zz, zz], color=c, lw=0.6)
    allx=[s[0] for s in segs]; ally=[s[1] for s in segs]; ax.set_box_aspect((max(allx)-min(allx), max(ally)-min(ally), max(zs))); ax.view_init(elev=35, azim=-60); ax.set_axis_off()
    ax.set_title(label, color="white", fontsize=18)
    txt = (f"Layer height: {meta.get('layer_height')} mm  |  Layers: {len(zs)}\n"
           f"Perimeters: {meta.get('perimeters')}  |  Infill: {meta.get('fill_density')} {meta.get('fill_pattern')}\n"
           f"Top/bottom layers: {meta.get('top_solid_layers')}/{meta.get('bottom_solid_layers')}\n"
           f"Supports: {'ON' if meta.get('support_material') == '1' else 'none'}\n"
           f"Orientation: {'flat, ' + str(round(max(zs),1)) + ' mm tall' if label=='Spine' else 'flange down, ' + str(round(max(zs),1)) + ' mm tall'}\n"
           f"Est. time: {meta.get('estimated printing time (normal mode)')}\n"
           f"Filament: {meta.get('filament used [g]')} g PLA ({meta.get('filament used [cm3]')} cm3)")
    fig.text(0.03 + i * 0.33, 0.04, txt, color="white", fontsize=14, family="monospace", va="bottom")
fig.savefig(os.path.join(SUB, "slicer_proof.png"), facecolor=fig.get_facecolor())
print("slicer proof ok")
