"""MX V2.7: life-cycle emissions of what the hourly dispatch and the nutrient loop add to the annual model.

The annual LP charges life-cycle emissions per TWh of electricity it uses. The hourly dispatch then builds more solar and wind
than that (overbuild, mostly curtailed), batteries, hydrogen turbines and caverns; the nutrient loop buys fertilizer and hauls
char or slurry. Added here for each model and supply-chain case (FIRM_LCA in mx1_inputs.py), avoiding double counting:
  - overbuild: (overbuild - 1) x solar and wind energy x the same life-cycle factors (the served energy is already in the LP);
  - batteries, turbines, caverns: embodied emissions / life; the LP's flat firm-storage emissions, which they replace, come off;
  - hydrogen plants (MX V2.8): electrolysers in the LP and on spare power, and pyrolysis plants; and 2% leakage of the hydrogen
    made on spare power (the LP's own hydrogen leakage is in the closed solution);
  - fertilizer: N, P and K bought, less the fertilizer share already inside the liquid-fuel intensity (never below zero);
  - haulage of char and concentrate by rail;
  - the turbines' hydrogen, its electricity and compression are already in the closed LP solution.
"""
import mx1_inputs as I
import mx3_dispatch as D3

CASES = ("present", "partial", "deep")


def add(res_c, h2c, nut):
    F = I.FIRM_LCA; P = D3.D
    for k, h in h2c.items():
        r = res_c[k]; s = r["el_supply_twh"]; o = h["overbuild"] - 1.0; T = nut[k]["total"]
        x = r["x"]; kwh = x["h_ely"] * I.ELECTROLYSIS["kwh_kg"] + x["h_htse"] * I.NUCLEAR_H2["htse"]["kwh_e_kg"]   # TWh a year
        ely_gw = kwh / (8.76 * F["ely_cf"]) + h["ely_gw"]; pyro_gw = x["h_pyro"] * I.H2_LHV_KWH_KG / (8.76 * F["pyro_cf"])
        h["electrolysers_all_gw"] = ely_gw; h["pyrolysis_gw_h2"] = pyro_gw
        h["emissions_lp_by_lca_mt"] = dict(h["emissions_by_lca_mt"]); h["emissions_added_mt"] = {}
        for i, c in enumerate(CASES):
            L = I.LCA_CASES[c]
            share = I.LIQ_COMPONENTS["fertilizer_production"]; mult = 1.0 if i == 0 else share[i]
            embedded = r["liquids_route_intensity_mt"]["total"] * share[0] * mult
            fert = sum(T["bought_kt"][e] * F["fert_kg_kg"][e][i] for e in "npk") / 1e3
            parts = dict(overbuild=o * (s["solar"] * L["pv"] + s["onshore_wind"] * L["onw"] + s["offshore_wind"] * L["osw"]) / 1e3,
                         batteries=h["batt_gwh"] * F["batt_kg_kwh"][i] / P["batt_life"] / 1e3,
                         turbines=h["backup_gw"] * F["turbine_kg_kw"][i] / P["h2t_life"] / 1e3,
                         caverns=h["storage_tonnes"] * 1e3 * F["cavern_kg_kg"][i] / F["cavern_life"] / 1e9,
                         hydrogen_plants=(ely_gw * F["ely_kg_kw"][i] / F["ely_life"] + pyro_gw * F["pyro_kg_kw"][i] / F["pyro_life"]) / 1e3,
                         spare_power_h2_leakage=h["turbine_h2_mt"] * (1 - h["steady_share"]) / (1 - I.PYRO["h2_leak"]) * I.PYRO["h2_leak"] * I.PYRO["gwp_h2"],
                         flat_storage_replaced=-r["storage_firm_twh"] * L["storage"] / 1e3,
                         fertilizer_beyond_liquids=max(fert - embedded, 0.0),
                         haulage=sum(g["haul_mtkm"] for g in nut[k]["regions"]) * F["rail_kg_tkm"][i] / 1e3)
            h["emissions_added_mt"][c] = dict(parts, total=sum(parts.values()), fertilizer_bought=fert, fertilizer_in_liquids=embedded)
            h["emissions_by_lca_mt"][c] = h["emissions_lp_by_lca_mt"][c] + sum(parts.values())
    return h2c
