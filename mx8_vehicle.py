"""MX V3.0: battery-car ownership cost built from prices, and what it does to the cost of each pathway.

    python mx8_vehicle.py -> MX31_Vehicles.json, mx31_vehicle_prices.csv, mx31_vehicle_cases.csv, MX31_Figure_S24.tif

The model has always taken one assumed number for what a battery car costs to own against a petrol car, energy apart: US$100 a year
more (reference) or US$250 less (target). Here the number is built from 2026 list prices: (battery price - petrol price) annualized over
15 years at 7%, less the maintenance saving. Home and public charging are already in the model's electricity cost. Prices are net of VAT,
as petroleum is. Three price levels:
  china    the price in China, brought in without duty (US$1,500 of freight and homologation, 10% importer margin)
  local    built in Mexico at 1.2 times the Chinese factory price (no freight), same margin
  showroom the Mexican list price of late 2026, which carries a 50% duty on Chinese cars
The small-car result stands for the whole fleet in the pathway costs. Small SUVs give a larger advantage at the low prices, but their
petrol rivals are better equipped, so that result is reported and not used. Ownership cost does not change the LP solution.
"""
import csv, json
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mx1_inputs as I, mx1_model as M
from mx1_figures import OKABE, save, style, letter

OUT = Path(__file__).resolve().parent; V = I.VEHICLE_PRICE; FX = I.FX_MXN_USD


def prices(seg):
    s = V["segments"][seg]; ex = s["china_cny"] / (1 + V["vat_china"]) / I.CNY_USD; pet = sum(s["petrol"].values()) / len(s["petrol"]) / (1 + V["vat_mexico"]) / FX
    return dict(petrol=pet, china=(ex + V["ship_usd"]) * (1 + V["margin"]), local=ex * V["local_cost_ratio"] * (1 + V["margin"]),
                showroom=s["mexico_mxn"] / (1 + V["vat_mexico"]) / FX, china_list_usd=s["china_cny"] / I.CNY_USD, mexico_list_usd=s["mexico_mxn"] / FX)


def ownership(seg, case):
    """USD per vehicle-year against a petrol car, energy and charging apart."""
    p = prices(seg)
    return (p[case] - p["petrol"]) * M.crf(V["rate"], V["life_yr"]) - V["km_yr"] * V["maint_saving_usd_km"] * V["maint_mexico"]


def main():
    C = json.loads((OUT / "MX31_Compare.json").read_text())["mexico"]; pet = C["petroleum_bn"]; bev = C["ownership"]["bev_m"]
    T, R = I.BEV_DIFF["target"], I.BEV_DIFF["reference"]
    own = {seg: {c: ownership(seg, c) for c in ("china", "local", "showroom")} for seg in V["segments"]}
    levels = dict(china=own["small"]["china"], local=own["small"]["local"], target=T, reference=R, showroom=own["small"]["showroom"])
    en = dict(target={k: v - bev * T / 1e3 for k, v in C["closed_bn"].items()}, reference={k: v - bev * R / 1e3 for k, v in C["reference_closed_bn"].items()})
    cases = []
    for e, d in en.items():
        for name, u in levels.items():
            c = [min(d.values()) + bev * u / 1e3, max(d.values()) + bev * u / 1e3]
            cases.append(dict(energy=e, cars=name, usd_per_vehicle_year=u, cost_lo_bn=c[0], cost_hi_bn=c[1],
                              **{f"pct_{q}_{n}": 100 * (x - pet[q]) / pet[q] for q in ("0.7x", "avg2025", "nov2026") for n, x in zip(("lo", "hi"), c)}))
    crf = M.crf(V["rate"], V["life_yr"])
    js = dict(version="MX V3.1", prices_usd={s: prices(s) for s in V["segments"]}, ownership_usd_yr=own, levels=levels, cases=cases,
              maintenance_saving_usd_yr=V["km_yr"] * V["maint_saving_usd_km"] * V["maint_mexico"], bev_m=bev,
              showroom_minus_china_bn=(levels["showroom"] - levels["china"]) * bev / 1e3,
              target_equals_price_gap_usd=(T + V["km_yr"] * V["maint_saving_usd_km"] * V["maint_mexico"]) / crf,
              replacement_m_yr=bev / V["life_yr"], production_2025_m=I.MX_AUTO["production_2025"] / 1e6, sales_2025_m=I.MX_AUTO["sales_2025"] / 1e6)
    (OUT / "MX31_Vehicles.json").write_text(json.dumps(js, indent=1))
    with open(OUT / "mx31_vehicle_cases.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cases[0])); w.writeheader(); w.writerows(cases)
    with open(OUT / "mx31_vehicle_prices.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["segment", "item", "usd_net_of_vat", "ownership_usd_yr"])
        for s in V["segments"]:
            for c in ("petrol", "china", "local", "showroom"): w.writerow([s, c, f"{prices(s)[c]:.0f}", "" if c == "petrol" else f"{own[s][c]:.0f}"])
    fig_s24(js, pet); return js


def fig_s24(js, pet):
    style(); fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw=dict(width_ratios=[1, 1.35], wspace=0.62))
    ax = axs[0]; p = js["prices_usd"]["small"]
    it = [("petrol", "Petrol car", "#8C8C8C", ""), ("china", "Electric, Chinese\nprice, no duty", OKABE["green"], "//"),
          ("local", "Electric, built\nin Mexico", OKABE["sky"], ".."), ("showroom", "Electric, Mexican\nshowroom, 50% duty", OKABE["vermilion"], "xx")]
    for i, (k, lab, c, h) in enumerate(it): ax.barh(i, p[k] / 1e3, 0.62, color=c, hatch=h, edgecolor="white", linewidth=0.3)
    ax.set_yticks(range(4)); ax.set_yticklabels([x[1] for x in it], fontsize=7); ax.invert_yaxis()
    ax.set_xlabel("Price net of VAT (thousand USD)"); ax.set_title("Small cars, late 2026", fontsize=8); letter(ax, "a")
    ax = axs[1]; order = [("china", "Chinese price, no duty"), ("local", "Built in Mexico"), ("target", "Model target"), ("reference", "Model reference"), ("showroom", "Mexican showroom,\n50% duty")]
    for j, (e, col, m) in enumerate((("target", OKABE["blue"], "o"), ("reference", OKABE["orange"], "s"))):
        for i, (k, _) in enumerate(order):
            r = next(q for q in js["cases"] if q["energy"] == e and q["cars"] == k); y = i + (j - 0.5) * 0.3
            ax.plot([r["cost_lo_bn"], r["cost_hi_bn"]], [y, y], color=col, lw=2.2, marker=m, ms=4, label=f"Energy at {e} cost" if i == 0 else None)
    for q, ls, lab in (("0.7x", ":", "Petroleum, 0.7x Nov 2026"), ("avg2025", "--", "Petroleum, 2025"), ("nov2026", "-", "Petroleum, Nov 2026")):
        ax.axvline(pet[q], color="#555555", ls=ls, lw=0.9, label=lab, zorder=0)
    ax.set_yticks(range(5)); ax.set_yticklabels([f"{b}\n({js['levels'][a]:+.0f} USD/yr)" for a, b in order], fontsize=7); ax.invert_yaxis()
    ax.set_xlabel("Cost of the six pathways (USD billion/yr)"); ax.set_title("What cars cost to own sets the saving", fontsize=8)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.45, -0.2), ncol=2, fontsize=6.5); letter(ax, "b")
    save(fig, "MX31_Figure_S24.tif")


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
