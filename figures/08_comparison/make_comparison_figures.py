"""One comparison figure (Gulf of Cadiz, Angolan shelf, Mondego estuary).
    python make_comparison_figures.py <repo_root> <out_dir>
A  compare_global_structure  (network structure; existing repo figure)
B  compare_guild_removal     (robustness: whole-band removal, half-of-diet rule; existing repo figure)
C  trophic level against effective number of prey and total degree, one column per web (drawn here)
"""
import io
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
src = REPO / "figures/08_comparison"
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
load = lambda n: Image.open(src / f"{n}.png").convert("RGB")

# ---- panel C: trophic level against diet variety and total degree, one column per web (drawn here) ----
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e1e0d9"
WEBS = [("Gulf of Cadiz", "#2a78d6", "o"), ("Angolan shelf", "#eb6834", "s"), ("Mondego estuary", "#1baf7a", "^")]
MEAS = [("effective_prey", "effective number\nof prey"), ("total_degree", "total degree")]
nodes = pd.read_csv(REPO / "output/compare_webs_nodes.csv")
cors = pd.read_csv(REPO / "output/compare_webs_stats_correlations.csv")
plt.rcParams.update({"font.family": "sans-serif", "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5,
                     "ytick.labelsize": 6.5, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False})
fig, axs = plt.subplots(2, 3, figsize=(2086 / 300, 880 / 300), dpi=300, sharex=True)
for j, (web, col, mk) in enumerate(WEBS):
    d = nodes[(nodes.site == web) & (nodes.n_prey > 0)]                 # consumers: groups that eat something
    n_cons = len(d)
    for i, (m, lab) in enumerate(MEAS):
        ax = axs[i, j]
        ax.scatter(d.trophic_level, d[m], s=16, marker=mk, color=col, edgecolor="white", linewidth=0.3, zorder=3)
        k, c0 = np.polyfit(d.trophic_level, d[m], 1)
        xs = np.array([d.trophic_level.min(), d.trophic_level.max()])
        ax.plot(xs, c0 + k * xs, color=INK, lw=1.1, zorder=4)
        r = cors[(cors.site == web) & (cors.measure == m)].iloc[0]
        ax.set_title(f"ρ = {r.rho:+.2f} [{r.rho_lo:+.2f}, {r.rho_hi:+.2f}]", loc="left", fontsize=6.5, color=INK2, pad=2)
        ax.grid(color=GRID, lw=0.4); ax.set_axisbelow(True); ax.tick_params(length=2, pad=1.5)
        ax.set_xlim(1.9, 4.95); ax.set_ylim(bottom=0)
        if j == 0: ax.set_ylabel(lab, labelpad=2)
        if i == 1: ax.set_xlabel("trophic level", labelpad=2)
    axs[0, j].annotate(f"{web} (n = {n_cons})", xy=(0.5, 1.22), xycoords="axes fraction", ha="center", fontsize=7.5, fontweight="bold", color=col)
fig.subplots_adjust(left=0.085, right=0.995, top=0.86, bottom=0.12, wspace=0.28, hspace=0.45)
buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=300); plt.close(fig); buf.seek(0)
Cimg = Image.open(buf).convert("RGB")
A, B = load("compare_global_structure"), load("compare_guild_removal")      # A: structure, B: whole-band removal
pad, lab = 40, 70
row1 = max(A.height, B.height)
W = A.width + B.width + 3 * pad
H = lab + row1 + pad + lab + Cimg.height + pad
im = Image.new("RGB", (W, H), "white")
xA, xB = pad, 2 * pad + A.width
y2 = lab + row1 + pad
im.paste(A, (xA, lab)); im.paste(B, (xB, lab)); im.paste(Cimg, (pad, y2 + lab))
d = ImageDraw.Draw(im)
d.text((xA, 10), "A", fill="#0b0b0b", font=font); d.text((xB, 10), "B", fill="#0b0b0b", font=font)
d.text((pad, y2 + 10), "C", fill="#0b0b0b", font=font)
im.save(OUT / "comparison_results.png", dpi=(300, 300)); im.save(OUT / "comparison_results.pdf", resolution=300)
print(im.size)
