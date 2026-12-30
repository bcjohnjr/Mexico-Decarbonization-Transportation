"""MX V2.4: close the hydrogen balance of the backup turbines (referee report on MX V2.3, item 3).

MX V2.7: the store is cyclic over the 16 years (it ends as full as it began), the main plants run at a constant rate, the
batteries, overbuild, turbines and caverns are chosen together, compression electricity enters the annual LP, and the firming
allowance removed is the one the LP charges.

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

HS = I.H2STORE; P = D3.D; EL = I.ELECTROLYSIS; KEEP = 1.0 - I.PYRO["h2_leak"]   # MX V3.0: spare-power electrolysers also make up leakage
CAP_GRID_GW = (0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 20.0, 25.0, 30.0, 40.0)
ELY_REF_CF = 0.60   # [A] utilisation behind ELECTROLYSIS["capex_cost_kg"]; turns USD/kg into USD/kW-yr


def ely_usd_kw_yr():
    return EL["capex_cost_kg"] * ELY_REF_CF * 8760.0 / EL["kwh_kg"]


def store(uns_gw, cur_gw, cap_gw, steady=0.0, kwh_kg=None, trace=False):
    """Hourly hydrogen inventory over 2010-2025, cyclic (MX V2.7): the store ends the 16 years as full as it began.
    A share `steady` of the turbines' hydrogen comes from the main hydrogen plants (the LP) at a constant rate, so those plants
    need no spare capacity; the rest from electrolysers of cap_gw on curtailed power (less compression). Production over the
    record equals the draw exactly. V2.4-V2.6 refilled at the past 12 months' average draw, which did not close the balance.
    Returns (feasible, storage kg, share supplied, electrolyser full-load hours)."""
    kwh_kg = kwh_kg or (EL["kwh_kg"] + HS["compress_kwh_kg"]) / KEEP   # per kg delivered
    draw = uns_gw * 1e6 / (P["h2t_eff"] * P["h2_lhv_kwh_kg"])                  # kg/h burned
    if draw.sum() <= 0: return True, 0.0, 1.0, 0.0
    need = draw.sum() * (1 - steady)
    if need > 0:
        make = np.minimum(cur_gw, cap_gw) * 1e6 / kwh_kg                         # kg/h possible
        can = make.sum()
        if can < need: return False, float("nan"), steady + can / draw.sum(), 0.0
        make_used = make * (need / can)                                          # spill what is not needed, evenly
    else: make_used = 0.0
    inv = np.cumsum(make_used + draw.mean() * steady - draw)                     # ends at zero = where it started
    if trace: return inv - min(inv.min(), 0.0), float(-min(inv.min(), 0.0))      # inventory after each hour; inventory at the start
    flh = float(np.sum(make_used) * kwh_kg / max(cap_gw * 1e6, 1e-9) / (len(draw) / 8766.0)) if need > 0 else 0.0
    return True, float(max(inv.max(), 0.0) - min(inv.min(), 0.0)), 1.0, flh


STEADY_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)


def h2_options(uns, cur, h2p, el_usd_mwh):
    """Every way to make and store the turbines' hydrogen for one residual series, with its annual cost."""
    nyr = len(uns) / 8766.0; kg_yr = uns.sum() * 1e6 / (P["h2t_eff"] * P["h2_lhv_kwh_kg"]) / nyr; opts = []
    lp_usd_kg = h2p + HS["compress_kwh_kg"] * el_usd_mwh / 1e3                   # LP hydrogen plus compression electricity
    for f in STEADY_GRID:
        for cap in (CAP_GRID_GW if f < 1.0 else (0.0,)):
            ok, kg, share, flh = store(uns, cur, cap, f)
            if not ok: continue
            st = f * kg_yr * lp_usd_kg / 1e9
            opts.append(dict(steady_share=f, ely_gw=cap, storage_kg=kg, ely_full_load_h=flh, steady_cost_bn=st,
                             cost_bn=cap * ely_usd_kw_yr() / 1e3 + kg * HS["usd_per_kg_cap_yr"] / 1e9 + st))
    return opts, kg_yr


def close_one(base, sc, prof, loc, SH, tol=1e-4, max_it=10):
    """MX V2.7: batteries, solar and wind overbuild, turbines and caverns are chosen together at least cost, then the annual LP
    is re-solved with the turbines' hydrogen and its compression electricity, until the hydrogen converges."""
    extra = 0.0; hist = []; E = base["ELEC"]; design = None
    for it in range(max_it):
        r = M.run_scenario(base, dict(sc, extra_h2_mt=extra, extra_el_twh=extra * HS["compress_kwh_kg"]))
        _, grid, _ = D3.firming(r, E, SH, prof, loc)
        h2p = r["shadow"]["h2_usd_kg"]; elp = r["shadow"]["el_usd_mwh"]; cand = []
        for s in P["grid_overbuild"]:
            if design is not None and s != design[0]: continue
            net2, _ = D3.simulate(r, E, SH, prof, loc, s, s)
            for e in P["grid_batt_gwh"]:
                if design is not None and e != design[1]: continue
                res, _ = D3.battery(net2, e, e / P["batt_hours"], P["batt_rt"])
                uns, cur = np.clip(-res, 0, None), np.clip(res, 0, None)
                opts, kg_yr = h2_options(uns, cur, h2p, elp); o = min(opts, key=lambda q: q["cost_bn"])
                g = grid[(grid.overbuild == s) & (grid.batt_gwh == e)].iloc[0].to_dict()
                ex = g["firming_cost_bn"] - g["cost_turbine_fuel_bn"]
                cand.append((ex + o["cost_bn"], s, e, g, o, opts, kg_yr, uns, cur))
        tot, s, e, best, pick, opts, kg_yr, uns, cur = min(cand, key=lambda c: c[0])
        short = kg_yr * pick["steady_share"] / 1e9                               # Mt/yr the LP's plants must make
        hist.append(dict(iteration=it, lp_extra_h2_mt=extra, shortfall_mt=short, overbuild=s, batt_gwh=e, backup_twh_yr=best["backup_twh_yr"]))
        if abs(short - extra) < tol: break
        if it >= 4: design = (s, e)                                              # hold the discrete design so the iteration settles
        extra = short
    nyr = len(uns) / 8766.0
    trace, start = store(uns, cur, pick["ely_gw"], pick["steady_share"], trace=True)
    daily = [float(v) / 1e3 for v in trace.reshape(-1, 24).mean(axis=1)] if len(trace) % 24 == 0 else []   # tonnes, daily mean
    allowance = M.firming_allowance_bn(E, r)
    firm_ex_fuel = best["firming_cost_bn"] - best["cost_turbine_fuel_bn"]
    h2_bn = pick["cost_bn"] - pick["steady_cost_bn"]    # the steady share is made (and paid for) inside the LP via extra_h2_mt
    cost = r["integrated_cost_bn"] - allowance + firm_ex_fuel + h2_bn
    lp0 = M.run_scenario(base, sc)["integrated_cost_bn"]                         # annual model without the turbines' hydrogen
    return r, dict(iterations=len(hist), history=hist, turbine_h2_mt=kg_yr / 1e9, from_curtailment_share=1 - pick["steady_share"], steady_share=pick["steady_share"],
                   lp_extra_h2_mt=extra, ely_gw=pick["ely_gw"], ely_full_load_h=pick["ely_full_load_h"],
                   ely_electricity_twh=kg_yr * (1 - pick["steady_share"]) * (EL["kwh_kg"] + HS["compress_kwh_kg"]) / KEEP / 1e9,
                   compression_twh=extra * HS["compress_kwh_kg"],
                   curtailment_twh_yr=cur.sum() / nyr / 1e3, storage_tonnes=pick["storage_kg"] / 1e3, inventory_start_t=start / 1e3,
                   inventory_end_t=float(trace[-1]) / 1e3, inventory_min_t=float(trace.min()) / 1e3,
                   storage_days_of_average_draw=pick["storage_kg"] / max(kg_yr / 365.0, 1e-9),
                   storage_twh_h2=pick["storage_kg"] * P["h2_lhv_kwh_kg"] / 1e9, h2_infra_cost_bn=h2_bn,
                   ely_cost_bn=pick["ely_gw"] * ely_usd_kw_yr() / 1e3, storage_cost_bn=pick["storage_kg"] * HS["usd_per_kg_cap_yr"] / 1e9,
                   water_mm3=kg_yr / KEEP * EL["water_l_kg"] / 1e9, backup_gw=best["backup_gw"], backup_twh_yr=best["backup_twh_yr"],
                   batt_gwh=best["batt_gwh"], overbuild=best["overbuild"], **{q: best[q] for q in ("cost_overbuild_bn", "cost_battery_bn", "cost_turbine_capacity_bn")}, firming_ex_fuel_bn=firm_ex_fuel,
                   turbine_fuel_v23_bn=best["cost_turbine_fuel_bn"], lp_annual_bn=lp0, lp_h2_cost_bn=r["integrated_cost_bn"] - lp0,
                   lp_cost_bn=r["integrated_cost_bn"], lp_firming_allowance_bn=allowance,
                   adder_closed_bn=cost - lp0, cost_closed_bn=cost, gas_pyrolysis_tcf_yr=r["gas_pyrolysis_tcf_yr"],
                   carbon_mt=r["carbon_mt"], carbon_eol_co2_mt=r["carbon_eol_co2_mt"],
                   emissions_by_lca_mt={k: v["total"] for k, v in r["emissions_by_lca_mt"].items()}, options=opts,
                   inventory_daily_t=daily, first_day=str(loc.iloc[0].date()))


def run(base, names, SH):
    prof, t, loc = D3.load_profiles(); scs = {s["name"]: s for s in M.SCENARIOS + M.FUSION_SCENARIOS}
    res, out = {}, {}
    for k in names:
        res[k], out[k] = close_one(base, scs[k], prof, loc, SH)
    return res, out
