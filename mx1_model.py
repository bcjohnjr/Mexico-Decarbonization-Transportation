"""Mexico transport-energy system MX V2.2: annual least-cost linear programme for 2050 (HiGHS via SciPy) plus
accounting modules.  Screening model, not a forecast.  Flat layout: results are written next to the scripts.

    python mx1_model.py        -> MX31_Scenarios.json, mx31_scenarios.csv
"""
from __future__ import annotations
import copy, json, math, csv
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
import mx1_inputs as I
import mx5_nutrients as N5

OUT = Path(__file__).resolve().parent
crf = lambda r, n: r / (1 - (1 + r) ** -n)


def default_params():
    names = ["BASE", "GROWTH", "ENDUSE", "ELEC", "HTGR", "PYRO", "GAS", "ELECTROLYSIS", "NUCLEAR_H2", "H2_DELIVERY",
             "BIOMASS", "BAMBOO", "HEMP", "ROUTES", "SARGASSUM", "SEAWEED_PROCESS", "LOGISTICS", "VEH", "FOOD", "AG", "FUSION",
             "AGRIFOOD", "AGRIFOOD_TECH", "FUELS", "NPK_CROPS", "NPK_RECOVERY", "FERT_PRICE", "CSP", "BEACH_SARG", "SHALE"]
    p = {n: copy.deepcopy(getattr(I, n)) for n in names}
    p["CARBON"] = [list(m) for m in I.CARBON_MARKETS]
    p["yield_level"] = 1; p["reactor_case"] = "central"; p["bev_diff"] = I.BEV_DIFF["target"]
    return p


def set_lever(p, key, value):
    parts = key.split("."); d = p[parts[0]]
    for k in parts[1:-1]: d = d[k]
    d[parts[-1]] = value


def apply_progress(p, f):
    """cost = reference + f x (lower endpoint - reference) for each lever (as in U.S. V9.19)."""
    p = copy.deepcopy(p)
    for k, (ref, lo) in I.COST_LEVERS.items(): set_lever(p, k, ref + f * (lo - ref))
    return p


# ============================================================================================ costs of supply
def pv_lcoe(E):  return (E["pv_capex_kw"] * crf(E["wacc"], E["life"]) + E["pv_fom_kw"]) / (8.76 * E["cf_pv"])
def onw_lcoe(E): return (E["onw_capex_kw"] * crf(E["wacc"], E["life"]) + E["onw_fom_kw"]) / (8.76 * E["cf_onw"])


def firming_allowance_bn(E, r):
    """MX V2.7: the firming allowance the annual LP actually charges, which the hourly dispatch replaces: 1.25 x vre_firming on
    solar, 1.0 x on onshore wind, 0.5 x on offshore wind (solve(): cost vector) plus modelled firm storage. USD bn/yr."""
    s = r["el_supply_twh"]
    return (E["vre_firming"] * (1.25 * s["solar"] + s["onshore_wind"] + 0.5 * s["offshore_wind"]) + E["storage_firm"] * r["storage_firm_twh"]) / 1e3


def reactor_cost(case="central", n_units=I.GLOBAL_HTGR_UNITS_2050):
    c = I.REACTOR_COST[case]; foak = c["boak_kwe"] * c["foak_mult"]; b = math.log2(1 - c["learning"])
    avg = foak * (n_units ** (b + 1)) / ((b + 1) * n_units)
    return dict(case=case, n_units=n_units, foak_kwe=foak, fleet_avg_kwe=avg,
                fleet_avg_kwt_with_idc=avg * (1 + c["idc"]) * I.HTGR["kwe_per_kwt"])


def hub(p, capex_kwt):
    H = p["HTGR"]; hrs = 8760 * H["cf"]
    q_pyro, q_mid, q_dry = H["mwt"] * H["f_pyro"], H["mwt"] * H["f_mid"], H["mwt"] * H["f_dry"]
    steam = H["mwt"] - q_pyro
    mwe = H["eta_cond"] * steam - H["z_mid"] * q_mid - H["z_dry"] * q_dry
    reject = steam - mwe - q_mid - q_dry
    cost = (H["mwt"] * 1000 * capex_kwt * p.get("capex_mult", 1.0) * crf(H["wacc"], H["life"]) + H["mwt"] * 1000 * H["fom_kwt_yr"]
            + H["mwt"] * hrs * H["fuel_mwhth"]) / 1e9
    return dict(mwt=H["mwt"], mwe=mwe, pyro_twh=q_pyro * hrs / 1e6, mid_twh=q_mid * hrs / 1e6, dry_twh=q_dry * hrs / 1e6,
                el_twh=mwe * hrs / 1e6, low_twh=reject * H["f_low_use"] * hrs / 1e6, cost_bn=cost, capex_kwt=capex_kwt)


def pyro_cost_per_kg(p):
    P = p["PYRO"]; kw = I.H2_LHV_KWH_KG / (8760 * 0.93)
    plant = kw * P["capex_kw_h2"] * (crf(0.07, P["life"]) + P["fom"]) + P["boost_heater_cost_kg"]
    gas = P["kg_ch4_per_kg_h2"] * 55.5 / 1055.06 * (p["GAS"]["price_mmbtu"] + p["GAS"]["delivery_mmbtu"])
    return plant, gas


def pyro_elec(p):
    P = p["PYRO"]
    if p.get("vhtr") or p.get("solar_pyro"): return P["elec_kwh_kg"]
    return P["elec_kwh_kg"] + (P["heat_kwh_kg"] - P["reactor_preheat_kwh_kg"]) / P["boost_eff"]


def pyro_heat(p): return p["PYRO"]["heat_kwh_kg"] if (p.get("vhtr") or p.get("solar_pyro")) else p["PYRO"]["reactor_preheat_kwh_kg"]


def h2_pyro_ci(p):
    P = p["PYRO"]; ch4 = P["kg_ch4_per_kg_h2"]; L = P["leak_upstream"]
    return ch4 * L / (1 - L) * P["gwp_ch4"] + ch4 * P["upstream_co2_frac"] * 44 / 16 + (ch4 - 4.0) * 44 / 16 + P["h2_leak"] * P["gwp_h2"]


def bamboo_cost_t(p):
    B = p["BAMBOO"]; y = B["yield_t_ha"][p["yield_level"]]
    return (B["establish_usd_ha"] * crf(0.07, B["establish_life"]) + B["land_rent_usd_ha"]) / y + B["harvest_usd_t"] + B["haul_usd_t"], y


def seaweed_zone_economics(p, z):
    S, L = p["SEAWEED_PROCESS"], p["LOGISTICS"]
    y = z[5][p["yield_level"]]; km = z[10]
    farm_ex = S["farm_cost_ref_t"] * (0.4 + 0.6 * S["ref_yield"] / y) * (1 - S["shared_mooring_saving"]) * 0.80
    ha_per_t = 1 / y; passes = 3.0 if "giant" in z[12] else 2.0
    gh_cost_t = L["gh_unit_capex"] * (crf(0.07, L["gh_life"]) + 0.05) * ha_per_t * passes / (3.333 * L["gh_hours"])
    trip_h = 2 * km / (L["vessel_kn"] * 1.852) + L["load_hours"]
    t_dry_vessel = L["vessel_days"] * 24 / trip_h * L["vessel_t"] * L["press_to_dm"]
    vessel_cost_t = L["vessel_capex"] * (crf(0.07, L["vessel_life"]) + L["vessel_om"]) / t_dry_vessel
    vessel_kwh_t = (1 / L["press_to_dm"]) * 2 * km * L["vessel_kwh_tkm"] * (1 - L["vessel_sail_share"]) * 0.6
    drone_cost_t = ha_per_t / 100 / L["drone_km2"] * (L["drone_capex"] * crf(0.07, L["drone_life"]) + L["drone_om_yr"])
    fert = z[7] * S["n_rec"] * I.FERT_PRICE["n"] + S["p"] * S["p_rec"] * I.FERT_PRICE["p"] + S["k"] * S["k_rec"] * I.FERT_PRICE["k"]
    return dict(yield_t_ha=y, biomass_cost_t=farm_ex + gh_cost_t + vessel_cost_t + drone_cost_t, fert_credit_t=fert,
                vessel_kwh_t=vessel_kwh_t, harvester_kwh_t=L["gh_kwh_per_ha_pass"] * passes * ha_per_t)


# ============================================================================================ demand
def demand_2050(p):
    B = p["BASE"]; g = p["GROWTH"]["service_2050"]; P = I.PJ_TWH   # MX V2.2: BNE 2023 Table 3.17 by mode
    rail = B["rail_pj"] * P; marine = B["marine_pj"] * P   # MX V2.2: BNE 2023 Table 3.18 (electric transport left out)
    air = B["air_pj"] * P; ldv = (B["road_gasoline_pj"] + B["road_lpg_pj"]) * P; hdv = B["road_diesel_pj"] * P
    d = dict(ldv=ldv, hdv=hdv, rail=rail, air=air, marine=marine, pipeline=B["pipeline_gas_twh"], farm=B["farm_twh"],
             construction=B["construction_mining_twh"], industrial=B["industrial_trucks_twh"])
    return {k: v * g for k, v in d.items()}, d


def enduse_2050(p):
    d, base = demand_2050(p); E = p["ENDUSE"]; rf = E["re_fuel_share"]
    el, h2, liq = {}, {}, {}
    MS = p.get("modal")   # MX V2.2 modal-shift screen: light-vehicle service to e-buses/BRT/metro, truck freight to electric rail
    if MS:
        el["transit_bus_metro"] = d["ldv"] * MS["ldv_shift"] * MS["bus_energy_ratio"]
        el["rail_freight_shift"] = d["hdv"] * MS["hdv_to_rail"] * MS["rail_energy_ratio"]
        d = dict(d, ldv=d["ldv"] * (1 - MS["ldv_shift"]), hdv=d["hdv"] * (1 - MS["hdv_to_rail"]))
    el["ldv"] = d["ldv"] * E["ldv"]["bev"] * E["r_ldv_bev"]; h2["ldv"] = d["ldv"] * E["ldv"]["fcev"] * E["r_ldv_fcev"]
    liq["ldv"] = d["ldv"] * E["ldv"]["liquid"]
    H = E["hdv"]; re_ = E["r_hdv_elec"]
    el["hdv_ers_wire"] = d["hdv"] * H["ers"] * E["ers_on_wire"] * re_
    el["hdv_ers_battery"] = d["hdv"] * H["ers"] * (1 - E["ers_on_wire"]) * re_
    el["hdv_bev"] = d["hdv"] * H["bev"] * re_; el["hdv_re"] = d["hdv"] * H["re"] * (1 - rf) * re_
    h2["hdv"] = d["hdv"] * H["fcev"] * E["r_hdv_fcev"]; liq["hdv"] = d["hdv"] * (H["liquid"] + H["re"] * rf)
    for seg in ("farm", "construction"):
        S = E[seg]; el[seg] = d[seg] * (S["bev"] + S["re"] * (1 - rf)) * E["r_offroad_elec"]; liq[seg] = d[seg] * (S["liquid"] + S["re"] * rf)
    el["industrial"] = d["industrial"] * E["industrial"]["bev"] * E["r_fork_elec"]; h2["industrial"] = d["industrial"] * E["industrial"]["fcev"] * 0.55
    R = E["rail"]; el["rail"] = d["rail"] * (R["elec"] + R["re"] * (1 - rf)) * E["r_rail_elec"]; liq["rail"] = d["rail"] * (R["liquid"] + R["re"] * rf)
    h2["air"] = d["air"] * E["air"]["h2"]; liq["air"] = d["air"] * E["air"]["saf"]
    el["marine"] = d["marine"] * E["marine"]["elec"] * 0.40; h2["marine"] = d["marine"] * E["marine"]["h2"]; liq["marine"] = d["marine"] * E["marine"]["liquid"]
    pe, pg = (1.0, 0.0) if p.get("pipe_elec") else (E["pipeline"]["elec"], E["pipeline"]["gas"])   # MX V2.2: electrified compressors
    el["pipeline"] = d["pipeline"] * pe * E["r_pipe_elec"]
    return dict(demand=d, base=base, el=el, h2_twh=h2, liq=liq, gas_resid_twh=d["pipeline"] * pg,
                el_total=sum(el.values()), h2_mt_direct=sum(h2.values()) / I.H2_LHV_KWH_KG, liq_total=sum(liq.values()), jet=liq["air"])


# ============================================================================================ petroleum comparator
def petroleum_prices(case):
    """$/MWh pre-tax (resource cost) for each fuel; case scales the liquid prices."""
    R = I.RETAIL_NOV2026
    gas_l = (R["magna_mxn_l"] / (1 + R["vat"]) - R["ieps_magna"]) / I.FX_MXN_USD
    dsl_l = (R["diesel_mxn_l"] / (1 + R["vat"]) - R["ieps_diesel_effective"]) / I.FX_MXN_USD
    mult = {"nov2026": 1.0, "nov2026_midyear_fx": I.FX_MXN_USD / I.FX_MID2026, "0.7x": 0.7, "1.3x": 1.3}[case]
    K = I.KWH_PER_L
    return dict(gasoline=gas_l / K["gasoline"] * 1000 * mult, diesel=dsl_l / K["diesel"] * 1000 * mult,
                jet=I.JET_USD_L / K["jet"] * 1000 * mult, fueloil=I.FUELOIL_USD_L / K["fueloil"] * 1000 * mult,
                lpg=I.LPG_USD_L / K["lpg"] * 1000 * mult, gas=I.PIPE_GAS_USD_MWH, gasoline_usd_l=gas_l, diesel_usd_l=dsl_l)


def petroleum_counterfactual(p, case="nov2026"):
    d, _ = demand_2050(p); B = p["BASE"]; pr = petroleum_prices(case); g = p["GROWTH"]["service_2050"]
    lpg = B["road_lpg_pj"] * I.PJ_TWH * g; gasoline = d["ldv"] - lpg
    fueloil = d["marine"] * p["BASE"]["marine_fueloil_share"]
    fuel = dict(gasoline=gasoline, lpg=lpg, diesel=d["hdv"] + d["rail"] + d["marine"] - fueloil + d["farm"] + d["construction"] + d["industrial"],
                jet=d["air"], fueloil=fueloil, gas=d["pipeline"])
    cost = sum(fuel[k] * pr[k] for k in fuel) / 1e3
    em = sum(fuel[k] * 3.6 * I.PETRO_CI[k] for k in fuel)   # TWh x 3.6 PJ/TWh x g/MJ = kt -> /1e3 below
    return dict(case=case, fuel_twh=fuel, cost_bn=cost, emissions_mt=em / 1e3, prices_usd_mwh=pr)


# ============================================================================================ LP
HX_EFF = 0.95


def solve(p, sc):
    """sc: dict of scenario switches: nuclear_new, lv, pyro, ely, fusion_lcoe, fusion_cap_share, min_nuclear_share,
    force_design, vhtr, post_gas."""
    eu = enduse_2050(p); E = p["ELEC"]; R = p["ROUTES"]; S = p["SEAWEED_PROCESS"]; SG = p["SARGASSUM"]
    rc = reactor_cost(p["reactor_case"]); hb = hub(p, rc["fleet_avg_kwt_with_idc"])
    pl, pg = pyro_cost_per_kg(p); bam_cost, bam_y = bamboo_cost_t(p); HM = p["HEMP"]
    Z = I.SEAWEED; zec = {z[0]: seaweed_zone_economics(p, z) for z in Z}
    names = ["pv", "onw", "hydro", "geo", "geo_new", "lv", "lwr", "stor", "fus", "hubs", "h_pyro", "h_ely", "h_htse", "h_si",
             "bamboo", "hemp_mha", "htl", "pbtl", "cel", "cane_etoh", "atj", "etoh_ldv", "hefa", "hemp_oil_fuel",
             "sarg", "e_heat", "e_dry", "heat_sold", "t2mid", "t2dry", "asp_hub", "asp_hp", "jet_up", "jet_cop",
             "csp_mid", "csp_hi", "e_hi", "fus_heat", "sarg_beach"]
    bkeys = [f"b{j+1}" for j in range(len(p["BIOMASS"]["tiers"]))]
    names += bkeys + [f"osw_{z[0]}" for z in Z] + [f"kh_{z[0]}" for z in Z] + [f"c{j}" for j in range(len(p["CARBON"]))]
    ix = {n: i for i, n in enumerate(names)}; nv = len(names); c = np.zeros(nv)
    firm = E["vre_firming"]
    c[ix["pv"]] = (pv_lcoe(E) + 1.25 * firm) / 1e3; c[ix["onw"]] = (onw_lcoe(E) + firm) / 1e3
    c[ix["hydro"]] = E["hydro_cost"] / 1e3; c[ix["geo"]] = E["geo_cost"] / 1e3; c[ix["geo_new"]] = E["geo_new_cost"] / 1e3
    c[ix["lv"]] = E["lv_cost"] / 1e3; c[ix["lwr"]] = E["lwr_new"] / 1e3; c[ix["stor"]] = E["storage_firm"] / 1e3
    c[ix["fus"]] = (sc.get("fusion_lcoe") or 999.0) / 1e3
    c[ix["hubs"]] = hb["cost_bn"]; c[ix["h_pyro"]] = pl + pg; c[ix["h_ely"]] = p["ELECTROLYSIS"]["capex_cost_kg"]
    c[ix["h_htse"]] = p["NUCLEAR_H2"]["htse"]["capex_cost_kg"]; c[ix["h_si"]] = p["NUCLEAR_H2"]["sulfur_iodine"]["capex_cost_kg"]
    NL = N5.lp_terms(p) if p.get("nutrient_loop", True) else None   # MX V2.5: regional nutrient loop (mx5_nutrients.py)
    for j, (nm, cap, pr) in enumerate(p["BIOMASS"]["tiers"]):
        c[ix[f"b{j+1}"]] = (pr - NL["old_tier_adder"][j] + NL["tier_adder"][j] if NL else pr) / 1e3
    fp = np.array([p["FERT_PRICE"][k] for k in "npk"]); NC = p["NPK_CROPS"]; ret = I.DEDICATED_NPK_RETURN   # MX V2.2 fertilizer
    fert_bam = float(np.dot(NC["bamboo"], fp)) * (1 - ret)
    fert_hemp = (HM["stalk_t_ha"] * float(np.dot(NC["hemp_stalk"], fp)) * (1 - ret) + HM["seed_t_ha"] * float(np.dot(NC["hemp_seed"], fp)))
    if NL:   # MX V2.5: dedicated-crop N, P, K replaced or returned by the cheapest regional option; hemp seed nutrients still bought
        fert_bam = NL["bamboo_adder"]
        fert_hemp = HM["stalk_t_ha"] * NL["stalk_adder"] + HM["seed_t_ha"] * float(np.dot(NC["hemp_seed"], fp))
    c[ix["bamboo"]] = (bam_cost + fert_bam) / 1e3
    c[ix["hemp_mha"]] = (HM["cost_usd_ha"] - HM["seed_t_ha"] * (1 - HM["oil_frac"]) * HM["meal_value_usd_t"] + fert_hemp) / 1e3
    onsite = p["H2_DELIVERY"]["onsite"]
    c[ix["htl"]] = (R["htl"]["cost_t"] + onsite * R["htl"]["h2_kg_t"]) / 1e3
    c[ix["pbtl"]] = (R["pbtl"]["cost_t"] + onsite * R["pbtl"]["h2_kg_t"]) / 1e3
    c[ix["cel"]] = R["ethanol"]["cellulosic_gal_per_t"] * R["ethanol"]["cellulosic_conv_per_gal"] / 1e3
    c[ix["cane_etoh"]] = R["ethanol"]["cane_cost_per_bgal"] / 1e9; c[ix["atj"]] = R["atj"]["conv_per_bgal"] / 1e9
    c[ix["hefa"]] = (R["hefa"]["cost_t"] + onsite * R["hefa"]["h2_kg_t"]) / 1e3
    c[ix["hemp_oil_fuel"]] = (R["hefa_conv_only"] + onsite * R["hefa"]["h2_kg_t"]) / 1e3
    c[ix["sarg"]] = (SG["collect_usd_t"] + SG["arsenic_treat_usd_t"] + SG["htl_cost_t"] + onsite * SG["h2_kg_t"]) / 1e3
    hp_e = heat_sold_elec_per_twh(p); AH = I.ASP_HEAT; JU = I.JET_UPGRADE
    c[ix["e_heat"]] = 2.0 / 1e3; c[ix["e_dry"]] = 8.0 / 1e3
    c[ix["heat_sold"]] = (-8.0 - hp_e * p["AGRIFOOD_TECH"]["elec_usd_mwh"]) / 1e3   # buyers pay for heat-pump electricity
    c[ix["asp_hub"]] = AH["hub_delivery_usd_mwh"] / 1e3; c[ix["asp_hp"]] = AH["hp_equipment_usd_mwh"] / 1e3
    c[ix["jet_up"]] = JU["usd_mwh"] / 1e3
    CS = p["CSP"]; BS = p["BEACH_SARG"]; F2 = I.FUSION2   # MX V2.2
    c[ix["csp_mid"]] = (CS["mid_lcoh"] + CS["site_adder"]) / 1e3; c[ix["csp_hi"]] = (CS["hi_lcoh"] + CS["site_adder"]) / 1e3
    c[ix["e_hi"]] = (3.0 + CS["e_heat_storage_adder"]) / 1e3   # MX V2.2: continuous process heat from variable power needs storage
    c[ix["e_heat"]] = (2.0 + CS["e_heat_storage_adder"]) / 1e3
    c[ix["fus_heat"]] = ((sc.get("fusion_lcoe") or 999.0) * F2["heat_cost_factor"] + 5.0) / 1e3
    c[ix["sarg_beach"]] = (BS["wash_usd_t"] + SG["arsenic_treat_usd_t"] + SG["htl_cost_t"] + onsite * SG["h2_kg_t"] - BS["avoided_disposal_usd_t"]) / 1e3
    c[ix["t2mid"]] = c[ix["t2dry"]] = 2.0 / 1e3
    for z in Z:
        lcoe = E["osw_fixed"] if z[1] == "fixed" else E["osw_floating"]; e = zec[z[0]]
        c[ix[f"osw_{z[0]}"]] = (lcoe + 0.5 * firm) / 1e3
        fc = NL["marine"][z[0]]["credit"] if NL else e["fert_credit_t"]   # MX V2.5: net of concentrating and hauling to farms
        c[ix[f"kh_{z[0]}"]] = (e["biomass_cost_t"] - fc + S["htl_cost_t"] + onsite * S["htl_h2_kg_t"]) / 1e3
    for j, (nm, cap, val) in enumerate(p["CARBON"]): c[ix[f"c{j}"]] = -val / 1e3
    A, b, Aeq, beq = [], [], [], []
    def row(d):
        r = np.zeros(nv)
        for k, v in d.items(): r[ix[k]] += v
        return r
    le = lambda d, rhs: (A.append(row(d)), b.append(rhs)); eq = lambda d, rhs: (Aeq.append(row(d)), beq.append(rhs))
    osw = [f"osw_{z[0]}" for z in Z]; kh = [f"kh_{z[0]}" for z in Z]
    # --- electricity balance (TWh): supply - process loads >= end-use demand
    load = {"h_pyro": pyro_elec(p), "h_ely": p["ELECTROLYSIS"]["kwh_kg"], "h_htse": p["NUCLEAR_H2"]["htse"]["kwh_e_kg"],
            "h_si": p["NUCLEAR_H2"]["sulfur_iodine"]["kwh_e_kg"], "htl": R["htl"]["el_mwh_t"], "pbtl": R["pbtl"]["el_mwh_t"],
            "hefa": R["hefa"]["el_mwh_t"], "hemp_oil_fuel": R["hefa"]["el_mwh_t"], "e_heat": 1.0, "e_dry": 1.0, "cel": 0.25,
            "sarg": SG["el_mwh_t"], "heat_sold": hp_e, "asp_hp": 1.0 / AH["hp_cop"], "e_hi": 1.0, "sarg_beach": SG["el_mwh_t"]}
    for z in Z: load[f"kh_{z[0]}"] = S["htl_el_mwh_t"] + zec[z[0]]["vessel_kwh_t"] / 1000 + (NL["marine"][z[0]]["el_mwh"] if NL else 0.0)
    if NL:   # MX V2.5: evaporator electricity (vapour recompression; cascade heat that displaces it is credited afterwards)
        for j in range(len(p["BIOMASS"]["tiers"])): load[f"b{j+1}"] = NL["tier_el"][j]
        load["bamboo"] = NL["bamboo_el"]; load["hemp_mha"] = HM["stalk_t_ha"] * NL["stalk_el"]
    r_ = dict(load)
    for s_ in ["pv", "onw", "hydro", "geo", "geo_new", "lv", "lwr", "fus"] + osw: r_[s_] = r_.get(s_, 0) - 1
    r_["hubs"] = -hb["el_twh"]
    le(r_, -eu["el_total"] - sc.get("extra_el_twh", 0.0)); RW = {"el": len(A) - 1}   # MX V2.4: + H2 storage compression   # MX V2.2: rows whose shadow prices give unit fuel costs
    gen = ["pv", "onw", "hydro", "geo", "geo_new", "lv", "lwr", "fus"] + osw
    r_ = {s_: -E["max_pv_share"] for s_ in gen}; r_["pv"] += 1; r_["hubs"] = -E["max_pv_share"] * hb["el_twh"]; le(r_, 0.0)
    # firm share of end-use electricity: dispatchable plants or storage
    le({"hydro": -1, "geo": -1, "geo_new": -1, "lv": -1, "lwr": -1, "fus": -1, "stor": -1, "hubs": -hb["el_twh"]},
       -E["min_firm_share"] * eu["el_total"])
    mns = sc.get("min_nuclear_share", 0.0)
    if mns > 0:   # nuclear >= share of all generation
        r_ = {s_: mns for s_ in gen}; r_["hubs"] = mns * hb["el_twh"]
        for k in ("lv", "lwr"): r_[k] -= 1
        r_["hubs"] -= hb["el_twh"]; le(r_, 0.0)
    fcs = sc.get("fusion_cap_share", 0.0)
    if sc.get("fusion_lcoe") is not None and fcs > 0:   # MX V2.2: fusion <= share of TOTAL generation (was 1.6 x end-use bound)
        r_ = {s_: -fcs for s_ in gen}; r_["fus"] += 1; r_["hubs"] = -fcs * hb["el_twh"]; le(r_, 0.0)
        if sc.get("fusion_force"):   # MX V2.2 FUS-E: first-generation fusion deployed at a fixed share
            r_ = {s_: fcs for s_ in gen}; r_["fus"] -= 1; r_["hubs"] = fcs * hb["el_twh"]; le(r_, 0.0)
    # --- heat tiers
    hi_dem = {"h_pyro": pyro_heat(p), "h_si": p["NUCLEAR_H2"]["sulfur_iodine"]["kwh_th_kg"]}
    le(dict(hi_dem, hubs=-hb["pyro_twh"], t2mid=1.0, t2dry=1.0, csp_hi=-1.0, e_hi=-0.95), 0.0)
    le(dict({k: -CS["max_share_hi"] * v for k, v in hi_dem.items()}, csp_hi=1.0), 0.0)   # MX V2.2 storage-limited solar share
    mid_dem = {"htl": R["htl"]["heat_mwh_t"], "hefa": R["hefa"]["heat_mwh_t"], "hemp_oil_fuel": R["hefa"]["heat_mwh_t"],
               "sarg": SG["heat_mwh_t"], "sarg_beach": SG["heat_mwh_t"]}
    for k in kh: mid_dem[k] = S["htl_heat_mwh_t"]
    le(dict(mid_dem, hubs=-hb["mid_twh"], e_heat=-0.98, t2mid=-HX_EFF, csp_mid=-1.0, fus_heat=-1.0), 0.0)
    le(dict({k: -CS["max_share_mid"] * v for k, v in mid_dem.items()}, csp_mid=1.0), 0.0)
    le({"fus_heat": 1.0, "fus": -F2["heat_max_frac"]}, 0.0)
    le({"cel": 0.6, "hubs": -hb["dry_twh"], "e_dry": -2.5, "t2dry": -HX_EFF, "h_htse": p["NUCLEAR_H2"]["htse"]["kwh_th_kg"]}, 0.0)
    # --- hydrogen (Mt)
    keep = 1.0 - p["PYRO"]["h2_leak"]                                        # MX V3.0: 2% of what is made leaks, so the plants make it up
    r_ = {"h_pyro": -keep, "h_ely": -keep, "h_htse": -keep, "h_si": -keep, "htl": R["htl"]["h2_kg_t"] / 1e3, "pbtl": R["pbtl"]["h2_kg_t"] / 1e3,
          "hefa": R["hefa"]["h2_kg_t"] / 1e3, "hemp_oil_fuel": R["hefa"]["h2_kg_t"] / 1e3, "sarg": SG["h2_kg_t"] / 1e3,
          "jet_up": JU["h2_kg_mwh"] / 1e3, "sarg_beach": SG["h2_kg_t"] / 1e3}
    for k in kh: r_[k] = S["htl_h2_kg_t"] / 1e3
    le(r_, -eu["h2_mt_direct"] - sc.get("extra_h2_mt", 0.0)); RW["h2"] = len(A) - 1   # MX V2.4: + backup-turbine hydrogen
    # --- liquids (TWh) and jet
    mw = {"htl": R["htl"]["mwh_t"], "pbtl": R["pbtl"]["mwh_t"], "hefa": R["hefa"]["mwh_t"], "hemp_oil_fuel": R["hefa"]["mwh_t"],
          "atj": R["atj"]["mwh_per_bgal"], "etoh_ldv": R["ethanol"]["mwh_per_bgal"], "sarg": SG["htl_mwh_t"],
          "sarg_beach": SG["htl_mwh_t"] * BS["yield_factor"]}
    jf = {"htl": R["htl"]["jet"], "pbtl": R["pbtl"]["jet"], "hefa": R["hefa"]["jet"], "hemp_oil_fuel": R["hefa"]["jet"],
          "atj": R["atj"]["jet"], "etoh_ldv": 0.0, "sarg": R["htl"]["jet"], "sarg_beach": R["htl"]["jet"]}
    for k in kh: mw[k] = S["htl_mwh_t"]; jf[k] = R["htl"]["jet"]
    le({k: -v for k, v in mw.items()}, -eu["liq_total"]); RW["liq"] = len(A) - 1
    # MX V2.2 jet: an upgrading step (cost, H2) on the jet cut; optionally only ASTM D7566-approved routes, plus D1655 co-processing
    appr = lambda k: (k != "sarg_beach") and (True if not sc.get("approved_jet_only") else I.JET_APPROVED["seaweed" if k.startswith("kh_") else k])
    le({"jet_up": -1}, -eu["jet"]); RW["jet"] = len(A) - 1
    r_ = {k: -mw[k] * jf[k] for k in mw if appr(k)}; r_["jet_up"] = 1; r_["jet_cop"] = -1; le(r_, 0.0)
    r_ = {k: -mw[k] * jf[k] for k in mw if not appr(k) and k != "sarg_beach"}; r_["jet_cop"] = 1; le(r_, 0.0)
    jet_routes = sorted(k for k in mw if k != "sarg_beach")   # MX V2.2: beach Sargassum is a road and marine fuel only
    le({"etoh_ldv": mw["etoh_ldv"]}, eu["liq"]["ldv"])
    eq({"cane_etoh": 1, "cel": R["ethanol"]["cellulosic_gal_per_t"] / 1e3, "atj": -1, "etoh_ldv": -1}, 0.0)
    le({"cane_etoh": 1}, R["ethanol"]["cane_cap_bgal"])
    # --- land biomass pool (Mt)
    r_bio = {"htl": 1, "pbtl": 1, "cel": 1, "bamboo": -1, "hemp_mha": -HM["stalk_t_ha"]}
    for k in bkeys: r_bio[k] = -1
    eq(r_bio, 0.0)
    for j, (nm, cap, pr) in enumerate(p["BIOMASS"]["tiers"]): le({f"b{j+1}": 1}, cap)
    bam_cap = sum(r[1] for r in p["BAMBOO"]["regions"]) * bam_y
    le({"bamboo": 1}, bam_cap); le({"hemp_mha": 1}, HM["max_mha"])
    le({"hemp_oil_fuel": 1, "hemp_mha": -HM["seed_t_ha"] * HM["oil_frac"]}, 0.0)
    le({"hefa": 1}, R["hefa"]["cap_mt"]); le({"sarg": 1}, SG["cap_mt_dry"])
    # --- seaweed tied to offshore wind area
    cfz = lambda z: E["cf_fixed"] if z[1] == "fixed" else E["cf_float"]
    force = sc.get("force_design", False)
    for z in Z:
        km2_per_twh = 1000 / S["mw_per_km2"] / (8.76 * cfz(z)) * z[4]
        mt_per_twh = km2_per_twh * 100 * zec[z[0]]["yield_t_ha"] / 1e6
        (eq if force else le)({f"kh_{z[0]}": 1, f"osw_{z[0]}": -mt_per_twh}, 0.0)
    le({"heat_sold": 1, "asp_hub": 1, "hubs": -hb["low_twh"]}, 0.0)
    le({"heat_sold": 1}, food_heat_market_twh(p) * sc.get("_heat_site_share", 1.0))   # MX V2.2: only sites actually built
    eq({"asp_hub": 1, "asp_hp": 1}, 0.0 if p.get("cascade", True) else methane_program(p)["asparagopsis_heat_twh"])   # MX V2.4: tanks heated by the cascade (mx4_cascade.py)
    r_ = {f"c{j}": 1 for j in range(len(p["CARBON"]))}; r_["h_pyro"] = -p["PYRO"]["c_per_h2"]; eq(r_, 0.0)
    # --- bounds
    bd = [(0, None)] * nv
    def setb(k, lo, hi): bd[ix[k]] = (lo, hi)
    for j, (nm, cap, val) in enumerate(p["CARBON"]): setb(f"c{j}", 0, cap)
    setb("pv", 0, E["cap_pv_twh"]); setb("onw", 0, E["cap_onw_twh"]); setb("hydro", 0, E["hydro_twh"])
    setb("geo", 0, E["geo_existing_twh"]); setb("geo_new", 0, E["geo_new_twh"])
    lvt = E["lv_twh"] if sc.get("lv", True) and not sc.get("new_gen_only") else 0.0; setb("lv", lvt, lvt)
    if sc.get("new_gen_only"): setb("hydro", 0, 0); setb("geo", 0, 0)   # MX V2.2: transport served by new generation only
    setb("jet_cop", 0, I.COPROCESS_LIMIT * eu["jet"] if sc.get("approved_jet_only") else 0.0)
    if not sc.get("csp"): setb("csp_mid", 0, 0); setb("csp_hi", 0, 0)
    if sc.get("fusion_lcoe") is None: setb("fus_heat", 0, 0)
    setb("sarg_beach", 0, BS["cap_mt_dry"] if sc.get("beach_sarg", True) else 0.0)
    if not sc.get("nuclear_new", True): setb("lwr", 0, 0); setb("hubs", 0, 0)
    else: setb("lwr", 0, 0.0 if sc.get("no_new_lwr") else E["cap_lwr_new_twh"])
    if sc.get("fusion_lcoe") is None or fcs <= 0: setb("fus", 0, 0)
    else: setb("fus", 0, None)
    if not sc.get("pyro", True): setb("h_pyro", 0, 0)
    if not sc.get("ely", True): setb("h_ely", 0, 0)
    if not (p.get("vhtr") and sc.get("allow_si", False)): setb("h_si", 0, 0)
    for z in Z:
        g2t = 8.76 * cfz(z); lo = z[9] * g2t if force else 0.0
        setb(f"osw_{z[0]}", lo, z[9] * 1.5 * g2t)
    if force:
        setb("bamboo", bam_cap, bam_cap); setb("hemp_mha", HM["max_mha"], HM["max_mha"]); setb("sarg", SG["cap_mt_dry"], SG["cap_mt_dry"])
    for k, v in sc.get("fix", {}).items(): setb(k, v, v)
    res = linprog(c, A_ub=np.array(A), b_ub=np.array(b), A_eq=np.array(Aeq), b_eq=np.array(beq), bounds=bd, method="highs")
    if res.status != 0: raise RuntimeError(f"{sc.get('name')}: {res.message}")
    x = {n: float(res.x[i]) for n, i in ix.items()}
    out = post(p, sc, x, float(res.fun), eu, hb, rc, zec, bam_y)
    mg = res.ineqlin.marginals   # d(cost, USD bn)/d(rhs); rhs = -demand, so unit cost = -marginal
    out["jet_eligible_routes"] = jet_routes
    out["shadow"] = dict(el_usd_mwh=-1e3 * mg[RW["el"]], h2_usd_kg=-mg[RW["h2"]], liq_usd_mwh=-1e3 * mg[RW["liq"]],
                         jet_extra_usd_mwh=-1e3 * mg[RW["jet"]])
    return out


def agrifood_uses(p):
    """Per use: delivered heat (or cooling), reject heat it needs, and net value per MWh of hub reject heat (USD)."""
    T = p["AGRIFOOD_TECH"]; out = []
    for key, label, grp, qty, unit, mwh_u, reach, fuel, src in p["AGRIFOOD"]:
        price, eff, ci = p["FUELS"][fuel]
        if grp == "steam":   # heat pump: per MWh reject heat -> out = 1/(1-1/COP) MWh steam, using out/COP MWh electricity
            out_per_rej = 1.0 / (1.0 - 1.0 / T["hp_cop_steam"]); elec_per_rej = out_per_rej / T["hp_cop_steam"]
        elif grp == "cool":
            out_per_rej = T["abs_cop"]; elec_per_rej = 0.0
        else:
            out_per_rej = 1.0; elec_per_rej = 0.0
        fuel_per_rej = out_per_rej / eff   # MWh fuel (or grid electricity for chillers) avoided per MWh reject heat
        value = fuel_per_rej * price - elec_per_rej * T["elec_usd_mwh"] - T["delivery_usd_mwh"] - T["equipment_usd_mwh"]
        nat = qty * mwh_u / 1e6   # TWh delivered heat or cooling, whole country
        out.append(dict(key=key, label=label, group=grp, fuel=fuel, source=src, national_twh=nat,
                        in_reach_twh=nat * reach, reject_twh_in_reach=nat * reach / out_per_rej,
                        out_per_rej=out_per_rej, elec_per_rej=elec_per_rej, fuel_per_rej=fuel_per_rej,
                        co2_t_per_mwh_fuel=ci, value_usd_per_mwh_rej=value))
    return out


def heat_sold_elec_per_twh(p):
    """MX V2.2: heat-pump electricity (TWh) per TWh of reject heat sold, averaged over the positive-value market."""
    u = [x for x in agrifood_uses(p) if x["value_usd_per_mwh_rej"] > 0]
    tot = sum(x["reject_twh_in_reach"] for x in u)
    return sum(x["reject_twh_in_reach"] * x["elec_per_rej"] for x in u) / tot if tot > 0 else 0.0


def site_market_share(n_sites):
    """MX V2.2: share of the in-reach agri-food heat market reached by the first n hub sites (built in AGRIFOOD_SITE_SHARE order)."""
    return min(1.0, sum(v for _, v in I.AGRIFOOD_SITE_SHARE[:max(0, n_sites)]))


def food_heat_market_twh(p):
    """Reject heat (TWh) that uses within hub reach would buy: only uses with positive net value."""
    return sum(u["reject_twh_in_reach"] for u in agrifood_uses(p) if u["value_usd_per_mwh_rej"] > 0)


def agrifood_cascade(p, sold_twh):
    """Allocate the reject heat sold by the hubs to the highest-value uses first; report fuel, CO2 and value."""
    rows = sorted(agrifood_uses(p), key=lambda u: -u["value_usd_per_mwh_rej"]); left = sold_twh; tot = dict(
        reject_twh=0.0, delivered_twh=0.0, hp_elec_twh=0.0, fuel_displaced_twh=0.0, co2_avoided_mt=0.0, net_value_bn=0.0,
        national_twh=0.0, in_reach_twh=0.0)
    for u in rows:
        take = max(0.0, min(left, u["reject_twh_in_reach"])) if u["value_usd_per_mwh_rej"] > 0 else 0.0
        left -= take
        u.update(served_reject_twh=take, served_twh=take * u["out_per_rej"], hp_elec_twh=take * u["elec_per_rej"],
                 fuel_displaced_twh=take * u["fuel_per_rej"],
                 co2_avoided_mt=take * u["fuel_per_rej"] * u["co2_t_per_mwh_fuel"],
                 net_value_bn=take * u["value_usd_per_mwh_rej"] / 1e3)
        tot["reject_twh"] += take; tot["delivered_twh"] += u["served_twh"]; tot["hp_elec_twh"] += u["hp_elec_twh"]
        tot["fuel_displaced_twh"] += u["fuel_displaced_twh"]; tot["co2_avoided_mt"] += u["co2_avoided_mt"]
        tot["net_value_bn"] += u["net_value_bn"]; tot["national_twh"] += u["national_twh"]; tot["in_reach_twh"] += u["in_reach_twh"]
    return dict(uses=rows, total=tot, unallocated_twh=left)


def nutrient_balance(p, x):
    """N, P, K (kt/yr) removed with land biomass, returned by conversion routes, and bought as fertilizer."""
    B = p["BIOMASS"]; C = p["NPK_CROPS"]; R = p["NPK_RECOVERY"]; HM = p["HEMP"]; FP = p["FERT_PRICE"]
    rem = np.zeros(3)
    for j, frac in enumerate(B["npk"]): rem += x[f"b{j+1}"] * np.array(frac)
    rem += x["bamboo"] * np.array(C["bamboo"]) + x["hemp_mha"] * HM["stalk_t_ha"] * np.array(C["hemp_stalk"])
    rem += x["hemp_mha"] * HM["seed_t_ha"] * np.array(C["hemp_seed"])
    pool = x["htl"] + x["pbtl"] + x["cel"]
    share = {k: (x[k] / pool if pool > 0 else 0.0) for k in ("htl", "pbtl", "cel")}
    land_rem = rem - x["hemp_mha"] * HM["seed_t_ha"] * np.array(C["hemp_seed"])   # stalk + residues + bamboo go to the pool
    rec = sum(land_rem * share[k] * np.array(R[k]) for k in share)
    marine = x["sarg"] * np.array(C["sargassum"]) * np.array(R["htl"])
    for z in I.SEAWEED:
        S = p["SEAWEED_PROCESS"]; t = x[f"kh_{z[0]}"]
        marine = marine + t * np.array([z[7] * S["n_rec"], S["p"] * S["p_rec"], S["k"] * S["k_rec"]])
    buy = np.maximum(rem - rec - marine, 0.0)
    cost = (buy * np.array([FP["n"], FP["p"], FP["k"]])).sum() / 1e3   # USD bn (Mt x USD/t / 1e3)
    kt = lambda v: dict(n=float(v[0] * 1e3), p=float(v[1] * 1e3), k=float(v[2] * 1e3))
    return dict(removed_kt=kt(rem), recovered_from_routes_kt=kt(rec), marine_supply_kt=kt(marine), purchased_kt=kt(buy),
                purchase_cost_bn=float(cost), route_shares=share)


# ============================================================================================ accounting
def vehicle_and_infra_bn(p):
    V = p["VEH"]; E = p["ENDUSE"]; MS = p.get("modal") or dict(ldv_shift=0.0, hdv_to_rail=0.0, transit_bn_per_10pct=0.0,
                                                               freight_rail_bn_per_10pct=0.0)
    kl = 1 - MS["ldv_shift"]; kh = 1 - MS["hdv_to_rail"]
    modal_bn = MS["ldv_shift"] * 10 * MS["transit_bn_per_10pct"] + MS["hdv_to_rail"] * 10 * MS["freight_rail_bn_per_10pct"]
    bev = V["ldv_stock_m"] * E["ldv"]["bev"] * kl; fcev = V["ldv_stock_m"] * E["ldv"]["fcev"] * kl
    ldv = bev * p["bev_diff"] / 1e3 + fcev * 900.0 / 1e3
    trucks = (V["ers_trucks_m"] * V["ers_truck_net_usd_yr"] + V["bev_trucks_m"] * V["bev_truck_net_usd_yr"]
              + V["re_trucks_m"] * V["re_truck_net_usd_yr"] + V["fcev_trucks_m"] * V["fcev_truck_net_usd_yr"]) / 1e3 * kh
    offroad = (V["tractors_m"] * V["tractor_net_usd_yr"] + V["constr_m"] * V["constr_net_usd_yr"] + V["forklifts_m"] * V["forklift_net_usd_yr"]) / 1e3
    ers = V["ers_km"] * V["ers_capex_m_per_km"] * 1e6 * (crf(0.07, V["ers_life"]) + V["ers_om"]) / 1e9
    rail = V["rail_elec_capex_bn"] * crf(0.07, V["rail_life"])
    return dict(ldv=ldv, trucks=trucks, offroad=offroad, ers=ers, rail=rail, farm_charging=V["farm_charging_bn_yr"], modal=modal_bn,
                total=ldv + trucks + offroad + ers + rail + V["farm_charging_bn_yr"] + modal_bn, bev_stock_m=bev)


def asp_tank_heat_mwh_t(p=None):
    """MX V2.4: heat per tonne of dry Asparagopsis in covered tanks at the coastal cascade sites, from 2010-2025 ERA5 weather
    (mx4_sitetemps.py), replacing the 25 MWh/t of V2.3. Warm coasts need little heat; summer overheating is the real limit."""
    co = [r for r in I.SITE_HEAT.values() if r["coastal"] == "True"]
    kwh_m2 = sum(float(r["asparagopsis_kwh_m2_yr"]) for r in co) / len(co)
    return kwh_m2 / (I.ASP["kg_dw_m2_day"] * 365.0)      # kWh/m2/yr / (t/m2/yr) / 1000 -> MWh/t


def methane_program(p, hubs_low_twh=0.0):
    """MX V2.4: dose by herd [S87][S89][S90], cut and retention by case (central/low), extra seaweed to offset bromoform lost
    in warm-air drying [S92][S93]; tank heat from the weather-based balance."""
    A = p["AG"]; out = {}; Q = I.ASP; case = p.get("asp_case", "central")
    cut = Q["cut_" + case]; ret = Q["retention_" + case]
    keep = 1.0 if p.get("asp_freeze_dry") else Q["bromoform_keep_warm_dry"]
    head = {k: A["cattle_m"] * v for k, v in A["share_head"].items()}
    sup_by = {k: head[k] * 1e6 * A["dmi_kg_d"][k] * 365 * Q["dose_dm"][k] * A["adoption"][k] / 1e3 / keep for k in head}   # t dry
    sup_t = sum(sup_by.values())
    ab_by = {k: A["enteric_mt_co2e"] * A["enteric_share"][k] * A["adoption"][k] * cut[k] * ret for k in head}
    abate = sum(ab_by.values())
    heat_twh = sup_t * asp_tank_heat_mwh_t(p) / 1e6
    asp_cost = sup_t * A["tank_cost_t"] / 1e9
    man_ch4 = A["manure_mt_co2e"] / A["gwp_ch4"]
    cap = (man_ch4 + A["ww_ch4_mt"]) * A["digest_eligible"] * A["digest_collect"] * A["digest_realise"]
    bm_twh = cap * 13.9   # Mt CH4 -> TWh LHV (50 MJ/kg); 10% parasitic use applied below
    digest_abate = cap * A["gwp_ch4"] * (1 - A["digest_leak"] * 3)
    return dict(asparagopsis_t_dry=sup_t, asparagopsis_t_by_herd=sup_by, enteric_abatement_mt=abate, enteric_abatement_by_herd_mt=ab_by,
                asp_case=case, asparagopsis_heat_twh=heat_twh, asparagopsis_tank_mwh_t=asp_tank_heat_mwh_t(p),
                asparagopsis_cost_bn=asp_cost, biomethane_twh=bm_twh * 0.9, digestion_abatement_mt=digest_abate,
                digestion_cost_bn=bm_twh * 0.9 * A["biomethane_net_cost_mwh"] / 1e3,
                gas_displaced_mt=bm_twh * 0.9 * 3.6 * 56.1 / 1e3,
                total_abatement_mt=abate + digest_abate + bm_twh * 0.9 * 3.6 * 56.1 / 1e3,
                net_cost_bn=asp_cost + bm_twh * 0.9 * A["biomethane_net_cost_mwh"] / 1e3)


def post(p, sc, x, lp_cost, eu, hb, rc, zec, bam_y):
    E = p["ELEC"]; R = p["ROUTES"]; S = p["SEAWEED_PROCESS"]; SG = p["SARGASSUM"]; HM = p["HEMP"]; Z = I.SEAWEED
    cfz = lambda z: E["cf_fixed"] if z[1] == "fixed" else E["cf_float"]
    out = dict(name=sc.get("name"), switches={k: v for k, v in sc.items() if k != "fix"}, lp_cost_bn=lp_cost, x=x)
    osw_twh = sum(x[f"osw_{z[0]}"] for z in Z); hub_el = x["hubs"] * hb["el_twh"]
    out["el_supply_twh"] = dict(solar=x["pv"], onshore_wind=x["onw"], offshore_wind=osw_twh, hydro=x["hydro"],
                                geothermal=x["geo"] + x["geo_new"], laguna_verde=x["lv"], new_lwr_smr=x["lwr"], htgr_hubs=hub_el, fusion=x["fus"])
    out["el_generation_twh"] = sum(out["el_supply_twh"].values())
    out["storage_firm_twh"] = x["stor"]
    nuc = x["lv"] + x["lwr"] + hub_el
    out["nuclear_share"] = nuc / out["el_generation_twh"]
    out["renewable_share"] = (x["pv"] + x["onw"] + osw_twh + x["hydro"] + x["geo"] + x["geo_new"]) / out["el_generation_twh"]
    out["gw"] = dict(solar=x["pv"] / (8.76 * E["cf_pv"]), onshore_wind=x["onw"] / (8.76 * E["cf_onw"]),
                     offshore_wind=sum(x[f"osw_{z[0]}"] / (8.76 * cfz(z)) for z in Z),
                     new_lwr_smr=x["lwr"] / (8.76 * 0.92), laguna_verde=x["lv"] / (8.76 * 0.88),
                     htgr_gwe_net=x["hubs"] * hb["mwe"] / 1e3, fusion=x["fus"] / (8.76 * p["FUSION"]["capacity_factor"]))
    out["hubs"] = x["hubs"]; out["htgr_modules"] = 4 * x["hubs"]; out["htgr_gwt"] = x["hubs"] * hb["mwt"] / 1e3
    out["h2_mt"] = dict(pyrolysis=x["h_pyro"], electrolysis=x["h_ely"], steam_electrolysis=x["h_htse"], sulfur_iodine=x["h_si"])
    out["h2_total_mt"] = sum(out["h2_mt"].values()); out["h2_direct_vehicles_mt"] = eu["h2_mt_direct"]
    gas_tcf = x["h_pyro"] * p["PYRO"]["kg_ch4_per_kg_h2"] / I.TCF_MT_CH4
    out["gas_pyrolysis_bcfd"] = gas_tcf * 1000 / 365
    out["gas_residual_pipeline_twh"] = eu["gas_resid_twh"]
    stalk = x["hemp_mha"] * HM["stalk_t_ha"]
    out["biomass_mt"] = {nm: x[f"b{j+1}"] for j, (nm, cap, pr) in enumerate(p["BIOMASS"]["tiers"])}
    out["biomass_mt"].update({"Bamboo": x["bamboo"], "Hemp stalk": stalk})
    out["sargassum_mt_dry"] = x["sarg"]; out["seaweed_mt_dry"] = {z[0]: x[f"kh_{z[0]}"] for z in Z}
    kh_twh = sum(x[f"kh_{z[0]}"] for z in Z) * S["htl_mwh_t"]
    out["liquids_twh"] = dict(htl_land=x["htl"] * R["htl"]["mwh_t"], pbtl=x["pbtl"] * R["pbtl"]["mwh_t"],
                              hefa=x["hefa"] * R["hefa"]["mwh_t"], hemp_oil_hefa=x["hemp_oil_fuel"] * R["hefa"]["mwh_t"],
                              alcohol_to_jet=x["atj"] * R["atj"]["mwh_per_bgal"], ethanol_direct=x["etoh_ldv"] * R["ethanol"]["mwh_per_bgal"],
                              sargassum_htl=x["sarg"] * SG["htl_mwh_t"], seaweed_htl=kh_twh)
    out["liquids_total_twh"] = sum(out["liquids_twh"].values()); out["liquid_demand_twh"] = eu["liq_total"]
    out["bamboo_mha"] = x["bamboo"] / bam_y; out["hemp_mha"] = x["hemp_mha"]
    out["carbon_mt"] = x["h_pyro"] * p["PYRO"]["c_per_h2"]
    out["carbon_alloc"] = [dict(market=m[0], mt=x[f"c{j}"], value=m[2]) for j, m in enumerate(p["CARBON"])]
    out["end_use_el_twh"] = eu["el_total"]; out["eu_el"] = eu["el"]; out["ers_wire_twh"] = eu["el"]["hdv_ers_wire"]
    out["end_use_el_by_segment_twh"] = dict(eu["el"])
    # costs (USD bn/yr)
    veh = vehicle_and_infra_bn(p)
    meth = methane_program(p)
    charge = (eu["el"]["ldv"] * E["charge_ldv"] + (eu["el"]["hdv_bev"] + eu["el"]["hdv_re"] + eu["el"]["hdv_ers_battery"]) * E["charge_hdv"]) / 1e3
    td = eu["el_total"] * E["td_adder"] / 1e3
    h2_deliv = eu["h2_mt_direct"] * p["H2_DELIVERY"]["vehicle"]
    gas_resid = eu["gas_resid_twh"] * I.PIPE_GAS_USD_MWH / 1e3
    out["cost_bn"] = dict(supply_lp=lp_cost, td=td, charging=charge, h2_delivery=h2_deliv, residual_gas=gas_resid,
                          vehicles=veh["ldv"] + veh["trucks"] + veh["offroad"], ers=veh["ers"], rail=veh["rail"],
                          farm_charging=veh["farm_charging"], modal_shift=veh["modal"])
    out["transport_cost_bn"] = sum(out["cost_bn"].values())
    out["methane_program"] = meth
    out["integrated_cost_bn"] = out["transport_cost_bn"] + meth["net_cost_bn"]
    # emissions (Mt CO2e/yr, partial boundary)
    # MX V2.2: life-cycle factors by supply-chain case; heat plants (HTGR hubs, solar heat) charged on thermal output
    eta = I.HEAT_PLANT_ETA
    hub_th = x["hubs"] * hb["mwt"] * p["HTGR"]["cf"] * 8.76 / 1e3          # TWh_th of hub thermal output
    # MX V2.8: liq_x = routes whose process electricity, heat and hydrogen the LP supplies and charges; liq_o = ethanol routes
    liq_o = (x["atj"] * R["atj"]["mwh_per_bgal"] * R["atj"]["ci_g_mj"] + x["etoh_ldv"] * R["ethanol"]["mwh_per_bgal"] * R["ethanol"]["ci_cane"]) * 3.6 / 1e3
    liq_base = (x["htl"] * R["htl"]["mwh_t"] * R["htl"]["ci_g_mj"] + x["pbtl"] * R["pbtl"]["mwh_t"] * R["pbtl"]["ci_g_mj"]
                + (x["hefa"] + x["hemp_oil_fuel"]) * R["hefa"]["mwh_t"] * R["hefa"]["ci_g_mj"]
                + x["atj"] * R["atj"]["mwh_per_bgal"] * R["atj"]["ci_g_mj"] + x["etoh_ldv"] * R["ethanol"]["mwh_per_bgal"] * R["ethanol"]["ci_cane"]
                + x["sarg"] * SG["htl_mwh_t"] * SG["ci_g_mj"] + kh_twh * S["htl_ci"]
                + x["sarg_beach"] * SG["htl_mwh_t"] * p["BEACH_SARG"]["yield_factor"] * SG["ci_g_mj"]) * 3.6 / 1e3
    liq_x = liq_base - liq_o; out["liquids_route_intensity_mt"] = dict(explicit_energy=liq_x, ethanol=liq_o, total=liq_base)
    PY = p["PYRO"]; h2_leak = (x["h_ely"] + x["h_htse"] + x["h_si"]) * PY["h2_leak"] * PY["gwp_h2"]   # MX V2.8: same 2% leakage as pyrolysis H2
    pyro_em = x["h_pyro"] * h2_pyro_ci(p)
    gas_em = eu["gas_resid_twh"] * 3.6 * I.PETRO_CI["gas"] / 1e3

    def lca(case):
        L = I.LCA_CASES[case]
        parts = dict(solar=x["pv"] * L["pv"], wind=x["onw"] * L["onw"] + osw_twh * L["osw"], hydro=x["hydro"] * L["hydro"],
                     geothermal=(x["geo"] + x["geo_new"]) * L["geo"], laguna_verde_lwr=(x["lv"] + x["lwr"]) * L["nuclear"],
                     htgr_hubs=hub_th * L["nuclear"] * eta, fusion=x["fus"] * L["fusion"], storage=x["stor"] * L["storage"],
                     solar_heat=(x["csp_hi"] + x["csp_mid"]) * L["csp_e"] * eta)
        parts = {k: v / 1e3 for k, v in parts.items()}
        return parts, dict(electricity=sum(parts.values()), pyrolysis_h2=pyro_em, liquids=liq_x * L["liq_mult_net"] + liq_o * L["liq_mult"], hydrogen_leakage=h2_leak,
                           residual_gas=gas_em)

    case = p.get("LCA_CASE", "present")
    out["emissions_detail_mt"], out["emissions_mt"] = lca(case)
    out["emissions_by_lca_mt"] = {c: dict(lca(c)[1], total=sum(lca(c)[1].values())) for c in I.LCA_CASES}
    out["hub_thermal_twh"] = hub_th
    out["transport_emissions_mt"] = sum(out["emissions_mt"].values())
    # land and water
    out["land_mha"] = dict(solar_direct=out["gw"]["solar"] * 2.0 / 1e3, wind_direct=out["gw"]["onshore_wind"] * 0.3 / 1e3,
                           bamboo=out["bamboo_mha"], hemp=out["hemp_mha"], nuclear_sites=(x["hubs"] * 30 + out["gw"]["new_lwr_smr"] * 50) / 1e6)
    out["water_mm3"] = dict(electrolysis=x["h_ely"] * p["ELECTROLYSIS"]["water_l_kg"], htse=x["h_htse"] * 10.0)
    out["heat_sold_twh"] = x["heat_sold"]; out["heat_market_twh"] = food_heat_market_twh(p) * sc.get("_heat_site_share", 1.0)
    out["heat_market_all_sites_twh"] = food_heat_market_twh(p)
    out["agrifood"] = agrifood_cascade(p, x["heat_sold"])
    # MX V2.2: heat-pump electricity is generated by the system; net CO2 avoided subtracts its emissions
    gen_ci = out["emissions_mt"]["electricity"] / out["el_generation_twh"] if out["el_generation_twh"] > 0 else 0.0   # Mt per TWh = t/MWh
    hp_el = out["agrifood"]["total"]["hp_elec_twh"]; gross = out["agrifood"]["total"]["co2_avoided_mt"]
    out["agrifood"]["total"].update(system_ci_t_mwh=gen_ci, hp_elec_emissions_mt=hp_el * gen_ci, co2_avoided_net_mt=gross - hp_el * gen_ci,
                                    co2_avoided_net_if_2024_grid_mt=gross - hp_el * I.GRID_CI_2024_T_MWH)
    out["asparagopsis_heat"] = dict(total_twh=x["asp_hub"] + x["asp_hp"], from_hubs_twh=x["asp_hub"], heat_pump_twh=x["asp_hp"],
                                    heat_pump_elec_twh=x["asp_hp"] / I.ASP_HEAT["hp_cop"])
    out["jet"] = dict(demand_twh=eu["jet"], upgraded_twh=x["jet_up"], coprocessed_twh=x["jet_cop"])
    # MX V2.2: fossil inputs stated explicitly ("petroleum-free" is not "fossil-free")
    out["fossil_gas"] = dict(pipeline_compressor_twh=eu["gas_resid_twh"], pyrolysis_feed_twh=gas_tcf * I.TCF_TWH,
                             pyrolysis_feed_bcfd=out["gas_pyrolysis_bcfd"],
                             total_twh=eu["gas_resid_twh"] + gas_tcf * I.TCF_TWH)
    ca = out["carbon_alloc"]
    out["carbon_eol_co2_mt"] = sum(a["mt"] * f for a, f in zip(ca, I.CARBON_EOL_OXID)) * 44.0 / 12.0
    out["carbon_revenue_bn"] = sum(a["mt"] * a["value"] for a in ca) / 1e3
    # MX V2.2: three bookkeepings of pyrolysis carbon (stored; market-weighted end-of-life oxidation; all eventually oxidized)
    out["carbon_bookkeeping_mt"] = dict(stored=out["transport_emissions_mt"],
                                        end_of_life=out["transport_emissions_mt"] + out["carbon_eol_co2_mt"],
                                        all_oxidized=out["transport_emissions_mt"] + out["carbon_mt"] * 44.0 / 12.0)
    # MX V2.2: heat by source, solar land, beach Sargassum, gas source and resource years
    out["heat_sources_twh"] = dict(hub_high=x["hubs"] * hb["pyro_twh"], csp_high=x["csp_hi"], electric_high=0.95 * x["e_hi"],
                                   hub_mid=x["hubs"] * hb["mid_twh"], csp_mid=x["csp_mid"], electric_mid=0.98 * x["e_heat"],
                                   fusion_mid=x["fus_heat"])
    out["csp_land_mha"] = (x["csp_mid"] + x["csp_hi"]) * 1e3 * p["CSP"]["ha_per_gwh_th"] / 1e6
    out["land_mha"]["csp"] = out["csp_land_mha"]
    out["sargassum_beach_mt_dry"] = x["sarg_beach"]
    out["liquids_twh"]["sargassum_beach_htl"] = x["sarg_beach"] * SG["htl_mwh_t"] * p["BEACH_SARG"]["yield_factor"]
    out["liquids_total_twh"] = sum(out["liquids_twh"].values())
    out["gas_source"] = "domestic shale" if sc.get("shale") else "imported pipeline"
    tcf_yr = gas_tcf
    out["gas_pyrolysis_tcf_yr"] = tcf_yr
    out["shale_years_studied_basins"] = (p["SHALE"]["studied_tcf"] / tcf_yr) if (sc.get("shale") and tcf_yr > 1e-9) else None
    out["fusion_share"] = x["fus"] / out["el_generation_twh"] if out["el_generation_twh"] > 0 else 0.0
    out["nutrients"] = nutrient_balance(p, x)
    out["hub_spec"] = hb; out["reactor_cost"] = rc
    return out


# ============================================================================================ scenarios
SCENARIOS = [
    dict(name="LC", label="Least cost, all options", nuclear_new=True, lv=True, pyro=True),
    dict(name="NNN", label="No new nuclear (current federal policy)", nuclear_new=False, lv=True, pyro=True),
    dict(name="RE100", label="Renewable-only (no nuclear, no fossil-gas hydrogen)", nuclear_new=False, lv=False, pyro=False),
    dict(name="NUC50", label="Nuclear-led (>= 50% of electricity)", nuclear_new=True, lv=True, pyro=True, min_nuclear_share=0.50),
    dict(name="SOV", label="Energy-sovereign least cost (no imported-gas hydrogen)", nuclear_new=True, lv=True, pyro=False),
    dict(name="SF", label="Sustainable fission (950 C breeders, no gas)", nuclear_new=True, lv=True, pyro=False, vhtr=True, allow_si=True,
         min_nuclear_share=0.50, no_new_lwr=True),
    dict(name="DES", label="Design build (full bamboo, hemp, seaweed and Sargassum)", nuclear_new=True, lv=True, pyro=True, force_design=True),
    # MX V2.2
    dict(name="NEWGEN", label="Least cost, new generation only (no existing hydro, geothermal or Laguna Verde)", nuclear_new=True,
         lv=False, pyro=True, new_gen_only=True),
    dict(name="NNN_NEWGEN", label="No new nuclear, new generation only", nuclear_new=False, lv=False, pyro=True, new_gen_only=True),
    dict(name="MODAL", label="Least cost with modal shift (15% car service to transit, 10% truck freight to rail)", nuclear_new=True,
         lv=True, pyro=True, modal=True),
    dict(name="JETQ", label="Least cost, jet only from ASTM D7566-approved routes (+5% co-processing)", nuclear_new=True, lv=True,
         pyro=True, approved_jet_only=True),
    # ---------------- MX V2.2: the three models (no fission beyond Laguna Verde)
    dict(name="CP", label="Current policy: Laguna Verde kept, no new fission, renewables + electrolysis", nuclear_new=False, lv=True,
         pyro=False),
    dict(name="SDG", label="Solar + domestic gas: concentrated solar heat, pyrolysis of Mexican shale gas", nuclear_new=False, lv=True,
         pyro=True, csp=True, shale=True),
    dict(name="FUSE", label="Fusion, early plants (USD 122.5/MWh, 10% of generation)", nuclear_new=False, lv=True, pyro=False,
         fusion_lcoe=I.FUSION2["early_central"], fusion_cap_share=I.FUSION2["early_share"], fusion_force=True),
    dict(name="FUSM", label="Fusion, mature plants (USD 65/MWh, 30% of generation)", nuclear_new=False, lv=True, pyro=False,
         fusion_lcoe=I.FUSION2["mature_central"], fusion_cap_share=I.FUSION2["mature_cap"], fusion_force=True),
    dict(name="CPCSP", label="Current policy + concentrated solar heat (no shale)", nuclear_new=False, lv=True, pyro=False, csp=True),
    # MX V2.2: high-temperature fission restored on equal terms (same domestic gas as SDG; reactor heat instead of solar heat)
    dict(name="HTG", label="HTGR + domestic gas: high-temperature reactor heat, pyrolysis of Mexican shale gas", nuclear_new=True,
         no_new_lwr=True, lv=True, pyro=True, shale=True),
    dict(name="HTGE", label="HTGR + electrolysis (no fossil-gas hydrogen)", nuclear_new=True, no_new_lwr=True, lv=True, pyro=False),
    dict(name="HTGI", label="HTGR + imported gas (MX V1.3 least cost without new LWR)", nuclear_new=True, no_new_lwr=True, lv=True, pyro=True),
    # MX V2.2: fully renewable model (referee): solar heat for HTL, electrolysis, no fission (Laguna Verde excluded), no fossil gas
    dict(name="REN", label="Renewable only: solar heat, electrolysis, no fission, no fossil gas (electrified compressors)",
         nuclear_new=False, lv=False, pyro=False, csp=True, pipe_elec=True),
]
MODELS = ["CP", "REN", "SDG", "HTG", "FUSE", "FUSM"]
FUSION_SCENARIOS = [dict(name=f"FUS{int(v)}", label=f"Least cost + fusion at ${int(v)}/MWh", nuclear_new=True, lv=True, pyro=True,
                         fusion_lcoe=v, fusion_cap_share=I.FUSION["cap_share_of_el"]) for v in I.FUSION["lcoe_cases"].values()]


def scenario_params(base, sc):
    p = copy.deepcopy(base)
    if sc.get("modal"): p["modal"] = dict(I.MODAL)
    if sc.get("shale"):   # MX V2.2 SDG: pyrolysis feed from domestic shale, higher upstream leakage
        p["GAS"]["price_mmbtu"] = p["SHALE"]["price_mmbtu"]; p["GAS"]["delivery_mmbtu"] = p["SHALE"]["delivery_mmbtu"]
        p["PYRO"]["leak_upstream"] = p["SHALE"]["leak"]
    if sc.get("csp"): p["solar_pyro"] = True
    if sc.get("pipe_elec"): p["pipe_elec"] = True   # MX V2.2: pipeline compressors fully electrified
    if sc.get("vhtr"):
        p["vhtr"] = True; p["capex_mult"] = 1.25; p["HTGR"]["fuel_mwhth"] = 12.0   # [C] breeder sensitivity of U.S. model
    return p


def run_scenario(base, sc):
    """MX V2.2: the agri-food heat market is limited to the hub sites actually built (ceil of the hub count), iterated."""
    p = scenario_params(base, sc); share = 1.0
    for _ in range(1 if sc.get("all_sites") else 8):
        r = solve(p, dict(sc, _heat_site_share=share))
        n = int(np.ceil(r["hubs"] - 1e-6)); new = min(share, site_market_share(n))
        if abs(new - share) < 1e-12: break
        share = new
    if sc.get("all_sites"): share = 1.0
    r["heat_sites"] = dict(built_sites=n, market_share=share, sites=[nm for nm, _ in I.AGRIFOOD_SITE_SHARE[:n]])
    return r


def summary_row(r, petro):
    low = min(v["cost_bn"] for v in petro.values())
    return dict(scenario=r["name"], label=r["switches"].get("label"), integrated_cost_bn=r["integrated_cost_bn"],
                transport_cost_bn=r["transport_cost_bn"], saving_vs_lowest_petroleum_bn=low - r["integrated_cost_bn"],
                transport_emissions_mt=r["transport_emissions_mt"], el_generation_twh=r["el_generation_twh"],
                nuclear_share=r["nuclear_share"], renewable_share=r["renewable_share"], solar_gw=r["gw"]["solar"],
                wind_gw=r["gw"]["onshore_wind"], offshore_gw=r["gw"]["offshore_wind"], htgr_modules=r["htgr_modules"],
                new_lwr_gw=r["gw"]["new_lwr_smr"], fusion_gw=r["gw"]["fusion"], storage_firm_twh=r["storage_firm_twh"],
                h2_mt=r["h2_total_mt"], gas_pyrolysis_bcfd=r["gas_pyrolysis_bcfd"], liquids_twh=r["liquids_total_twh"],
                crop_residue_mt=sum(v for k, v in r["biomass_mt"].items() if "residue" in k.lower()),
                bamboo_mha=r["bamboo_mha"], hemp_mha=r["hemp_mha"], sargassum_mt=r["sargassum_mt_dry"],
                seaweed_mt=sum(r["seaweed_mt_dry"].values()), land_mha=sum(r["land_mha"].values()),
                hub_sites_built=r["heat_sites"]["built_sites"], heat_sold_twh=r["heat_sold_twh"],
                agrifood_co2_net_mt=r["agrifood"]["total"]["co2_avoided_net_mt"], fossil_gas_twh=r["fossil_gas"]["total_twh"],
                carbon_mt=r["carbon_mt"], carbon_revenue_bn=r["carbon_revenue_bn"], carbon_eol_co2_mt=r["carbon_eol_co2_mt"])


def main():
    base = apply_progress(default_params(), I.PROGRESS["target"])
    petro = {c: petroleum_counterfactual(base, c) for c in ("nov2026", "nov2026_midyear_fx", "0.7x", "1.3x")}
    res = {}
    for sc in SCENARIOS + FUSION_SCENARIOS: res[sc["name"]] = run_scenario(base, sc)
    for prog in ("reference", "strong"):
        pp = apply_progress(default_params(), I.PROGRESS[prog]); pp["bev_diff"] = I.BEV_DIFF[prog]
        for nm in ("LC", "NNN", "RE100"):
            sc = dict(next(s for s in SCENARIOS if s["name"] == nm)); sc["name"] = f"{nm}_{prog}"
            res[sc["name"]] = run_scenario(pp, sc)
    rows = [summary_row(r, petro) for r in res.values()]
    with open(OUT / "mx31_scenarios.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    eu = enduse_2050(base)
    js = dict(version="MX V3.1", petroleum=petro, end_use=dict(el_twh=eu["el_total"], h2_mt=eu["h2_mt_direct"], liquids_twh=eu["liq_total"],
              jet_twh=eu["jet"], demand_2050=eu["demand"], demand_2023=eu["base"]),
              scenarios={k: {kk: vv for kk, vv in v.items() if kk not in ("x", "eu_el")} for k, v in res.items()})
    (OUT / "MX31_Scenarios.json").write_text(json.dumps(js, indent=1, default=float))
    return base, petro, res


if __name__ == "__main__":
    base, petro, res = main()
    for k, v in petro.items(): print(f"petroleum {k:20s} {v['cost_bn']:8.2f} bn  {v['emissions_mt']:7.1f} Mt")
    for k, r in res.items():
        print(f"{k:16s} cost {r['integrated_cost_bn']:8.2f}  em {r['transport_emissions_mt']:6.1f}  nuc {r['nuclear_share']:.2f}  "
              f"PV {r['gw']['solar']:6.1f} GW  W {r['gw']['onshore_wind']:6.1f}  hubs {r['hubs']:6.2f}  gas {r['gas_pyrolysis_bcfd']:.2f} bcf/d")
