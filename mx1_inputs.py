"""Inputs, Mexico transport-energy model MX V2.2 (three models: current policy, solar + domestic gas, fusion) (USD 2026, year 2050).

Modelled on the U.S. V9.19 screening model (bcjohnjr/United-States-Nuclear-Renewable-Transportation-Decarbonization):
same supply families (HTGR heat cascade, methane pyrolysis, offshore wind with region-specific seaweeds, electric
highways, bamboo, hemp, residues, ethanol-to-jet, Grid Harvester logistics, food from the heat cascade).
Mexico additions: Laguna Verde, hydro and geothermal; Caribbean Sargassum interception; renewable-only,
no-new-nuclear, nuclear-led, sustainable-fission and fusion-entry scenarios; domestic uranium/thorium sufficiency.

Tags: [S] sourced (see SOURCES at the bottom), [A] analyst assumption (screening value, varied where it matters),
[C] carried over unchanged from the U.S. V9.19 model.  Nothing here is a forecast.
"""
PJ_TWH = 1 / 3.6
H2_LHV_KWH_KG = 33.33
TCF_TWH = 302.0
TCF_MT_CH4 = 19.3

# ------------------------------------------------------------------------------------------------ 1. demand base
BASE = dict(
    # MX V2.2: whole transport baseline rebuilt from SENER, Balance Nacional de Energia 2023, Table 3.17 (p. 79) [S1]
    transport_pj_2023=2567.72,          # [S1] total transport final energy
    road_pj=2313.91, air_pj=198.40, air_kerosene_pj=197.62,   # [S1] road; aviation (of which aviation kerosene)
    rail_marine_pj=2567.72 - 2313.91 - 198.40,   # [S1] residual of Table 3.17 = rail + domestic navigation (55.41 PJ)
    rail_share_of_residual=25.45 / (25.45 + 21.57),   # [D] split by SENER/IMT rail:marine mode ratio, pending BNE Table 3.18
    road_gasoline_pj=0.629 * 2567.72, road_lpg_pj=60.459 / 2784.644 * 2567.72,   # [D] BNE 2023 gasoline share [S2]; LPG share [S4]
    # road diesel = road - gasoline - LPG (643.1 PJ); with rail+marine (55.4 PJ) total diesel+fuel oil = 0.27 of transport [S2]
    pipeline_gas_twh=6.9,               # [A] pipeline compressor gas (~25 PJ)
    farm_twh=41.7, construction_mining_twh=19.4, industrial_trucks_twh=4.2,  # [A] 150, 70 and 15 PJ of diesel-equivalent
    transport_ghg_2022_mt=191.17,       # [S5] INEGYCEI 2022, transport [1A3]
    total_ghg_2022_mt=757.29, road_share_total_2022=0.237,   # [S5]
    vehicles_registered_2024_m=61.26,   # [S6] INEGI VMRC via press summary
)
BASE["road_diesel_pj"] = BASE["road_pj"] - BASE["road_gasoline_pj"] - BASE["road_lpg_pj"]
BASE_MX11 = dict(air_pj=2567.72 * 134.17 / 2784.64, note="MX V1.1 used SIE 2021 mode shares; aviation 123.7 PJ (4.82%)")

# MX V2.2: Mexico's NDC 3.0 (SEMARNAT 2025) [S52]: net 364-404 Mt CO2e in 2035 unconditional, 332-363 conditional; net zero 2050.
NDC3 = dict(uncond_2035=(364.0, 404.0), cond_2035=(332.0, 363.0), cut_vs_2023_uncond=(0.35, 0.41), net_zero_year=2050,
            transport_share_2024=0.23, clean_power_2035=0.433)   # [S52][S53]
# MX V2.2 modal-shift screen [A]: share of light-vehicle energy service moved to e-buses, BRT and metro, and of truck freight to rail
MODAL = dict(ldv_shift=0.15, hdv_to_rail=0.10, bus_energy_ratio=0.10, rail_energy_ratio=0.12,
             transit_bn_per_10pct=2.5, freight_rail_bn_per_10pct=1.5)
GROWTH = dict(service_2050=1.30, low=1.10, high=1.50)   # [A] population, income and freight growth 2023-2050

# ------------------------------------------------------------------------------------------------ 2. 2050 end-use mix
# 're' = battery-electric with a biofuel range-extender generator; re_fuel_share = energy share from the generator.
ENDUSE = dict(
    ldv=dict(bev=0.90, fcev=0.02, liquid=0.08),
    hdv=dict(ers=0.35, bev=0.30, re=0.20, fcev=0.08, liquid=0.07), ers_on_wire=0.80,
    farm=dict(bev=0.25, re=0.50, liquid=0.25),
    construction=dict(bev=0.35, re=0.40, liquid=0.25),
    industrial=dict(bev=0.90, fcev=0.10),
    rail=dict(elec=0.60, re=0.20, liquid=0.20),
    air=dict(saf=0.97, h2=0.03),
    marine=dict(liquid=0.85, elec=0.05, h2=0.10),
    pipeline=dict(elec=0.60, gas=0.40),
    re_fuel_share=0.25,
    r_ldv_bev=0.33 / 1.41, r_ldv_fcev=0.55 / 1.41, r_hdv_elec=(2.40 * 3.6) / 21.1, r_hdv_fcev=(4.44 * 3.6) / 21.1,  # [C]
    r_offroad_elec=0.36, r_rail_elec=0.33, r_pipe_elec=0.35, r_fork_elec=0.30,   # [C]
)

# ------------------------------------------------------------------------------------------------ 3. electricity
ELEC = dict(
    pv_capex_kw=1017.0, pv_fom_kw=10.37, cf_pv=0.28,        # [S7] PLADESE 2025-2039 table 3.1 capex and FOM; cf [A] single-axis tracking, Sonora/Chihuahua
    onw_capex_kw=1400.0, onw_fom_kw=35.0, cf_onw=0.40,      # [A] Tehuantepec / Tamaulipas class
    life=30, wacc=0.07,
    osw_fixed=95.0, osw_floating=115.0, cf_fixed=0.45, cf_float=0.47,   # [C]
    hydro_twh=30.0, hydro_cost=25.0,                        # [A] existing fleet, sunk capital
    geo_existing_twh=5.5, geo_cost=60.0, geo_new_twh=9.5, geo_new_cost=75.0,   # [A] Cerro Prieto, Los Azufres, Los Humeros + expansion
    lv_twh=1.552 * 8.76 * 0.88, lv_cost=30.0,               # [S8] Laguna Verde 1,552 MWe net, licences to 2050/2055; cf [S9] ~0.88
    lwr_new=120.0, cap_lwr_new_twh=150.0,                   # [A] new light-water/SMR, $/MWh
    td_adder=25.0, vre_firming=20.0, charge_ldv=30.0, charge_hdv=22.0,   # [A]
    storage_firm=55.0,                                      # [A] battery + long-duration storage counted as firm, $/MWh
    cap_pv_twh=1500.0, cap_onw_twh=900.0, max_pv_share=0.50, min_firm_share=0.15,  # [A]
    fusion_lcoe=None, fusion_cap_twh=0.0,                   # set by fusion scenarios
    lifecycle_g_kwh=dict(pv=48, onw=11, osw=12, nuclear=12, hydro=24, geo=38, fusion=12, storage=5),  # [S10] IPCC AR5 medians
)
# ------------------------------------------------------------------------------------------------ 4. reactors
HTGR = dict(mwt=800.0, cf=0.93, f_pyro=0.30, f_mid=0.075, f_dry=0.10, eta_cond=0.40, z_mid=0.30, z_dry=0.15,
            f_low_use=0.35, fom_kwt_yr=40.0, fuel_mwhth=9.0, life=60, wacc=0.07, kwe_per_kwt=0.40)   # [C]
REACTOR_COST = {   # [C] INL literature review (BOAK OCC, FOAK multiplier, learning rate); global fleet learning [A]
    "low": dict(boak_kwe=4000.0, foak_mult=1.3, learning=0.15, idc=0.12),
    "central": dict(boak_kwe=6000.0, foak_mult=1.6, learning=0.10, idc=0.15),
    "high": dict(boak_kwe=7000.0, foak_mult=2.1, learning=0.05, idc=0.20),
}
GLOBAL_HTGR_UNITS_2050 = 200     # [A] cumulative world HTGR-class units by the time Mexico builds; Mexico is a fast follower
PYRO = dict(kg_ch4_per_kg_h2=4.0 / 0.98, heat_kwh_kg=8.3, elec_kwh_kg=3.0, capex_kw_h2=1000.0, fom=0.04, life=25,
            c_per_h2=3.0, leak_upstream=0.015, upstream_co2_frac=0.05, h2_leak=0.02, gwp_h2=11.6, gwp_ch4=29.8,
            reactor_preheat_kwh_kg=2.5, boost_eff=0.95, boost_heater_cost_kg=0.02)   # [C]
GAS = dict(price_mmbtu=3.8, delivery_mmbtu=0.9, import_share=0.77)   # [A] Henry Hub-linked import + pipeline; [S11] import share 2025
ELECTROLYSIS = dict(kwh_kg=52.0, capex_cost_kg=0.9, water_l_kg=15.0)     # [C]; water [A]
NUCLEAR_H2 = dict(htse=dict(kwh_e_kg=36.8, kwh_th_kg=6.4, capex_cost_kg=0.8),
                  sulfur_iodine=dict(kwh_e_kg=2.0, kwh_th_kg=39.4 / 0.45, capex_cost_kg=1.5))   # [C]
H2_DELIVERY = dict(vehicle=2.5, onsite=0.2)   # [C] $/kg

# ------------------------------------------------------------------------------------------------ 5. nuclear fuel
FUEL = dict(
    lwr_tu_per_gwe_yr=160.0,            # [S12] Red Book generic requirement at 0.25% tails
    haleu_enrich=0.155, feed_assay=0.00711, tails=0.0025, haleu_burnup_gwd_t=160.0,   # [C]
    fission_mwd_per_g=0.95, closed_cycle_loss=0.02,    # [C]
    mx_identified_recoverable_tu=5100.0,   # [S13] Red Book 2024 Table 1.2a, Mexico, <USD 260/kgU
    mx_rar_insitu_tu=2540.0, mx_inferred_insitu_tu=4264.0,   # [S14] IAEA UThDEPO country profile (1 Jan 2017)
    mx_undiscovered_tu=12700.0, mx_phosphate_tu=150000.0,     # [S14] EAR-II + speculative; Baja California marine phosphates
    mx_thorium_identified_t=None,          # [S15] no identified thorium resource reported for Mexico (Red Book 2016 table)
    lv_spent_fuel_thm=1700.0, snf_pu_frac=0.01, startup_pu_t_per_gwe=10.0,   # [A] Laguna Verde inventory by 2030s; [C]
    world_identified_tu=8.1e6,             # [S16] Red Book 2026
)
# ------------------------------------------------------------------------------------------------ 6. fusion
FUSION = dict(
    lcoe_cases={"FOAK-type 2040s": 150.0, "mid-stage": 100.0, "learned": 80.0, "optimistic NOAK": 45.0},  # [S17][S18][S19]
    cap_share_of_el=0.15,                  # [A] at most 15% of total 2050 generation (MX V2.2: fixed coding) (first units 2040s, ~8-10 GWe)
    capacity_factor=0.85,                  # [A]
    earliest_mexico_unit=2042,             # [A] after SPARC/ARC/Orion-class demonstrations abroad
)

# ------------------------------------------------------------------------------------------------ 7. land biomass
BIOMASS = dict(tiers=[   # (name, cap Mt dry/yr, delivered USD/t incl. nutrient replacement and soil-carbon upkeep)
    ("Field crop residues, tier 1 (maize stover, sorghum, wheat straw)", 21.0, 45.0 + 12.0),   # [S20] 60.1 Mt primary; 35% removal [A]
    ("Field crop residues, tier 2", 9.0, 65.0 + 14.0),
    ("Other processing residues (maize cobs, husks, sawdust)", 4.9, 35.0),   # [S20] 15.6 Mt generated; 6.0 surplus less named streams below
    ("Agave bagasse (tequila distilleries)", 0.30, 30.0),        # [S31] 756,496 t (2024, wet) x 0.4 dry [A]
    ("Agave leaves and stems left at harvest", 0.50, 55.0),      # [A] field residue of 2.1 Mt agave/yr [S30]
    ("Surplus sugarcane bagasse", 0.70, 30.0),                   # [A] ~10% of 7.1 Mt dry bagasse from 51 Mt cane [S32]
    ("Sugarcane straw (green harvest instead of burning)", 3.6, 50.0),   # [A] 0.14 t dry/t cane, 50% recovered [S32][S33]
    ("Coffee pulp", 0.06, 40.0),                                 # [A] 0.08 t dry/t cherry x 0.74 Mt cherry [S34]
    ("Cacao pod husk", 0.07, 40.0),                              # [A] 2.5 t dry/t beans x 28 kt [S35]
    ("Orange peel (juice plants)", 0.16, 45.0),                  # [A] 0.09 t dry/t processed; 35% of 4.94 Mt [S36]
    ("Coconut husk", 0.10, 50.0), ("Henequen waste", 0.05, 50.0),   # [A]
    ("Avocado culls, pits and peels", 0.065, 40.0),              # [A] 15% processed x 30% pit+peel x 50% DM of 2.9 Mt [S37]
    ("Orchard pruning wood (avocado, citrus, mango)", 0.50, 60.0),   # [A] 0.5 t dry/ha on ~1.0 Mha
    ("Forest and sawmill residues", 6.0, 70.0),                       # [A]
    ("Energy cane / perennial grasses on marginal land", 10.0, 90.0),  # [A]
], hhv_gj_t=18.5,
    # N, P, K as fraction of dry matter for each tier above [S38 for crop residues; A otherwise]
    npk=[(0.0068, 0.00079, 0.0082), (0.0068, 0.00079, 0.0082), (0.0090, 0.0012, 0.015),
         (0.0040, 0.0006, 0.010), (0.0060, 0.0008, 0.012), (0.0030, 0.0004, 0.005), (0.0045, 0.0007, 0.010),
         (0.017, 0.0015, 0.030), (0.012, 0.0015, 0.035), (0.011, 0.0012, 0.020), (0.004, 0.0005, 0.008),
         (0.010, 0.0010, 0.010), (0.010, 0.0015, 0.020), (0.0050, 0.0007, 0.0040), (0.0030, 0.0004, 0.0020),
         (0.0050, 0.0007, 0.0080)])
NPK_CROPS = dict(bamboo=(0.0050, 0.0007, 0.0060), hemp_stalk=(0.0050, 0.0006, 0.0080),
                 hemp_seed=(0.036, 0.0085, 0.0080), sargassum=(0.015, 0.0010, 0.030))   # [A] fraction of dry matter
# share of nutrients in the feedstock that a route returns to fields (aqueous phase, char, ash, stillage, digestate) [A]
NPK_RECOVERY = dict(htl=(0.60, 0.80, 0.70), pbtl=(0.0, 0.70, 0.70), cel=(0.50, 0.80, 0.80), hefa=(0.0, 0.0, 0.0))
BAMBOO = dict(  # clumping species only (native Guadua aculeata 'otate', Guadua spp.; Bambusa oldhamii plantations) [S21]
    yield_t_ha=(10.0, 15.0, 22.0), establish_usd_ha=3000.0, establish_life=20, land_rent_usd_ha=150.0,
    harvest_usd_t=18.0, haul_usd_t=12.0,   # [A]
    regions=[("Veracruz / Puebla Sierra Nororiental (Huatusco, Cuetzalan)", 0.35, "existing Guadua/B. oldhamii plantations"),
             ("Oaxaca / Chiapas humid lowlands", 0.40, "degraded pasture"),
             ("Tabasco / Campeche", 0.30, "flood-tolerant pasture"),
             ("Jalisco / Colima / Michoacan coast", 0.20, "irrigated former orchards")])
HEMP = dict(seed_t_ha=0.9, oil_frac=0.30, stalk_t_ha=7.0, cost_usd_ha=700.0, meal_value_usd_t=650.0, max_mha=0.6,  # [C]/[A]
            # MX V1.1: arid Chihuahua/Durango and Sinaloa/Sonora removed (no irrigation); residues used first
            regions=[("Bajio (Guanajuato / Jalisco / Michoacan)", 0.40), ("Tamaulipas / Nuevo Leon", 0.20)],
            thc_limit=0.01)   # [S22] COFEPRIS case-by-case licences at <=1% THC; no general regulation yet
ROUTES = dict(   # [C]
    htl=dict(mwh_t=2.6, h2_kg_t=13.5, el_mwh_t=0.15, heat_mwh_t=0.35, cost_t=170.0, jet=0.45, ci_g_mj=12.0, char_t_t=0.12),
    pbtl=dict(mwh_t=4.44, h2_kg_t=110.0, el_mwh_t=0.60, heat_mwh_t=0.0, cost_t=290.0, jet=0.65, ci_g_mj=6.0),
    hefa=dict(mwh_t=10.1, h2_kg_t=35.0, el_mwh_t=0.10, heat_mwh_t=0.30, cost_t=1100.0 + 120.0, jet=0.55, ci_g_mj=35.0, cap_mt=1.5),
    hefa_conv_only=120.0,
    atj=dict(mwh_per_bgal=19.8, conv_per_bgal=0.55e9, jet=0.85, ci_g_mj=40.0),
    ethanol=dict(mwh_per_bgal=22.37, cane_cost_per_bgal=2.2e9, cane_cap_bgal=1.5,   # [A] sugarcane ethanol (Veracruz, Jalisco, SLP)
                 cellulosic_gal_per_t=85.0, cellulosic_conv_per_gal=1.25, ci_cane=30.0),
)
SARGASSUM = dict(cap_mt_dry=0.30, collect_usd_t=180.0, arsenic_treat_usd_t=40.0, htl_mwh_t=1.6, htl_cost_t=260.0,
                 h2_kg_t=6.8, el_mwh_t=0.12, heat_mwh_t=0.30, dm=0.15, ci_g_mj=18.0)   # [A]; arrivals [S23]

# ------------------------------------------------------------------------------------------------ 8. seaweed zones
# (key, wind type, region, species, usable share, yields dem/design/learning t dry/ha/yr, DM, N frac, land-N share,
#  GW in the design build, port km, map box lon0,lat0,w,h, colour key)
SEAWEED = [
    ("bcp", "float", "Baja California Pacific (Ensenada to Bahia Vizcaino)", "Giant kelp Macrocystis pyrifera + Eisenia arborea",
     0.35, (4.0, 8.0, 12.0), 0.11, 0.020, 0.05, 8.0, 50.0, (-117.6, 29.0, 1.2, 2.2), "giant_kelp"),
    ("goc", "fixed", "Upper Gulf of California shelf", "Native Gracilariopsis lemaneiformis (Gulf of California)",
     0.45, (2.0, 5.0, 8.0), 0.14, 0.025, 0.10, 5.0, 40.0, (-114.4, 30.2, 1.0, 1.0), "red_green"),
    ("teh", "fixed", "Gulf of Tehuantepec (Oaxaca / Chiapas shelf)", "Native Gracilariaceae, species to be confirmed (no cultured native strain yet)",
     0.45, (2.0, 5.0, 8.0), 0.14, 0.025, 0.15, 8.0, 40.0, (-95.6, 15.2, 1.8, 0.7), "red_green"),
    ("tam", "fixed", "Tamaulipas shelf", "Native Gulf of Mexico Gracilariaceae, species to be confirmed",
     0.45, (2.0, 5.0, 8.0), 0.14, 0.025, 0.25, 6.0, 45.0, (-97.4, 23.5, 0.6, 2.2), "red_green"),
    ("yuc", "fixed", "Campeche Bank / north Yucatan", "Native Gracilaria (Hydropuntia) cornea + Eucheumatopsis isiformis; Sargassum booms",
     0.45, (2.0, 5.0, 8.0), 0.14, 0.025, 0.15, 6.0, 50.0, (-90.6, 21.4, 2.2, 0.6), "red_green"),
]
SEAWEED_PROCESS = dict(htl_mwh_t=1.9, htl_h2_kg_t=6.8, htl_el_mwh_t=0.12, htl_heat_mwh_t=0.30, htl_cost_t=260.0, htl_ci=15.0,
                       farm_cost_ref_t=380.0, ref_yield=15.0, shared_mooring_saving=0.15, mw_per_km2=4.0,
                       p=0.003, k=0.045, n_rec=0.60, p_rec=0.80, k_rec=0.80)   # [C]
FERT_PRICE = dict(n=1000.0, p=1500.0, k=700.0)   # [C] $/t element
LOGISTICS = dict(gh_kwh_per_ha_pass=6.5, gh_unit_capex=6.0e6, gh_life=20, gh_hours=4000.0, press_to_dm=0.30,
                 vessel_t=2500.0, vessel_kn=10.0, vessel_kwh_tkm=0.06, vessel_capex=28.0e6, vessel_life=25, vessel_days=300,
                 vessel_sail_share=0.25, vessel_om=0.04, load_hours=5.0,
                 drone_km2=15.0, drone_capex=60_000.0, drone_life=5, drone_om_yr=8000.0)   # [C] Grid Harvester logistics

# ------------------------------------------------------------------------------------------------ 9. carbon markets (Mexico-scaled)
CARBON_MARKETS = [   # (market, cap Mt/yr, net value $/t) [A]; Mexico assembles ~4 M light vehicles/yr [S24]
    ("Vehicle structures and H2 tanks (methane-derived carbon fibre)", 0.19, 4000.0),
    ("Battery anode graphite", 0.30, 3000.0), ("Carbon black: tires and rubber", 0.60, 900.0),
    ("Specialty carbon", 0.08, 1500.0), ("Metallurgical carbon", 0.50, 400.0),
    ("Construction: asphalt and concrete additive", 3.0, 60.0),
    ("Soil amendment (agronomic benefit unproven)", 3.0, 40.0),
    ("Permanent storage (mine voids, monofill)", 1e4, -25.0)]

# ------------------------------------------------------------------------------------------------ 10. vehicles and infrastructure
VEH = dict(ldv_stock_m=70.0,                       # [A] 2050 cars + light trucks (61 M registered incl. motorcycles, 2024 [S6])
           ldv_bev_net_usd_yr_ref=100.0,           # [A] non-energy BEV ownership differential, reference
           ers_trucks_m=0.25, bev_trucks_m=0.40, re_trucks_m=0.20, fcev_trucks_m=0.08,
           ers_truck_net_usd_yr=5000.0, bev_truck_net_usd_yr=2500.0, re_truck_net_usd_yr=4000.0, fcev_truck_net_usd_yr=10000.0,
           tractors_m=0.25, tractor_net_usd_yr=1500.0, constr_m=0.15, constr_net_usd_yr=3000.0,
           forklifts_m=0.15, forklift_net_usd_yr=-300.0,
           ers_km=None, ers_capex_m_per_km=3.5, ers_om=0.025, ers_life=40,
           rail_elec_capex_bn=15.0, rail_life=40, farm_charging_bn_yr=0.6)   # [C]/[A]
ERS_CORRIDORS = [   # (name, km routed on Natural Earth 10 m highways by mx1_maps.route, waypoints lon/lat) [A]; aligned with the T-MEC freight spine and the 2025-2030 rail plan [S25]
    ("CDMX - Queretaro - San Luis Potosi - Monterrey - Nuevo Laredo", 1150,
     [(-99.13, 19.43), (-100.39, 20.59), (-100.98, 22.15), (-100.32, 25.69), (-99.51, 27.48)]),
    ("CDMX - Guadalajara - Manzanillo", 874, [(-99.13, 19.43), (-101.26, 20.52), (-103.35, 20.67), (-104.32, 19.05)]),
    ("CDMX - Puebla - Veracruz", 385, [(-99.13, 19.43), (-98.21, 19.04), (-96.13, 19.17)]),
    ("Monterrey - Saltillo - Torreon - Chihuahua - Ciudad Juarez", 1266,
     [(-100.32, 25.69), (-101.0, 25.42), (-103.41, 25.54), (-106.07, 28.63), (-106.44, 31.69)]),
    ("Guadalajara - Mazatlan - Hermosillo - Nogales", 1673,
     [(-103.35, 20.67), (-106.42, 23.25), (-107.39, 24.81), (-110.96, 29.07), (-110.94, 31.31)]),
    ("Queretaro - Lazaro Cardenas", 512, [(-100.39, 20.59), (-101.19, 19.70), (-102.19, 17.96)]),
]
VEH["ers_km"] = float(sum(c[1] for c in ERS_CORRIDORS))   # MX V1.1: costed length = routed corridor length
# ------------------------------------------------------------------------------------------------ 11. petroleum comparator
FX_MXN_USD = 19.9222      # [S26] Banxico FIX, 11 Dec 2026
FX_MID2026 = 17.44        # [S26] Banxico FIX, mid-July 2026
RETAIL_NOV2026 = dict(magna_mxn_l=23.69, diesel_mxn_l=26.97, ieps_magna=6.7001, ieps_diesel_effective=0.7981, vat=0.16)   # MX V2.2: Acuerdo 173/2026 cuota  # [S27]
KWH_PER_L = dict(gasoline=8.89, diesel=9.94, jet=9.64, fueloil=10.8, lpg=6.94)   # [A] ~LHV
JET_USD_L = 0.75; FUELOIL_USD_L = 0.50; LPG_USD_L = 0.55; PIPE_GAS_USD_MWH = 4.7 * 3.412   # [A]
PETRO_CI = dict(gasoline=93.0, diesel=95.0, jet=89.0, fueloil=96.0, lpg=75.0, gas=70.0)   # [C] g CO2e/MJ well-to-wheel

# ------------------------------------------------------------------------------------------------ 12. food, heat cascade, agriculture
FOOD = dict(asparagopsis_heat_mwh_t=25.0)   # [C] heated tanks for the cattle feed additive (methane programme)
# MX V1.1 agrifood heat cascade. Hub reject heat (40-90 C) is sold only to uses within ~30 km of a hub site (reach share [A]).
# (key, label, group, quantity, unit, MWh of delivered heat (or cooling) per unit, reach share, fuel displaced, source)
# groups: dry = direct low-temperature heat; steam = 110-130 C from a high-temperature heat pump lifting reject heat;
#         cool = absorption chilling driven by reject heat (displaces electric chillers); other = low-temperature heat
AGRIFOOD = [
    ("chile", "Dried chiles (guajillo, ancho, pasilla, chipotle)", "dry", 133_868, "t dry", 3.0, 0.05, "lpg", "S44"),
    ("coffee", "Coffee (cherry to dry parchment)", "dry", 738_000, "t cherry", 0.20, 0.05, "lpg", "S34"),
    ("cacao", "Cacao beans", "dry", 28_000, "t dry", 1.2, 0.40, "lpg", "S35"),
    ("vanilla", "Vanilla curing (Papantla)", "dry", 508, "t green", 1.0, 0.25, "lpg", "S45"),
    ("minor", "Jamaica, oregano, sesame, dried mango", "dry", 100_000, "t dry", 2.0, 0.05, "lpg", "A"),
    ("grain", "Grain and bean drying (maize, sorghum, wheat, frijol)", "dry", 35e6 * 0.30, "t", 0.08, 0.10, "lpg", "A"),   # 30% dried mechanically [A]
    ("tequila", "Tequila (agave cooking and distillation)", "steam", 583e6, "L", 0.004, 0.30, "fueloil", "S30"),
    ("agave_other", "Mezcal, sotol, bacanora (industrial category only)", "steam", 11.36e6 * 0.03, "L", 0.010, 0.0, "wood", "S46"),
    ("ojuice", "Orange-juice evaporators", "steam", 4.94e6 * 0.35, "t oranges", 0.05, 0.40, "gas", "S36"),
    ("sugar", "Sugar-mill process steam (frees bagasse)", "steam", 51.0e6, "t cane", 0.35, 0.05, "bagasse", "S32"),
    ("dairy", "Milk pasteurization", "steam", 14.2e6, "t milk", 0.03, 0.20, "gas", "S47"),
    ("nixtamal", "Nixtamalization at masa mills", "steam", 5.3e6, "t maize", 0.12, 0.25, "lpg", "S48"),
    ("berries", "Berry packhouses (cooling)", "cool", 893_000, "t", 0.05, 0.15, "grid", "S49"),
    ("avocado", "Avocado packhouses (cooling)", "cool", 2.9e6, "t", 0.03, 0.05, "grid", "S37"),
    ("lime", "Lime packhouses (cooling)", "cool", 3.28e6, "t", 0.02, 0.15, "grid", "S50"),
    ("chile_verde", "Green chile (cooling)", "cool", 2.98e6, "t", 0.02, 0.05, "grid", "S44"),
    ("veg", "Tomato, peppers, papaya (cooling)", "cool", 4.0e6, "t", 0.02, 0.10, "grid", "A"),
    ("shade", "Bajio shade houses: night heat and dehumidification", "other", 1.0e6, "t produce", 1.5, 0.30, "gas", "A"),
    ("shrimp", "Shrimp hatcheries and by-product meal drying", "other", 269_694, "t", 0.30, 0.05, "lpg", "S51"),
]
AGRIFOOD_TECH = dict(hp_cop_steam=2.5, abs_cop=0.70, chiller_cop=3.5, elec_usd_mwh=60.0, delivery_usd_mwh=15.0,
                     equipment_usd_mwh=10.0)   # [A]
# displaced fuel: price USD/MWh of fuel, end-use efficiency, fossil t CO2e per MWh of fuel (biogenic = 0)
FUELS = dict(lpg=(LPG_USD_L * 1000 / KWH_PER_L["lpg"], 0.85, PETRO_CI["lpg"] * 3.6 / 1000),
             gas=(30.0, 0.85, PETRO_CI["gas"] * 3.6 / 1000), fueloil=(FUELOIL_USD_L * 1000 / KWH_PER_L["fueloil"], 0.80, PETRO_CI["fueloil"] * 3.6 / 1000),
             wood=(15.0, 0.20, 0.0), bagasse=(30.0 / 5.1, 0.65, 0.0), grid=(AGRIFOOD_TECH["elec_usd_mwh"], AGRIFOOD_TECH["chiller_cop"], 0.0))   # [A]
AG = dict(cattle_m=33.8, enteric_mt_co2e=53.4, manure_mt_co2e=17.1,   # [S28][S29]
          share_head=dict(feedlot=0.10, dairy=0.08, grazing=0.82), enteric_share=dict(feedlot=0.08, dairy=0.15, grazing=0.77),
          dmi_kg_d=dict(feedlot=10.0, dairy=20.0, grazing=9.0), dose_dm=0.0025,
          cut=dict(feedlot=0.60, dairy=0.60, grazing=0.35), adoption=dict(feedlot=0.8, dairy=0.6, grazing=0.15),
          retention=0.8, tank_cost_t=4000.0,
          digest_eligible=0.30, digest_collect=0.80, digest_realise=0.90, digest_leak=0.01, ww_ch4_mt=0.45,
          biomethane_net_cost_mwh=25.0, gwp_ch4=29.8)   # [A]

# ------------------------------------------------------------------------------------------------ 13. technology cost progress (as U.S. V9.19)
COST_LEVERS = {   # key: (reference, lower endpoint) [C]/[A]
    "ELEC.pv_capex_kw": (1017.0, 650.0), "ELEC.onw_capex_kw": (1400.0, 1050.0), "ELEC.vre_firming": (20.0, 10.0),
    "ELEC.td_adder": (25.0, 18.0), "ELEC.charge_ldv": (30.0, 18.0), "ELEC.storage_firm": (55.0, 35.0),
    "PYRO.capex_kw_h2": (1000.0, 700.0), "ROUTES.htl.cost_t": (170.0, 130.0), "ROUTES.pbtl.cost_t": (290.0, 220.0),
    "VEH.ers_capex_m_per_km": (3.5, 2.5), "H2_DELIVERY.vehicle": (2.5, 1.5), "ELECTROLYSIS.capex_cost_kg": (0.9, 0.5),
}
BEV_DIFF = dict(reference=100.0, target=-250.0, strong=-350.0)   # [A] $/LDV-BEV-year, non-energy
PROGRESS = dict(reference=0.0, target=0.75, strong=1.0)

SOURCES = {
    "S1": "SENER, Balance Nacional de Energia 2023, Table 3.17 (p. 79): transport 2,567.72 PJ; road 2,313.91; aviation 198.40 "
          "(aviation kerosene 197.62, 7.73%); residual rail and domestic navigation 55.41 PJ.",
    "S2": "Energia a Debate / BNE 2023 summary: gasoline 62.9% and diesel 27% of transport energy.",
    "S3": "Instituto Mexicano del Transporte PT767, citing SENER 2022: road 2,598.05, air 134.17, marine 21.57, rail 25.45 PJ.",
    "S4": "SENER SIE table IE7C05, transport energy by fuel (2021).",
    "S5": "INECC, INEGYCEI 1990-2022 (BTR1): 757.29 Mt CO2e total; road transport 23.7%; transport 191.17 Mt.",
    "S6": "INEGI, Vehiculos de motor registrados en circulacion 2024: 61.26 million.",
    "S7": "SENER, PLADESE 2025-2039, table 3.1: PV capex USD 1,017/kW; FOM USD 10,366/MW-yr.",
    "S8": "World Nuclear Association, Mexico country profile (2026): Laguna Verde 1,552 MWe net; no new reactor plans.",
    "S9": "Milenio (R. Pech, 2026): Laguna Verde capacity factor ~88%, licences to 2050 and 2055.",
    "S10": "IPCC AR5 WGIII Annex III lifecycle medians.",
    "S11": "EIA/SENER via Mexico Business News (2026): pipeline imports 6.638 Bcf/d in 2025, ~77% of demand.",
    "S12": "WNA Supply of Uranium: generic 160 tU/GWe-yr at 0.25% tails (Red Book).",
    "S13": "OECD-NEA/IAEA Uranium 2024 (Red Book), Table 1.2a: Mexico 5,100 tU <USD 260/kgU; Mexico did not report in 2026 edition.",
    "S14": "IAEA UThDEPO, Mexico country profile: RAR 2,540 tU, inferred 4,264 tU (1 Jan 2017); 12,700 tU undiscovered; 150,000 tU in Baja California phosphates.",
    "S15": "WNA Thorium (Red Book 2016 table): Mexico not listed.",
    "S16": "IAEA/NEA Uranium 2026: world identified recoverable resources just over 8.1 MtU.",
    "S17": "MIT ARAI-FPP study (DSpace 1721.1/157003): LCOE USD 140-550/MWh, OCC USD 8,800-22,200/kW.",
    "S18": "Stochastic analysis of projected fusion costs (arXiv 2606.26536): mature mean LCOE 110-144 USD/MWh.",
    "S19": "Duke MP (2026): Monte Carlo fusion LCOE median 313 (FOAK) to 45 (NOAK) USD/MWh.",
    "S20": "Valdez-Vazquez et al., RSER 14 (2010) 2147: 75.73 Mt dry, 60.13 Mt primary, 15.60 Mt secondary residues.",
    "S21": "Revista Mexicana de Ciencias Forestales 12(65); Agroproductividad 11(8): Guadua and B. oldhamii in Mexico.",
    "S22": "COFEPRIS licences (Semillas Endemicas Mexicanna; second licence 2026), THC <=1%; no general hemp regulation.",
    "S23": "UNAM Gaceta (2026); SEMAR: 92,782 t collected in Quintana Roo in 2025; Atlantic biomass 38 Mt (Jul 2025).",
    "S24": "INEGI RAIAVL 2024 light-vehicle production.",
    "S25": "SICT/ARTF passenger-rail programme 2025-2030 (Phase 1, 786 km).",
    "S26": "Banco de Mexico FIX exchange rate.",
    "S27": "CNE/PETROIntelligence average retail prices, 23 Nov 2026; IEPS quotas and stimulus.",
    "S28": "Agroproductividad 11(2) 2018: 33.78 million cattle.",
    "S29": "INEGI RDE 35 (2021): enteric 53.44 Mt CO2e, manure 17.12 Mt CO2e (2018).",
    "S30": "Consejo Regulador del Tequila via Lider Empresarial / Forbes Mexico (2026): 583 million L in 2025; 2.1-2.2 Mt agave.",
    "S31": "CRT estimate via Lider Empresarial (Oct 2025): 756,496 t agave bagasse in 2024; 1.4-2.0 kg wet bagasse per L (Rev. Ing. UNAM 23(2) 2022).",
    "S32": "CONADESUCA via Cuenta Publica 2024: 50.98 Mt cane milled per year (2018-2024 average).",
    "S33": "Aguilar-Rivera, Centro Agricola: cane burned before cutting on ~90% of area; J. Mex. Chem. Soc. 68(4) 2024: cane 22% of PM2.5 in Cordoba.",
    "S34": "INEGI Censo Agropecuario 2022 (EAP 2025): Chiapas, Puebla and Veracruz 665,514 t coffee = 90.2% of national.",
    "S35": "SIAP/SADER via The Logistics World (2026): ~29,000 t cacao (Tabasco 67%, Chiapas 33%).",
    "S36": "SIAP via CUCEA-UdeG (2025): oranges 4.94 Mt.",
    "S37": "USDA FAS / SADER Panorama Agroalimentario 2025: avocado ~2.9 Mt (2024).",
    "S38": "Michigan State University Extension: 13.6 lb N, 3.6 lb P2O5, 19.7 lb K2O per dry ton of corn stover.",
    "S39": "Zertuche-Gonzalez et al., Front. Mar. Sci. 9:932534 (2022): native Eisenia arborea mariculture, Baja California.",
    "S40": "Arellano-Carbajal et al., Ciencias Marinas 25(1) (1999): Gracilariopsis lemaneiformis, Gulf of California.",
    "S41": "Freile-Pelegrin and Robledo, J. Appl. Phycol. 9 (1997) 533; Zepeda et al., J. Appl. Phycol. (2024): Gracilaria cornea, Yucatan.",
    "S42": "Lopez Yllescas et al., PLoS ONE (2026): native Eucheumatopsis isiformis cultivation, Yucatan.",
    "S43": "Norris and Bucher, Smithson. Contrib. Bot. 34 (1976): Asparagopsis taxiformis recorded in the Gulf of California.",
    "S44": "SIACON 2023 via CIEMA-Chapingo: dried chile 133,868 t; SIAP (2026): green chile 2.98 Mt in 2025.",
    "S45": "SIAP via Milenio (2025): vanilla 507.87 t.",
    "S46": "COMERCAM Informe Estadistico 2025: 11.36 million L mezcal in 2024, 97% artisanal.",
    "S47": "SADER Panorama Agroalimentario 2025 via El Universal: milk 13,786 million L.",
    "S48": "Cruz et al. (2007) via UNAM ENES Leon thesis: ~12 Mt tortilla/yr; Excelsior: 71% of tortillerias use nixtamal masa.",
    "S49": "Aneberries via Portal Fruticola (Dec 2025): strawberry 405, raspberry 218, blackberry 180, blueberry 90 kt.",
    "S50": "SIAP via FreshPlaza (2025): lime 3,275,291 t in 2024.",
    "S51": "CONAPESCA Anuario 2025 via The Food Tech: farmed shrimp 269,694 t in 2025.",
    "S52": "SEMARNAT (2025) Actualizacion de la Contribucion Determinada a nivel Nacional 3.0 de Mexico (UNFCCC, Nov 2025): "
           "net 364-404 Mt CO2e in 2035 unconditional, 332-363 conditional; net zero by 2050.",
    "S53": "NDC 3.0 summaries (UNDP Climate Promise; ICCT 2026): transport 23% of 2024 emissions; 43.3% clean electricity by 2035.",
    "S54": "ASTM D7566 annexes (HEFA-SPK, ATJ-SPK and others) and ASTM D1655 co-processing allowance of up to 5% bio-feed.",
    "S55": "SHCP Acuerdo 173/2026 (DOF, 21-27 Nov 2026): diesel IEPS stimulus 89.16%, cuota 0.7981 MXN/L, complementary 0.",
}


# ------------------------------------------------------------------------------------------------ MX V2.2 additions
# Agri-food heat by hub site: share of the national in-reach market that each site can reach (built in this order) [A]
AGRIFOOD_SITE_SHARE = [("El Salto (Jalisco)", 0.30), ("Salamanca", 0.20), ("Tula", 0.15), ("Cadereyta", 0.10),
                       ("Tuxpan", 0.10), ("Dos Bocas", 0.08), ("Salina Cruz", 0.07)]
ASP_HEAT = dict(hp_cop=3.0, hp_equipment_usd_mwh=10.0, hub_delivery_usd_mwh=15.0)   # [A] 30-40 C tank heat for Asparagopsis
DEDICATED_NPK_RETURN = 0.45   # [A] share of dedicated-crop N, P, K returned as HTL aqueous phase and char; rest bought
JET_UPGRADE = dict(usd_mwh=10.0, h2_kg_mwh=0.8)   # [A] fractionation, hydro-isomerisation and certification of jet cut
JET_APPROVED = dict(hefa=True, hemp_oil_fuel=True, atj=True, etoh_ldv=True, sarg_beach=False, htl=False, pbtl=False, sarg=False, seaweed=False)  # ASTM D7566 [S54]
COPROCESS_LIMIT = 0.05        # [S54] ASTM D1655 co-processing of bio-oils, share of refinery feed
GRID_CI_2024_T_MWH = 0.438    # [A] order of the national grid emission factor, for the heat-pump sensitivity only
# Solid carbon end-of-life oxidation (share of carbon returned to the air as CO2 within ~30 yr) [A]
CARBON_EOL_OXID = [0.5, 0.3, 0.8, 0.5, 1.0, 0.05, 0.2, 0.0]
SEASON_HOURLY = dict(   # [A] representative-day screen: capacity-factor multipliers by season
    seasons=["winter", "spring", "summer", "autumn"], days=[90, 92, 92, 91],
    pv=[0.85, 1.12, 1.02, 0.95], wind=[1.25, 1.05, 0.70, 0.95], demand=[0.95, 1.02, 1.06, 0.98], hydro=[0.80, 0.75, 1.20, 1.25])


# ------------------------------------------------------------------------------------------------ MX V2.2 additions
# Concentrated solar thermal (CST) heat with thermal storage, sited in Sonora/Chihuahua/Coahuila and the Bajío.
CSP = dict(mid_lcoh=30.0,          # [A] USD/MWh_th, 350-400 C trough/tower with molten-salt storage
           hi_lcoh=45.0,           # [A] USD/MWh_th, >=800 C particle tower with storage; literature 24-140 [S56][S57]
           site_adder=10.0,        # [A] co-location of HTL/pyrolysis plants with the solar field, feed haul
           max_share_mid=0.75, max_share_hi=0.70,   # [A] storage-limited solar fraction of continuous process heat
           ha_per_gwh_th=0.35,     # [A] land per GWh_th/yr (DNI ~2,400 kWh/m2/yr, ~50% optical-thermal efficiency)
           e_heat_storage_adder=20.0)   # [A] USD/MWh_th: electric process heat from variable PV/wind needs thermal storage to run 24 h
CSP_RANGE = dict(hi=(24.0, 140.0), mid=(20.0, 45.0))   # [S56][S57]
# Domestic unconventional gas for pyrolysis (Burgos and Sabinas-Burro-Picachos only; Tampico-Misantla excluded) [S58][S59]
SHALE = dict(price_mmbtu=4.0, delivery_mmbtu=0.5,       # [A] early Mexican shale vs Henry Hub 2020-2026 mean ~3.5 [S60]
             leak=0.023,                                 # [S61] U.S. oil and gas supply-chain methane loss, 2.3% of production
             resource_tcf=141.5, studied_tcf=67.0 + 53.8, tampico_tcf=20.7)   # [S58][S59]
# Beach-cast Sargassum on the Mexican Caribbean (in addition to offshore interception) [S62][S63]
BEACH_SARG = dict(collected_2025_t_wet=92782.0, dm=0.18, cap_mt_dry=0.10,   # [S62]; dm [A]; cap = scaled-up collection [A]
                  wash_usd_t=40.0, avoided_disposal_usd_t=35.0, yield_factor=0.85)   # [A] sand/salt washing; landfill avoided
# Fusion cases (MX V2.2): early plants and mature plants [S64][S19][S65]
FUSION2 = dict(early=(100.0, 145.0), early_central=122.5, early_share=0.10,   # forced share of generation in FUS-E [A]
               mature=(45.0, 80.0), mature_central=65.0, mature_cap=0.30,     # optimistic NOAK targets [A]
               heat_cost_factor=0.40, heat_max_frac=0.5, first_mexico_year=2040)   # blanket heat at LCOE x thermal efficiency [A]
SOURCES.update({
    "S56": "Wang Y et al. (2024) APSRC: optimized 320 MWth CST at 900-1,200 C, LCOH 24-29 USD/MWh_th (Pilbara).",
    "S57": "Ingenhoven P et al. (2023) RSER 185: 1,100 C CST process heat, LCOH 37-39 USD/GJ at 28-53% solar share.",
    "S58": "SENER scientific committee on unconventional gas (2026) via Mexico Business News: 141.5 Tcf prospective; Sabinas-Burro-"
           "Picachos 67, Burgos 53.8, Tampico-Misantla 20.7 Tcf (recommended excluded).",
    "S59": "Pemex (Apr 2026) via El Financiero/Zeta: 141.5 Tcf unconventional, 83 Tcf conventional; fracking start targeted 2027.",
    "S60": "Henry Hub spot averaged ~3.5 USD/MMBtu 2020-2026 (IMCO via El Cronista).",
    "S61": "Alvarez RA et al. (2018) Science 361: 186-188, U.S. oil and gas supply chain methane emissions ~2.3% of gross production.",
    "S62": "SEMAR via Publimetro (Jul 2026): ~92,782 t of Sargassum collected in 2025; plan to scale to 4,000 t/day.",
    "S63": "Excelsior (2026): Cancun alone exceeded 98,000 t collected in 2026.",
    "S64": "IAEA World Fusion Outlook (2025, 2026): 26 planned fusion power plants, targets from early 2030s to 2050s.",
    "S65": "NRC proposed rule 'Regulatory Framework for Fusion Machines' (Fed. Reg. 91: 9476, 26 Feb 2026), byproduct material."})

# MX V2.2 (Dec 2026 addendum): 2026 fuel prices for the unit-cost comparison, and beach clean-up costs for the Sargassum sweet spot
FUEL_PRICES_2026 = dict(jet_2026_usd_bbl=156.0,      # [S66] IATA Dec 2026 outlook, 2026 average (Middle East supply shock)
                        jet_2025_usd_bbl=90.0,       # [S66] IATA, 2025 average
                        saf_2026_usd_t=3090.0,       # [S66] IATA, sustainable aviation fuel 2026 average
                        saf_kg_l=0.80, l_per_bbl=158.987)
CLEANUP = dict(sweep_usd_t_wet=list(range(0, 1001, 20)),   # clean-up value avoided per wet tonne, swept
               transport_only_usd_t_wet=12.0,   # [A] from 1,200 MXN per 9 m3 truckload (2019) at ~0.55 t/m3 [S67]
               qroo_public_2027_mxn=2.6e9,       # [S67] federal budget announced for Sargassum in 2027
               qroo_collected_2026_t_wet=156600.0,   # [S67] Quintana Roo, all collectors, to end-October 2026
               miami_dade_usd_yr=35e6, caribbean_2018_usd=120e6,   # [S68] US EPA summary of clean-up costs
               caribbean_cap_mt_dry=0.50)        # [A] beach-cast Sargassum from the wider Caribbean shipped to a Quintana Roo hub
SOURCES.update({
    "S66": "IATA (Dec 2026) industry outlook via Oilprice/OPIS: jet fuel US$156/bbl 2026 average, US$90/bbl 2025; SAF US$3,090/t 2026.",
    "S67": "Quintana Roo clean-up: 156,600 t collected to Oct 2026 (Por Esto, 28 Oct 2026); 2,600 M MXN federal budget for 2027 "
           "(N+, Dec 2026); truck haulage 1,200 MXN per 9 m3 (El Universal, 2019).",
    "S68": "US EPA, Sargassum inundation events: impacts on the economy (Caribbean clean-up US$120 M in 2018; Miami-Dade US$35 M/yr)."})

# MX V2.2: prospective life-cycle emission factors under three supply-chain (manufacturing) cases, applied to every technology.
# Electricity in g CO2e/kWh_e. 'present' = IPCC AR5 medians [S10] (CSP 27 g/kWh_e, AR5 median); 'deep' = supply chains run on
# low-carbon energy, set inside the 3.5-12 g/kWh range that Pehl et al. (2017, Nature Energy) project for nuclear, wind and solar
# in 2050 under a 2 C scenario [S69]; 'partial' = midpoint [A]. Hydro (reservoir methane) and geothermal (non-condensable gas)
# emissions are not mainly manufacturing and stay at present values [A].
# Heat plants (concentrated solar heat, HTGR hubs) are charged per kWh of THERMAL output = electric factor x 0.40, i.e. the plant's
# life-cycle emissions are allocated by thermal energy between electricity and heat, so nothing is counted twice [A].
# liq_mult scales the conversion-route carbon intensities of liquid fuels (plants, farming and haulage energy) [A].
LCA_CASES = {
    "present": dict(pv=48.0, onw=11.0, osw=12.0, nuclear=12.0, hydro=24.0, geo=38.0, fusion=12.0, storage=5.0, csp_e=27.0, liq_mult=1.0),
    "partial": dict(pv=27.0, onw=7.5, osw=8.5, nuclear=8.0, hydro=24.0, geo=38.0, fusion=8.0, storage=3.5, csp_e=17.5, liq_mult=0.8),
    "deep":    dict(pv=6.0, onw=4.0, osw=5.0, nuclear=4.0, hydro=24.0, geo=38.0, fusion=4.0, storage=2.0, csp_e=8.0, liq_mult=0.6)}
HEAT_PLANT_ETA = 0.40   # [A] thermal-to-electric ratio used to allocate plant life-cycle emissions to heat
SOURCES.update({"S69": "Pehl M et al. (2017) Nature Energy 2: 939-945; 2050 life-cycle emissions of nuclear, wind and solar "
                       "3.5-12 g CO2e/kWh in a climate-protection scenario."})
HTGR_FIRST_MEXICO_YEAR = 2035   # [A] no HTGR licensing framework in Mexico yet; first module assumed in 2035 (transition screen only)

# MX V2.2: desert reclamation screen (Baja California peninsula and coastal Sonora); a screen beside the LP, not inside it
DESAL = dict(
    ro=dict(kwh_e_m3=3.8, non_energy_usd_m3=0.53),          # [S70][S71] SWRO 3.2-4.5 kWh/m3; Moroccan case 0.70 USD/m3 at 3.8 kWh/m3
    med=dict(kwh_th_m3=69.4, kwh_e_m3=1.5, non_energy_usd_m3=0.80),   # [S72] ~250 MJ/m3 thermal; capex above SWRO [A]
    conveyance=dict(usd_m3=0.20, kwh_e_m3=1.0),             # [A] intake, ~100 m lift and ~30 km of pipe to coastal fields
    htgr_reject_heat_cost_frac=0.12,   # [A] raising the condenser to ~70 C for MED costs ~12% of a MWh_e per MWh_th of heat
    reclaim_block_ha=100000.0)         # [A] reporting block for a reclaimed coastal-desert area
# (crop, revenue USD/ha/yr, non-water cost USD/ha/yr, drip water m3/ha/yr) [A], typical northwestern-Mexico values, order of magnitude
CROPS_DESERT = [("Berries (macrotunnel, drip)", 60000.0, 40000.0, 6500.0), ("Fresh tomato (shade house, drip)", 30000.0, 20000.0, 7000.0),
                ("Asparagus (drip)", 15000.0, 8000.0, 9000.0), ("Wheat (irrigated)", 1800.0, 1200.0, 6500.0),
                ("Maize grain (irrigated)", 2200.0, 1500.0, 8000.0), ("Bamboo or energy grass for HTL", 900.0, 500.0, 10000.0)]
SOIL_AMEND = dict(htl_char_t_ha=30.0,      # [S74] biochar effects in coarse soils at 30-70 t/ha; desert soil threshold ~79 t/ha
                  pyro_carbon_t_ha=50.0,   # [A] storage rate; methane-pyrolysis carbon had no water-retention effect in sandy soil [S73]
                  spread_usd_t=25.0)       # [A] haulage and incorporation
SOURCES.update({
    "S70": "Rao P et al. (LBNL): installed seawater RO uses 3.2-4.5 kWh/m3.",
    "S71": "Aalborg University open-access study (2025): conventional SWRO 0.70 USD/m3 at 3.8 kWh_e/m3 (Moroccan case).",
    "S72": "IEA (2025) 'Wired for water': thermal desalination uses about 250 MJ/m3, up to ten times reverse osmosis.",
    "S73": "Saki et al. (2025) EGUsphere-2025-3866: solid carbon from catalytic methane pyrolysis had almost no effect on soil biology "
           "or plant-available water; plasmalysis carbon raised retention in silty loam but not in sandy soil.",
    "S74": "Ibrahimi & Alghamdi (2022) meta-analysis: biochar raised available water capacity of sandy soils by 28.5% on average; "
           "University of Arizona mesocosm: >=79.4 t/ha needed in an alkaline desert soil.",
    "S75": "San Quintin, Baja California: farmed area fell from 28,000 ha (1985) to 7,889 ha (2015) for lack of water; first seawater "
           "desalination plant for agriculture (BerryMex). SIAP: Sonora has 19,741 ha of asparagus."})

# MX V2.2 (20 Dec 2026): Sargassum supply and clean-up cost, updated
SARG_2026 = dict(collected_t_wet=156631.0, offshore_t_wet=25751.0, navy_t_wet=72000.0,     # [S76] SEMA, season to Nov 2026
                 collected_2025_sema_t_wet=85000.0,                                          # [S76] SEMA 2025 (Semar reported 92,782 [S62])
                 cleanup_cost_2026_mxn=4.3e9,                                                # [S76] hoteliers + three levels of government
                 hotel_usd_m3=(19.0, 85.0), hotel_m3_per_km=(10105.0, 40932.0),             # [S77] Rodriguez-Martinez et al. 2023
                 bulk_t_m3=0.5,                                                               # [A] wet beach-cast bulk density
                 worst_day_t=9000.0, collect_capacity_t_day=1200.0,                          # [S78]
                 gulf_floating_mt_jun2026=5.0, atlantic_floating_mt_jun2026=34.0)            # [S78] USF Optical Oceanography Lab
CLEANUP["sweep_max_usd_t_wet"] = 2000
SOURCES.update({
    "S76": "Mexico News Daily (9 Nov 2026), SEMA Quintana Roo: 156,631 t collected in 2026 (85,000 t in 2025); 16.4% offshore "
           "(25,751 t); Navy 72,000 t; clean-up cost about 4.3 billion pesos (US$231 million).",
    "S77": "Rodriguez-Martinez RE, Torres-Conde EG, Jordan-Dahlgren E (2023) Pelagic Sargassum cleanup cost in Mexico. Ocean & Coastal "
           "Management 237: 106542 (10,105-40,932 m3/km/yr; US$19-85/m3).",
    "S78": "PBS NewsHour (2026), USF Optical Oceanography Lab: Gulf of Mexico 5 Mt (June 2026); Atlantic belt 34 Mt (June) and 27 Mt "
           "(July); up to 9,000 t/day reach the Mexican Caribbean on the worst days, against ~1,200 t/day collection capacity."})

# ------------------------------------------------------------------------------------------------ MX V2.2 (second referee report)
# BNE 2023 Table 3.18 (via the referee report; sums exactly to the Table 3.17 residual of 55.41 PJ): rail 26.12, domestic maritime
# 23.64, electric transport 5.65 PJ. Electric transport (metro, light rail, trolleybus) is already electric in every case and is
# left out of both the alternatives and the petroleum counterfactual. Maritime fuel oil share 16.7% [S79].
BASE.update(rail_pj=26.12, marine_pj=23.64, electric_transport_pj=5.65, marine_fueloil_share=0.167)
# Liquid-fuel life-cycle emissions split into components, with per-case multipliers [A]; shares of the present route intensity.
LIQ_COMPONENTS = {   # component: (share, partial multiplier, deep multiplier)
    "fertilizer_production": (0.12, 0.75, 0.50),        # ammonia partly from low-carbon hydrogen in the deep case
    "field_n2o": (0.18, 1.00, 1.00),                    # soil nitrous oxide does not fall with clean electricity
    "harvest_haulage": (0.20, 0.80, 0.60),              # partly electrified machinery and trucks
    "process_energy": (0.30, 0.65, 0.30),               # plant electricity and heat
    "facility_manufacturing": (0.10, 0.80, 0.60),       # steel and cement in conversion plants (cement process CO2 stays)
    "land_use_change": (0.10, 1.00, 1.00)}              # unchanged
for _c, _i in (("present", None), ("partial", 1), ("deep", 2)):
    LCA_CASES[_c]["liq_mult"] = 1.0 if _i is None else sum(v[0] * v[_i] for v in LIQ_COMPONENTS.values())
FUSION_LCA_NOTE = "fusion factor is a hypothetical proxy equal to nuclear fission; no IPCC estimate exists"
# Delivered diesel: primary logistics plus station margin (pesos per litre)
DIESEL_DELIVERY = dict(logistics=(0.5, 0.75, 1.0),          # [A] plant to terminal and terminal to station
                       station_margin=(1.50, 2.78, 4.69))   # [S80] Onexpo average June and Dec 2026; Profeco high example
SARG_COSTS = dict(caribbean_shipping_usd_t_wet=30.0)       # [A] barge or coaster to a Quintana Roo processor
SOURCES.update({
    "S79": "SENER, Balance Nacional de Energia 2023, Table 3.18 (as reported by the referee): maritime 23.64, rail 26.12, electric "
           "transport 5.65 PJ; fuel oil about 16.7% of maritime.",
    "S80": "Onexpo Nacional via Expansion (23 Jun and 9 Dec 2026): average diesel operating margin 1.50 and 2.78 pesos/L; Profeco "
           "example 4.69 pesos/L (Expansion, 19 Oct 2026); diesel IEPS stimulus 100% (7.36 pesos/L) plus 2.35 complementary; retail cap "
           "27 pesos/L under the 2026 stabilization agreement."})

# ------------------------------------------------------------------------------------------------ MX V2.3 (2010-2025 weather)
# Capacity factors from 16 years of hourly reanalysis (ERA5 [S83], checked with NASA POWER [S84] and NOAA stations [S85]),
# converted with pvlib [S86] and a calibrated wind model (mx3_weather.py, mx3_calibrate.py, mx3_profiles.py).
import json as _json
from pathlib import Path as _Path
_REN = _json.loads((_Path(__file__).resolve().parent / "mx31_renewables.json").read_text())
CF_V22 = dict(cf_pv=ELEC["cf_pv"], cf_onw=ELEC["cf_onw"], cf_fixed=ELEC["cf_fixed"], cf_float=ELEC["cf_float"])   # V2.2 assumptions
ELEC.update(cf_pv=_REN["cf_mean"]["pv"], cf_onw=_REN["cf_mean"]["onw"], cf_fixed=_REN["cf_mean"]["osw_fixed"],
            cf_float=_REN["cf_mean"]["osw_float"])
WEATHER = dict(years=(min(_REN["years"]), max(_REN["years"])), hours=_REN["hours"], cf_min_year=_REN["cf_min_year"],
               cf_max_year=_REN["cf_max_year"], onw_uncalibrated=_REN["onw_uncalibrated"], dni_kwh_m2_yr=_REN["csp_dni_kwh_m2_yr"],
               dni_assumed_v22=2400.0)
CSP["ha_per_gwh_th"] *= WEATHER["dni_assumed_v22"] / WEATHER["dni_kwh_m2_yr"]   # land scales with the measured direct sunlight
SOURCES.update({
    "S81": "Expansion (11 Nov 2025): wind generation 19.9 million MWh in 2024, 5.68% of national output.",
    "S82": "Expansion (15 Dec 2025): Oaxaca 2,758 MW and Tamaulipas 1,715 MW of wind; AMDEE: 7,413-7,782 MW nationally.",
    "S83": "Hersbach et al. (2020) The ERA5 global reanalysis, Q. J. R. Meteorol. Soc. 146:1999-2049; hourly 2010-2025 at 32 "
           "Mexican sites via Open-Meteo and Earthmover (user-supplied archive weather_data.zip).",
    "S84": "NASA POWER hourly irradiance, 9 northern sites, 2010-2025 (same archive).",
    "S85": "NOAA Global Historical Climatology Network hourly (GHCNh) station observations, 2010-2025 (same archive).",
    "S86": "Holmgren, Hansen and Mikofski (2018) pvlib python, J. Open Source Softw. 3:884."})

# ------------------------------------------------------------------------------------------------ MX V2.4 (waste-heat cascade, hydrogen closure)
# Low-temperature heat from every plant is cascaded: crop and seaweed dryers (60-80 C) -> covered shrimp and fish tanks (29 and
# 24 C) -> Asparagopsis tanks (22-26 C). Tank heat needs come from 2010-2025 ERA5 weather at the cascade sites (mx4_sitetemps.py).
import csv as _csv
SITE_HEAT = {r["site"]: r for r in _csv.DictReader(open(_Path(__file__).resolve().parent / "mx31_site_heating.csv"))}
CASCADE = dict(
    # heat sources (fraction of input recoverable as 55-90 C water)
    ely_heat_frac=0.15, ely_supply_c=60.0,        # [S94] PEM waste heat 57-62 C; system efficiency +14-15 points when used
    pyro_reject_frac=0.10, htl_reject_frac=0.10,   # [A] product and reactor cooling not integrated in the plant
    htse_heat_frac=0.10,                           # [A] steam electrolysis: stack and product cooling not used for preheat
    plant_supply_c=80.0, hub_supply_c=70.0,        # [A] supply temperatures of plant and HTGR-hub reject heat
    condenser_c=33.0, condenser_frac=0.30,         # [A] steam-cycle condensers (Laguna Verde, geothermal, fusion); share usable
    # temperature ladder of the cascade loop (return temperatures after each use)
    t_dryer_out=45.0, t_aqua_out=32.0, t_asp_out=26.0,
    # sites: new electrolysers, pyrolysis and HTL plants are placed at the seven industrial hub sites [A]
    loop_loss=0.10, delivery_usd_mwh=6.0, hx_usd_mwh=4.0,   # [A] pipework and heat exchangers, annualized per MWh delivered
    gas_dryer_eff=0.80, gas_usd_mwh=30.0,           # [A] direct-fired gas dryer; delivered gas price (FUELS["gas"])
)
AQUA = dict(
    shrimp_cap_share=0.25,                          # decision: up to 25% of national farmed shrimp (S51: 269,694 t in 2025)
    fish_t=20_000.0,                                # decision: one high-value marine fish (totoaba or yellowtail), coastal sites
    shrimp_kg_m2_yr=20.0,                           # [A] ~3 crops of 6.9 kg/m2 (record super-intensive raceway, 69 t/ha)
    fish_kg_m2_yr=100.0,                            # [A] 1.5 m deep RAS tanks, ~70 kg/m3 annual production
    shrimp_price_mxn_kg=70.0, shrimp_cost_mxn_kg=65.0,   # [S97] 2026 farm-gate 50-60 (spring) to 145 (early 2026); cost ~65
    fish_price_mxn_kg=280.0,                        # [S96] farmed totoaba meat in Mexico; yellowtail ~US$14/kg [S98]
    fish_price_low_share=0.5,                       # [A] price if 20,000 t (40 x today's totoaba output) saturates the market
)
ASP = dict(
    dose_dm=dict(feedlot=0.0025, dairy=0.005, grazing=0.0025),   # [S87][S89][S90]
    cut_central=dict(feedlot=0.50, dairy=0.45, grazing=0.35),    # [S87] 50.6% at 0.25% OM over 21 wk; [S88][S89] 26-65%; [S90] 37.7%
    cut_low=dict(feedlot=0.28, dairy=0.20, grazing=0.15),        # [S99] 28% over 300 d; [S89] effect lost after 2 periods; [S90] wk 10
    retention_central=0.8, retention_low=0.6,                    # [A] share of the trial effect kept on farms
    kg_dw_m2_day=0.010,                                          # [A] tank productivity of the tetrasporophyte (10 g DW/m2/d)
    water_t_per_t_dw=5.0, dryer_mwh_per_t_water=1.1,             # [A] after spin dewatering; 0.67 MWh latent / 0.6 dryer efficiency
    dryer_air_c=40.0, bromoform_keep_warm_dry=0.85,              # [S92][S93] freeze-drying keeps most; warm-air drying below 40 C
    freeze_dry_kwh_per_t_water=1500.0,                           # [A] electric freeze drying, for comparison
    tank_heat_v23_mwh_t=25.0,                                    # V2.3 assumption, replaced by the weather-based value
)
H2STORE = dict(usd_per_kg_cap_yr=0.8 * 4, compress_kwh_kg=2.2, turbine_eff=0.55)   # [S95] LCOS 0.8 USD/kg at ~4 cycles/yr
SOURCES.update({
    "S87": "Roque et al. (2021) PLoS ONE 16:e0247820, doi:10.1371/journal.pone.0247820: beef steers, 0.25% and 0.5% of OM intake; "
           "CH4 production -50.6% and -74.9% over 21 weeks with no loss of efficacy; up to -80% on the finishing diet.",
    "S88": "Roque et al. (2019) J. Clean. Prod. 234:132-138, doi:10.1016/j.jclepro.2019.06.193: dairy cows, A. armata 0.5% and 1% of "
           "OM; CH4 production -26.4% and -67.2%; intake fell 10.8% and 38%.",
    "S89": "Stefenoni et al. (2021) J. Dairy Sci. 104:4157-4173, doi:10.3168/jds.2020-19686: dairy cows, A. taxiformis 0.5% of DM; "
           "CH4 -65% in periods 1-2, no effect in periods 3-4; intake and milk yield fell.",
    "S90": "Meo-Filho et al. (2024) PNAS 121:e2410863121, doi:10.1073/pnas.2410863121: grazing steers, pellets via GreenFeed, "
           "193 mg bromoform/d; CH4 -37.7% (optimal and decreasing phases); effect tracked intake.",
    "S91": "Resetarits, Dishon and Agarwal (2024) J. Phycol. 60:1567-1584, doi:10.1111/jpy.13526: A. taxiformis optimum 22-26 C, "
           "stress below 15 C and above 26 C.",
    "S92": "Vucko et al. (2017) J. Appl. Phycol. 29:1577-1586, doi:10.1007/s10811-016-1004-3: frozen then freeze-dried biomass most "
           "effective; unrinsed kiln-dried or dehydrated next.",
    "S93": "Tan et al. (2023) J. Appl. Phycol. 35:291-299, doi:10.1007/s10811-022-02876-y: freeze-dried bromoform fell 74% at 40 C, 53% at 25 C, "
           "6% at 4 C over 24 weeks; oil extracts more stable.",
    "S94": "van der Roest et al. (2023) Int. J. Hydrogen Energy 48:27872-27891, doi:10.1016/j.ijhydene.2023.03.374: 2.5 MW PEM "
           "electrolyser, waste heat 57-62 C, system efficiency +14-15 points when the heat is used.",
    "S95": "Talukdar et al. (2024) iScience 27:108771, doi:10.1016/j.isci.2023.108771: salt-cavern levelized storage cost ~0.8 "
           "USD/kg H2 at ~4 cycles a year, 20% cushion gas, 2.2 kWh/kg compression.",
    "S96": "Mexico News Daily: farmed totoaba meat ~280 pesos/kg in Mexico; Earth Ocean Farms ~250 t/yr; national ~500 t/yr "
           "(The Fish Site).",
    "S97": "El Imparcial (2 Jun and 14 Jul 2026): Sinaloa farm-gate shrimp 50-60 pesos/kg vs 115 a year earlier; cost ~65 pesos/kg.",
    "S98": "Seafood Watch (2020) report 657 and Omega Azul (2023, ~US$3.7 M on 260-270 t): Mexican yellowtail farmed in net pens.",
    "S99": "University of Queensland (11 Jul 2023): 300-day Wagyu feedlot trial, 28% enteric methane abatement (industry trial).",
})

# ------------------------------------------------------------------------------------------------ MX V2.5 (regional nutrient loop)
# HTL plants sit at the seven hub sites (CASCADE note), so residue nutrients leave their fields. V2.5 tracks them by region,
# concentrates the HTL aqueous phase with waste heat (multi-effect evaporation) or electricity (vapour recompression), and
# hauls the concentrate and char back, or buys fertilizer instead, whichever costs less in each region.
NUTRIENT_LOOP = dict(
    ap_t_per_t=4.5,               # [A] HTL aqueous phase per t dry feed (slurry at ~15% solids, water recycled once)
    ap_dissolved_frac=0.03,       # [A] dissolved solids (organics + salts) in the aqueous phase
    conc_solids=0.25,             # [A] concentrate leaves the evaporator as a pumpable slurry at 25% solids
    split_aq=(0.50, 0.10, 0.65),  # [S100][S101][A] share of feed N, P, K that ends in the aqueous phase
    split_char=(0.10, 0.70, 0.05),  # [S100][A] share in the char / solid residue (P goes with Ca, Mg, metals); sums = NPK_RECOVERY htl
    n_keep_acid=0.95, n_keep_plain=0.70,   # [S102][S105] evaporation strips up to 30% of N unless acidified to pH < 6
    acid_kg_per_t_ap=5.0, acid_usd_t=120.0,   # [A] sulfuric acid dose and delivered price (adds sulfate, a nutrient)
    latent_mwh_t=0.63, med_effects=4, med_preheat=1.10,   # [S103] steam per t evaporated ~1/n for n effects
    med_el_kwh_t=3.0, mvr_kwh_t=30.0,   # [A] pumps and vacuum for MED; electric vapour recompression as the backup
    med_top_c=70.0, med_condenser_c=40.0, med_condenser_return=0.90,   # [S104] MED on 70-80 C waste heat; last-effect heat reused
    treat_usd_m3=2.0,             # [A] treatment of high-strength aqueous phase avoided when its water is evaporated and reused
    condensate_usd_m3=0.5,        # [A] value of the clean condensate as HTL process water
    load_usd_t=4.0, rail_usd_tkm=0.03, truck_usd_tkm=0.09, last_mile_km=40.0,   # [A] electrified rail trunk, truck to fields
    spread_slurry_usd_t=4.0, spread_char_usd_t=6.0,   # [A] field application
    char_moisture=0.10, soil_carbon_upkeep_usd_t=4.0,  # [A] residue-removal soil-carbon allowance kept from V2.4's adder
    elec_usd_mwh=65.0,            # [A] delivered electricity for the option choice (V2.4 delivered price ~65.6 USD/MWh)
    marine_km=200.0,              # [A] coastal hub to the nearest farm region, for seaweed concentrate and char
    p_scarcity_mult=3.0, k_scarcity_mult=2.0,   # [A] phosphate and potash price shock sensitivity
    old_field_adder=(12.0, 14.0), # V2.4 adder in crop-residue tiers 1-2 (nutrient replacement + soil carbon), replaced here
)
# land tiers taken from fields or forests (replacement owed); the rest are processing residues already off the field
FIELD_TIERS = (0, 1, 4, 6, 13, 14, 15)
# (region, states, share of field-residue nutrients, HTL hub, rail km to the hub) [S106][A]
NUTRIENT_REGIONS = [
    ("Northwest", "Sinaloa, Sonora, Baja California, Nayarit", 0.24, "El Salto (Jalisco)", 700.0),
    ("Bajio-West", "Jalisco, Guanajuato, Michoacan, Queretaro, Aguascalientes", 0.27, "El Salto / Salamanca", 130.0),
    ("Centre", "Mexico State, Puebla, Hidalgo, Tlaxcala, Morelos", 0.12, "Tula", 110.0),
    ("North-Northeast", "Tamaulipas, Chihuahua, Nuevo Leon, Coahuila, Zacatecas, Durango, SLP", 0.17, "Cadereyta", 420.0),
    ("Gulf-Yucatan", "Veracruz, Tabasco, Campeche, Yucatan, Quintana Roo", 0.12, "Tuxpan / Dos Bocas", 160.0),
    ("South", "Chiapas, Oaxaca, Guerrero", 0.08, "Salina Cruz", 260.0),
]
SOURCES.update({
    "S100": "Stablein MJ, Aierzhati A, Watson J, Si B, Zhang Y (2020), HTL of food wastes (NSF PAR 10249331): HTL yields a metal- "
            "and phosphorus-rich solid phase and a nutrient-rich, toxic aqueous phase.",
    "S101": "Leeds (White Rose eprint 93010): hydrothermal processing of manure, microalgae and digestate; N in the aqueous phase as "
            "organic-N and NH3-N; P extraction depends strongly on conditions.",
    "S102": "Aalborg University PhD thesis (continuous HTL, aqueous-phase recirculation): evaporating the aqueous phase removed "
            "up to 30 wt% of total nitrogen.",
    "S103": "GEA evaporation technology: steam per t evaporated 1, 0.5, 0.33, 0.25 for 1-4 effects; MVR recycles all vapour.",
    "S104": "TU Delft repository: 2-effect MED pilot (Lampedusa) run entirely on 70-80 C diesel-engine waste heat.",
    "S105": "Acidified digestate dried kept 1.3-1.5x more total N (J. Environ. Manage. 2023, 336:117664); alum or H2SO4 retain "
            "ammonium during thermal drying (Liu, Jensen, Muller-Stover 2021, Nitrogen 2:19).",
    "S106": "INIFAP Rev. Mex. Cienc. Agric.: Sinaloa >6.6 Mt maize in 2023, 24.2% of national production; SIAP via CEIEG Sinaloa.",
})

# ------------------------------------------------------------------------------------------------ MX V2.6-V2.7 (nine national models, health)
# Published results of the eight companion national models (same author group and method family), each on its own cost basis.
# low = 2025 petroleum prices; high = 2026 (or the study's higher-price) petroleum. sys / pet in the model's own currency, bn a year.
# tech: "learning" = 2050 target costs, "reference" = reference technology costs. own = incremental vehicle ownership in the cost.
COMPANION_COMMITS = {'bily_us': 'e4507261', 'bily_cn': 'c16dde60', 'bily_ru': 'a824947f', 'bily_ca': '0abfabba', 'bily_es': 'f2a81f21', 'bily_uk': '70831fe8', 'bily_fr': '5a3ef9ed', 'bily_au': 'be689785'}   # MX V3.0: git commit of each public companion repository on 28 Dec 2026. The U.S. reference result is V9.18 (68e89a5b); V9.19 overlays it and adds the target-cost case
CROSS_COUNTRY = [
    dict(country="United States", model="V9.18", ref="bily_us", cur="US$", sys=667.1, pet_low=676.3, pet_high=1007.7, tech="reference", own=True,
         note="saves US$9.2 bn at late-2025 prices and US$340.6 bn in the higher-price scenario"),
    dict(country="United States", model="V9.19, target costs", ref="bily_us", cur="US$", sys=445.45, pet_low=676.3, pet_high=None, tech="learning", own=True,
         note="upper case: 75% progress to lower-cost endpoints saves US$231 bn at late-2025 prices", second=True),
    dict(country="China", model="CN v1.7", ref="bily_cn", cur="US$", sys=322.28, pet_low=400.20, pet_high=547.03, tech="reference", own=True,
         note="conservative resource case saves 2.7%"),
    dict(country="Russia", model="V17", ref="bily_ru", cur="US$", sys=82.8, pet_low=62.6, pet_high=None, tech="reference", own=True,
         note="owner-inclusive solution US$20.2 bn dearer; percentage uses the repository's petroleum reference (US$62.6 bn)"),
    dict(country="Canada", model="V7", ref="bily_ca", cur="CAD ", sys=87.23, pet_low=84.21, pet_high=144.06, tech="learning", own=True,
         note="with HTGR extension; the fully renewable winter-inclusive system costs CAD 90.51 bn (+7.5% / -37.2%)"),
    dict(country="Australia", model="Dec 2026", ref="bily_au", cur="A$", sys=80.0, pet_low=64.7, pet_high=87.0, tech="learning", own=True,
         note="hourly verified; 27% cheaper at October-2026 prices (A$109.5 bn); median of draws A$89.8 bn"),
    dict(country="Spain", model="V24.0", ref="bily_es", cur="EUR ", sys=54.18, pet_low=39.86, pet_high=60.27, tech="learning", own=True,
         note="optimistic design; high basis is the September-2026 road-price peak"),
    dict(country="United Kingdom", model="v1.0.0", ref="bily_uk", cur="GBP ", sys=56.2, pet_low=37.0, pet_high=64.5, tech="learning", own=True,
         note="keeps half of jet fuel fossil; fully renewable aviation GBP 89.5 bn; median of draws GBP 68.4 bn"),
    dict(country="France", model="Nov 2026", ref="bily_fr", cur="EUR ", sys=None, pet_low=None, pet_high=None, tech="learning", own=None,
         note="no whole-system total: heavy trucks EUR 11.1 bn against EUR 14.4 bn for diesel trucks (-23%)"),
]
# Mexican petroleum at average-2025 prices, for the comparison only [S111-S113]. MX V2.8: means of Pemex's 12 monthly retail prices, and
# the excise actually charged: the full 2025 quota less the weekly stimulus published in the DOF, averaged over 365 days.
IEPS_STIMULUS_2025 = [   # (days, regular gasoline, diesel) pesos per litre [S112]
    (10, 6.4555 - 6.2252, 0.0259), (7, 0.9298, 0.9163), (7, 1.3756, 1.9039), (7, 1.2463, 2.0690), (7, 0.8485, 1.1860), (7, 0.9421, 1.0936),
    (7, 1.0924, 1.2340), (7, 0.9064, 1.0062), (7, 0.4618, 0.6872), (7, 0.2069, 0.2746), (14, 0.0, 0.0), (7, 0.0359 * 6.4555, 0.0),
    (7, 0.7143, 0.0197)]   # 5-11 April; none from 12 April
_st = [sum(w[0] * w[n] for w in IEPS_STIMULUS_2025) / 365.0 for n in (1, 2)]
RETAIL_2025 = dict(magna_mxn_l=23.70, diesel_mxn_l=26.19, ieps_magna=6.4555 - _st[0], ieps_diesel_effective=7.0946 - _st[1],
                   vat=0.16, fx=19.3, jet_usd_l=90.0 / 158.987, other_scale=0.70)   # other_scale [A]: fuel oil and LPG against Nov 2026
SOURCES.update({
    "S111": "Pemex, Indicadores Petroleros, public prices of petroleum products: means of 12 monthly observations of 2025, regular 23.70 "
            "and diesel 26.19 pesos/L as computed by the referee; January 24.27/26.13, February 24.15/26.13, March 23.67/26.09 and "
            "December 23.61/26.42 checked against the published table.",
    "S112": "SHCP Acuerdos, DOF, January-April 2025 (weekly stimulus amounts); full 2025 quotas 6.4555 (regular) and 7.0946 (diesel) "
            "pesos/L; ten weeks to 14 March, two more from 29 March to 11 April, none afterwards (Milenio, Dec 2025).",
    "S113": "CEFP (12 Dec 2025), Banxico FIX average for 2025 to date 19.3 pesos per US dollar."})
# MX V2.7: life-cycle emissions of what the hourly dispatch adds [A] unless sourced; (present, partial, deep) supply chains
FIRM_LCA = dict(batt_kg_kwh=(75.0, 50.0, 25.0),        # [S114] 61-106 kg CO2e per kWh of cells for present production
                turbine_kg_kw=(100.0, 80.0, 60.0),     # [A] plant materials of open-cycle turbines
                cavern_kg_kg=(5.0, 4.0, 3.0), cavern_life=30,   # [A] leaching, wells, compressors and cushion gas per kg of working capacity
                fert_kg_kg=dict(n=(3.5, 2.6, 1.75), p=(2.5, 1.9, 1.25), k=(0.7, 0.5, 0.35)),   # [A] per kg of N, P, K bought
                rail_kg_tkm=(0.02, 0.015, 0.01),       # [A] slurry and char haulage
                ely_kg_kw=(100.0, 80.0, 60.0), ely_cf=0.60, ely_life=20,     # [A] MX V2.8: electrolysers, main and dedicated, per kW of input
                pyro_kg_kw=(100.0, 80.0, 60.0), pyro_cf=0.93, pyro_life=25)  # [A] MX V2.8: pyrolysis plants, per kW of hydrogen
# MX V2.8: boundary of liquid-fuel emissions. The LP already supplies (and charges) the electricity, heat and hydrogen of these routes, so
# the process-energy component of their route intensity is left out; ethanol routes keep it (their steam and power are not in the LP).
LIQ_EXPLICIT_ENERGY = ("htl", "pbtl", "hefa", "hemp_oil_fuel", "sarg", "sarg_beach", "seaweed")
for _c, _i in (("present", None), ("partial", 1), ("deep", 2)):
    LCA_CASES[_c]["liq_mult_net"] = sum(v[0] * (1.0 if _i is None else v[_i]) for n, v in LIQ_COMPONENTS.items() if n != "process_energy")
SOURCES["S114"] = ("Emilsson E, Dahllof L (2019) Lithium-ion vehicle battery production, IVL report C444: 61-106 kg CO2e per kWh.")
# Mexico public finance, 2026 [S107-S110]
HEALTH = dict(health_function_2026_mxn_bn=996.528, health_share_gdp=0.026, who_target_share_gdp=0.06,
              ieps_fuels_2026_mxn_bn=473.279, sus_start="1 January 2027")
SHALE.update(years_note="studied basins (Burgos, Sabinas-Burro-Picachos) at the gas models' draw")
SOURCES.update({
    "S107": "CIEP (7 Oct 2025) Gasto en salud para 2026: public health function 996,528 million pesos, 2.6% of GDP; WHO guide 6%.",
    "S108": "Ley de Ingresos de la Federacion 2026 (DOF 7 Nov 2025), art. 1: IEPS on motor fuels 473,279.1 million pesos.",
    "S109": "Diario Oficial de la Federacion (17 Apr 2026): Decreto por el que se crea el Servicio Universal de Salud del Gobierno "
            "de Mexico; operation begins 1 January 2027 under lineamientos published 11 Dec 2026 (Infobae, 23 Dec 2026).",
    "S110": "El Imparcial / Expansión (Aug 2026): voluntary caps keep regular gasoline below 24 and diesel below 27 pesos per litre.",
})

# ------------------------------------------------------------------------------------------------ MX V3.0: battery-car prices
# What a battery car costs to own against a petrol car, built from prices instead of assumed. All prices are list prices of entry versions.
CNY_USD = 6.66            # 65,900 yuan = US$9,900 [S115]
VEHICLE_PRICE = dict(
    segments=dict(
        small=dict(bev="BYD Seagull / Dolphin Mini (30 kWh)", china_cny=65900.0, mexico_mxn=399800.0,            # [S115][S116]
                   petrol={"Nissan March": 295990.0, "Hyundai Grand i10": 290400.0}),                             # [S117]
        small_suv=dict(bev="BYD Yuan Up / Yuan Pro (45 kWh)", china_cny=81800.0, mexico_mxn=579800.0,             # [S118]
                       petrol={"Nissan Kicks": 562990.0, "Chevrolet Groove": 427800.0})),                         # [S118]
    vat_china=0.13, vat_mexico=0.16, duty_2026=0.50,                                                              # [S119]
    ship_usd=1500.0, margin=0.10,          # [A] freight, insurance and homologation; extra importer margin on a duty-free car
    local_cost_ratio=1.20,                 # [A] factory cost in Mexico against China, for a car built in Mexico
    life_yr=15, rate=0.07, km_yr=12000.0,  # [A]
    maint_saving_usd_km=(10.1 - 6.1) / 100 / 1.609344, maint_mexico=0.5)   # [S120]; [A] Mexican workshop costs at half the U.S. level
MX_AUTO = dict(production_2025=3_953_494, sales_2025=1_500_000)            # [S121]; sales "more than 1.5 million"
SOURCES.update({
    "S115": "Electrek (20 Oct 2026): second-generation BYD Seagull in China from 65,900 yuan (about US$9,900) before the trade-in offer.",
    "S116": "BYD Mexico configurator via bydtoday.com (3 Nov 2026) and autocifras.com (Nov 2026): Dolphin Mini 399,800 pesos (300 km).",
    "S117": "todosobreautos.com, manufacturers' list prices checked Oct-Nov 2026: Nissan March 295,990; Hyundai Grand i10 290,400 pesos.",
    "S118": "Yuan Up 401-km version 81,800 yuan (Gumtree/CnEVPost, Sep 2026); Yuan Pro EV 579,800 pesos (BYD dealer, Oct 2026); Nissan "
            "Kicks 562,990 and Chevrolet Groove 427,800 pesos (list, Nov-Dec 2026).",
    "S119": "Decree of 29 Dec 2025, Diario Oficial de la Federacion: 50% duty on new electric cars (8703.80.01) from countries without a "
            "trade agreement, from 1 Jan 2026 (20% before).",
    "S120": "Burnham A et al. (2021) ANL/ESD-21/4: scheduled maintenance 6.1 US cents per mile for battery and 10.1 for petrol cars.",
    "S121": "INEGI RAIAVL, Jan-Dec 2025: 3,953,494 light vehicles made; more than 1.5 million sold in Mexico.",
    "S122": "IEA, Global EV Outlook 2026: battery cars in Mexico almost at price parity with petrol cars in 2025, before the 50% duty; "
            "Chinese models about 10% cheaper than the average petrol car; 70% of battery cars sold in China cheaper than petrol equivalents."})
