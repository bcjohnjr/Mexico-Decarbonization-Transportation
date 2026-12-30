"""MX V2.2 analyses built on mx1_model: fusion break-even sweep, domestic uranium/thorium sufficiency, 512 paired joint
draws, BEV break-even, sensitivities and the fixed-service transition screen.

    python mx1_analysis.py     -> MX31_Analysis.json, mx31_fusion_sweep.csv, mx31_joint_draws.csv,
                                  mx31_nuclear_fuel.csv, mx31_transition.csv, mx31_sensitivity.csv
"""
from __future__ import annotations
import copy, csv, json
import numpy as np
import mx1_inputs as I
import mx1_model as M

OUT = M.OUT
SEED = 1010
N_DRAWS = 512


def write_csv(path, rows):
    with open(OUT / path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def sc_by_name(nm):
    return dict(next(s for s in M.SCENARIOS if s["name"] == nm))


# ------------------------------------------------------------------------------------------------ fusion
def fusion_sweep(base, petro_low):
    rows = []
    for policy in ("CP", "SDG"):   # MX V2.2: fusion offered at a given cost, chosen only if it lowers cost (<= 30% of generation)
        ref = M.run_scenario(base, sc_by_name(policy))["integrated_cost_bn"]
        for lcoe in range(30, 205, 5):
            sc = sc_by_name(policy); sc.update(name=f"{policy}+fusion", fusion_lcoe=float(lcoe), fusion_cap_share=I.FUSION2["mature_cap"])
            r = M.run_scenario(base, sc)
            rows.append(dict(policy=policy, fusion_lcoe=lcoe, fusion_twh=r["el_supply_twh"]["fusion"], fusion_gw=r["gw"]["fusion"],
                             cost_bn=r["integrated_cost_bn"], change_vs_no_fusion_bn=r["integrated_cost_bn"] - ref,
                             saving_vs_lowest_petroleum_bn=petro_low - r["integrated_cost_bn"]))
    be = {}
    for policy in ("CP", "SDG"):
        sel = [r["fusion_lcoe"] for r in rows if r["policy"] == policy and r["fusion_twh"] > 1e-3]
        be[policy] = max(sel) if sel else None
    return rows, be


# ------------------------------------------------------------------------------------------------ nuclear fuel
def nuclear_fuel(res):
    F = I.FUEL
    feed = (F["haleu_enrich"] - F["tails"]) / (F["feed_assay"] - F["tails"])
    haleu_tu_per_gwt = 365.0 / F["haleu_burnup_gwd_t"] * feed            # tU natural per GWt-yr, once-through HTGR
    breeder_t_per_gwt = 365_000.0 / F["fission_mwd_per_g"] / 1e6 / (1 - F["closed_cycle_loss"])   # t heavy metal per GWt-yr
    rows = []
    for k in ("LC", "NNN", "NUC50", "SOV", "SF", "DES", "RE100"):
        r = res[k]; lv = r["gw"]["laguna_verde"]; lwr = r["gw"]["new_lwr_smr"]; gwt = r["htgr_gwt"]
        breeder = k == "SF"
        new_tu = lwr * F["lwr_tu_per_gwe_yr"] + (gwt * breeder_t_per_gwt if breeder else gwt * haleu_tu_per_gwt)
        tu_yr = lv * F["lwr_tu_per_gwe_yr"] + new_tu
        conv = F["mx_identified_recoverable_tu"]; allu = conv + F["mx_undiscovered_tu"]
        pu = F["lv_spent_fuel_thm"] * F["snf_pu_frac"]
        rows.append(dict(scenario=k, laguna_verde_gwe=lv, new_lwr_gwe=lwr, htgr_gwt=gwt, fuel_cycle="closed breeder" if breeder else "once-through",
                         uranium_t_per_yr=tu_yr,
                         years_identified_5100t=conv / tu_yr if tu_yr > 0 else None,
                         years_incl_undiscovered=allu / tu_yr if tu_yr > 0 else None,
                         years_incl_phosphate=(allu + F["mx_phosphate_tu"]) / tu_yr if tu_yr > 0 else None,
                         share_of_world_identified_per_century=tu_yr * 100 / F["world_identified_tu"],
                         new_build_tu_per_yr=new_tu, years_identified_new_build_only=conv / new_tu if new_tu > 0 else None,
                         breeder_gwe=gwt * I.HTGR["kwe_per_kwt"] if breeder else None,
                         breeder_startup_pu_needed_t=gwt * I.HTGR["kwe_per_kwt"] * F["startup_pu_t_per_gwe"] if breeder else None,
                         breeder_startup_gwe_from_lv_pu=pu / F["startup_pu_t_per_gwe"] if breeder else None))
    meta = dict(haleu_feed_tu_per_gwt_yr=haleu_tu_per_gwt, breeder_t_per_gwt_yr=breeder_t_per_gwt,
                lv_tu_per_yr=1.552 * F["lwr_tu_per_gwe_yr"], lv_years_identified=F["mx_identified_recoverable_tu"] / (1.552 * F["lwr_tu_per_gwe_yr"]),
                thorium_note="No identified thorium resource is reported for Mexico in the Red Book; allanite/monazite occurrences in Oaxaca "
                             "are unquantified. Thorium is treated as a breeder-cycle fertile option only in sensitivity text.")
    return rows, meta


# ------------------------------------------------------------------------------------------------ joint draws
def tri(rng, a, m, b): return float(rng.triangular(a, m, b))


def draw_params(rng):
    p = M.default_params(); f = tri(rng, 0.35, 0.75, 1.0)
    p = M.apply_progress(p, f)
    for k, (ref, lo) in I.COST_LEVERS.items():
        parts = k.split("."); d = p[parts[0]]
        for q in parts[1:-1]: d = d[q]
        d[parts[-1]] = max(lo, d[parts[-1]] * tri(rng, 0.95, 1.0, 1.15))
    p["bev_diff"] = tri(rng, -400.0, -200.0, 600.0)          # MX V2.2: widened, adverse case up to +$600 per vehicle-year
    cm = tri(rng, 0.0, 0.75, 1.0)                               # MX V2.2: solid-carbon market value multiplier
    p["CARBON"] = [[m[0], m[1], m[2] * cm if m[2] > 0 else m[2]] for m in p["CARBON"]]
    p["GROWTH"]["service_2050"] = tri(rng, 1.10, 1.30, 1.50)
    p["GAS"]["price_mmbtu"] = tri(rng, 3.0, 3.8, 6.0)
    p["PYRO"]["leak_upstream"] = tri(rng, 0.005, 0.015, 0.03)
    p["reactor_case"] = rng.choice(["low", "central", "high"], p=[0.2, 0.6, 0.2])
    p["yield_level"] = int(rng.choice([0, 1, 2], p=[0.25, 0.5, 0.25]))
    p["ELEC"]["lwr_new"] = tri(rng, 90.0, 120.0, 160.0)
    p["_carbon_mult"] = cm
    # MX V2.2 draws: solar heat, shale gas, fusion costs
    p["CSP"]["hi_lcoh"] = tri(rng, 24.0, 45.0, 100.0); p["CSP"]["mid_lcoh"] = tri(rng, 20.0, 30.0, 45.0)
    p["SHALE"]["price_mmbtu"] = tri(rng, 3.0, 4.0, 6.0); p["SHALE"]["leak"] = tri(rng, 0.010, 0.023, 0.040)
    p["_fus_e"] = float(rng.uniform(*I.FUSION2["early"])); p["_fus_m"] = tri(rng, I.FUSION2["mature"][0], I.FUSION2["mature_central"], I.FUSION2["mature"][1])
    return p, f


DRAW_SC = ("CP", "REN", "SDG", "HTG", "FUSE", "FUSM")


def sc_draw(k, p):
    sc = sc_by_name(k)
    if k == "FUSE": sc["fusion_lcoe"] = p["_fus_e"]
    if k == "FUSM": sc["fusion_lcoe"] = p["_fus_m"]
    return sc


def joint_draws(n=N_DRAWS):
    rng = np.random.default_rng(SEED); rows = []
    for i in range(n):
        p, f = draw_params(rng)
        low = min(M.petroleum_counterfactual(p, c)["cost_bn"] for c in ("nov2026", "nov2026_midyear_fx", "0.7x", "1.3x"))
        petro_em = M.petroleum_counterfactual(p, "nov2026")["emissions_mt"]
        row = dict(draw=i + 1, progress=f, bev_diff=p["bev_diff"], growth=p["GROWTH"]["service_2050"], gas_price=p["GAS"]["price_mmbtu"],
                   reactor_case=str(p["reactor_case"]), yield_level=p["yield_level"], carbon_value_mult=p["_carbon_mult"],
                   csp_hi=p["CSP"]["hi_lcoh"], csp_mid=p["CSP"]["mid_lcoh"], shale_price=p["SHALE"]["price_mmbtu"],
                   shale_leak=p["SHALE"]["leak"], fusion_early=p["_fus_e"], fusion_mature=p["_fus_m"],
                   lowest_petroleum_bn=low, petroleum_emissions_mt=petro_em)
        for k in DRAW_SC:
            r = M.run_scenario(p, sc_draw(k, p))
            row[f"{k}_cost_bn"] = r["integrated_cost_bn"]; row[f"{k}_saving_bn"] = low - r["integrated_cost_bn"]
            row[f"{k}_emissions_mt"] = r["transport_emissions_mt"]
        rows.append(row)
    return rows


def summarise_draws(rows):
    out = {}
    for k in DRAW_SC:
        c = np.array([r[f"{k}_cost_bn"] for r in rows]); s = np.array([r[f"{k}_saving_bn"] for r in rows])
        e = np.array([r[f"{k}_emissions_mt"] for r in rows])
        out[k] = dict(cost_p5=float(np.percentile(c, 5)), cost_p50=float(np.percentile(c, 50)), cost_p95=float(np.percentile(c, 95)),
                      saving_p5=float(np.percentile(s, 5)), saving_p50=float(np.percentile(s, 50)), saving_p95=float(np.percentile(s, 95)),
                      share_beats_lowest_petroleum=float((s > 0).mean()), emissions_p50=float(np.median(e)))
    lc = np.array([r["CP_cost_bn"] for r in rows])   # MX V2.2: differences against current policy
    for k in DRAW_SC[1:]:
        d = np.array([r[f"{k}_cost_bn"] for r in rows]) - lc
        out[f"{k}_minus_CP"] = dict(p5=float(np.percentile(d, 5)), p50=float(np.percentile(d, 50)), p95=float(np.percentile(d, 95)))
    d = np.array([r["SDG_cost_bn"] for r in rows]) - np.array([r["HTG_cost_bn"] for r in rows])   # MX V2.2: solar vs reactor heat
    out["SDG_minus_HTG"] = dict(p5=float(np.percentile(d, 5)), p50=float(np.percentile(d, 50)), p95=float(np.percentile(d, 95)),
                                share_sdg_cheaper=float((d < 0).mean()))
    d = np.array([r["REN_cost_bn"] for r in rows]) - lc   # MX V2.2: renewable-only vs current policy
    out["REN_minus_CP"]["share_ren_cheaper"] = float((d < 0).mean())
    return out


# ------------------------------------------------------------------------------------------------ BEV break-even, sensitivities
def bev_breakeven(base, petro_low):
    """Battery-car ownership differential at which each model costs as much as the cheapest petroleum case."""
    p = copy.deepcopy(base); p["bev_diff"] = 0.0; stock = M.vehicle_and_infra_bn(p)["bev_stock_m"]; out = {}
    for k in M.MODELS:
        r = M.run_scenario(p, sc_by_name(k))
        out[k] = dict(cost_at_zero_bev_diff_bn=r["integrated_cost_bn"], breakeven_bev_diff_usd_yr=(petro_low - r["integrated_cost_bn"]) * 1e3 / stock)
    return out


def sensitivities(base):
    rows = []
    def rec(label, p, sc_mod=None, only=None):
        low = min(M.petroleum_counterfactual(p, c)["cost_bn"] for c in ("nov2026", "nov2026_midyear_fx", "0.7x", "1.3x"))
        for k in (only or M.MODELS):
            r = M.run_scenario(p, dict(sc_by_name(k), **(sc_mod or {})))
            rows.append(dict(case=label, scenario=k, cost_bn=r["integrated_cost_bn"], saving_vs_lowest_petroleum_bn=low - r["integrated_cost_bn"],
                             emissions_mt=r["transport_emissions_mt"], emissions_deep_mt=r["emissions_by_lca_mt"]["deep"]["total"], fusion_share=r["fusion_share"],
                             fossil_gas_twh=r["fossil_gas"]["total_twh"], csp_twh=r["heat_sources_twh"]["csp_high"] + r["heat_sources_twh"]["csp_mid"]))
    rec("central (target costs)", base)
    for g in ("low", "high"):
        p = copy.deepcopy(base); p["GROWTH"]["service_2050"] = I.GROWTH[g]; rec(f"service growth {g} ({I.GROWTH[g]})", p)
    p = copy.deepcopy(base); p["ELEC"]["min_firm_share"] = 0.30; rec("firm share >= 30%", p)
    p = copy.deepcopy(base); p["yield_level"] = 0; rec("demonstrated bamboo yields", p)
    p = copy.deepcopy(base); p["HEMP"]["max_mha"] = 0.0; rec("no hemp (regulation absent)", p)
    for v in (0.0, 300.0, 600.0):
        p = copy.deepcopy(base); p["bev_diff"] = v; rec(f"BEV ownership cost +${int(v)}/vehicle-yr", p)
    p = copy.deepcopy(base); p["CARBON"] = [[m[0], m[1], 0.0 if m[2] > 0 else m[2]] for m in p["CARBON"]]; rec("solid carbon: zero market value", p)
    p = copy.deepcopy(base); p["CARBON"] = [[m[0], 0.0 if m[2] > 0 else m[1], m[2]] for m in p["CARBON"]]; rec("solid carbon: all to permanent storage", p)
    p = copy.deepcopy(base); p["CSP"]["hi_lcoh"] = I.CSP_RANGE["hi"][0]; p["CSP"]["mid_lcoh"] = I.CSP_RANGE["mid"][0]
    rec("solar heat at low end (24 / 20 USD/MWh_th)", p)
    p = copy.deepcopy(base); p["CSP"]["hi_lcoh"] = I.CSP_RANGE["hi"][1]; p["CSP"]["mid_lcoh"] = I.CSP_RANGE["mid"][1]
    rec("solar heat at high end (140 / 45 USD/MWh_th)", p)
    # MX V2.3: weather-based capacity factors
    p = copy.deepcopy(base); p["ELEC"].update(I.CF_V22); rec("V2.2 assumed capacity factors (solar 0.28, wind 0.40)", p)
    p = copy.deepcopy(base); p["ELEC"]["cf_onw"] = I.WEATHER["onw_uncalibrated"]; rec("onshore wind from uncalibrated reanalysis", p)
    p = copy.deepcopy(base); p["ELEC"].update(cf_pv=I.WEATHER["cf_min_year"]["pv"], cf_onw=I.WEATHER["cf_min_year"]["onw"],
                                              cf_fixed=I.WEATHER["cf_min_year"]["osw_fixed"], cf_float=I.WEATHER["cf_min_year"]["osw_float"])
    rec("worst weather year capacity factors (2010-2025)", p)
    f = I.WEATHER["dni_assumed_v22"] / I.WEATHER["dni_kwh_m2_yr"]
    p = copy.deepcopy(base); p["CSP"]["hi_lcoh"] *= f; p["CSP"]["mid_lcoh"] *= f; rec("solar-heat cost scaled to measured sunlight", p)
    p = copy.deepcopy(base); p["SHALE"]["price_mmbtu"] = 6.0; rec("domestic shale gas USD 6/MMBtu", p)
    p = copy.deepcopy(base); p["SHALE"]["leak"] = 0.04; rec("shale methane leakage 4%", p)
    p = copy.deepcopy(base); p["SHALE"]["leak"] = 0.01; rec("shale methane leakage 1%", p)
    for v in I.FUSION2["early"]:
        rec(f"early fusion at USD {v:.0f}/MWh", copy.deepcopy(base), sc_mod=dict(fusion_lcoe=v), only=["FUSE"])
    for v in I.FUSION2["mature"]:
        rec(f"mature fusion at USD {v:.0f}/MWh", copy.deepcopy(base), sc_mod=dict(fusion_lcoe=v), only=["FUSM"])
    rec("beach-cast and offshore Sargassum forced (0.10 + 0.30 Mt dry)", copy.deepcopy(base),
        sc_mod=dict(fix=dict(sarg_beach=I.BEACH_SARG["cap_mt_dry"], sarg=I.SARGASSUM["cap_mt_dry"])))
    p = copy.deepcopy(base)
    for k in ("hydro_cost", "geo_cost", "lv_cost"): p["ELEC"][k] = 70.0
    rec("existing hydro, geothermal, Laguna Verde at $70/MWh opportunity cost", p)
    p = copy.deepcopy(base); p["ELEC"]["td_adder"] *= 2; p["ELEC"]["vre_firming"] += 10.0; rec("transmission: T&D x2, +$10/MWh remote wind/solar", p)
    rec("jet only from ASTM-approved routes (+5% co-processing)", copy.deepcopy(base), sc_mod=dict(approved_jet_only=True))
    rec("modal shift (15% car service, 10% truck freight)", copy.deepcopy(base), sc_mod=dict(modal=True))
    p = copy.deepcopy(base); p["CSP"]["e_heat_storage_adder"] = 0.0; rec("no storage charge on electric process heat", p)
    for rc in ("low", "high"):   # MX V2.2: reactor capital cost (affects HTG only)
        p = copy.deepcopy(base); p["reactor_case"] = rc; rec(f"HTGR capital cost {rc}", p)
    rec("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", copy.deepcopy(base),
        sc_mod=dict(new_gen_only=True, lv=False))
    rec("pipeline compressors electrified", copy.deepcopy(base), sc_mod=dict(pipe_elec=True))   # MX V2.2
    rec("new generation only + pipeline compressors electrified", copy.deepcopy(base), sc_mod=dict(new_gen_only=True, lv=False, pipe_elec=True))
    return rows


# ------------------------------------------------------------------------------------------------ transition
def transition(petro_cases, reserves=(0.0, 2.5, 5.0), r=0.07, models=None):
    """Fixed-service transition screen per model. Fusion is unavailable in Mexico before FUSION2['first_mexico_year']:
    fusion models follow current policy until then and blend to their 2050 system linearly afterwards."""
    models = models or M.MODELS; years = list(range(2026, 2051)); alt = {k: {} for k in models}
    y0 = I.FUSION2["first_mexico_year"]
    for y in years:
        f = (y - 2026) / 24 * I.PROGRESS["target"]
        p = M.apply_progress(M.default_params(), f)
        p["bev_diff"] = I.BEV_DIFF["reference"] + (y - 2026) / 24 * (I.BEV_DIFF["target"] - I.BEV_DIFF["reference"])
        cp = M.run_scenario(p, sc_by_name("CP"))["integrated_cost_bn"]
        for k in models:
            if k in ("FUSE", "FUSM", "HTG"):   # MX V2.2: HTGR modules unavailable in Mexico before HTGR_FIRST_MEXICO_YEAR
                yk = I.HTGR_FIRST_MEXICO_YEAR if k == "HTG" else y0
                fz = M.run_scenario(p, sc_by_name(k))["integrated_cost_bn"]; w = 0.0 if y < yk else (y - yk) / (2050 - yk)
                alt[k][y] = (1 - w) * cp + w * fz
            elif k == "CP": alt[k][y] = cp
            else: alt[k][y] = M.run_scenario(p, sc_by_name(k))["integrated_cost_bn"]
    rows, summ = [], []
    for k in models:
        for case, pc in petro_cases.items():
            for R in reserves:
                disc = 0.0; streak = None
                for y in years:
                    x = (y - 2026) / 24
                    ann = (1 - x) * pc + x * alt[k][y] + 4 * R * x * (1 - x)
                    sav = pc - ann; disc += sav / (1 + r) ** (y - 2026)
                    if sav > 0 and streak is None: streak = y
                    if sav <= 0: streak = None
                    rows.append(dict(model=k, petroleum_case=case, reserve_bn=R, year=y, adoption=x, alternative_bn=alt[k][y],
                                     annual_cost_bn=ann, saving_bn=sav))
                summ.append(dict(model=k, petroleum_case=case, reserve_bn=R, sustained_saving_from=streak, discounted_saving_bn=disc))
    return rows, summ, alt


# ------------------------------------------------------------------------------------------------ MX V2.2: seasonal-hourly screen
def hourly_adequacy(base, res, names=("CP", "REN", "SDG", "HTG", "FUSE", "FUSM")):
    """Representative-day screen (4 seasons x 24 h) of an annual solution: daily storage shifting needed, curtailment, and
    whether firm plants + hydro + modelled storage cover the evening and night. Profiles are stylised assumptions [A]."""
    SH = I.SEASON_HOURLY; E = base["ELEC"]; h = np.arange(24)
    pv_shape = np.clip(np.sin((h + 0.5 - 6.5) / 12.5 * np.pi), 0, None); pv_shape /= pv_shape.mean()
    wind_shape = 1 + 0.25 * np.cos((h + 0.5 - 2.0) / 24 * 2 * np.pi); wind_shape /= wind_shape.mean()
    load_shape = 0.75 + 0.25 * np.clip(np.sin((h + 0.5 - 7.0) / 12.0 * np.pi), 0, None) * 1.6   # managed day charging + flat process load
    load_shape /= load_shape.mean()
    out = []
    for k in names:
        r = res[k]; sup = r["el_supply_twh"]; gen = r["el_generation_twh"]
        firm = (sup["laguna_verde"] + sup["new_lwr_smr"] + sup["htgr_hubs"] + sup["geothermal"] + sup["fusion"]) / 8.76   # GW avg
        hyd_ann = sup["hydro"]; stor_day_gwh = r["storage_firm_twh"] * 1e3 / 365
        need, curt, short = [], 0.0, []
        for si, season in enumerate(SH["seasons"]):
            pv = sup["solar"] * 1e3 / 8760 * SH["pv"][si] * pv_shape
            wd = (sup["onshore_wind"] + sup["offshore_wind"]) * 1e3 / 8760 * SH["wind"][si] * wind_shape
            load = gen * 1e3 / 8760 * SH["demand"][si] * load_shape
            hyd_day = hyd_ann * 1e3 / 365 * SH["hydro"][si]   # GWh/day, dispatched into deficits
            net = pv + wd + firm - load                       # GW
            deficit = np.clip(-net, 0, None); surplus = np.clip(net, 0, None)
            d_after_h = max(0.0, deficit.sum() - hyd_day)     # GWh/day still to be met from storage
            spill = max(0.0, surplus.sum() - d_after_h / 0.85)   # surplus not needed to charge storage (85% round trip)
            need.append(d_after_h); curt += spill * SH["days"][si]
            short.append(max(0.0, d_after_h - stor_day_gwh))
        vre = (sup["solar"] + sup["onshore_wind"] + sup["offshore_wind"]) * 1e3
        shifted = sum(n_ * d_ for n_, d_ in zip(need, SH["days"])) / 1e3          # TWh/yr through storage
        extra = max(0.0, shifted - r["storage_firm_twh"])
        adder = extra * E["storage_firm"] / 1e3                                    # USD bn/yr at the model's storage cost
        out.append(dict(scenario=k, storage_shifted_twh_yr=shifted, storage_adder_bn=adder,
                        cost_with_adder_bn=r["integrated_cost_bn"] + adder, storage_need_gwh_day_max=max(need), storage_need_by_season=[round(x, 1) for x in need],
                        modelled_storage_gwh_day=stor_day_gwh, shortfall_gwh_day_max=max(short),
                        curtailment_share_of_vre=curt / vre if vre > 0 else 0.0))
    return out


# ------------------------------------------------------------------------------------------------ MX V2.2: NDC 3.0 2035 screen
def ndc_2035(base, res, alt_path, petro_cost, r=0.07):
    """2035 transport emissions on a linear adoption path, per model, and the adoption needed for a cut proportional to NDC 3.0.
    Fusion cannot contribute before 2040, so fusion models are evaluated with current-policy emissions in 2035."""
    N = I.NDC3; g50 = base["GROWTH"]["service_2050"]; g35 = 1 + (g50 - 1) * (2035 - 2023) / (2050 - 2023)
    p1 = copy.deepcopy(base); p1["GROWTH"]["service_2050"] = 1.0
    e23 = M.petroleum_counterfactual(p1, "nov2026")["emissions_mt"]; bau35 = e23 * g35
    x_lin = (2035 - 2026) / 24; tgt = [e23 * (1 - c) for c in N["cut_vs_2023_uncond"]]
    out = dict(e2023_mt=e23, g2035=g35, bau_2035_mt=bau35, linear_adoption_2035=x_lin, target_2035_mt=tgt, models={},
               note="Well-to-wheel petroleum intensities; the cut is applied to transport in proportion to the national NDC 3.0 "
                    "unconditional range (35-41% below 2023); fusion models use current-policy emissions until 2040 and "
                    "the HTGR model until 2035.")
    for k in M.MODELS:
        kk = "CP" if k in ("FUSE", "FUSM", "HTG") else k   # MX V2.2: no HTGR heat in Mexico by 2035 either
        alt35 = res[kk]["transport_emissions_mt"] * g35 / g50
        lin35 = (1 - x_lin) * bau35 + x_lin * alt35
        need = [(bau35 - t) / (bau35 - alt35) for t in tgt]
        def disc(x35):
            d = 0.0
            for y in range(2026, 2051):
                x = x35 * (y - 2026) / 9 if y <= 2035 else x35 + (1 - x35) * (y - 2035) / 15
                d += (petro_cost - ((1 - x) * petro_cost + x * alt_path[k][y])) / (1 + r) ** (y - 2026)
            return d
        out["models"][k] = dict(alt_2035_mt=alt35, linear_2035_mt=lin35, linear_cut_vs_2023=1 - lin35 / e23, adoption_needed=need,
                                discounted_saving_linear_bn=disc(x_lin), discounted_saving_ndc_bn=disc(max(need)))
    return out


def nutrient_policies(base, res):
    """MX V2.5: annual model re-solved four ways for each of the six models: V2.4 nutrient adder (loop off), V2.5 least cost,
    a mandate to concentrate and return the aqueous phase and char everywhere, and phosphate/potash prices x3/x2."""
    import mx5_nutrients as N5
    rows = []
    cases = [("v24_adder", dict(nutrient_loop=False)), ("least_cost", {}), ("return_mandate", dict(nutrient_policy="return")),
             ("pk_price_shock", dict(nutrient_scarcity=True)), ("shock_and_mandate", dict(nutrient_scarcity=True, nutrient_policy="return"))]
    for k in M.MODELS:
        sc = next(s for s in M.SCENARIOS if s["name"] == k)
        for case, flags in cases:
            b = copy.deepcopy(base); b.update(flags)
            r = res[k] if case == "least_cost" else M.run_scenario(b, sc)
            nb = N5.run_one(b, r) if b.get("nutrient_loop", True) else None
            rows.append(dict(scenario=k, case=case, integrated_cost_bn=r["integrated_cost_bn"],
                             transport_emissions_mt=r["transport_emissions_mt"], seaweed_mt=sum(r["seaweed_mt_dry"].values()),
                             sargassum_mt=r["sargassum_mt_dry"], htl_mt=r["x"]["htl"],
                             loop_cost_bn=nb["total"]["loop_cost_bn"] if nb else None, fert_bn=nb["total"]["fert_bn"] if nb else None,
                             p_returned_share=nb["total"]["p_returned_share"] if nb else None,
                             k_returned_share=nb["total"]["k_returned_share"] if nb else None,
                             n_returned_share=nb["total"]["n_returned_share"] if nb else None,
                             evap_el_twh=nb["total"]["el_twh"] if nb else None, water_mt=nb["total"]["water_mt"] if nb else None))
    return rows

def main():
    base = M.apply_progress(M.default_params(), I.PROGRESS["target"])
    petro = {c: M.petroleum_counterfactual(base, c) for c in ("nov2026", "nov2026_midyear_fx", "0.7x", "1.3x")}
    low = min(v["cost_bn"] for v in petro.values())
    res = {sc["name"]: M.run_scenario(base, sc) for sc in M.SCENARIOS}
    fus, be = fusion_sweep(base, low); write_csv("mx31_fusion_sweep.csv", fus)
    nf, nf_meta = nuclear_fuel(res); write_csv("mx31_nuclear_fuel.csv", nf)
    draws = joint_draws(); write_csv("mx31_joint_draws.csv", draws)
    sens = sensitivities(base); write_csv("mx31_sensitivity.csv", sens)
    tr_rows, tr_sum, alt_path = transition({k: v["cost_bn"] for k, v in petro.items()})
    write_csv("mx31_transition.csv", tr_rows); write_csv("mx31_transition_summary.csv", tr_sum)
    hourly = hourly_adequacy(base, res); write_csv("mx31_hourly_screen.csv", [dict(h, storage_need_by_season=";".join(map(str, h["storage_need_by_season"]))) for h in hourly])
    # MX V2.3: 16-year hourly dispatch on 2010-2025 weather (replaces the representative-day screen for storage-adjusted costs)
    import mx3_dispatch as D3
    disp, dgrid = D3.run_all(res, base, M.MODELS, I.SEASON_HOURLY)
    dgrid.round(6).to_csv(OUT / "mx31_dispatch_grid.csv", index=False)
    write_csv("mx31_dispatch16.csv", [dict(scenario=k, **{a: b for a, b in v.items() if not isinstance(b, dict)}) for k, v in disp.items()])
    dsens = D3.sensitivity(res, base, M.MODELS, I.SEASON_HOURLY); dsens.round(6).to_csv(OUT / "mx31_dispatch_sensitivity.csv", index=False)
    # MX V2.4: hydrogen balance of the backup turbines closed (LP + dispatch iterated, caverns sized hour by hour)
    import mx4_h2close as H4, mx4_cascade as X4
    res_c, h2c = H4.run(base, M.MODELS, I.SEASON_HOURLY)
    write_csv("mx31_h2_closure.csv", [dict(scenario=k, **{a: b for a, b in v.items() if not isinstance(b, (dict, list))},
                                           **{f"em_{a}": b for a, b in v["emissions_by_lca_mt"].items()}) for k, v in h2c.items()])
    write_csv("mx31_h2_storage_options.csv", [dict(scenario=k, **o) for k, v in h2c.items() for o in v["options"]])
    import pandas as _pd
    _pd.DataFrame({k: v["inventory_daily_t"] for k, v in h2c.items()}).round(3).to_csv(OUT / "mx31_h2_inventory_daily.csv", index_label="day")
    for v in h2c.values(): v.pop("options"); v.pop("inventory_daily_t")
    # MX V2.4: waste-heat cascade (dryers -> shrimp and fish -> Asparagopsis) and cattle methane, on the closed models
    import mx5_nutrients as N5   # MX V2.5: evaporators for the nutrient loop take cascade heat first
    for rr in list(res_c.values()) + list(res.values()): rr["nutrient_evap"] = N5.evaporation_demand(base, rr)
    casc = X4.run(base, res_c, M.MODELS)
    casc_other = {k: v["total"] for k, v in X4.run(base, res, [k for k in res if k not in M.MODELS]).items()}   # tank heat everywhere
    for k in M.MODELS: res_c[k]["cascade"] = casc[k]
    nut = N5.run(base, res_c, M.MODELS)
    import mx7_lca as L7   # MX V2.7: emissions of the overbuild, batteries, turbines, caverns, fertilizer and haulage
    L7.add(res_c, h2c, nut)
    write_csv("mx31_h2_closure.csv", [dict(scenario=k, **{a: b for a, b in v.items() if not isinstance(b, (dict, list))},
                                           **{f"em_{a}": b for a, b in v["emissions_by_lca_mt"].items()}) for k, v in h2c.items()])
    write_csv("mx31_firming_emissions.csv", [dict(scenario=k, supply_chain=c, lp_mt=v["emissions_lp_by_lca_mt"][c], **p,
                                                  final_mt=v["emissions_by_lca_mt"][c])
                                             for k, v in h2c.items() for c, p in v["emissions_added_mt"].items()])
    write_csv("mx31_nutrients_regions.csv", [dict(scenario=k, region=g["region"], states=g["states"], hub=g["hub"], rail_km=g["rail_km"],
               share=g["share"], **{f"{a}_{e}_kt": g[a + "_kt"][e] for a in ("removed", "slurry", "char", "other_routes", "bought")
                                   for e in "npk"}, loop_cost_bn=g["loop_cost_bn"], fert_bn=g["fert_bn"], el_twh=g["el_twh"],
               heat_twh=g["heat_twh"], water_mt=g["water_mt"], haul_mtkm=g["haul_mtkm"],
               choice_crop_residue=g["choice"].get("b1", ""), choice_bamboo=g["choice"].get("bamboo", ""))
               for k, v in nut.items() for g in v["regions"]])
    write_csv("mx31_nutrient_options.csv", N5.per_t_options(base))
    npol = nutrient_policies(base, res)
    write_csv("mx31_nutrient_policy.csv", npol)
    write_csv("mx31_cascade.csv", [dict(scenario=k, **{a: b for a, b in v["total"].items() if not isinstance(b, dict)},
                                        **{f"supply_{a}_twh": b for a, b in v["total"]["supply_by_source_twh"].items()},
                                        **{f"band_{a}_twh": b for a, b in v["total"]["supply_by_band_twh"].items()},
                                        **{f"demand_{a}_twh": b for a, b in v["total"]["demand_twh"].items()},
                                        **v["products"]) for k, v in casc.items()])
    write_csv("mx31_cascade_uses.csv", [dict(scenario=k, **u) for k, v in casc.items() for u in v["uses"]])
    write_csv("mx31_dryers_vs_gas.csv", X4.dryers_vs_gas(base))
    write_csv("mx31_cattle.csv", [dict(case=c, herd=h, abatement_mt=m, asparagopsis_t_dry=casc["CP"]["cattle"][c]["asparagopsis_t_dry"])
                                  for c in ("central", "low") for h, m in casc["CP"]["cattle"][c]["by_herd_mt"].items()])
    ndc = ndc_2035(base, res, alt_path, petro["nov2026"]["cost_bn"])
    js = dict(version="MX V3.1", seed=SEED, n_draws=N_DRAWS, lowest_petroleum_bn=low, fusion_breakeven_lcoe=be,
              nuclear_fuel=dict(meta=nf_meta, rows=nf), joint=summarise_draws(draws), bev=bev_breakeven(base, low),
              transition_summary=tr_sum, transition_alt_path=alt_path, hourly_screen=hourly, ndc_2035=ndc,
              dispatch16=disp, dispatch_params={k: v for k, v in D3.D.items()}, dispatch_sensitivity=dsens.to_dict("records"),
              sensitivity=sens, h2_closure=h2c, cascade=casc, cascade_other=casc_other, site_heating=list(I.SITE_HEAT.values()),
              asp_tank_mwh_t=M.asp_tank_heat_mwh_t(), dryers_vs_gas=X4.dryers_vs_gas(base),
              nutrients={k: dict(v, regions=[{a: b for a, b in g.items() if a != "choice"} for g in v["regions"]]) for k, v in nut.items()},
              nutrient_policy=npol, nutrient_lp_terms=N5.lp_terms(base))
    (OUT / "MX31_Analysis.json").write_text(json.dumps(js, indent=1, default=float))
    return js


if __name__ == "__main__":
    js = main()
    print(json.dumps({k: js[k] for k in ("lowest_petroleum_bn", "fusion_breakeven_lcoe", "joint", "bev", "transition_summary", "hourly_screen")}, indent=1, default=float))
    print(json.dumps(js["ndc_2035"], indent=1, default=float))
    print(json.dumps(js["nuclear_fuel"], indent=1, default=float))
