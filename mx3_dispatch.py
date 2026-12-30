"""MX V2.3: 16-year hourly dispatch (2010-2025 weather) of each model's 2050 transport electricity system.

Replaces the four-representative-day screen of V2.2. For each model the annual LP fixes solar, wind, offshore and firm
capacity and the electricity uses. Every hour of 2010-2025 is then simulated:
  1. solar and wind output = capacity x national hourly capacity factor (mx31_national_profiles.csv.gz);
  2. firm plants (Laguna Verde, HTGR, fusion, geothermal) run flat;
  3. fixed demand = end-use electricity with a managed-charging daily shape and seasonal multipliers [A];
  4. flexible demand (electrolysers and electric process heat, = generation - end use) must be met every week but can follow
     supply up to 1/cf_flex times its average power (hydrogen and heat storage) [A];
  5. existing hydro (30 TWh/yr, 12.6 GW) shaves deficits within each month from a seasonal water budget, carrying unused water
     one month forward [A];
  6. batteries (6-hour, 88% round trip) shift energy chronologically;
  7. what remains unserved is met by hydrogen turbines (55% efficient) burning hydrogen at the model's own hydrogen cost.
The cheapest combination of battery size and solar/wind overbuild is chosen for each model. The hourly firming cost then
replaces the LP's flat firming allowance (vre_firming x VRE + modelled storage), giving the storage-adjusted cost.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
from mx1_model import firming_allowance_bn   # MX V2.7

HERE = Path(__file__).resolve().parent
D = dict(cf_flex=0.60, hydro_gw=12.6, hydro_min_frac=0.15, carry_months=1,
         batt_usd_kwh=110.0, batt_usd_kw=120.0, batt_life=20, batt_fom=0.025, batt_rt=0.88, batt_hours=6.0,
         h2t_usd_kw=800.0, h2t_fom_kw=15.0, h2t_life=25, h2t_eff=0.55, h2_lhv_kwh_kg=33.33, wacc=0.07,
         grid_overbuild=(1.0, 1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.40, 1.50), grid_batt_gwh=(0.0, 25.0, 50.0, 100.0, 200.0, 400.0, 800.0))
SEASON_OF_MONTH = {12: 0, 1: 0, 2: 0, 3: 1, 4: 1, 5: 1, 6: 2, 7: 2, 8: 2, 9: 3, 10: 3, 11: 3}


def crf(r, n): return r * (1 + r) ** n / ((1 + r) ** n - 1)


def load_profiles():
    p = pd.read_csv(HERE / "mx31_national_profiles.csv.gz"); t = pd.to_datetime(p.timestamp_utc, utc=True)
    loc = t - pd.Timedelta(hours=6)                      # central Mexico local standard time
    return p, t, loc


def fixed_load_shape(loc, SH):
    h = loc.dt.hour.values
    day = 0.75 + 0.25 * np.clip(np.sin((h + 0.5 - 7.0) / 12.0 * np.pi), 0, None) * 1.6   # managed charging, as in V2.2 [A]
    seas = np.array(SH["demand"])[np.vectorize(SEASON_OF_MONTH.get)(loc.dt.month.values)]
    s = day * seas; return s / s.mean()


def hydro_budget(loc, SH, twh):
    seas = np.array(SH["hydro"])[np.vectorize(SEASON_OF_MONTH.get)(loc.dt.month.values)]
    w = seas / seas.mean(); return w * twh * 1e3 / 8766.0          # GW-average shape whose mean equals annual energy


def weekly_flex(net0, flex_avg, pmax):
    """Water-filling: flex = clip(net0 - mu, 0, pmax) with each week's energy = 168 x flex_avg."""
    n = len(net0); nw = -(-n // 168); pad = nw * 168 - n
    x = np.concatenate([net0, np.full(pad, net0[-1])]).reshape(nw, 168)
    target = np.full(nw, flex_avg * 168.0); target[-1] = flex_avg * (168 - pad)
    lo = np.full(nw, x.min(1) - pmax - 1); hi = np.full(nw, x.max(1) + 1)
    for _ in range(50):
        mu = 0.5 * (lo + hi); e = np.clip(x - mu[:, None], 0, pmax)
        if pad: e[-1, 168 - pad:] = 0
        s = e.sum(1); big = s > target; lo = np.where(big, mu, lo); hi = np.where(big, hi, mu)
    f = np.clip(x - hi[:, None], 0, pmax)
    if pad: f[-1, 168 - pad:] = 0
    return f.reshape(-1)[:n]


def hydro_dispatch(net1, months, budget_gw, cap, hmin_frac, carry):
    """Monthly peak shaving: h = hmin + clip(deficit - lam, 0, cap - hmin), energy <= budget (+ carried water)."""
    h = np.zeros_like(net1); carried = 0.0
    for m in np.unique(months):
        ix = np.where(months == m)[0]; B = budget_gw[ix].sum() + carried
        hmin = hmin_frac * budget_gw[ix].mean(); d = np.clip(-net1[ix], 0, None)
        base = np.full(len(ix), hmin); room = cap - hmin
        avail = max(B - base.sum(), 0.0)
        if np.clip(d - 0, 0, room).sum() <= avail:
            hh = base + np.clip(d, 0, room)
        else:
            lo, hi = 0.0, d.max()
            for _ in range(40):
                lam = 0.5 * (lo + hi)
                if np.clip(d - lam, 0, room).sum() > avail: lo = lam
                else: hi = lam
            hh = base + np.clip(d - hi, 0, room)
        h[ix] = hh; carried = min(B - hh.sum(), carry * budget_gw[ix].sum()) if carry else 0.0
    return h


def battery(net2, e_gwh, p_gw, rt, ends=None):
    """Chronological greedy battery; returns residual (positive surplus, negative unserved) and discharge.
    MX V2.8: cyclic. The first pass starts half full; the record is then replayed from the final state of charge until it meets the
    first pass again, after which both are the same, so the battery ends the 16 years as full as it began."""
    if e_gwh <= 0: return net2.copy(), 0.0
    eta = rt ** 0.5; x = net2.tolist(); out = [0.0] * len(x); path = [0.0] * len(x); soc = 0.5 * e_gwh
    for i, v in enumerate(x):
        if v > 0:
            c = min(v, p_gw, (e_gwh - soc) / eta); soc += c * eta; out[i] = v - c
        else:
            d = min(-v, p_gw, soc * eta); soc -= d / eta; out[i] = v + d
        path[i] = soc
    start = soc
    for i, v in enumerate(x):
        if v > 0:
            c = min(v, p_gw, (e_gwh - soc) / eta); soc += c * eta; out[i] = v - c
        else:
            d = min(-v, p_gw, soc * eta); soc -= d / eta; out[i] = v + d
        if abs(soc - path[i]) < 1e-12: break                       # rejoined the first pass: the rest is unchanged
        path[i] = soc
    if ends is not None: ends.update(start_gwh=start, end_gwh=path[-1], rejoined_hour=i)
    out = np.array(out); res = out - net2
    return out, float(np.clip(res, 0, None).sum())


def simulate(r, E, SH, prof, loc, pv_scale=1.0, wind_scale=1.0, cf_flex=None, P=D):
    sup = r["el_supply_twh"]; gw = r["gw"]
    osw = 0.5 * (prof.osw_fixed.values + prof.osw_float.values)
    vre = (gw["solar"] * prof.pv.values * pv_scale + gw["onshore_wind"] * prof.onw.values * wind_scale
           + gw["offshore_wind"] * osw * wind_scale)
    firm = (sup["laguna_verde"] + sup["new_lwr_smr"] + sup["htgr_hubs"] + sup["geothermal"] + sup["fusion"]) * 1e3 / 8766.0
    fixed = r["end_use_el_twh"] * 1e3 / 8766.0 * fixed_load_shape(loc, SH)
    flex_avg = max(r["el_generation_twh"] - r["end_use_el_twh"], 0.0) * 1e3 / 8766.0
    cfx = P["cf_flex"] if cf_flex is None else cf_flex
    net0 = vre + firm - fixed
    flex = weekly_flex(net0, flex_avg, flex_avg / cfx) if flex_avg > 0 else np.zeros_like(net0)
    net1 = net0 - flex
    months = (loc.dt.year.values * 12 + loc.dt.month.values)
    hyd = hydro_dispatch(net1, months, hydro_budget(loc, SH, sup["hydro"]), P["hydro_gw"], P["hydro_min_frac"], P["carry_months"])
    return net1 + hyd, dict(vre=vre, firm=firm, fixed=fixed, flex=flex, hydro=hyd)


def firming(r, E, SH, prof, loc, cf_flex=None, P=D, grid=None):
    """Least-cost battery size and solar/wind overbuild; returns the chosen point and the whole grid."""
    k = crf(P["wacc"], P["batt_life"]); kt = crf(P["wacc"], P["h2t_life"]); kv = crf(E["wacc"], E["life"])
    pv_kwyr = E["pv_capex_kw"] * kv + E["pv_fom_kw"]; onw_kwyr = E["onw_capex_kw"] * kv + E["onw_fom_kw"]
    osw_kwyr = 0.5 * (E["osw_fixed"] + E["osw_floating"]) * 8.76 * 0.39    # LCOE x energy per kW, offshore [A]
    h2 = r["shadow"]["h2_usd_kg"]; fuel_usd_mwh = h2 * 1e3 / (P["h2_lhv_kwh_kg"] * P["h2t_eff"])
    nyr = len(loc) / 8766.0; years = loc.dt.year.values; rows = []
    _c = pd.Series(years).value_counts(); full_years = _c[_c > 8000].index
    gw = r["gw"]; vre_cost_kwyr = gw["solar"] * pv_kwyr + gw["onshore_wind"] * onw_kwyr + gw["offshore_wind"] * osw_kwyr
    for s in (grid or P["grid_overbuild"]):
        net2, parts = simulate(r, E, SH, prof, loc, s, s, cf_flex, P)
        for e in P["grid_batt_gwh"]:
            res, thr = battery(net2, e, e / P["batt_hours"], P["batt_rt"])
            uns = np.clip(-res, 0, None); cur = np.clip(res, 0, None)
            B = uns.max(); U = uns.sum() / nyr / 1e3                              # GW, TWh/yr
            c_vre = (s - 1) * vre_cost_kwyr / 1e3
            c_bat = e * P["batt_usd_kwh"] * (k + P["batt_fom"]) / 1e3 + e / P["batt_hours"] * P["batt_usd_kw"] * k / 1e3
            c_h2c = B * (P["h2t_usd_kw"] * kt + P["h2t_fom_kw"]) / 1e3; c_h2f = U * fuel_usd_mwh / 1e3
            cost = c_vre + c_bat + c_h2c + c_h2f
            uy = (pd.Series(uns).groupby(years).sum() / 1e3).loc[sorted(full_years)]
            rows.append(dict(overbuild=s, batt_gwh=e, batt_gw=e / P["batt_hours"], backup_gw=B, backup_twh_yr=U,
                             backup_twh_worst_year=float(uy.max()), worst_year=int(uy.idxmax()),
                             curtail_twh_yr=cur.sum() / nyr / 1e3, curtail_share=cur.sum() / max(parts["vre"].sum() * 1.0, 1e-9),
                             unserved_hours_share=float((uns > 1e-6).mean()), batt_throughput_twh_yr=thr / nyr / 1e3,
                             firming_cost_bn=cost, cost_overbuild_bn=c_vre, cost_battery_bn=c_bat, cost_turbine_capacity_bn=c_h2c,
                             cost_turbine_fuel_bn=c_h2f))
    g = pd.DataFrame(rows); best = g.loc[g.firming_cost_bn.idxmin()].to_dict()
    # backup capacity that each single weather year would have suggested, at the chosen design
    net2, parts = simulate(r, E, SH, prof, loc, best["overbuild"], best["overbuild"], cf_flex, P)
    res, _ = battery(net2, best["batt_gwh"], best["batt_gwh"] / P["batt_hours"], P["batt_rt"])
    uns = pd.Series(np.clip(-res, 0, None)); cnt = pd.Series(years).value_counts()
    full = cnt[cnt > 8000].index; by = uns.groupby(years).max().loc[sorted(full)]     # complete local-time years only
    best.update(backup_gw_by_year={int(y): float(v) for y, v in by.items()}, backup_gw_single_year_min=float(by.min()),
                backup_gw_single_year_median=float(by.median()),
                flex_share_of_generation=float(parts["flex"].sum() / max((parts["vre"] + parts["firm"]).sum(), 1e-9)))
    return best, g, fuel_usd_mwh


def drought(prof, loc, gw, firm_avg=0.0):
    """Longest run of days whose solar+wind output is below half its 16-year mean, for each model's mix."""
    osw = 0.5 * (prof.osw_fixed.values + prof.osw_float.values)
    v = gw["solar"] * prof.pv.values + gw["onshore_wind"] * prof.onw.values + gw["offshore_wind"] * osw
    d = pd.Series(v).groupby(loc.dt.floor("D").values).mean(); low = (d < 0.5 * d.mean()).astype(int).values
    best = run = 0
    for x in low: run = run + 1 if x else 0; best = max(best, run)
    worst7 = d.rolling(7).mean().min() / d.mean()
    return dict(longest_low_days=int(best), worst_week_share_of_mean=float(worst7), low_days_per_year=float(low.sum() / (len(d) / 365.25)))


def run_all(res, base, names, SH, cf_flex=None, P=D):
    prof, t, loc = load_profiles(); E = base["ELEC"]; out = {}; grids = {}
    for k in names:
        r = res[k]; best, g, fuel = firming(r, E, SH, prof, loc, cf_flex, P)
        allowance = firming_allowance_bn(E, r)
        out[k] = dict(best, h2_fuel_usd_mwh=fuel, lp_firming_allowance_bn=allowance, adder_bn=best["firming_cost_bn"] - allowance,
                      cost_with_dispatch_bn=r["integrated_cost_bn"] - allowance + best["firming_cost_bn"],
                      drought=drought(prof, loc, r["gw"]))
        g.insert(0, "scenario", k); grids[k] = g
    return out, pd.concat(grids.values(), ignore_index=True)


def sensitivity(res, base, names, SH, P=D):
    """Dispatch sensitivities: flexibility of electrolysers and electric heat, battery and turbine costs."""
    prof, t, loc = load_profiles(); E = base["ELEC"]; rows = []
    cases = [("central", {}, None), ("electrolysers less flexible (cf 0.90)", {}, 0.90), ("no flexible demand", {}, 0.999),
             ("battery cost x1.5", dict(batt_usd_kwh=P["batt_usd_kwh"] * 1.5, batt_usd_kw=P["batt_usd_kw"] * 1.5), None),
             ("hydrogen turbine cost x1.5", dict(h2t_usd_kw=P["h2t_usd_kw"] * 1.5), None),
             ("battery cost x0.6", dict(batt_usd_kwh=P["batt_usd_kwh"] * 0.6, batt_usd_kw=P["batt_usd_kw"] * 0.6), None)]
    for label, mod, cfx in cases:
        PP = dict(P, **mod)
        for k in names:
            r = res[k]; best, g, fuel = firming(r, E, SH, prof, loc, cfx, PP)
            allowance = firming_allowance_bn(E, r)
            rows.append(dict(case=label, scenario=k, firming_cost_bn=best["firming_cost_bn"], adder_bn=best["firming_cost_bn"] - allowance,
                             cost_with_dispatch_bn=r["integrated_cost_bn"] - allowance + best["firming_cost_bn"],
                             batt_gwh=best["batt_gwh"], backup_gw=best["backup_gw"], backup_twh_yr=best["backup_twh_yr"],
                             overbuild=best["overbuild"], curtail_share=best["curtail_share"]))
    return pd.DataFrame(rows)
