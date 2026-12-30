"""MX V2.3/V2.4 figures from the 2010-2025 weather and the 16-year hourly dispatch.

    python mx3_fig_weather.py  -> MX31_Figure_2.tif (main), MX31_Figure_S17.tif (site resource), MX31_Figure_S18.tif (sensitivity)

Every plotted value is read from mx31_renewables.json, mx31_site_summary.csv, MX31_Analysis.json and mx31_dispatch_sensitivity.csv.
No text sits on bars or lines; legends go below the axes.
"""
from __future__ import annotations
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from mx1_figures import OKABE, save, style, letter, OUT
from mx2_figures import MODELS, MC, MH, SH
import mx1_inputs as I

TECH = [("pv", "Solar PV, single-axis", OKABE["orange"], "-", "o"), ("onw", "Onshore wind, 120 m", OKABE["blue"], "-", "s"),
        ("osw_fixed", "Offshore wind, fixed", OKABE["green"], "--", "^"), ("osw_float", "Offshore wind, floating", OKABE["purple"], ":", "v")]
V22 = {"pv": "cf_pv", "onw": "cf_onw", "osw_fixed": "cf_fixed", "osw_float": "cf_float"}
FINAL_COMP = [("cost_overbuild_bn", "Extra solar and wind", "#F0E442", "//"), ("cost_battery_bn", "Batteries (6 h)", "#56B4E9", ""),
              ("cost_turbine_capacity_bn", "Hydrogen turbines", "#D55E00", "\\\\"), ("lp_h2_cost_bn", "Hydrogen from the main plants", "#F4A582", ".."),
              ("h2_infra_cost_bn", "Caverns and spare-power electrolysers", "#CC79A7", "xx")]
COMP = [("cost_overbuild_bn", "Extra solar and wind", OKABE["yellow"], "//"), ("cost_battery_bn", "Batteries (6 h)", OKABE["sky"], ""),
        ("cost_turbine_capacity_bn", "Hydrogen turbines, capacity", OKABE["vermilion"], "\\\\"),
        ("cost_turbine_fuel_bn", "Hydrogen turbines, fuel", "#F4A582", "..")]


def fig4(R, A):
    fig = plt.figure(figsize=(7.2, 8.0)); gs = fig.add_gridspec(3, 2, hspace=1.15, wspace=0.42, height_ratios=[1, 1, 1])
    yrs = R["years"]
    # a: annual capacity factor by weather year, against the V2.2 assumptions
    ax = fig.add_subplot(gs[0, 0])
    for k, lab, c, ls, m in TECH:
        ax.plot(yrs, [R["cf_by_year"][k][str(y)] for y in yrs], color=c, ls=ls, marker=m, ms=3, lw=1.2, label=lab)
        ax.axhline(I.CF_V22[V22[k]], color=c, lw=0.7, ls=(0, (1, 2)))
    ax.set_ylim(0.25, 0.50); ax.set_xlabel("Weather year"); ax.set_ylabel("Capacity factor"); ax.set_xticks(yrs[::3])
    ax.set_title("Reanalysis resource vs V2.2 assumptions (dotted)", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.28), ncol=2, fontsize=6.5, handlelength=2.2); letter(ax, "a")
    # b: monthly means
    ax = fig.add_subplot(gs[0, 1]); mo = np.arange(1, 13)
    for k, lab, c, ls, m in TECH[:2]:
        ax.plot(mo, R["cf_month"][k], color=c, ls=ls, marker=m, ms=3, lw=1.2, label=lab)
    ax.set_xticks(mo); ax.set_xticklabels(list("JFMAMJJASOND")); ax.set_ylim(0.15, 0.50)
    ax.set_xlabel("Month"); ax.set_ylabel("Capacity factor (mean)")
    lo = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"][int(np.argmin(R["cf_month"]["onw"]))]
    ax.set_title(f"Wind peaks in winter, solar in spring;\nwind is weakest in {lo}", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.28), ncol=1, fontsize=6.5); letter(ax, "b")
    # c: firming cost components and LP allowance
    ax = fig.add_subplot(gs[1, :]); D = A["dispatch16"]; HC = A["h2_closure"]; y = np.arange(len(MODELS))[::-1]
    left = np.zeros(len(MODELS))                          # MX V2.7: the final design, chosen together with the cyclic hydrogen store
    for key, lab, c, h in FINAL_COMP:
        v = np.array([HC[k][key] for k in MODELS]); ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white", height=0.62, label=lab); left += v
    ax.scatter([HC[k]["lp_firming_allowance_bn"] for k in MODELS], y, marker="D", s=22, color="black", zorder=3,
               label="Flat firming allowance it replaces")
    ax.set_yticks(y); ax.set_yticklabels([SH[k] for k in MODELS]); ax.set_xlabel("US$ billion per year")
    add = [D[k]["adder_bn"] for k in MODELS]
    ax.set_title("Firming for all 16 years, with hydrogen made, stored and balanced", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.34), ncol=3, fontsize=6.5); letter(ax, "c", dx=-0.06)
    # d: storage adder: V2.2 representative days, V2.3 16 years, V2.4 16 years with the hydrogen balance closed
    ax = fig.add_subplot(gs[2, 0]); x = np.arange(len(MODELS)); w = 0.27
    hs = {h["scenario"]: h for h in A["hourly_screen"]}
    ax.bar(x - w, [hs[k]["storage_adder_bn"] for k in MODELS], w, color=OKABE["grey"], hatch="//", edgecolor="white",
           label="4 representative days (V2.2 method)")
    ax.bar(x, add, w, color=[MC[k] for k in MODELS], edgecolor="white", label="16-year dispatch, fuel priced (V2.3 method)")
    ax.bar(x + w, [HC[k]["adder_closed_bn"] for k in MODELS], w, color=[MC[k] for k in MODELS], hatch="xx", edgecolor="black",
           lw=0.4, label="16-year dispatch, hydrogen made, stored and balanced (V2.7)")
    ax.axhline(0, color="black", lw=0.6); ax.set_xticks(x); ax.set_xticklabels([SH[k] for k in MODELS], fontsize=6.5)
    ax.set_ylabel("Cost adder (US$ bn/yr)"); ax.set_title("Firming adder by method", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=1, fontsize=6.5); letter(ax, "d")
    # e: backup capacity each single weather year would suggest (REN), vs the 16-year design
    ax = fig.add_subplot(gs[2, 1]); b = D["REN"]["backup_gw_by_year"]
    ax.bar([int(k) for k in b], list(b.values()), color=MC["REN"], edgecolor="white", width=0.75, label="Peak gap in that year alone (REN)")
    ax.axhline(D["REN"]["backup_gw"], color="black", lw=1.0, ls="--", label="Turbines needed for all 16 years")
    ax.set_xlabel("Weather year"); ax.set_ylabel("Hydrogen turbines (GW)"); ax.set_xticks([int(k) for k in b][::3])
    ax.set_title(f"One weather year can understate backup by\nup to {D['REN']['backup_gw'] - D['REN']['backup_gw_single_year_min']:.1f} GW", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.28), ncol=1, fontsize=6.5); letter(ax, "e")
    return fig, "MX31_Figure_2.tif"


def figS17(R, A):
    s = pd.read_csv(OUT / "mx31_site_summary.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw=dict(wspace=0.35))
    ax = axs[0]; p = s.dropna(subset=["cf_pv"]).sort_values("cf_pv")
    ax.barh(np.arange(len(p)), p.cf_pv, color=OKABE["orange"], edgecolor="white", height=0.7)
    ax.set_yticks(np.arange(len(p))); ax.set_yticklabels(p.site, fontsize=6); ax.set_xlabel("Solar PV capacity factor, 2010-2025")
    ax.set_xlim(0.25, 0.36); ax.axvline(I.CF_V22["cf_pv"], color="black", lw=0.8, ls=":")
    ax.set_title("Solar sites (dotted: V2.2 assumption)", fontsize=8); letter(ax, "a")
    ax = axs[1]; w = s.dropna(subset=["cf_onw"]).sort_values("cf_onw"); yy = np.arange(len(w))
    ax.barh(yy + 0.2, w.cf_onw, color=OKABE["blue"], edgecolor="white", height=0.4, label="Calibrated")
    ax.barh(yy - 0.2, w.cf_onw_uncal, color=OKABE["grey"], hatch="//", edgecolor="white", height=0.4, label="Uncalibrated reanalysis")
    ax.set_yticks(yy); ax.set_yticklabels(w.site, fontsize=6); ax.set_xlabel("Onshore wind capacity factor, 2010-2025")
    ax.axvline(I.CF_V22["cf_onw"], color="black", lw=0.8, ls=":")
    ax.set_title("Wind sites (dotted: V2.2 assumption)", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.16), ncol=2, fontsize=6.5); letter(ax, "b")
    return fig, "MX31_Figure_S17.tif"


def figS18(R, A):
    d = pd.read_csv(OUT / "mx31_dispatch_sensitivity.csv"); cases = list(dict.fromkeys(d.case))
    fig, ax = plt.subplots(figsize=(7.2, 3.4)); x = np.arange(len(cases)); w = 0.8 / len(MODELS)
    for i, k in enumerate(MODELS):
        v = [d[(d.case == c) & (d.scenario == k)].adder_bn.iloc[0] for c in cases]
        ax.bar(x - 0.4 + w * (i + 0.5), v, w, color=MC[k], hatch=MH[k], edgecolor="white", label=SH[k])
    ax.axhline(0, color="black", lw=0.6); ax.set_xticks(x); SHORT = {"central": "Central", "electrolysers less flexible (cf 0.90)": "Electrolysers\nless flexible", "no flexible demand":
             "No flexible\ndemand", "battery cost x1.5": "Battery cost\nx1.5", "hydrogen turbine cost x1.5": "Turbine cost\nx1.5",
             "battery cost x0.6": "Battery cost\nx0.6"}
    ax.set_xticklabels([SHORT.get(c, c) for c in cases], fontsize=6.5)
    ax.set_ylabel("Firming adder (US$ bn/yr)"); ax.set_title("16-year dispatch: sensitivity of the firming adder", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.25), ncol=6, fontsize=6.5)
    return fig, "MX31_Figure_S18.tif"


def main():
    style(); R = json.loads((OUT / "mx31_renewables.json").read_text()); A = json.loads((OUT / "MX31_Analysis.json").read_text())
    out = []
    for f in (fig4, figS17, figS18):
        fig, name = f(R, A); out.append(save(fig, name)); plt.close(fig)
    return out


if __name__ == "__main__":
    for p in main(): print(p.name)
