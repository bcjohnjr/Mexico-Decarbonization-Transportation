"""MX V2.2 addendum: unit fuel costs in each model against 2026 prices, and the 'sweet spot' of each model.

Writes MX31_SweetSpot.json, mx31_fuel_costs.csv, mx31_sweet_gas.csv, mx31_sweet_leak.csv, mx31_sweet_sargassum.csv.
Unit fuel costs are LP shadow prices (marginal cost of one more unit of each end-use fuel at 2050 target costs)."""
import csv, json, copy
from pathlib import Path
import numpy as np
import mx1_inputs as I, mx1_model as M

OUT = Path(__file__).resolve().parent
MODELS = M.MODELS
K = I.KWH_PER_L


def sc_by(name): return next(s for s in M.SCENARIOS + M.FUSION_SCENARIOS if s["name"] == name)


def run(base, name, mod=None, **sc_extra):
    p = copy.deepcopy(base)
    if mod: mod(p)
    return M.run_scenario(p, dict(sc_by(name), **sc_extra))


def fuel_costs(base, petro):
    """USD per unit for each model; comparators are 2026 prices (pre-tax for road fuels)."""
    F = I.FUEL_PRICES_2026; pr = petro["nov2026"]["prices_usd_mwh"]
    jet_l = lambda usd_bbl: usd_bbl / F["l_per_bbl"]
    rows, res = [], {}
    for k in MODELS:
        r = run(base, k); s = r["shadow"]; res[k] = r
        deliv = (r["cost_bn"]["td"] + r["cost_bn"]["charging"]) / sum(r["eu_el"].values()) * 1e3
        rows.append(dict(model=k, electricity_supply_usd_mwh=s["el_usd_mwh"],
                         electricity_delivered_usd_mwh=s["el_usd_mwh"] + (deliv or 0.0),
                         hydrogen_usd_kg=s["h2_usd_kg"], renewable_diesel_usd_mwh=s["liq_usd_mwh"],
                         renewable_diesel_usd_l=s["liq_usd_mwh"] * K["diesel"] / 1e3,
                         renewable_jet_usd_mwh=s["liq_usd_mwh"] + s["jet_extra_usd_mwh"],
                         renewable_jet_usd_l=(s["liq_usd_mwh"] + s["jet_extra_usd_mwh"]) * K["jet"] / 1e3))
    comp = dict(diesel_2026_pretax_usd_l=pr["diesel_usd_l"], gasoline_2026_pretax_usd_l=pr["gasoline_usd_l"],
                diesel_2026_pretax_usd_mwh=pr["diesel"], gasoline_2026_pretax_usd_mwh=pr["gasoline"],
                jet_2026_usd_l=jet_l(F["jet_2026_usd_bbl"]), jet_2025_usd_l=jet_l(F["jet_2025_usd_bbl"]),
                jet_model_counterfactual_usd_l=I.JET_USD_L, saf_2026_usd_l=F["saf_2026_usd_t"] / 1000 * F["saf_kg_l"],
                jet_2026_usd_mwh=jet_l(F["jet_2026_usd_bbl"]) / K["jet"] * 1e3,
                saf_2026_usd_mwh=F["saf_2026_usd_t"] / 1000 * F["saf_kg_l"] / K["jet"] * 1e3)
    with open(OUT / "mx31_fuel_costs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows, comp, res


def gas_sweep(base, cp_cost):
    """SDG cost against the shale-gas price; break-even where SDG = CP."""
    rows = []
    for pr in np.arange(2.0, 16.01, 0.5):
        r = run(base, "SDG", mod=lambda p, pr=pr: p["SHALE"].update(price_mmbtu=float(pr)))
        rows.append(dict(gas_usd_mmbtu=float(pr), sdg_cost_bn=r["integrated_cost_bn"], sdg_minus_cp_bn=r["integrated_cost_bn"] - cp_cost,
                         pyrolysis_h2_mt=r["h2_mt"]["pyrolysis"], gas_bcfd=r["fossil_gas"]["pyrolysis_feed_bcfd"],
                         emissions_mt=r["transport_emissions_mt"]))
    with open(OUT / "mx31_sweet_gas.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    be = None
    for a, b in zip(rows, rows[1:]):
        if a["sdg_minus_cp_bn"] < 0 <= b["sdg_minus_cp_bn"]:
            t = -a["sdg_minus_cp_bn"] / (b["sdg_minus_cp_bn"] - a["sdg_minus_cp_bn"])
            be = a["gas_usd_mmbtu"] + t * (b["gas_usd_mmbtu"] - a["gas_usd_mmbtu"]); break
    full = max((r["gas_usd_mmbtu"] for r in rows if r["pyrolysis_h2_mt"] > 0.99 * rows[0]["pyrolysis_h2_mt"]), default=None)
    return rows, be, full


def leak_sweep(base, cp):
    """Carbon price at which CP and SDG cost the same once SDG's extra emissions are charged, against methane leakage."""
    rows = []
    for lk in (0.005, 0.01, 0.015, 0.02, 0.023, 0.03, 0.04, 0.05):
        r = run(base, "SDG", mod=lambda p, lk=lk: p["SHALE"].update(leak=lk))
        d_cost = cp["integrated_cost_bn"] - r["integrated_cost_bn"]; d_em = r["transport_emissions_mt"] - cp["transport_emissions_mt"]
        rows.append(dict(leak=lk, sdg_emissions_mt=r["transport_emissions_mt"], extra_vs_cp_mt=d_em,
                         breakeven_carbon_usd_t=(d_cost * 1e9 / (d_em * 1e6)) if d_em > 1e-9 else None))
    with open(OUT / "mx31_sweet_leak.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


def sargassum_sweep(base, central):
    """Beach-cast Sargassum chosen against the clean-up cost it avoids (USD per wet tonne), Mexico and Caribbean-wide supply."""
    dm = I.BEACH_SARG["dm"]; rows = []
    for cap_name, cap in (("Mexico2026", I.SARG_2026["collected_t_wet"] * I.BEACH_SARG["dm"] / 1e6),
                          ("Mexico", I.BEACH_SARG["cap_mt_dry"]), ("Caribbean", I.CLEANUP["caribbean_cap_mt_dry"])):
        for v in list(range(0, 200, 2)) + list(range(200, 2001, 50)):
            ship = I.SARG_COSTS["caribbean_shipping_usd_t_wet"] if cap_name == "Caribbean" else 0.0   # MX V2.2
            def mod(p, v=v, cap=cap, ship=ship): p["BEACH_SARG"].update(avoided_disposal_usd_t=(v - ship) / dm, cap_mt_dry=cap)
            for k in MODELS:
                r = run(base, k, mod=mod)
                rows.append(dict(supply=cap_name, cap_mt_dry=cap, gate_fee_usd_t_wet=v, model=k,
                                 beach_mt_dry=r["sargassum_beach_mt_dry"], cost_bn=r["integrated_cost_bn"],
                                 change_vs_central_bn=r["integrated_cost_bn"] - central[k]["integrated_cost_bn"]))
    with open(OUT / "mx31_sweet_sargassum.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    be = {}
    for sup in ("Mexico2026", "Mexico", "Caribbean"):
        for k in MODELS:
            rr = [r for r in rows if r["supply"] == sup and r["model"] == k]
            first = next((r["gate_fee_usd_t_wet"] for r in rr if r["beach_mt_dry"] > 1e-6), None)
            full = next((r["gate_fee_usd_t_wet"] for r in rr if r["beach_mt_dry"] >= 0.999 * r["cap_mt_dry"]), None)
            be[f"{sup}_{k}"] = dict(first_used_usd_t_wet=first, full_cap_usd_t_wet=full)
    return rows, be


def pyro_frontier(base, cp):
    """SDG with pyrolysis hydrogen fixed from zero to the least-cost amount: cost against emissions and shale gas."""
    free = run(base, "SDG"); hmax = free["h2_mt"]["pyrolysis"]; rows = []
    for f in np.linspace(0, 1, 21):
        r = run(base, "SDG", fix={"h_pyro": float(f * hmax)})
        rows.append(dict(pyro_h2_mt=f * hmax, gas_bcfd=r["fossil_gas"]["pyrolysis_feed_bcfd"], cost_bn=r["integrated_cost_bn"],
                         saving_vs_cp_bn=cp["integrated_cost_bn"] - r["integrated_cost_bn"], emissions_mt=r["transport_emissions_mt"],
                         carbon_mt=r["carbon_mt"], carbon_revenue_bn=r["carbon_revenue_bn"]))
    for a, b in zip(rows, rows[1:]):
        dh = b["pyro_h2_mt"] - a["pyro_h2_mt"]
        b["marginal_saving_usd_kg"] = (b["saving_vs_cp_bn"] - a["saving_vs_cp_bn"]) / dh if dh > 0 else None
        de = b["emissions_mt"] - a["emissions_mt"]
        b["marginal_usd_per_t_co2e"] = (b["saving_vs_cp_bn"] - a["saving_vs_cp_bn"]) * 1e3 / de if de > 1e-9 else None
    rows[0]["marginal_saving_usd_kg"] = rows[0]["marginal_usd_per_t_co2e"] = None
    with open(OUT / "mx31_sweet_pyrolysis.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


def fusion_grid(base, cp_cost):
    """Fusion forced at a share of generation for a range of costs: cost relative to CP."""
    rows = []
    for lcoe in (45.0, 65.0, 80.0, 100.0, 122.5, 145.0):
        for sh in (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30):
            if sh == 0: c = cp_cost
            else:
                c = run(base, "FUSE", fusion_lcoe=lcoe, fusion_cap_share=sh, fusion_force=True)["integrated_cost_bn"]
            rows.append(dict(fusion_lcoe=lcoe, share=sh, cost_bn=c, change_vs_cp_bn=c - cp_cost))
    with open(OUT / "mx31_sweet_fusion.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    best = {}
    for lcoe in sorted({r["fusion_lcoe"] for r in rows}):
        rr = [r for r in rows if r["fusion_lcoe"] == lcoe]; m = min(rr, key=lambda r: r["cost_bn"])
        best[str(lcoe)] = dict(best_share=m["share"], change_vs_cp_bn=m["change_vs_cp_bn"],
                               change_at_10pct=next(r["change_vs_cp_bn"] for r in rr if r["share"] == 0.10),
                               change_at_30pct=next(r["change_vs_cp_bn"] for r in rr if r["share"] == 0.30))
    return rows, best


def fusion_spot():
    rows = list(csv.DictReader(open(OUT / "mx31_fusion_sweep.csv"))); out = {}
    for pol in ("CP", "SDG"):
        rr = [r for r in rows if r["policy"] == pol]
        cap_gw = max(float(r["fusion_gw"]) for r in rr)
        out[pol] = dict(any_below=max((float(r["fusion_lcoe"]) for r in rr if float(r["fusion_gw"]) > 1e-3), default=None),
                        full_cap_below=max((float(r["fusion_lcoe"]) for r in rr if float(r["fusion_gw"]) >= 0.999 * cap_gw), default=None),
                        cap_gw=cap_gw)
    return out


def diesel(fc, petro_all):
    """Diesel: retail, pre-tax and the renewable diesel substitute of each model, pre-tax and with the same VAT and IEPS applied."""
    R = I.RETAIL_NOV2026; fx = I.FX_MXN_USD; vat = R["vat"]; ieps = R["ieps_diesel_effective"]
    retail = R["diesel_mxn_l"] / fx; pretax = (R["diesel_mxn_l"] / (1 + vat) - ieps) / fx
    rows = [dict(item="Fossil diesel, retail (Nov 2026)", usd_l=retail, mxn_l=R["diesel_mxn_l"], rel_pretax=retail / pretax, rel_retail=1.0),
            dict(item="Fossil diesel, net of VAT and IEPS", usd_l=pretax, mxn_l=pretax * fx, rel_pretax=1.0, rel_retail=pretax / retail)]
    for r in fc:
        syn = r["renewable_diesel_usd_l"]; syn_ret = (syn * fx + ieps) * (1 + vat) / fx
        rows.append(dict(item=f"Renewable diesel substitute, {r['model']}, pre-tax", usd_l=syn, mxn_l=syn * fx, rel_pretax=syn / pretax, rel_retail=syn / retail))
        rows.append(dict(item=f"Renewable diesel substitute, {r['model']}, with VAT and IEPS", usd_l=syn_ret, mxn_l=syn_ret * fx,
                         rel_pretax=syn_ret / pretax, rel_retail=syn_ret / retail))
    # MX V2.2: delivered substitute = marginal cost + primary logistics + station margin (low, central, high)
    DD = I.DIESEL_DELIVERY; syn = fc[0]["renewable_diesel_usd_l"] * fx
    for j, lab in enumerate(("low", "central", "high")):
        dl = syn + DD["logistics"][j] + DD["station_margin"][j]
        rows.append(dict(item=f"Renewable substitute delivered, {lab} margins, pre-tax", usd_l=dl / fx, mxn_l=dl, rel_pretax=dl / (pretax * fx),
                         rel_retail=dl / R["diesel_mxn_l"]))
        rows.append(dict(item=f"Renewable substitute delivered, {lab} margins, with VAT and IEPS", usd_l=(dl + ieps) * (1 + vat) / fx,
                         mxn_l=(dl + ieps) * (1 + vat), rel_pretax=(dl + ieps) * (1 + vat) / (pretax * fx),
                         rel_retail=(dl + ieps) * (1 + vat) / R["diesel_mxn_l"]))
    with open(OUT / "mx31_diesel.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    pc = petro_all["nov2026"]; pr = pc["prices_usd_mwh"]
    spend = {k: pc["fuel_twh"][k] * pr[k] / 1e3 for k in pc["fuel_twh"]}
    return dict(rows=rows, ieps_mxn_l=ieps, vat=vat, fx=fx, retail_usd_l=retail, pretax_usd_l=pretax,
                headroom_mxn_l=pretax * fx - syn,
                petroleum_spend_bn=spend, diesel_share_of_spend=spend["diesel"] / sum(spend.values()),
                diesel_twh=pc["fuel_twh"]["diesel"], diesel_bn_litres=pc["fuel_twh"]["diesel"] * 1e9 / I.KWH_PER_L["diesel"] / 1e9 / 1e3 * 1e3)


def prospective(central):
    """Emissions of every model under the three supply-chain cases, with the pyrolysis-carbon bookkeepings."""
    rows = []
    for k in list(MODELS) + ["CPCSP", "HTGE", "LC"]:
        r = central[k] if k in central else run(base_g, k)
        for case, e in r["emissions_by_lca_mt"].items():
            rows.append(dict(model=k, case=case, electricity=e["electricity"], pyrolysis_h2=e["pyrolysis_h2"], liquids=e["liquids"],
                             hydrogen_leakage=e["hydrogen_leakage"], residual_gas=e["residual_gas"], total=e["total"],
                             total_with_eol_carbon=e["total"] + r["carbon_eol_co2_mt"],
                             total_all_carbon_oxidized=e["total"] + r["carbon_mt"] * 44.0 / 12.0,
                             total_liquids_unchanged=e["total"] - e["liquids"] + r["emissions_by_lca_mt"]["present"]["liquids"],
                             **{f"liq_{c}": (r["liquids_route_intensity_mt"]["ethanol"] + (r["liquids_route_intensity_mt"]["explicit_energy"] if c != "process_energy" else 0.0))
                                * v[0] * (1.0 if case == "present" else
                                v[1] if case == "partial" else v[2]) for c, v in I.LIQ_COMPONENTS.items()}))
    with open(OUT / "mx31_prospective_emissions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows


def main():
    global base_g
    base = M.apply_progress(M.default_params(), I.PROGRESS["target"]); base_g = base
    petro = {c: M.petroleum_counterfactual(base, c) for c in ("nov2026",)}
    fc, comp, central = fuel_costs(base, petro)
    gas, gas_be, gas_full = gas_sweep(base, central["CP"]["integrated_cost_bn"])
    leak = leak_sweep(base, central["CP"])
    sarg, sarg_be = sargassum_sweep(base, central)
    front = pyro_frontier(base, central["CP"])
    fgrid, fbest = fusion_grid(base, central["CP"]["integrated_cost_bn"])
    cpcsp = run(base, "CPCSP")
    dsl = diesel(fc, petro); pros = prospective(central)
    petro_em = petro["nov2026"]["emissions_mt"]
    C = I.CLEANUP
    js = dict(version="MX V2.2", fuel_costs=fc, comparators_2026=comp,
              sdg=dict(gas_breakeven_usd_mmbtu=gas_be, gas_full_pyrolysis_up_to_usd_mmbtu=gas_full, leak=leak),
              cp_with_solar_heat=dict(cost_bn=cpcsp["integrated_cost_bn"], emissions_mt=cpcsp["transport_emissions_mt"]),
              pyrolysis_frontier=front, diesel=dsl, prospective_emissions=pros, petroleum_emissions_mt=petro_em, fusion_grid_best=fbest,
              fusion=fusion_spot(), sargassum=dict(breakeven=sarg_be,
              central_credit_usd_t_wet=I.BEACH_SARG["avoided_disposal_usd_t"] * I.BEACH_SARG["dm"],
              transport_only_usd_t_wet=C["transport_only_usd_t_wet"],
              qroo_public_usd_t_wet=C["qroo_public_2027_mxn"] / I.FX_MXN_USD / C["qroo_collected_2026_t_wet"],
              qroo_2026_all_usd_t_wet=I.SARG_2026["cleanup_cost_2026_mxn"] / I.FX_MXN_USD / I.SARG_2026["collected_t_wet"],
              hotel_usd_t_wet=[v / I.SARG_2026["bulk_t_m3"] for v in I.SARG_2026["hotel_usd_m3"]],
              collected_2026_mt_dry=I.SARG_2026["collected_t_wet"] * I.BEACH_SARG["dm"] / 1e6))
    (OUT / "MX31_SweetSpot.json").write_text(json.dumps(js, indent=1, default=float))
    return js


if __name__ == "__main__":
    js = main()
    for r in js["fuel_costs"]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    print({k: round(v, 3) for k, v in js["comparators_2026"].items()})
    print("gas", js["sdg"]["gas_breakeven_usd_mmbtu"], js["sdg"]["gas_full_pyrolysis_up_to_usd_mmbtu"])
    for r in js["sdg"]["leak"]: print(r)
    print(js["fusion"]); print(js["sargassum"]); print(js["fusion_grid_best"]); print(js["cp_with_solar_heat"])
    for r in js["pyrolysis_frontier"]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
