"""Nature Energy Article text, MX V1.3 (English). Author-year citations are written here and converted to numbered,
superscript references in order of first appearance by cite(). Every result is formatted from model outputs (N)."""
import re
from mx_text_en import REFERENCES, body as en_body

TITLE = "Renewable, fission and fusion pathways to transport without petroleum in Mexico"


def abstract(N):
    return (f"Transport uses half of Mexico's final energy and is central to its 2035 climate pledge. Here we use an open "
            f"least-cost model of Mexico's 2050 transport energy system to compare renewable, fission and fusion supply for a fleet "
            f"without petroleum. A mostly renewable system costs US${N['LC_cost']} billion yr-1, against US${N['pet_low']}-"
            f"{N['pet_high']} billion for petroleum, and cuts partial transport emissions by {N['LC_red'].split('.')[0]}%, provided "
            f"battery cars cost no more than US${N['bev_be']} per year more to own than combustion cars. Nuclear power is useful "
            f"mainly as heat for methane pyrolysis: excluding new reactors adds US${N['NNN_dLC']} billion yr-1 and a 50% nuclear mix "
            f"US${N['NUC50_dLC']} billion, and Mexico's identified uranium would fuel such a fleet for {N['nuc_yrs']} years. Fusion "
            f"matters only below US${N['fus_lc']}-{N['fus_re']} MWh-1. Matching a proportional share of the 2035 pledge needs "
            f"{N['ndc_x_lo']}-{N['ndc_x_hi']}% of the system converted by 2035, well ahead of a linear path.")


def main(N):
    B = []
    h = lambda t: B.append(("h2", t)); p = lambda t: B.append(("p", t)); f = lambda png, cap: B.append(("fig", png, cap))
    p(f"Transport consumed 2,567.72 PJ in 2023, 48.8% of Mexico's final energy (SENER, 2025a), and road transport alone emitted "
      f"23.7% of national greenhouse gases (INECC, 2025). Mexico imports about three quarters of its natural gas (MBN, 2026). Its "
      f"NDC 3.0 commits to net emissions of 364-404 Mt CO2e in 2035 on a path to net zero by 2050 (SEMARNAT, 2025), while the "
      f"electricity plan adds renewables and storage but no new reactors (SENER, 2025b; WNA, 2026a). At the same time, repeated "
      f"ignition at the National Ignition Facility (LLNL, 2026) and long-pulse tokamak records (Banks, 2025) have renewed "
      f"interest in fusion, and small modular reactors are proposed for industrial heat.")
    p("Mexican scenario studies have shown both the size of the transport problem and the room for mitigation. Chávez-Baeza and "
      "Sheinbaum-Pardo (2014) modelled passenger vehicles in the Mexico City Metropolitan Area and showed that efficiency, emission "
      "controls and a shift from cars to bus rapid transit would cut fuel use, criteria pollutants and greenhouse gases; Solís "
      "Ávila and Sheinbaum Pardo (2016) built national baseline and mitigation scenarios for road-transport energy and CO2 to 2050. "
      "To our knowledge no study has yet compared renewable, fission and fusion supply for an entire Mexican transport system "
      "without petroleum, together with the country's own nuclear-fuel resources and the land and marine biomass that aviation "
      "and heavy liquids would need.")
    p("Here we adapt an open screening model developed for the United States (J.K.B., C.P. and P.V.B., unpublished data) that couples "
      "electrified vehicles with a high-temperature-reactor heat cascade, methane pyrolysis, hydrothermal liquefaction of residues, "
      "bamboo and hemp farms and seaweed grown in offshore wind farms. We ask what such a system would cost and emit in 2050, how "
      "renewable-led and nuclear-led supply compare, whether Mexican uranium and thorium could fuel a nuclear option, at what cost "
      "fusion would enter, and how fast adoption must be to match NDC 3.0 by 2035. \"Without petroleum\" is not \"fossil-free\": the "
      "least-cost system still burns fossil gas, which we report explicitly.")
    h("A cheaper system if battery cars are cheaper to own")
    p(f"At conditional 2050 target costs, all eleven scenarios cost less than the cheapest petroleum case and cut partial "
      f"well-to-wheel transport emissions by {N['red_min']}-{N['red_max']}% (Fig. 1 and Table 1). Continued petroleum, priced from "
      f"November-2026 pump prices net of value-added tax and excise, costs US${N['pet_07']}-{N['pet_13']} billion yr-1 and emits "
      f"{N['pet_em']} Mt CO2e yr-1. The least-cost system (LC) costs US${N['LC_cost']} billion yr-1 and emits {N['LC_em']} Mt. Energy "
      f"supply accounts for US${N['c_supply']} billion, transmission US${N['c_td']} billion and charging US${N['c_charge']} "
      f"billion; the vehicle term is a saving of US${N['c_veh'].lstrip('-')} billion because battery cars are assumed cheaper to own "
      f"by 2050. That assumption decides the sign of the result. With no ownership difference LC costs US${N['s_bev0']} billion "
      f"yr-1; the break-even is US${N['bev_be']} per vehicle-year above combustion cars, and at +US$300 the system costs "
      f"US${N['s_bev300']} billion, more than the cheapest petroleum case. The roughly fourfold efficiency of electric drive is "
      f"what makes the system cheaper; the ownership cost of the vehicle is what can undo it.")
    f("MX13_Figure_1.png", "Fig. 1 | Annual cost and emissions in 2050. a, Annual 2050 cost of four continued-petroleum cases and "
      "seven scenarios without petroleum at target technology costs; the dashed line marks the cheapest petroleum case. b, Partial "
      "well-to-wheel transport emissions.")
    h("Renewables lead and nuclear power supplies heat")
    p(f"The least-cost electricity system is {100 - int(N['LC_nuc'])}% renewable: {N['LC_pv']} GW of solar and {N['LC_wind']} GW of "
      f"onshore wind supply most of {N['LC_gen']} TWh (Fig. 2). Nuclear power enters through Laguna Verde and about "
      f"{float(N['LC_mod']):.0f} high-temperature gas-cooled reactor modules, built for 750 °C heat that lets methane pyrolysis make "
      f"{N['lc_pyro']} Mt of hydrogen and {N['lc_carbon']} Mt of saleable carbon. That route keeps fossil gas in the system: "
      f"{N['fg_pyro']} TWh yr-1 of pyrolysis feed and {N['fg_pipe']} TWh for pipeline compressors. Excluding new reactors, as current "
      f"policy does (NNN), raises cost by US${N['NNN_dLC']} billion yr-1 and moves hydrogen to electrolysis; without imported-gas "
      f"pyrolysis (SOV) the model builds no new reactors at all. A renewable-only system adds US${N['RE100_dLC']} billion, and "
      f"serving transport only from new generation, leaving existing hydro, geothermal and Laguna Verde to other users (NEWGEN), "
      f"adds US${N['NEWGEN_dLC']} billion. Forcing half of generation from nuclear plants (NUC50) adds US${N['NUC50_dLC']} "
      f"billion: {N['NUC50_lwr']} GW of new light-water reactors replace all onshore wind. A breeder system (SF) has the lowest "
      f"emissions, {N['SF_em']} Mt CO2e yr-1, at US${N['SF_dLC']} billion above LC.")
    f("MX13_Figure_2.png", "Fig. 2 | Electricity supply and comparison metrics. a, Electricity generation by source in each "
      "scenario. b, Cost above the least-cost scenario, land for solar, wind, bamboo and hemp, imported gas for methane pyrolysis "
      "and uranium demand.")
    h("Domestic uranium cannot fuel a nuclear-led fleet, and fusion arrives too dear")
    p(f"Mexico's identified uranium, 5,100 t U recoverable below US$260 kg-1 (NEA and IAEA, 2025), would fuel Laguna Verde for "
      f"{N['lv_yrs']} years but the NUC50 fleet for {N['nuc_yrs']} years (Fig. 3). Undiscovered resources extend that to "
      f"{N['nuc_yrs_und']} years and Baja California marine phosphates to {N['nuc_yrs_ph']} years, if uranium from phosphate became "
      f"economic (IAEA, 2026). Breeders would need only {N['sf_new']} t of fertile metal per year but about {N['sf_pu']} t of start-up "
      f"plutonium, against roughly {N['lv_pu']} t in Laguna Verde's spent fuel. No thorium resource has been quantified (WNA, "
      f"2026b). Fusion is selected only below US${N['fus_lc']} MWh-1 in LC and NNN and US${N['fus_re']} MWh-1 in RE100 (Fig. 4), "
      f"whereas Monte Carlo studies place mature fusion at US$110-144 MWh-1 (Böhnlein et al., 2026) and a bottom-up study of an "
      f"ARC-class plant at US$140-550 MWh-1 (Araiinejad, 2024). For Mexico's 2050 transport system fusion is an option to watch, "
      f"not a pillar.")
    f("MX13_Figure_4.png", "Fig. 3 | Years of 2050 reactor fuel from Mexican uranium. Identified, undiscovered and marine-phosphate "
      "resources for each scenario with nuclear plants; the dashed line marks a 60-year plant life.")
    f("MX13_Figure_5.png", "Fig. 4 | Fusion break-even. a, Change in 2050 system cost as a function of fusion electricity cost for "
      "three policy cases. b, Fusion capacity selected. The grey band is the mature-cost range of ref. [[Böhnlein,2026]]; the dashed "
      "line marks US$45 MWh-1.")
    h("Liquids, land, food-sector heat and the national system")
    p(f"Aviation, shipping and range extenders still need {N['LC_liq']} TWh yr-1 of liquids, {N['eu_jet']} TWh of it jet fuel. In LC "
      f"they come mainly from hydrothermal liquefaction of {N['res_mt']} Mt of field residues, {N['agro_mt']} Mt of processing and "
      f"agro-industrial residues (agave, sugarcane straw, coffee, cacao, citrus), {N['bam_mt']} Mt of native and plantation bamboo "
      f"on {N['bam_mha']} Mha of degraded pasture and {N['hemp_mt']} Mt of hemp stalk on {N['hemp_mha']} Mha of non-arid land "
      f"(Supplementary Fig. 10). Green cane harvesting replaces pre-harvest burning, a major source of fine particles in cane towns "
      f"(Mugica-Álvarez et al., 2024). Offshore seaweed and Sargassum are not selected at least cost. Reactor reject heat sold to "
      f"tequila distilleries, masa mills, Bajío shade houses and dryers near the {N['sites_n']} hub sites built in LC avoids "
      f"{N['ag_co2_net']} Mt CO2 yr-1 net of heat-pump electricity (Supplementary Fig. 11), and an agricultural methane programme "
      f"abates {N['meth_tot']} Mt CO2e yr-1. Fig. 7 maps the least-cost system.")
    h("Robustness and the 2035 milestone")
    p(f"Across 512 joint draws of technology costs, ownership costs, solid-carbon value, demand, gas price, methane leakage and "
      f"reactor costs, LC saves US${N['j_LC_saving_p5']} to {N['j_LC_saving_p95']} billion yr-1 (5th-95th percentiles) against the "
      f"cheapest petroleum case of each draw, and {N['j_LC_share']}% of draws save money (Fig. 5a); the losing draws are those with "
      f"adverse ownership costs. The premium for excluding new nuclear is US${N['j_NNN_d_p5']}-{N['j_NNN_d_p95']} billion yr-1. "
      f"Without any market value for pyrolysis carbon LC costs US${N['s_c0_d']} billion more but stays cheapest; restricting jet fuel "
      f"to routes approved under ASTM D7566 (ASTM International, 2025) adds US${N['JETQ_dLC']} billion and raises emissions to "
      f"{N['JETQ_em']} Mt. Because the model is annual, a representative-day screen checks daily balancing: LC needs up to "
      f"{N['h_LC_max']} GWh d-1 of storage shifting in summer that the annual solution did not buy, adding about US${N['h_LC_add']} "
      f"billion yr-1 (Fig. 6b). Doubling transmission and distribution with a remote-renewable adder costs US${N['s_tx_d']} billion.")
    p(f"On the way to 2050, a linear adoption path cuts transport emissions {N['ndc_lin_cut']}% below 2023 by 2035. A cut "
      f"proportional to the unconditional NDC 3.0 range would need {N['ndc_x_lo']}-{N['ndc_x_hi']}% of the fleet and fuel system "
      f"converted by 2035 instead of {N['ndc_x_lin']}% (Fig. 6a). Because the alternative is cheaper per year than petroleum at target "
      f"costs, the faster path also raises the discounted saving to 2050 from US${N['ndc_d_lin']} to {N['ndc_d_ndc']} billion. In a "
      f"gradual transition at 0.7 times petroleum prices, sustained annual savings begin between {N['tr07_0']} and {N['tr07_5']} "
      f"depending on the transition reserve (Fig. 5b).")
    f("MX13_Figure_6.png", "Fig. 5 | Uncertainty and transition. a, Saving against the cheapest petroleum case in 512 joint draws; bars "
      "show median and 5th-95th percentiles. b, Annual saving of a gradual 2026-2050 transition against 0.7 times petroleum prices "
      "for three transition reserves.")
    f("MX13_Figure_S9.png", "Fig. 6 | The 2035 milestone and daily balancing. a, Well-to-wheel transport emissions in 2023 and 2035 "
      "against a cut proportional to NDC 3.0. b, Storage shifting needed on representative days by season.")
    f("MX13_Figure_7.png", "Fig. 7 | Schematic national system in the least-cost scenario. Natural Earth 10m coastline and federal "
      "highways (1:10,000,000 scale); not an engineering alignment. Filled hexagons are hub sites built in LC and open ones are "
      "candidates; dashed boxes are candidate offshore wind and seaweed zones not selected in LC; bamboo and hemp states are hatched.")
    B.append(("h1", "Discussion"))
    p(f"Mexico's renewable-nuclear question differs from that of the United States. Firm low-carbon heat is valuable mainly as an "
      f"enabler of methane pyrolysis, and pyrolysis depends on imported gas. Where energy security rules out that gas, the "
      f"least-cost system builds no new reactors, and the cost of current policy is small beside the saving from leaving "
      f"petroleum. A nuclear-led programme would be affordable relative to petroleum but not domestically fuelled, and breeders "
      f"would need fissile material and a fuel-cycle industry that Mexico does not have. The gas-free options (SOV, SF, RE100) "
      f"remove both petroleum and imported gas for US${N['SOV_dLC']}-{N['SF_dLC']} billion yr-1 more than LC.")
    p("The economic case rests on one condition that policy can influence: battery cars must become cheap to own. Mexico's vehicle "
      "assembly base, charging tariffs and financing for low-income buyers therefore matter as much as the choice of generators. "
      "The emission case rests on adoption speed: meeting a proportional share of NDC 3.0 requires conversion roughly 10 to 15 "
      "percentage points ahead of a straight line by 2035. Electrification of Mexico City, Guadalajara and Monterrey traffic should "
      "also reduce urban NOx, volatile organic compounds and fine particles, which this screen does not quantify; a regional "
      "air-quality study with the national inventory is the natural next step.")
    p("The results are conditional screens, not forecasts. The model is annual; hourly adequacy is checked only with stylized days, "
      "transmission only as a cost adder and siting only through candidate sites. Residue removal, bamboo and hemp yields and "
      "seaweed productivity are unvalidated in Mexican fields, hemp needs a general regulation, and the partial emission boundary "
      "omits vehicle manufacture, land-use change and end-of-life oxidation of product carbon (up to "
      f"{N['c_eol']} Mt CO2 yr-1). Within those limits, a Mexican transport system without petroleum is technically and "
      "economically plausible, renewable-led and cheaper than continued petroleum if its vehicles are.")
    return B


def methods(N):
    """Methods from the full-length text (sections 2.1-2.6), with Nature-style cross-references."""
    out, on = [], False
    for kind, *rest in en_body(N):
        if kind == "h1":
            on = rest[0].startswith("2.")
            continue
        if not on: continue
        if kind == "h2":
            out.append(("h2", re.sub(r"^2\.\d+ ", "", rest[0])))
        elif kind == "p":
            t = rest[0]
            for a, b in (("(Table I)", "(Supplementary Table 13)"), ("(Table II)", "(Supplementary Table 14)"),
                         ("(Section 2.3)", "(see Mexican supply resources)"), ("(Section 3.7)", "(Results)"),
                         ("(Supplementary Material)", "(Supplementary Information)"), ("(Data availability)", "(Code availability)"),
                         ("(ASTM D1655)", "(ASTM D1655; ASTM International, 2025)")):
                t = t.replace(a, b)
            out.append(("p", t))
    return out


# ------------------------------------------------------------------------------------------------ citations
def _key(ref):
    m = re.match(r"(.+?)\. (\d{4}[ab]?)\.", ref)
    return (m.group(1).split()[0].strip(",.").lower(), m.group(2))


KEYS = {_key(r): i for i, r in enumerate(REFERENCES)}
NAME_RE = r"[A-ZÁÉÍÓÚÖ][\w\-áéíóúñöÁÉÍÓÚ&]+"


class Citer:
    def __init__(self): self.order = []

    def num(self, author, year):
        k = (author.split()[0].strip(",.").lower(), year)
        if k not in KEYS: return None
        i = KEYS[k]
        if i not in self.order: self.order.append(i)
        return self.order.index(i) + 1

    def __call__(self, text):
        text = re.sub(r"\[\[(\w+),(\d{4}[ab]?)\]\]", lambda m: str(self.num(m.group(1), m.group(2))), text)
        def narr(m):
            n = self.num(m.group(1), m.group(2))
            return f"{m.group(1)}{{{{{n}}}}}" if n else m.group(0)
        text = re.sub(rf"({NAME_RE}(?: {NAME_RE})?(?: et al\.| and {NAME_RE}(?: {NAME_RE})?)?) \((\d{{4}}[ab]?)\)", narr, text)
        def paren(m):
            keep, nums = [], []
            for part in m.group(1).split("; "):
                mm = re.match(r"^(.*\S),? (\d{4}[ab]?)$", part.strip())
                n = self.num(mm.group(1).rstrip(","), mm.group(2)) if mm else None
                (nums.append(n) if n else keep.append(part))
            if not nums: return m.group(0)
            sup = "{{" + ",".join(str(x) for x in sorted(set(nums))) + "}}"
            return (f"({'; '.join(keep)}){sup}" if keep else sup)
        return re.sub(r"\(([^()]*\d{4}[ab]?[^()]*)\)", paren, text)

    def references(self):
        return [REFERENCES[i] for i in self.order]
