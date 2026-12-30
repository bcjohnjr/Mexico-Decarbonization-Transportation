"""MX V2.5 figures: regional nutrient loop for HTL feedstock.

    python mx5_fig_nutrients.py -> MX31_Figure_S22.tif (options per tonne), MX31_Figure_S23.tif (regions and policy cost)

Every plotted value is read from mx31_nutrient_options.csv, mx31_nutrients_regions.csv and mx31_nutrient_policy.csv.
No text sits on bars or lines; legends go beside or below the axes.
"""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mx1_figures import OKABE, save, style, letter, OUT
from mx2_figures import MODELS, SH
import mx1_inputs as I, mx5_nutrients as N5

OPT = [("buy", "Buy all fertilizer", OKABE["grey"], "-", "o"), ("char", "Return char only", OKABE["orange"], "--", "s"),
       ("raw", "Return char + raw aqueous phase", OKABE["purple"], ":", "^"),
       ("conc", "Return char + concentrate", OKABE["sky"], "-.", "D"),
       ("conc_acid", "Return char + acidified concentrate", OKABE["blue"], "-", "v")]
REGION_KM = {r[0]: r[4] for r in I.NUTRIENT_REGIONS}


def fig_s22(png=None):
    o = pd.read_csv(OUT / "mx31_nutrient_options.csv"); o = o[o.heat_share == 1.0]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.55))
    # Shows: Nutrient return per t of crop residue: a, cost vs haul distance by option; b, mass hauled back per t by option.
    #        Buying fertilizer is cheapest at every distance at 2026 prices; the raw aqueous phase costs most.
    # Methods:
    # 1. mx5_nutrients.option_table for tier-1 crop residue (0.68% N, 0.079% P, 0.82% K of dry matter), cascade heat for evaporation.
    # 2. Each cost includes loop costs (evaporation, acid, haul, spreading, treatment and condensate credits) and buying the nutrients not returned.
    # 3. Haul: electrified rail trunk plus 40 km by truck, loaded and unloaded twice; distances 50-1000 km.
    # 4. Panel b: tonnes moved back per t of dry feed, from the HTL stream masses (4.5 t aqueous phase, 0.54 t concentrate, 0.13 t char).
    ax = axes[0]
    for k, lab, c, ls, mk in OPT:
        d = o[o.option == k].sort_values("km")
        ax.plot(d.km, d.cost_usd_t, color=c, ls=ls, marker=mk, ms=3.5, lw=1.3, label=lab)
    ax.set_yscale("log"); ax.set_xlabel("Rail distance from hub to fields (km)")
    ax.set_ylabel("Cost per t dry residue (US$, log scale)")
    ax.set_yticks([10, 20, 50, 100, 200]); ax.set_yticklabels(["10", "20", "50", "100", "200"])
    ax.set_title("Buying fertilizer is cheapest at 2026 prices", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.2), ncol=2, fontsize=7); letter(ax, "a", dx=-0.12)
    m = N5.stream_masses(I.ROUTES["htl"]["char_t_t"])
    vals = [("Raw aqueous phase", m["ap"], OKABE["purple"]), ("Concentrate (25% solids)", m["conc"], OKABE["blue"]),
            ("Char", m["char"], OKABE["orange"])]
    ax = axes[1]; y = np.arange(len(vals))[::-1]
    ax.barh(y, [v[1] for v in vals], color=[v[2] for v in vals], height=0.55)
    ax.set_yticks(y); ax.set_yticklabels([v[0] for v in vals]); ax.set_xlabel("Tonnes hauled back per t dry feed")
    ax.set_title("Evaporating cuts the liquid hauled 8-fold", fontsize=8); letter(ax, "b", dx=-0.55)
    p = save(fig, "MX31_Figure_S22.tif")
    if png: fig.savefig(png, dpi=150, bbox_inches="tight")
    return fig


def fig_s23(model="HTG", png=None):
    g = pd.read_csv(OUT / "mx31_nutrients_regions.csv"); g = g[g.scenario == model]
    pol = pd.read_csv(OUT / "mx31_nutrient_policy.csv")
    fig, axes = plt.subplots(1, 3, figsize=(6.4, 3.3), gridspec_kw=dict(wspace=0.6, width_ratios=[1, 1, 1.15]))
    # Shows: Regional P and K loop (HTG model) and policy cost: a, P removed and how it is replaced by region; b, the same for K;
    #        c, extra cost per year of a return mandate and of a P and K price shock, by model, vs least cost.
    # Methods:
    # 1. Field and processing residues, bamboo and hemp stalk split over six farm regions by share (Sinaloa anchored on SIAP data).
    # 2. Each region's HTL feed is sent to its hub; the cheapest option (or the mandated one) sets what comes back as char or slurry.
    # 3. Pyrolysis and cellulosic routes keep the V2.4 recovery shares; the rest is bought.
    # 4. Panel c: annual model re-solved for each model with the loop forced on everywhere, and with P x3 and K x2 prices.
    regs = list(g.region); y = np.arange(len(regs))[::-1]
    parts = [("char", "Returned in char", OKABE["orange"], ""), ("slurry", "Returned in slurry", OKABE["blue"], "//"),
             ("other_routes", "Other routes", OKABE["green"], ".."), ("bought", "Bought", OKABE["grey"], "")]
    for ax, e, lab, let in ((axes[0], "p", "Phosphorus (kt P/yr)", "a"), (axes[1], "k", "Potassium (kt K/yr)", "b")):
        left = np.zeros(len(regs))
        for key, pl, c, h in parts:
            v = g[f"{key}_{e}_kt"].to_numpy(); ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white", height=0.6, label=pl); left += v
        ax.set_yticks(y); ax.set_yticklabels([f"{r}\n({int(REGION_KM[r])} km)" for r in regs] if e == "p" else [""] * len(regs))
        ax.set_xlabel(lab); letter(ax, let, dx=-0.08 if e == "k" else -0.95)
    axes[0].set_title(f"{SH[model]}: most P and K is bought back", fontsize=8)
    axes[0].legend(loc="upper left", bbox_to_anchor=(-0.95, -0.22), ncol=2, fontsize=7)
    ax = axes[2]; yy = np.arange(len(MODELS))[::-1]; h = 0.36
    lc = pol[pol.case == "least_cost"].set_index("scenario").integrated_cost_bn
    for j, (case, lab, c, hat) in enumerate((("return_mandate", "Return mandate", OKABE["blue"], ""),
                                              ("pk_price_shock", "P x3, K x2 prices", OKABE["vermilion"], "//"))):
        d = pol[pol.case == case].set_index("scenario").integrated_cost_bn
        ax.barh(yy + (0.5 - j) * h, [(d[k] - lc[k]) * 1e3 for k in MODELS], height=h, color=c, hatch=hat, edgecolor="white", label=lab)
    ax.axvline(0, color="black", lw=0.6)
    ax.set_yticks(yy); ax.set_yticklabels([SH[k] for k in MODELS]); ax.set_xlabel("Extra cost vs least cost (US$ M/yr)")
    md = pol[pol.case == "return_mandate"].set_index("scenario").integrated_cost_bn
    pct = [100 * (md[k] - lc[k]) / lc[k] for k in MODELS]
    ax.set_title(f"A return mandate adds {min(pct):.1f}-{max(pct):.1f}% to cost", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.3, -0.22), ncol=1, fontsize=7); letter(ax, "c", dx=-0.25)
    save(fig, "MX31_Figure_S23.tif")
    if png: fig.savefig(png, dpi=150, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    style()
    fig_s22(); fig_s23()
