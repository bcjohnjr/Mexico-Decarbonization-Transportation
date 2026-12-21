"""MX V2.2 Figures 5-7 and Supplementary Fig. 15.

    python mx2_fig_sweet.py   -> MX24_Figure_5.tif (diesel and jet against 2026 prices), MX24_Figure_S19.tif (sweet spots),
                                 MX24_Figure_7.tif (prospective emissions), MX24_Figure_S15.tif (desert reclamation screen)
Reads MX24_SweetSpot.json, MX24_Desert.json and the mx24_sweet_*.csv files. Labels sit beside marks, never on them."""
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from mx1_figures import OKABE, save, style, letter
from mx2_figures import MODELS, ML, MC, MH, SH

OUT = Path(__file__).resolve().parent
GREY = OKABE["grey"]


def rows(name): return [{k: (float(v) if k not in ("supply", "model", "case", "crop") else v) for k, v in r.items()}
                        for r in csv.DictReader(open(OUT / name))]


def knee(front):
    """Last point before each extra kg of pyrolysis hydrogen saves only the plateau amount (high-value carbon markets full)."""
    plateau = front[-1]["marginal_saving_usd_kg"]; k = front[0]
    for r in front[1:]:
        if r["marginal_saving_usd_kg"] > 1.05 * plateau: k = r
    return k


# ------------------------------------------------------------------------------- Figure 5: diesel and jet against 2026 prices
def fig5():
    J = json.loads((OUT / "MX24_SweetSpot.json").read_text()); D = J["diesel"]; C = J["comparators_2026"]
    fc = {r["model"]: r for r in J["fuel_costs"]}
    fig = plt.figure(figsize=(7.2, 6.6)); gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.05], hspace=0.7, wspace=0.75)
    # a: diesel (MXN per litre); MX V2.2: marginal cost, then delivered with logistics and station margin (low-central-high)
    ax = fig.add_subplot(gs[0, 0]); r = D["rows"]; sub = r[2]; R = {x["item"]: x for x in r}
    dl = [R[f"Renewable substitute delivered, {m} margins, pre-tax"] for m in ("low", "central", "high")]
    dt = [R[f"Renewable substitute delivered, {m} margins, with VAT and IEPS"] for m in ("low", "central", "high")]
    items = [("Fossil diesel,\nretail Nov 2026", r[0], None, GREY, "//"), ("Fossil diesel,\nnet of VAT and IEPS", r[1], None, "#B0B0B0", "//"),
             ("Substitute, marginal\nproduction cost", sub, None, OKABE["green"], ""),
             ("Substitute delivered,\nnet of taxes", dl[1], (dl[0], dl[2]), OKABE["green"], "//"),
             ("Substitute delivered,\nsame VAT and IEPS", dt[1], (dt[0], dt[2]), OKABE["green"], "..")]
    y = np.arange(len(items))[::-1]
    ax.barh(y, [i[1]["mxn_l"] for i in items], color=[i[3] for i in items], hatch=[i[4] for i in items], edgecolor="white", height=0.62)
    for yy, i in zip(y, items):
        if i[2]: ax.errorbar(i[1]["mxn_l"], yy, xerr=[[i[1]["mxn_l"] - i[2][0]["mxn_l"]], [i[2][1]["mxn_l"] - i[1]["mxn_l"]]],
                             color="black", lw=0.8, capsize=2)
    ax.set_yticks(y); ax.set_yticklabels([f"{i[0]}\n({i[1]['mxn_l']:.2f}; {100 * i[1]['rel_retail']:.0f}% of retail)" for i in items], fontsize=6.2)
    ax.set_xlabel("Pesos per litre"); ax.set_xlim(0, dt[2]["mxn_l"] * 1.05)
    ax.axvline(r[0]["mxn_l"], color=GREY, lw=0.7, ls=":")
    ax.set_title(f"Delivered substitute: {dl[0]['mxn_l']:.1f}-{dl[2]['mxn_l']:.1f} pesos\nbefore tax vs {r[1]['mxn_l']:.1f} for fossil diesel", fontsize=8)
    letter(ax, "a", dx=-0.9)
    # b: petroleum spending by fuel in the central counterfactual
    ax = fig.add_subplot(gs[0, 1]); sp = D["petroleum_spend_bn"]; lab = dict(gasoline="Gasoline", diesel="Diesel", jet="Jet fuel",
                                                                                lpg="LPG", fueloil="Fuel oil", gas="Natural gas")
    ks = sorted(sp, key=sp.get); y = np.arange(len(ks))
    ax.barh(y, [sp[k] for k in ks], color=[OKABE["vermilion"] if k == "diesel" else "#B0B0B0" for k in ks], edgecolor="white", height=0.62)
    tot = sum(sp.values())
    ax.set_yticks(y); ax.set_yticklabels([f"{lab[k]} ({100 * sp[k] / tot:.0f}%)" for k in ks], fontsize=6.5)
    ax.set_xlabel("Petroleum spending, central case\n(USD billion/yr, 2050 demand)")
    ax.set_title(f"Diesel is {100 * D['diesel_share_of_spend']:.0f}% of a USD {tot:.0f} bn bill", fontsize=8)
    letter(ax, "b", dx=-0.55)
    # c: jet fuel (USD per litre) by model against 2025 and 2026 prices and SAF
    ax = fig.add_subplot(gs[1, :])
    items = [(f"Renewable jet, {SH[k]}", fc[k]["renewable_jet_usd_l"], MC[k], MH[k]) for k in MODELS]
    items += [("Fossil jet, 2025 average", C["jet_2025_usd_l"], GREY, "//"), ("Fossil jet, 2026 average", C["jet_2026_usd_l"], GREY, "//"),
              ("Sustainable aviation fuel, 2026", C["saf_2026_usd_l"], "#B0B0B0", "xx")]
    y = np.arange(len(items))[::-1]
    ax.barh(y, [i[1] for i in items], color=[i[2] for i in items], hatch=[i[3] for i in items], edgecolor="white", height=0.62)
    ax.set_yticks(y); ax.set_yticklabels([f"{i[0]} ({i[1]:.2f})" for i in items], fontsize=6.5)
    ax.set_xlabel("USD per litre"); ax.set_xlim(0, max(i[1] for i in items) * 1.06)
    ax.set_title("Renewable jet costs more than 2026 fossil jet but half as much as SAF", fontsize=8)
    letter(ax, "c", dx=-0.32)
    return fig, "MX24_Figure_5.tif"


# ------------------------------------------------------------------------------- Figure 6: sweet spots
def fig6():
    J = json.loads((OUT / "MX24_SweetSpot.json").read_text())
    fig = plt.figure(figsize=(7.2, 7.4)); gs = fig.add_gridspec(2, 2, hspace=0.55, wspace=0.34, bottom=0.2)
    fr = J["pyrolysis_frontier"]; kn = knee(fr); g = [r["gas_bcfd"] for r in fr]
    ax = fig.add_subplot(gs[0, 0])
    ax.plot(g, [r["saving_vs_cp_bn"] for r in fr], color=MC["SDG"], marker="s", ms=3, lw=1.2)
    ax.axvline(kn["gas_bcfd"], color="k", ls=":", lw=0.8)
    ax.set_xlabel("Domestic shale gas for pyrolysis (bcf/day)"); ax.set_ylabel("SDG saving vs CP (USD billion/yr)")
    ax.set_ylim(0, max(r["saving_vs_cp_bn"] for r in fr) * 1.12)
    ax.set_title(f"Sweet spot near {kn['gas_bcfd']:.2f} bcf/day (dotted)", fontsize=8); letter(ax, "a")
    ax = fig.add_subplot(gs[0, 1])
    ax.plot(g, [r["emissions_mt"] for r in fr], color=MC["SDG"], marker="s", ms=3, lw=1.2)
    ax.axhline(J["cp_with_solar_heat"]["emissions_mt"], color=MC["CP"], ls="--", lw=0.9)
    ax.axvline(kn["gas_bcfd"], color="k", ls=":", lw=0.8)
    ax.set_xlabel("Domestic shale gas for pyrolysis (bcf/day)"); ax.set_ylabel("Transport emissions (Mt CO$_2$e/yr)")
    lo = J["cp_with_solar_heat"]["emissions_mt"]; hi = max(r["emissions_mt"] for r in fr); ax.set_ylim(lo - 0.8, hi + 0.8)
    ax.legend(handles=[Line2D([], [], color=MC["SDG"], marker="s", ms=3, label="SDG, 2.3% leakage"),
                       Line2D([], [], color=MC["CP"], ls="--", label="CP with solar heat, no gas")], loc="upper left", fontsize=6.5)
    ax.set_title("Emissions rise with gas use", fontsize=8); letter(ax, "b")
    fg = rows("mx24_sweet_fusion.csv"); ax = fig.add_subplot(gs[1, 0])
    lco = sorted({r["fusion_lcoe"] for r in fg}); cmap = plt.get_cmap("viridis")
    for i, l in enumerate(lco):
        rr = [r for r in fg if r["fusion_lcoe"] == l]
        ax.plot([100 * r["share"] for r in rr], [r["change_vs_cp_bn"] for r in rr], color=cmap(0.85 * i / (len(lco) - 1)),
                marker="o", ms=2.5, lw=1.1, label=f"USD {l:g}/MWh")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xlabel("Fusion share of generation (%)"); ax.set_ylabel("Cost minus CP (USD billion/yr)")
    ax.legend(fontsize=6, ncol=2, loc="upper left", title="Fusion cost", title_fontsize=6.5)
    ax.set_ylim(min(r["change_vs_cp_bn"] for r in fg) - 0.6, max(r["change_vs_cp_bn"] for r in fg) * 1.7)
    ax.set_title("Fusion pays only below about USD 65/MWh", fontsize=8); letter(ax, "c")
    sg = rows("mx24_sweet_sargassum.csv"); ax = fig.add_subplot(gs[1, 1]); S = J["sargassum"]
    for sup, ls, lab in (("Mexico2026", ":", f"Collected in 2026 ({S['collected_2026_mt_dry']:.3f} Mt dry)"),
                         ("Mexico", "-", "Mexican beaches scaled up (0.10 Mt dry)"), ("Caribbean", "--", "Wider Caribbean, shipped (0.50 Mt dry)")):
        rr = [r for r in sg if r["supply"] == sup and r["model"] == "CP" and r["gate_fee_usd_t_wet"] > 0]
        ax.plot([r["gate_fee_usd_t_wet"] for r in rr], [-r["change_vs_central_bn"] for r in rr], color=OKABE["vermilion"], ls=ls, lw=1.2, label=lab)
    be = S["breakeven"]["Mexico_CP"]["first_used_usd_t_wet"]
    ax.axvspan(*S["hotel_usd_t_wet"], color="#FCE4D6", zorder=0, label="Hotel clean-up cost range")
    ax.axvline(be, color="k", ls=":", lw=0.8, label=f"Break-even gate fee, USD {be:.0f}/t")
    ax.axvline(S["qroo_2026_all_usd_t_wet"], color=GREY, ls="-.", lw=0.8, label=f"Quintana Roo 2026 clean-up spend, all payers (USD {S['qroo_2026_all_usd_t_wet']:,.0f}/t)")
    ax.set_xscale("log"); ax.set_xlim(10, 2000); ax.set_yscale("symlog", linthresh=0.01); ax.set_ylim(0, 6)
    ax.set_xlabel("Gate fee paid to the processor (USD per wet tonne)"); ax.set_ylabel("Saving in system cost (USD billion/yr)")
    ax.legend(fontsize=6, loc="upper left", bbox_to_anchor=(-0.15, -0.2), ncol=1)
    ax.set_title(f"Beach Sargassum enters at a gate fee of USD {be:.0f}/t", fontsize=8); letter(ax, "d")
    return fig, "MX24_Figure_S19.tif"


# ------------------------------------------------------------------------------- Figure 7: prospective emissions
def fig7():
    J = json.loads((OUT / "MX24_SweetSpot.json").read_text()); P = J["prospective_emissions"]
    cases = [("present", "Present\nsupply chains"), ("partial", "Partly\ndecarbonized"), ("deep", "Deeply\ndecarbonized")]
    comp = [("electricity", "Electricity and heat plants (life cycle)", OKABE["sky"], ""),
            ("liquids", "Liquid-fuel routes", OKABE["green"], "//"), ("pyrolysis_h2", "Shale-gas methane for pyrolysis", OKABE["orange"], ".."),
            ("residual_gas", "Residual pipeline gas", "#B0B0B0", "")]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 4.4), gridspec_kw=dict(width_ratios=[1.75, 1], wspace=0.30))
    ax = axs[0]; w = 0.26; x = np.arange(len(MODELS))
    for j, (c, cl) in enumerate(cases):
        bottom = np.zeros(len(MODELS))
        for key, lab, col, h in comp:
            v = np.array([next(r[key] for r in P if r["model"] == k and r["case"] == c) for k in MODELS])
            ax.bar(x + (j - 1) * w, v, w * 0.92, bottom=bottom, color=col, hatch=h, edgecolor="white", linewidth=0.3,
                   alpha=1.0 - 0.28 * j, label=lab if j == 0 else None)
            bottom += v
    ax.set_xticks(x); ax.set_xticklabels([f"{SH[k]}\nP  Pa  D" for k in MODELS], fontsize=7)
    ax.set_ylabel("Transport emissions (Mt CO$_2$e/yr)")
    ax.set_title(f"Deep supply-chain decarbonization cuts every model to "
                 f"{min(r['total'] for r in P if r['case'] == 'deep' and r['model'] in MODELS):.0f}-"
                 f"{max(r['total'] for r in P if r['case'] == 'deep' and r['model'] in MODELS):.0f} Mt", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.17), ncol=1, fontsize=6.5)
    letter(ax, "a")
    ax = axs[1]; ks = ["SDG", "HTG"]; book = [("total", "Carbon stored", ""), ("total_with_eol_carbon", "End-of-life oxidation", "//"),
                                               ("total_all_carbon_oxidized", "All carbon oxidized", "xx")]
    xx = np.arange(len(cases)); w2 = 0.13
    for i, k in enumerate(ks):
        for j, (key, lab, h) in enumerate(book):
            v = [next(r[key] for r in P if r["model"] == k and r["case"] == c) for c, _ in cases]
            ax.bar(xx + (i * 3 + j - 2.5) * w2, v, w2 * 0.92, color=MC[k], hatch=h, edgecolor="white", linewidth=0.3)
    cp = [next(r["total"] for r in P if r["model"] == "CP" and r["case"] == c) for c, _ in cases]
    ax.plot(xx, cp, color=MC["CP"], marker="o", ls="--", lw=1.0, ms=3.5)
    ax.set_xticks(xx); ax.set_xticklabels(["Present", "Partial", "Deep"], fontsize=7); ax.set_ylabel("Mt CO$_2$e/yr")
    ax.set_title("Pyrolysis carbon: storage decides", fontsize=8)
    ax.legend(handles=[Patch(fc=MC["SDG"], label="SDG"), Patch(fc=MC["HTG"], label="HTG")] +
                      [Patch(fc="white", ec="k", hatch=h, label=lab) for _, lab, h in book] +
                      [Line2D([], [], color=MC["CP"], marker="o", ls="--", label="CP (no pyrolysis carbon)")],
              loc="upper left", bbox_to_anchor=(-0.1, -0.12), ncol=2, fontsize=6)
    letter(ax, "b")
    return fig, "MX24_Figure_7.tif"


# ------------------------------------------------------------------------------- Supplementary Fig. 15: desert reclamation
def figS15():
    Dj = json.loads((OUT / "MX24_Desert.json").read_text()); w = {r["model"]: r for r in Dj["water"]}["CP"]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.3), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.85))
    ax = axs[0]
    tech = [("Reverse osmosis", w["ro_usd_m3"], OKABE["blue"]), ("MED, HTGR condenser heat", w["med_htgr_reject_usd_m3"], OKABE["vermilion"]),
            ("MED, solar heat (low cost)", w["med_solar_heat_low_usd_m3"], "#F0B400"), ("MED, solar heat (central)", w["med_solar_heat_usd_m3"], "#9A7B00")]
    crops = sorted(Dj["crops"], key=lambda r: r["affordable_water_usd_m3"])
    y = np.arange(len(crops))
    ax.barh(y, [max(r["affordable_water_usd_m3"], 0.0) for r in crops], color="#B0B0B0", edgecolor="white", height=0.6)
    for nm, v, c in tech: ax.axvline(v, color=c, lw=1.4, ls="-" if nm.startswith("Reverse") else "--")
    ax.set_yticks(y); ax.set_yticklabels([f"{r['crop']} ({r['affordable_water_usd_m3']:.2f})" for r in crops], fontsize=6.5)
    ax.set_xlabel("Water price the crop can pay (USD/m$^3$)")
    ax.legend(handles=[Line2D([], [], color=c, ls="-" if n.startswith("Reverse") else "--", label=f"{n}: USD {v:.2f}/m$^3$") for n, v, c in tech],
              loc="upper left", bbox_to_anchor=(-0.9, -0.2), ncol=2, fontsize=6)
    ax.set_title("Only high-value crops can pay for seawater", fontsize=8); letter(ax, "a", dx=-0.95)
    ax = axs[1]; S = Dj["soil"]
    labs = [("htl_char_mt", "HTL char"), ("pyro_carbon_mt", "Pyrolysis carbon")]
    ks = ["CP", "SDG", "HTG"]; x = np.arange(len(ks)); bw = 0.36
    for j, (key, lab) in enumerate(labs):
        ax.bar(x + (j - 0.5) * bw, [S[k][key] for k in ks], bw * 0.92, color=[MC[k] for k in ks], hatch="" if j == 0 else "xx",
               edgecolor="white", linewidth=0.3)
    ax.set_xticks(x); ax.set_xticklabels(ks); ax.set_ylabel("Solid carbon products (Mt/yr)")
    a1 = S["SDG"]["char_area_kha"]; a2 = S["SDG"]["carbon_area_kha"]
    ax.set_title(f"Enough to amend ~{a1:.0f} + {a2:.0f} thousand ha/yr", fontsize=8)
    ax.legend(handles=[Patch(fc="white", ec="k", label="HTL char (30 t/ha)"), Patch(fc="white", ec="k", hatch="xx", label="Pyrolysis carbon (50 t/ha)")],
              loc="upper left", bbox_to_anchor=(0.0, -0.12), fontsize=6)
    letter(ax, "b")
    return fig, "MX24_Figure_S15.tif"


def main():
    style(); out = []
    for f in (fig5, fig6, fig7, figS15):
        fig, name = f(); out.append(save(fig, name)); plt.close(fig)
    return out


if __name__ == "__main__":
    for p in main(): print(p.name)
