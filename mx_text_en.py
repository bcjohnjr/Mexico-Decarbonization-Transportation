"""English text of the MX V1.2 manuscript package (journal-neutral). Every result is formatted from model outputs (N)."""

TITLE = ("Greenhouse-gas mitigation from transport without petroleum in Mexico by 2050: renewable, nuclear-fission and "
         "fusion pathways with bamboo, hemp, crop-residue and seaweed fuels")
RUNNING = "Mexican transport without petroleum"


def highlights(N):
    return [f"Transport without petroleum cuts Mexico's 2050 transport emissions by {N['red_min']}-{N['red_max']}% (partial boundary)",
            f"Least-cost system: USD {N['LC_cost']} bn/yr vs USD {N['pet_low']}-{N['pet_high']} bn/yr for oil; savings vanish above "
            f"USD +{N['bev_be']} per battery car-year",
            f"No new nuclear adds USD {N['NNN_dLC']} bn/yr; new generation only adds USD {N['NEWGEN_dLC']} bn/yr",
            f"Mexican uranium covers Laguna Verde for {N['lv_yrs']} yr but a nuclear-led fleet for {N['nuc_yrs']} yr",
            f"Meeting a proportional NDC 3.0 cut by 2035 needs {N['ndc_x_lo']}-{N['ndc_x_hi']}% adoption, not {N['ndc_x_lin']}%"]


def abstract(N):
    return (f"We built an open annual linear-programming model of Mexico's 2050 transport energy system to compare renewable, "
            f"fission and fusion supply for a fleet without petroleum. Demand by mode is rebuilt from the 2023 national energy "
            f"balance (aviation 7.73% of transport energy) and grows 30%; vehicles shift to batteries, electric highways, hydrogen "
            f"and renewable liquids from bamboo, hemp, crop residues, Sargassum and native seaweed. Eleven scenarios were solved at "
            f"conditional 2050 technology costs. The least-cost system costs USD {N['LC_cost']} billion yr-1 and emits {N['LC_em']} "
            f"Mt CO2e yr-1, against USD {N['pet_low']}-{N['pet_high']} billion yr-1 and {N['pet_em']} Mt CO2e yr-1 for petroleum at "
            f"pre-tax November-2026 prices. It is {100 - int(N['LC_nuc'])}% renewable; nuclear enters as Laguna Verde plus about "
            f"{float(N['LC_mod']):.0f} high-temperature modules heating methane pyrolysis, which still uses {N['fg_tot']} TWh yr-1 of "
            f"fossil gas. Excluding new nuclear adds USD {N['NNN_dLC']} billion yr-1, serving transport only from new generation "
            f"USD {N['NEWGEN_dLC']} billion, and a 50% nuclear mix USD {N['NUC50_dLC']} billion. Mexico's identified uranium fuels "
            f"Laguna Verde for {N['lv_yrs']} years but a nuclear-led fleet for {N['nuc_yrs']}. Fusion lowers cost only below USD "
            f"{N['fus_lc']}-{N['fus_re']} MWh-1. The saving depends on battery-car ownership cost: it disappears above USD "
            f"+{N['bev_be']} per vehicle-year, and {N['j_LC_share']}% of 512 joint draws beat the cheapest petroleum case. A "
            f"representative-day screen adds USD {N['h_LC_add']} billion yr-1 of storage. A linear transition cuts transport emissions "
            f"{N['ndc_lin_cut']}% below 2023 by 2035; a cut proportional to NDC 3.0 needs {N['ndc_x_lo']}-{N['ndc_x_hi']}% adoption by "
            f"then. Results are conditional screens, not forecasts.")


def resumen(N):
    return (f"Construimos un modelo abierto de programación lineal del transporte de México en 2050 para comparar el suministro "
            f"renovable, de fisión y de fusión de una flota sin petróleo. La demanda por modo se reconstruye con el Balance Nacional "
            f"de Energía 2023 (la aviación es 7.73% de la energía del transporte) y crece 30%; los vehículos usan baterías, carreteras "
            f"eléctricas, hidrógeno y combustibles renovables de bambú, cáñamo, residuos, sargazo y macroalgas nativas. En once "
            f"escenarios, el sistema de mínimo costo cuesta {N['LC_cost']} mil millones de dólares al año y emite {N['LC_em']} Mt "
            f"CO2e, frente a {N['pet_low']}-{N['pet_high']} mil millones y {N['pet_em']} Mt CO2e con petróleo a precios antes de "
            f"impuestos de noviembre de 2026. Es {100 - int(N['LC_nuc'])}% renovable; la nuclear entra con Laguna Verde y unos "
            f"{float(N['LC_mod']):.0f} módulos de alta temperatura para la pirólisis de metano, que aún usa {N['fg_tot']} TWh de gas "
            f"fósil al año. Sin nueva nuclear el costo sube {N['NNN_dLC']} mil millones al año; solo con generación nueva, "
            f"{N['NEWGEN_dLC']}; con 50% nuclear, {N['NUC50_dLC']}. El uranio identificado alcanza para Laguna Verde {N['lv_yrs']} "
            f"años, pero para una flota nuclear {N['nuc_yrs']}. La fusión conviene solo por debajo de {N['fus_lc']}-{N['fus_re']} "
            f"dólares por MWh. El ahorro depende del costo de poseer un auto eléctrico: desaparece por encima de {N['bev_be']} "
            f"dólares por vehículo-año, y {N['j_LC_share']}% de 512 sorteos conjuntos supera al petróleo más barato. Una transición "
            f"lineal reduce las emisiones del transporte {N['ndc_lin_cut']}% respecto a 2023 en 2035; un recorte proporcional a la NDC "
            f"3.0 exige {N['ndc_x_lo']}-{N['ndc_x_hi']}% de adopción. Son tamizajes condicionales, no pronósticos.")


KEYWORDS = "transport decarbonization; Mexico; greenhouse-gas mitigation; nuclear energy; fusion; renewable energy; bioenergy"
PALABRAS = "descarbonización del transporte; México; mitigación de gases de efecto invernadero; energía nuclear; fusión; energías renovables; bioenergía"


def body(N):
    B = []
    h = lambda t: B.append(("h1", t)); h2 = lambda t: B.append(("h2", t)); p = lambda t: B.append(("p", t))
    h("1. Introduction")
    p(f"Transport is the largest energy-related source of greenhouse-gas emissions in Mexico. The national inventory reports 757.29 Mt CO2e for "
      f"2022 excluding land use, of which road transport alone contributed 23.7% (INECC, 2025), and transport consumed 2,567.72 PJ in "
      f"2023, 48.8% of final energy use (SENER, 2025a). Gasoline supplies 62.9% of that energy and diesel 27% (SENER, 2025a). Beyond "
      f"carbon dioxide, vehicle exhaust dominates urban ozone precursors and fine particles in Mexican cities, so the fuel choices "
      f"made for transport also shape the regional atmosphere. Mexican scenario work has long shown both the size of the problem and "
      f"the room for mitigation: Chávez-Baeza and Sheinbaum-Pardo (2014) built a bottom-up model of passenger vehicles in the "
      f"Mexico City Metropolitan Area and showed that fuel efficiency, emission controls and a shift from cars to bus rapid "
      f"transit would cut fuel use, criteria pollutants and greenhouse gases to 2028, and Solís Ávila and Sheinbaum Pardo (2016) "
      f"built national baseline and mitigation scenarios of road-transport energy and CO2 to 2050. Mexico's NDC 3.0 now sets net national emissions of 364-404 Mt CO2e in 2035 "
      f"(unconditional) on a path to net zero by 2050 (SEMARNAT, 2025). Mexico has exceptional solar and wind resources, one nuclear plant "
      f"(Laguna Verde, 1,552 MWe net; WNA, 2026a), large agricultural residue streams, a native bamboo flora and two coasts with "
      f"macroalgae, while it imports about three quarters of its natural gas (MBN, 2026).")
    p("Federal policy is renewable-led: the Electric Sector Development Plan 2025-2039 adds new renewable and storage capacity but no "
      "new reactors (SENER, 2025b; WNA, 2026a). At the same time, interest in small modular reactors and in fusion has grown after "
      "repeated ignition at the National Ignition Facility (LLNL, 2026), long-pulse records in superconducting tokamaks (Banks, "
      "2025) and the start of construction of private fusion plants abroad (S&P Global, 2025; Virginia Office of the Governor, 2024). "
      "To our knowledge, no published national study for Mexico compares renewable, fission and fusion supply for an entire transport "
      "system without petroleum, together with domestic nuclear-fuel resources and the land-based and marine biomass needed for aviation and heavy "
      "liquids.")
    p("This paper fills that gap. We adapt a U.S. screening model (J.K. Bily, C. Pahl and P. Valdés Bacallao, unpublished data) that couples electrified transport with a "
      "high-temperature-reactor heat cascade, methane pyrolysis, hydrothermal liquefaction (HTL) of residues, dedicated bamboo and "
      "hemp farms, and seaweed grown in offshore wind farms. We ask five questions: (i) what a Mexican transport system without petroleum "
      "system would cost and emit in 2050 relative to continued petroleum; (ii) how renewable-led and nuclear-led supply compare "
      "on cost, land, imported gas and uranium; (iii) whether Mexico's own uranium and thorium could fuel a nuclear option; and (iv) "
      "at what cost fusion would enter; and (v) how fast adoption must be to match NDC 3.0 by 2035. \"Without petroleum\" is not "
      "\"fossil-free\": the least-cost system still uses fossil gas for pyrolysis hydrogen and pipeline compressors, and we report "
      "that use explicitly.")
    h("2. Methods")
    h2("2.1 Model structure")
    p("The model is an annual least-cost linear programme for the year 2050 solved with the HiGHS dual simplex method (Huangfu and "
      "Hall, 2018) through SciPy (Virtanen et al., 2020). Decision variables are electricity by source, high-temperature gas-cooled "
      "reactor (HTGR) hubs, hydrogen by route, biomass by feedstock, liquid fuels by conversion route, offshore wind with seaweed, "
      "Caribbean Sargassum and allocation of pyrolysis carbon to markets. Constraints balance electricity, three reactor heat tiers, "
      "hydrogen, liquids (with a jet-fuel sub-constraint), ethanol and biomass, and cap each resource. Accounting modules add "
      "transmission, charging, hydrogen delivery, vehicle ownership differentials, electric-highway and rail-electrification "
      "capital, an agricultural methane programme and partial life-cycle emissions. The code is a flat Python repository that "
      "regenerates every number and figure (Data availability).")
    p("Each 800 MWt HTGR hub (four 200 MWt modules) divides its heat between 750 °C helium for methane pyrolysis, process steam for "
      "HTL, drying heat, electricity and low-grade reject heat (40-90 °C), which is sold to Mexican food processors within reach "
      "of a hub (Section 2.3). Hub "
      "capital follows a Wright learning curve (Wright, 1936) from first-of-a-kind cost estimates reviewed by Idaho National "
      "Laboratory (Abou-Jaoude et al., 2024) at 200 cumulative world units, giving USD 2,327 kWt-1 including interest during "
      "construction. Methane pyrolysis (Sánchez-Bastardo et al., 2021) uses imported pipeline gas at USD 4.7 MMBtu-1 delivered and "
      "sells solid carbon to capped Mexican markets; steam electrolysis follows Wendt et al. (2022).")
    h2("2.2 Demand")
    p(f"The transport baseline is rebuilt by mode from Table 3.17 of the 2023 national energy balance (SENER, 2025a): 2,567.72 PJ "
      f"in total, of which road {N['b_road']} PJ, aviation {N['b_air']} PJ ({N['b_air_share']}%; aviation kerosene {N['b_kero']} PJ) "
      f"and rail and domestic navigation {N['b_resid']} PJ. Road energy is divided into gasoline ({N['b_gaso']} PJ), LPG "
      f"({N['b_lpg']} PJ) and diesel ({N['b_dsl']} PJ) with the balance's fuel shares, and the rail-marine residual into "
      f"{N['b_rail']} and {N['b_marine']} PJ with the mode ratio compiled by the Mexican Transport Institute (Mendoza-Sánchez et "
      f"al., 2023); that split will be replaced by Table 3.18 when entered. The earlier version used older mode shares that put "
      f"aviation at {N['b_air_old_share']}%. Farm machinery, construction and mining machinery, industrial trucks and pipeline "
      f"compression are added as assumptions because the balance reports them in other sectors. The reconstructed transport "
      f"total equals the balance (Table I). Service demand grows by a factor of 1.30 to 2050 (1.10-1.50 in "
      f"sensitivity), reaching {N['d2050']} TWh of fuel-equivalent demand. End uses shift to battery vehicles (90% of light-duty "
      f"energy), catenary electric highways (35% of heavy-truck energy on {N['ers_km']} km of {N['ers_n']} corridors routed along "
      f"the federal highway network (Natural Earth, 2026) and aligned with the federal passenger-rail programme (SICT, 2025)), battery and range-extended trucks, hydrogen fuel cells and renewable liquids. The "
      f"result is {N['eu_el']} TWh of end-use electricity, {N['eu_h2']} Mt of direct hydrogen and {N['eu_liq']} TWh of liquids, of "
      f"which {N['eu_jet']} TWh must be jet fuel.")
    h2("2.3 Mexican supply resources")
    p("Solar photovoltaics use the capital cost of the Electric Sector Development Plan (USD 1,017 kW-1; SENER, 2025b) and a 28% "
      "single-axis tracking capacity factor typical of Sonora and Chihuahua; onshore wind represents the Isthmus of Tehuantepec and "
      "Tamaulipas (40%). Existing hydropower (30 TWh) and geothermal plants (5.5 TWh plus 9.5 TWh expansion) are dispatchable. "
      "Laguna Verde supplies 12 TWh at its licensed capacity to 2050. New light-water reactors or small modular reactors cost USD 120 "
      "MWh-1. At least 15% of electricity must be firm (hydro, geothermal, nuclear, fusion or storage at USD 55 MWh-1), and solar is "
      "limited to half of generation.")
    p("Land biomass uses residues before new land. Field residues follow national inventories (Valdez-Vázquez et al., 2010; "
      "Molina-Guerrero et al., 2020): 30 Mt dry yr-1 at 35% sustainable removal, priced to include nutrient replacement. Eleven "
      "Mexican agro-industrial streams are now named separately: agave bagasse (about 0.76 Mt wet in 2024; Líder Empresarial, 2025) "
      "and agave leaves left at harvest from the 2.1 Mt of agave used for 583 million L of tequila in 2025 (Líder Empresarial, "
      "2026), surplus bagasse and straw from the 51 Mt of cane milled each year (SHCP, 2025), coffee pulp, cacao pod husk, orange "
      "peel, coconut husk, henequen waste, avocado culls and pits, and orchard prunings. Sugarcane straw is recovered by green "
      "harvesting instead of the pre-harvest burning that contributes about a fifth of fine particles in cane towns such as "
      "Córdoba (Mugica-Álvarez et al., 2024). Remaining processing residues (4.9 Mt), forest residues (6 Mt) and energy cane (10 Mt) "
      "complete the supply. The bamboo and hemp farms follow the U.S. design. Bamboo uses only clumping species, the native Guadua "
      "aculeata (otate) and plantation Bambusa oldhamii already grown in Veracruz and Puebla (Aguirre-Cadena et al., 2018), on "
      "1.25 Mha of degraded pasture and former orchards in four humid regions at 15 t dry ha-1 yr-1. Dual-purpose hemp (grain oil "
      f"plus stalk) is capped at {N['hemp_cap']} Mha in the Bajío and Tamaulipas-Nuevo León; arid Chihuahua, Durango, Sinaloa and "
      "Sonora are excluded because they would need irrigation, and no desalination or desert farming is assumed. Hemp presupposes a "
      "general regulation for industrial hemp below 1% THC, which COFEPRIS has so far granted only through individual licences "
      "following Supreme Court rulings (SCJN, 2025).")
    p("Marine options use native species only: giant kelp (Macrocystis pyrifera) and Eisenia arborea off Baja California "
      "(Ramírez-Valdez et al., 2017; Zertuche-González et al., 2022), Gracilariopsis lemaneiformis in the upper Gulf of California "
      "(Arellano-Carbajal et al., 1999), and Gracilaria (Hydropuntia) cornea with Eucheumatopsis isiformis on the Campeche Bank "
      "(Freile-Pelegrín and Robledo, 1997; López Yllescas et al., 2026). No cultured native strain was found for the Tehuantepec "
      "and Tamaulipas shelves, so those zones are flagged pending a native candidate. Each zone is tied "
      "to offshore wind and harvested by solar-powered Grid Harvesters and battery-sail vessels (Supplementary Material). Pelagic "
      "Sargassum, whose Atlantic biomass reached a record 38 Mt in July 2025 and which reached record arrivals on the Mexican Caribbean coast "
      "in 2026 (MND, 2025; Gaceta UNAM, 2026), can be intercepted off Quintana Roo up to 0.30 Mt dry yr-1, with arsenic removal before HTL.")
    p("Reactor reject heat is sold only to food processors within about 30 km of a hub site that is actually built. Candidate sites "
      "(El Salto in Jalisco, Salamanca, Tula, Cadereyta, Tuxpan, Dos Bocas and Salina Cruz) are opened in that order of reachable "
      "food demand; the number built is the hub count rounded up, and the heat market is re-solved until it is consistent with it. Nineteen uses were defined from national production: drying of "
      "dried chiles (133,868 t), coffee (0.74 Mt of cherry), cacao (28 kt), vanilla, grain and minor crops (SIAP, 2024; INEGI, 2025b); "
      "process steam for tequila (583 million L; Líder Empresarial, 2026), industrial-category mezcal (COMERCAM, 2025), orange-juice "
      "evaporators, sugar mills, milk pasteurization and nixtamalization; absorption cooling for berry (0.89 Mt; Portal Frutícola, "
      "2025), avocado (2.9 Mt; SADER, 2025), lime and vegetable packhouses; night heating of Bajío shade houses; and shrimp hatcheries and by-product meal (269,694 t of farmed shrimp; "
      "CONAPESCA, 2026). Steam at 110-130 °C is raised by heat pumps (coefficient of performance 2.5) and cooling by absorption "
      "chillers (0.7). Each use is valued against the fuel it burns today (LPG, gas, fuel oil, firewood or bagasse) net of heat-pump "
      "electricity, delivery and equipment; only uses with positive value enter the market, and sold heat goes to the highest-value "
      "uses first. Heat-pump electricity is a load on the modelled power system, its buyers pay for it, and its emissions are "
      "subtracted from the CO2 avoided. Tank heat for the Asparagopsis feed supplement (Section 3.7) must be supplied either from "
      "hub reject heat or from heat pumps (coefficient of performance 3), and is costed in the programme. Artisanal and ancestral mezcal keep their direct-fire processes. Food-sector savings are reported beside, not "
      "inside, the transport totals. A nitrogen, phosphorus and potassium balance tracks nutrients removed with residues, bamboo and "
      "hemp, the share returned by each conversion route (HTL aqueous phase and char, gasification ash) and the remainder that must "
      "be bought as fertilizer. Field-residue prices already include nutrient replacement; for bamboo and hemp the purchased "
      "nitrogen, phosphorus and potassium (55% of removal for stalk, all of the seed's nutrients) is charged in the objective, so "
      "nothing is counted twice.")
    h2("2.4 Scenarios")
    p("Eleven scenarios span the renewable-nuclear question (Table II). LC (least cost) allows every option. NNN (no new nuclear) "
      "mirrors current federal policy: Laguna Verde continues but no reactor is added. RE100 retires Laguna Verde and forbids "
      "fossil-gas hydrogen. NUC50 requires at least half of generation from nuclear plants. SOV (energy sovereignty) forbids "
      "imported-gas pyrolysis but allows nuclear. SF (sustainable fission) builds only 950 °C breeder hubs with sulfur-iodine "
      "hydrogen and no gas, at a 25% capital premium. DES (design build) forces the full bamboo, hemp, seaweed and Sargassum programme "
      "of the U.S. design. NEWGEN and NNN_NEWGEN serve transport only from new generation, excluding existing hydropower, "
      "geothermal plants and Laguna Verde, which other users already need. MODAL moves 15% of light-vehicle service to electric "
      "buses, bus rapid transit and metro (at one tenth of the car's energy) and 10% of truck freight to electric rail (at 12%), "
      "with USD 2.5 and 1.5 billion yr-1 of transit and rail cost per 10% shifted. JETQ counts jet fuel only from routes approved "
      "under ASTM D7566 (HEFA, alcohol-to-jet) plus up to 5% co-processing of bio-crude (ASTM D1655). Every route's jet cut "
      "carries USD 10 MWh-1 and 0.8 kg H2 MWh-1 for fractionation, hydro-isomerization and certification. Four further runs add "
      "fusion at USD 150, 100, 80 and 45 MWh-1, capped at 15% of total generation, and a sweep maps the full fusion cost range.")
    h2("2.5 Costs, petroleum counterfactual and emissions")
    p(f"Twelve cost levers (solar and wind capital, firming, transmission, charging, storage, pyrolysis, HTL, gasification, "
      f"electric-highway capital, hydrogen delivery and electrolysis) move from reference values toward lower endpoints by a "
      f"progress fraction f, as in the U.S. model; results are reported at f = 0.75 (target) with reference (f = 0) and strong (f = 1) "
      f"cases. The non-energy ownership differential of a battery car is USD +100 (reference), -250 (target) and -350 (strong) per "
      f"vehicle-year. The continued-petroleum counterfactual supplies the same 2050 services with gasoline, diesel, jet fuel, "
      f"fuel oil, LPG and gas at pre-tax prices derived from the 23 November 2026 national averages (CNE, 2026) net of VAT and the "
      f"applicable IEPS excise quota (for diesel the 0.7981 MXN L-1 left after the weekly stimulus of Acuerdo 173/2026; SHCP, "
      f"2026), converted at the Banco de México FIX rate of 19.92 MXN USD-1 (Banxico, 2026): USD {N['gas_l']} "
      f"L-1 for gasoline and USD {N['dsl_l']} L-1 for diesel. Sensitivities use the mid-2026 exchange rate and 0.7 and 1.3 times "
      f"these prices. Emissions are partial well-to-wheel values: petroleum fuels at 89-96 g CO2e MJ-1, electricity at IPCC median "
      f"life-cycle intensities (Schlömer et al., 2014), pyrolysis including upstream methane leakage, and liquids at route-specific "
      f"intensities.")
    h2("2.6 Nuclear fuel, fusion and uncertainty")
    p(f"Uranium demand assumes 160 t U GWe-1 yr-1 for light-water reactors (WNA, 2025), {N['haleu']} t natural U per GWt-year for "
      f"once-through HTGRs fuelled with 15.5% HALEU at 160 GWd t-1, and {N['brd']} t heavy metal per GWt-year for closed-cycle "
      f"breeders. Mexico's resources are 5,100 t U identified and recoverable below USD 260 kg-1 (NEA and IAEA, 2025), a further "
      f"12,700 t U undiscovered and 150,000 t U in Baja California marine phosphates (IAEA, 2026). No identified thorium resource is "
      f"reported for Mexico (WNA, 2026b). Fusion is treated as firm electricity at a fixed cost per MWh. Uncertainty is explored with "
      f"512 seeded joint draws of cost progress, each lever, the BEV differential (triangular, USD -400 to +600 per vehicle-year, "
      f"mode -200), the value of solid-carbon markets (0-100% of the central value), demand growth, gas price, leakage, reactor "
      f"cost case, biomass yields and light-water reactor cost, solving LC, NNN, RE100, NUC50 and NEWGEN on identical draws. A transition screen "
      f"blends petroleum and alternative costs linearly from 2026 to 2050 with a transition reserve of USD 0, 2.5 or 5 billion yr-1. "
      f"A 2035 screen compares transport emissions on that path with a cut proportional to the unconditional NDC 3.0 range "
      f"(35-41% below 2023 for the economy). Because the model is annual, a representative-day screen (four seasons x 24 h, "
      f"stylized solar, wind, hydro and load profiles) checks the daily storage shifting each solution needs and prices any "
      f"shortfall at the model's storage cost.")
    h("3. Results")
    h2("3.1 Cost and emissions")
    p(f"Every scenario costs less than the cheapest petroleum case at target costs and reduces partial transport emissions by {N['red_min']}-"
      f"{N['red_max']}% (Fig. 1, Table III). Continued petroleum costs USD {N['pet_07']}-{N['pet_13']} billion yr-1 and emits "
      f"{N['pet_em']} Mt CO2e yr-1. The least-cost system costs USD {N['LC_cost']} billion yr-1, USD {N['LC_save']} billion less than "
      f"the 0.7-times petroleum case, and emits {N['LC_em']} Mt CO2e yr-1. Supply costs USD {N['c_supply']} billion, transmission "
      f"USD {N['c_td']} billion and charging USD {N['c_charge']} billion, while the vehicle term is USD {N['c_veh']} billion because "
      f"the target BEV differential is a saving. The economic advantage rests mainly on the roughly fourfold efficiency of electric "
      f"drive. At reference costs the least-cost system costs USD {N['LC_reference']} billion yr-1 and still saves USD "
      f"{N['LC_ref_save']} billion. The saving is, however, conditional on battery cars being cheaper to own than petrol cars: "
      f"with no ownership difference LC costs USD {N['s_bev0']} billion yr-1, the break-even differential is USD +{N['bev_be']} "
      f"per vehicle-year, and at +300 and +600 the system costs USD {N['s_bev300']} and {N['s_bev600']} billion, more than the "
      f"cheapest petroleum case. The 2023 baseline correction raised jet demand from {N['old_jet']} to {N['eu_jet']} TWh in "
      f"2050, and together with the diesel tax correction, fertilizer, jet upgrading and Asparagopsis heat it moved LC from "
      f"USD {N['old_LC']} to {N['LC_cost']} billion yr-1.")
    B.append(("fig", "MX13_Figure_1.png", f"Fig. 1. Annual 2050 cost (a) and partial transport emissions (b) of four continued-petroleum "
              f"cases and seven scenarios without petroleum at target technology costs. The dashed line marks the cheapest petroleum case."))
    h2("3.2 Renewable versus nuclear supply")
    p(f"The least-cost electricity system is {100 - int(N['LC_nuc'])}% renewable: {N['LC_pv']} GW of solar and {N['LC_wind']} GW of "
      f"onshore wind generate most of {N['LC_gen']} TWh (Fig. 2a). Nuclear enters through Laguna Verde and {N['LC_mod']} HTGR "
      f"modules ({N['LC_gwt']} GWt), built not for electricity but for 750 °C heat that lets methane pyrolysis make {N['lc_pyro']} Mt "
      f"of hydrogen and {N['lc_carbon']} Mt of saleable carbon, consuming {N['LC_gas']} Bcf d-1 of imported gas. Removing the option "
      f"of new reactors (NNN) raises cost by USD {N['NNN_dLC']} billion yr-1 and shifts hydrogen to electrolysis; SOV gives an "
      f"identical result, so without imported gas the model builds no new reactors at all. Retiring Laguna Verde as well (RE100) adds "
      f"only a further USD {float(N['RE100_cost']) - float(N['NNN_cost']):.2f} billion yr-1. Forcing half of generation from nuclear plants (NUC50) costs USD {N['NUC50_dLC']} "
      f"billion yr-1 more than LC: {N['NUC50_lwr']} GW of new light-water reactors and {N['NUC50_mod']} HTGR modules replace all "
      f"onshore wind. The breeder system (SF) needs {N['SF_mod']} modules and costs USD {N['SF_dLC']} billion yr-1 more than LC, "
      f"although it has the lowest emissions ({N['SF_em']} Mt CO2e yr-1). The pyrolysis that makes LC cheapest also keeps fossil gas "
      f"in the system: {N['fg_pyro']} TWh yr-1 of pyrolysis feed plus {N['fg_pipe']} TWh of pipeline-compressor gas. The system is "
      f"free of petroleum, not of fossil fuel; SOV, SF and RE100 are the gas-free options.")
    p(f"Land use differs little because bamboo and hemp dominate it: {N['LC_land']} Mha in LC against {N['NNN_land']} Mha in NNN "
      f"(Fig. 2b). Direct footprints of solar, wind and reactors are each about 0.1 Mha or less. The decisive physical differences are "
      f"imported gas, which only the pyrolysis scenarios use, and uranium, which rises from {N['lv_tu']} t U yr-1 (Laguna Verde) to "
      f"{N['nuc_tu']} t U yr-1 in NUC50. In the sensitivity cases LC remains the cheapest scenario throughout; NUC50 matches NNN only "
      f"when reactor costs are low (USD {N['s_lowrx_nuc']} billion) or new light-water reactors cost USD 80 MWh-1 (USD "
      f"{N['s_lwr80_nuc']} billion) (Fig. S3).")
    B.append(("fig", "MX13_Figure_2.png", "Fig. 2. Electricity generation by source (a) and four comparison metrics (b): cost above the "
              "least-cost scenario, land for solar, wind, bamboo and hemp, imported gas for methane pyrolysis and uranium demand."))
    h2("3.3 Renewable liquids from bamboo, hemp and residues")
    p(f"Liquid fuels for aviation, shipping, range extenders and residual vehicles total {N['LC_liq']} TWh yr-1 in every scenario. In "
      f"LC, HTL of land biomass supplies {N['htl_twh']} TWh, cane ethanol {N['eth_twh']} TWh and hemp-seed oil {N['hempoil_twh']} TWh "
      f"(Fig. 3). The biomass comes from {N['bam_mt']} Mt of bamboo on {N['bam_mha']} Mha, {N['hemp_mt']} Mt of hemp stalk on "
      f"{N['hemp_mha']} Mha, {N['res_mt']} Mt of field residues and {N['agro_mt']} Mt of processing and agro-industrial residues, "
      f"including {N['straw_mt']} Mt of sugarcane straw and {N['agave_mt']} Mt of agave bagasse and leaves. Both dedicated crops are "
      f"used to their regional caps in LC; without hemp the least-cost system costs USD {N['s_nohemp_lc']} billion yr-1. Keeping hemp "
      f"off arid land costs USD {N['s_aridhemp_d']} billion yr-1 relative to the earlier 1.2 Mha design, and without the named "
      f"agro-industrial residues the cost rises by USD {N['s_nonamed_d']} billion yr-1 and emissions to {N['s_nonamed_em']} Mt CO2e "
      f"yr-1. Offshore seaweed and Sargassum are not selected at least cost; the design "
      f"build adds {N['DES_osw']} GW of offshore wind with farmed seaweed and 0.30 Mt of Sargassum at USD {N['DES_dLC']} billion yr-1 "
      f"above LC (Figs. S7, S8).")
    B.append(("fig", "MX13_Figure_3.png", "Fig. 3. Renewable liquid fuel by conversion route (a) and land biomass used by feedstock (b)."))
    h2("3.4 Domestic uranium and thorium")
    p(f"Mexico's identified uranium would fuel Laguna Verde ({N['lv_tu']} t U yr-1) for {N['lv_yrs']} years, the least-cost fleet "
      f"for {N['lc_yrs']} years and the nuclear-led fleet for {N['nuc_yrs']} years (Fig. 4, Table IV). Adding undiscovered resources "
      f"extends NUC50 to {N['nuc_yrs_und']} years and the Baja California phosphates to {N['nuc_yrs_ph']} years, close to one plant "
      f"life, if uranium recovery from phosphate became economic. A nuclear-led Mexico would therefore import fuel, as Laguna "
      f"Verde does today. Breeders change the arithmetic: the SF fleet consumes only {N['sf_new']} t of fertile metal per year, "
      f"which identified resources could supply for {N['sf_new_yrs']} years, but its {N['sf_gwe']} GWe would need about {N['sf_pu']} "
      f"t of start-up plutonium, whereas Laguna Verde's spent fuel may hold about {N['lv_pu']} t, enough for {N['lv_pu_gwe']} GWe. "
      f"Thorium cannot be counted: allanite and monazite occurrences in Oaxaca and other states are known but no resource has been "
      f"quantified.")
    B.append(("fig", "MX13_Figure_4.png", "Fig. 4. Years of 2050 reactor fuel that Mexican uranium resources could supply in each "
              "scenario with nuclear plants. The dashed line marks a 60-year plant life."))
    h2("3.5 Fusion")
    p(f"Fusion is selected only when its electricity costs USD {N['fus_lc']} MWh-1 or less in LC and NNN, and USD {N['fus_re']} "
      f"MWh-1 or less in RE100 (Fig. 5). At USD 30 MWh-1 it would supply {N['fus_gw30']} GW and save USD {N['fus_save30']} billion "
      f"yr-1, about 4% of system cost. These thresholds lie at the optimistic end of published projections: Monte Carlo studies place "
      f"mature fusion at USD 110-144 MWh-1 (Böhnlein et al., 2026), and a bottom-up study of an ARC-class tokamak plant estimates USD "
      f"140-550 MWh-1 (Araiinejad, 2024). Recent progress is real (NIF yield of 8.6 MJ from 2.08 MJ of laser energy; LLNL, 2026), "
      f"but ITER now plans deuterium-tritium operation in 2039 (ITER Organization, 2024) and the first commercial plants abroad "
      f"target the late 2020s and early 2030s. For Mexico's 2050 transport system fusion is an option to monitor, not a pillar.")
    B.append(("fig", "MX13_Figure_5.png", "Fig. 5. Change in 2050 system cost (a) and fusion capacity selected (b) as a function of "
              "fusion electricity cost for three policy cases. The grey band shows the mature-cost range of Böhnlein et al. (2026); "
              "the dashed line marks USD 45 MWh-1."))
    h2("3.6 Uncertainty and transition")
    p(f"Across 512 joint draws the least-cost system costs USD {N['j_LC_cost_p5']}-{N['j_LC_cost_p95']} billion yr-1 (5th-95th "
      f"percentile; median {N['j_LC_cost_p50']}) and saves USD {N['j_LC_saving_p5']} to {N['j_LC_saving_p95']} billion yr-1 against "
      f"the cheapest petroleum case of each draw; {N['j_LC_share']}% of LC draws, {N['j_NNN_share']}% of NNN draws and "
      f"{N['j_NUC50_share']}% of NUC50 draws save money (Fig. 6a, Table V). The losing draws are those with adverse battery-car "
      f"ownership costs, which the wider range of this version admits. The premium of excluding "
      f"new nuclear is USD {N['j_NNN_d_p5']}-{N['j_NNN_d_p95']} billion yr-1, of renewable-only supply USD {N['j_RE100_d_p5']}-"
      f"{N['j_RE100_d_p95']} billion, of serving transport from new generation only USD {N['j_NEWGEN_d_p5']}-{N['j_NEWGEN_d_p95']} "
      f"billion, and of a nuclear-led system USD {N['j_NUC50_d_p5']}-{N['j_NUC50_d_p95']} billion. In the "
      f"transition screen at 0.7 times petroleum prices, sustained annual savings begin in {N['tr07_0']}, {N['tr07_25']} or "
      f"{N['tr07_5']} for reserves of USD 0, 2.5 or 5 billion yr-1, and discounted savings to 2050 are USD {N['tr07_d0']}-"
      f"{N['tr07_d5']} billion (Fig. 6b).")
    B.append(("fig", "MX13_Figure_6.png", "Fig. 6. (a) Saving against the cheapest petroleum case in 512 joint draws; bars show median "
              "and 5th-95th percentiles. (b) Annual saving of a gradual 2026-2050 transition against 0.7-times petroleum prices for "
              "three transition reserves."))
    h2("3.7 Agricultural methane and the national system")
    p(f"The methane programme (Asparagopsis feed supplement, {N['asp_kt']} kt dry yr-1, and digestion of confined manure and "
      f"wastewater) abates {N['meth_tot']} Mt CO2e yr-1 at USD {N['meth_cost']} billion yr-1, starting from enteric emissions that "
      f"national modelling places at about 2 Tg CH4 yr-1 (Castelán-Ortega et al., 2014). Its {N['asp_twh']} TWh yr-1 of tank heat "
      f"comes {N['asp_hub']} TWh from hub reject heat and {N['asp_hp']} TWh from heat pumps using {N['asp_hpel']} TWh of "
      f"electricity, both now costed. Figure 7 maps the least-cost system.")
    B.append(("fig", "MX13_Figure_7.png", "Fig. 7. Schematic national system for the least-cost scenario on Natural Earth 10m "
              "(1:10,000,000 scale) coastline and federal highways; the map is schematic, not an engineering alignment. Filled hexagons "
              "are the hub sites built in LC and open ones candidates; dashed boxes are candidate offshore wind and seaweed zones not "
              "selected in LC. Bamboo and hemp states are hatched."))
    h2("3.8 Reactor heat for Mexican food processing")
    p(f"The nineteen food uses need {N['ag_nat']} TWh yr-1 of heat or cooling nationally, of which {N['ag_reach']} TWh lies within "
      f"reach of a hub site (Fig. 8a). Uses that replace LPG, fuel oil or firewood are worth most: nixtamalization "
      f"(USD {N['ag_nix_val']} per MWh of reject heat), crop drying (USD {N['ag_dry_val']}) and tequila steam (USD {N['ag_teq_val']}); "
      f"heat that replaces gas in Bajío shade houses is worth less but remains positive. "
      f"Absorption cooling loses USD {str(N['ag_cool_val']).lstrip('-')} per MWh against electric chillers on a clean grid, and "
      f"sugar-mill steam loses USD {str(N['ag_sugar_val']).lstrip('-')} because mills already burn their own bagasse (Fig. 8b). "
      f"The least-cost system builds hubs at {N['sites_n']} sites ({N['sites_names']}), which reach {N['sites_share']}% of the "
      f"positive-value market. They sell {N['ag_sold']} TWh of reject heat (against {N['old_heat']} TWh when all seven sites were "
      f"assumed open), delivering "
      f"{N['ag_deliv']} TWh: {N['ag_teq']} TWh of tequila steam, {N['ag_shade']} TWh to Bajío shade houses and {N['ag_nix']} TWh "
      f"to masa mills, with smaller amounts for chile, coffee and cacao drying. This displaces {N['ag_fuel']} TWh of fuel and "
      f"{N['ag_co2']} Mt CO2 yr-1 gross; after the {N['ag_hp']} TWh of heat-pump electricity the net saving is {N['ag_co2_net']} Mt "
      f"({N['ag_co2_grid']} Mt if that electricity came from today's grid), with a net value of USD {N['ag_val']} million yr-1 to "
      f"the food sector. The amount is small "
      f"because most producers lie far from a hub site, not because heat is short: the least-cost modules reject "
      f"{N['ag_lc_supply']} TWh of usable heat. The remaining drying demand is better met by solar heat-pump dryers on farms, which "
      f"this screen does not model.")
    p(f"The nutrient balance shows that the least-cost system removes {N['nu_rem_n']} kt N, {N['nu_rem_p']} kt P and "
      f"{N['nu_rem_k']} kt K yr-1 with residues, bamboo and hemp. HTL returns {N['nu_rec_n']} kt N, {N['nu_rec_p']} kt P and "
      f"{N['nu_rec_k']} kt K in its aqueous phase and char, leaving {N['nu_buy_n']} kt N, {N['nu_buy_p']} kt P and {N['nu_buy_k']} kt K "
      f"to buy as fertilizer (USD {N['nu_cost']} billion yr-1 at assumed prices). The part due to bamboo and hemp is charged in the "
      f"system cost; the part due to field residues is already inside their delivered price.")
    B.append(("fig", "MX13_Figure_8.png", "Fig. 8. Reactor reject heat for food processing. (a) Heat or cooling demand for the whole "
              "country, within 30 km of a hub site and served in the least-cost and nuclear-led scenarios (log scale). (b) Net value "
              "per MWh of reject heat against the fuel each use burns today."))
    h2("3.9 Robustness: generation, carbon, jet fuel, modal shift and the 2035 milestone")
    p(f"Serving transport only from new generation (NEWGEN), so that existing hydropower, geothermal plants and Laguna Verde stay "
      f"with their current users, raises LC cost by USD {N['NEWGEN_dLC']} billion yr-1 and builds more HTGR hubs; without new "
      f"nuclear the same rule adds USD {float(N['NNN_NEWGEN_cost']) - float(N['LC_cost']):.2f} billion. Valuing existing plants at a "
      f"USD 70 MWh-1 opportunity cost instead adds USD {N['s_opp_d']} billion, and doubling transmission and distribution with a "
      f"USD 10 MWh-1 remote-renewable adder adds USD {N['s_tx_d']} billion (Table S5). The representative-day screen finds that the "
      f"annual solution needs up to {N['h_LC_max']} GWh d-1 of storage shifting in summer for LC ({N['h_NNN_max']} for NNN) that the "
      f"annual programme did not buy; pricing {N['h_LC_twh']} TWh yr-1 of shifting at the model's storage cost adds USD "
      f"{N['h_LC_add']} billion yr-1 (LC total USD {N['h_LC_tot']} billion; NNN USD {N['h_NNN_tot']} billion), with curtailment "
      f"near {N['h_LC_curt']}% (Fig. S9b). The profiles are stylized, so this is a check of order of magnitude, not dispatch.")
    p(f"Solid carbon from pyrolysis earns USD {N['c_rev']} billion yr-1 in LC. With no market value the system costs USD "
      f"{N['s_c0_d']} billion more, with a quarter of the value USD {N['s_c25_d']} billion more, and if all carbon goes to permanent "
      f"storage USD {N['s_cst_d']} billion more; LC remains the cheapest scenario in each case. If carbon black, metallurgical "
      f"carbon and other products were burned or oxidized at end of life without displacing fossil carbon, up to {N['c_eol']} Mt "
      f"CO2 yr-1 would return to the air, which the partial boundary does not count. Restricting jet fuel to ASTM-approved routes "
      f"plus 5% co-processing (JETQ) adds USD {N['JETQ_dLC']} billion yr-1 and raises emissions to {N['JETQ_em']} Mt CO2e yr-1, "
      f"because hydrothermal bio-crude is not yet an approved jet blendstock. Moving 15% of car service to public transport and 10% "
      f"of truck freight to rail (MODAL) lowers energy use and emissions ({N['MODAL_em']} Mt CO2e yr-1) but, at the assumed transit "
      f"and rail cost of USD {N['c_modal']} billion yr-1 and without valuing time, congestion or air quality, costs USD "
      f"{N['MODAL_dLC']} billion more than LC.")
    p(f"On the way to 2050, a linear 2026-2050 adoption path cuts well-to-wheel transport emissions from {N['ndc_e23']} Mt CO2e in "
      f"2023 to {N['ndc_lin']} Mt in 2035, {N['ndc_lin_cut']}% lower. A cut proportional to the unconditional NDC 3.0 range "
      f"(SEMARNAT, 2025) would require {N['ndc_t_hi']}-{N['ndc_t_lo']} Mt, which needs {N['ndc_x_lo']}-{N['ndc_x_hi']}% of the "
      f"fleet and fuel system converted by 2035 instead of {N['ndc_x_lin']}% (Fig. S9a). Because the alternative system is cheaper "
      f"per year than petroleum at target costs, the faster path also raises the discounted saving to 2050, from USD "
      f"{N['ndc_d_lin']} to {N['ndc_d_ndc']} billion. NDC 3.0 does not set a separate transport target in this form; the "
      f"proportional cut is our reading.")
    h("4. Discussion")
    p("The renewable-nuclear comparison for Mexico differs from that for the United States in one important way: firm low-carbon "
      "heat has value mainly as an enabler of methane pyrolysis, and pyrolysis depends on imported U.S. gas. Where gas import is "
      "excluded for reasons of energy security, the least-cost system builds no new reactors and the cost of current policy "
      f"(USD {N['j_NNN_d_p5']}-{N['j_NNN_d_p95']} billion yr-1 in the joint draws) is small compared with the saving from leaving petroleum. Conversely, a "
      "nuclear-led programme is affordable relative to petroleum but would not be domestically fuelled, and a domestically fuelled "
      "breeder programme would require imported or reprocessed fissile material and a fuel-cycle industry that Mexico does not have.")
    p("For the atmosphere the outcome is robust: every scenario lowers partial transport emissions by about 90% or more, and the "
      "difference between the cheapest and cleanest scenarios (LC versus SF) is "
      f"{float(N['LC_em']) - float(N['SF_em']):.1f} Mt CO2e yr-1. Because electrification removes "
      "tailpipe combustion from Mexico City, Guadalajara and Monterrey, the change is also expected to reduce urban NOx, volatile "
      "organic compounds and fine particles, although this screen does not quantify them. A regional air-quality study with the "
      "national emission inventory would be the natural next step. Two co-benefits are atmospheric as well: green harvesting of "
      f"sugarcane removes open burning of {N['straw_mt']} Mt of straw a year, and reactor steam and drying heat displace LPG, fuel "
      "oil and firewood in distilleries, masa mills and dryers. Energy security improves most in the gas-free scenarios: LC "
      f"removes petroleum imports but keeps about {N['fg_tot']} TWh yr-1 of mostly imported gas, which SOV, SF and RE100 avoid at "
      f"USD {N['SOV_dLC']}, {N['SF_dLC']} and {N['RE100_dLC']} billion yr-1.")
    p("Several limits apply. The model is an annual national screen; hourly adequacy is checked only with stylized representative "
      "days, transmission only as a cost adder, and siting only through candidate sites. Costs are conditional on learning that has "
      "not yet occurred, and the battery-car ownership differential decides whether the system saves money. Residue removal limits, bamboo and hemp yields and seaweed productivity have not been validated in the field in "
      "Mexico, and hemp requires a regulatory framework. The 30 km heat reach, heat intensities and market shares of the food uses "
      "are assumptions, and two seaweed zones still lack a confirmed native cultivated species. Sargassum contains arsenic and heavy metals that must be removed before "
      "HTL or land application of residues. The partial emission boundary omits vehicle manufacture and land-use change.")
    h("5. Conclusions")
    p(f"A transport system without petroleum for Mexico in 2050 could cost USD {N['LC_cost']} billion yr-1 at conditional target costs, "
      f"below every petroleum case tested, while cutting transport emissions from {N['pet_em']} to {N['LC_em']} Mt CO2e yr-1, "
      f"provided battery cars become no more than USD {N['bev_be']} per year dearer to own than petrol cars. "
      f"Renewables are the backbone in every cost-effective scenario; nuclear power adds value mainly as process heat, and its "
      f"exclusion costs about USD {N['NNN_dLC']} billion yr-1. Mexico's known uranium cannot sustain a nuclear-led fleet, and fusion "
      f"would need to reach about USD {N['fus_lc']}-{N['fus_re']} MWh-1 to matter. Bamboo, hemp on non-arid land and crop and "
      f"agro-industrial residues can supply the remaining liquid fuels, and reactor reject heat is most useful to Mexican tequila, "
      f"masa and drying operations near the hubs. Meeting a proportional share of NDC 3.0 by 2035 requires adoption well ahead "
      f"of a linear path.")
    return B


def tables(N):
    S = N["S"]; sc = S["scenarios"]; A = N["A"]
    T = []
    T.append(("Table I. Main Mexican inputs and sources.", ["Input", "Value", "Source"], [
        ["Transport final energy, 2023", "2,567.72 PJ (48.8% of final energy)", "SENER (2025a), Table 3.17"],
        ["Road / aviation / rail and navigation, 2023", f"{N['b_road']} / {N['b_air']} / {N['b_resid']} PJ", "SENER (2025a), Table 3.17"],
        ["Gasoline / diesel share of transport energy", "62.9% / 27%", "SENER (2025a)"],
        ["Diesel IEPS cuota, 21-27 Nov 2026", "0.7981 MXN L-1 (stimulus 89.16%)", "SHCP (2026)"],
        ["NDC 3.0, 2035 net emissions", "364-404 Mt CO2e (unconditional)", "SEMARNAT (2025)"],
        ["Total GHG 2022 (excl. LULUCF); road share", "757.29 Mt CO2e; 23.7%", "INECC (2025)"],
        ["Registered motor vehicles, 2024", "61.26 million", "INEGI (2025a)"],
        ["Solar PV capital cost", "USD 1,017 kW-1", "SENER (2025b)"],
        ["Laguna Verde", "1,552 MWe net; licences to 2050/2055", "WNA (2026a)"],
        ["Gas import share, 2025", "~77% of demand", "MBN (2026)"],
        ["Identified uranium (<USD 260 kg-1)", "5,100 t U", "NEA and IAEA (2025)"],
        ["Undiscovered U; phosphate U", "12,700 t U; 150,000 t U", "IAEA (2026)"],
        ["Crop residues generated", "75.73 Mt dry (60.13 primary)", "Valdez-Vázquez et al. (2010)"],
        ["Pre-tax gasoline / diesel, Nov 2026", f"USD {N['gas_l']} / {N['dsl_l']} L-1", "CNE (2026); Banxico (2026)"],
        ["Tequila production, 2025; agave used", "583 million L; 2.1 Mt", "Líder Empresarial (2026)"],
        ["Sugarcane milled (2018-2024 mean)", "50.98 Mt yr-1", "SHCP (2025)"],
        ["Farmed shrimp, 2025", "269,694 t", "CONAPESCA (2026)"],
        ["2050 service growth", "x1.30 (1.10-1.50)", "Assumption"]]))
    T.append(("Table II. Scenario definitions.", ["Code", "New nuclear", "Laguna Verde", "Gas pyrolysis", "Other rule"], [
        ["LC", "Allowed", "Operating", "Allowed", "-"], ["NNN", "None", "Operating", "Allowed", "Current federal policy"],
        ["RE100", "None", "Retired", "None", "Renewable-only"], ["NUC50", "Allowed", "Operating", "Allowed", "Nuclear >= 50% of generation"],
        ["SOV", "Allowed", "Operating", "None", "No imported-gas hydrogen"],
        ["SF", "Breeder hubs only", "Operating", "None", "950 °C, sulfur-iodine H2, nuclear >= 50%"],
        ["DES", "Allowed", "Operating", "Allowed", "Full bamboo, hemp, seaweed, Sargassum"],
        ["NEWGEN", "Allowed", "Not used", "Allowed", "No existing hydro or geothermal for transport"],
        ["NNN_NEWGEN", "None", "Not used", "Allowed", "NNN with new generation only"],
        ["MODAL", "Allowed", "Operating", "Allowed", "15% car service to transit, 10% freight to rail"],
        ["JETQ", "Allowed", "Operating", "Allowed", "Jet only from ASTM D7566 routes + 5% co-processing"]]))
    rows = []
    for k in ("LC", "NNN", "RE100", "NUC50", "SOV", "SF", "DES", "NEWGEN", "NNN_NEWGEN", "MODAL", "JETQ"):
        rows.append([k, N[f"{k}_cost"], N[f"{k}_save"], N[f"{k}_em"], N[f"{k}_nuc"], N[f"{k}_pv"], N[f"{k}_wind"], N[f"{k}_mod"],
                     N[f"{k}_lwr"], N[f"{k}_gas"], N[f"{k}_land"]])
    T.append(("Table III. 2050 results at target costs. Saving is against the cheapest petroleum case "
              f"(USD {N['pet_low']} billion yr-1).",
              ["Scenario", "Cost (USD bn yr-1)", "Saving (USD bn yr-1)", "Emissions (Mt CO2e yr-1)", "Nuclear (%)", "Solar (GW)",
               "Wind (GW)", "HTGR modules", "New LWR (GW)", "Gas (Bcf d-1)", "Land (Mha)"], rows))
    nf = {r["scenario"]: r for r in A["nuclear_fuel"]["rows"]}
    rows = []
    for k in ("LC", "NNN", "NUC50", "SF", "DES"):
        r = nf[k]
        rows.append([k, r["fuel_cycle"], f"{r['uranium_t_per_yr']:,.0f}", f"{r['years_identified_5100t']:.1f}",
                     f"{r['years_incl_undiscovered']:.1f}", f"{r['years_incl_phosphate']:,.0f}"])
    T.append(("Table IV. Uranium demand in 2050 and years of supply from Mexican resources.",
              ["Scenario", "Fuel cycle", "U demand (t yr-1)", "Identified (yr)", "+ undiscovered (yr)", "+ phosphate (yr)"], rows))
    rows = []
    for k in ("LC", "NNN", "RE100", "NUC50", "NEWGEN"):
        rows.append([k, N[f"j_{k}_cost_p5"], N[f"j_{k}_cost_p50"], N[f"j_{k}_cost_p95"], N[f"j_{k}_saving_p5"], N[f"j_{k}_saving_p50"],
                     N[f"j_{k}_saving_p95"], N[f"j_{k}_share"]])
    T.append(("Table V. Joint uncertainty, 512 conditional draws (USD billion yr-1).",
              ["Scenario", "Cost p5", "Cost p50", "Cost p95", "Saving p5", "Saving p50", "Saving p95", "Draws saving (%)"], rows))
    return T


REFERENCES = [
    'ASTM International. 2025. ASTM D7566, Standard specification for aviation turbine fuel containing synthesized hydrocarbons; and ASTM D1655, Standard specification for aviation turbine fuels (co-processing allowance). ASTM International, West Conshohocken.',
    'Abou-Jaoude A, et al. 2024. Literature review of advanced reactor cost estimates. INL/RPT-23-72972. Idaho National Laboratory, Idaho Falls.',
    'Aguirre-Cadena JF, Cadena-Iñiguez J, Ramírez-Valverde B, Juárez-Sánchez JP, Caso-Barrera L, Martínez-Carrera D. 2018. Sistemas de producción de bambú (Guadua angustifolia Kunth y Bambusa oldhamii Munro) en la Sierra Nororiental de Puebla, México. Agroproductividad 11(8): 167-175.',
    "Araiinejad L. 2024. Techno-economic analysis of deuterium-tritium magnetic confinement fusion power plants. Master's thesis. Massachusetts Institute of Technology, Cambridge. https://hdl.handle.net/1721.1/157003",
    'Arellano-Carbajal F, Pacheco-Ruíz I, Correa-Díaz F. 1999. Seasonal variation in agar yield and quality of Gracilariopsis lemaneiformis (Bory) Dawson, Acleto et Foldvik, from the Gulf of California, Mexico. Ciencias Marinas 25. https://doi.org/10.7773/cm.v25i1.654',
    "Banks M. 2025. China's Experimental Advanced Superconducting Tokamak smashes fusion confinement record. Physics World, 23 January 2025 (update 20 February 2025 on WEST, 1,336 s).",
    'Banxico. 2026. Tipo de cambio FIX, 11 de diciembre de 2026. Banco de México. https://www.banxico.org.mx',
    'Böhnlein S, Böse F, von Hirschhausen C, Kemfert C, Wimmers A. 2026. Too cheap to meter? A stochastic analysis of projected future fusion costs. arXiv:2606.26536.',
    'Castelán-Ortega OA, Ku-Vera JC, Estrada-Flores JG. 2014. Modeling methane emissions and methane inventories for cattle production systems in Mexico. Atmósfera 27(2): 185-191.',
    'Chávez-Baeza C, Sheinbaum-Pardo C. 2014. Sustainable passenger road transport scenarios to reduce fuel consumption, air pollutants and GHG (greenhouse gas) emissions in the Mexico City Metropolitan Area. Energy 66: 624-634. https://doi.org/10.1016/j.energy.2013.12.047',
    'CNE. 2026. Precios promedio nacionales de gasolinas y diésel, 23 de noviembre de 2026. Comisión Nacional de Energía, Mexico City.',
    'COMERCAM. 2025. Informe estadístico 2025. Consejo Mexicano Regulador de la Calidad del Mezcal, Oaxaca.',
    'CONAPESCA. 2026. Anuario estadístico de acuacultura y pesca 2025. Comisión Nacional de Acuacultura y Pesca, Mazatlán.',
    'Freile-Pelegrín Y, Robledo D. 1997. Influence of alkali treatment on agar from Gracilaria cornea from Yucatán, México. Journal of Applied Phycology 9: 533-539.',
    'Gaceta UNAM. 2026. El sargazo alcanza niveles históricos en el Caribe mexicano. Universidad Nacional Autónoma de México. https://www.gaceta.unam.mx',
    'Huangfu Q, Hall JAJ. 2018. Parallelizing the dual revised simplex method. Mathematical Programming Computation 10: 119-142. https://doi.org/10.1007/s12532-017-0130-5',
    'IAEA. 2026. UThDEPO country profile: Mexico. International Atomic Energy Agency, Vienna. https://infcis.iaea.org/UTHDEPO',
    'INECC. 2025. Inventario Nacional de Emisiones de Gases y Compuestos de Efecto Invernadero 1990-2022. Instituto Nacional de Ecología y Cambio Climático, Mexico City.',
    'INEGI. 2025a. Vehículos de motor registrados en circulación 2024. Instituto Nacional de Estadística y Geografía, Aguascalientes.',
    'INEGI. 2025b. Estadísticas a propósito del Día Mundial de la Agricultura (Censo Agropecuario 2022). Comunicado de prensa 124/25. Instituto Nacional de Estadística y Geografía, Aguascalientes.',
    'ITER Organization. 2024. New baseline to prioritize robust start to exploitation. Press conference summary, July 2024. Saint-Paul-lez-Durance.',
    'LLNL. 2026. Annual Report 2025: National Ignition Facility. Lawrence Livermore National Laboratory, Livermore.',
    'Líder Empresarial. 2025. Bagazo, ¿el futuro combustible del tequila? Líder Empresarial, Guadalajara, 15 October 2025.',
    'Líder Empresarial. 2026. Tequila: de 104 a 583 millones de litros, así creció la industria mexicana. Líder Empresarial, Guadalajara.',
    'López Yllescas M, Vázquez-Delfín EF, Fagundo-Mollineda A, Freile-Pelegrín Y, Muñiz-Salazar R, Roberson LM, Robledo D. 2026. Cultivation potential of the tropical carrageenophyte Eucheumatopsis isiformis (Solieriaceae, Rhodophyta) from Yucatán, Mexico. PLoS ONE.',
    'MBN. 2026. Mexico cuts gasoline import dependency; natural gas imports grow. Mexico Business News, Mexico City.',
    'Mendoza-Sánchez JF, Aburto-Barrera JB, Gradilla-Hernández LA. 2023. Inventario de emisiones en los corredores de transporte carretero en México 2023. Publicación Técnica 767. Instituto Mexicano del Transporte, Sanfandila.',
    'MND. 2025. From nuisance to raw material: trying to solve the sargassum crisis. Mexico News Daily, Mexico City.',
    'Molina-Guerrero CE, Sánchez A, Vázquez-Núñez E. 2020. Energy potential of agricultural residues generated in Mexico and their use for butanol and electricity production under a biorefinery configuration. Environmental Science and Pollution Research 27. https://doi.org/10.1007/s11356-020-08430-y',
    'Mugica-Álvarez V, Millán-Vázquez F, Figueroa-Lara JJ, Valle-Hernández BL, Querol X, Hernández-Rosas F. 2024. Fine particles composition and emission chemical profiles from sugarcane production for source reconciliation applying the chemical mass balance. Journal of the Mexican Chemical Society 68: 576-592. https://doi.org/10.29356/jmcs.v68i4.2280',
    'Natural Earth. 2026. 1:10m cultural and physical vectors (roads, coastline, admin-1). Public domain. https://www.naturalearthdata.com',
    'NEA and IAEA. 2025. Uranium 2024: Resources, production and demand. OECD Nuclear Energy Agency, Paris.',
    'Portal Frutícola. 2025. México apuesta por consolidarse como potencia mundial en berries. Portal Frutícola, 10 December 2025.',
    'Ramírez-Valdez A, Palleiro-Nayar J, Parnell PE, Reed DC, Sosa-Nishizaki O, Torre J, Torres-Moye G, et al. 2017. Mexico-California bi-national initiative of kelp forest ecosystems and fisheries. UC-Mexico Initiative white paper. University of California, San Diego.',
    'S&P Global. 2025. Helion Energy breaks ground on fusion power plant, slated to be online in 2028. S&P Global Commodity Insights, 30 July 2025.',
    'SADER. 2025. Panorama Agroalimentario 2025. Secretaría de Agricultura y Desarrollo Rural, Mexico City.',
    'Schlömer S, Bruckner T, Fulton L, Hertwich E, McKinnon A, Perczyk D, Roy J, Schaeffer R, Sims R, Smith P, Wiser R. 2014. Annex III: Technology-specific cost and performance parameters. In: Climate change 2014: Mitigation of climate change (Edenhofer O, et al., Eds.). Cambridge University Press, Cambridge, 1329-1356.',
    'SCJN. 2025. Amparo directo en revisión 4400/2024. Suprema Corte de Justicia de la Nación, Mexico City.',
    'SENER. 2025a. Balance Nacional de Energía 2023. Secretaría de Energía, Mexico City.',
    'SENER. 2025b. Plan de Desarrollo del Sector Eléctrico 2025-2039. Secretaría de Energía, Mexico City.',
    'SEMARNAT. 2025. Actualización de la Contribución Determinada a nivel Nacional 3.0 de México. Secretaría de Medio Ambiente y Recursos Naturales, Mexico City. https://unfccc.int/sites/default/files/2025-11/NDC%203.0%20Me%CC%81xico_spanish.pdf',
    'SHCP. 2025. Cuenta Pública 2024, Tomo VII: Comité Nacional para el Desarrollo Sustentable de la Caña de Azúcar. Secretaría de Hacienda y Crédito Público, Mexico City.',
    'SHCP. 2026. Acuerdo 173/2026 por el que se dan a conocer los porcentajes, los montos del estímulo fiscal, las cuotas disminuidas del impuesto especial sobre producción y servicios, así como las cantidades por litro aplicables a los combustibles, 21-27 November 2026. Diario Oficial de la Federación, Mexico City.',
    'SIAP. 2024. Sistema de Información Agroalimentaria de Consulta (SIACON). Servicio de Información Agroalimentaria y Pesquera, Mexico City.',
    'SICT. 2025. Programa Sectorial de Infraestructura, Comunicaciones y Transportes 2025-2030. Secretaría de Infraestructura, Comunicaciones y Transportes, Mexico City.',
    'Solís Ávila JC, Sheinbaum Pardo C. 2016. Consumo de energía y emisiones de CO2 del autotransporte en México y escenarios de mitigación. Revista Internacional de Contaminación Ambiental 32(1): 7-23. SciELO S0188-49992016000100007.',
    'Sánchez-Bastardo N, Schlögl R, Ruland H. 2021. Methane pyrolysis for zero-emission hydrogen production: a potential bridge technology from fossil fuels to a renewable and sustainable hydrogen economy. Industrial & Engineering Chemistry Research 60: 11855-11881. https://doi.org/10.1021/acs.iecr.1c01679',
    'Valdez-Vázquez I, Acevedo-Benítez JA, Hernández-Santiago C. 2010. Distribution and potential of bioenergy resources from agricultural activities in Mexico. Renewable and Sustainable Energy Reviews 14: 2147-2153.',
    "Virginia Office of the Governor. 2024. Governor Glenn Youngkin announces world's first commercial fusion power plant. Press release, 17 December 2024. Richmond.",
    'Virtanen P, Gommers R, Oliphant TE, et al. 2020. SciPy 1.0: fundamental algorithms for scientific computing in Python. Nature Methods 17: 261-272. https://doi.org/10.1038/s41592-019-0686-2',
    'Wendt DS, Knighton LT, Boardman RD. 2022. High-temperature steam electrolysis process performance and cost estimates. INL/RPT-22-66117. Idaho National Laboratory, Idaho Falls.',
    'WNA. 2025. Supply of uranium. World Nuclear Association, London.',
    'WNA. 2026a. Nuclear power in Mexico. World Nuclear Association, London.',
    'WNA. 2026b. Thorium. World Nuclear Association, London.',
    'Wright TP. 1936. Factors affecting the cost of airplanes. Journal of the Aeronautical Sciences 3: 122-128.',
    'Zertuche-González JA, Sandoval-Gil JM, Sánchez-Barredo M, Altamirano-Gómez Z, Guzmán-Calderón JM, Rangel-Mendoza LK, Ladah LB, Cruz-López R, Yarish C. 2022. Eisenia arborea (Areschoug) domestication and mariculture development on the Pacific coast of Baja California, México. Frontiers in Marine Science 9: 932534. https://doi.org/10.3389/fmars.2022.932534',
]
