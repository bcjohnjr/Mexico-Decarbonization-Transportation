"""MX V2.5: regional nitrogen, phosphorus and potassium loop for the biomass that feeds HTL plants at the hub sites.

Residues leave their fields for HTL plants at the seven hub sites. Their nutrients come back only if someone hauls them back.
For each farm region this module compares five ways to handle the nutrients of one tonne of dry HTL feed:

    buy         treat the aqueous phase as wastewater, leave the char at the hub, buy all N, P and K
    char        haul only the char back (it carries most of the P); buy the rest
    raw         haul the char and the raw aqueous phase (about 4.5 t of liquid per t of feed) back
    conc        evaporate the aqueous phase to a 25%-solids slurry, then haul slurry and char back
    conc_acid   as conc, acidified first so the ammonium stays in the slurry instead of leaving with the vapour

Evaporation uses multi-effect evaporators on 60-80 C waste heat from the cascade (mx4_cascade.py) where heat is spare, and
electric vapour recompression where it is not. The cheapest option is chosen per region and per feedstock; its cost per tonne
replaces the fixed nutrient adder of V2.4 in the least-cost model, and its electricity enters the model's power balance.

    import mx5_nutrients as N;  N.lp_terms(p)      -> per-tonne costs and electricity used by mx1_model.solve
                                N.run(p, res, names) -> regional balance on solved models (after the cascade)
"""
import numpy as np
import mx1_inputs as I

L = I.NUTRIENT_LOOP
OPTIONS = ("buy", "char", "raw", "conc", "conc_acid")


def stream_masses(char_t_t):
    """Tonnes per t dry feed: aqueous phase, concentrate, water evaporated, char hauled."""
    ap = L["ap_t_per_t"]; conc = ap * L["ap_dissolved_frac"] / L["conc_solids"]
    return dict(ap=ap, conc=conc, water=ap - conc, char=char_t_t * (1 + L["char_moisture"]))


def heat_mwh_per_t_water():
    return L["latent_mwh_t"] / L["med_effects"] * L["med_preheat"]


def haul_usd_t(km):
    return 2 * L["load_usd_t"] + L["rail_usd_tkm"] * km + L["truck_usd_tkm"] * L["last_mile_km"]


def option_table(npk, km, char_t_t, fert, elec=None, heat_share=0.0, heat_usd_mwh=None):
    """Cost (USD per t dry feed, including buying whatever is not returned), nutrients returned (t per t feed) and
    electricity (MWh per t feed) for each option. heat_share = share of evaporation done on cascade heat."""
    elec = L["elec_usd_mwh"] if elec is None else elec
    heat_usd = (I.CASCADE["delivery_usd_mwh"] + I.CASCADE["hx_usd_mwh"]) if heat_usd_mwh is None else heat_usd_mwh
    m = stream_masses(char_t_t); npk = np.asarray(npk, float); fert = np.asarray(fert, float)
    sa, sc = np.array(L["split_aq"]), np.array(L["split_char"])
    hw = heat_mwh_per_t_water()
    evap_el = m["water"] * (heat_share * L["med_el_kwh_t"] + (1 - heat_share) * L["mvr_kwh_t"]) / 1e3   # MWh per t feed
    evap_heat = m["water"] * heat_share * hw                                                         # MWh per t feed
    credit_evap = m["water"] * L["condensate_usd_m3"] + m["ap"] * L["treat_usd_m3"]
    char_cost = m["char"] * (haul_usd_t(km) + L["spread_char_usd_t"])
    out = {}
    for opt in OPTIONS:
        ret = np.zeros(3); cost = 0.0; el = 0.0; heat = 0.0; haul_tkm = 0.0
        if opt != "buy":
            ret += sc * npk; cost += char_cost; haul_tkm += m["char"] * km
        if opt == "raw":
            ret += sa * npk; cost += m["ap"] * (haul_usd_t(km) + L["spread_slurry_usd_t"]) - m["ap"] * L["treat_usd_m3"]
            haul_tkm += m["ap"] * km
        if opt in ("conc", "conc_acid"):
            keep = np.array([L["n_keep_acid"] if opt == "conc_acid" else L["n_keep_plain"], 1.0, 1.0])
            ret += sa * npk * keep
            cost += m["conc"] * (haul_usd_t(km) + L["spread_slurry_usd_t"]) - credit_evap + evap_heat * heat_usd
            if opt == "conc_acid": cost += m["ap"] * L["acid_kg_per_t_ap"] / 1e3 * L["acid_usd_t"]
            el = evap_el; heat = evap_heat; haul_tkm += m["conc"] * km
        buy = np.maximum(npk - ret, 0.0)
        out[opt] = dict(cost_ex_el=cost + float(buy @ fert), el_mwh=el, cost=cost + float(buy @ fert) + el * elec,
                        returned=ret, bought=buy, heat_mwh=heat, haul_tkm=haul_tkm,
                        water_t=m["water"] if opt in ("conc", "conc_acid") else 0.0)
    return out


def best(npk, km, char_t_t, fert, force=None, **kw):
    """Cheapest option, or the one a policy forces (p['nutrient_policy'] == 'return': concentrate, acidify and haul back)."""
    tab = option_table(npk, km, char_t_t, fert, **kw)
    k = force or min(tab, key=lambda o: tab[o]["cost"])
    return k, tab[k], tab


def forced(p):
    return "conc_acid" if p.get("nutrient_policy") == "return" else None


def fert_prices(p, scarcity=False):
    FP = p["FERT_PRICE"]; f = np.array([FP["n"], FP["p"], FP["k"]], float)
    if scarcity or p.get("nutrient_scarcity"): f = f * np.array([1.0, L["p_scarcity_mult"], L["k_scarcity_mult"]])
    return f


def regional_per_t(p, npk, char_t_t, owed=True):
    """Share-weighted cost adder (USD/t, excluding electricity), electricity (MWh/t) and choice per region for one feedstock.
    owed=False (processing residues already off the field): only what returning is worth, relative to buying nothing."""
    fert = fert_prices(p); npk = np.asarray(npk, float)
    add = el = 0.0; choice = {}
    for name, _, share, _, km in I.NUTRIENT_REGIONS:
        k, row, _ = best(npk, km, char_t_t, fert, force=forced(p))
        base = 0.0 if owed else float(npk @ fert)
        add += share * (row["cost_ex_el"] - base); el += share * row["el_mwh"]; choice[name] = k
    return add, el, choice


def lp_terms(p):
    """Per-tonne terms used by mx1_model.solve when p['nutrient_loop'] is on (default in V2.5)."""
    B = p["BIOMASS"]; C = p["NPK_CROPS"]; ct = p["ROUTES"]["htl"]["char_t_t"]
    tiers = []; el_land = []
    for j, frac in enumerate(B["npk"]):
        owed = j in I.FIELD_TIERS
        add, el, ch = regional_per_t(p, frac, ct, owed=owed)
        tiers.append(add + (L["soil_carbon_upkeep_usd_t"] if owed else 0.0)); el_land.append(el)
    bam, bam_el, _ = regional_per_t(p, C["bamboo"], ct); stalk, stalk_el, _ = regional_per_t(p, C["hemp_stalk"], ct)
    S = p["SEAWEED_PROCESS"]; fert = fert_prices(p)
    marine = {}
    for z in I.SEAWEED:
        npk = np.array([z[7], S["p"], S["k"]])
        k, row, _ = best(npk, L["marine_km"], ct, fert, force=forced(p))
        marine[z[0]] = dict(credit=float(npk @ fert) - row["cost_ex_el"], el_mwh=row["el_mwh"], choice=k)
    return dict(tier_adder=tiers, tier_el=el_land, bamboo_adder=bam, bamboo_el=bam_el, stalk_adder=stalk, stalk_el=stalk_el,
                marine=marine, old_tier_adder=[*L["old_field_adder"]] + [0.0] * (len(B["npk"]) - 2))


# ============================================================================================ after the solve
def evaporation_demand(p, r):
    """Water to evaporate (Mt) and MED heat it would take (TWh), from the solved feed of the HTL plants."""
    x = r["x"]; B = p["BIOMASS"]; ct = p["ROUTES"]["htl"]["char_t_t"]; fert = fert_prices(p)
    pool = x["htl"] + x["pbtl"] + x["cel"]; sh = x["htl"] / pool if pool > 0 else 0.0
    water = 0.0
    feeds = [(x[f"b{j+1}"] * sh, frac) for j, frac in enumerate(B["npk"])]
    feeds += [(x["bamboo"] * sh, p["NPK_CROPS"]["bamboo"]), (x["hemp_mha"] * p["HEMP"]["stalk_t_ha"] * sh, p["NPK_CROPS"]["hemp_stalk"])]
    for t, frac in feeds:
        for _, _, share, _, km in I.NUTRIENT_REGIONS:
            k, row, _ = best(frac, km, ct, fert, force=forced(p))
            water += t * share * row["water_t"]
    for z in I.SEAWEED:
        t = x[f"kh_{z[0]}"]; S = p["SEAWEED_PROCESS"]
        k, row, _ = best([z[7], S["p"], S["k"]], L["marine_km"], ct, fert, force=forced(p))
        water += t * row["water_t"]
    return dict(water_mt=water, heat_twh=water * heat_mwh_per_t_water())


def run_one(p, r):
    """Regional balance for one solved model. r['cascade'] (if present) gives the waste heat that went to evaporation."""
    x = r["x"]; B = p["BIOMASS"]; C = p["NPK_CROPS"]; ct = p["ROUTES"]["htl"]["char_t_t"]; fert = fert_prices(p)
    R = p["NPK_RECOVERY"]
    dem = evaporation_demand(p, r)
    cas = r.get("cascade", {}).get("total", {})
    heat_used = cas.get("evaporation_heat_twh", 0.0)
    hs = min(1.0, heat_used / dem["heat_twh"]) if dem["heat_twh"] > 0 else 0.0
    pool = x["htl"] + x["pbtl"] + x["cel"]
    share = {k: (x[k] / pool if pool > 0 else 0.0) for k in ("htl", "pbtl", "cel")}
    feeds = [(f"b{j+1}", x[f"b{j+1}"], frac, j in I.FIELD_TIERS) for j, frac in enumerate(B["npk"])]
    feeds += [("bamboo", x["bamboo"], C["bamboo"], True), ("hemp_stalk", x["hemp_mha"] * p["HEMP"]["stalk_t_ha"], C["hemp_stalk"], True)]
    regions = []
    tot = dict(removed=np.zeros(3), slurry=np.zeros(3), char=np.zeros(3), other_routes=np.zeros(3), bought=np.zeros(3),
               cost_bn=0.0, el_twh=0.0, heat_twh=0.0, water_mt=0.0, haul_mtkm=0.0, acid_kt=0.0, char_all=np.zeros(3))
    opts_nat = {o: dict(cost_bn=0.0, returned=np.zeros(3)) for o in OPTIONS}
    for name, states, rs, hub, km in I.NUTRIENT_REGIONS:
        row = dict(region=name, states=states, hub=hub, rail_km=km, share=rs, removed=np.zeros(3), slurry=np.zeros(3),
                   char=np.zeros(3), other_routes=np.zeros(3), bought=np.zeros(3), cost_bn=0.0, el_twh=0.0, heat_twh=0.0,
                   water_mt=0.0, haul_mtkm=0.0, choice={})
        for key, t_all, frac, owed in feeds:
            t = t_all * rs; frac = np.asarray(frac, float)
            if t <= 0: continue
            row["removed"] += t * frac
            t_h = t * share["htl"]
            k, best_row, tab = best(frac, km, ct, fert, force=forced(p), heat_share=hs)
            row["choice"][key] = k
            sa, sc = np.array(L["split_aq"]), np.array(L["split_char"])
            tot["char_all"] += t_h * sc * frac
            ret_c = sc * frac if k != "buy" else np.zeros(3)
            row["char"] += t_h * ret_c; row["slurry"] += t_h * (best_row["returned"] - ret_c)
            # pyrolysis and cellulosic routes keep the V2.4 recovery shares, returned locally at no modelled cost
            for rt in ("pbtl", "cel"): row["other_routes"] += t * share[rt] * frac * np.array(R[rt])
            row["cost_bn"] += t_h * (best_row["cost"] - float(best_row["bought"] @ fert)) / 1e3   # loop cost, purchases separate
            row["el_twh"] += t_h * best_row["el_mwh"]; row["heat_twh"] += t_h * best_row["heat_mwh"]
            row["water_mt"] += t_h * best_row["water_t"]; row["haul_mtkm"] += t_h * best_row["haul_tkm"]
            if k == "conc_acid": tot["acid_kt"] += t_h * L["ap_t_per_t"] * L["acid_kg_per_t_ap"]
            for o in OPTIONS:
                tr = tab[o]; opts_nat[o]["cost_bn"] += t_h * tr["cost"] / 1e3; opts_nat[o]["returned"] += t_h * tr["returned"]
        row["bought"] = np.maximum(row["removed"] - row["slurry"] - row["char"] - row["other_routes"], 0.0)
        row["fert_bn"] = float(row["bought"] @ fert) / 1e3
        for k in ("removed", "slurry", "char", "other_routes", "bought"): tot[k] += row[k]
        for k in ("cost_bn", "el_twh", "heat_twh", "water_mt", "haul_mtkm"): tot[k] += row[k]
        regions.append(row)
    # marine biomass: nutrients new to the land, delivered from coastal hubs
    S = p["SEAWEED_PROCESS"]; marine = np.zeros(3)
    for z in I.SEAWEED:
        t = x[f"kh_{z[0]}"]
        if t <= 0: continue
        _, mr, _ = best([z[7], S["p"], S["k"]], L["marine_km"], ct, fert, force=forced(p), heat_share=hs)
        marine += t * mr["returned"]
    bought = np.maximum(tot["removed"] - tot["slurry"] - tot["char"] - tot["other_routes"] - marine, 0.0)
    kt = lambda v: dict(n=float(v[0] * 1e3), p=float(v[1] * 1e3), k=float(v[2] * 1e3))
    # desert soil: HTL char from land residue sent to the desert takes its P and K off the farms for good
    char_mt = x["htl"] * ct
    land_char_npk = tot["char_all"]
    desert_debit = dict(char_mt=char_mt, n_kt=float(land_char_npk[0] * 1e3), p_kt=float(land_char_npk[1] * 1e3),
                        k_kt=float(land_char_npk[2] * 1e3), replace_bn=float(land_char_npk @ fert) / 1e3)
    reg_out = []
    for rw in regions:
        reg_out.append(dict(region=rw["region"], states=rw["states"], hub=rw["hub"], rail_km=rw["rail_km"], share=rw["share"],
                            removed_kt=kt(rw["removed"]), slurry_kt=kt(rw["slurry"]), char_kt=kt(rw["char"]),
                            other_routes_kt=kt(rw["other_routes"]), bought_kt=kt(rw["bought"]), loop_cost_bn=rw["cost_bn"],
                            fert_bn=rw["fert_bn"], el_twh=rw["el_twh"], heat_twh=rw["heat_twh"], water_mt=rw["water_mt"],
                            haul_mtkm=rw["haul_mtkm"], choice=rw["choice"]))
    return dict(regions=reg_out, heat_share=hs, evaporation=dem,
                total=dict(removed_kt=kt(tot["removed"]), slurry_kt=kt(tot["slurry"]), char_kt=kt(tot["char"]),
                           other_routes_kt=kt(tot["other_routes"]), marine_kt=kt(marine), bought_kt=kt(bought),
                           fert_bn=float(bought @ fert) / 1e3, loop_cost_bn=tot["cost_bn"], el_twh=tot["el_twh"],
                           heat_twh=tot["heat_twh"], water_mt=tot["water_mt"], haul_mtkm=tot["haul_mtkm"], acid_kt=tot["acid_kt"],
                           p_returned_share=float((tot["slurry"][1] + tot["char"][1] + tot["other_routes"][1]) / max(tot["removed"][1], 1e-12)),
                           k_returned_share=float((tot["slurry"][2] + tot["char"][2] + tot["other_routes"][2]) / max(tot["removed"][2], 1e-12)),
                           n_returned_share=float((tot["slurry"][0] + tot["char"][0] + tot["other_routes"][0]) / max(tot["removed"][0], 1e-12))),
                options={o: dict(cost_bn=v["cost_bn"], returned_kt=kt(v["returned"])) for o, v in opts_nat.items()},
                desert_debit=desert_debit)


def per_t_options(p, km_list=(50, 100, 200, 400, 700, 1000)):
    """Cost per t of field crop residue (tier 1) for each option against haul distance, with and without cascade heat."""
    frac = p["BIOMASS"]["npk"][0]; ct = p["ROUTES"]["htl"]["char_t_t"]; fert = fert_prices(p)
    rows = []
    for km in km_list:
        for hs in (0.0, 1.0):
            tab = option_table(frac, km, ct, fert, heat_share=hs)
            for o, v in tab.items():
                rows.append(dict(km=km, heat_share=hs, option=o, cost_usd_t=v["cost"], n_kg=v["returned"][0] * 1e3,
                                 p_kg=v["returned"][1] * 1e3, k_kg=v["returned"][2] * 1e3, el_kwh=v["el_mwh"] * 1e3,
                                 heat_kwh=v["heat_mwh"] * 1e3))
    return rows


def run(p, res, names):
    return {k: run_one(p, res[k]) for k in names}
