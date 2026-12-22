"""ECO346 Lab, Q13 (W2): the Assignment 3 map of 2023 remittances in Robinson beside Equal Earth."""
import io, os, urllib.request
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize

os.makedirs("figures", exist_ok=True)
os.makedirs("output", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
WB = BASE + "external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
META = BASE + "external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
with urllib.request.urlopen(BASE + "geo/world_ne110.gpkg") as r:
    world = gpd.read_file(io.BytesIO(r.read()))

# ---- same data preparation as Assignment 3 ----
wb = pd.read_csv(WB, skiprows=3, encoding="utf-8-sig")
long = wb.melt(id_vars=["Country Name", "Country Code", "Indicator Name", "Indicator Code"],
               var_name="Year", value_name="Remittances_GDP")
long["Year"] = pd.to_numeric(long["Year"], errors="coerce")
long["Remittances_GDP"] = pd.to_numeric(long["Remittances_GDP"], errors="coerce")
meta = pd.read_csv(META, encoding="utf-8-sig")
meta["Region"] = meta["Region"].fillna("").str.strip()
econ = long.merge(meta[["Country Code", "Region"]], on="Country Code", how="left")
econ = econ[econ["Region"].notna() & (econ["Region"] != "")]
wb_2023 = econ[econ["Year"] == 2023][["Country Code", "Remittances_GDP"]]

# best key ISO_A3_EH, Kosovo recoded -99 -> XKX
world.loc[world["ADMIN"] == "Kosovo", "ISO_A3_EH"] = "XKX"
joined = world.merge(wb_2023, left_on="ISO_A3_EH", right_on="Country Code", how="left")
print("Map units with a 2023 value:", int(joined["Remittances_GDP"].notna().sum()))

# focus country: N = 108, k = ((N - 1) mod 217) + 1
N = 108
k = ((N - 1) % 217) + 1
focus_code = pd.read_csv(BASE + "countries.csv").iloc[k - 1]["iso3"]
print(f"N = {N}, k = {k}, focus country = {focus_code}")

# Antarctica left out
joined = joined[~joined["ADMIN"].str.contains("Antarctica", case=False, na=False)].copy()
joined = gpd.GeoDataFrame(joined, geometry="geometry", crs=world.crs)

# ---- areas in Equal Earth and Robinson ----
ROBINSON = "ESRI:54030"
ee = joined.to_crs(epsg=8857)
rob = joined.to_crs(ROBINSON)
joined["area_ee_km2"] = ee.geometry.area / 1e6
joined["area_rob_km2"] = rob.geometry.area / 1e6

shares = pd.DataFrame({
    "Equal Earth (%)": joined.groupby("CONTINENT")["area_ee_km2"].sum() / joined["area_ee_km2"].sum() * 100,
    "Robinson (%)": joined.groupby("CONTINENT")["area_rob_km2"].sum() / joined["area_rob_km2"].sum() * 100,
}).round(1)
print("\nContinent share of area (Antarctica excluded):")
print(shares.to_string())
shares.to_csv("output/continent_shares_robinson.csv")
print("\nAfrica in Robinson:", shares.loc["Africa", "Robinson (%)"], "| Equal Earth:", shares.loc["Africa", "Equal Earth (%)"])
print("Europe in Robinson:", shares.loc["Europe", "Robinson (%)"], "| Equal Earth:", shares.loc["Europe", "Equal Earth (%)"])

row = joined[joined["ISO_A3_EH"] == focus_code]
if row.empty:
    print(f"{focus_code} has no map unit; using Pakistan")
    row = joined[joined["ISO_A3_EH"] == "PAK"]
ratio = float(row["area_rob_km2"].sum() / row["area_ee_km2"].sum())
print(f"Focus country ({row['ADMIN'].iloc[0]}) area in Robinson / area in Equal Earth: {ratio:.2f}")

# ---- figure: same palette and same colour-scale limits in both panels ----
vmin, vmax = 0.0, float(joined["Remittances_GDP"].max())
norm = Normalize(vmin=vmin, vmax=vmax)
fig, axes = plt.subplots(1, 2, figsize=(18, 6.5))
for ax, data, title in [(axes[0], ee, "Equal Earth (EPSG:8857)"), (axes[1], rob, "Robinson (ESRI:54030)")]:
    data = data.copy()
    data["Remittances_GDP"] = joined["Remittances_GDP"].values
    data.plot(column="Remittances_GDP", cmap="YlOrRd", vmin=vmin, vmax=vmax, linewidth=0.3,
              edgecolor="white", ax=ax, missing_kwds={"color": "lightgrey", "edgecolor": "white"})
    ax.set_title(title, fontsize=12)
    ax.set_axis_off()
    ax.legend(handles=[Patch(facecolor="lightgrey", edgecolor="white", label="No data")],
              loc="lower left", frameon=False)
sm = ScalarMappable(norm=norm, cmap="YlOrRd")
cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.05, pad=0.03, shrink=0.5)
cb.set_label("Personal remittances received (% of GDP), 2023")
fig.suptitle("Personal Remittances Received (% of GDP), 2023, Source: World Bank\n"
             "Left: Equal Earth (EPSG:8857) | Right: Robinson (ESRI:54030) | same palette and colour limits",
             fontsize=13)
fig.savefig("figures/w2_robinson_vs_equal_earth.svg", bbox_inches="tight")
print("Saved figures/w2_robinson_vs_equal_earth.svg")
