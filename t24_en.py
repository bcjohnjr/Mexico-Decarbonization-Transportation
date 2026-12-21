"""MX V2.4 Nature Energy Article (English). Citations are [@key] and become numbered superscripts in order of first use.
Every result is formatted from model outputs (n24.load())."""
from refs24 import REF, Citer, strip

TITLE = ("Prospective life-cycle emissions and costs of renewable, fission and fusion pathways for petroleum-free transport in Mexico")


def abstract(N):
    return (f"Mexico must replace petroleum in transport while deciding on shale gas, new nuclear plants and its 2035 pledge. With "
            f"an open least-cost model of Mexico's 2050 transport energy system, run on 16 years of hourly reanalysis weather "
            f"and calibrated against the national wind fleet, we compare a fully renewable system, renewables with electrolysis "
            f"alongside Laguna Verde, solar or high-temperature reactor heat with pyrolysis of domestic gas, and fusion. Dispatched "
            f"hour by hour over 2010-2025, with backup hydrogen produced and stored in salt caverns, all cost "
            f"US${N['ccost_min']}-{N['ccost_max']} billion a year, against US${N['pet_low']}-{N['pet_high']} billion for petroleum. "
            f"The gas pathways are about US${N['gas_vs_ren']} billion cheaper but keep fossil gas. With low-carbon supply chains the "
            f"models emit {N['cdeep_min']}-{N['cdeep_max']} Mt CO2e a year, against {N['pet_em']} Mt for petroleum. Their waste heat "
            f"can dry a methane-cutting seaweed feed for cattle, avoiding a further {N['ent_l']}-{N['ent_c']} Mt CO2e.")


def main(N):
    B = []
    h = lambda t: B.append(("h2", t)); p = lambda t: B.append(("p", t)); f = lambda png, cap: B.append(("fig", png, cap))
    t = lambda: B.append(("table",))
    shale_share = 100 * float(N["sdg_bcfd"]) / 1.159
    p(f"Transport consumed 2,567.72 PJ in 2023, 48.8% of Mexico's final energy [@sener25a], and road transport alone emitted 23.7% "
      f"of national greenhouse gases [@inecc]. Diesel is {N['d_share']}% of what Mexico would spend on transport petroleum in 2050 on "
      f"current trends. The NDC 3.0 commits the country to 364-404 Mt CO2e in 2035 on a path to net zero by 2050 [@semarnat]. The "
      f"electricity plan to 2039 adds no reactors beyond Laguna Verde [@sener25b;wna26]; a scientific committee convened by the "
      f"federal government recommended excluding the Tampico-Misantla shale basin and kept Burgos and Sabinas-Burro-Picachos under "
      f"study [@secihti;mbnshale]; Quintana Roo collected a record 156,631 t of beach-cast Sargassum in 2026 [@mndsarg]. Meanwhile "
      f"the United States issued its first construction permit for a high-temperature gas-cooled reactor (HTGR) at an industrial "
      f"site [@longmott], and fusion has moved towards announced power plants [@iaea26;nrc].")
    p("Mexican scenario studies have mapped the transport problem: Chávez-Baeza and Sheinbaum-Pardo modelled efficiency, emission "
      "controls and bus rapid transit for passenger vehicles in the Mexico City Metropolitan Area [@chavez], and Solís Ávila and "
      "Sheinbaum Pardo built national scenarios for road-transport energy and CO2 to 2050 [@solis]. Crop residues have been "
      "inventoried as an energy resource [@valdez;molina]. Future low-carbon systems should also be judged with prospective "
      "life-cycle emissions, because the supply chains that build them will themselves decarbonize [@pehl].")
    p("Here we compare five technology families on equal terms, with the same demand, vehicles, biomass and grid (Methods): a fully "
      "renewable system (REN), with solar heat, electrolysis, electric pipeline compressors and no fission or fossil gas; current "
      "policy (CP), in which renewables and electrolysis supply new demand alongside Laguna Verde; solar heat with domestic gas (SDG), in which concentrated "
      "solar towers heat methane pyrolysis of Mexican shale gas and hydrothermal liquefaction (HTL) of biomass; HTGR heat with "
      "domestic gas (HTG), in which high-temperature reactors supply the same heat; and fusion, supplying 10% of electricity at "
      "early-plant cost (FUS-E) or 30% at mature-plant cost (FUS-M) from 2040. Excluding new fission, as current policy does, is "
      "thus one of the cases compared rather than a restriction. Solar and wind output comes from 16 years (2010-2025) of hourly "
      "ERA5 reanalysis [@era5] at 24 Mexican sites, with wind calibrated against the output of Mexico's existing wind fleet; every "
      "model is dispatched hour by hour across all 16 years, and the hydrogen its backup turbines burn is produced and stored. "
      "We also route each model's low-temperature waste heat through dryers, fish and shrimp tanks and seaweed tanks. "
      "\"Without petroleum\" is not \"fossil-free\": SDG and HTG use fossil gas, and only REN uses none.")
    h("All five families cost less than petroleum")
    p(f"At conditional 2050 target costs, continued petroleum, priced from November-2026 pump prices net of value-added tax and excise "
      f"[@cne;shcp;banxico], costs US${N['pet_07']}-{N['pet_13']} billion yr-1 across four price cases and emits {N['pet_em']} Mt "
      f"CO2e yr-1 well to wheel. In the annual model the families cost US${N['SDG_cost']} (SDG), {N['HTG_cost']} (HTG), "
      f"{N['REN_cost']} (REN), {N['CP_cost']} (CP), {N['FUSM_cost']} (FUS-M) and {N['FUSE_cost']} billion yr-1 (FUS-E) (Fig. 1). "
      f"An annual balance does not prove hourly reliability, so we dispatch each model through every hour of 2010-2025, replace "
      f"the annual model's flat firming allowance with the least-cost mix of batteries, extra solar and wind, and hydrogen "
      f"turbines that keeps supply whole in all 16 years, and make and store the turbines' hydrogen inside the system (Methods). "
      f"This gives costs of US${N['HTG_ccost']} (HTG), {N['SDG_ccost']} (SDG), {N['REN_ccost']} (REN), {N['CP_ccost']} (CP), "
      f"{N['FUSM_ccost']} (FUS-M) and {N['FUSE_ccost']} billion (Table 1), the costs we compare from here on. The "
      f"saving rests on electric drive and on battery cars being cheaper to own by 2050: the models stay below "
      f"petroleum only while battery cars cost at most US${N['FUSE_bev']}-{N['SDG_bev']} per vehicle-year more to own than "
      f"combustion cars.")
    f("MX24_Figure_1.png", "Fig. 1 | Annual cost and emissions in 2050 (annual model). a, Annual 2050 cost of four continued-petroleum price cases "
      "and the six models, at target technology costs before hourly firming (Table 1); the dashed line marks the cheapest petroleum "
      "case. b, Partial well-to-wheel transport emissions with present supply chains.")
    t()
    h("Sixteen years of weather")
    p(f"The reanalysis resource differs from what earlier studies, and our version 2.2, assumed. Single-axis solar plants at "
      f"14 sites from Sonora to the Bajio average a capacity factor of {N['cf_pv']} over 2010-2025, against {N['cf_pv22']} assumed, "
      f"and vary only between {N['cf_pv_lo']} and {N['cf_pv_hi']} from year to year (Fig. 2a). Reanalysis wind is too weak in "
      f"Mexico's wind corridors: raw, it would give the existing fleet a capacity factor well below the {N['fleet_cf']} reported "
      f"for 2024 [@expwind;expoax], and a speed correction of {N['cal_pct']}%, fitted to 2023-24, also reproduces the fleet in "
      f"2018-19 ({N['fleet_1819']}) and 2021-22 ({N['fleet_2122']}); generation in other years was not checked. The one station in "
      f"the Isthmus of Tehuantepec measures {N['isth']}% stronger winds than the reanalysis, while global horizontal irradiance "
      f"agrees with satellite data within {N['sol_nasa']}% at the median [@nasapower]; direct normal irradiance, which solar heat "
      f"uses, was not checked. New onshore farms then reach {N['cf_onw']} ({N['cf_onw_lo']}-{N['cf_onw_hi']} by year), "
      f"below the {N['cf_onw22']} assumed, and offshore {min(N['cf_fix'], N['cf_flt'])}-{max(N['cf_fix'], N['cf_flt'])} rather than "
      f"{N['cf_fix22']}-{N['cf_flt22']}. Cheaper solar outweighs weaker wind.")
    p(f"Wind and solar barely move together hour by hour (correlation {N['ws_corr']}) but complement each other through the year: "
      f"wind is strongest from November to April and weakest in September, when solar is past its April-May peak and hydro is at "
      f"its wettest (Fig. 2b). Dispatched through all 140,256 hours, the least-cost way to keep every model whole is about "
      f"{N['REN_bat']} GWh of six-hour batteries, {N['ob_min']}-{N['ob_max']}% extra solar and wind and {N['bgw_min']}-"
      f"{N['bgw_max']} GW of hydrogen turbines that generate only {N['btwh_min']}-{N['btwh_max']} TWh a year (Fig. 2c). The "
      f"turbines burn {N['ch2_min']}-{N['ch2_max']} Mt of hydrogen a year, which the main hydrogen plants make at the past year's "
      f"rate and salt caverns hold: {N['store_kt_min']}-{N['store_kt_max']} kt of working gas, {N['store_d_min']}-{N['store_d_max']} "
      f"days of average draw, because bad wind years cluster. With the hydrogen made and stored, firming costs US${N['cadd_min']}-"
      f"{N['cadd_max']} billion yr-1 more than the flat allowance in the four families without fusion, against "
      f"US${N['hadd23_min']}-{N['hadd23_max']} billion when the fuel was only priced (Fig. 2d).")
    p(f"Two results depend on the length of the record and on flexibility. Sized on one weather year, REN would need a median "
      f"{N['REN_b1']} GW of turbines; all 16 years need {N['REN_bgw']} GW, with the largest gap in {N['REN_bgw_yr']} (Fig. 2e). "
      f"And the cost depends on electrolysers following the weather: if they cannot, the firming adder rises to US${N['CP_dnf']} "
      f"billion in CP and {N['REN_dnf']} in REN, against {N['SDG_dnf']} in SDG, whose hydrogen comes from pyrolysis "
      f"(Supplementary Fig. 18). Flexible hydrogen production is the cheapest storage in a renewable Mexican system.")
    f("MX24_Figure_2.png", f"Fig. 2 | Sixteen years of weather. a, Annual capacity factors of the national solar, onshore and "
      f"offshore wind portfolios for each weather year, 2010-2025 (ERA5 reanalysis), against the values assumed in version 2.2 "
      f"(dotted). b, Monthly means of solar and onshore wind. c, Least-cost firming of each model over 16 years of hourly "
      f"dispatch, by component, against the annual model's flat firming allowance (diamonds). d, Firming cost adder from four "
      f"representative days, from 16-year dispatch with turbine fuel priced, and from 16-year dispatch with the turbines' hydrogen "
      f"made and stored in caverns. e, Largest hourly gap left after batteries in each single weather year for REN, against the "
      f"hydrogen-turbine capacity needed for all 16 years (dashed).")
    h("Solar heat and reactor heat tie")
    p(f"SDG and HTG make the same {N['sdg_pyro']} Mt of hydrogen a year by pyrolysis of {N['sdg_bcfd']} billion cubic feet of "
      f"domestic gas per day (bcf d-1) and differ only in the heat source (Fig. 3; map in Supplementary Fig. 10). Solar towers deliver {N['sdg_csp']} TWh of heat, "
      f"{N['sdg_csp_hi']} TWh above 800 °C, on about {N['sdg_csp_kha']} thousand ha; in HTG, {N['htg_gwt']} GWth of HTGR modules "
      f"supply {N['htg_hub_heat']} TWh of heat and {N['htg_hub_el']} TWh of electricity. In the annual model HTG costs "
      f"US${N['htg_sdg']} billion yr-1 more; once dispatched with hydrogen closed, HTG needs fewer turbines and smaller caverns "
      f"and the two differ by {N['SDG_HTG_gap_pct']}%, far less than cost uncertainty. Drawn together, SDG is cheaper in "
      f"{N['dSH_share']}% of annual-model draws, and HTG wins in {N['htg_wins']} of {N['n_sens_full']} sensitivity cases, among "
      f"them low reactor capital cost (US${N['s_rlow']} billion) and the cases that withhold existing hydro, geothermal and Laguna "
      f"Verde output. Both beat CP by about US${N['gas_vs_ren']} billion yr-1, and the saving comes from gas, not heat: solar heat "
      f"without gas saves only US${N['CPCSP_dCP'].lstrip('-')} billion. The gas equals {shale_share:.0f}% of the government's "
      f"2030 target for unconventional production [@argus]. Reactors also need time: with no licensing framework in Mexico we "
      f"assume the first module in 2035.")
    p(f"A fully renewable system is possible at almost the same cost as current policy. REN supplies HTL heat from solar towers "
      f"({N['ren_csp']} TWh), makes all hydrogen by electrolysis, leaves Laguna Verde out and electrifies pipeline compressors, so it "
      f"uses no fission and no fossil gas. It costs US${N['REN_ccost']} billion yr-1, cheaper than CP in {N['ren_share_cheaper']}% "
      f"of draws, and has the lowest emissions of all six models: {N['REN_clca_present']} Mt with present supply chains and "
      f"{N['REN_clca_deep']} Mt with deep decarbonization. When existing hydro, geothermal and Laguna Verde output is reserved for "
      f"other users, REN costs US${N['s_np_ren']} billion in the annual model, CP {N['s_np_cp']}, SDG {N['s_np_sdg']} and HTG "
      f"{N['s_np_htg']} (Supplementary Table 16). The cheapest choice depends on whether fossil gas is acceptable.")
    p(f"The price of both gas families is fossil gas. SDG and HTG burn {N['SDG_gas']} TWh of gas a year against {N['CP_gas']} TWh in CP; at the "
      f"2.3% supply-chain loss measured in the United States [@alvarez] pyrolysis hydrogen carries {N['sdg_em_pyro']} Mt CO2e, "
      f"rising to {N['s_leak4']} Mt for SDG as a whole at 4% leakage. A shale price of US$6 MMBtu-1 raises SDG to "
      f"US${N['s_gas6']} billion yr-1 in the annual model; across published costs of US$24-140 MWh-1 for high-temperature solar "
      f"receivers [@wang;ingenhoven;stengler] SDG costs US${N['s_cspl']}-{N['s_csph']} billion, and across reactor cost cases HTG "
      f"costs US${N['s_rlow']}-{N['s_rhigh']} billion [@abou]. The first {N['kn_bcfd']} bcf d-1 of gas captures {N['kn_save_pct']}% "
      f"of the saving, because it fills the high-value markets for solid carbon (Supplementary Fig. 19).")
    f("MX24_Figure_3.png", "Fig. 3 | Electricity and process heat in 2050. a, Generation for transport and fuels by source. b, Process "
      "heat for HTL and methane pyrolysis by source: concentrated solar heat (SDG), HTGR heat (HTG), electric heaters and fusion "
      "blanket heat. c, Cost relative to CP, fossil gas used, hydrogen from pyrolysis and total land.")
    h("Uncertainty and fusion")
    p(f"In {N['n_draws']} joint draws of costs, demand and prices, {N['beat_min']}-{N['beat_max']}% beat the cheapest petroleum case "
      f"(Fig. 4). SDG and HTG are cheaper than CP in every draw, REN in {N['ren_share_cheaper']}% (US${N['dREN_p5']} to "
      f"{N['dREN_p95']} billion), FUS-E is dearer in every draw and FUS-M straddles zero (US${N['dFUSM_p5']} to {N['dFUSM_p95']} "
      f"billion). Fusion is approaching demonstration: the IAEA counts 26 planned plants "
      f"[@iaea26], Helion intends to supply Microsoft from 2028 [@helion], Commonwealth Fusion Systems plans ARC for the early 2030s "
      f"[@cfs] and Type One Energy is developing Infinity Two with the Tennessee Valley Authority [@typeone], while ITER plans "
      f"deuterium-tritium operation in 2039 [@iter] and mature-plant estimates are US$110-144 MWh-1 [@bohnlein]. When the model "
      f"may choose, fusion displaces renewables only below about US${N['fus_be']} MWh-1 (Supplementary Fig. 9), and we assume "
      f"none in Mexico before 2040.")
    f("MX24_Figure_4.png", f"Fig. 4 | Uncertainty. a, Saving against the cheapest petroleum case in {N['n_draws']} joint draws of "
      f"the annual model (seed 1010); bars mark the median and lines the 5th-95th percentiles. b, Paired cost differences in the "
      f"same draw, including SDG minus HTG.")
    h("The 2035 pledge needs a fast start")
    p(f"Our emissions are partial well-to-wheel values, so this comparison is an illustrative benchmark, not a test of compliance "
      f"with the NDC. Transport emitted {N['e2023']} Mt CO2e in 2023 on our basis and would emit {N['bau2035']} Mt in 2035 with no change. A linear "
      f"conversion ({N['lin_ad']}% of the system by 2035) cuts this to {N['CP_lin']}-{N['SDG_lin']} Mt, short of a cut proportional "
      f"to the NDC 3.0 range ({N['t_lo']}-{N['t_hi']} Mt); reaching it needs {N['CP_adlo']}-{N['SDG_adhi']}% converted "
      f"(Supplementary Fig. 16a). Neither HTGRs nor fusion can help by 2035.")
    h("Diesel and jet fuel against 2026 prices")
    p(f"Diesel is {N['d_share']}% (US${N['d_spend']} billion) of the central petroleum bill (Fig. 5b). A renewable diesel substitute, "
      f"made by HTL and hydrotreating of residues, bamboo and hemp, has a marginal production cost of {N['d_sub']} pesos per litre "
      f"(US${N['d_sub_usd']}) in every model, {N['d_rel_pre']}% below November-2026 diesel net of value-added tax and excise "
      f"({N['d_pretax']} pesos). Primary logistics ({N['dd_log']} pesos, assumption) and service-station margins of {N['dd_mar']} "
      f"pesos per litre [@onexpo;profeco] bring the delivered substitute to {N['dd_low']}-{N['dd_high']} pesos before tax, from "
      f"slightly below to above fossil diesel (Fig. 5a); with the same IEPS and VAT it would sell at about {N['ddt_central']} pesos "
      f"against {N['d_retail']}. The substitute is at parity, not cheaper, at the pump. Jet fuel needs extra upgrading and "
      f"hydrogen: US${N['SDG_jet_l']}-{N['FUSE_jet_l']} per litre across models, above the 2026 average for fossil jet "
      f"(US${N['c_jet26']}) but {N['saf_rel_min']}-{N['saf_rel_max']}% below sustainable aviation fuel (US${N['c_saf']}) [@iata] "
      f"(Fig. 5c). These are marginal costs, and HTL-based jet fuel still needs approval as a production pathway [@astm].")
    f("MX24_Figure_5.png", "Fig. 5 | Diesel and jet fuel against 2026 prices. a, Fossil diesel at retail and net of VAT and IEPS "
      "(November 2026), the renewable diesel substitute's marginal cost (the same in every model), and the substitute delivered "
      "with primary logistics and station margin, net of taxes and with the same VAT and IEPS; error bars span low and high margins; "
      "brackets give pesos per litre and the share of the fossil retail price. b, Petroleum spending by fuel in the "
      "central 2050 counterfactual. c, Marginal cost of renewable jet fuel by model against fossil jet (2025 and 2026 averages) and "
      "sustainable aviation fuel (2026).")
    h("Using the waste heat")
    p(f"Every model rejects far more low-temperature heat than nearby users can take: {N['hsup_min']}-{N['hsup_max']} TWh a year "
      f"from electrolysers, pyrolysis and HTL plants, HTGR hubs and steam condensers (Fig. 6a). We cascade it as hot water: dryers "
      f"first, then covered shrimp and fish tanks, then tanks of the red seaweed Asparagopsis taxiformis, whose bromoform cuts "
      f"cattle methane [@roque21;meofilho]. The sinks, not the heat, set the limit: the cascade uses {N['hused_min']}-"
      f"{N['hused_max']} TWh. Under a cover, Mexico's sun keeps tanks warm; on the same 2010-2025 weather, shrimp at 29 °C need "
      f"about {N['shrimp_mwh_t']} MWh of heat per tonne and Asparagopsis {N['asp_tank_mwh_t']} MWh per dry tonne, not the "
      f"{N['asp_tank_v23']} we had assumed (Supplementary Fig. 21). On the coasts the seaweed overheats instead, above its 26 °C "
      f"limit [@resetarits] on {N['hot_min']}-{N['hot_max']}% of days. Heat for {N['shrimp_t']} t of shrimp a year, a quarter of "
      f"national output, saves little while farm prices sit near costs [@shrimp26].")
    p(f"Drying is where the heat pays. Bromoform survives freeze-drying best and warm storage worst [@vucko;tan23], so we dry "
      f"below 40 °C and grow about 18% more seaweed to make up the loss. Cascade drying costs about US${N['asp_dry_casc_usd']} per dry "
      f"tonne against US${N['asp_dry_gas_usd']} of gas in a gas-fired dryer, which would also emit {N['asp_dry_co2']} t CO2, and "
      f"US${N['asp_fd_usd']} for electric freeze-drying (Fig. 6c). With dried chiles, cacao and other crops, the cascade avoids "
      f"{N['hco2_min']}-{N['hco2_max']} Mt CO2 a year. The {N['asp_t']} t of dried seaweed, fed to 80% of feedlot cattle, 60% of "
      f"dairy cows and 15% of grazing cattle at doses tested in trials [@roque21;stefenoni;meofilho], would avoid {N['ent_c']} Mt "
      f"CO2e of enteric methane a year, {N['ent_c_pct']}% of the national total; if efficacy fades on farms, as in some dairy and "
      f"long feedlot trials [@stefenoni], {N['ent_l']} Mt (Fig. 6d). This is an agricultural co-benefit and is not subtracted from "
      f"transport emissions.")
    f("MX24_Figure_6.png", "Fig. 6 | Using the waste heat. a, Low-temperature heat available in each model by source, against the "
      "heat the cascade can use (diamonds). b, Heat used, in cascade order: Asparagopsis and crop dryers above 45 °C, then shrimp "
      "and fish tanks, then Asparagopsis tanks. c, Cost per tonne of product of drying with cascade heat, against the fuel cost "
      "of a natural-gas dryer and the electricity cost of freeze-drying. d, Enteric methane avoided by herd when the dried "
      "Asparagopsis is fed to cattle, central and low (fading efficacy) cases; not counted in transport emissions.")
    h("Prospective emissions")
    p(f"With present supply chains the models emit {N['cpres_min']}-{N['cpres_max']} Mt CO2e yr-1, including the life-cycle "
      f"emissions of the solar heat plants ({N['csp_lca']} Mt in SDG) and of the HTGR heat ({N['htgr_lca']} Mt in HTG), allocated "
      f"by thermal output so nothing is counted twice. If the factories, mines and freight that build solar panels, wind "
      f"turbines, reactors, fusion plants and fuel plants run on low-carbon energy, life-cycle factors fall towards the 3.5-12 g "
      f"CO2e kWh-1 that Pehl et al. project for 2050 [@pehl]. We apply three supply-chain cases to every technology alike (Methods); "
      f"the deep case gives {N['deep_min']}-{N['deep_max']} Mt in the annual model (Fig. 7a) and {N['cdeep_min']}-{N['cdeep_max']} Mt "
      f"once the backup turbines' hydrogen is made (Table 1). What remains is mostly liquid-fuel routes "
      f"({N['liq_deep']} Mt) and, in SDG and HTG, shale-gas methane. Liquid-fuel emissions fall less than electricity emissions "
      f"because field nitrous oxide and land-use change do not decarbonize, so liquids fall only to {N['liqm_deep']} of their "
      f"present value. The pyrolysis carbon decides the gas models' standing (Fig. 7b): if all of it eventually oxidizes, SDG "
      f"emits {N['SDG_ox_present']} Mt with present supply chains, more than any model without gas. Cost and emissions must be "
      f"read together: the central SDG cost sells the carbon into markets, where much of it eventually oxidizes "
      f"({N['SDG_eol_present']} Mt); if all of it goes to permanent storage, the annual SDG cost rises from US${N['SDG_cost']} to "
      f"{N['SDG_cst']} billion (HTG: {N['HTG_cost']} to {N['HTG_cst']}), and the gas families' advantage over CP and REN shrinks "
      f"to about US$1 billion yr-1.")
    f("MX24_Figure_7.png", f"Fig. 7 | Prospective emissions in the annual model, before the backup turbines' hydrogen (which "
      f"adds {N['h2em_min']}-{N['h2em_max']} Mt; Table 1). a, Transport emissions by component for each model with present (P), "
      "partly decarbonized (Pa) and deeply decarbonized (D) supply chains; deep factors lie within the 2050 range of Pehl et al. b, "
      "SDG and HTG emissions when pyrolysis carbon is stored, oxidizes at end of life by market, or all oxidizes, against CP. The "
      "fusion factor is a hypothetical proxy (Methods).")
    h("Discussion")
    p(f"Mexican transport without petroleum is cheaper than petroleum in every family we compared, including a fully renewable "
      f"system that uses no fission and no fossil gas, and this holds when every hour of 16 years of reanalysis weather must be "
      f"served and the backup hydrogen must be made and stored. Mexico's sun is better than assumed and its wind weaker; the system "
      f"is kept whole mainly by electrolysers that follow the weather, a day's worth of batteries, a modest reserve of hydrogen "
      f"turbines and salt caverns that carry a year's turbine fuel. Ruling out new fission costs little, because concentrated "
      f"solar heat does the same work as reactor heat at about the same cost. The larger choice is gas: SDG and HTG save about "
      f"US${N['gas_vs_ren']} billion a year but keep a fossil-gas supply chain whose methane and solid carbon must be managed. A "
      f"renewable diesel substitute reaches about parity at the pump, and renewable jet fuel costs half as much as today's "
      f"sustainable aviation fuel at marginal cost. The plants' waste heat is better used to dry crops and a methane-cutting "
      f"seaweed than to warm fish tanks, which Mexico's climate already does.")
    p("Fusion does not change the 2050 picture unless it becomes cheaper than solar and wind, and neither fusion nor HTGRs can change "
      "2035. Beach-cast Sargassum is best treated as a clean-up service with an energy by-product (Supplementary Fig. 19), and "
      "desalinated desert farming as a niche for high-value crops (Supplementary Section 6).")
    p("These are conditional screens, not forecasts. The hourly dispatch treats Mexico as one node without transmission limits, "
      "uses a stylised demand shape and fixed portfolio weights across 24 reanalysis cells, assumes electrolysers and electric "
      "heat can shift within a week, and rests on one calibration of reanalysis wind to the existing fleet; costs are 2050 targets; "
      "solar-heat costs come from Australian studies; the deep supply-chain factors and the split of liquid-fuel emissions are "
      "assumptions anchored on one projection; the cascade places plants at seven industrial sites and its tank heat, seaweed "
      "productivity and on-farm methane cuts are screening values; fuel costs are marginal costs; and the NDC comparison is "
      "illustrative. The model, data, tests and figure code are open so that Mexican institutions can test and replace each "
      "assumption.")
    return B


def methods(N):
    M = []
    h = lambda t: M.append(("h2", t)); p = lambda t: M.append(("p", t))
    h("Model")
    p("The model is a single annual linear programme for 2050, solved with HiGHS [@highs] through SciPy [@scipy]. It minimizes the "
      "cost of supplying the end-use electricity, hydrogen and liquid fuels of Mexican transport in 2050, given a demand derived from "
      "the 2023 national energy balance [@sener25a] and registered vehicles [@inegi], grown by a service factor of 1.3. Rail "
      "(26.12 PJ) and domestic maritime transport (23.64 PJ, 16.7% fuel oil) take the official values of Table 3.18 of the balance "
      "[@bne23]; electric transport (5.65 PJ) is already electric and is left out of both the alternatives and the petroleum case. Supply "
      "options are solar PV, onshore and offshore wind, existing hydro, geothermal and Laguna Verde, storage, methane pyrolysis "
      "[@sanchez], electrolysis [@wendt], HTL of residues, bamboo [@aguirre] and hemp, ethanol and seaweed. Costs are annualized at "
      "a 7% real rate. The full formulation is in Supplementary Section 1.")
    h("Weather data")
    p(f"ERA5 is a reanalysis, a model reconstruction constrained by observations, not a direct measurement [@era5]. We obtained "
      f"hourly ERA5 for 2010-2025 (140,256 hours) at 32 grid cells (27 onshore, 5 offshore) through two distributions of the same "
      f"dataset (Open-Meteo and the Earthmover Icechunk archive), recorded per site and year in the repository's manifest; the "
      f"national profiles use 24 of these cells (14 solar, 10 onshore wind, 5 offshore, 6 solar-heat). Solar output uses pvlib "
      f"[@pvlib]: single-axis trackers with backtracking, Hay-Davies transposition, Faiman cell temperature, -0.35% per degree, an "
      f"inverter loading ratio of 1.25 and 14% losses. Onshore wind is extrapolated to 120 m with the reanalysis shear, converted "
      f"with a 280 W m-2 turbine power curve smoothed for a farm, corrected for air density and reduced by 15% for wakes and "
      f"availability; offshore uses a 150 m, 330 W m-2 turbine and 12% losses. Reanalysis wind under-represents terrain-driven "
      f"winds [@staffell], so onshore speeds are scaled by a single factor ({N['cal']}) that makes a 2010s-vintage fleet at the "
      f"capacity-weighted cells reproduce the reported 2024 output of 19.9 TWh from about 7.5 GW [@expwind;expoax]; Nuevo Leon "
      f"and Puebla farms on ridges that a 0.25-degree cell cannot resolve are left out. NOAA station winds [@ghcnh] and NASA POWER "
      f"global horizontal irradiance [@nasapower] check the result. Solar-heat land scales with the reanalysis direct normal "
      f"irradiance ({N['dni']} kWh m-2 yr-1 at six northern sites).")
    h("Hourly dispatch, hydrogen and firming costs")
    p("For each model, the annual solution fixes solar, wind and firm capacity and the electricity uses. Every hour of 2010-2025 "
      "is then simulated on one national node: firm plants run flat; fixed demand follows a managed-charging daily shape and "
      "seasonal multipliers (assumption); electrolysers and electric heat must meet each week's energy but can run at up to 1/0.6 "
      "times their average power (assumption); existing hydro (30 TWh, 12.6 GW) shaves deficits within each month; six-hour "
      "batteries with 88% round trip shift energy; and hydrogen turbines (55% efficient, US$800 per kW) cover what remains. "
      "Battery size (0-800 GWh) and solar and wind overbuild (0-20%) are chosen at least cost (batteries US$110 per kWh plus "
      "US$120 per kW, assumptions), and turbine capacity is set by the largest gap in all 16 years. The turbines' hydrogen is "
      "added to the annual model's hydrogen demand, so its plants, electricity, water and life-cycle emissions are built and "
      "counted, and the annual model and dispatch are iterated until it converges. Hour by hour, the main plants refill salt "
      "caverns at the past 12 months' average draw (or dedicated electrolysers run on curtailed power, whichever is cheaper), and "
      "the caverns are sized so that they never run dry; cavern cost is US$3.2 per kg of working capacity a year, from a "
      f"levelized US$0.8 per kg at four cycles a year [@talukdar]. The firming and cavern costs replace the annual model's flat "
      "allowance (US$20 per MWh of solar and wind) to give the costs of Table 1.")
    h("The models")
    p("REN allows renewables, electrolysis, concentrated solar heat and electric heat, excludes Laguna Verde and all new fission, "
      "uses no fossil gas, and electrifies pipeline compressors (in the other families 40% of compressor energy stays gas). CP allows "
      "renewables, electrolysis and electric process heat, with no pyrolysis, solar heat or new fission. SDG adds "
      "concentrated solar heat and pyrolysis of domestic shale gas. HTG replaces the solar heat with HTGR modules (no new "
      "light-water or small modular reactors), buying the same domestic gas. FUS-E and FUS-M add fusion at a fixed share (10%, 30%) "
      "and cost (US$122.5 and 65 MWh-1), with blanket heat for HTL.")
    h("Heat, gas and Sargassum")
    p("High-temperature solar heat (≥800 °C) costs US$45 MWh-1 plus a US$10 siting adder and may supply 70% of that demand; mid-"
      "temperature heat (~400 °C) costs US$30 and may supply 75% [@wang;ingenhoven;stengler]. HTGR modules (800 MWth hubs) follow "
      "the reactor cost cases of the earlier versions [@abou]. Shale gas from Burgos and Sabinas-Burro-Picachos costs US$4.0 plus "
      "0.5 MMBtu-1, with 2.3% upstream leakage [@alvarez;secihti]. Beach-cast Sargassum (18% dry matter) is offered up to 0.10 Mt "
      "dry a year and is not a jet route.")
    h("Waste-heat cascade and cattle methane")
    p(f"Recoverable heat is 15% of electrolyser input at about 60 °C [@roest], 10% of steam-electrolysis input and 10% of the "
      f"process heat of pyrolysis and HTL plants at 70-80 °C, the unsold reject heat of HTGR hubs at 70 °C, and 30% of condenser "
      f"heat of Laguna Verde and fusion plants at 33 °C (assumptions), less 10% loop losses; new plants sit at seven industrial "
      f"sites. Heat is tracked by temperature band: dryers use heat above 45 °C, shrimp and fish tanks 32-45 °C and Asparagopsis "
      f"tanks 26-32 °C, and heat a use does not need passes down. Tank heat is a daily energy balance of a covered tank (loss "
      f"coefficient 10 W m-2 K-1, 45% of sunlight kept; assumptions) on the 2010-2025 ERA5 temperature and irradiance at each "
      f"site, at 20 kg of shrimp, 100 kg of fish and 3.65 kg of dry Asparagopsis per m2 a year. Drying evaporates 5 t of water per "
      f"dry tonne at 1.1 MWh per tonne of water. Doses are 0.25% of dry-matter intake for feedlot and grazing cattle and 0.5% for "
      f"dairy cows; central methane cuts are 50%, 45% and 35% [@roque21;roque19;stefenoni;meofilho] and low cuts 28%, 20% and "
      f"15%, with 80% and 60% of the trial effect kept on farms. Fuel avoided is valued at the fuel each crop dryer burns today, "
      f"and otherwise against a natural-gas dryer or boiler; shrimp are priced at 70 pesos kg-1 against a cost of 65 "
      f"[@shrimp26] and fish at 280 pesos kg-1 [@totoaba].")
    h("Prospective life-cycle emissions")
    p("Generation factors (g CO2e kWh-1) are IPCC AR5 medians in the present case [@schlomer]; in the deep case solar, wind, nuclear "
      "and fusion fall to 4-6 g and concentrated solar to 8 g, inside the 2050 range of Pehl et al. [@pehl]; the partial case is the "
      "midpoint. Hydro and geothermal emissions are unchanged. Heat plants are charged per unit of thermal output (electric factor "
      "x 0.40). Fusion has no published life-cycle estimate, so its factor is a hypothetical proxy equal to fission's. "
      f"Liquid-fuel emissions are split into components (shares of the present intensity; partial and deep multipliers, all "
      f"assumptions): fertilizer production 12% (0.75, 0.50), field nitrous oxide 18% (unchanged), harvest and haulage 20% (0.80, "
      f"0.60), plant electricity and heat 30% (0.65, 0.30), plant manufacturing 10% (0.80, 0.60) and land-use change 10% "
      f"(unchanged), so liquids fall to {N['liqm_partial']} and {N['liqm_deep']} of their present value. Pyrolysis carbon is "
      f"reported stored, oxidized at end of life by market, and all oxidized.")
    h("Fuel costs and diesel")
    p("Unit fuel costs are the dual values of the electricity, hydrogen, liquid-fuel and jet balances. The delivered diesel "
      "substitute adds primary logistics of 0.50, 0.75 or 1.00 pesos per litre (assumption) and a station margin of 1.50, 2.78 or "
      "4.69 pesos [@onexpo;profeco]; the tax-inclusive equivalent adds the November-2026 IEPS diesel quota (0.7981 pesos per litre) "
      "and 16% VAT [@cne;shcp]. Jet comparators are IATA's 2025 and 2026 averages [@iata].")
    h("Uncertainty and validation")
    p(f"{N['n_draws']} joint draws (seed 1010) vary technology and reactor costs, demand, petroleum prices, vehicle ownership cost, "
      f"solar-heat costs, shale price, leakage and fusion costs and solve all models in the annual model with the same draw. "
      f"{N['n_checks']} automated checks pass, including heat and hydrogen balances. In the specified environment (Python 3.13, "
      f"NumPy 2.5, SciPy 1.18 with HiGHS, Matplotlib 3.11; requirements file included), a clean-copy run reproduces every output "
      f"byte for byte. A SHA-256 manifest is included. Maps use Natural Earth data [@natearth].")
    return M


def table1(N):
    S = N["S"]["scenarios"]; ks = ["CP", "REN", "SDG", "HTG", "FUSE", "FUSM"]
    hs = lambda k: S[k]["heat_sources_twh"]
    rows = [
        ["Annual cost, annual balance (US$ bn yr-1)"] + [N[f"{k}_cost"] for k in ks],
        ["Firming adder, 16-year dispatch, hydrogen made and stored (US$ bn yr-1)"] + [N[f"{k}_cadd"] for k in ks],
        ["Cost with hourly firming (US$ bn yr-1)"] + [N[f"{k}_ccost"] for k in ks],
        ["Batteries (GWh) / hydrogen turbines (GW)"] + [f"{N[f'{k}_bat']} / {N[f'{k}_cbgw']}" for k in ks],
        ["Turbine hydrogen (Mt yr-1) / cavern working gas (kt)"] + [f"{N[f'{k}_ch2']} / {N[f'{k}_store_kt']}" for k in ks],
        ["Annual cost if pyrolysis carbon is permanently stored (US$ bn yr-1)"] + [N.get(f"{k}_cst", "-") for k in ks],
        ["Emissions, present supply chains (Mt CO2e)"] + [N[f"{k}_clca_present"] for k in ks],
        ["Emissions, deep supply chains (Mt CO2e)"] + [N[f"{k}_clca_deep"] for k in ks],
        ["Emissions with market end-of-life carbon oxidation, present (Mt)"] + [N[f"{k}_eol_present"] for k in ks],
        ["Emissions if all pyrolysis carbon oxidizes, present (Mt)"] + [N[f"{k}_ox_present"] for k in ks],
        ["Solar PV / onshore wind (GW)"] + [f"{N[f'{k}_pv']} / {N[f'{k}_wind']}" for k in ks],
        ["Generation (TWh yr-1); renewable share"] + [f"{N[f'{k}_gen']}; {N[f'{k}_ren']}%" for k in ks],
        ["Process heat: solar / HTGR / fusion (TWh yr-1)"] + [f"{hs(k)['csp_high'] + hs(k)['csp_mid']:.0f} / "
                                                              f"{hs(k)['hub_high'] + hs(k)['hub_mid']:.0f} / {hs(k)['fusion_mid']:.0f}" for k in ks],
        ["Fossil gas (TWh yr-1)"] + [N[f"{k}_gas"] for k in ks],
        ["Waste heat available / used by the cascade (TWh yr-1)"] + [f"{N[f'{k}_hsup']} / {N[f'{k}_hused']}" for k in ks],
        ["CO2 avoided by cascade dryers (Mt yr-1)"] + [N[f"{k}_hco2"] for k in ks],
        ["Draws beating petroleum (%)"] + [N[f"{k}_beat"] for k in ks],
        ["Renewable jet fuel, marginal (US$ L-1)"] + [N[f"{k}_jet_l"] for k in ks],
    ]
    return ("Table 1 | The models in 2050 at target costs, with solar and wind from 2010-2025 reanalysis weather. Petroleum costs US$" + N["pet_low"] + "-" + N["pet_high"] + " billion yr-1 "
            "and emits " + N["pet_em"] + " Mt CO2e yr-1. Emissions rows include the turbines' hydrogen; the end-of-life and "
            "all-oxidized rows are for the annual model. Central costs sell pyrolysis carbon into markets, so the end-of-life row is the "
            "emissions that go with them. Cattle methane avoided with Asparagopsis (" + N["ent_l"] + "-" + N["ent_c"] + " Mt CO2e yr-1) "
            "is not included. The renewable diesel substitute costs " + N["d_sub"] + " pesos per litre to produce and " + N["dd_low"] + "-" + N["dd_high"] +
            " delivered before tax, against " + N["d_pretax"] + " pesos for fossil diesel net of taxes (November 2026).",
            ["", "CP", "REN", "SDG", "HTG", "FUS-E", "FUS-M"], rows)
