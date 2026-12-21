"""MX V2.4: close the hydrogen balance of the backup turbines (referee report on MX V2.3, item 3).

In V2.3 the 16-year dispatch priced turbine hydrogen at the LP's shadow price but did not show where it came from or how it
was stored. Here, hour by hour over 2010-2025, dedicated electrolysers run only on electricity that would otherwise be
curtailed, the hydrogen goes into salt caverns, and the turbines draw it when supply falls short. For each model we choose the
electrolyser size that, with the smallest cavern, never lets the store run dry; any hydrogen that curtailment cannot supply is
added to the annual LP's hydrogen demand and the LP and dispatch are iterated. The turbine fuel is then no longer charged at
the shadow price; electrolysers, caverns, compression and water are counted instead.
"""
import numpy as np
import pandas as pd

import mx1_inputs as I
import mx1_model as M
import mx3_dispatch as D3

HS = I.H2STORE; P = D3.D; EL = I.ELECTROLYSIS
CAP_GRID_GW = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 40.0)
ELY_REF_CF = 0.60   # [A] utilisation behind ELECTROLYSIS["capex_cost_kg"]; turns USD/kg into USD/kW-yr


def ely_usd_kw_yr():
    return EL["capex_cost_kg"] * ELY_REF_CF * 8760.0 / EL["kwh_kg"]


def store(uns_gw, cur_gw, cap_gw, steady=0.0, kwh_kg=None, trace=False):
    """Hourly hydrogen inventory: a share of the turbines' hydrogen comes from the main hydrogen plants (the LP), which refill
    at the past 12 months' average draw (so a bad year is replaced the next year, not over sixteen),
    the rest from electrolysers of cap_gw on curtailed power (less compression); turbines draw for uns_gw.
    Returns (feasible, storage kg, share supplied, electrolyser full-load hours)."""
    kwh_kg = kwh_kg or EL["kwh_kg"] + HS["compress_kwh_kg"]
    draw = uns_gw * 1e6 / (P["h2t_eff"] * P["h2_lhv_kwh_kg"])                  # kg/h burned
    make = np.minimum(cur_gw, cap_gw) * 1e6 / kwh_kg                             # kg/h possible
    need = draw.sum() * (1 - steady); can = make.sum()
    if draw.sum() <= 0: return True, 0.0, 1.0, 0.0
    ok = can >= need
    make_used = make * (need / can) if (ok and can > 0) else make                # spill what is not needed, evenly
    roll = pd.Series(draw).rolling(8766, min_periods=1).mean().shift(1).fillna(draw.mean()).values
    inv = np.cumsum(make_used + roll * steady - draw)   # main plants refill at the past 12 months' average draw
    if not ok: return False, float("nan"), steady + can / draw.sum(), 0.0
    if trace: return inv - inv.min()
    return True, float(inv.max() - inv.min()), 1.0, float(make_used.sum() * kwh_kg / max(cap_gw * 1e6, 1e-9) / (len(draw) / 8766.0))


STEADY_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)


def close_one(base, sc, prof, loc, SH, tol=1e-4, max_it=6):
    extra = 0.0; hist = []
    for it in range(max_it):
        r = M.run_scenario(base, dict(sc, extra_h2_mt=extra))
        best, _, fuel = D3.firming(r, base["ELEC"], SH, prof, loc)
        net2, _ = D3.simulate(r, base["ELEC"], SH, prof, loc, best["overbuild"], best["overbuild"])
        res, _ = D3.battery(net2, best["batt_gwh"], best["batt_gwh"] / P["batt_hours"], P["batt_rt"])
        uns, cur = np.clip(-res, 0, None), np.clip(res, 0, None)
        nyr = len(uns) / 8766.0; kg_yr = uns.sum() * 1e6 / (P["h2t_eff"] * P["h2_lhv_kwh_kg"]) / nyr
        opts = []; h2p = r["shadow"]["h2_usd_kg"]
        for f in STEADY_GRID:
            for cap in (CAP_GRID_GW if f < 1.0 else (0.0,)):
                ok, kg, share, flh = store(uns, cur, cap, f)
                if not ok: continue
                cost = cap * ely_usd_kw_yr() / 1e3 + kg * HS["usd_per_kg_cap_yr"] / 1e9 + f * kg_yr * h2p / 1e9
                opts.append(dict(steady_share=f, ely_gw=cap, storage_kg=kg, ely_full_load_h=flh, cost_bn=cost,
                                 steady_cost_bn=f * kg_yr * h2p / 1e9))
        pick = min(opts, key=lambda o: o["cost_bn"])
        short = kg_yr * pick["steady_share"] / 1e9                               # Mt/yr the LP's plants must make
        hist.append(dict(iteration=it, lp_extra_h2_mt=extra, shortfall_mt=short, backup_twh_yr=best["backup_twh_yr"]))
        if abs(short - extra) < tol: break
        extra = short
    trace = store(uns, cur, pick["ely_gw"], pick["steady_share"], trace=True)
    daily = [float(v) / 1e3 for v in trace.reshape(-1, 24).mean(axis=1)] if len(trace) % 24 == 0 else []   # tonnes, daily mean
    E = base["ELEC"]; vre = r["el_supply_twh"]["solar"] + r["el_supply_twh"]["onshore_wind"] + r["el_supply_twh"]["offshore_wind"]
    allowance = (E["vre_firming"] * vre + E["storage_firm"] * r["storage_firm_twh"]) / 1e3
    firm_ex_fuel = best["firming_cost_bn"] - best["cost_turbine_fuel_bn"]
    h2_bn = pick["cost_bn"] - pick["steady_cost_bn"]    # the steady share is made (and paid for) inside the LP via extra_h2_mt
    cost = r["integrated_cost_bn"] - allowance + firm_ex_fuel + h2_bn
    return r, dict(iterations=len(hist), history=hist, turbine_h2_mt=kg_yr / 1e9, from_curtailment_share=1 - pick["steady_share"], steady_share=pick["steady_share"],
                   lp_extra_h2_mt=extra, ely_gw=pick["ely_gw"], ely_full_load_h=pick["ely_full_load_h"],
                   ely_electricity_twh=kg_yr * (1 - pick["steady_share"]) * (EL["kwh_kg"] + HS["compress_kwh_kg"]) / 1e9,
                   curtailment_twh_yr=cur.sum() / nyr / 1e3, storage_tonnes=pick["storage_kg"] / 1e3,
                   storage_days_of_average_draw=pick["storage_kg"] / max(kg_yr / 365.0, 1e-9),
                   storage_twh_h2=pick["storage_kg"] * P["h2_lhv_kwh_kg"] / 1e9, h2_infra_cost_bn=h2_bn,
                   ely_cost_bn=pick["ely_gw"] * ely_usd_kw_yr() / 1e3, storage_cost_bn=pick["storage_kg"] * HS["usd_per_kg_cap_yr"] / 1e9,
                   water_mm3=kg_yr * EL["water_l_kg"] / 1e9, backup_gw=best["backup_gw"], backup_twh_yr=best["backup_twh_yr"],
                   batt_gwh=best["batt_gwh"], overbuild=best["overbuild"], firming_ex_fuel_bn=firm_ex_fuel,
                   turbine_fuel_v23_bn=best["cost_turbine_fuel_bn"], lp_cost_bn=r["integrated_cost_bn"], lp_firming_allowance_bn=allowance,
                   adder_closed_bn=firm_ex_fuel + h2_bn - allowance, cost_closed_bn=cost,
                   emissions_by_lca_mt={k: v["total"] for k, v in r["emissions_by_lca_mt"].items()}, options=opts,
                   inventory_daily_t=daily, first_day=str(loc.iloc[0].date()))


def run(base, names, SH):
    prof, t, loc = D3.load_profiles(); scs = {s["name"]: s for s in M.SCENARIOS + M.FUSION_SCENARIOS}
    res, out = {}, {}
    for k in names:
        res[k], out[k] = close_one(base, scs[k], prof, loc, SH)
    return res, out
