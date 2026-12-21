"""Reads MX V1.3 model outputs and returns every number quoted in the manuscripts (no hand-typed results)."""
import json, csv, sys
from pathlib import Path
REPO = Path(__file__).resolve().parent.parent / "mx13_repo"
PREV = Path(__file__).resolve().parent.parent / "mx_repo"   # MX V1.1, for the change log
sys.path.insert(0, str(REPO))
import mx1_inputs as I


def load():
    S = json.loads((REPO / "MX13_Scenarios.json").read_text()); A = json.loads((REPO / "MX13_Analysis.json").read_text())
    sc = S["scenarios"]; pet = S["petroleum"]; lc = sc["LC"]
    f1 = lambda x: f"{x:,.1f}"; f2 = lambda x: f"{x:,.2f}"; f0 = lambda x: f"{x:,.0f}"
    low = min(v["cost_bn"] for v in pet.values()); high = max(v["cost_bn"] for v in pet.values())
    N = dict(S=S, A=A)
    N.update(pet_low=f2(low), pet_high=f2(high), pet_nov=f2(pet["nov2026"]["cost_bn"]), pet_fx=f2(pet["nov2026_midyear_fx"]["cost_bn"]),
             pet_07=f2(pet["0.7x"]["cost_bn"]), pet_13=f2(pet["1.3x"]["cost_bn"]), pet_em=f1(pet["nov2026"]["emissions_mt"]),
             gas_l=f2(pet["nov2026"]["prices_usd_mwh"]["gasoline_usd_l"]), dsl_l=f2(pet["nov2026"]["prices_usd_mwh"]["diesel_usd_l"]),
             gas_mwh=f1(pet["nov2026"]["prices_usd_mwh"]["gasoline"]), dsl_mwh=f1(pet["nov2026"]["prices_usd_mwh"]["diesel"]))
    for k in ("LC", "NNN", "RE100", "NUC50", "SOV", "SF", "DES", "NEWGEN", "NNN_NEWGEN", "MODAL", "JETQ"):
        r = sc[k]
        N[f"{k}_cost"] = f2(r["integrated_cost_bn"]); N[f"{k}_save"] = f2(low - r["integrated_cost_bn"])
        N[f"{k}_em"] = f1(r["transport_emissions_mt"]); N[f"{k}_red"] = f1(100 * (1 - r["transport_emissions_mt"] / pet["nov2026"]["emissions_mt"]))
        N[f"{k}_dLC"] = f2(r["integrated_cost_bn"] - lc["integrated_cost_bn"]); N[f"{k}_nuc"] = f0(100 * r["nuclear_share"])
        N[f"{k}_pv"] = f1(r["gw"]["solar"]); N[f"{k}_wind"] = f1(r["gw"]["onshore_wind"]); N[f"{k}_osw"] = f1(r["gw"]["offshore_wind"])
        N[f"{k}_mod"] = f1(r["htgr_modules"]); N[f"{k}_lwr"] = f1(r["gw"]["new_lwr_smr"]); N[f"{k}_gas"] = f2(max(0, r["gas_pyrolysis_bcfd"]))
        N[f"{k}_land"] = f2(sum(r["land_mha"].values())); N[f"{k}_gen"] = f0(r["el_generation_twh"]); N[f"{k}_h2"] = f2(r["h2_total_mt"])
        N[f"{k}_liq"] = f0(r["liquids_total_twh"]); N[f"{k}_gwt"] = f1(r["htgr_gwt"])
    ems = [sc[k]["transport_emissions_mt"] for k in ("LC", "NNN", "RE100", "NUC50", "SOV", "SF", "DES", "NEWGEN", "NNN_NEWGEN", "MODAL", "JETQ")]
    N.update(red_min=f0(100 * (1 - max(ems) / pet["nov2026"]["emissions_mt"])), red_max=f0(100 * (1 - min(ems) / pet["nov2026"]["emissions_mt"])))
    eu = S["end_use"]
    N.update(eu_el=f0(eu["el_twh"]), eu_h2=f2(eu["h2_mt"]), eu_liq=f0(eu["liquids_twh"]), eu_jet=f0(eu["jet_twh"]),
             d2050=f0(sum(eu["demand_2050"].values())), d2023=f0(sum(eu["demand_2023"].values())))
    bm = lc["biomass_mt"]
    N.update(bam_mt=f1(bm["Bamboo"]), bam_mha=f2(lc["bamboo_mha"]), hemp_mt=f1(bm["Hemp stalk"]), hemp_mha=f2(lc["hemp_mha"]),
             res_mt=f1(sum(bm[t[0]] for t in I.BIOMASS["tiers"][:2])), agro_mt=f1(sum(bm[t[0]] for t in I.BIOMASS["tiers"][2:14])),
             named_mt=f1(sum(bm[t[0]] for t in I.BIOMASS["tiers"][3:14])), straw_mt=f1(bm[I.BIOMASS["tiers"][6][0]]),
             agave_mt=f2(bm[I.BIOMASS["tiers"][3][0]] + bm[I.BIOMASS["tiers"][4][0]]), hemp_cap=f1(I.HEMP["max_mha"]), htl_twh=f0(lc["liquids_twh"]["htl_land"]),
             eth_twh=f1(lc["liquids_twh"]["ethanol_direct"]), hempoil_twh=f1(lc["liquids_twh"]["hemp_oil_hefa"]),
             lc_carbon=f2(lc["carbon_mt"]), lc_pyro=f2(lc["h2_mt"]["pyrolysis"]), wire=f1(lc["ers_wire_twh"]),
             ers_km=f"{sum(c[1] for c in I.ERS_CORRIDORS):,}", lc_hubs=f2(lc["hubs"]))
    m = lc["methane_program"]
    N.update(meth_ent=f1(m["enteric_abatement_mt"]), meth_dig=f1(m["digestion_abatement_mt"]), meth_tot=f1(m["total_abatement_mt"]),
             meth_cost=f2(m["net_cost_bn"]), asp_kt=f0(m["asparagopsis_t_dry"] / 1e3), bm_twh=f1(m["biomethane_twh"]))
    cb = lc["cost_bn"]
    N.update(c_supply=f2(cb["supply_lp"]), c_veh=f2(cb["vehicles"]), c_td=f2(cb["td"]), c_charge=f2(cb["charging"]), c_ers=f2(cb["ers"]))
    for k in ("LC_reference", "LC_strong", "NNN_reference", "RE100_reference", "NNN_strong", "RE100_strong"):
        N[k] = f2(sc[k]["integrated_cost_bn"])
    N["LC_ref_save"] = f2(low - sc["LC_reference"]["integrated_cost_bn"])
    j = A["joint"]
    for k in ("LC", "NNN", "RE100", "NUC50", "NEWGEN"):
        for q in ("cost_p5", "cost_p50", "cost_p95", "saving_p5", "saving_p50", "saving_p95"): N[f"j_{k}_{q}"] = f1(j[k][q])
        N[f"j_{k}_share"] = f0(100 * j[k]["share_beats_lowest_petroleum"])
    for k in ("NNN", "RE100", "NUC50", "NEWGEN"):
        for q in ("p5", "p50", "p95"): N[f"j_{k}_d_{q}"] = f1(j[f"{k}_minus_LC"][q])
    N.update(bev_be=f0(A["bev"]["breakeven_bev_diff_usd_yr"]), bev0=f2(A["bev"]["cost_at_zero_bev_diff_bn"]))
    be = A["fusion_breakeven_lcoe"]; N.update(fus_lc=str(be["LC"]), fus_nnn=str(be["NNN"]), fus_re=str(be["RE100"]))
    fs = list(csv.DictReader(open(REPO / "mx13_fusion_sweep.csv")))
    g = lambda pol, l, c: float(next(r for r in fs if r["policy"] == pol and int(r["fusion_lcoe"]) == l)[c])
    N.update(fus_save40=f2(-g("LC", 40, "change_vs_no_fusion_bn")), fus_save30=f2(-g("LC", 30, "change_vs_no_fusion_bn")),
             fus_gw30=f1(g("LC", 30, "fusion_gw")))
    nf = {r["scenario"]: r for r in A["nuclear_fuel"]["rows"]}; meta = A["nuclear_fuel"]["meta"]
    N.update(lv_tu=f0(meta["lv_tu_per_yr"]), lv_yrs=f1(meta["lv_years_identified"]), haleu=f1(meta["haleu_feed_tu_per_gwt_yr"]),
             brd=f2(meta["breeder_t_per_gwt_yr"]),
             lc_tu=f0(nf["LC"]["uranium_t_per_yr"]), lc_yrs=f1(nf["LC"]["years_identified_5100t"]), lc_yrs_all=f0(nf["LC"]["years_incl_undiscovered"]),
             nuc_tu=f0(nf["NUC50"]["uranium_t_per_yr"]), nuc_yrs=f1(nf["NUC50"]["years_identified_5100t"]),
             nuc_yrs_und=f1(nf["NUC50"]["years_incl_undiscovered"]), nuc_yrs_ph=f0(nf["NUC50"]["years_incl_phosphate"]),
             sf_new=f1(nf["SF"]["new_build_tu_per_yr"]), sf_new_yrs=f0(nf["SF"]["years_identified_new_build_only"]),
             sf_gwe=f1(nf["SF"]["breeder_gwe"]), sf_pu=f0(nf["SF"]["breeder_startup_pu_needed_t"]),
             lv_pu=f0(I.FUEL["lv_spent_fuel_thm"] * I.FUEL["snf_pu_frac"]), lv_pu_gwe=f1(nf["SF"]["breeder_startup_gwe_from_lv_pu"]))
    ts = {(r["petroleum_case"], r["reserve_bn"]): r for r in A["transition_summary"]}
    N.update(tr07_0=str(ts[("0.7x", 0.0)]["sustained_saving_from"]), tr07_5=str(ts[("0.7x", 5.0)]["sustained_saving_from"]),
             tr07_25=str(ts[("0.7x", 2.5)]["sustained_saving_from"]),
             tr07_d0=f1(ts[("0.7x", 0.0)]["discounted_saving_bn"]), tr07_d5=f1(ts[("0.7x", 5.0)]["discounted_saving_bn"]),
             trnov_d0=f1(ts[("nov2026", 0.0)]["discounted_saving_bn"]))
    sens = list(csv.DictReader(open(REPO / "mx13_sensitivity.csv")))
    sv = lambda case, k: float(next(r for r in sens if r["case"].startswith(case) and r["scenario"] == k)["cost_bn"])
    N.update(s_lowrx_nuc=f2(sv("reactor cost low", "NUC50")), s_lwr80_nuc=f2(sv("new LWR/SMR $80", "NUC50")),
             s_firm_re=f2(sv("firm share", "RE100")), s_firm_lc=f2(sv("firm share", "LC")),
             s_gas7_lc=f2(sv("imported gas", "LC")), s_nohemp_lc=f2(sv("no hemp", "LC")),
             s_glow_lc=f2(sv("service growth low", "LC")), s_ghigh_lc=f2(sv("service growth high", "LC")))
    # MX V1.1: agrifood heat cascade, nutrients, residues and hemp sensitivities, routed corridors
    ag = lc["agrifood"]; t = ag["total"]; U = {u["key"]: u for u in ag["uses"]}
    N.update(ag_sold=f2(lc["heat_sold_twh"]), ag_market=f2(lc["heat_market_twh"]), ag_deliv=f2(t["delivered_twh"]),
             ag_fuel=f2(t["fuel_displaced_twh"]), ag_co2=f2(t["co2_avoided_mt"]), ag_val=f0(1e3 * t["net_value_bn"]),
             ag_hp=f2(t["hp_elec_twh"]), ag_nat=f1(t["national_twh"]), ag_reach=f1(t["in_reach_twh"]),
             ag_teq=f2(U["tequila"]["served_twh"]), ag_shade=f2(U["shade"]["served_twh"]), ag_nix=f2(U["nixtamal"]["served_twh"]),
             ag_teq_co2=f2(U["tequila"]["co2_avoided_mt"]), ag_teq_nat=f1(U["tequila"]["national_twh"]),
             ag_sugar_nat=f1(U["sugar"]["national_twh"]), ag_sugar_val=f0(U["sugar"]["value_usd_per_mwh_rej"]),
             ag_cool_val=f0(U["berries"]["value_usd_per_mwh_rej"]), ag_dry_val=f0(U["chile"]["value_usd_per_mwh_rej"]),
             ag_nix_val=f0(U["nixtamal"]["value_usd_per_mwh_rej"]), ag_teq_val=f0(U["tequila"]["value_usd_per_mwh_rej"]),
             ag_nuc_sold=f2(sc["NUC50"]["heat_sold_twh"]), ag_lc_supply=f2(lc["hubs"] * lc["hub_spec"]["low_twh"]))
    nu = lc["nutrients"]
    for e in "npk":
        N[f"nu_rem_{e}"] = f0(nu["removed_kt"][e]); N[f"nu_rec_{e}"] = f0(nu["recovered_from_routes_kt"][e]); N[f"nu_buy_{e}"] = f0(nu["purchased_kt"][e])
    N["nu_cost"] = f2(nu["purchase_cost_bn"])
    N.update(s_nonamed_lc=f2(sv("no named agro", "LC")), s_aridhemp_lc=f2(sv("hemp also on arid", "LC")),
             s_nonamed_em=f1(float(next(r for r in sens if r["case"].startswith("no named agro") and r["scenario"] == "LC")["emissions_mt"])),
             s_aridhemp_d=f2(sv("hemp also on arid", "LC") - lc["integrated_cost_bn"]), s_nonamed_d=f2(sv("no named agro", "LC") - lc["integrated_cost_bn"]))
    N["ers_n"] = str(len(I.ERS_CORRIDORS))
    # ---------------------------------------------------------------- MX V1.2
    B = I.BASE; d23 = S["end_use"]["demand_2023"]
    N.update(b_road=f2(B["road_pj"]), b_air=f2(B["air_pj"]), b_kero=f2(B["air_kerosene_pj"]), b_resid=f2(B["rail_marine_pj"]),
             b_air_share=f2(100 * B["air_pj"] / B["transport_pj_2023"]), b_air_old=f1(I.BASE_MX11["air_pj"]),
             b_air_old_share=f2(100 * I.BASE_MX11["air_pj"] / B["transport_pj_2023"]), b_gaso=f1(B["road_gasoline_pj"]),
             b_lpg=f1(B["road_lpg_pj"]), b_dsl=f1(B["road_diesel_pj"]), b_rail=f1(d23["rail"] * 3.6), b_marine=f1(d23["marine"] * 3.6),
             ieps_dsl=f"{I.RETAIL_NOV2026['ieps_diesel_effective']:.4f}")
    prev = json.loads((PREV / "MX11_Scenarios.json").read_text()); P = prev["scenarios"]
    N.update(old_LC=f2(P["LC"]["integrated_cost_bn"]), old_pet_low=f2(min(v["cost_bn"] for v in prev["petroleum"].values())),
             old_pet_nov=f2(prev["petroleum"]["nov2026"]["cost_bn"]), old_LC_em=f1(P["LC"]["transport_emissions_mt"]),
             old_jet=f0(prev["end_use"]["jet_twh"]), old_heat=f2(P["LC"]["heat_sold_twh"]), old_agco2=f2(P["LC"]["agrifood"]["total"]["co2_avoided_mt"]))
    for k in ("NNN", "RE100", "NUC50"):
        N[f"old_{k}_dLC"] = f2(P[k]["integrated_cost_bn"] - P["LC"]["integrated_cost_bn"])
    hs = lc["heat_sites"]; t = lc["agrifood"]["total"]; ah = lc["asparagopsis_heat"]; fg = lc["fossil_gas"]
    N.update(sites_n=str(hs["built_sites"]), sites_names=" and ".join(hs["sites"]), sites_share=f0(100 * hs["market_share"]),
             ag_co2_net=f2(t["co2_avoided_net_mt"]), ag_co2_grid=f2(t["co2_avoided_net_if_2024_grid_mt"]), ag_hp_em=f3(t["hp_elec_emissions_mt"]) if (f3 := (lambda x: f"{x:,.3f}")) else "",
             ag_market_all=f2(lc["heat_market_all_sites_twh"]),
             asp_twh=f2(ah["total_twh"]), asp_hub=f2(ah["from_hubs_twh"]), asp_hp=f2(ah["heat_pump_twh"]), asp_hpel=f2(ah["heat_pump_elec_twh"]),
             fg_pipe=f2(fg["pipeline_compressor_twh"]), fg_pyro=f0(fg["pyrolysis_feed_twh"]), fg_tot=f0(fg["total_twh"]),
             c_rev=f2(lc["carbon_revenue_bn"]), c_eol=f2(lc["carbon_eol_co2_mt"]), c_modal=f2(sc["MODAL"]["cost_bn"]["modal_shift"]),
             JETQ_cop=f1(sc["JETQ"]["jet"]["coprocessed_twh"]), sc_n=str(len([k for k in sc if not k.startswith("FUS") and "_" not in k or k == "NNN_NEWGEN"])))
    sv2 = lambda case, k="LC": float(next(r for r in sens if r["case"].startswith(case) and r["scenario"] == k)["cost_bn"])
    se2 = lambda case, k="LC": float(next(r for r in sens if r["case"].startswith(case) and r["scenario"] == k)["emissions_mt"])
    c0 = lc["integrated_cost_bn"]
    for key, case in (("bev0", "BEV ownership cost +$0"), ("bev300", "BEV ownership cost +$300"), ("bev600", "BEV ownership cost +$600"),
                      ("c0", "solid carbon: zero"), ("c25", "solid carbon: 25%"), ("cst", "solid carbon: all to permanent"),
                      ("opp", "existing hydro"), ("tx", "transmission"), ("jetq", "jet only"), ("modal", "modal shift")):
        N[f"s_{key}"] = f2(sv2(case)); N[f"s_{key}_d"] = f2(sv2(case) - c0); N[f"s_{key}_save"] = f2(low - sv2(case))
        N[f"s_{key}_nnn_d"] = f2(sv2(case, "NNN") - sv2(case))
    N["s_jetq_em"] = f1(se2("jet only")); N["s_modal_em"] = f1(se2("modal shift"))
    ND = A["ndc_2035"]
    N.update(ndc_e23=f0(ND["e2023_mt"]), ndc_bau=f0(ND["bau_2035_mt"]), ndc_lin=f0(ND["linear_2035_mt"]), ndc_lin_cut=f0(100 * ND["linear_cut_vs_2023"]),
             ndc_t_lo=f0(min(ND["target_2035_mt"])), ndc_t_hi=f0(max(ND["target_2035_mt"])), ndc_x_lin=f0(100 * ND["linear_adoption_2035"]),
             ndc_x_lo=f0(100 * min(ND["adoption_needed"])), ndc_x_hi=f0(100 * max(ND["adoption_needed"])),
             ndc_d_lin=f0(ND["discounted_saving_linear_bn"]), ndc_d_ndc=f0(ND["discounted_saving_ndc_bn"]))
    H = {h["scenario"]: h for h in A["hourly_screen"]}
    for k in ("LC", "NNN", "RE100", "NEWGEN"):
        N[f"h_{k}_max"] = f0(H[k]["storage_need_gwh_day_max"]); N[f"h_{k}_twh"] = f1(H[k]["storage_shifted_twh_yr"])
        N[f"h_{k}_add"] = f2(H[k]["storage_adder_bn"]); N[f"h_{k}_tot"] = f2(H[k]["cost_with_adder_bn"])
        N[f"h_{k}_curt"] = f1(100 * H[k]["curtailment_share_of_vre"]); N[f"h_{k}_save"] = f2(low - H[k]["cost_with_adder_bn"])
    N["h_lc_mod"] = f1(H["LC"]["modelled_storage_gwh_day"])
    N["fus_n_sweep"] = "LC, NNN and RE100"
    return N


if __name__ == "__main__":
    N = load(); print({k: v for k, v in N.items() if k not in ("S", "A")})
