"""MX V2.2 desert reclamation screen: desalinated water (reverse osmosis or multi-effect distillation) for uncultivated coastal desert
in Baja California and Sonora, against what each crop can pay, and how much HTL char and pyrolysis carbon the reclaimed soil could take.

    python mx2_desert.py   -> MX31_Desert.json, mx31_desert_water.csv, mx31_desert_crops.csv
This is a screen beside the least-cost model (it does not change the 2050 transport results)."""
import csv, json, copy
from pathlib import Path
import mx1_inputs as I, mx1_model as M, mx5_nutrients as N5

OUT = Path(__file__).resolve().parent


def run(base, name): return M.run_scenario(copy.deepcopy(base), next(s for s in M.SCENARIOS if s["name"] == name))


def main():
    base = M.apply_progress(M.default_params(), I.PROGRESS["target"]); D = I.DESAL; td = base["ELEC"]["td_adder"]
    res = {k: run(base, k) for k in M.MODELS}
    water = []
    for k, r in res.items():
        el = r["shadow"]["el_usd_mwh"] + td                      # delivered electricity at a coastal plant, USD/MWh
        conv = D["conveyance"]["usd_m3"] + D["conveyance"]["kwh_e_m3"] * el / 1e3
        ro = D["ro"]["non_energy_usd_m3"] + D["ro"]["kwh_e_m3"] * el / 1e3 + conv
        med_e = D["med"]["non_energy_usd_m3"] + D["med"]["kwh_e_m3"] * el / 1e3 + conv
        med_solar = med_e + D["med"]["kwh_th_m3"] * base["CSP"]["mid_lcoh"] / 1e3          # dedicated ~400 C solar heat (pessimistic)
        med_solar_lt = med_e + D["med"]["kwh_th_m3"] * I.CSP_RANGE["mid"][0] / 1e3         # low-end solar heat cost
        med_reject = med_e + D["med"]["kwh_th_m3"] * D["htgr_reject_heat_cost_frac"] * el / 1e3   # HTGR condenser heat
        water.append(dict(model=k, electricity_usd_mwh=el, ro_usd_m3=ro, med_solar_heat_usd_m3=med_solar,
                          med_solar_heat_low_usd_m3=med_solar_lt, med_htgr_reject_usd_m3=med_reject,
                          ro_kwh_e_m3=D["ro"]["kwh_e_m3"] + D["conveyance"]["kwh_e_m3"]))
    with open(OUT / "mx31_desert_water.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(water[0])); w.writeheader(); w.writerows(water)
    ro_cp = next(x["ro_usd_m3"] for x in water if x["model"] == "CP")
    crops = []
    for nm, rev, cost, m3 in I.CROPS_DESERT:
        afford = (rev - cost) / m3
        crops.append(dict(crop=nm, revenue_usd_ha=rev, non_water_cost_usd_ha=cost, water_m3_ha=m3, affordable_water_usd_m3=afford,
                          ro_water_bill_usd_ha=ro_cp * m3, viable_with_ro=afford >= ro_cp))
    with open(OUT / "mx31_desert_crops.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(crops[0])); w.writeheader(); w.writerows(crops)
    # HTGR condenser heat: water it could distil and berry-equivalent area
    H = base["HTGR"]; hrs = 8760 * H["cf"]; steam = H["mwt"] * (1 - H["f_pyro"])
    mwe = H["eta_cond"] * steam - H["z_mid"] * H["mwt"] * H["f_mid"] - H["z_dry"] * H["mwt"] * H["f_dry"]
    reject_twh = (steam - mwe - H["mwt"] * (H["f_mid"] + H["f_dry"])) * hrs / 1e6 * res["HTG"]["hubs"]
    med_m3 = reject_twh * 1e9 / D["med"]["kwh_th_m3"]
    # soil: HTL char and pyrolysis carbon per year, and the area they would amend
    soil = {}
    for k, r in res.items():
        char = r["x"]["htl"] * base["ROUTES"]["htl"]["char_t_t"]                       # Mt/yr
        carb = r["carbon_mt"]
        dd = N5.run_one(base, r)["desert_debit"]   # MX V2.5: land-residue char in the desert takes its P and K off the farms
        soil[k] = dict(htl_char_mt=char, pyro_carbon_mt=carb, char_p_kt=dd["p_kt"], char_k_kt=dd["k_kt"], char_n_kt=dd["n_kt"],
                       char_nutrient_replacement_bn=dd["replace_bn"],
                       char_area_kha=char * 1e6 / I.SOIL_AMEND["htl_char_t_ha"] / 1e3,
                       carbon_area_kha=carb * 1e6 / I.SOIL_AMEND["pyro_carbon_t_ha"] / 1e3,
                       spread_cost_bn=(char + carb) * I.SOIL_AMEND["spread_usd_t"] / 1e3)
    blk = I.DESAL["reclaim_block_ha"]; berry = I.CROPS_DESERT[0]
    js = dict(version="MX V3.1", water=water, crops=crops, htgr_reject_twh=reject_twh, htgr_med_m3_yr=med_m3,
              htgr_med_berry_kha=med_m3 / berry[3] / 1e3, soil=soil,
              block=dict(ha=blk, berries_water_km3=blk * berry[3] / 1e9,
                         berries_ro_twh=blk * berry[3] * (D["ro"]["kwh_e_m3"] + D["conveyance"]["kwh_e_m3"]) / 1e9,
                         berries_water_bn=blk * berry[3] * ro_cp / 1e9))
    (OUT / "MX31_Desert.json").write_text(json.dumps(js, indent=1, default=float))
    return js


if __name__ == "__main__":
    js = main()
    for r in js["water"]: print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
    for r in js["crops"]: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()})
    print(round(js["htgr_reject_twh"], 1), "TWh reject;", round(js["htgr_med_m3_yr"] / 1e6), "Mm3/yr;", round(js["htgr_med_berry_kha"]), "kha berries")
    for k, v in js["soil"].items(): print(k, {a: round(b, 2) for a, b in v.items()})
    print(js["block"])
