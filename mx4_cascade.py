"""MX V2.4: cascade of low-temperature waste heat from every plant to dryers, covered shrimp and fish tanks and Asparagopsis
tanks, with the dried Asparagopsis fed to feedlot, dairy and grazing cattle.

Run after the annual model (mx1_model.solve); uses each solved scenario's decision variables r["x"].
Heat is tracked as enthalpy between supply and return temperatures, so one flow of hot water can serve a dryer, then shrimp
tanks, then Asparagopsis tanks. Higher-temperature heat that a use does not need passes down the ladder; heat never moves up.
"""
import copy

import mx1_inputs as I
import mx1_model as M

C = I.CASCADE; Q = I.ASP; AQ = I.AQUA
T_END = C["t_asp_out"]
BANDS = (("dry", C["t_dryer_out"], 999.0), ("aqua", C["t_aqua_out"], C["t_dryer_out"]), ("asp", T_END, C["t_aqua_out"]))
GAS_CI = I.PETRO_CI["gas"] * 3.6 / 1e3   # t CO2e per MWh of natural gas burned


def band_split(t_supply):
    """Share of a source's heat (from t_supply down to the cascade end) that lies in each use's temperature band."""
    span = max(t_supply - T_END, 1e-9)
    return {k: max(0.0, min(t_supply, hi) - max(T_END, lo)) / span for k, lo, hi in BANDS}


def sources(p, r):
    """Low-temperature heat (TWh/yr) each plant type can give the cascade, with its supply temperature."""
    x = r["x"]; hb = r["hub_spec"]; R = p["ROUTES"]
    eff_th = 0.33   # [A] steam-cycle efficiency of Laguna Verde and new LWRs; fusion 0.40
    out = dict(
        electrolysers=(x["h_ely"] * p["ELECTROLYSIS"]["kwh_kg"] * C["ely_heat_frac"], C["ely_supply_c"]),
        steam_electrolysis=(x["h_htse"] * (p["NUCLEAR_H2"]["htse"]["kwh_e_kg"] + p["NUCLEAR_H2"]["htse"]["kwh_th_kg"]) * C["htse_heat_frac"],
                            C["plant_supply_c"] - 10.0),
        pyrolysis=(x["h_pyro"] * p["PYRO"]["heat_kwh_kg"] * C["pyro_reject_frac"], C["plant_supply_c"]),
        htl_plants=(x["htl"] * R["htl"]["heat_mwh_t"] * C["htl_reject_frac"], C["plant_supply_c"]),   # Mt x MWh/t = TWh
        htgr_hubs=(max(0.0, x["hubs"] * hb["low_twh"] - x["heat_sold"] - x["asp_hub"]), C["hub_supply_c"]),
        condensers=(((x["lv"] + x["lwr"]) * (1 / eff_th - 1) + x["fus"] * (1 / 0.40 - 1)) * C["condenser_frac"], C["condenser_c"]),
    )
    return {k: (v * (1 - C["loop_loss"]), t) for k, (v, t) in out.items()}


def site_mwh_per_t(use, sites, kg_m2_yr):
    """Mean heat per tonne of product over the given sites (weights = hub-site market shares)."""
    w = dict(I.AGRIFOOD_SITE_SHARE); tot = sum(w.get(s, 0.0) for s in sites)
    kwh_m2 = sum(float(I.SITE_HEAT[s][f"{use}_kwh_m2_yr"]) * w.get(s, 0.0) for s in sites) / tot
    return kwh_m2 / kg_m2_yr   # kWh/m2/yr / (kg/m2/yr) = kWh/kg = MWh/t


def demands(p, r):
    """Heat (TWh/yr) each cascade use can absorb, with products and the fuel it would otherwise burn."""
    sites = [s for s, _ in I.AGRIFOOD_SITE_SHARE]; coastal = [s for s in sites if I.SITE_HEAT[s]["coastal"] == "True"]
    meth = r["methane_program"]
    # crop dryers in reach of the seven sites, less what the LP already sold to them (HTG)
    served = {u["key"]: u["served_twh"] for u in r["agrifood"]["uses"]}
    crops = [u for u in M.agrifood_uses(p) if u["group"] == "dry"]
    crop_twh = {u["key"]: max(0.0, u["in_reach_twh"] - served.get(u["key"], 0.0)) for u in crops}
    asp_dry_twh = meth["asparagopsis_t_dry"] * Q["water_t_per_t_dw"] * Q["dryer_mwh_per_t_water"] / 1e6
    shrimp_t = AQ["shrimp_cap_share"] * dict((a[0], a[3]) for a in I.AGRIFOOD)["shrimp"]
    shrimp_mwh_t = site_mwh_per_t("shrimp", sites, AQ["shrimp_kg_m2_yr"])
    fish_mwh_t = site_mwh_per_t("fish", coastal, AQ["fish_kg_m2_yr"])
    return dict(crops=crop_twh, crop_meta={u["key"]: u for u in crops}, asp_dry_twh=asp_dry_twh,
                shrimp_t=shrimp_t, shrimp_mwh_t=shrimp_mwh_t, shrimp_twh=shrimp_t * shrimp_mwh_t / 1e6,
                fish_t=AQ["fish_t"], fish_mwh_t=fish_mwh_t, fish_twh=AQ["fish_t"] * fish_mwh_t / 1e6,
                asp_tank_twh=meth["asparagopsis_heat_twh"], asp_t=meth["asparagopsis_t_dry"])


def cascade(p, r):
    src = sources(p, r); dem = demands(p, r)
    supply = {b: sum(v * band_split(t)[b] for v, t in src.values()) for b, _, _ in BANDS}
    # MX V2.5: band 0, nutrient evaporators (multi-effect, need >= 70 C supply); their last-effect condenser heat (~40 C) goes on
    # to the shrimp and fish band. Electric vapour recompression covers what the cascade cannot.
    NLp = I.NUTRIENT_LOOP; evap = r.get("nutrient_evap", dict(heat_twh=0.0))
    hot = sum(v * band_split(t)["dry"] for v, t in src.values() if t >= NLp["med_top_c"])
    evap_used = min(hot, evap["heat_twh"])
    left = supply["dry"] - evap_used; used = {}
    take = min(left, dem["asp_dry_twh"]); used["asparagopsis_drying"] = take; left -= take
    for k in sorted(dem["crops"], key=lambda k: -dem["crop_meta"][k]["value_usd_per_mwh_rej"]):
        take = min(left, dem["crops"][k]); used["dry_" + k] = take; left -= take
    # band 2: shrimp then fish (unused dryer-band heat can serve them)
    left += supply["aqua"] + evap_used * NLp["med_condenser_return"]
    for k in ("shrimp", "fish"):
        take = min(left, dem[k + "_twh"]); used[k] = take; left -= take
    # band 3: Asparagopsis tanks
    left += supply["asp"]
    take = min(left, dem["asp_tank_twh"]); used["asparagopsis_tanks"] = take; left -= take
    hp_twh = dem["asp_tank_twh"] - take   # any shortfall is met by heat pumps (COP from ASP_HEAT)
    # fuel and CO2 avoided: crops displace their own fuel (mostly LPG); every other use is benchmarked against natural gas
    gas_eff, gas_usd = I.FUELS["gas"][1], C["gas_usd_mwh"]
    rows = []
    for k, twh in used.items():
        if k.startswith("dry_"):
            m = dem["crop_meta"][k[4:]]; price, eff, ci = I.FUELS[m["fuel"]]
            fuel = twh / eff; rows.append(dict(use=k, label=m["label"], heat_twh=twh, fuel=m["fuel"], fuel_twh=fuel,
                                               co2_mt=fuel * ci, fuel_cost_bn=fuel * price / 1e3))
        else:
            eff = C["gas_dryer_eff"] if k == "asparagopsis_drying" else gas_eff
            fuel = twh / eff
            rows.append(dict(use=k, label=k.replace("_", " "), heat_twh=twh, fuel="gas", fuel_twh=fuel, co2_mt=fuel * GAS_CI,
                             fuel_cost_bn=fuel * gas_usd / 1e3))
    gen_ci = r["emissions_mt"]["electricity"] / r["el_generation_twh"]
    if evap_used > 0:   # MX V2.5: MED on cascade heat in place of vapour recompression
        el_saved = evap_used / (NLp["latent_mwh_t"] / NLp["med_effects"] * NLp["med_preheat"]) * (NLp["mvr_kwh_t"] - NLp["med_el_kwh_t"]) / 1e3
        rows.insert(0, dict(use="nutrient_evaporation", label="nutrient evaporation (MED in place of MVR)", heat_twh=evap_used,
                            fuel="electricity", fuel_twh=el_saved, co2_mt=el_saved * gen_ci,
                            fuel_cost_bn=el_saved * NLp["elec_usd_mwh"] / 1e3))
    heat_used = sum(used.values()) + evap_used
    cost_bn = heat_used * (C["delivery_usd_mwh"] + C["hx_usd_mwh"]) / 1e3
    hp_el = hp_twh / I.ASP_HEAT["hp_cop"]
    tot = dict(supply_twh=sum(v for v, _ in src.values()), supply_by_source_twh={k: v for k, (v, _) in src.items()},
               supply_by_band_twh=supply, heat_used_twh=heat_used, heat_unused_twh=left,
               demand_twh=dict(asp_drying=dem["asp_dry_twh"], crops=sum(dem["crops"].values()), shrimp=dem["shrimp_twh"],
                               fish=dem["fish_twh"], asp_tanks=dem["asp_tank_twh"]),
               evaporation_heat_twh=evap_used, evaporation_recycled_twh=evap_used * NLp["med_condenser_return"], evaporation_demand_twh=evap["heat_twh"], evaporation_hot_supply_twh=hot,
               heat_pump_twh=hp_twh, asp_tanks_from_cascade_twh=used["asparagopsis_tanks"], heat_pump_elec_twh=hp_el, heat_pump_cost_bn=hp_el * I.AGRIFOOD_TECH["elec_usd_mwh"] / 1e3,
               fuel_avoided_twh=sum(x["fuel_twh"] for x in rows), co2_avoided_mt=sum(x["co2_mt"] for x in rows) - hp_el * gen_ci,
               fuel_cost_avoided_bn=sum(x["fuel_cost_bn"] for x in rows), cascade_cost_bn=cost_bn)
    tot["net_value_bn"] = tot["fuel_cost_avoided_bn"] - cost_bn - tot["heat_pump_cost_bn"]
    prod = dict(shrimp_t=dem["shrimp_t"], shrimp_mwh_t=dem["shrimp_mwh_t"], fish_t=dem["fish_t"], fish_mwh_t=dem["fish_mwh_t"],
                asparagopsis_t_dry=dem["asp_t"],
                shrimp_revenue_bn=dem["shrimp_t"] * AQ["shrimp_price_mxn_kg"] / I.FX_MXN_USD / 1e6,
                shrimp_margin_bn=dem["shrimp_t"] * (AQ["shrimp_price_mxn_kg"] - AQ["shrimp_cost_mxn_kg"]) / I.FX_MXN_USD / 1e6,
                fish_revenue_bn=dem["fish_t"] * AQ["fish_price_mxn_kg"] / I.FX_MXN_USD / 1e6,
                fish_revenue_low_bn=dem["fish_t"] * AQ["fish_price_mxn_kg"] * AQ["fish_price_low_share"] / I.FX_MXN_USD / 1e6)
    return dict(total=tot, uses=rows, products=prod)


def cattle(p, r):
    """Enteric-methane abatement by herd, central and low cases (an agricultural co-benefit, not in transport emissions)."""
    out = {}
    for case in ("central", "low"):
        pp = copy.deepcopy(p); pp["asp_case"] = case
        m = M.methane_program(pp)
        out[case] = dict(asparagopsis_t_dry=m["asparagopsis_t_dry"], by_herd_mt=m["enteric_abatement_by_herd_mt"],
                         enteric_abatement_mt=m["enteric_abatement_mt"], share_of_enteric=m["enteric_abatement_mt"] / p["AG"]["enteric_mt_co2e"])
    pp = copy.deepcopy(p); pp["asp_freeze_dry"] = True
    out["freeze_dry_t_dry"] = M.methane_program(pp)["asparagopsis_t_dry"]
    return out


def dryers_vs_gas(p):
    """Per tonne of product: heat, natural gas a direct-fired dryer would burn, its CO2 and cost, and the cascade's cost."""
    rows = []
    for key, label, grp, qty, unit, mwh_u, reach, fuel, src in p["AGRIFOOD"]:
        if grp != "dry": continue
        rows.append(dict(product=label, unit=unit, heat_mwh=mwh_u))
    rows.append(dict(product="Asparagopsis (warm-air drying below 40 C)", unit="t dry",
                     heat_mwh=Q["water_t_per_t_dw"] * Q["dryer_mwh_per_t_water"]))
    for x in rows:
        gas = x["heat_mwh"] / C["gas_dryer_eff"]
        x.update(gas_mwh=gas, gas_co2_t=gas * GAS_CI, gas_cost_usd=gas * C["gas_usd_mwh"],
                 cascade_cost_usd=x["heat_mwh"] * (C["delivery_usd_mwh"] + C["hx_usd_mwh"]), electricity_mwh=0.0)
    fd = Q["water_t_per_t_dw"] * Q["freeze_dry_kwh_per_t_water"] / 1e3
    rows.append(dict(product="Asparagopsis (electric freeze drying)", unit="t dry", heat_mwh=0.0, gas_mwh=0.0, gas_co2_t=0.0,
                     gas_cost_usd=0.0, cascade_cost_usd=fd * I.AGRIFOOD_TECH["elec_usd_mwh"], electricity_mwh=fd))
    return rows


def run(p, res, names):
    return {k: dict(cascade(p, res[k]), cattle=cattle(p, res[k])) for k in names}
