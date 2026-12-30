"""MX V2.7: Mexico among nine national models, reference technology costs, shale-gas ratio, nutrient-loop price check, and what
the saving means for public health finance.

    python mx6_compare.py -> MX31_Compare.json, mx31_cross_country.csv, mx31_reference_costs.csv

Mexico's numbers come from this repository; the reference-technology-cost case re-runs the LP, the 16-year dispatch and the
hydrogen closure together, with battery cars at their reference ownership cost (MX V2.8; V2.7 left them at the target). Learning in the global HTGR fleet stays in that
case, so it is a reference technology-cost sensitivity, not a "no learning" one. The other eight countries are the published
results of the companion national models, each on its own cost basis (CROSS_COUNTRY in mx1_inputs.py); they are not re-run.
"""
import copy, csv, json
from pathlib import Path
import mx1_inputs as I, mx1_model as M, mx4_h2close as H4, mx5_nutrients as N5

OUT = Path(__file__).resolve().parent


def petroleum_2025(p):
    """The 2050 petroleum counterfactual priced at average-2025 pre-tax prices (USD bn/yr)."""
    R = I.RETAIL_2025; K = I.KWH_PER_L; fuel = M.petroleum_counterfactual(p, "nov2026")["fuel_twh"]
    g = ((R["magna_mxn_l"] / (1 + R["vat"])) - R["ieps_magna"]) / R["fx"]; d = ((R["diesel_mxn_l"] / (1 + R["vat"])) - R["ieps_diesel_effective"]) / R["fx"]
    pr = dict(gasoline=g / K["gasoline"], diesel=d / K["diesel"], jet=R["jet_usd_l"] / K["jet"], fueloil=I.FUELOIL_USD_L * R["other_scale"] / K["fueloil"],
              lpg=I.LPG_USD_L * R["other_scale"] / K["lpg"], gas=I.PIPE_GAS_USD_MWH / 1e3)
    return sum(fuel[k] * pr[k] for k in fuel), dict(gasoline_usd_l=g, diesel_usd_l=d)


def main():
    S = json.loads((OUT / "MX31_Scenarios.json").read_text()); A = json.loads((OUT / "MX31_Analysis.json").read_text())
    pet = {k: v["cost_bn"] for k, v in S["petroleum"].items()}
    base = M.apply_progress(M.default_params(), I.PROGRESS["target"])
    pet["avg2025"], p25 = petroleum_2025(base)
    HC = A["h2_closure"]; closed = {k: HC[k]["cost_closed_bn"] for k in M.MODELS}
    ref_base = M.apply_progress(M.default_params(), I.PROGRESS["reference"])
    ref_base["bev_diff"] = I.BEV_DIFF["reference"]                          # MX V2.8: battery cars at reference ownership cost too (V2.7 kept the target)
    _, RC = H4.run(ref_base, M.MODELS, I.SEASON_HOURLY)
    ref = {k: RC[k]["cost_closed_bn"] for k in M.MODELS}
    with open(OUT / "mx31_reference_costs.csv", "w", newline="") as f:
        keys = ["lp_annual_bn", "lp_h2_cost_bn", "lp_firming_allowance_bn", "firming_ex_fuel_bn", "h2_infra_cost_bn", "adder_closed_bn", "cost_closed_bn",
                "storage_tonnes", "batt_gwh", "overbuild", "backup_gw", "turbine_h2_mt"]
        w = csv.writer(f); w.writerow(["scenario"] + keys); w.writerows([[k] + [RC[k][a] for a in keys] for k in M.MODELS])
    # MX V2.8: energy supply and battery-car ownership at reference or target cost, separately (ownership does not change the LP)
    dv = M.vehicle_and_infra_bn(dict(base, bev_diff=I.BEV_DIFF["reference"]))["ldv"] - M.vehicle_and_infra_bn(base)["ldv"]
    combos = {"target": closed, "target energy, reference cars": {k: v + dv for k, v in closed.items()},
              "reference energy, target cars": {k: v - dv for k, v in ref.items()}, "reference": ref}
    rng = lambda d, p: [100 * (min(d.values()) - p) / p, 100 * (max(d.values()) - p) / p]
    mx = dict(closed_bn=closed, reference_closed_bn=ref, petroleum_bn=pet, prices_2025=p25,
              pct_nov2026=rng(closed, pet["nov2026"]), pct_2025=rng(closed, pet["avg2025"]), pct_low=rng(closed, pet["0.7x"]),
              pct_ref_nov2026=rng(ref, pet["nov2026"]), pct_ref_2025=rng(ref, pet["avg2025"]), pct_ref_low=rng(ref, pet["0.7x"]))
    mx["ownership"] = dict(ref_usd=I.BEV_DIFF["reference"], target_usd=I.BEV_DIFF["target"], difference_bn=dv, bev_m=M.vehicle_and_infra_bn(base)["bev_stock_m"],
                           ref_params_bev_diff=ref_base["bev_diff"])
    mx["cost_cases"] = {c: dict(cost_bn=[min(d.values()), max(d.values())], **{q: rng(d, pet[q]) for q in ("0.7x", "avg2025", "nov2026")}) for c, d in combos.items()}
    # break-even ownership cost of a battery car, final costs, against each petroleum case (USD per vehicle-year against a combustion car)
    mx["bev_breakeven"] = {q: [I.BEV_DIFF["target"] + (pet[q] - v) * 1e3 / mx["ownership"]["bev_m"] for v in (max(closed.values()), min(closed.values()))]
                           for q in ("0.7x", "avg2025", "nov2026")}
    # shale gas: resource-to-consumption ratio at the gas drawn once the turbines' hydrogen is made (closed model)
    mx["shale"] = dict(studied_tcf=I.SHALE["studied_tcf"], resource_tcf=I.SHALE["resource_tcf"],
                       **{k: dict(draw_tcf_yr=HC[k]["gas_pyrolysis_tcf_yr"], ratio_studied=I.SHALE["studied_tcf"] / HC[k]["gas_pyrolysis_tcf_yr"],
                                  ratio_resource=I.SHALE["resource_tcf"] / HC[k]["gas_pyrolysis_tcf_yr"],
                                  annual_model_tcf_yr=S["scenarios"][k]["gas_pyrolysis_tcf_yr"]) for k in ("SDG", "HTG")})
    mx["ren_vs_gas_bn"] = min(closed["REN"], closed["CP"]) - max(closed["SDG"], closed["HTG"])
    # nutrient options are chosen before the solve at an assumed electricity price: do they change at the models' own prices?
    keep = N5.L["elec_usd_mwh"]; chk = []
    for k in M.MODELS:
        sc = next(s for s in M.SCENARIOS if s["name"] == k); N5.L["elec_usd_mwh"] = keep; r0 = M.run_scenario(base, sc)
        el = r0["shadow"]["el_usd_mwh"]; ch0 = [N5.regional_per_t(base, f, base["ROUTES"]["htl"]["char_t_t"], owed=j in I.FIELD_TIERS)[2] for j, f in enumerate(base["BIOMASS"]["npk"])]
        N5.L["elec_usd_mwh"] = el; r1 = M.run_scenario(base, sc)
        ch1 = [N5.regional_per_t(base, f, base["ROUTES"]["htl"]["char_t_t"], owed=j in I.FIELD_TIERS)[2] for j, f in enumerate(base["BIOMASS"]["npk"])]
        chk.append(dict(scenario=k, el_shadow_usd_mwh=el, assumed_usd_mwh=keep, options_changed=sum(a[g] != b[g] for a, b in zip(ch0, ch1) for g in a),
                        options_total=sum(len(a) for a in ch0), cost_change_bn=r1["integrated_cost_bn"] - r0["integrated_cost_bn"]))
    N5.L["elec_usd_mwh"] = keep; mx["nutrient_price_check"] = chk
    # public health: saving, fuel excise and a road-energy tax that keeps drivers at today's cost
    H = I.HEALTH; fx = I.FX_MXN_USD
    health_usd = H["health_function_2026_mxn_bn"] / fx; gdp_usd = health_usd / H["health_share_gdp"]
    who_gap = (H["who_target_share_gdp"] - H["health_share_gdp"]) * gdp_usd
    ieps_usd = H["ieps_fuels_2026_mxn_bn"] / fx
    sav = {c: [pet[c] - max(closed.values()), pet[c] - min(closed.values())] for c in ("0.7x", "avg2025", "nov2026")}
    sref = {c: [pet[c] - max(ref.values()), pet[c] - min(ref.values())] for c in ("0.7x", "avg2025", "nov2026")}
    mx["health_reference"] = dict(saving_usd_bn=sref, share_of_health={c: [v / health_usd for v in w] for c, w in sref.items()})
    mx["health"] = dict(health_2026_usd_bn=health_usd, gdp_2026_usd_bn=gdp_usd, who_gap_usd_bn=who_gap, ieps_fuels_usd_bn=ieps_usd,
                        saving_usd_bn=sav, road_tax_usd_bn=[sav["0.7x"][0], sav["nov2026"][1]],
                        share_of_health=[sav["0.7x"][0] / health_usd, sav["nov2026"][1] / health_usd],
                        share_of_who_gap=[sav["0.7x"][0] / who_gap, sav["nov2026"][1] / who_gap],
                        note="Road-energy tax equal to the saving, with today's fuel excise kept as an energy tax, holds drivers' "
                             "and travellers' costs at today's petroleum cost. 2050 saving against the 2026 budget.")
    fmt = lambda v: "" if v is None else f"{v:+.1f}"; pc = lambda sy, p: None if (sy is None or p is None) else 100 * (sy - p) / p
    r2 = lambda v: f"{v[0]:+.1f} to {v[1]:+.1f}"
    rows = [dict(country="Mexico", model="MX V3.1", system=f"US${min(closed.values()):.1f}-{max(closed.values()):.1f} bn", technology="2050 targets",
                 ownership="yes", pct_2025=r2(mx["pct_2025"]), pct_high=r2(mx["pct_nov2026"]), note="six pathways; hourly firming included"),
            dict(country="Mexico", model="MX V3.1", system=f"US${min(ref.values()):.1f}-{max(ref.values()):.1f} bn", technology="reference",
                 ownership="yes", pct_2025=r2(mx["pct_ref_2025"]), pct_high=r2(mx["pct_ref_nov2026"]), note="six pathways at reference energy and battery-car ownership costs")]
    for c in I.CROSS_COUNTRY:
        rows.append(dict(country=c["country"], model=c["model"], system="-" if c["sys"] is None else f"{c['cur']}{c['sys']:g} bn",
                         technology="2050 targets" if c["tech"] == "learning" else "reference", ownership={True: "yes", None: "-"}[c["own"]],
                         pct_2025=fmt(pc(c["sys"], c["pet_low"])), pct_high=fmt(pc(c["sys"], c["pet_high"])), note=c["note"]))
    with open(OUT / "mx31_cross_country.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    grp = lambda t: {c["country"]: pc(c["sys"], c["pet_low"]) for c in I.CROSS_COUNTRY if c["sys"] and c["tech"] == t}
    mx["others_target"] = grp("learning"); mx["others_reference"] = grp("reference")
    lo = [pc(c["sys"], c["pet_low"]) for c in I.CROSS_COUNTRY if c["sys"] and not c.get("second")]; hi = [pc(c["sys"], c["pet_high"]) for c in I.CROSS_COUNTRY if c["sys"] and c["pet_high"]]
    mx["others"] = dict(low=[min(lo), max(lo)], high=[min(hi), max(hi)], n_whole=len(lo),
                        by_country={c["country"]: [pc(c["sys"], c["pet_low"]), pc(c["sys"], c["pet_high"])] for c in I.CROSS_COUNTRY if not c.get("second")})
    mx["n_countries"] = 1 + len({c["country"] for c in I.CROSS_COUNTRY})
    (OUT / "MX31_Compare.json").write_text(json.dumps(dict(version="MX V3.1", mexico=mx), indent=1, default=float))
    return mx


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, default=float))
