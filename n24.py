"""Reads MX V2.2 model outputs and returns every number quoted in the MX V2.2 documents (no hand-typed results)."""
import json, csv
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent / "mx24_repo"
PREV = Path(__file__).resolve().parent.parent / "mx13_repo"
MODELS = ["CP", "REN", "SDG", "HTG", "FUSE", "FUSM"]
NAME_EN = {"CP": "Current policy (CP)", "REN": "Renewable only (REN)", "SDG": "Solar + domestic gas (SDG)", "HTG": "HTGR + domestic gas (HTG)", "FUSE": "Fusion, early plants (FUS-E)",
           "FUSM": "Fusion, mature plants (FUS-M)"}
NAME_ES = {"CP": "Política actual (PA)", "SDG": "Solar + gas nacional (SGN)", "FUSE": "Fusión, primeras plantas (FUS-T)",
           "FUSM": "Fusión, plantas maduras (FUS-M)"}
SHORT_EN = {"CP": "CP", "REN": "REN", "SDG": "SDG", "HTG": "HTG", "FUSE": "FUS-E", "FUSM": "FUS-M"}
SHORT_ES = {"CP": "PA", "SDG": "SGN", "FUSE": "FUS-T", "FUSM": "FUS-M"}


def load():
    S = json.loads((REPO / "MX24_Scenarios.json").read_text()); A = json.loads((REPO / "MX24_Analysis.json").read_text())
    sc = S["scenarios"]; pet = S["petroleum"]
    f0 = lambda x: f"{x:,.0f}"; f1 = lambda x: f"{x:,.1f}"; f2 = lambda x: f"{x:,.2f}"; f3 = lambda x: f"{x:,.3f}"
    low = min(v["cost_bn"] for v in pet.values()); high = max(v["cost_bn"] for v in pet.values())
    pem = pet["nov2026"]["emissions_mt"]
    N = dict(S=S, A=A, low=low)
    N.update(pet_low=f2(low), pet_high=f2(high), pet_nov=f2(pet["nov2026"]["cost_bn"]), pet_em=f1(pem),
             pet_07=f2(pet["0.7x"]["cost_bn"]), pet_13=f2(pet["1.3x"]["cost_bn"]))
    for k in MODELS + ["CPCSP", "LC", "NNN", "NUC50", "HTGE"]:
        r = sc[k]; c = r["integrated_cost_bn"]
        N[f"{k}_cost"] = f2(c); N[f"{k}_save"] = f2(low - c); N[f"{k}_em"] = f1(r["transport_emissions_mt"])
        N[f"{k}_red"] = f0(100 * (1 - r["transport_emissions_mt"] / pem)); N[f"{k}_dCP"] = f2(c - sc["CP"]["integrated_cost_bn"])
        N[f"{k}_pv"] = f0(r["gw"]["solar"]); N[f"{k}_wind"] = f0(r["gw"]["onshore_wind"]); N[f"{k}_fus"] = f1(r["gw"].get("fusion", 0))
        N[f"{k}_gen"] = f0(r["el_generation_twh"]); N[f"{k}_ren"] = f0(100 * r["renewable_share"])
        N[f"{k}_gas"] = f0(r["fossil_gas"]["total_twh"]); N[f"{k}_h2"] = f2(r["h2_total_mt"])
        N[f"{k}_land"] = f2(sum(r["land_mha"].values())); N[f"{k}_fshare"] = f0(100 * r.get("fusion_share", 0))
    sd = sc["SDG"]; hs = sd["heat_sources_twh"]
    N.update(sdg_csp_hi=f1(hs["csp_high"]), sdg_csp_mid=f1(hs["csp_mid"]), sdg_csp=f0(hs["csp_high"] + hs["csp_mid"]),
             sdg_e_hi=f1(hs["electric_high"]), sdg_e_mid=f1(hs["electric_mid"]), sdg_csp_kha=f1(1000 * sd["land_mha"]["csp"]),
             sdg_tcf=f2(sd["gas_pyrolysis_tcf_yr"]), sdg_bcfd=f2(sd["fossil_gas"]["pyrolysis_feed_bcfd"]),
             sdg_feed=f0(sd["fossil_gas"]["pyrolysis_feed_twh"]), sdg_years=f0(sd["shale_years_studied_basins"]),
             sdg_pyro=f2(sd["h2_mt"]["pyrolysis"]), sdg_carbon=f1(sd["carbon_mt"]), sdg_crev=f2(sd["carbon_revenue_bn"]),
             sdg_em_pyro=f1(sd["emissions_mt"]["pyrolysis_h2"]), cp_em_el=f1(sc["CP"]["emissions_mt"]["electricity"]),
             sdg_em_el=f1(sd["emissions_mt"]["electricity"]), em_liq=f1(sd["emissions_mt"]["liquids"]))
    fe = sc["FUSE"]["heat_sources_twh"]; N.update(fuse_heat=f0(fe["fusion_mid"]), fusm_heat=f0(sc["FUSM"]["heat_sources_twh"]["fusion_mid"]))
    N.update(cp_e_heat=f0(sc["CP"]["heat_sources_twh"]["electric_mid"]))
    eu = S["end_use"]; N.update(eu_el=f0(eu["el_twh"]), eu_h2=f2(eu["h2_mt"]), eu_liq=f0(eu["liquids_twh"]), eu_jet=f0(eu["jet_twh"]))
    bm = sc["CP"]["biomass_mt"]; N.update(bam_mt=f1(bm["Bamboo"]), hemp_mt=f1(bm["Hemp stalk"]), bam_mha=f2(sc["CP"]["bamboo_mha"]),
                                          hemp_mha=f2(sc["CP"]["hemp_mha"]), htl=f0(sc["CP"]["liquids_twh"]["htl_land"]),
                                          liq=f0(sc["CP"]["liquids_total_twh"]), res_mt=f0(sum(v for k, v in bm.items() if "residue" in k.lower())))
    # uncertainty
    J = A["joint"]
    for k in MODELS:
        N[f"{k}_beat"] = f0(100 * J[k]["share_beats_lowest_petroleum"]); N[f"{k}_p50"] = f1(J[k]["saving_p50"])
        N[f"{k}_p5"] = f1(J[k]["saving_p5"]); N[f"{k}_p95"] = f1(J[k]["saving_p95"])
    for k in ("REN", "SDG", "HTG", "FUSE", "FUSM"):
        d = J[f"{k}_minus_CP"]; N[f"d{k}_p5"] = f2(d["p5"]); N[f"d{k}_p50"] = f2(d["p50"]); N[f"d{k}_p95"] = f2(d["p95"])
    N["n_draws"] = A["n_draws"]
    N["beat_min"] = f0(min(100 * J[k]["share_beats_lowest_petroleum"] for k in MODELS))
    N["beat_max"] = f0(max(100 * J[k]["share_beats_lowest_petroleum"] for k in MODELS))
    for k in MODELS:
        N[f"{k}_bev"] = f0(A["bev"][k]["breakeven_bev_diff_usd_yr"]); N[f"{k}_bev0"] = f2(A["bev"][k]["cost_at_zero_bev_diff_bn"])
    N["bev_min"] = f0(min(A["bev"][k]["breakeven_bev_diff_usd_yr"] for k in MODELS))
    N["bev_max"] = f0(max(A["bev"][k]["breakeven_bev_diff_usd_yr"] for k in MODELS))
    H = {r["scenario"]: r for r in A["hourly_screen"]}; DP = A["dispatch16"]   # MX V2.3: storage adder from 16-year dispatch
    for k in MODELS:
        N[f"{k}_hadd"] = f2(DP[k]["adder_bn"]); N[f"{k}_hcost"] = f2(DP[k]["cost_with_dispatch_bn"])
        N[f"{k}_h22add"] = f2(H[k]["storage_adder_bn"]); N[f"{k}_hgwh"] = f0(H[k]["storage_need_gwh_day_max"])
    N["fus_be"] = f0(max(A["fusion_breakeven_lcoe"].values()))
    nd = A["ndc_2035"]; N.update(e2023=f0(nd["e2023_mt"]), bau2035=f0(nd["bau_2035_mt"]), t_hi=f0(nd["target_2035_mt"][0]),
                                t_lo=f0(nd["target_2035_mt"][1]), lin_ad=f0(100 * nd["linear_adoption_2035"]))
    for k in MODELS:
        m = nd["models"][k]; N[f"{k}_lin"] = f0(m["linear_2035_mt"]); N[f"{k}_lincut"] = f0(100 * m["linear_cut_vs_2023"])
        N[f"{k}_adlo"] = f0(100 * m["adoption_needed"][0]); N[f"{k}_adhi"] = f0(100 * m["adoption_needed"][1])
        N[f"{k}_dsl"] = f0(m["discounted_saving_linear_bn"]); N[f"{k}_dsn"] = f0(m["discounted_saving_ndc_bn"])
    TS = A["transition_summary"]
    for k in MODELS:
        for res in (0.0, 2.5, 5.0):
            r = next(x for x in TS if x["model"] == k and x["petroleum_case"] == "0.7x" and x["reserve_bn"] == res)
            N[f"{k}_tr{int(res * 10)}"] = str(r["sustained_saving_from"]); N[f"{k}_trd{int(res * 10)}"] = f0(r["discounted_saving_bn"])
    sens = {}
    for r in A["sensitivity"]: sens[(r["case"], r["scenario"])] = r
    N["sens"] = sens
    g = lambda case, k: sens[(case, k)]["cost_bn"]
    N.update(s_cspl=f2(g("solar heat at low end (24 / 20 USD/MWh_th)", "SDG")), s_csph=f2(g("solar heat at high end (140 / 45 USD/MWh_th)", "SDG")),
             s_gas6=f2(g("domestic shale gas USD 6/MMBtu", "SDG")), s_leak4=f1(sens[("shale methane leakage 4%", "SDG")]["emissions_mt"]),
             s_leak1=f1(sens[("shale methane leakage 1%", "SDG")]["emissions_mt"]), s_fe100=f2(g("early fusion at USD 100/MWh", "FUSE")),
             s_fe145=f2(g("early fusion at USD 145/MWh", "FUSE")), s_fm45=f2(g("mature fusion at USD 45/MWh", "FUSM")),
             s_fm80=f2(g("mature fusion at USD 80/MWh", "FUSM")), s_c0=f2(g("solid carbon: zero market value", "SDG")),
             s_cstore=f2(g("solid carbon: all to permanent storage", "SDG")),
             s_sarg=f2(g("beach-cast and offshore Sargassum forced (0.10 + 0.30 Mt dry)", "SDG") - sc["SDG"]["integrated_cost_bn"]),
             s_sarg_cp=f2(g("beach-cast and offshore Sargassum forced (0.10 + 0.30 Mt dry)", "CP") - sc["CP"]["integrated_cost_bn"]),
             s_nost_cp=f2(g("no storage charge on electric process heat", "CP")), s_nost_sdg=f2(g("no storage charge on electric process heat", "SDG")),
             s_tx_cp=f2(g("transmission: T&D x2, +$10/MWh remote wind/solar", "CP")), s_tx_sdg=f2(g("transmission: T&D x2, +$10/MWh remote wind/solar", "SDG")),
             s_bev300_sdg=f2(g("BEV ownership cost +$300/vehicle-yr", "SDG")), s_bev300_cp=f2(g("BEV ownership cost +$300/vehicle-yr", "CP")),
             s_firm_cp=f2(g("firm share >= 30%", "CP")), s_firm_sdg=f2(g("firm share >= 30%", "SDG")))
    sdg_always = all(g(c, "SDG") <= min(g(c, k) for k in MODELS if (c, k) in sens) + 1e-9
                     for c in {c for (c, _k) in sens} if (c, "SDG") in sens)
    N["sdg_always"] = sdg_always
    N["n_sens"] = len({c for (c, _k) in sens})
    N["n_checks"] = (REPO / "MX24_VALIDATION.txt").read_text().strip().splitlines()[-1].split(" checks")[0].split("/")[-1]
    N["sweep"] = list(csv.DictReader(open(REPO / "mx24_fusion_sweep.csv")))
    # --- unit fuel costs and sweet spots (mx2_sweetspot.py)
    W = json.loads((REPO / "MX24_SweetSpot.json").read_text()); N["W"] = W; C = W["comparators_2026"]
    F = {r["model"]: r for r in W["fuel_costs"]}
    for k in MODELS:
        N[f"{k}_jet_l"] = f2(F[k]["renewable_jet_usd_l"]); N[f"{k}_dsl_l"] = f2(F[k]["renewable_diesel_usd_l"])
        N[f"{k}_h2kg"] = f2(F[k]["hydrogen_usd_kg"]); N[f"{k}_el"] = f0(F[k]["electricity_supply_usd_mwh"])
        N[f"{k}_eldel"] = f0(F[k]["electricity_delivered_usd_mwh"])
        N[f"{k}_jet_rel"] = f0(100 * (F[k]["renewable_jet_usd_l"] / C["jet_2026_usd_l"] - 1))
        N[f"{k}_jet_saf"] = f0(100 * (1 - F[k]["renewable_jet_usd_l"] / C["saf_2026_usd_l"]))
    jets = [F[k]["renewable_jet_usd_l"] for k in MODELS]
    N.update(jet_min=f2(min(jets)), jet_max=f2(max(jets)), dsl=f2(F["CP"]["renewable_diesel_usd_l"]),
             dsl_rel=f0(100 * (1 - F["CP"]["renewable_diesel_usd_l"] / C["diesel_2026_pretax_usd_l"])),
             jet_rel_min=f0(100 * (min(jets) / C["jet_2026_usd_l"] - 1)), jet_rel_max=f0(100 * (max(jets) / C["jet_2026_usd_l"] - 1)),
             saf_rel_min=f0(100 * (1 - max(jets) / C["saf_2026_usd_l"])), saf_rel_max=f0(100 * (1 - min(jets) / C["saf_2026_usd_l"])),
             c_dsl=f2(C["diesel_2026_pretax_usd_l"]), c_gas=f2(C["gasoline_2026_pretax_usd_l"]), c_jet26=f2(C["jet_2026_usd_l"]),
             c_jet25=f2(C["jet_2025_usd_l"]), c_saf=f2(C["saf_2026_usd_l"]), c_jetcf=f2(C["jet_model_counterfactual_usd_l"]),
             c_gas_mwh=f0(C["gasoline_2026_pretax_usd_mwh"]), c_dsl_mwh=f0(C["diesel_2026_pretax_usd_mwh"]),
             liq_mwh=f0(F["CP"]["renewable_diesel_usd_mwh"]))
    FR = W["pyrolysis_frontier"]; plateau = FR[-1]["marginal_saving_usd_kg"]; kn = FR[0]
    for r in FR[1:]:
        if r["marginal_saving_usd_kg"] > 1.05 * plateau: kn = r
    full = FR[-1]; base0 = FR[0]
    N.update(kn_bcfd=f2(kn["gas_bcfd"]), kn_h2=f2(kn["pyro_h2_mt"]), kn_save=f2(kn["saving_vs_cp_bn"]), kn_em=f1(kn["emissions_mt"]),
             kn_gas_pct=f0(100 * kn["gas_bcfd"] / full["gas_bcfd"]), kn_save_pct=f0(100 * kn["saving_vs_cp_bn"] / full["saving_vs_cp_bn"]),
             kn_em_pct=f0(100 * (kn["emissions_mt"] - base0["emissions_mt"]) / (full["emissions_mt"] - base0["emissions_mt"])),
             kn_crev=f2(kn["carbon_revenue_bn"]), full_crev=f2(full["carbon_revenue_bn"]), plateau_t=f0(FR[-1]["marginal_usd_per_t_co2e"]),
             plateau_kg=f2(plateau), cpcsp_em=f1(base0["emissions_mt"]))
    LK = {round(r["leak"], 3): r for r in W["sdg"]["leak"]}
    N.update(cbe_23=f0(LK[0.023]["breakeven_carbon_usd_t"]), cbe_40=f0(LK[0.04]["breakeven_carbon_usd_t"]),
             cbe_50=f0(LK[0.05]["breakeven_carbon_usd_t"]), cbe_10=f0(LK[0.01]["breakeven_carbon_usd_t"]))
    G = list(csv.DictReader(open(REPO / "mx24_sweet_gas.csv")))
    g16 = next(r for r in G if abs(float(r["gas_usd_mmbtu"]) - 16) < 1e-9)
    N.update(g16_save=f2(-float(g16["sdg_minus_cp_bn"])), g16_bcfd=f2(float(g16["gas_bcfd"])),
             g_step=f1(min(float(r["gas_usd_mmbtu"]) for r in G if float(r["pyrolysis_h2_mt"]) < 0.9 * float(G[0]["pyrolysis_h2_mt"]))))
    FB = W["fusion_grid_best"]
    N.update(fg45=f2(-FB["45.0"]["change_vs_cp_bn"]), fg65_10=f2(FB["65.0"]["change_at_10pct"]), fg65_30=f2(FB["65.0"]["change_at_30pct"]),
             fg80_10=f2(FB["80.0"]["change_at_10pct"]), fg122_30=f2(FB["122.5"]["change_at_30pct"]))
    SG = W["sargassum"]; sw = list(csv.DictReader(open(REPO / "mx24_sweet_sargassum.csv")))
    at = lambda sup, v: -float(next(r for r in sw if r["supply"] == sup and r["model"] == "CP" and float(r["gate_fee_usd_t_wet"]) == v)["change_vs_central_bn"])
    N.update(sg_be=f0(SG["breakeven"]["Mexico_CP"]["first_used_usd_t_wet"]), sg_be_dry=f0(SG["breakeven"]["Mexico_CP"]["first_used_usd_t_wet"] / 0.18),
             sg_central=f1(SG["central_credit_usd_t_wet"]), sg_truck=f0(SG["transport_only_usd_t_wet"]), sg_public=f0(SG["qroo_public_usd_t_wet"]),
             sg_mx100=f2(at("Mexico", 100)), sg_mx850=f2(at("Mexico", 850)), sg_cb100=f2(at("Caribbean", 100)), sg_cb850=f2(at("Caribbean", 850)))
    # ---------------- MX V2.2 additions
    D = J["SDG_minus_HTG"]; N.update(dSH_p5=f2(D["p5"]), dSH_p50=f2(D["p50"]), dSH_p95=f2(D["p95"]), dSH_share=f0(100 * D["share_sdg_cheaper"]))
    h = sc["HTG"]; N.update(htg_gwt=f1(h["htgr_gwt"]), htg_hubs=f1(h["hubs"]), htg_sdg=f2(h["integrated_cost_bn"] - sc["SDG"]["integrated_cost_bn"]),
                            htg_sdg_pct=f2(100 * (h["integrated_cost_bn"] / sc["SDG"]["integrated_cost_bn"] - 1)),
                            htg_hub_heat=f1(h["heat_sources_twh"]["hub_high"] + h["heat_sources_twh"]["hub_mid"]),
                            htg_hub_el=f1(h["el_supply_twh"]["htgr_hubs"]))
    N.update(s_rlow=f2(g("HTGR capital cost low", "HTG")), s_rhigh=f2(g("HTGR capital cost high", "HTG")),
             s_new_cp=f2(g("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", "CP")),
             s_new_sdg=f2(g("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", "SDG")),
             s_new_htg=f2(g("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", "HTG")),
             s_firm_htg=f2(g("firm share >= 30%", "HTG")))
    cases = {}
    for k in sens and {c for (c, _k) in sens}:
        pass
    win = {}
    for c in {c for (c, _k) in sens}:
        v = {k: sens[(c, k)]["cost_bn"] for k in MODELS if (c, k) in sens}
        if len(v) == len(MODELS): win[c] = min(v, key=v.get)
    N["n_sens_full"] = len(win); N["sdg_wins"] = sum(1 for v in win.values() if v == "SDG"); N["htg_wins"] = sum(1 for v in win.values() if v == "HTG")
    N["htg_win_cases"] = sorted(c for c, v in win.items() if v == "HTG")
    P = {(r["model"], r["case"]): r for r in W["prospective_emissions"]}; pe = W["petroleum_emissions_mt"]
    for k in MODELS + ["CPCSP", "HTGE"]:
        for c in ("present", "partial", "deep"):
            N[f"{k}_lca_{c}"] = f1(P[(k, c)]["total"]); N[f"{k}_lcared_{c}"] = f1(100 * (1 - P[(k, c)]["total"] / pe))
            N[f"{k}_eol_{c}"] = f1(P[(k, c)]["total_with_eol_carbon"]); N[f"{k}_ox_{c}"] = f1(P[(k, c)]["total_all_carbon_oxidized"])
        N[f"{k}_el_deep"] = f1(P[(k, "deep")]["electricity"]); N[f"{k}_el_present"] = f1(P[(k, "present")]["electricity"])
    N.update(liq_present=f1(P[("CP", "present")]["liquids"]), liq_deep=f1(P[("CP", "deep")]["liquids"]),
             deep_min=f1(min(P[(k, "deep")]["total"] for k in MODELS)), deep_max=f1(max(P[(k, "deep")]["total"] for k in MODELS)),
             deep_red_max=f1(max(100 * (1 - P[(k, "deep")]["total"] / pe) for k in MODELS)))
    det = sc["SDG"]["emissions_detail_mt"]; N.update(csp_lca=f2(det["solar_heat"]), htgr_lca=f2(sc["HTG"]["emissions_detail_mt"]["htgr_hubs"]))
    DS = W["diesel"]; rr = DS["rows"]
    N.update(d_retail=f2(rr[0]["mxn_l"]), d_pretax=f2(rr[1]["mxn_l"]), d_sub=f2(rr[2]["mxn_l"]), d_subtax=f2(rr[3]["mxn_l"]),
             d_retail_usd=f2(rr[0]["usd_l"]), d_pretax_usd=f2(rr[1]["usd_l"]), d_sub_usd=f2(rr[2]["usd_l"]), d_subtax_usd=f2(rr[3]["usd_l"]),
             d_rel_pre=f0(100 * (1 - rr[2]["rel_pretax"])), d_rel_ret=f0(100 * (1 - rr[3]["rel_retail"])),
             d_share=f1(100 * DS["diesel_share_of_spend"]), d_spend=f2(DS["petroleum_spend_bn"]["diesel"]),
             g_spend=f2(DS["petroleum_spend_bn"]["gasoline"]), j_spend=f2(DS["petroleum_spend_bn"]["jet"]),
             pet_total=f2(sum(DS["petroleum_spend_bn"].values())), ieps=f4(DS["ieps_mxn_l"]) if False else f"{DS['ieps_mxn_l']:.4f}")
    DJ = json.loads((REPO / "MX24_Desert.json").read_text()); N["DJ"] = DJ; w = {r["model"]: r for r in DJ["water"]}["CP"]
    cr = {r["crop"]: r for r in DJ["crops"]}
    N.update(ro_m3=f2(w["ro_usd_m3"]), med_htgr=f2(w["med_htgr_reject_usd_m3"]), med_sol_lo=f2(w["med_solar_heat_low_usd_m3"]),
             med_sol=f2(w["med_solar_heat_usd_m3"]), ro_kwh=f1(w["ro_kwh_e_m3"]),
             aff_berry=f2(cr["Berries (macrotunnel, drip)"]["affordable_water_usd_m3"]), aff_tom=f2(cr["Fresh tomato (shade house, drip)"]["affordable_water_usd_m3"]),
             aff_asp=f2(cr["Asparagus (drip)"]["affordable_water_usd_m3"]), aff_maize=f2(cr["Maize grain (irrigated)"]["affordable_water_usd_m3"]),
             aff_bam=f2(cr["Bamboo or energy grass for HTL"]["affordable_water_usd_m3"]),
             htgr_rej=f0(DJ["htgr_reject_twh"]), htgr_med=f0(DJ["htgr_med_m3_yr"] / 1e6), htgr_berry=f0(DJ["htgr_med_berry_kha"]),
             char_mt=f1(DJ["soil"]["SDG"]["htl_char_mt"]), char_kha=f0(DJ["soil"]["SDG"]["char_area_kha"]),
             carb_kha=f0(DJ["soil"]["SDG"]["carbon_area_kha"]), blk_km3=f2(DJ["block"]["berries_water_km3"]),
             blk_twh=f1(DJ["block"]["berries_ro_twh"]), blk_bn=f2(DJ["block"]["berries_water_bn"]))
    at2 = lambda sup, v: -float(next(r for r in sw if r["supply"] == sup and r["model"] == "CP" and float(r["gate_fee_usd_t_wet"]) == v)["change_vs_central_bn"])
    N.update(sg26_dry=f3(SG["collected_2026_mt_dry"]) if False else f"{SG['collected_2026_mt_dry']:.3f}",
             sg_all=f0(SG["qroo_2026_all_usd_t_wet"]), sg_hot_lo=f0(SG["hotel_usd_t_wet"][0]), sg_hot_hi=f0(SG["hotel_usd_t_wet"][1]),
             sg26_100=f3(at2("Mexico2026", 100)) if False else f"{at2('Mexico2026', 100):.3f}",
             sg26_1400=f2(at2("Mexico2026", 1400)), sg_mx1400=f2(at2("Mexico", 1400)), sg_cb1400=f2(at2("Caribbean", 1400)))
    # ---------------- MX V2.2 additions (second referee report)
    import importlib.util as iu   # load by path: another mx1_inputs (V1.3) may already be imported
    spec = iu.spec_from_file_location("mx24_inputs_n", REPO / "mx1_inputs.py"); I = iu.module_from_spec(spec); spec.loader.exec_module(I)
    N.update(bne_rail=f"{I.BASE['rail_pj']:.2f}", bne_mar=f"{I.BASE['marine_pj']:.2f}", bne_el=f"{I.BASE['electric_transport_pj']:.2f}",
             fo_share=f"{100 * I.BASE['marine_fueloil_share']:.1f}")
    lm = {c: I.LCA_CASES[c]["liq_mult"] for c in ("partial", "deep")}
    N.update(liqm_partial=f2(lm["partial"]), liqm_deep=f2(lm["deep"]), liq_partial=f1(P[("CP", "partial")]["liquids"]))
    LC = I.LIQ_COMPONENTS; N["liq_comp"] = LC
    for c in MODELS:
        N[f"{c}_lca_deep_liqfix"] = f1(P[(c, "deep")]["total_liquids_unchanged"])
    r = sc["REN"]; N.update(ren_ren=f0(100 * r["renewable_share"]), ren_csp=f0(r["heat_sources_twh"]["csp_high"] + r["heat_sources_twh"]["csp_mid"]),
                            ren_h2=f2(r["h2_total_mt"]), ren_pipe=f1(r["el_supply_twh"].get("pipeline", 0.0)) if False else "")
    N["ren_share_cheaper"] = f0(100 * J["REN_minus_CP"]["share_ren_cheaper"])
    N.update(s_pipe_cp=f2(g("pipeline compressors electrified", "CP")), s_pipe_sdg=f2(g("pipeline compressors electrified", "SDG")),
             s_pipe_htg=f2(g("pipeline compressors electrified", "HTG")),
             s_pipe_cp_deep=f1(sens[("pipeline compressors electrified", "CP")]["emissions_deep_mt"]),
             s_pipe_sdg_deep=f1(sens[("pipeline compressors electrified", "SDG")]["emissions_deep_mt"]),
             s_new_ren=f2(g("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", "REN")),
             s_new_ren_deep=f1(sens[("new generation only (existing hydro, geothermal and Laguna Verde serve other users)", "REN")]["emissions_deep_mt"]),
             s_np_cp=f2(g("new generation only + pipeline compressors electrified", "CP")),
             s_np_sdg=f2(g("new generation only + pipeline compressors electrified", "SDG")),
             s_np_htg=f2(g("new generation only + pipeline compressors electrified", "HTG")),
             s_np_ren=f2(g("new generation only + pipeline compressors electrified", "REN")))
    N["ren_wins"] = sum(1 for v in win.values() if v == "REN"); N["fus_wins"] = sum(1 for v in win.values() if v in ("FUSE", "FUSM"))
    for k in ("SDG", "HTG"):
        N[f"{k}_c0"] = f2(g("solid carbon: zero market value", k)); N[f"{k}_cst"] = f2(g("solid carbon: all to permanent storage", k))
    hc = {k: DP[k]["cost_with_dispatch_bn"] for k in MODELS}
    N.update(hcost_min=f2(min(hc.values())), hcost_max=f2(max(hc.values())), hadd_min=f2(min(DP[k]["adder_bn"] for k in MODELS)),
             hadd_max=f2(max(DP[k]["adder_bn"] for k in MODELS)),
             h22add_min=f2(min(H[k]["storage_adder_bn"] for k in MODELS)), h22add_max=f2(max(H[k]["storage_adder_bn"] for k in MODELS)))
    # ---------------- MX V2.3: 2010-2025 weather
    N["REPO"] = REPO
    RJ = json.loads((REPO / "mx24_renewables.json").read_text()); CAL = json.loads((REPO / "mx24_wind_calibration.json").read_text())
    N.update(cf_pv=f3(I.ELEC["cf_pv"]), cf_onw=f3(I.ELEC["cf_onw"]), cf_fix=f3(I.ELEC["cf_fixed"]), cf_flt=f3(I.ELEC["cf_float"]),
             cf_pv22=f2(I.CF_V22["cf_pv"]), cf_onw22=f2(I.CF_V22["cf_onw"]), cf_fix22=f2(I.CF_V22["cf_fixed"]), cf_flt22=f2(I.CF_V22["cf_float"]),
             cf_pv_lo=f3(RJ["cf_min_year"]["pv"]), cf_pv_hi=f3(RJ["cf_max_year"]["pv"]), cf_onw_lo=f3(RJ["cf_min_year"]["onw"]),
             cf_onw_hi=f3(RJ["cf_max_year"]["onw"]), cf_onw_unc=f3(RJ["onw_uncalibrated"]), dni=f0(RJ["csp_dni_kwh_m2_yr"]),
             cal=f2(CAL["factor"]["_onshore"]), cal_pct=f0(100 * (CAL["factor"]["_onshore"] - 1)), fleet_cf=f2(CAL["observed_fleet_cf"]),
             fleet_1819=f3(CAL["fleet_cf_by_period"]["2018-2019"]), fleet_2122=f3(CAL["fleet_cf_by_period"]["2021-2022"]),
             isth=f0(100 * (CAL["isthmus_station_ratio"] - 1)), sol_nasa=f1(100 * (CAL["solar_era5_to_nasa_median"] - 1)),
             sol_r=f2(CAL["solar_hourly_corr_median"]), ws_corr=f2(RJ["wind_solar_hourly_corr"]),
             onw_minmonth=f2(min(RJ["cf_month"]["onw"])), onw_maxmonth=f2(max(RJ["cf_month"]["onw"])),
             pv_minmonth=f2(min(RJ["cf_month"]["pv"])), pv_maxmonth=f2(max(RJ["cf_month"]["pv"])),
             onw_worst_yr=min(RJ["cf_by_year"]["onw"], key=RJ["cf_by_year"]["onw"].get))
    for k in MODELS:
        d = DP[k]
        N.update({f"{k}_bgw": f1(d["backup_gw"]), f"{k}_btwh": f1(d["backup_twh_yr"]), f"{k}_bat": f0(d["batt_gwh"]),
                  f"{k}_ob": f0(100 * (d["overbuild"] - 1)), f"{k}_cur": f0(100 * d["curtail_share"]), f"{k}_firm": f2(d["firming_cost_bn"]),
                  f"{k}_allow": f2(d["lp_firming_allowance_bn"]), f"{k}_b1": f1(d["backup_gw_single_year_median"]),
                  f"{k}_worst": d["worst_year"], f"{k}_btwh_w": f1(d["backup_twh_worst_year"]),
                  f"{k}_bgw_yr": max(d["backup_gw_by_year"], key=d["backup_gw_by_year"].get)})
    nf = [k for k in MODELS if k not in ("FUSE", "FUSM")]
    N.update(ob_min=f0(100 * (min(DP[k]["overbuild"] for k in MODELS) - 1)), ob_max=f0(100 * (max(DP[k]["overbuild"] for k in MODELS) - 1)))
    N.update(nf_add_min=f2(min(DP[k]["adder_bn"] for k in nf)), nf_add_max=f2(max(DP[k]["adder_bn"] for k in nf)),
             bgw_min=f1(min(DP[k]["backup_gw"] for k in MODELS)), bgw_max=f1(max(DP[k]["backup_gw"] for k in MODELS)),
             btwh_min=f1(min(DP[k]["backup_twh_yr"] for k in MODELS)), btwh_max=f1(max(DP[k]["backup_twh_yr"] for k in MODELS)))
    DS2 = {(r["case"], r["scenario"]): r for r in A["dispatch_sensitivity"]}
    for lab, key in (("no flexible demand", "nf"), ("electrolysers less flexible (cf 0.90)", "lf"), ("battery cost x1.5", "bh"),
                     ("battery cost x0.6", "bl"), ("hydrogen turbine cost x1.5", "th")):
        for k in MODELS:
            N[f"{k}_d{key}"] = f2(DS2[(lab, k)]["adder_bn"]); N[f"{k}_d{key}c"] = f2(DS2[(lab, k)]["cost_with_dispatch_bn"])
    for lab, key in (("V2.2 assumed capacity factors (solar 0.28, wind 0.40)", "cf22"), ("onshore wind from uncalibrated reanalysis", "unc"),
                     ("worst weather year capacity factors (2010-2025)", "wy"), ("solar-heat cost scaled to measured sunlight", "dni")):
        for k in MODELS:
            N[f"{k}_s{key}"] = f2(g(lab, k))
    V22 = json.loads((REPO.parent / "mx22_repo" / "MX22_Scenarios.json").read_text())["scenarios"]
    for k in MODELS:
        N[f"{k}_cost22"] = f2(V22[k]["integrated_cost_bn"]); N[f"{k}_dcf"] = f2(sc[k]["integrated_cost_bn"] - V22[k]["integrated_cost_bn"])
    N["dcf_min"] = f2(min(V22[k]["integrated_cost_bn"] - sc[k]["integrated_cost_bn"] for k in MODELS))
    N["dcf_max"] = f2(max(V22[k]["integrated_cost_bn"] - sc[k]["integrated_cost_bn"] for k in MODELS))
    R = {x["item"]: x for x in DS["rows"]}
    for m in ("low", "central", "high"):
        N[f"dd_{m}"] = f2(R[f"Renewable substitute delivered, {m} margins, pre-tax"]["mxn_l"])
        N[f"ddt_{m}"] = f2(R[f"Renewable substitute delivered, {m} margins, with VAT and IEPS"]["mxn_l"])
    N["d_head"] = f2(DS["headroom_mxn_l"])
    DD = I.DIESEL_DELIVERY; N.update(dd_log=f"{DD['logistics'][0]:.2f}-{DD['logistics'][2]:.2f}", dd_mar=f"{DD['station_margin'][0]:.2f}-{DD['station_margin'][2]:.2f}",
                                     dd_mar_c=f"{DD['station_margin'][1]:.2f}")
    BE = SG["breakeven"]
    N.update(sg_be_min=f0(min(BE[f"Mexico_{k}"]["first_used_usd_t_wet"] for k in MODELS)), sg_be_max=f0(max(BE[f"Mexico_{k}"]["first_used_usd_t_wet"] for k in MODELS)),
             sg_cbe_min=f0(min(BE[f"Caribbean_{k}"]["first_used_usd_t_wet"] for k in MODELS)), sg_cbe_max=f0(max(BE[f"Caribbean_{k}"]["first_used_usd_t_wet"] for k in MODELS)),
             sg_ship=f0(I.SARG_COSTS["caribbean_shipping_usd_t_wet"]), sg_landfill=f1(SG["central_credit_usd_t_wet"]),
             sg_gap=f0(BE["Mexico_CP"]["first_used_usd_t_wet"] - SG["central_credit_usd_t_wet"]),
             sg_be_pct=f1(100 * BE["Mexico_CP"]["first_used_usd_t_wet"] / SG["qroo_2026_all_usd_t_wet"]))
    # ---------------- MX V2.4: hydrogen closure, waste-heat cascade, cattle methane
    HC = A["h2_closure"]; CA = A["cascade"]; nf = [k for k in MODELS if k not in ("FUSE", "FUSM")]
    for k in MODELS:
        h = HC[k]; c = CA[k]["total"]; e = h["emissions_by_lca_mt"]
        N.update({f"{k}_ccost": f2(h["cost_closed_bn"]), f"{k}_cadd": f2(h["adder_closed_bn"]), f"{k}_ch2": f2(h["turbine_h2_mt"]),
                  f"{k}_store_kt": f0(h["storage_tonnes"] / 1e3), f"{k}_store_days": f0(h["storage_days_of_average_draw"]),
                  f"{k}_store_bn": f2(h["storage_cost_bn"]), f"{k}_store_twh": f1(h["storage_twh_h2"]), f"{k}_cwater": f1(h["water_mm3"]),
                  f"{k}_clca_present": f1(e["present"]), f"{k}_clca_deep": f1(e["deep"]), f"{k}_clp": f2(h["lp_cost_bn"]),
                  f"{k}_cbgw": f1(h["backup_gw"]), f"{k}_cbtwh": f1(h["backup_twh_yr"]),
                  f"{k}_hsup": f1(c["supply_twh"]), f"{k}_hused": f2(c["heat_used_twh"]), f"{k}_hco2": f2(c["co2_avoided_mt"]),
                  f"{k}_hnet": f2(c["net_value_bn"]), f"{k}_hfuel": f2(c["fuel_avoided_twh"])})
    cc = {k: HC[k]["cost_closed_bn"] for k in MODELS}
    N.update(ccost_min=f2(min(cc.values())), ccost_max=f2(max(cc.values())),
             cadd_min=f2(min(HC[k]["adder_closed_bn"] for k in nf)), cadd_max=f2(max(HC[k]["adder_closed_bn"] for k in nf)),
             store_kt_min=f0(min(HC[k]["storage_tonnes"] for k in MODELS) / 1e3), store_kt_max=f0(max(HC[k]["storage_tonnes"] for k in MODELS) / 1e3),
             store_d_min=f0(min(HC[k]["storage_days_of_average_draw"] for k in MODELS)),
             store_d_max=f0(max(HC[k]["storage_days_of_average_draw"] for k in MODELS)),
             store_bn_min=f2(min(HC[k]["storage_cost_bn"] for k in MODELS)), store_bn_max=f2(max(HC[k]["storage_cost_bn"] for k in MODELS)),
             ch2_min=f2(min(HC[k]["turbine_h2_mt"] for k in MODELS)), ch2_max=f2(max(HC[k]["turbine_h2_mt"] for k in MODELS)),
             cdeep_min=f1(min(HC[k]["emissions_by_lca_mt"]["deep"] for k in MODELS)),
             cdeep_max=f1(max(HC[k]["emissions_by_lca_mt"]["deep"] for k in MODELS)),
             cpres_min=f1(min(HC[k]["emissions_by_lca_mt"]["present"] for k in MODELS)),
             cpres_max=f1(max(HC[k]["emissions_by_lca_mt"]["present"] for k in MODELS)),
             hsup_min=f1(min(CA[k]["total"]["supply_twh"] for k in MODELS)), hsup_max=f1(max(CA[k]["total"]["supply_twh"] for k in MODELS)),
             hused_min=f2(min(CA[k]["total"]["heat_used_twh"] for k in MODELS)), hused_max=f2(max(CA[k]["total"]["heat_used_twh"] for k in MODELS)),
             hco2_min=f2(min(CA[k]["total"]["co2_avoided_mt"] for k in MODELS)), hco2_max=f2(max(CA[k]["total"]["co2_avoided_mt"] for k in MODELS)),
             hnet_min=f2(min(CA[k]["total"]["net_value_bn"] for k in MODELS)), hnet_max=f2(max(CA[k]["total"]["net_value_bn"] for k in MODELS)))
    T = CA["CP"]["total"]; P = CA["CP"]["products"]; ct = CA["CP"]["cattle"]
    N.update(d_aspdry=f2(T["demand_twh"]["asp_drying"]), d_crops=f2(T["demand_twh"]["crops"]), d_shrimp=f2(T["demand_twh"]["shrimp"]),
             d_fish=f3(T["demand_twh"]["fish"]), d_asptank=f2(T["demand_twh"]["asp_tanks"]),
             shrimp_t=f0(P["shrimp_t"]), shrimp_mwh_t=f1(P["shrimp_mwh_t"]), fish_t=f0(P["fish_t"]), fish_mwh_t=f2(P["fish_mwh_t"]),
             shrimp_rev=f2(P["shrimp_revenue_bn"]), shrimp_margin=f3(P["shrimp_margin_bn"]), fish_rev=f2(P["fish_revenue_bn"]),
             fish_rev_low=f2(P["fish_revenue_low_bn"]), asp_t=f0(ct["central"]["asparagopsis_t_dry"]),
             asp_t_fd=f0(ct["freeze_dry_t_dry"]), ent_c=f1(ct["central"]["enteric_abatement_mt"]), ent_l=f1(ct["low"]["enteric_abatement_mt"]),
             ent_c_pct=f0(100 * ct["central"]["share_of_enteric"]), ent_l_pct=f0(100 * ct["low"]["share_of_enteric"]),
             asp_tank_mwh_t=f1(A["asp_tank_mwh_t"]), asp_tank_v23=f0(I.ASP["tank_heat_v23_mwh_t"]),
             ent_total=f1(I.AG["enteric_mt_co2e"]))
    for h_ in ("feedlot", "dairy", "grazing"):
        N[f"ent_c_{h_}"] = f2(ct["central"]["by_herd_mt"][h_]); N[f"ent_l_{h_}"] = f2(ct["low"]["by_herd_mt"][h_])
    DV = {d["product"]: d for d in A["dryers_vs_gas"]}
    ad = DV["Asparagopsis (warm-air drying below 40 C)"]; fd = DV["Asparagopsis (electric freeze drying)"]
    ch = [d for d in A["dryers_vs_gas"] if d["product"].startswith("Dried chiles")][0]
    N.update(asp_dry_gas_usd=f0(ad["gas_cost_usd"]), asp_dry_casc_usd=f0(ad["cascade_cost_usd"]), asp_dry_co2=f2(ad["gas_co2_t"]),
             asp_fd_usd=f0(fd["cascade_cost_usd"]), asp_fd_mwh=f1(fd["electricity_mwh"]),
             chile_gas_usd=f0(ch["gas_cost_usd"]), chile_casc_usd=f0(ch["cascade_cost_usd"]), chile_co2=f2(ch["gas_co2_t"]))
    SHx = {r["site"]: r for r in A["site_heating"]}
    hot = [float(r["asp_hot_days_share"]) for r in SHx.values() if r["coastal"] == "True"]
    sh = [float(r["shrimp_kwh_m2_yr"]) for r in SHx.values()]; shn = [float(r["shrimp_kwh_m2_yr_no_sun"]) for r in SHx.values()]
    N.update(hot_min=f0(100 * min(hot)), hot_max=f0(100 * max(hot)), sh_min=f0(min(sh)), sh_max=f0(max(sh)),
             shn_min=f0(min(shn)), shn_max=f0(max(shn)))
    V23 = json.loads((REPO.parent / "mx23_repo" / "MX23_Analysis.json").read_text())["dispatch16"]
    for k in MODELS:
        N[f"{k}_hcost23"] = f2(V23[k]["cost_with_dispatch_bn"]); N[f"{k}_hadd23"] = f2(V23[k]["adder_bn"])
    N.update(hadd23_min=f2(min(V23[k]["adder_bn"] for k in nf)), hadd23_max=f2(max(V23[k]["adder_bn"] for k in nf)),
             hcost23_min=f2(min(V23[k]["cost_with_dispatch_bn"] for k in MODELS)), hcost23_max=f2(max(V23[k]["cost_with_dispatch_bn"] for k in MODELS)))
    dem = [HC[k]["emissions_by_lca_mt"][c] - S["scenarios"][k]["emissions_by_lca_mt"][c]["total"] for k in MODELS for c in ("present", "deep")]
    N.update(h2em_min=f1(min(dem)), h2em_max=f1(max(dem)))
    N["SDG_HTG_gap_pct"] = f1(100 * abs(cc["SDG"] - cc["HTG"]) / min(cc["SDG"], cc["HTG"]))
    N["gas_vs_ren"] = f1(min(cc["CP"], cc["REN"]) - max(cc["SDG"], cc["HTG"]))
    return N


if __name__ == "__main__":
    N = load()
    for k, v in N.items():
        if k not in ("S", "A", "sens", "sweep"): print(k, v)
