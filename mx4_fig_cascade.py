"""MX V2.4 figures: waste-heat cascade, cattle methane, tank heat by site and hydrogen storage.

    python mx4_fig_cascade.py -> MX31_Figure_6.tif (main), MX31_Figure_S20.tif (hydrogen store), MX31_Figure_S21.tif (tank heat)

Every plotted value is read from MX31_Analysis.json, mx31_site_heating.csv and mx31_h2_inventory_daily.csv.
No text sits on bars or lines; legends go below the axes.
"""
from __future__ import annotations
import json

import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mx1_figures import OKABE, save, style, letter, OUT
from mx2_figures import MODELS, MC, MH, SH

SRC = [("electrolysers", "Electrolysers", OKABE["sky"], ""), ("steam_electrolysis", "Steam electrolysis", OKABE["blue"], ""),
       ("pyrolysis", "Pyrolysis plants", OKABE["grey"], "//"), ("htl_plants", "HTL plants", OKABE["green"], ""),
       ("htgr_hubs", "HTGR hubs", OKABE["vermilion"], "\\\\"), ("condensers", "Steam condensers (33 C)", OKABE["purple"], "..")]
USE = [("evap", "nutrient_evaporation", "Nutrient evaporators", OKABE["yellow"], "xx"),
       ("asp_drying", "asparagopsis_drying", "Asparagopsis drying", OKABE["green"], ""),
       ("crops", "dry_", "Crop dryers", OKABE["orange"], "//"), ("shrimp", "shrimp", "Shrimp tanks", OKABE["vermilion"], ""),
       ("fish", "fish", "Fish tanks", OKABE["blue"], "\\\\"), ("asp_tanks", "asparagopsis_tanks", "Asparagopsis tanks", OKABE["sky"], "..")]
HERDS = [("feedlot", "Feedlot"), ("dairy", "Dairy"), ("grazing", "Grazing")]


def used_by(C, k):
    out = {}
    for key, prefix, *_ in USE:
        out[key] = sum(u["heat_twh"] for u in C[k]["uses"] if u["use"].startswith(prefix))
    return out


def fig6(A):
    C = A["cascade"]
    fig = plt.figure(figsize=(7.2, 7.6)); gs = fig.add_gridspec(2, 2, hspace=0.95, wspace=0.55)
    # Shows: Waste-heat cascade: a, heat available by source and used; b, heat used by stage; c, dryer cost per tonne vs gas;
    #        d, cattle methane cut by herd, central and low cases.
    y = np.arange(len(MODELS))[::-1]
    ax = fig.add_subplot(gs[0, 0]); left = np.zeros(len(MODELS))
    for key, lab, c, h in SRC:
        v = np.array([C[k]["total"]["supply_by_source_twh"].get(key, 0.0) for k in MODELS])
        ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white", height=0.62, label=lab); left += v
    ax.scatter([C[k]["total"]["heat_used_twh"] for k in MODELS], y, marker="D", s=22, color="black", zorder=3,
               label="Heat the cascade can use")
    ax.set_yticks(y); ax.set_yticklabels([SH[k] for k in MODELS]); ax.set_xlabel("Low-temperature heat (TWh/yr)")
    ax.set_title("Waste heat far exceeds what the cascade uses", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.25, -0.2), ncol=2, fontsize=6.5); letter(ax, "a", dx=-0.12)
    ax = fig.add_subplot(gs[0, 1]); left = np.zeros(len(MODELS))
    for key, prefix, lab, c, h in USE:
        v = np.array([used_by(C, k)[key] for k in MODELS])
        ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white", height=0.62, label=lab); left += v
    ax.set_yticks(y); ax.set_yticklabels([SH[k] for k in MODELS]); ax.set_xlabel("Heat used (TWh/yr)")
    ax.set_title("Hot water flows: dryers, then tanks", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.25, -0.2), ncol=2, fontsize=6.5); letter(ax, "b", dx=-0.12)
    # c: per-tonne cost of drying with a gas dryer vs the cascade
    D = [d for d in A["dryers_vs_gas"] if d["heat_mwh"] >= 0.5 or "freeze" in d["product"]]
    names = [d["product"].split(" (")[0].replace("Jamaica, oregano, sesame, dried mango", "Jamaica, oregano, sesame")
             + (" (freeze-dried)" if "freeze" in d["product"] else "") for d in D]
    ax = fig.add_subplot(gs[1, 0]); yy = np.arange(len(D))[::-1]
    ax.barh(yy + 0.2, [d["gas_cost_usd"] for d in D], 0.4, color=OKABE["grey"], hatch="//", edgecolor="white",
            label="Gas-fired dryer: fuel cost")
    ax.barh(yy - 0.2, [d["cascade_cost_usd"] for d in D], 0.4, color=OKABE["green"], edgecolor="white",
            label="Cascade heat (or electric freeze-drying)")
    ax.set_yticks(yy); ax.set_yticklabels(names, fontsize=6.5); ax.set_xlabel("US$ per tonne of product")
    ax.set_title("Cascade drying costs a quarter of gas", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.55, -0.2), ncol=1, fontsize=6.5); letter(ax, "c", dx=-0.5)
    # d: cattle methane abatement by herd
    ct = C["CP"]["cattle"]; ax = fig.add_subplot(gs[1, 1]); x = np.arange(len(HERDS)); w = 0.38
    ax.bar(x - w / 2, [ct["central"]["by_herd_mt"][h] for h, _ in HERDS], w, color=OKABE["green"], edgecolor="white",
           label=f"Central: {ct['central']['enteric_abatement_mt']:.1f} Mt in all")
    ax.bar(x + w / 2, [ct["low"]["by_herd_mt"][h] for h, _ in HERDS], w, color=OKABE["grey"], hatch="//", edgecolor="white",
           label=f"Low (fading efficacy): {ct['low']['enteric_abatement_mt']:.1f} Mt")
    ax.set_xticks(x); ax.set_xticklabels([l for _, l in HERDS]); ax.set_ylabel("Enteric methane avoided (Mt CO$_2$e/yr)")
    ax.set_title("Asparagopsis in cattle feed (not counted\nin transport emissions)", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.14), ncol=1, fontsize=6.5); letter(ax, "d")
    return fig, "MX31_Figure_6.tif"


def figS20(A):
    inv = pd.read_csv(OUT / "mx31_h2_inventory_daily.csv"); HC = A["h2_closure"]
    days = pd.date_range("2010-01-01", periods=len(inv), freq="D")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw=dict(wspace=0.4, width_ratios=[1.4, 1.2]))
    ax = axs[0]
    for k in ("REN", "SDG", "HTG"):
        ax.plot(days, inv[k] / 1e3, color=MC[k], lw=0.8, label=SH[k])
    ax.set_ylabel("Hydrogen in caverns (kt)"); ax.set_xlabel("Weather year")
    ax.set_title("Cavern inventory: constant refill, full cycle in 16 years", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.18), ncol=3, fontsize=6.5); letter(ax, "a")
    ax = axs[1]; x = np.arange(len(MODELS))
    ax.bar(x, [HC[k]["storage_tonnes"] / 1e3 for k in MODELS], color=[MC[k] for k in MODELS], hatch=[MH[k] for k in MODELS],
           edgecolor="white")
    ax.set_xticks(x); ax.set_xticklabels([SH[k] for k in MODELS], fontsize=6.5, rotation=30, ha="right"); ax.set_ylabel("Working capacity (kt H$_2$)")
    ax.set_title("Cavern size for 16 years", fontsize=8); letter(ax, "b")
    return fig, "MX31_Figure_S20.tif"


def figS21():
    s = pd.read_csv(OUT / "mx31_site_heating.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.4), gridspec_kw=dict(wspace=0.55))
    y = np.arange(len(s))[::-1]
    ax = axs[0]
    ax.barh(y + 0.2, s.shrimp_kwh_m2_yr, 0.4, color=OKABE["vermilion"], edgecolor="white", label="Shrimp, 29 C, with sun")
    ax.barh(y - 0.2, s.shrimp_kwh_m2_yr_no_sun, 0.4, color=OKABE["grey"], hatch="//", edgecolor="white", label="Shrimp, 29 C, no solar gain")
    ax.set_yticks(y); ax.set_yticklabels(s.site, fontsize=6.5); ax.set_xlabel("Tank heat (kWh per m$^2$ per year)")
    ax.set_title("Covered tanks need little heat", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.3, -0.18), ncol=1, fontsize=6.5); letter(ax, "a", dx=-0.3)
    ax = axs[1]
    ax.barh(y, 100 * s.asp_hot_days_share, 0.6, color=OKABE["sky"], edgecolor="white")
    ax.set_yticks(y); ax.set_yticklabels(s.site, fontsize=6.5); ax.set_xlabel("Days above 26 C, 2010-2025 (%)")
    ax.set_title("Asparagopsis overheats on the coasts", fontsize=8); letter(ax, "b", dx=-0.3)
    return fig, "MX31_Figure_S21.tif"


def main():
    style(); A = json.loads((OUT / "MX31_Analysis.json").read_text())
    for fig, name in (fig6(A), figS20(A), figS21()):
        save(fig, name); plt.close(fig)


if __name__ == "__main__":
    main()
