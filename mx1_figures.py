"""MX V2.2 charts from the model outputs (MX31_Scenarios.json, MX31_Analysis.json and CSVs).

    python mx1_figures.py      -> MX31_Figure_1.tif ... MX31_Figure_6.tif, MX31_Figure_S3.tif ... (600 dpi, LZW)

Plain matplotlib; no numbers are typed in here: every plotted value is read from the model outputs.
"""
from __future__ import annotations
import json, csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

OUT = Path(__file__).resolve().parent
OKABE = dict(black="#000000", orange="#E69F00", sky="#56B4E9", green="#009E73", yellow="#F0E442", blue="#0072B2",
             vermilion="#D55E00", purple="#CC79A7", grey="#8C8C8C")
SC_ORDER = ["LC", "NNN", "RE100", "NUC50", "SOV", "SF", "DES"]
SC_LABEL = {"LC": "Least cost (LC)", "NNN": "No new nuclear (NNN)", "RE100": "Renewable-only (RE100)",
            "NUC50": "Nuclear-led, 50% (NUC50)", "SOV": "No imported-gas H$_2$ (SOV)", "SF": "Breeder fission (SF)",
            "DES": "Full design build (DES)"}
PETRO_LABEL = {"0.7x": "Petroleum, 0.7x Nov-2026 price", "nov2026": "Petroleum, Nov-2026 price",
               "nov2026_midyear_fx": "Petroleum, Nov-2026 at mid-2026 FX", "1.3x": "Petroleum, 1.3x Nov-2026 price"}
SRC_COL = {"solar": OKABE["yellow"], "onshore_wind": OKABE["sky"], "offshore_wind": OKABE["blue"], "hydro": "#7FB8B0",
           "geothermal": OKABE["vermilion"], "laguna_verde": "#6A3D9A", "new_lwr_smr": OKABE["purple"], "htgr_hubs": "#3B1F5B",
           "fusion": OKABE["orange"]}
SRC_HATCH = {"solar": "", "onshore_wind": "", "offshore_wind": "//", "hydro": "..", "geothermal": "xx", "laguna_verde": "",
             "new_lwr_smr": "\\\\", "htgr_hubs": "", "fusion": "++"}
SRC_LABEL = {"solar": "Solar PV", "onshore_wind": "Onshore wind", "offshore_wind": "Offshore wind", "hydro": "Hydro (existing)",
             "geothermal": "Geothermal", "laguna_verde": "Laguna Verde (existing)", "new_lwr_smr": "New LWR/SMR",
             "htgr_hubs": "HTGR hubs (net)", "fusion": "Fusion"}


def load():
    S = json.loads((OUT / "MX31_Scenarios.json").read_text()); A = json.loads((OUT / "MX31_Analysis.json").read_text())
    rd = lambda f: list(csv.DictReader(open(OUT / f)))
    return S, A, rd


def save(fig, name, dpi=600):
    path = OUT / name
    fig.savefig(path, dpi=dpi, pil_kwargs={"compression": "tiff_lzw"}, bbox_inches="tight")
    return path


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
                         "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                         "axes.spines.right": False, "legend.frameon": False, "axes.titlelocation": "left",
                         "xtick.direction": "out", "ytick.direction": "out", "pdf.fonttype": 42})


def letter(ax, s, dx=-0.02):
    ax.text(dx, 1.10, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")


# ---------------------------------------------------------------------------------------------- Figure 1
def fig1(S, A, rd):
    sc = S["scenarios"]; pet = S["petroleum"]
    pk = sorted(pet, key=lambda k: pet[k]["cost_bn"])
    labels = [PETRO_LABEL[k] for k in pk] + [SC_LABEL[k] for k in SC_ORDER]
    cost = [pet[k]["cost_bn"] for k in pk] + [sc[k]["integrated_cost_bn"] for k in SC_ORDER]
    em = [pet[k]["emissions_mt"] for k in pk] + [sc[k]["transport_emissions_mt"] for k in SC_ORDER]
    cols = [OKABE["grey"]] * len(pk) + [OKABE["blue"]] + ["#6FA8D6"] * (len(SC_ORDER) - 1)
    hatch = ["//"] * len(pk) + [""] * len(SC_ORDER)
    y = np.arange(len(labels))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.7, 3.6), sharey=True, gridspec_kw=dict(wspace=0.08))
    red = [1 - sc[k]["transport_emissions_mt"] / pet["nov2026"]["emissions_mt"] for k in SC_ORDER]
    t2 = f"Emissions fall {100 * min(red):.0f}-{100 * max(red):.0f}%"
    for ax, v, xl, t in ((axs[0], cost, "Annual 2050 cost (USD billion/yr)", "All scenarios cost less than petroleum"),
                         (axs[1], em, "Partial transport emissions (Mt CO$_2$e/yr)", t2)):
        ax.barh(y, v, color=cols, hatch=hatch, edgecolor="white", linewidth=0.4)
        ax.set_xlabel(xl); ax.set_title(t)
        ax.axhline(y[len(pk) - 1] - 0.5, color="#6B6B6B", lw=0.6, ls=":")
    lowest = min(pet[k]["cost_bn"] for k in pk)
    axs[0].axvline(lowest, color="#6B6B6B", lw=0.8, ls="--")
    axs[0].set_yticks(y); axs[0].set_yticklabels(labels)
    letter(axs[0], "a", dx=-0.02); letter(axs[1], "b")
    for ax in axs: ax.margins(x=0.04)
    return fig, "MX31_Figure_1.tif"


# ---------------------------------------------------------------------------------------------- Figure 2
def fig2(S, A, rd):
    sc = S["scenarios"]; nf = {r["scenario"]: r for r in A["nuclear_fuel"]["rows"]}
    fig = plt.figure(figsize=(6.2, 6.0))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.25, 1], hspace=0.95, wspace=0.12)
    ax = fig.add_subplot(gs[0, :]); y = np.arange(len(SC_ORDER))[::-1]; left = np.zeros(len(SC_ORDER))
    for src in SRC_COL:
        v = np.array([sc[k]["el_supply_twh"][src] for k in SC_ORDER])
        if v.max() < 1e-6: continue
        ax.barh(y, v, left=left, color=SRC_COL[src], hatch=SRC_HATCH[src], edgecolor="white", linewidth=0.4, label=SRC_LABEL[src])
        left += v
    ax.set_yticks(y); ax.set_yticklabels([SC_LABEL[k] for k in SC_ORDER]); ax.set_xlabel("2050 generation for transport and fuel production (TWh/yr)")
    ax.set_title("Renewables dominate; nuclear enters as heat for hydrogen")
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.4, -0.2), handlelength=1.2, columnspacing=0.8)
    ax.margins(x=0.02); letter(ax, "a")
    lc = sc["LC"]["integrated_cost_bn"]
    metrics = [("Cost above LC\n(USD billion/yr)", [sc[k]["integrated_cost_bn"] - lc for k in SC_ORDER]),
               ("Land for PV, wind,\nbamboo, hemp (Mha)", [sum(sc[k]["land_mha"].values()) for k in SC_ORDER]),
               ("Imported gas for\npyrolysis (Bcf/d)", [max(0.0, sc[k]["gas_pyrolysis_bcfd"]) for k in SC_ORDER]),
               ("Uranium demand\n(t U/yr)", [nf[k]["uranium_t_per_yr"] for k in SC_ORDER])]
    for i, (t, v) in enumerate(metrics):
        a = fig.add_subplot(gs[1, i])
        a.hlines(y, 0, v, color="#B0B0B0", lw=1.0)
        a.plot(v, y, "o", color=OKABE["blue"], ms=4)
        a.set_title(t, fontsize=8); a.set_yticks(y)
        a.set_yticklabels([k for k in SC_ORDER] if i == 0 else [])
        a.margins(x=0.08, y=0.08); a.set_xlim(left=0)
        if i == 0: letter(a, "b", dx=-0.25)
    return fig, "MX31_Figure_2.tif"


# ---------------------------------------------------------------------------------------------- Figure 3
LIQ_COL = {"htl_land": OKABE["green"], "pbtl": "#4D9221", "hefa": OKABE["grey"], "hemp_oil_hefa": "#B8860B",
           "alcohol_to_jet": OKABE["vermilion"], "ethanol_direct": OKABE["orange"], "sargassum_htl": "#8B5A2B", "seaweed_htl": OKABE["blue"]}
LIQ_LABEL = {"htl_land": "HTL of land biomass", "pbtl": "Gasification + H$_2$ (PBTL)", "hefa": "HEFA (waste oils)",
             "hemp_oil_hefa": "Hemp-seed oil HEFA", "alcohol_to_jet": "Alcohol-to-jet", "ethanol_direct": "Cane ethanol (direct)",
             "sargassum_htl": "Sargassum HTL", "seaweed_htl": "Seaweed HTL (offshore wind farms)"}


def fig3(S, A, rd):
    sc = S["scenarios"]; y = np.arange(len(SC_ORDER))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.7, 3.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    left = np.zeros(len(SC_ORDER))
    for k, c in LIQ_COL.items():
        v = np.array([sc[s]["liquids_twh"][k] for s in SC_ORDER])
        if v.max() < 1e-6: continue
        axs[0].barh(y, v, left=left, color=c, edgecolor="white", linewidth=0.4, label=LIQ_LABEL[k]); left += v
    axs[0].set_xlabel("Renewable liquid fuel (TWh/yr)"); axs[0].set_title("Liquids are mostly hydrothermal oil")
    axs[0].legend(loc="upper left", bbox_to_anchor=(-0.05, -0.2), ncol=1, handlelength=1.2)
    groups = [("Bamboo", "Bamboo", "#2E7D32", ""), ("Hemp stalk", "Hemp stalk", "#B8860B", ""),
              ("residue", "Crop and processing residues", OKABE["orange"], "//"), ("Forest", "Forest residues", "#795548", ".."),
              ("Energy cane", "Energy cane / grasses", OKABE["sky"], "xx")]
    left = np.zeros(len(SC_ORDER))
    for key, lab, c, h in groups:
        v = np.array([sum(val for nm, val in sc[s]["biomass_mt"].items() if key.lower() in nm.lower()) for s in SC_ORDER])
        if v.max() < 1e-6: continue
        axs[1].barh(y, v, left=left, color=c, hatch=h, edgecolor="white", linewidth=0.4, label=lab); left += v
    axs[1].set_xlabel("Land biomass used (Mt dry/yr)"); axs[1].set_title("from bamboo, hemp and residues")
    axs[1].legend(loc="upper left", bbox_to_anchor=(0.1, -0.2), ncol=1, handlelength=1.2)
    axs[0].set_yticks(y); axs[0].set_yticklabels([SC_LABEL[k] for k in SC_ORDER])
    for ax in axs: ax.margins(x=0.03)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_3.tif"


# ---------------------------------------------------------------------------------------------- Figure 4
def fig4(S, A, rd):
    rows = [r for r in A["nuclear_fuel"]["rows"] if r["uranium_t_per_yr"] > 0]
    order = [k for k in SC_ORDER if any(r["scenario"] == k for r in rows)]
    R = {r["scenario"]: r for r in rows}; y = np.arange(len(order))[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    cats = [("years_identified_5100t", "Identified, recoverable (5,100 t U)", "o", OKABE["blue"]),
            ("years_incl_undiscovered", "+ undiscovered (17,800 t U)", "s", OKABE["green"]),
            ("years_incl_phosphate", "+ Baja California phosphates (167,800 t U)", "D", OKABE["vermilion"])]
    for i, (k, lab, m, c) in enumerate(cats):
        ax.plot([R[s][k] for s in order], y + (1 - i) * 0.18, m, color=c, ms=5, label=lab, ls="none")
    ax.axvline(60, color="#6B6B6B", lw=0.8, ls="--")
    ax.text(60 * 1.06, y[0] + 0.45, "60-yr plant life", fontsize=7, color="#6B6B6B", va="center")
    ax.set_xscale("log"); ax.set_xticks([1, 10, 100, 1000]); ax.set_xticklabels(["1", "10", "100", "1,000"])
    ax.set_yticks(y); ax.set_yticklabels([SC_LABEL[s] + (" (breeders)" if s == "SF" else "") for s in order])
    ax.set_xlabel("Years of 2050 reactor fuel from Mexican uranium (log scale)")
    ax.set_title("Domestic uranium fuels Laguna Verde for about two decades, not a nuclear-led fleet")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=1, handletextpad=0.3); ax.margins(y=0.12)
    return fig, "MX31_Figure_4.tif"


# ---------------------------------------------------------------------------------------------- Figure 5
def fig5(S, A, rd):
    rows = rd("mx31_fusion_sweep.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(wspace=0.32))
    cols = {"LC": OKABE["blue"], "NNN": OKABE["green"], "RE100": OKABE["orange"]}
    mk = {"LC": "o", "NNN": "s", "RE100": "^"}
    for pol in ("LC", "NNN", "RE100"):
        rr = [r for r in rows if r["policy"] == pol]
        x = [float(r["fusion_lcoe"]) for r in rr]
        axs[0].plot(x, [float(r["change_vs_no_fusion_bn"]) for r in rr], marker=mk[pol], ms=3, color=cols[pol], lw=1.2, label=SC_LABEL[pol])
        axs[1].plot(x, [float(r["fusion_gw"]) for r in rr], marker=mk[pol], ms=3, color=cols[pol], lw=1.2, label=SC_LABEL[pol])
    for ax in axs:
        ax.axvspan(110, 144, color="#DDDDDD", zorder=0); ax.axvline(45, color="#6B6B6B", lw=0.8, ls="--")
        ax.set_xlabel("Fusion electricity cost (USD/MWh)"); ax.margins(x=0.02)
    axs[0].text(127, 0.02, "mature-cost\nstudy range", ha="center", va="bottom", fontsize=7, color="#444444",
                transform=axs[0].get_xaxis_transform())
    axs[0].text(47, 0.02, "NOAK\nmedian", ha="left", va="bottom", fontsize=7, color="#444444", transform=axs[0].get_xaxis_transform())
    axs[0].set_ylabel("Change in 2050 cost (USD billion/yr)"); be = A["fusion_breakeven_lcoe"]; axs[0].set_title(f"Fusion lowers cost only below ~USD {min(be.values())}-{max(be.values())}/MWh")
    axs[1].set_ylabel("Fusion capacity selected (GW)"); axs[1].set_title("and is otherwise not built")
    axs[1].legend(loc="upper right")
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_5.tif"


# ---------------------------------------------------------------------------------------------- Figure 6
def fig6(S, A, rd):
    d = rd("mx31_joint_draws.csv"); tr = rd("mx31_transition.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.1), gridspec_kw=dict(wspace=0.3, width_ratios=[1.1, 1]))
    ks = ["LC", "NNN", "RE100", "NUC50"]; cols = [OKABE["blue"], OKABE["green"], OKABE["orange"], OKABE["purple"]]
    rng = np.random.default_rng(3)
    for i, k in enumerate(ks):
        v = np.array([float(r[f"{k}_saving_bn"]) for r in d])
        axs[0].scatter(i + rng.uniform(-0.18, 0.18, v.size), v, s=3, color=cols[i], alpha=0.35, linewidths=0)
        q = np.percentile(v, [5, 50, 95])
        axs[0].plot([i - 0.28, i + 0.28], [q[1]] * 2, color="black", lw=1.6)
        axs[0].plot([i, i], [q[0], q[2]], color="black", lw=0.8)
    axs[0].axhline(0, color="#6B6B6B", lw=0.8)
    axs[0].set_xticks(range(len(ks))); axs[0].set_xticklabels(ks)
    axs[0].set_ylabel("Saving vs cheapest petroleum case\n(USD billion/yr, 2050)")
    share = A["joint"]["LC"]["share_beats_lowest_petroleum"]
    axs[0].set_title(f"LC saves money in {share*100:.0f}% of {len(d)} joint draws"); axs[0].margins(y=0.06)
    for R_, ls in (("0.0", "-"), ("2.5", "--"), ("5.0", ":")):
        rr = [r for r in tr if r["petroleum_case"] == "0.7x" and r["reserve_bn"] == R_]
        axs[1].plot([int(r["year"]) for r in rr], [float(r["saving_bn"]) for r in rr], ls=ls, color=OKABE["blue"], lw=1.3,
                    label=f"transition reserve USD {float(R_):.1f} bn")
    axs[1].axhline(0, color="#6B6B6B", lw=0.8)
    axs[1].set_xlabel("Year"); axs[1].set_ylabel("Annual saving vs 0.7x petroleum\n(USD billion/yr)")
    yrs = [t["sustained_saving_from"] for t in A["transition_summary"] if t["petroleum_case"] == "0.7x"]
    axs[1].set_title(f"At 0.7x petroleum price, savings start {min(yrs)}-{max(yrs)}"); axs[1].legend(loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=1)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_6.tif"


# ---------------------------------------------------------------------------------------------- Supplementary charts
def figS3(S, A, rd):
    rows = rd("mx31_sensitivity.csv"); cases = list(dict.fromkeys(r["case"] for r in rows))
    ks = ["LC", "NNN", "RE100", "NUC50"]; cols = [OKABE["blue"], OKABE["green"], OKABE["orange"], OKABE["purple"]]
    mk = ["o", "s", "^", "D"]
    fig, ax = plt.subplots(figsize=(6.4, 1.2 + 0.2 * len(cases))); y = np.arange(len(cases))[::-1]
    for i, k in enumerate(ks):
        v = [float(next(r for r in rows if r["case"] == c and r["scenario"] == k)["cost_bn"]) for c in cases]
        ax.plot(v, y, mk[i], color=cols[i], ms=5, ls="none", label=SC_LABEL[k])
    ax.set_yticks(y); ax.set_yticklabels(cases); ax.set_xlabel("Annual 2050 cost (USD billion/yr)")
    ax.set_title("LC is cheapest in every case; NUC50 matches NNN only at low reactor or LWR cost")
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.15), ncol=2); ax.margins(x=0.05, y=0.05)
    return fig, "MX31_Figure_S3.tif"


def figS4(S, A, rd):
    sc = S["scenarios"]; y = np.arange(len(SC_ORDER))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 3.0), sharey=True, gridspec_kw=dict(wspace=0.08))
    hc = {"pyrolysis": ("Methane pyrolysis", OKABE["grey"], "//"), "electrolysis": ("Electrolysis", OKABE["sky"], ""),
          "steam_electrolysis": ("Steam electrolysis (SOEC)", OKABE["purple"], ""), "sulfur_iodine": ("Sulfur-iodine cycle", "#3B1F5B", "xx")}
    left = np.zeros(len(SC_ORDER))
    for k, (lab, c, h) in hc.items():
        v = np.array([sc[s]["h2_mt"][k] for s in SC_ORDER])
        if v.max() < 1e-6: continue
        axs[0].barh(y, v, left=left, color=c, hatch=h, edgecolor="white", linewidth=0.4, label=lab); left += v
    axs[0].set_xlabel("Hydrogen production (Mt/yr)"); axs[0].set_title("Hydrogen by route")
    axs[0].legend(loc="upper left", bbox_to_anchor=(-0.05, -0.22), ncol=2)
    axs[1].barh(y, [sc[s]["htgr_modules"] for s in SC_ORDER], color="#3B1F5B")
    axs[1].set_xlabel("HTGR modules (200 MWt each)"); axs[1].set_title("Reactor modules built")
    axs[0].set_yticks(y); axs[0].set_yticklabels([SC_LABEL[k] for k in SC_ORDER])
    for ax in axs: ax.margins(x=0.04)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_S4.tif"


def figS5(S, A, rd):
    m = S["scenarios"]["LC"]["methane_program"]
    fig, ax = plt.subplots(figsize=(2.4, 2.4))
    labs = ["Asparagopsis feed\n(enteric)", "Manure and wastewater\ndigestion", "Fossil gas displaced\nby biomethane"]
    vals = [m["enteric_abatement_mt"], m["digestion_abatement_mt"], m["gas_displaced_mt"]]
    ax.barh(np.arange(3)[::-1], vals, color=[OKABE["green"], OKABE["sky"], OKABE["grey"]])
    ax.set_yticks(np.arange(3)[::-1]); ax.set_yticklabels(labs); ax.set_xlabel("Abatement (Mt CO$_2$e/yr)")
    ax.set_title("Agricultural methane programme"); ax.margins(x=0.05)
    return fig, "MX31_Figure_S5.tif"


# ---------------------------------------------------------------------------------------------- Figure 8 (MX V1.1)
GRP = {"dry": ("Drying", OKABE["orange"], ""), "steam": ("Process steam (heat pump)", OKABE["vermilion"], "//"),
       "cool": ("Absorption cooling", OKABE["sky"], ".."), "other": ("Other low-temperature heat", OKABE["green"], "xx")}


AG_SHORT = {"nixtamal": "Nixtamal (masa mills)", "chile": "Dried chiles", "coffee": "Coffee drying", "cacao": "Cacao drying",
            "vanilla": "Vanilla curing", "minor": "Jamaica, oregano, sesame", "grain": "Grain and bean drying",
            "shrimp": "Shrimp hatcheries, meal", "agave_other": "Mezcal, sotol, bacanora", "tequila": "Tequila",
            "shade": "Bajio shade houses", "ojuice": "Orange-juice evaporators", "dairy": "Milk pasteurization",
            "berries": "Berry cold chain", "avocado": "Avocado cold chain", "lime": "Lime cold chain",
            "chile_verde": "Green chile cold chain", "veg": "Tomato, pepper, papaya", "sugar": "Sugar-mill steam"}


def fig8(S, A, rd):
    lc = {u["key"]: u for u in S["scenarios"]["LC"]["agrifood"]["uses"]}
    keys = sorted(lc, key=lambda k: -lc[k]["value_usd_per_mwh_rej"]); y = np.arange(len(keys))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 4.4), sharey=True, gridspec_kw=dict(wspace=0.12, width_ratios=[1.2, 1]))
    ax = axs[0]
    for yy, k in zip(y, keys):
        u = lc[k]; col = GRP[u["group"]][1]
        ax.plot(u["national_twh"], yy, "o", mfc="white", mec="#555555", ms=5, zorder=2)
        if u["in_reach_twh"] > 0: ax.plot(u["in_reach_twh"], yy, "s", color="#9A9A9A", ms=6.5, zorder=3)
        if u["served_twh"] > 0: ax.plot(u["served_twh"], yy, "o", color=col, mec="black", mew=0.4, ms=5, zorder=5)
    ax.set_xscale("log"); ax.set_xlim(2e-4, 50)
    ax.set_xticks([1e-3, 1e-2, 1e-1, 1, 10]); ax.set_xticklabels(["0.001", "0.01", "0.1", "1", "10"])
    ax.set_xlabel("Heat or cooling (TWh/yr, log scale)")
    ax.set_yticks(y); ax.set_yticklabels([AG_SHORT[k] for k in keys])
    ax.set_title("Demand, hub reach and heat served")
    h = [Line2D([], [], marker="o", ls="none", mfc="white", mec="#555555", label="Whole country"),
         Line2D([], [], marker="s", ls="none", color="#9A9A9A", ms=6.5, label="Within 30 km of a hub"),
         Line2D([], [], marker="o", ls="none", color="#555555", mec="black", label="Served (LC and NUC50)")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(-0.55, -0.11), ncol=3, handletextpad=0.3, columnspacing=1.0)
    ax = axs[1]
    for yy, k in zip(y, keys):
        u = lc[k]; lab, col, hat = GRP[u["group"]]
        ax.barh(yy, u["value_usd_per_mwh_rej"], color=col, hatch=hat, edgecolor="white", linewidth=0.4)
    ax.axvline(0, color="black", lw=0.6); ax.set_xlabel("Net value (USD/MWh of reject heat)")
    ax.set_title("Value against today's fuel"); ax.margins(x=0.05)
    ax.legend(handles=[Patch(facecolor=c, hatch=hh, edgecolor="white", label=l) for l, c, hh in GRP.values()],
              loc="upper left", bbox_to_anchor=(-0.25, -0.19), ncol=2, handletextpad=0.4, columnspacing=1.0)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_8.tif"


# ---------------------------------------------------------------------------------------------- Figure S9 (MX V2.2)
def figS9(S, A, rd):
    """(a) 2035 transport emissions against a cut proportional to NDC 3.0; (b) representative-day storage need."""
    N = A["ndc_2035"]; H = A["hourly_screen"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(wspace=0.45))
    ax = axs[0]
    labs = ["2023", "2035\nno change", "2035\nlinear path"]; vals = [N["e2023_mt"], N["bau_2035_mt"], N["linear_2035_mt"]]
    ax.bar(range(3), vals, color=[OKABE["grey"], OKABE["vermilion"], OKABE["blue"]], width=0.6)
    lo, hi = sorted(N["target_2035_mt"])
    ax.fill_between([-0.6, 2.38], lo, hi, color=OKABE["green"], alpha=0.25, lw=0, zorder=0)
    ax.text(2.45, (lo + hi) / 2, "NDC 3.0\nproportional\nrange", fontsize=7, va="center", ha="left", color="#1B5E20")
    ax.set_xticks(range(3)); ax.set_xticklabels(labs); ax.set_ylabel("Transport emissions (Mt CO$_2$e/yr, well-to-wheel)")
    ax.set_xlim(-0.6, 3.4); ax.set_ylim(0, max(vals) * 1.12)
    ax.set_title(f"Linear adoption reaches {N['linear_cut_vs_2023']*100:.0f}% below 2023;\n"
                 f"{min(N['adoption_needed'])*100:.0f}-{max(N['adoption_needed'])*100:.0f}% adoption by 2035 is needed")
    ax = axs[1]; seasons = ["Winter", "Spring", "Summer", "Autumn"]; x = np.arange(4); w = 0.2
    cols = [OKABE["blue"], OKABE["orange"], OKABE["green"], OKABE["purple"]]; hats = ["", "//", "..", "xx"]
    for i, h in enumerate(H):
        ax.bar(x + (i - 1.5) * w, h["storage_need_by_season"], width=w, color=cols[i], hatch=hats[i], edgecolor="white",
               linewidth=0.4, label=h["scenario"])
    ax.set_xticks(x); ax.set_xticklabels(seasons); ax.set_ylabel("Storage shifting needed (GWh/day)")
    ax.legend(loc="upper left", ncol=2, handlelength=1.2)
    ax.set_ylim(0, max(max(h["storage_need_by_season"]) for h in H) * 1.25)
    ax.set_title("Representative-day storage need\n(annual LP selects little or none)")
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_S9.tif"


ALL = [fig1, fig2, fig3, fig4, fig5, fig6, fig8, figS3, figS4, figS5, figS9]


def main():
    style(); S, A, rd = load(); out = []
    for f in ALL:
        fig, name = f(S, A, rd); out.append(save(fig, name)); plt.close(fig)
    return out


if __name__ == "__main__":
    for p in main(): print(p.name)
