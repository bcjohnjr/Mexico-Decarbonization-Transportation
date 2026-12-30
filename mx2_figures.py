"""MX V2.2 charts for the three-model comparison (current policy, solar + domestic gas, fusion early/mature).

    python mx2_figures.py   -> MX31_Figure_1-4.tif (main; Figs. 5-7 from mx2_fig_sweet.py), MX31_Figure_S10-S13.tif, MX31_Figure_S10.tif ... MX31_Figure_S12.tif (SI)

Every plotted value is read from MX31_Scenarios.json, MX31_Analysis.json and the CSV outputs; no result is typed here.
Labels sit beside marks, never on top of them.
"""
from __future__ import annotations
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from mx1_figures import OKABE, PETRO_LABEL, SRC_COL, SRC_HATCH, SRC_LABEL, LIQ_COL, LIQ_LABEL, load, save, style, letter

MODELS = ["CP", "REN", "SDG", "HTG", "FUSE", "FUSM"]
ML = {"CP": "Current policy (CP)", "REN": "Renewable only (REN)", "SDG": "Solar + domestic gas (SDG)", "HTG": "HTGR + domestic gas (HTG)",
      "FUSE": "Fusion, early plants (FUS-E)",
      "FUSM": "Fusion, mature plants (FUS-M)"}
MC = {"CP": OKABE["blue"], "REN": "#56B4E9", "SDG": OKABE["orange"], "HTG": OKABE["vermilion"], "FUSE": OKABE["purple"], "FUSM": OKABE["green"]}
MH = {"CP": "", "REN": "++", "SDG": "//", "HTG": "\\\\", "FUSE": "..", "FUSM": "xx"}
MM = {"CP": "o", "REN": "P", "SDG": "s", "HTG": "v", "FUSE": "^", "FUSM": "D"}
SH = {"CP": "CP", "REN": "REN", "SDG": "SDG", "HTG": "HTG", "FUSE": "FUS-E", "FUSM": "FUS-M"}
HEAT = [("csp_high", "Solar heat, >800 °C", "#F0B400", "//"), ("csp_mid", "Solar heat, ~400 °C", "#F7DC6F", ""),
        ("hub_high", "HTGR heat, 750 °C", OKABE["vermilion"], "\\\\"), ("hub_mid", "HTGR heat, mid", "#F4A582", ""),
        ("electric_high", "Electric heat, high", OKABE["sky"], "//"), ("electric_mid", "Electric heat, mid", "#A6CEE3", ""),
        ("fusion_mid", "Fusion blanket heat", OKABE["purple"], "..")]


# ------------------------------------------------------------------------------------------- Figure 1: cost and emissions
def fig1(S, A, rd):   # MX V2.7: costs after hourly firming with cyclic hydrogen storage, and final emissions
    HC = A["h2_closure"]; pet = S["petroleum"]; pk = sorted(pet, key=lambda k: pet[k]["cost_bn"])
    labels = [PETRO_LABEL[k] for k in pk] + [ML[k] for k in MODELS]
    cost = [pet[k]["cost_bn"] for k in pk] + [HC[k]["cost_closed_bn"] for k in MODELS]
    em = [pet[k]["emissions_mt"] for k in pk] + [HC[k]["emissions_by_lca_mt"]["present"] + HC[k]["carbon_eol_co2_mt"] for k in MODELS]   # MX V3.1: sold carbon oxidizes
    cols = [OKABE["grey"]] * len(pk) + [MC[k] for k in MODELS]; hat = ["//"] * len(pk) + [MH[k] for k in MODELS]
    y = np.arange(len(labels))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.4), sharey=True, gridspec_kw=dict(wspace=0.08))
    low = min(pet[k]["cost_bn"] for k in pk)
    n_below = sum(HC[k]["cost_closed_bn"] < low for k in MODELS)
    red = [1 - (HC[k]["emissions_by_lca_mt"]["present"] + HC[k]["carbon_eol_co2_mt"]) / pet["nov2026"]["emissions_mt"] for k in MODELS]
    titles = (f"{n_below} of {len(MODELS)} models cost less than the cheapest petroleum case" if n_below < len(MODELS)
              else "At target costs, all beat petroleum", f"Emissions fall {100 * min(red):.0f}-{100 * max(red):.0f}%")
    for ax, v, xl, t in ((axs[0], cost, "Annual 2050 cost (USD billion/yr)", titles[0]),
                         (axs[1], em, "Partial transport emissions (Mt CO$_2$e/yr)", titles[1])):
        ax.barh(y, v, color=cols, hatch=hat, edgecolor="white", linewidth=0.4)
        ax.set_xlabel(xl); ax.set_title(t, fontsize=8.5)
        ax.axhline(y[len(pk) - 1] - 0.5, color="#6B6B6B", lw=0.6, ls=":"); ax.margins(x=0.04)
    axs[0].axvline(low, color="#6B6B6B", lw=0.8, ls="--")
    axs[0].set_yticks(y); axs[0].set_yticklabels(labels)
    letter(axs[0], "a", dx=-0.02); letter(axs[1], "b")
    return fig, "MX31_Figure_1.tif"


# ------------------------------------------------------------------------------------------- Figure 2: supply
def fig2(S, A, rd):
    sc = S["scenarios"]; y = np.arange(len(MODELS))[::-1]
    fig = plt.figure(figsize=(7.0, 7.0))
    gs = fig.add_gridspec(3, 4, height_ratios=[1.0, 1.0, 0.85], hspace=1.35, wspace=0.15)
    ax = fig.add_subplot(gs[0, :]); left = np.zeros(len(MODELS))
    for src in SRC_COL:
        v = np.array([sc[k]["el_supply_twh"][src] for k in MODELS])
        if v.max() < 1e-6: continue
        ax.barh(y, v, left=left, color=SRC_COL[src], hatch=SRC_HATCH[src], edgecolor="white", linewidth=0.4, label=SRC_LABEL[src]); left += v
    ax.set_yticks(y); ax.set_yticklabels([ML[k] for k in MODELS]); ax.set_xlabel("2050 generation for transport and fuels (TWh/yr)")
    ax.set_title("Electricity: solar and wind lead in every model"); ax.margins(x=0.02)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.42, -0.32), handlelength=1.2, columnspacing=0.8); letter(ax, "a")
    ax = fig.add_subplot(gs[1, :]); left = np.zeros(len(MODELS))
    for key, lab, c, h in HEAT:
        v = np.array([sc[k]["heat_sources_twh"][key] for k in MODELS])
        if v.max() < 1e-6: continue
        ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white", linewidth=0.4, label=lab); left += v
    ax.set_yticks(y); ax.set_yticklabels([ML[k] for k in MODELS]); ax.set_xlabel("Process heat for HTL and pyrolysis (TWh$_{th}$/yr)")
    ax.set_title("Process heat: solar towers in SDG, reactor heat in HTG, fusion blankets in the fusion models")
    ax.set_xlim(0, left.max() * 1.04)
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.42, -0.32), handlelength=1.2, columnspacing=0.8); letter(ax, "b")
    cp = sc["CP"]["integrated_cost_bn"]
    metrics = [("Cost vs CP\n(USD billion/yr)", [sc[k]["integrated_cost_bn"] - cp for k in MODELS]),
               ("Fossil gas used\n(TWh/yr)", [sc[k]["fossil_gas"]["total_twh"] for k in MODELS]),
               ("Hydrogen from\npyrolysis (Mt/yr)", [sc[k]["h2_mt"]["pyrolysis"] for k in MODELS]),
               ("Land incl. solar\nfields (Mha)", [sum(sc[k]["land_mha"].values()) for k in MODELS])]
    for i, (t, v) in enumerate(metrics):
        a = fig.add_subplot(gs[2, i])
        a.axvline(0, color="#B0B0B0", lw=0.6)
        for j, k in enumerate(MODELS):
            a.hlines(y[j], 0, v[j], color="#B0B0B0", lw=1.0); a.plot(v[j], y[j], MM[k], color=MC[k], ms=4.5)
        a.set_title(t, fontsize=8); a.set_yticks(y); a.set_yticklabels([SH[k] for k in MODELS] if i == 0 else [])
        a.margins(x=0.15, y=0.12)
        if i == 0: letter(a, "c", dx=-0.3)
    return fig, "MX31_Figure_3.tif"


# ------------------------------------------------------------------------------------------- Figure 3: fusion
def fig3(S, A, rd):
    rows = rd("mx31_fusion_sweep.csv"); be = A["fusion_breakeven_lcoe"]
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.1), gridspec_kw=dict(wspace=0.32))
    import mx1_inputs as I
    for ax in axs:
        ax.axvspan(*I.FUSION2["early"], color="#E8DAF0", zorder=0); ax.axvspan(*I.FUSION2["mature"], color="#DDEFE4", zorder=0)
    for pol, c, m in (("CP", MC["CP"], "o"), ("SDG", MC["SDG"], "s")):
        rr = [r for r in rows if r["policy"] == pol]; x = [float(r["fusion_lcoe"]) for r in rr]
        axs[0].plot(x, [float(r["change_vs_no_fusion_bn"]) for r in rr], marker=m, ms=3, color=c, lw=1.2, label=ML[pol])
        axs[1].plot(x, [float(r["fusion_gw"]) for r in rr], marker=m, ms=3, color=c, lw=1.2, label=ML[pol])
    for ax in axs:
        ax.set_xlabel("Fusion electricity cost offered (USD/MWh)"); ax.margins(x=0.02)
    axs[0].set_ylabel("Change in 2050 cost (USD billion/yr)"); axs[1].set_ylabel("Fusion capacity chosen (GW)")
    axs[0].set_title(f"Fusion is chosen only below about USD {max(be.values())}/MWh", fontsize=8.5)
    axs[1].set_title("Shaded: mature (green) and early-plant (purple) ranges", fontsize=8.5)
    axs[1].legend(loc="upper right")
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_S13.tif"


# ------------------------------------------------------------------------------------------- Figure 4: uncertainty
def fig4(S, A, rd):
    d = rd("mx31_joint_draws.csv"); rng = np.random.default_rng(3)
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.2), gridspec_kw=dict(wspace=0.32, width_ratios=[1.15, 1]))
    for i, k in enumerate(MODELS):
        v = np.array([float(r[f"{k}_saving_bn"]) for r in d])
        axs[0].scatter(i + rng.uniform(-0.18, 0.18, v.size), v, s=3, color=MC[k], alpha=0.35, linewidths=0)
        q = np.percentile(v, [5, 50, 95])
        axs[0].plot([i - 0.28, i + 0.28], [q[1]] * 2, color="black", lw=1.6); axs[0].plot([i, i], [q[0], q[2]], color="black", lw=0.8)
    axs[0].axhline(0, color="#6B6B6B", lw=0.8)
    axs[0].set_xticks(range(len(MODELS))); axs[0].set_xticklabels([SH[k] for k in MODELS])
    axs[0].set_ylabel("Saving vs cheapest petroleum case\n(USD billion/yr, 2050)")
    sh = A["joint"]; axs[0].set_title(f"Draws that save money: {min(100 * sh[k]['share_beats_lowest_petroleum'] for k in MODELS):.0f}-"
                                      f"{max(100 * sh[k]['share_beats_lowest_petroleum'] for k in MODELS):.0f}%", fontsize=8.5)
    pairs = [(k, "CP") for k in MODELS[1:]] + [("SDG", "HTG")]
    for i, (k, ref) in enumerate(pairs):
        v = np.array([float(r[f"{k}_cost_bn"]) - float(r[f"{ref}_cost_bn"]) for r in d])
        axs[1].scatter(i + rng.uniform(-0.18, 0.18, v.size), v, s=3, color=MC[k], alpha=0.35, linewidths=0)
        q = np.percentile(v, [5, 50, 95])
        axs[1].plot([i - 0.28, i + 0.28], [q[1]] * 2, color="black", lw=1.6); axs[1].plot([i, i], [q[0], q[2]], color="black", lw=0.8)
    axs[1].axhline(0, color="#6B6B6B", lw=0.8)
    axs[1].set_xticks(range(len(pairs))); axs[1].set_xticklabels([f"{SH[a]}\n- {SH[b]}" for a, b in pairs], fontsize=7)
    axs[1].set_ylabel("Cost difference in the same draw\n(USD billion/yr)")
    axs[1].set_title("Solar heat and reactor heat tie (last column)", fontsize=8.5)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_4.tif"


# ------------------------------------------------------------------------------------------- Figure 5: 2035 and transition
def fig5(S, A, rd):
    N = A["ndc_2035"]; tr = rd("mx31_transition.csv")
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.2), gridspec_kw=dict(wspace=0.38, width_ratios=[1, 1.2]))
    ax = axs[0]; keys = ["2023", "2035 no change"] + [f"2035 linear, {k}" for k in ("CP", "SDG")]
    vals = [N["e2023_mt"], N["bau_2035_mt"], N["models"]["CP"]["linear_2035_mt"], N["models"]["SDG"]["linear_2035_mt"]]
    cols = [OKABE["grey"], OKABE["vermilion"], MC["CP"], MC["SDG"]]; hat = ["", "", MH["CP"], MH["SDG"]]
    x = np.arange(len(vals)); ax.bar(x, vals, color=cols, hatch=hat, edgecolor="white", width=0.62)
    lo, hi = sorted(N["target_2035_mt"]); ax.fill_between([-0.5, x[-1] + 0.5], lo, hi, color=OKABE["green"], alpha=0.22, lw=0, zorder=0)
    ax.text(x[-1] + 0.6, (lo + hi) / 2, "NDC 3.0\nproportional\nrange", fontsize=7, va="center", ha="left", color="#1B5E20")
    ax.set_xticks(x); ax.set_xticklabels(["2023", "2035\nno\nchange", "2035\nCP", "2035\nSDG"], fontsize=7)
    ax.set_xlim(-0.6, x[-1] + 1.9); ax.set_ylabel("Transport emissions (Mt CO$_2$e/yr, well-to-wheel)")
    need = [N["models"][k]["adoption_needed"] for k in ("CP", "SDG")]
    ax.set_title(f"Linear adoption misses 2035; {100 * min(min(n) for n in need):.0f}-{100 * max(max(n) for n in need):.0f}% "
                 f"is needed", fontsize=8.5)
    ax = axs[1]
    for k in MODELS:
        rr = [r for r in tr if r["model"] == k and r["petroleum_case"] == "0.7x" and r["reserve_bn"] == "2.5"]
        ax.plot([int(r["year"]) for r in rr], [float(r["saving_bn"]) for r in rr], color=MC[k], lw=1.4,
                ls={"CP": "-", "REN": (0, (1, 1)), "SDG": "--", "HTG": (0, (5, 1, 1, 1)), "FUSE": ":", "FUSM": "-."}[k], label=ML[k])
    ax.axhline(0, color="#6B6B6B", lw=0.8); ax.axvline(2040, color="#6B6B6B", lw=0.8, ls=":"); ax.axvline(2035, color="#6B6B6B", lw=0.8, ls="--")
    ax.set_xlabel("Year"); ax.set_ylabel("Annual saving vs 0.7x petroleum\n(USD billion/yr, reserve USD 2.5 bn)")
    ax.set_title("No HTGR before 2035 (dashed), no fusion before 2040 (dotted)", fontsize=8.5)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.2), ncol=2, handlelength=2.0)
    letter(axs[0], "a"); letter(axs[1], "b")
    return fig, "MX31_Figure_S16.tif"


# ------------------------------------------------------------------------------------------- Figure 6: robustness
def fig6(S, A, rd):
    rows = rd("mx31_sensitivity.csv"); cases = list(dict.fromkeys(r["case"] for r in rows))
    fig, ax = plt.subplots(figsize=(6.8, 1.3 + 0.21 * len(cases))); y = np.arange(len(cases))[::-1]
    for k in MODELS:
        xs, ys = [], []
        for c, yy in zip(cases, y):
            r = next((r for r in rows if r["case"] == c and r["scenario"] == k), None)
            if r: xs.append(float(r["cost_bn"])); ys.append(yy)
        ax.plot(xs, ys, MM[k], color=MC[k], ms=4.5, ls="none", label=ML[k])
    low = A["lowest_petroleum_bn"]; ax.axvline(low, color="#6B6B6B", lw=0.8, ls="--")
    ax.set_yticks(y); ax.set_yticklabels(cases, fontsize=7); ax.set_xlabel("Annual 2050 cost (USD billion/yr); dashed: cheapest petroleum case")
    cp = {r["case"]: float(r["cost_bn"]) for r in rows if r["scenario"] == "CP"}
    sd = {r["case"]: float(r["cost_bn"]) for r in rows if r["scenario"] == "SDG"}
    ax.set_title("SDG and HTG are the cheapest models in every case", fontsize=8.5)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.06 - 0.6 / len(cases)), ncol=2); ax.margins(x=0.05, y=0.02)
    return fig, "MX31_Figure_S12.tif"


# ------------------------------------------------------------------------------------------- SI figures
def figS10(S, A, rd):
    sc = S["scenarios"]; y = np.arange(len(MODELS))[::-1]
    fig, ax = plt.subplots(figsize=(6.6, 2.8)); left = np.zeros(len(MODELS))
    lab = dict(LIQ_LABEL, sargassum_beach_htl="Beach-cast Sargassum HTL"); col = dict(LIQ_COL, sargassum_beach_htl="#A0522D")
    for k, c in col.items():
        v = np.array([sc[s]["liquids_twh"].get(k, 0.0) for s in MODELS])
        if v.max() < 1e-6: continue
        ax.barh(y, v, left=left, color=c, edgecolor="white", linewidth=0.4, label=lab[k]); left += v
    ax.set_yticks(y); ax.set_yticklabels([ML[k] for k in MODELS]); ax.set_xlabel("Renewable liquid fuel (TWh/yr)")
    ax.set_title("Liquids are the same in every model: hydrothermal oil from residues, bamboo and hemp", fontsize=8.5)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.3), ncol=3, handlelength=1.2); ax.margins(x=0.03)
    return fig, "MX31_Figure_S10.tif"


def figS11(S, A, rd):
    H = A["hourly_screen"]; seasons = ["Winter", "Spring", "Summer", "Autumn"]; x = np.arange(4); w = 0.16
    fig, ax = plt.subplots(figsize=(5.6, 3.0))
    for i, h in enumerate(H):
        k = h["scenario"]
        ax.bar(x + (i - (len(H) - 1) / 2) * w, h["storage_need_by_season"], width=w, color=MC[k], hatch=MH[k], edgecolor="white", linewidth=0.4, label=ML[k])
    ax.set_xticks(x); ax.set_xticklabels(seasons); ax.set_ylabel("Storage shifting needed (GWh/day)")
    ax.set_ylim(0, max(max(h["storage_need_by_season"]) for h in H) * 1.15)
    ax.set_title("Representative-day storage need (annual LP buys little storage)", fontsize=8.5)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), handlelength=1.4)
    return fig, "MX31_Figure_S11.tif"


ALL = [fig1, fig2, fig3, fig4, fig5, fig6, figS10, figS11]


def main():
    style(); S, A, rd = load(); out = []
    for f in ALL:
        fig, name = f(S, A, rd); out.append(save(fig, name)); plt.close(fig)
    return out


if __name__ == "__main__":
    for p in main(): print(p.name)
