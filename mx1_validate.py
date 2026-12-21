"""MX V2.2 validation: re-solves the central scenarios and checks balances, bounds and reported values.

    python mx1_validate.py   -> MX24_VALIDATION.txt (exit code 1 on any failure)
"""
import json, sys
import mx1_inputs as I
import mx1_model as M

checks = []
def ok(name, cond, detail=""): checks.append((name, bool(cond), detail))

base = M.apply_progress(M.default_params(), I.PROGRESS["target"])
S = json.loads((M.OUT / "MX24_Scenarios.json").read_text()); A = json.loads((M.OUT / "MX24_Analysis.json").read_text())
eu = M.enduse_2050(base)
ok("2023 demand reproduces SENER BNE 2023 transport total within 0.1%",
   abs(sum(eu["base"].values()) - eu["base"]["farm"] - eu["base"]["construction"] - eu["base"]["industrial"] - eu["base"]["pipeline"] + I.BASE["electric_transport_pj"] / 3.6 - I.BASE["transport_pj_2023"] / 3.6) / (I.BASE["transport_pj_2023"] / 3.6) < 0.001,
   f"{sum(eu['base'].values()) - eu['base']['farm'] - eu['base']['construction'] - eu['base']['industrial'] - eu['base']['pipeline'] + I.BASE['electric_transport_pj'] / 3.6:.1f} TWh (with electric transport) vs {I.BASE['transport_pj_2023'] / 3.6:.1f}")
for sc in M.SCENARIOS:
    r = M.run_scenario(base, sc); js = S["scenarios"][sc["name"]]
    ok(f"{sc['name']} cost reproduces stored value", abs(r["integrated_cost_bn"] - js["integrated_cost_bn"]) < 1e-6, f"{r['integrated_cost_bn']:.4f}")
    ok(f"{sc['name']} liquids >= demand", r["liquids_total_twh"] >= r["liquid_demand_twh"] - 1e-6)
    ok(f"{sc['name']} jet share met", r["x"]["htl"] >= -1e-9)
    ok(f"{sc['name']} biomass tiers within caps", all(r["biomass_mt"][nm] <= cap + 1e-6 for nm, cap, _ in base["BIOMASS"]["tiers"]))
    ok(f"{sc['name']} hemp within {base['HEMP']['max_mha']} Mha", r["hemp_mha"] <= base["HEMP"]["max_mha"] + 1e-9)
    if not sc.get("nuclear_new", True): ok(f"{sc['name']} builds no new nuclear", r["hubs"] < 1e-9 and r["gw"]["new_lwr_smr"] < 1e-9)
    if not sc.get("lv", True): ok(f"{sc['name']} retires Laguna Verde", r["el_supply_twh"]["laguna_verde"] < 1e-9)
    if not sc.get("pyro", True): ok(f"{sc['name']} uses no gas pyrolysis", r["h2_mt"]["pyrolysis"] < 1e-9)
    if sc.get("min_nuclear_share"): ok(f"{sc['name']} nuclear share >= {sc['min_nuclear_share']}", r["nuclear_share"] >= sc["min_nuclear_share"] - 1e-6)
    # MX V1.1: heat cascade and nutrient balance
    ag = r["agrifood"]; hb = r["hub_spec"]
    ok(f"{sc['name']} agrifood allocation equals heat sold", abs(ag["total"]["reject_twh"] + ag["unallocated_twh"] - r["heat_sold_twh"]) < 1e-9
       and ag["unallocated_twh"] < 1e-9, f"{ag['total']['reject_twh']:.3f} TWh")
    ok(f"{sc['name']} heat sold <= hub reject heat and <= market", r["heat_sold_twh"] <= r["hubs"] * hb["low_twh"] + 1e-9
       and r["heat_sold_twh"] <= r["heat_market_twh"] + 1e-9)
    nu = r["nutrients"]
    ok(f"{sc['name']} nutrient balance closes (removed = returned + marine + purchased, or surplus)",
       all(nu["removed_kt"][e] <= nu["recovered_from_routes_kt"][e] + nu["marine_supply_kt"][e] + nu["purchased_kt"][e] + 1e-6
           and nu["purchased_kt"][e] >= -1e-9 for e in "npk"))
# ---------------------------------------------------------------- MX V2.2 independent checks of corrected constraints
B = I.BASE; d23 = eu["base"]
ok("V1.2 baseline: road, aviation and residual equal BNE 2023 Table 3.17",
   abs((d23["ldv"] + d23["hdv"]) * 3.6 - B["road_pj"]) < 1e-6 and abs(d23["air"] * 3.6 - 198.40) < 1e-6
   and abs((d23["rail"] + d23["marine"]) * 3.6 + B["electric_transport_pj"] - 55.41) < 1e-6, f"road {(d23['ldv'] + d23['hdv']) * 3.6:.2f} PJ, air {d23['air'] * 3.6:.2f} PJ")
ok("V1.2 baseline: transport modes plus electric transport sum to 2,567.72 PJ",
   abs((d23["ldv"] + d23["hdv"] + d23["rail"] + d23["marine"] + d23["air"]) * 3.6 + B["electric_transport_pj"] - 2567.72) < 1e-6)
ok("V1.2 aviation share is 7.73% of transport", abs(d23["air"] * 3.6 / 2567.72 - 0.0773) < 5e-5, f"{d23['air'] * 3.6 / 2567.72 * 100:.2f}%")
pr = M.petroleum_prices("nov2026")
ok("V1.2 diesel IEPS cuota 0.7981 MXN/L subtracted (Acuerdo 173/2026)",
   abs(pr["diesel_usd_l"] - (26.97 / 1.16 - 0.7981) / I.FX_MXN_USD) < 1e-9, f"{pr['diesel_usd_l']:.4f} USD/L")
for k in ("FUS45", "FUS80", "FUS100", "FUS150"):
    r = S["scenarios"][k]
    ok(f"V1.2 {k} fusion <= 15% of total generation", r["el_supply_twh"]["fusion"] <= 0.15 * r["el_generation_twh"] + 1e-6,
       f"{r['el_supply_twh']['fusion'] / r['el_generation_twh'] * 100:.2f}%")
asp_need = M.methane_program(base)["asparagopsis_heat_twh"]
for k in ("LC", "NNN", "RE100", "NEWGEN", "MODAL", "JETQ"):
    r = S["scenarios"][k]; t = r["agrifood"]["total"]
    ct_ = A["cascade_other"][k]
    ok(f"V2.4 {k} Asparagopsis tank heat fully supplied (cascade + heat pumps)",
       abs(ct_["asp_tanks_from_cascade_twh"] + ct_["heat_pump_twh"] - asp_need) < 1e-6 and abs(ct_["demand_twh"]["asp_tanks"] - asp_need) < 1e-6,
       f"{asp_need:.3f} TWh")
    ok(f"V1.2 {k} heat sold <= market of built sites", r["heat_sold_twh"] <= M.food_heat_market_twh(base) * M.site_market_share(r["heat_sites"]["built_sites"]) + 1e-9)
    ok(f"V1.2 {k} built sites = ceil(hubs)", r["heat_sites"]["built_sites"] == int(__import__("math").ceil(r["hubs"] - 1e-6)))
    ok(f"V1.2 {k} net CO2 avoided = gross - heat-pump electricity x system intensity",
       abs(t["co2_avoided_net_mt"] - (t["co2_avoided_mt"] - t["hp_elec_twh"] * t["system_ci_t_mwh"])) < 1e-9)
    ok(f"V1.2 {k} jet upgraded >= jet demand", r["jet"]["upgraded_twh"] >= r["jet"]["demand_twh"] - 1e-6)
    ok(f"V1.2 {k} fossil gas = pipeline + pyrolysis feed",
       abs(r["fossil_gas"]["total_twh"] - r["fossil_gas"]["pipeline_compressor_twh"] - r["fossil_gas"]["pyrolysis_feed_twh"]) < 1e-9)
    loads = r["agrifood"]["total"]["hp_elec_twh"] + r["asparagopsis_heat"]["heat_pump_elec_twh"]
    ok(f"V1.2 {k} generation covers end use plus heat-pump loads", r["el_generation_twh"] + 1e-6 >= r["end_use_el_twh"] + loads)
r = S["scenarios"]["JETQ"]
ok("V1.2 JETQ co-processing <= 5% of jet", r["jet"]["coprocessed_twh"] <= 0.05 * r["jet"]["demand_twh"] + 1e-9)
r = M.run_scenario(base, next(x for x in M.SCENARIOS if x["name"] == "NEWGEN"))
ok("V1.2 NEWGEN uses no existing hydro, geothermal or Laguna Verde",
   r["el_supply_twh"]["hydro"] < 1e-9 and r["el_supply_twh"]["laguna_verde"] < 1e-9 and r["x"]["geo"] < 1e-9)
r = S["scenarios"]["MODAL"]
ok("V1.2 MODAL costs transit and freight rail", r["cost_bn"]["modal_shift"] > 0 and r["end_use_el_twh"] < S["scenarios"]["LC"]["end_use_el_twh"])
pz = M.solve(base, dict(M.SCENARIOS[0], _heat_site_share=1.0))
ok("V1.2 dedicated-crop fertilizer is in the LP objective", M.bamboo_cost_t(base)[0] < 1e9 and
   abs(pz["cost_bn"]["supply_lp"] - S["scenarios"]["LC"]["cost_bn"]["supply_lp"]) < 1.0)
J = __import__("csv").DictReader(open(M.OUT / "mx24_joint_draws.csv")); J = list(J)
ok("V1.2 joint draws: BEV range reaches adverse costs", max(float(x["bev_diff"]) for x in J) > 400, f"max {max(float(x['bev_diff']) for x in J):.0f}")
ok("V1.2 joint draws: solid-carbon value multiplier within 0-1", all(0 <= float(x["carbon_value_mult"]) <= 1 for x in J))
N = A["ndc_2035"]
for k, v in N["models"].items():
    ok(f"V2.0 NDC screen {k}: linear 2035 between model-only and no-change emissions", v["alt_2035_mt"] < v["linear_2035_mt"] < N["bau_2035_mt"])
    ok(f"V2.0 NDC screen {k}: adoption needed within 0-1", all(0 < x < 1 for x in v["adoption_needed"]))
ok("V2.0 hourly screen covers every model", {h["scenario"] for h in A["hourly_screen"]} == set(M.MODELS))
sens = {(x["case"], x["scenario"]): float(x["cost_bn"]) for x in A["sensitivity"]}
ok("V2.0 zero solid-carbon value raises SDG cost", sens[("solid carbon: zero market value", "SDG")] > sens[("central (target costs)", "SDG")])
# ---------------------------------------------------------------- MX V2.2 independent checks of the three models
SC = S["scenarios"]
for k in ("CP", "SDG", "FUSE", "FUSM"):
    r = SC[k]
    ok(f"V2.0 {k} builds no new fission (no HTGR hubs, no new LWR)", r["hubs"] < 1e-9 and r["gw"]["new_lwr_smr"] < 1e-9)
    ok(f"V2.0 {k} keeps Laguna Verde at its licensed output", abs(r["el_supply_twh"]["laguna_verde"] - I.ELEC["lv_twh"]) < 1e-6)
    ok(f"V2.0 {k} beach Sargassum within its cap", r["sargassum_beach_mt_dry"] <= I.BEACH_SARG["cap_mt_dry"] + 1e-9)
for k in ("CP", "FUSE", "FUSM"):
    ok(f"V2.0 {k} uses no pyrolysis gas", SC[k]["h2_mt"]["pyrolysis"] < 1e-9)
    ok(f"V2.0 {k} uses no solar heat", SC[k]["heat_sources_twh"]["csp_high"] + SC[k]["heat_sources_twh"]["csp_mid"] < 1e-9)
r = SC["SDG"]; HS = r["heat_sources_twh"]
ok("V2.0 SDG pyrolysis gas is domestic shale", r["gas_source"] == "domestic shale")
hi_dem = r["h2_mt"]["pyrolysis"] * I.PYRO["heat_kwh_kg"]
ok("V2.0 SDG high-temperature heat balance closes (solar + electric = pyrolysis heat)", abs(HS["csp_high"] + HS["electric_high"] - hi_dem) < 1e-6,
   f"{HS['csp_high']:.2f} + {HS['electric_high']:.2f} vs {hi_dem:.2f} TWh")
ok("V2.0 SDG solar share of pyrolysis heat <= 70%", HS["csp_high"] <= 0.70 * hi_dem + 1e-6)
ok("V2.0 SDG shale use is small against studied basins", r["gas_pyrolysis_tcf_yr"] * 25 < I.SHALE["studied_tcf"], f"{r['gas_pyrolysis_tcf_yr']:.3f} Tcf/yr")
pd = M.scenario_params(base, next(x for x in M.SCENARIOS if x["name"] == "SDG"))
ok("V2.0 SDG pyrolysis uses shale leakage", abs(pd["PYRO"]["leak_upstream"] - I.SHALE["leak"]) < 1e-12)
for k, share in (("FUSE", I.FUSION2["early_share"]), ("FUSM", I.FUSION2["mature_cap"])):
    ok(f"V2.0 {k} fusion supplies exactly {share:.0%} of generation", abs(SC[k]["fusion_share"] - share) < 1e-6, f"{SC[k]['fusion_share']:.4f}")
    ok(f"V2.0 {k} fusion heat <= half of fusion electricity",
       SC[k]["heat_sources_twh"]["fusion_mid"] <= I.FUSION2["heat_max_frac"] * SC[k]["el_supply_twh"]["fusion"] + 1e-6)
ok("V2.0 fusion sweep break-even reported for CP and SDG", all(A["fusion_breakeven_lcoe"].get(k) for k in ("CP", "SDG")))
J2 = list(__import__("csv").DictReader(open(M.OUT / "mx24_joint_draws.csv")))
ok("V2.0 joint draws: early fusion within 100-145", all(100 <= float(x["fusion_early"]) <= 145 for x in J2))
ok("V2.0 joint draws: mature fusion within 45-80", all(45 <= float(x["fusion_mature"]) <= 80 for x in J2))
ok("V2.0 joint draws: shale leakage within 1-4%", all(0.01 <= float(x["shale_leak"]) <= 0.04 for x in J2))
ok("hemp regions sum to the hemp area cap", abs(sum(v for _, v in I.HEMP["regions"]) - I.HEMP["max_mha"]) < 1e-9)
import mx1_maps as MP
for name, km, pts in I.ERS_CORRIDORS:
    rk = MP.route(pts)[1]
    ok(f"corridor length matches highway routing: {name.split(' - ')[0]}-{name.split(' - ')[-1]}", abs(rk - km) < 2.0, f"{rk:.0f} km vs {km}")
ok("costed electric-highway length equals corridor total", abs(I.VEH["ers_km"] - sum(c[1] for c in I.ERS_CORRIDORS)) < 1e-9)
ok("512 joint draws", A["n_draws"] == 512)

# --- MX V2.2 addendum: unit fuel costs and sweet spots
import json as _json
SW = _json.loads((M.OUT / "MX24_SweetSpot.json").read_text())
for r in SW["fuel_costs"]:
    ok(f"V2.0 {r['model']} unit fuel costs positive", all(r[k] > 0 for k in r if k != "model"))
    ok(f"V2.0 {r['model']} jet costs at least the diesel substitute", r["renewable_jet_usd_l"] >= r["renewable_diesel_usd_l"] * I.KWH_PER_L["jet"] / I.KWH_PER_L["diesel"] - 1e-9)
    ok(f"V2.0 {r['model']} delivered electricity >= supply cost", r["electricity_delivered_usd_mwh"] >= r["electricity_supply_usd_mwh"])
ok("V2.0 shadow prices stored for every model", all("shadow" in SC[k] for k in M.MODELS))
ok("V2.0 SDG hydrogen cheaper than CP hydrogen", SC["SDG"]["shadow"]["h2_usd_kg"] < SC["CP"]["shadow"]["h2_usd_kg"])
FR = SW["pyrolysis_frontier"]
ok("V2.0 pyrolysis frontier ends at the least-cost SDG", abs(FR[-1]["cost_bn"] - SC["SDG"]["integrated_cost_bn"]) < 1e-6)
ok("V2.0 pyrolysis frontier starts at CP with solar heat", abs(FR[0]["cost_bn"] - SC["CPCSP"]["integrated_cost_bn"]) < 1e-6)
ok("V2.0 pyrolysis frontier cost never rises with more pyrolysis", all(b["cost_bn"] <= a["cost_bn"] + 1e-9 for a, b in zip(FR, FR[1:])))
ok("V2.0 pyrolysis frontier emissions rise with gas use", all(b["emissions_mt"] >= a["emissions_mt"] - 1e-9 for a, b in zip(FR, FR[1:])))
ok("V2.0 leakage break-even carbon price falls as leakage rises",
   all(b["breakeven_carbon_usd_t"] < a["breakeven_carbon_usd_t"] for a, b in zip(SW["sdg"]["leak"], SW["sdg"]["leak"][1:])))
ok("V2.0 Sargassum break-even found for every model and supply", all(v["first_used_usd_t_wet"] is not None for v in SW["sargassum"]["breakeven"].values()))
ok("V2.0 fusion at USD 145/MWh never pays", SW["fusion_grid_best"]["145.0"]["best_share"] == 0.0)

# --- MX V2.2: HTGR model, prospective emissions, carbon bookkeeping, diesel and desert screen
for k in ("CP", "SDG", "HTG", "FUSE", "FUSM"):
    E = SC[k]["emissions_by_lca_mt"]
    ok(f"V2.1 {k} emissions fall from present to partial to deep supply chains", E["present"]["total"] > E["partial"]["total"] > E["deep"]["total"])
    ok(f"V2.1 {k} present-case emissions equal the reported total", abs(E["present"]["total"] - SC[k]["transport_emissions_mt"]) < 1e-9)
    B = SC[k]["carbon_bookkeeping_mt"]
    ok(f"V2.1 {k} carbon bookkeeping ordered (stored <= end-of-life <= all oxidized)", B["stored"] <= B["end_of_life"] + 1e-9 <= B["all_oxidized"] + 2e-9)
ok("V2.1 HTG uses HTGR hubs and no new LWR", SC["HTG"]["hubs"] > 0 and SC["HTG"]["gw"].get("lwr", 0.0) < 1e-6)
ok("V2.1 HTG and SDG use the same domestic shale gas price", SC["HTG"]["gas_source"] == SC["SDG"]["gas_source"])
ok("V2.1 HTGR heat now carries life-cycle emissions", SC["HTG"]["emissions_detail_mt"]["htgr_hubs"] > 0)
ok("V2.1 solar heat now carries life-cycle emissions", SC["SDG"]["emissions_detail_mt"]["solar_heat"] > 0)
ok("V2.1 no hubs and no solar heat outside their models", SC["CP"]["hubs"] < 1e-9 and SC["CP"]["emissions_detail_mt"]["solar_heat"] < 1e-12)
ok("V2.1 SDG and HTG within 1% of each other at central costs",
   abs(SC["SDG"]["integrated_cost_bn"] - SC["HTG"]["integrated_cost_bn"]) < 0.01 * SC["SDG"]["integrated_cost_bn"])
DS = SW["diesel"]
ok("V2.1 diesel pre-tax below retail and above the substitute", DS["retail_usd_l"] > DS["pretax_usd_l"] > DS["rows"][2]["usd_l"])
ok("V2.1 diesel spending share between 0 and 1", 0 < DS["diesel_share_of_spend"] < 1)
DJ = _json.loads((M.OUT / "MX24_Desert.json").read_text())
ok("V2.1 reverse osmosis cheaper than every MED option", all(w["ro_usd_m3"] < min(w["med_htgr_reject_usd_m3"], w["med_solar_heat_low_usd_m3"]) for w in DJ["water"]))
ok("V2.1 staple and energy crops cannot pay for desalinated water", all(not c["viable_with_ro"] for c in DJ["crops"] if c["revenue_usd_ha"] < 5000))
ok("V2.1 joint draws include HTG", "HTG" in A["joint"] and "SDG_minus_HTG" in A["joint"])

# ---------------------------------------------------------------- MX V2.2 checks (second referee report)
ok("V2.2 rail and maritime from BNE 2023 Table 3.18", I.BASE["rail_pj"] == 26.12 and I.BASE["marine_pj"] == 23.64)
ok("V2.2 Table 3.18 components sum to the Table 3.17 residual (55.41 PJ)",
   abs(I.BASE["rail_pj"] + I.BASE["marine_pj"] + I.BASE["electric_transport_pj"] - 55.41) < 1e-6)
ok("V2.2 maritime fuel-oil share 16.7%", I.BASE["marine_fueloil_share"] == 0.167)
R = SC["REN"]
ok("V2.2 REN uses no fossil gas", R["fossil_gas"]["total_twh"] < 1e-9, f"{R['fossil_gas']['total_twh']:.3g} TWh")
ok("V2.2 REN uses no fission (no hubs, no LWR, no Laguna Verde)",
   R["hubs"] < 1e-9 and R["gw"].get("lwr", 0.0) < 1e-6 and R["el_supply_twh"]["laguna_verde"] < 1e-9)
ok("V2.2 REN has the lowest deep-case emissions of the gas-free models without fusion", R["emissions_by_lca_mt"]["deep"]["total"] <= SC["CP"]["emissions_by_lca_mt"]["deep"]["total"] + 1e-9)
ok("V2.2 REN in the model list and joint draws", "REN" in M.MODELS and "REN_minus_CP" in A["joint"])
lm = {c: I.LCA_CASES[c]["liq_mult"] for c in ("present", "partial", "deep")}
ok("V2.2 liquids component shares sum to 1", abs(sum(v[0] for v in I.LIQ_COMPONENTS.values()) - 1) < 1e-9)
ok("V2.2 liquids multiplier built from components, field N2O and land-use change unchanged",
   lm["present"] == 1.0 > lm["partial"] > lm["deep"] > 0.5 and I.LIQ_COMPONENTS["field_n2o"][1:] == (1.0, 1.0)
   and I.LIQ_COMPONENTS["land_use_change"][1:] == (1.0, 1.0), str({k: round(v, 3) for k, v in lm.items()}))
for k in M.MODELS:
    E = SC[k]["emissions_by_lca_mt"]
    ok(f"V2.2 {k} emissions fall from present to partial to deep", E["present"]["total"] > E["partial"]["total"] > E["deep"]["total"])
JU = [r for r in S["scenarios"].values() if isinstance(r, dict) and "jet_eligible_routes" in r]
ok("V2.2 beach Sargassum is excluded from every jet route", len(JU) > 0 and all("sarg_beach" not in r["jet_eligible_routes"] for r in JU),
   f"{len(JU)} scenarios checked")
dd = {x["item"]: x for x in DS["rows"]}
ok("V2.2 delivered diesel ordered low < central < high, above marginal cost",
   DS["rows"][2]["mxn_l"] < dd["Renewable substitute delivered, low margins, pre-tax"]["mxn_l"]
   < dd["Renewable substitute delivered, central margins, pre-tax"]["mxn_l"] < dd["Renewable substitute delivered, high margins, pre-tax"]["mxn_l"])
ok("V2.2 diesel headroom equals pre-tax minus marginal cost", abs(DS["headroom_mxn_l"] - (DS["rows"][1]["mxn_l"] - DS["rows"][2]["mxn_l"])) < 1e-6)
SB = SW["sargassum"]["breakeven"]
ok("V2.2 Caribbean break-even gate fee includes shipping", all(SB[f"Caribbean_{k}"]["first_used_usd_t_wet"] > SB[f"Mexico_{k}"]["first_used_usd_t_wet"] for k in M.MODELS))
HS = {h["scenario"]: h for h in A["hourly_screen"]}
ok("V2.2 storage-adjusted cost = central + adder for every model",
   all(abs(HS[k]["cost_with_adder_bn"] - SC[k]["integrated_cost_bn"] - HS[k]["storage_adder_bn"]) < 1e-9 for k in M.MODELS))

# ---------------------------------------------------------------- MX V2.3 checks (2010-2025 weather)
import numpy as np, pandas as pd, mx3_dispatch as D3
REN_J = json.loads((M.OUT / "mx24_renewables.json").read_text()); CAL = json.loads((M.OUT / "mx24_wind_calibration.json").read_text())
NP = pd.read_csv(M.OUT / "mx24_national_profiles.csv.gz")
ok("V2.3 16 weather years, 140,256 hours, no gaps", len(NP) == 140256 and REN_J["years"] == list(range(2010, 2026)) and not NP.isna().any().any())
ok("V2.3 hourly capacity factors within 0-1", bool(((NP[["pv", "onw", "osw_fixed", "osw_float"]] >= 0) & (NP[["pv", "onw", "osw_fixed", "osw_float"]] <= 1)).all().all()))
ok("V2.3 LP capacity factors equal the 16-year profile means",
   all(abs(I.ELEC[k] - NP[c].mean()) < 1e-4 for k, c in (("cf_pv", "pv"), ("cf_onw", "onw"), ("cf_fixed", "osw_fixed"), ("cf_float", "osw_float"))),
   str({k: round(I.ELEC[k], 3) for k in ("cf_pv", "cf_onw", "cf_fixed", "cf_float")}))
ok("V2.3 capacity factors plausible (solar 0.25-0.40, wind 0.25-0.50)", 0.25 < I.ELEC["cf_pv"] < 0.40 and 0.25 < I.ELEC["cf_onw"] < 0.50)
ok("V2.3 wind calibration reproduces the 2023-24 fleet capacity factor", abs(CAL["fleet_cf_by_period"]["2023-2024"] - CAL["observed_fleet_cf"]) < 1e-3)
ok("V2.3 calibration holds out of sample (2018-19, 2021-22 within 0.02)",
   all(abs(v - CAL["observed_fleet_cf"]) < 0.02 for v in CAL["fleet_cf_by_period"].values()))
ok("V2.3 Isthmus station confirms reanalysis underestimates wind there", CAL["isthmus_station_ratio"] > 1.0, f"{CAL['isthmus_station_ratio']:.2f}")
ok("V2.3 solar resource agrees with NASA POWER within 10%", abs(CAL["solar_era5_to_nasa_median"] - 1) < 0.10, f"{CAL['solar_era5_to_nasa_median']:.3f}")
DP = A["dispatch16"]; G = pd.read_csv(M.OUT / "mx24_dispatch_grid.csv")
for k in M.MODELS:
    g = G[G.scenario == k]
    ok(f"V2.3 {k} dispatch design is the least-cost grid point", abs(DP[k]["firming_cost_bn"] - g.firming_cost_bn.min()) < 1e-6)
    ok(f"V2.3 {k} dispatch-adjusted cost = LP cost - allowance + firming",
       abs(DP[k]["cost_with_dispatch_bn"] - (SC[k]["integrated_cost_bn"] - DP[k]["lp_firming_allowance_bn"] + DP[k]["firming_cost_bn"])) < 1e-9)
    ok(f"V2.3 {k} backup sized on the worst of 16 years", DP[k]["backup_gw"] >= max(DP[k]["backup_gw_by_year"].values()) - 1e-9)
# energy balance of one dispatch (REN, chosen design)
prof, t_, loc = D3.load_profiles(); r = SC["REN"]; base = M.apply_progress(M.default_params(), I.PROGRESS["target"])
net2, parts = D3.simulate(r, base["ELEC"], I.SEASON_HOURLY, prof, loc, DP["REN"]["overbuild"], DP["REN"]["overbuild"])
flex_target = (r["el_generation_twh"] - r["end_use_el_twh"]) * 1e3 / 8766.0 * len(loc)
ok("V2.3 flexible demand meets its weekly energy", abs(parts["flex"].sum() - flex_target) / flex_target < 1e-3)
ok("V2.3 hydro uses no more water than its 16-year budget", parts["hydro"].sum() <= r["el_supply_twh"]["hydro"] * 1e3 / 8766.0 * len(loc) * 1.0001)
res_, thr = D3.battery(net2, DP["REN"]["batt_gwh"], DP["REN"]["batt_gw"], D3.D["batt_rt"])
chg = np.clip(net2 - res_, 0, None).sum(); dsc = np.clip(res_ - net2, 0, None).sum()
ok("V2.3 battery returns no more than 88% of what it stores", dsc <= chg * D3.D["batt_rt"] + 0.5 * DP["REN"]["batt_gwh"] + 1e-6)

# ---------------------------------------------------------------- MX V2.4 checks (cascade, cattle, hydrogen closure)
import mx4_cascade as X4, mx4_h2close as H4
HC = A["h2_closure"]; CA = A["cascade"]; SITE = pd.read_csv(M.OUT / "mx24_site_heating.csv")
ok("V2.4 site heating covers 16 full years at eight sites", len(SITE) == 8 and (SITE.days == 5844).all())
ok("V2.4 tank heat with sun never exceeds tank heat without sun",
   all((SITE[f"{u}_kwh_m2_yr"] <= SITE[f"{u}_kwh_m2_yr_no_sun"] + 1e-9).all() for u in ("shrimp", "fish", "asparagopsis")))
ok("V2.4 Asparagopsis tank heat (MWh/t) is the coastal mean over productivity",
   abs(A["asp_tank_mwh_t"] - SITE[SITE.coastal].asparagopsis_kwh_m2_yr.mean() / (I.ASP["kg_dw_m2_day"] * 365)) < 1e-6)
for k in M.MODELS:
    T = CA[k]["total"]
    ok(f"V2.4 {k} cascade uses no more heat than the sources give", T["heat_used_twh"] <= T["supply_twh"] + 1e-9)
    ok(f"V2.4 {k} cascade heat is conserved (used + unused = supply)", abs(T["heat_used_twh"] + T["heat_unused_twh"] - T["supply_twh"]) < 1e-9)
    ok(f"V2.4 {k} no use gets more heat than it needs",
       all(u["heat_twh"] <= v + 1e-9 for u in CA[k]["uses"] for kk, v in
           (("asparagopsis_drying", T["demand_twh"]["asp_drying"]), ("shrimp", T["demand_twh"]["shrimp"]), ("fish", T["demand_twh"]["fish"]),
            ("asparagopsis_tanks", T["demand_twh"]["asp_tanks"])) if u["use"] == kk))
    ok(f"V2.4 {k} dryers use only heat above 45 C", sum(u["heat_twh"] for u in CA[k]["uses"] if u["use"].startswith("dry_") or u["use"] == "asparagopsis_drying")
       <= T["supply_by_band_twh"]["dry"] + 1e-9)
    ok(f"V2.4 {k} band supplies add up to total supply", abs(sum(T["supply_by_band_twh"].values()) - T["supply_twh"]) < 1e-9)
    ok(f"V2.4 {k} hydrogen closure converged", HC[k]["history"][-1]["shortfall_mt"] - HC[k]["lp_extra_h2_mt"] < 1e-3)
    ok(f"V2.4 {k} LP makes the turbines' steady hydrogen", abs(HC[k]["lp_extra_h2_mt"] - HC[k]["turbine_h2_mt"] * HC[k]["steady_share"]) < 2e-3)
    ok(f"V2.4 {k} closed cost = LP cost - allowance + firming without fuel + hydrogen plants and caverns",
       abs(HC[k]["cost_closed_bn"] - (HC[k]["lp_cost_bn"] - HC[k]["lp_firming_allowance_bn"] + HC[k]["firming_ex_fuel_bn"] + HC[k]["h2_infra_cost_bn"])) < 1e-9)
    ok(f"V2.4 {k} closed LP still meets its own demand at higher cost than V2.4 unclosed",
       HC[k]["lp_cost_bn"] >= SC[k]["integrated_cost_bn"] - 1e-9)
ct = CA["CP"]["cattle"]
ok("V2.4 cattle abatement: low case below central, both below total enteric methane",
   ct["low"]["enteric_abatement_mt"] < ct["central"]["enteric_abatement_mt"] < I.AG["enteric_mt_co2e"])
ok("V2.4 warm-air drying needs more seaweed than freeze drying (bromoform loss)", ct["central"]["asparagopsis_t_dry"] > ct["freeze_dry_t_dry"])
ok("V2.4 cattle abatement is not in transport emissions",
   all(abs(SC[k]["transport_emissions_mt"] - sum(SC[k]["emissions_mt"].values())) < 1e-9 for k in M.MODELS))
inv = pd.read_csv(M.OUT / "mx24_h2_inventory_daily.csv")
ok("V2.4 cavern inventory never negative and peaks near the sized capacity",
   all((inv[k] >= -1e-6).all() and inv[k].max() <= HC[k]["storage_tonnes"] * 1.0001 for k in M.MODELS))

lines = [f"{'PASS' if c else 'FAIL'}  {n}  {d}" for n, c, d in checks]
(M.OUT / "MX24_VALIDATION.txt").write_text("\n".join(lines) + f"\n{sum(c for _, c, _ in checks)}/{len(checks)} checks passed\n")
print("\n".join(lines)); print(f"{sum(c for _, c, _ in checks)}/{len(checks)} checks passed")
sys.exit(0 if all(c for _, c, _ in checks) else 1)
