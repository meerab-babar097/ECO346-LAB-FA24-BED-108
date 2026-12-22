"""ECO346 Lab, Q14 (D3): district shares of foreign remittances without hhweight, Fisher-Jenks 5 classes."""
import io, os, urllib.request
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify as mc
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

os.makedirs("figures", exist_ok=True)
os.makedirs("output", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
with urllib.request.urlopen(BASE + "geo/pak_districts_pslm2019.gpkg") as r:
    gdf = gpd.read_file(io.BytesIO(r.read()))

# focus district: N = 108, k = ((N - 1) mod 126) + 1
N = 108
k = ((N - 1) % 126) + 1
focus = codes.iloc[k - 1]
print(f"N = {N}, k = {k}, focus district = {focus.pslm_name} (dist_code {focus.dist_code})")

# households with a missing value are left out; receiving = hh_inc_remit_for > 0
hh = hh.dropna(subset=["hh_inc_remit_for"]).copy()
hh["recv"] = (hh["hh_inc_remit_for"] > 0).astype(int)
hh["w_recv"] = hh["hhweight"] * hh["recv"]
g = hh.groupby("dist_code")
dist = pd.DataFrame({
    "n_hh": g.size(),
    "share_w": 100 * g["w_recv"].sum() / g["hhweight"].sum(),   # weighted (Assignment 4)
    "share_u": 100 * g["recv"].mean(),                          # unweighted (D3)
}).reset_index()
dist = codes[["dist_code", "pslm_name"]].merge(dist, on="dist_code", how="left")

fj_w = mc.FisherJenks(dist["share_w"].to_numpy(), k=5)
fj_u = mc.FisherJenks(dist["share_u"].to_numpy(), k=5)
dist["cls_w"] = fj_w.yb
dist["cls_u"] = fj_u.yb
dist.to_csv("output/district_shares_weighted_vs_unweighted.csv", index=False)

row = dist[dist["dist_code"] == focus.dist_code].iloc[0]
print("\nFisher-Jenks upper limits, weighted   (%):", np.round(fj_w.bins, 3).tolist(), "counts:", fj_w.counts.tolist())
print("Fisher-Jenks upper limits, unweighted (%):", np.round(fj_u.bins, 3).tolist(), "counts:", fj_u.counts.tolist())
print("Districts with unweighted share exactly 0:", int((dist["share_u"] == 0).sum()),
      "| weighted:", int((dist["share_w"] == 0).sum()))
print("Districts with fewer than 50 households:", int((dist["n_hh"] < 50).sum()))
print(f"\n{focus.pslm_name}: weighted share {row.share_w:.3f}%, unweighted share {row.share_u:.3f}%, "
      f"households {int(row.n_hh)}")
print(f"{focus.pslm_name}: weighted class {int(row.cls_w) + 1}, unweighted Fisher-Jenks class {int(row.cls_u) + 1} (1 = lowest)")

# ---- maps: same palette, Albers equal-area conic ----
PROJ = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m +no_defs"
m = gdf.merge(dist, on="dist_code", how="left").to_crs(PROJ)
colors = ["#f1eef6", "#d0d1e6", "#a6bddb", "#3690c0", "#034e7b"]
GRAY = "#bdbdbd"
m["surveyed"] = m["share_w"].notna()
small = m[m["n_hh"] < 50]

def labels(fj):
    b = [0.0] + [float(x) for x in fj.bins]
    return [f"{b[i]:.1f} to {b[i+1]:.1f}" for i in range(5)]

def draw(ax, col, labs, title):
    m[~m.surveyed].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    ok = m[m.surveyed]
    ok.plot(ax=ax, color=[colors[int(c)] for c in ok[col]], edgecolor="white", linewidth=0.3)
    pts = small.geometry.representative_point()
    ax.scatter(pts.x, pts.y, s=22, facecolor="none", edgecolor="#d62728", linewidth=1.3, zorder=5)
    for _, r in m[~m.surveyed].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), ha="center", fontsize=5.5, color="#222222")
    ax.set_axis_off()
    ax.set_title(title, fontsize=9, loc="left")
    handles = [Patch(facecolor=colors[i], edgecolor="#888888", label=labs[i]) for i in range(5)]
    handles += [Patch(facecolor=GRAY, edgecolor="#888888", label="Not surveyed (no data)"),
                Line2D([0], [0], marker="o", color="w", markerfacecolor="none", markeredgecolor="#d62728",
                       markersize=6, label="Fewer than 50 households")]
    ax.legend(handles=handles, title="Households receiving foreign\nremittances (% of households)",
              loc="upper left", bbox_to_anchor=(0.0, 0.98), fontsize=6.5, title_fontsize=7, frameon=False)

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5))
draw(axes[0], "cls_w", labels(fj_w), "A. Weighted shares (Assignment 4), Fisher-Jenks 5 classes")
draw(axes[1], "cls_u", labels(fj_u), "B. Unweighted shares (no hhweight), Fisher-Jenks 5 classes")
fig.suptitle("Share of households receiving foreign remittances by district, Pakistan, PSLM 2019-20 "
             "(source: PBS PSLM 2019-20)", fontsize=10.5, x=0.02, ha="left")
fig.text(0.02, 0.03, "Projection: Albers equal-area conic (standard parallels 25N and 35N, central meridian 70E, WGS84). "
         "Red circle = district with fewer than 50 sampled households.", fontsize=7.5)
fig.tight_layout(rect=[0, 0.05, 1, 0.95])
fig.savefig("figures/d3_weighted_vs_unweighted.svg")
print("Saved figures/d3_weighted_vs_unweighted.svg")
