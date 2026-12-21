"""Builds the MX V1.2 journal-neutral package (English submission + Mexican-Spanish edition) as Word files."""
import sys, csv, json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = Path(__file__).resolve().parent; PNG = HERE / "png"; OUTD = HERE / "out"; OUTD.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import re
import mx_numbers, mx_text_en as EN, mx_text_es as ES, mx_text_ne as NE
N = mx_numbers.load()
VER = "MX V1.3"
REPO_URL = "https://github.com/bcjohnjr/Mexico-Nuclear-Renewable-Transportation-Decarbonization"
N_FIG = len([b for b in EN.body(N) if b[0] == "fig"]); N_TAB = len(EN.tables(N))
N_FIG_S = len([f for f in (HERE / "png").iterdir() if f.name.startswith("MX13_Figure_S")])
N_CHECKS = (mx_numbers.REPO / "MX13_VALIDATION.txt").read_text().strip().splitlines()[-1].split(" checks")[0].split("/")[-1]   # total number of checks


def v11():
    """MX V1.1 results, read from the archived V1.1 outputs (for the change log; nothing typed by hand)."""
    return json.loads((mx_numbers.PREV / "MX11_Scenarios.json").read_text())["scenarios"]


def CHANGES_EN(N):
    o = v11(); sc = N["S"]["scenarios"]
    d = lambda k: f"USD {o[k]['integrated_cost_bn']:.2f} to {sc[k]['integrated_cost_bn']:.2f} billion yr-1"
    return [f"Baseline: 2023 transport rebuilt by mode from BNE 2023 Table 3.17 (road {N['b_road']}, aviation {N['b_air']} = "
            f"{N['b_air_share']}%, rail and navigation {N['b_resid']} PJ); aviation had been {N['b_air_old_share']}%. 2050 jet demand "
            f"{N['old_jet']} to {N['eu_jet']} TWh.",
            "Diesel IEPS: the Acuerdo 173/2026 cuota of 0.7981 MXN L-1 is now removed from the retail price (was zero).",
            "Fusion: the cap is coded as 15% of total generation (was 15% of end-use electricity x 1.6, about 20.5% of generation).",
            "Heat cascade: sales limited to hub sites actually built (rounded-up hub count, iterated); heat-pump electricity is a system "
            "load, paid by buyers, and its emissions are subtracted from CO2 avoided.",
            "Asparagopsis tank heat (2.21 TWh yr-1) is supplied from hub heat or heat pumps and costed in the programme.",
            "Fertilizer for bamboo and hemp is in the objective (field residues already include it); jet fuel carries an upgrading cost "
            "and hydrogen; a JETQ case allows only ASTM-approved routes plus 5% co-processing.",
            "New scenarios: NEWGEN, NNN_NEWGEN (new generation only) and MODAL (modal shift). New stress tests: battery-car ownership up to "
            "+600 USD yr-1, solid-carbon value zero / 25% / storage only, end-of-life oxidation, existing generation at opportunity cost, "
            "transmission, all-sites heat market. 512 joint draws regenerated with a wider ownership range and a carbon-value multiplier.",
            "New screens: NDC 3.0 2035 milestone and representative-day storage need (Fig. S9).",
            "Figures: Fig. 7 shows hemp states, built versus candidate hub sites and candidate offshore zones; the graphical abstract is "
            "exactly 13 x 10 cm; Fig. S1 carries 300 dpi metadata; figure titles are computed from results; Natural Earth scale stated "
            "as 1:10,000,000.",
            f"Results: LC {d('LC')}; NNN {d('NNN')}; RE100 {d('RE100')}; NUC50 {d('NUC50')}; cheapest petroleum USD {N['old_pet_low']} to "
            f"{N['pet_low']} billion yr-1.",
            f"Validation: {N_CHECKS} checks, adding independent checks of each corrected constraint.",
            "MX V1.3: no model change (results identical to MX V1.2); manuscript condensed for Nature Energy (150-word abstract, "
            "numbered references, 7 figures and 1 table in the main text; former Figs. 3 and 8 and Tables I, II, IV and V moved here)."]


def CHANGES_ES(N):
    o = v11(); sc = N["S"]["scenarios"]
    d = lambda k: f"de {o[k]['integrated_cost_bn']:.2f} a {sc[k]['integrated_cost_bn']:.2f} mil millones de USD al año"
    return [f"Línea base: transporte de 2023 reconstruido por modo con el Cuadro 3.17 del BNE 2023 (autotransporte {N['b_road']}, "
            f"aviación {N['b_air']} = {N['b_air_share']}%, ferrocarril y navegación {N['b_resid']} PJ); la aviación era "
            f"{N['b_air_old_share']}%. Demanda de turbosina en 2050 de {N['old_jet']} a {N['eu_jet']} TWh.",
            "IEPS al diésel: ahora se resta del precio al público la cuota de 0.7981 pesos por litro del Acuerdo 173/2026 (antes cero).",
            "Fusión: el límite se codifica como 15% de la generación total (antes 15% de la electricidad de uso final x 1.6, cerca de "
            "20.5% de la generación).",
            "Cascada de calor: ventas limitadas a los sitios de nodo realmente construidos (número de nodos redondeado hacia arriba, "
            "iterado); la electricidad de las bombas de calor es carga del sistema, la pagan los compradores y sus emisiones se restan "
            "del CO2 evitado.",
            "El calor de tanques para Asparagopsis (2.21 TWh al año) se abastece con calor de los nodos o bombas de calor y se costea.",
            "El fertilizante del bambú y el cáñamo entra en la función objetivo (los residuos de campo ya lo incluyen); la turbosina "
            "lleva costo e hidrógeno de mejora; el caso JETQ permite solo rutas aprobadas por ASTM más 5% de coprocesamiento.",
            "Nuevos escenarios: NEWGEN, NNN_NEWGEN (solo generación nueva) y MODAL (cambio modal). Nuevas pruebas de estrés: costo de "
            "propiedad del auto eléctrico hasta +600 USD al año, valor del carbono sólido cero / 25% / solo almacenamiento, oxidación al "
            "final de la vida, generación existente a costo de oportunidad, transmisión, mercado de calor en todos los sitios. Los 512 "
            "sorteos conjuntos se regeneraron con un intervalo de propiedad más amplio y un multiplicador del valor del carbono.",
            "Nuevos tamizajes: hito de 2035 de la NDC 3.0 y necesidad de almacenamiento en días representativos (Fig. S9).",
            "Figuras: la Fig. 7 muestra los estados con cáñamo, los sitios de nodo construidos frente a candidatos y las zonas marinas "
            "candidatas; el resumen gráfico mide exactamente 13 x 10 cm; la Fig. S1 lleva metadatos de 300 dpi; los títulos de las "
            "figuras se calculan con los resultados; la escala de Natural Earth se indica como 1:10,000,000.",
            f"Resultados: LC {d('LC')}; NNN {d('NNN')}; RE100 {d('RE100')}; NUC50 {d('NUC50')}; petróleo más barato de "
            f"{N['old_pet_low']} a {N['pet_low']} mil millones de USD al año.",
            f"Validación: {N_CHECKS} verificaciones, con pruebas independientes de cada restricción corregida.",
            "MX V1.3: sin cambios en el modelo (resultados idénticos a MX V1.2); manuscrito condensado para Nature Energy (resumen de "
            "150 palabras, referencias numeradas, 7 figuras y 1 cuadro en el texto principal; las antiguas Figs. 3 y 8 y los Cuadros I, "
            "II, IV y V pasan a esta información suplementaria)."]


LP_EN = [
    ("Decision variables (all >= 0)", [
        "Electricity (TWh yr-1): solar PV, onshore wind, offshore wind by zone z, existing hydro, existing and new geothermal, Laguna "
        "Verde, new LWR/SMR, fusion; firm storage throughput (TWh). HTGR hubs H (number of 800 MWt hubs, continuous).",
        "Hydrogen (Mt yr-1): methane pyrolysis, low-temperature electrolysis, steam electrolysis (HTSE), sulfur-iodine.",
        "Biomass (Mt dry yr-1): residue tiers b_j, bamboo; hemp area (Mha). Conversion feed: HTL, PBtL gasification, cellulosic "
        "ethanol (Mt); cane ethanol, alcohol-to-jet, direct ethanol (billion gal); HEFA oil and hemp-seed oil (Mt); Sargassum and "
        "seaweed by zone (Mt dry).",
        "Heat (TWh yr-1): electric mid-temperature and drying heaters, cascade transfers from high to mid and drying tiers, reject "
        "heat sold to food uses S, Asparagopsis tank heat from hubs A_h and from heat pumps A_p.",
        "Jet fuel (TWh yr-1): upgraded jet J_u and co-processed jet J_c. Solid carbon to market m (Mt yr-1)."]),
    ("Objective", [
        "Minimize the annual 2050 supply cost: sum over variables of unit cost x quantity. Unit costs include levelized generation plus "
        "firming (x1.25 for solar, x1 onshore, x0.5 offshore), storage, the annualized hub cost, pyrolysis capital and gas, electrolysis "
        "capital, delivered biomass (tier price; bamboo establishment, rent, harvest and haul plus purchased N-P-K at 55% of removal; "
        "hemp cost net of seed meal plus purchased N-P-K), conversion costs with on-site hydrogen, Sargassum collection and arsenic "
        "treatment, seaweed farming net of fertilizer credit, jet upgrading (USD 10 MWh-1), Asparagopsis heat delivery (USD 15 MWh-1) "
        "and heat-pump equipment (USD 10 MWh-1), minus heat sales (USD 8 MWh-1 plus the heat-pump electricity the buyer pays at USD "
        "60 MWh-1) and minus solid-carbon revenue by market."]),
    ("Constraints", [
        "C1 Electricity: generation + hub net electricity - process loads (pyrolysis, electrolysis, HTL, PBtL, HEFA, ethanol, "
        "Sargassum and seaweed processing, electric heaters, heat-pump electricity for food uses and for Asparagopsis) >= end-use "
        "electricity.",
        "C2 Solar <= 50% of generation (hub electricity included). C3 Firm supply (hydro, geothermal, nuclear, fusion, storage, hubs) "
        ">= 15% of end-use electricity. C4 (NUC50, SF) nuclear >= 50% of generation. C5 Fusion <= 15% of total generation.",
        "C6 High-temperature heat: pyrolysis and sulfur-iodine heat + transfers to lower tiers <= hub high-temperature heat. C7 "
        "Mid-temperature heat (HTL, HEFA, Sargassum and seaweed HTL) <= hub mid heat + 0.98 x electric heat + 0.95 x transfers. C8 "
        "Drying heat (cellulosic ethanol, HTSE steam) <= hub drying heat + 2.5 x electric drying + 0.95 x transfers.",
        "C9 Reject heat: S + A_h <= hub low-grade heat. C10 Food market: S <= in-reach positive-value market x share reached by the "
        "built sites. C11 Asparagopsis: A_h + A_p = programme heat demand.",
        "C12 Hydrogen: production >= direct vehicle hydrogen + conversion hydrogen + jet-upgrading hydrogen. C13 Liquids >= liquid "
        "demand. C14 Jet: J_u >= jet demand; J_u <= jet-capable output of counted routes + J_c; J_c <= output of uncounted routes; "
        "J_c <= 5% of jet demand in JETQ (zero otherwise). C15 Direct ethanol <= light-vehicle liquids; ethanol balance; cane cap.",
        "C16 Land biomass pool: HTL + PBtL + cellulosic feed = residue tiers + bamboo + hemp stalk. C17 Caps: residue tiers, bamboo "
        "regions x yield, hemp area, HEFA feedstock, Sargassum. C18 Hemp-seed oil fuel <= seed oil. C19 Seaweed in zone z <= area "
        "of offshore wind in z x yield (equality in DES).",
        "C20 Carbon: sum of market allocations = carbon per kg H2 x pyrolysis H2; each market <= its cap. C21 Bounds: resource caps, "
        "Laguna Verde fixed at 12 TWh (or zero), scenario switches (no new nuclear, no pyrolysis, new generation only, fusion cost).",
        "Site loop: after each solve the number of built hub sites is ceil(H); the market share reached by that many sites "
        "(AGRIFOOD_SITE_SHARE) replaces the C10 bound and the problem is re-solved until the share no longer changes."])]

LP_ES = [
    ("Variables de decisión (todas >= 0)", [
        "Electricidad (TWh al año): fotovoltaica, eólica terrestre, eólica marina por zona z, hidroeléctrica existente, geotérmica "
        "existente y nueva, Laguna Verde, nuevos LWR/SMR, fusión; flujo de almacenamiento firme (TWh). Nodos HTGR H (número de nodos "
        "de 800 MWt, continuo).",
        "Hidrógeno (Mt al año): pirólisis de metano, electrólisis de baja temperatura, electrólisis de vapor (HTSE), azufre-yodo.",
        "Biomasa (Mt secas al año): niveles de residuos b_j, bambú; superficie de cáñamo (Mha). Insumo de conversión: HTL, "
        "gasificación PBtL, etanol celulósico (Mt); etanol de caña, alcohol a turbosina, etanol directo (miles de millones de "
        "galones); aceite HEFA y de semilla de cáñamo (Mt); sargazo y macroalgas por zona (Mt secas).",
        "Calor (TWh al año): calentadores eléctricos de media temperatura y de secado, transferencias en cascada del nivel alto a los "
        "de media y secado, calor residual vendido a usos alimentarios S, calor para tanques de Asparagopsis desde los nodos A_h y "
        "desde bombas de calor A_p.",
        "Turbosina (TWh al año): turbosina mejorada J_u y coprocesada J_c. Carbono sólido al mercado m (Mt al año)."]),
    ("Función objetivo", [
        "Minimizar el costo anual de suministro en 2050: suma del costo unitario por la cantidad de cada variable. Los costos "
        "unitarios incluyen la generación nivelada más la firmeza (x1.25 solar, x1 terrestre, x0.5 marina), el almacenamiento, el "
        "costo anualizado del nodo, el capital y el gas de la pirólisis, el capital de electrólisis, la biomasa entregada (precio por "
        "nivel; establecimiento, renta, cosecha y acarreo del bambú más el N-P-K comprado, 55% de lo extraído; costo del cáñamo neto "
        "de la pasta de semilla más el N-P-K comprado), los costos de conversión con hidrógeno en sitio, la recolección y el "
        "tratamiento de arsénico del sargazo, el cultivo de macroalgas neto del crédito de fertilizante, la mejora de la turbosina "
        "(10 USD por MWh), la entrega de calor para Asparagopsis (15 USD por MWh) y el equipo de bomba de calor (10 USD por MWh), "
        "menos la venta de calor (8 USD por MWh más la electricidad de bombas de calor que paga el comprador a 60 USD por MWh) y "
        "menos el ingreso del carbono sólido por mercado."]),
    ("Restricciones", [
        "R1 Electricidad: generación + electricidad neta de nodos - cargas de proceso (pirólisis, electrólisis, HTL, PBtL, HEFA, "
        "etanol, procesamiento de sargazo y macroalgas, calentadores eléctricos, electricidad de bombas de calor para usos "
        "alimentarios y para Asparagopsis) >= electricidad de uso final.",
        "R2 Solar <= 50% de la generación (incluida la de los nodos). R3 Suministro firme (hidroeléctrica, geotérmica, nuclear, "
        "fusión, almacenamiento, nodos) >= 15% de la electricidad de uso final. R4 (NUC50, SF) nuclear >= 50% de la generación. R5 "
        "Fusión <= 15% de la generación total.",
        "R6 Calor de alta temperatura: calor de pirólisis y azufre-yodo + transferencias a niveles inferiores <= calor alto de los "
        "nodos. R7 Calor de media temperatura (HTL, HEFA, HTL de sargazo y macroalgas) <= calor medio de los nodos + 0.98 x calor "
        "eléctrico + 0.95 x transferencias. R8 Calor de secado (etanol celulósico, vapor HTSE) <= calor de secado de los nodos + 2.5 "
        "x secado eléctrico + 0.95 x transferencias.",
        "R9 Calor residual: S + A_h <= calor de baja temperatura de los nodos. R10 Mercado alimentario: S <= mercado de valor "
        "positivo al alcance x fracción alcanzada por los sitios construidos. R11 Asparagopsis: A_h + A_p = demanda de calor del "
        "programa.",
        "R12 Hidrógeno: producción >= hidrógeno vehicular directo + hidrógeno de conversión + hidrógeno de mejora de turbosina. R13 "
        "Líquidos >= demanda de líquidos. R14 Turbosina: J_u >= demanda; J_u <= producción apta para turbosina de las rutas contadas "
        "+ J_c; J_c <= producción de rutas no contadas; J_c <= 5% de la demanda en JETQ (cero en los demás). R15 Etanol directo <= "
        "líquidos de vehículos ligeros; balance de etanol; límite de caña.",
        "R16 Acervo de biomasa terrestre: insumo de HTL + PBtL + celulósico = niveles de residuos + bambú + tallo de cáñamo. R17 "
        "Límites: niveles de residuos, regiones de bambú x rendimiento, superficie de cáñamo, insumo HEFA, sargazo. R18 Combustible "
        "de aceite de cáñamo <= aceite de semilla. R19 Macroalgas en la zona z <= superficie eólica marina en z x rendimiento "
        "(igualdad en DES).",
        "R20 Carbono: suma de asignaciones = carbono por kg de H2 x H2 de pirólisis; cada mercado <= su límite. R21 Cotas: límites "
        "de recursos, Laguna Verde fija en 12 TWh (o cero), interruptores de escenario (sin nueva nuclear, sin pirólisis, solo "
        "generación nueva, costo de fusión).",
        "Ciclo de sitios: tras cada solución el número de sitios de nodo construidos es techo(H); la fracción del mercado que "
        "alcanzan esos sitios (AGRIFOOD_SITE_SHARE) sustituye la cota de R10 y el problema se vuelve a resolver hasta que la "
        "fracción ya no cambia."])]


def moved_items(d, E):
    """Display items moved out of the Nature Energy main text (8-item limit)."""
    heading(d, "S14. Display items moved from the main text" if E else "S14. Elementos gráficos trasladados del texto principal", 1)
    figure(d, "MX13_Figure_3.png", "Supplementary Fig. 10. Renewable liquid fuel by conversion route (a) and land biomass used by "
           "feedstock (b)." if E else "Fig. suplementaria 10. Combustible líquido renovable por ruta de conversión (a) y biomasa "
           "terrestre usada por insumo (b).")
    figure(d, "MX13_Figure_8.png", "Supplementary Fig. 11. Reactor reject heat for food processing: (a) heat or cooling demand for the "
           "country, within 30 km of a hub site and served; (b) net value per MWh of reject heat against today's fuel." if E else
           "Fig. suplementaria 11. Calor residual de los reactores para la industria alimentaria: (a) demanda de calor o frío nacional, "
           "a menos de 30 km de un nodo y atendida; (b) valor neto por MWh de calor residual frente al combustible actual.")
    T = (EN if E else ES).tables(N)
    for num, k in ((13, 0), (14, 1), (15, 3), (16, 4)):
        t, hd, rows = T[k]
        lab = (f"Supplementary Table {num}. " if E else f"Cuadro suplementario {num}. ") + t.split(". ", 1)[1]
        table(d, lab, hd, rows, size=8)


def lp_section(d, E):
    heading(d, "S11. Linear-programme formulation" if E else "S11. Formulación del programa lineal", 1)
    para(d, ("The annual 2050 problem is a single linear programme solved with HiGHS (SciPy linprog). Coefficients are in "
             "mx1_inputs.py and the matrix is assembled in mx1_model.solve(); the list below follows that code.") if E else
            ("El problema anual de 2050 es un solo programa lineal resuelto con HiGHS (linprog de SciPy). Los coeficientes están en "
             "mx1_inputs.py y la matriz se arma en mx1_model.solve(); la lista sigue ese código."))
    for title, items in (LP_EN if E else LP_ES):
        heading(d, title, 2)
        for it in items: bullet(d, it)


def review_section(d, E):
    A = N["A"]; H = A["hourly_screen"]; ND = A["ndc_2035"]
    heading(d, "S10. Representative-day and 2035 screens" if E else "S10. Tamizajes de días representativos y de 2035", 1)
    rows = [[h["scenario"], f"{h['storage_need_gwh_day_max']:.0f}", " / ".join(f"{x:.0f}" for x in h["storage_need_by_season"]),
             f"{h['storage_shifted_twh_yr']:.1f}", f"{h['modelled_storage_gwh_day']:.1f}", f"{h['storage_adder_bn']:.2f}",
             f"{h['cost_with_adder_bn']:.2f}", f"{100 * h['curtailment_share_of_vre']:.1f}"] for h in H]
    table(d, "Table S11. Representative-day screen (stylized profiles): storage shifting needed (GWh d-1, maximum and winter / spring / "
             "summer / autumn), annual shifting (TWh), storage bought by the annual LP (GWh d-1), cost adder and total (USD bn yr-1), "
             "curtailment (% of wind and solar)." if E else
             "Cuadro S11. Tamizaje de días representativos (perfiles estilizados): desplazamiento de almacenamiento necesario (GWh/día, "
             "máximo e invierno / primavera / verano / otoño), desplazamiento anual (TWh), almacenamiento comprado por el PL anual "
             "(GWh/día), cargo y total (mil MUSD/año), vertimiento (% de eólica y solar).",
          ["Scenario" if E else "Escenario", "Max", "By season" if E else "Por estación", "TWh", "LP" if E else "PL",
           "Adder" if E else "Cargo", "Total", "Curt. %" if E else "Vert. %"], rows, size=8)
    rows = [["2023 (well-to-wheel)" if E else "2023 (pozo a rueda)", f"{ND['e2023_mt']:.0f}"],
            ["2035, no change" if E else "2035, sin cambio", f"{ND['bau_2035_mt']:.0f}"],
            [f"2035, linear path ({100 * ND['linear_adoption_2035']:.1f}% adopted)" if E else
             f"2035, trayectoria lineal ({100 * ND['linear_adoption_2035']:.1f}% adoptado)", f"{ND['linear_2035_mt']:.0f}"],
            ["2035, cut proportional to NDC 3.0" if E else "2035, recorte proporcional a la NDC 3.0",
             f"{min(ND['target_2035_mt']):.0f}-{max(ND['target_2035_mt']):.0f}"],
            ["Adoption needed by 2035 (%)" if E else "Adopción necesaria en 2035 (%)",
             f"{100 * min(ND['adoption_needed']):.0f}-{100 * max(ND['adoption_needed']):.0f}"],
            ["Discounted saving 2026-2050, linear / NDC path (USD bn)" if E else "Ahorro descontado 2026-2050, lineal / NDC (mil MUSD)",
             f"{ND['discounted_saving_linear_bn']:.0f} / {ND['discounted_saving_ndc_bn']:.0f}"]]
    table(d, "Table S12. Transport emissions in 2035 (Mt CO2e yr-1) against NDC 3.0 (SEMARNAT, 2025)." if E else
             "Cuadro S12. Emisiones del transporte en 2035 (Mt CO2e al año) frente a la NDC 3.0 (SEMARNAT, 2025).",
          ["Item" if E else "Concepto", "Value" if E else "Valor"], rows)
    para(d, "The corresponding chart is Fig. 6 of the Nature Energy main text (Fig. S9 of the Spanish full edition)." if E else
            "La gráfica correspondiente es la Fig. 6 del texto principal en inglés (Fig. S9 de la edición completa en español).", italic=True)
    para(d, ("Profiles: solar a 6:30-19:00 sine, wind with a night peak, load 75% flat plus managed day charging; seasonal "
             "multipliers in SEASON_HOURLY (mx1_inputs.py). Hydro energy is dispatched into deficits within each day; firm plants run "
             "flat. This is an order-of-magnitude check, not a production-cost model.") if E else
            ("Perfiles: solar como seno de 6:30 a 19:00, eólica con máximo nocturno, carga 75% plana más recarga diurna gestionada; "
             "multiplicadores estacionales en SEASON_HOURLY (mx1_inputs.py). La energía hidroeléctrica se despacha en los déficits de "
             "cada día; las centrales firmes operan planas. Es una revisión de orden de magnitud, no un modelo de costos de producción."))


def bullet(d, text):
    p = d.add_paragraph(style="List Bullet"); p.add_run(text); p.paragraph_format.space_after = Pt(3)
    return p

AUTHORS = [("Jonathan Karl Bily", "1", True), ("Christoph Pahl", "2,3", False), ("Patricia Valdés Bacallao", "4", False)]
AFFIL = {"en": ["1 Independent Researcher; Cloud Wash Laundry Corporation (in formation), Zaragoza, Spain [full mailing address to be supplied]",
                "2 Technical University of Munich, Munich, Germany [department and mailing address to be supplied]",
                "3 Max Planck Institute for Physics, Garching near Munich, Germany [mailing address to be confirmed]",
                "4 University of Málaga, Málaga, Spain [department and mailing address to be supplied]"],
         "es": ["1 Investigador independiente; Cloud Wash Laundry Corporation (en constitución), Zaragoza, España [dirección postal completa por proporcionar]",
                "2 Universidad Técnica de Múnich, Múnich, Alemania [departamento y dirección postal por proporcionar]",
                "3 Instituto Max Planck de Física, Garching, Alemania [dirección postal por confirmar]",
                "4 Universidad de Málaga, Málaga, España [departamento y dirección postal por proporcionar]"]}
EMAILS = {"en": "Corresponding author: jonathan@cloudwashlaundry.com; ORCID https://orcid.org/0009-0004-3526-7271. "
                "E-mail addresses of C. Pahl and P. Valdés Bacallao to be supplied.",
          "es": "Autor de correspondencia: jonathan@cloudwashlaundry.com; ORCID https://orcid.org/0009-0004-3526-7271. "
                "Correos de C. Pahl y P. Valdés Bacallao por proporcionar."}


def base_doc(line_numbers=True):
    d = Document(); st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    pf = st.paragraph_format; pf.line_spacing = 1.5; pf.space_after = Pt(6)
    for s in d.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = Cm(2.5)
        if line_numbers:
            ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous"); ln.set(qn("w:distance"), "360")
            s._sectPr.append(ln)
        fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve"); it.text = "PAGE"; f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
        r._r.append(f1); r._r.append(it); r._r.append(f2)
    return d


def para(d, text, bold=False, italic=False, size=None, align="justify", space_after=6):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
    p.paragraph_format.space_after = Pt(space_after)
    return p


def heading(d, text, lvl):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = True; r.italic = lvl == 2; r.font.size = Pt(12)
    p.paragraph_format.space_before = Pt(12 if lvl == 1 else 6); p.paragraph_format.keep_with_next = True
    return p


def figure(d, png, caption, width=16.0):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(PNG / png), width=Cm(width))
    c = para(d, caption, size=10, align="justify")


def table(d, title, header, rows, size=9):
    para(d, title, bold=False, size=10, align="left", space_after=3).paragraph_format.keep_with_next = True
    t = d.add_table(rows=1, cols=len(header)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""; r = c.paragraphs[0].add_run(str(h)); r.bold = True; r.font.size = Pt(size)
    from docx.oxml import OxmlElement   # MX V2.4: repeat the header row on every page a table spans
    trPr = t.rows[0]._tr.get_or_add_trPr(); th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""; r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    for row in t.rows:
        for c in row.cells:
            for pp in c.paragraphs: pp.paragraph_format.line_spacing = 1.0; pp.paragraph_format.space_after = Pt(0)
    d.add_paragraph()


def author_block(d, lang):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for i, (nm, sup, corr) in enumerate(AUTHORS):
        p.add_run(nm); r = p.add_run(sup + ("*" if corr else "")); r.font.superscript = True
        if i < len(AUTHORS) - 1: p.add_run(", ")
    for a in AFFIL[lang]: para(d, a, size=11, align="left", space_after=0)
    para(d, EMAILS[lang], size=11, align="left")


def declarations(d, lang):
    if lang == "en":
        heading(d, "Acknowledgments", 1)
        para(d, "Funding: the authors received no specific funding for this work. Competing interests: the authors declare no "
                "competing interests; J. K. Bily's association with Cloud Wash Laundry Corporation (not yet incorporated) is disclosed "
                "for transparency.")
        para(d, "Use of artificial intelligence: Artificial Inventor/Synthetic Scientist V63 (version 63) was used to write and run the "
                "model code (all sections), to prepare figures, maps and tables (Results, Supplementary Material), to format references "
                "(References) and to draft the English and Spanish text of all sections. The authors reviewed and revised the content "
                "and take full responsibility for it.")
        para(d, f"Data availability: the {VER} model, input data, results, uncertainty draws, validation script and figure code will "
                f"be deposited as a flat repository at {REPO_URL} and can be run with RUN_MX13.sh or RUN_MX13.bat. All {N_CHECKS} validation "
                f"checks pass in the release environment.")
        para(d, "Author contributions (CRediT): J. K. Bily: conceptualization, methodology, software, formal analysis, data curation, "
                "visualization, writing - original draft. C. Pahl and P. Valdés Bacallao: contributions to be confirmed by each author "
                "on the journal's CRediT form before submission.")
    else:
        heading(d, "Agradecimientos", 1)
        para(d, "Financiamiento: los autores no recibieron financiamiento específico para este trabajo. Conflicto de intereses: los "
                "autores declaran no tener conflictos de intereses; se declara por transparencia la relación de J. K. Bily con Cloud "
                "Wash Laundry Corporation (aún no constituida).")
        para(d, "Uso de inteligencia artificial: se utilizó Artificial Inventor/Synthetic Scientist V63 (versión 63) para escribir y "
                "ejecutar el código del modelo (todas las secciones), preparar figuras, mapas y cuadros (Resultados, Material "
                "Suplementario), dar formato a las referencias (Referencias) y redactar el texto en inglés y en español de todas las "
                "secciones. Los autores revisaron y corrigieron el contenido y asumen toda la responsabilidad por él.")
        para(d, f"Disponibilidad de datos: el modelo {VER}, los datos de entrada, los resultados, los sorteos de incertidumbre, el "
                f"script de validación y el código de las figuras se depositarán como repositorio plano en {REPO_URL} y se ejecutan con "
                f"RUN_MX13.sh o RUN_MX13.bat. Las {N_CHECKS} verificaciones de validación se cumplen en el entorno de publicación.")
        para(d, "Contribuciones de los autores (CRediT): J. K. Bily: conceptualización, metodología, software, análisis formal, "
                "curaduría de datos, visualización, redacción del borrador original. C. Pahl y P. Valdés Bacallao: contribuciones por "
                "confirmar por cada autor en el formulario CRediT de la revista antes del envío.")


def manuscript(lang):
    M = EN if lang == "en" else ES
    d = base_doc()
    para(d, M.TITLE, bold=True, size=14, align="left")
    para(d, ("Running title: " if lang == "en" else "Título corto: ") + M.RUNNING, italic=True, size=11, align="left")
    author_block(d, lang)
    d.add_page_break()
    heading(d, "Highlights" if lang == "en" else "Aspectos destacados", 1)
    for hl in M.highlights(N):
        p = d.add_paragraph(style="List Bullet"); p.add_run(hl)
    d.add_page_break()
    if lang == "en":
        heading(d, "Abstract", 1); para(d, EN.abstract(N))
        para(d, "Keywords: " + EN.KEYWORDS, italic=True)
        heading(d, "Resumen", 1); para(d, EN.resumen(N))
        para(d, "Palabras clave: " + EN.PALABRAS, italic=True)
    else:
        heading(d, "Resumen", 1); para(d, ES.resumen(N))
        para(d, "Palabras clave: " + ES.KEYWORDS, italic=True)
        heading(d, "Abstract", 1); para(d, ES.abstract_en(N))
        para(d, "Keywords: " + EN.KEYWORDS, italic=True)
    T = M.tables(N); tab_after = {"2.2 Demand": 0, "2.2 Demanda": 0, "2.4 Scenarios": 1, "2.4 Escenarios": 1,
                                  "3.2 Renewable versus nuclear supply": 2, "3.2 Suministro renovable frente a nuclear": 2,
                                  "3.5 Fusion": 3, "3.5 Fusión": 3, "3.7 Agricultural methane and the national system": 4,
                                  "3.7 Metano agropecuario y el sistema nacional": 4}
    pending = None
    for kind, *rest in M.body(N):
        if kind in ("h1", "h2") and pending is not None:
            table(d, *T[pending]); pending = None
        if kind == "h1": heading(d, rest[0], 1)
        elif kind == "h2":
            heading(d, rest[0], 2); pending = tab_after.get(rest[0])
        elif kind == "p": para(d, rest[0])
        elif kind == "fig": figure(d, rest[0], rest[1])
    if pending is not None: table(d, *T[pending])
    declarations(d, lang)
    heading(d, "References" if lang == "en" else "Referencias", 1)
    for ref in EN.REFERENCES:
        p = para(d, ref, size=11, align="left"); p.paragraph_format.left_indent = Cm(0.75); p.paragraph_format.first_line_indent = Cm(-0.75)
    name = "MX13_Manuscript_EN.docx" if lang == "en" else "MX13_Manuscrito_ES.docx"
    d.save(OUTD / name); return name


# ------------------------------------------------------------------------------------------------ supplementary material
def sm(lang):
    E = lang == "en"; d = base_doc(); S = N["S"]; A = N["A"]; sc = S["scenarios"]
    sys.path.insert(0, str(mx_numbers.REPO)); import mx1_inputs as I
    para(d, ("Supplementary Information: " + NE.TITLE) if E else ("Información Suplementaria: " + ES.TITLE), bold=True, size=13, align="left")
    author_block(d, lang)
    para(d, f"Version {VER}. All values are generated by the model repository ({REPO_URL})." if E else
            f"Versión {VER}. Todos los valores los genera el repositorio del modelo ({REPO_URL}).", italic=True, size=11)
    heading(d, "S1. Demand reconstruction and end uses" if E else "S1. Reconstrucción de la demanda y usos finales", 1)
    eu = S["end_use"]; seg_en = {"ldv": "Light-duty vehicles", "hdv": "On-road diesel (trucks, buses)", "rail": "Rail", "air": "Aviation",
                                 "marine": "Marine", "pipeline": "Pipeline compression", "farm": "Farm machinery",
                                 "construction": "Construction and mining", "industrial": "Industrial trucks"}
    seg_es = {"ldv": "Vehículos ligeros", "hdv": "Diésel carretero (camiones, autobuses)", "rail": "Ferrocarril", "air": "Aviación",
              "marine": "Marítimo", "pipeline": "Compresión en ductos", "farm": "Maquinaria agrícola",
              "construction": "Construcción y minería", "industrial": "Montacargas"}
    rows = [[(seg_en if E else seg_es)[k], f"{eu['demand_2023'][k]:.1f}", f"{eu['demand_2050'][k]:.1f}"] for k in eu["demand_2023"]]
    table(d, "Table S1. Fuel-equivalent service demand by category (TWh yr-1)." if E else
             "Cuadro S1. Demanda de servicio en equivalente de combustible por categoría (TWh/año).",
          ["Category" if E else "Categoría", "2023", "2050"], rows)
    para(d, (f"End uses in 2050: {N['eu_el']} TWh electricity, {N['eu_h2']} Mt direct hydrogen, {N['eu_liq']} TWh liquids including "
             f"{N['eu_jet']} TWh jet fuel; electric-highway wire demand {N['wire']} TWh in LC. Farm, construction and industrial-truck "
             f"energy (150, 70 and 15 PJ) and pipeline gas (25 PJ) are analyst assumptions because the national balance reports them "
             f"within other sectors. The 2023 transport rows reproduce BNE 2023 Table 3.17: road {N['b_road']} PJ (gasoline "
             f"{N['b_gaso']}, LPG {N['b_lpg']}, diesel {N['b_dsl']}), aviation {N['b_air']} PJ, rail and domestic navigation "
             f"{N['b_resid']} PJ split {N['b_rail']} / {N['b_marine']} PJ by the IMT mode ratio pending Table 3.18.") if E else
            (f"Usos finales en 2050: {N['eu_el']} TWh de electricidad, {N['eu_h2']} Mt de hidrógeno directo, {N['eu_liq']} TWh de "
             f"líquidos, incluidos {N['eu_jet']} TWh de turbosina; demanda de catenaria de {N['wire']} TWh en LC. La energía de "
             f"maquinaria agrícola, de construcción y de montacargas (150, 70 y 15 PJ) y el gas de ductos (25 PJ) son supuestos del "
             f"analista porque el balance nacional los reporta dentro de otros sectores. Las filas del transporte de 2023 reproducen "
             f"el Cuadro 3.17 del BNE 2023: autotransporte {N['b_road']} PJ (gasolinas {N['b_gaso']}, gas LP {N['b_lpg']}, diésel "
             f"{N['b_dsl']}), aviación {N['b_air']} PJ, ferrocarril y navegación nacional {N['b_resid']} PJ, divididos en "
             f"{N['b_rail']} / {N['b_marine']} PJ con la proporción modal del IMT hasta capturar el Cuadro 3.18."))
    heading(d, "S2. Technology costs" if E else "S2. Costos tecnológicos", 1)
    rows = [[k, f"{ref:g}", f"{lo:g}", f"{ref + 0.75 * (lo - ref):g}"] for k, (ref, lo) in I.COST_LEVERS.items()]
    table(d, "Table S2. Cost levers: reference, lower endpoint and target (f = 0.75)." if E else
             "Cuadro S2. Palancas de costo: referencia, extremo inferior y meta (f = 0.75).",
          ["Lever" if E else "Palanca", "Reference" if E else "Referencia", "Lower" if E else "Inferior", "Target" if E else "Meta"], rows)
    para(d, ("Units: capital USD kW-1; firming, transmission, charging and storage USD MWh-1; pyrolysis USD kW-1 H2; HTL and "
             "gasification USD t-1 dry; electric highway USD million km-1; hydrogen delivery and electrolysis USD kg-1. HTGR capital "
             "USD 2,327 kWt-1 (central learning, 200 world units); low and high reactor cases from the INL review.") if E else
            ("Unidades: capital en USD/kW; firmeza, transmisión, recarga y almacenamiento en USD/MWh; pirólisis en USD/kW de H2; HTL "
             "y gasificación en USD por t seca; carretera eléctrica en millones de USD por km; entrega de hidrógeno y electrólisis en "
             "USD/kg. Capital HTGR de 2,327 USD/kWt (aprendizaje central, 200 unidades mundiales); casos bajo y alto de reactores "
             "según la revisión del INL."))
    heading(d, "S3. Full scenario results" if E else "S3. Resultados completos de escenarios", 1)
    low = min(v["cost_bn"] for v in S["petroleum"].values()); rows = []
    for k, r in sc.items():
        rows.append([k, f"{r['integrated_cost_bn']:.2f}", f"{low - r['integrated_cost_bn']:.2f}", f"{r['transport_emissions_mt']:.1f}",
                     f"{100 * r['nuclear_share']:.0f}", f"{r['gw']['fusion']:.1f}", f"{r['h2_total_mt']:.2f}", f"{max(0, r['gas_pyrolysis_bcfd']):.2f}"])
    table(d, "Table S3. All solved cases (target costs unless suffixed _reference or _strong)." if E else
             "Cuadro S3. Todos los casos resueltos (costos meta salvo sufijo _reference o _strong).",
          ["Case" if E else "Caso", "Cost" if E else "Costo", "Saving" if E else "Ahorro", "Mt CO2e", "Nuclear %", "Fusion GW" if E else "Fusión GW",
           "H2 Mt", "Gas Bcf/d"], rows, size=8)
    rows = [[k, f"{v['cost_bn']:.2f}", f"{v['prices_usd_mwh']['gasoline']:.1f}", f"{v['prices_usd_mwh']['diesel']:.1f}", f"{v['emissions_mt']:.1f}"]
            for k, v in S["petroleum"].items()]
    table(d, "Table S4. Continued-petroleum cases." if E else "Cuadro S4. Casos de continuidad petrolera.",
          ["Case" if E else "Caso", "USD bn/yr" if E else "Mil MUSD/año", "Gasoline USD/MWh" if E else "Gasolina USD/MWh",
           "Diesel USD/MWh" if E else "Diésel USD/MWh", "Mt CO2e"], rows)
    heading(d, "S4. Sensitivities" if E else "S4. Sensibilidades", 1)
    sens = list(csv.DictReader(open(mx_numbers.REPO / "mx13_sensitivity.csv")))
    rows = [[r["case"], r["scenario"], f"{float(r['cost_bn']):.2f}", f"{float(r['saving_vs_lowest_petroleum_bn']):.2f}"] for r in sens]
    table(d, "Table S5. One-at-a-time sensitivities (USD billion yr-1)." if E else "Cuadro S5. Sensibilidades una a una (mil millones de USD al año).",
          ["Case" if E else "Caso", "Scenario" if E else "Escenario", "Cost" if E else "Costo", "Saving" if E else "Ahorro"], rows, size=8)
    figure(d, "MX13_Figure_S3.png", "Fig. S3. Annual 2050 cost of four scenarios in each sensitivity case." if E else
           "Fig. S3. Costo anual en 2050 de cuatro escenarios en cada caso de sensibilidad.")
    heading(d, "S5. Hydrogen, reactors and nuclear fuel" if E else "S5. Hidrógeno, reactores y combustible nuclear", 1)
    figure(d, "MX13_Figure_S4.png", "Fig. S4. Hydrogen production by route (a) and HTGR modules built (b)." if E else
           "Fig. S4. Producción de hidrógeno por ruta (a) y módulos HTGR construidos (b).")
    nf = A["nuclear_fuel"]["rows"]
    rows = [[r["scenario"], f"{r['uranium_t_per_yr']:,.0f}", f"{r['new_build_tu_per_yr']:,.1f}",
             "-" if r["years_identified_new_build_only"] is None else f"{r['years_identified_new_build_only']:,.0f}",
             "-" if r["breeder_startup_pu_needed_t"] is None else f"{r['breeder_startup_pu_needed_t']:,.0f}"] for r in nf]
    table(d, "Table S6. Uranium demand, new-build demand and breeder start-up plutonium." if E else
             "Cuadro S6. Demanda de uranio, demanda de nuevas centrales y plutonio de arranque de reproductores.",
          ["Scenario" if E else "Escenario", "Total t U/yr" if E else "Total t U/año", "New build t/yr" if E else "Nuevas t/año",
           "Years, identified (new)" if E else "Años, identificado (nuevas)", "Start-up Pu (t)" if E else "Pu de arranque (t)"], rows)
    para(d, ("Laguna Verde spent-fuel inventory (1,700 tHM at 1% Pu) is an analyst assumption. Mexico produced only 49 t U, at the "
             "Villa Aldama pilot plant in 1969-1971 (IAEA, 2026). No thorium resource is quantified; allanite and monazite occurrences "
             "in Oaxaca and other states are recorded only qualitatively.") if E else
            ("El inventario de combustible gastado de Laguna Verde (1,700 tML con 1% de Pu) es un supuesto del analista. México solo ha "
             "producido 49 t U, en la planta piloto de Villa Aldama en 1969-1971 (IAEA, 2026). No hay recurso de torio cuantificado; las "
             "ocurrencias de allanita y monacita en Oaxaca y otros estados solo se registran cualitativamente."))
    heading(d, "S6. Fusion status, December 2026" if E else "S6. Estado de la fusión, diciembre de 2026", 1)
    rows = ([["NIF (LLNL)", "8.6 MJ from 2.08 MJ laser energy, target gain 4.13 (7 Apr 2025)", "LLNL (2026)"],
             ["EAST / WEST tokamaks", "1,066 s and ~1,337 s H-mode / long pulses (Jan-Feb 2025)", "Banks (2025)"],
             ["ITER", "Research operation 2034; D-T 2039", "ITER Organization (2024)"],
             ["Helion Orion", "Construction began July 2025; power to Microsoft targeted 2028", "S&P Global (2025)"],
             ["CFS ARC", "400 MW plant, Virginia, early 2030s", "Virginia Office of the Governor (2024)"],
             ["Cost projections", "Mature USD 110-144/MWh; ARC-class USD 140-550/MWh", "Böhnlein et al. (2026); Araiinejad (2024)"]] if E else
            [["NIF (LLNL)", "8.6 MJ con 2.08 MJ de energía láser, ganancia de 4.13 (7 abr 2025)", "LLNL (2026)"],
             ["Tokamaks EAST / WEST", "1,066 s y ~1,337 s en modo H / pulsos largos (ene-feb 2025)", "Banks (2025)"],
             ["ITER", "Operación de investigación 2034; D-T 2039", "ITER Organization (2024)"],
             ["Helion Orion", "Construcción desde julio de 2025; energía para Microsoft prevista en 2028", "S&P Global (2025)"],
             ["CFS ARC", "Planta de 400 MW, Virginia, inicios de la década de 2030", "Virginia Office of the Governor (2024)"],
             ["Proyecciones de costo", "Madura 110-144 USD/MWh; tipo ARC 140-550 USD/MWh", "Böhnlein et al. (2026); Araiinejad (2024)"]])
    table(d, "Table S7. Fusion milestones used to frame the fusion scenarios." if E else "Cuadro S7. Hitos de fusión usados para enmarcar los escenarios de fusión.",
          ["Programme" if E else "Programa", "Status" if E else "Estado", "Source" if E else "Fuente"], rows)
    heading(d, "S7. Agricultural methane programme" if E else "S7. Programa de metano agropecuario", 1)
    figure(d, "MX13_Figure_S5.png", "Fig. S5. Abatement of the agricultural methane programme in LC." if E else
           "Fig. S5. Abatimiento del programa de metano agropecuario en LC.", width=9)
    m = sc["LC"]["methane_program"]
    para(d, (f"Cattle 33.8 million head; enteric emissions 53.4 Mt CO2e and manure 17.1 Mt CO2e (2018 inventory estimates). "
             f"Asparagopsis supplement {m['asparagopsis_t_dry'] / 1e3:.0f} kt dry yr-1 at 0.25% of dry-matter intake with adoption of 80% "
             f"(feedlot), 60% (dairy) and 15% (grazing); biomethane {m['biomethane_twh']:.1f} TWh yr-1. Sustained efficacy in grazing "
             f"cattle and in Mexican conditions is unverified.") if E else
            (f"Ganado bovino de 33.8 millones de cabezas; emisiones entéricas de 53.4 Mt CO2e y de estiércol de 17.1 Mt CO2e (estimaciones "
             f"del inventario 2018). Suplemento de Asparagopsis de {m['asparagopsis_t_dry'] / 1e3:.0f} kt secas al año a 0.25% del consumo "
             f"de materia seca, con adopción de 80% (engorda), 60% (lechería) y 15% (pastoreo); biometano de {m['biomethane_twh']:.1f} TWh "
             f"al año. No se ha verificado la eficacia sostenida en ganado en pastoreo ni en condiciones mexicanas."))
    heading(d, "S8. Marine biomass, Grid Harvester and maps" if E else "S8. Biomasa marina, Grid Harvester y mapas", 1)
    rows = [[z[2], z[3], z[1], f"{z[5][1]:g}", f"{z[9]:g}"] for z in I.SEAWEED]
    table(d, "Table S8. Candidate seaweed zones tied to offshore wind." if E else "Cuadro S8. Zonas candidatas de macroalgas ligadas a eólica marina.",
          ["Zone" if E else "Zona", "Species" if E else "Especies", "Foundation" if E else "Cimentación",
           "Design yield (t dry/ha/yr)" if E else "Rendimiento de diseño (t secas/ha/año)", "GW (DES)"], rows, size=8)
    figure(d, "MX13_Figure_S1_GridHarvester.png", "Fig. S1. Grid Harvester mechanism, side and plan views (reproduced from the U.S. "
           "companion design; no commercial-scale validation is claimed)." if E else
           "Fig. S1. Mecanismo del Grid Harvester, vistas lateral y en planta (reproducido del diseño estadounidense complementario; "
           "no se afirma validación a escala comercial).", width=9)
    figure(d, "MX13_Figure_S2_GridHarvester_Energy.png", "Fig. S2. Grid Harvester cycle-energy calculation under engineering "
           "assumptions (U.S. companion design)." if E else
           "Fig. S2. Cálculo de energía por ciclo del Grid Harvester con supuestos de ingeniería (diseño estadounidense complementario).")
    figure(d, "MX13_Figure_S6.png", f"Fig. S6. Electric-highway corridors ({N['ers_km']} km), routed by shortest path on the Natural "
           f"Earth 10m (1:10,000,000) federal highway network; other highways in grey." if E else
           f"Fig. S6. Corredores de carreteras eléctricas ({N['ers_km']} km), trazados por la ruta más corta sobre la red federal de "
           f"carreteras de Natural Earth 10m (1:10,000,000); las demás carreteras en gris.")
    figure(d, "MX13_Figure_S7.png", "Fig. S7. Candidate native-seaweed zones, Sargassum interception off Quintana Roo and coastal "
           "landing ports from Ensenada to Cancún, with design-build quantities." if E else
           "Fig. S7. Zonas candidatas de macroalgas nativas, intercepción de sargazo frente a Quintana Roo y puertos costeros de "
           "desembarque de Ensenada a Cancún, con cantidades de la construcción de diseño.")
    figure(d, "MX13_Figure_S8.png", "Fig. S8. Bamboo and hemp regions (no hemp on arid northern land), main field-residue states and "
           "agro-industrial residue states, with least-cost quantities." if E else
           "Fig. S8. Regiones de bambú y cáñamo (sin cáñamo en tierras áridas del norte), principales estados con residuos de campo y "
           "estados con residuos agroindustriales, con cantidades de mínimo costo.")
    heading(d, "S9. Agrifood heat cascade and nutrient balance" if E else "S9. Cascada de calor agroalimentaria y balance de nutrientes", 1)
    SRC = {"S44": "SIAP (2024)", "S34": "INEGI (2025b)", "S35": "SIAP (2024)", "S45": "SIAP (2024)", "S30": "Líder Empresarial (2026)",
           "S46": "COMERCAM (2025)", "S36": "SIAP (2024)", "S32": "SHCP (2025)", "S47": "SADER (2025)", "S49": "Portal Frutícola (2025)",
           "S37": "SADER (2025)", "S50": "SIAP (2024)", "S51": "CONAPESCA (2026)", "S48": "Assumption" if E else "Supuesto",
           "A": "Assumption" if E else "Supuesto", "C": "U.S. model" if E else "Modelo EUA"}
    U = {u["key"]: u for u in sc["LC"]["agrifood"]["uses"]}; rows = []
    FUEL_N = ({"lpg": "LPG", "gas": "Natural gas", "fueloil": "Fuel oil", "wood": "Firewood", "bagasse": "Bagasse", "grid": "Grid electricity"} if E else
              {"lpg": "Gas LP", "gas": "Gas natural", "fueloil": "Combustóleo", "wood": "Leña", "bagasse": "Bagazo", "grid": "Electricidad de red"})
    LAB_ES = {"chile": "Chile seco (guajillo, ancho, pasilla, chipotle)", "coffee": "Café (de cereza a pergamino seco)", "cacao": "Grano de cacao",
              "vanilla": "Beneficio de vainilla (Papantla)", "minor": "Jamaica, orégano, ajonjolí, mango deshidratado",
              "grain": "Secado de granos y frijol (maíz, sorgo, trigo, frijol)", "tequila": "Tequila (cocción de agave y destilación)",
              "agave_other": "Mezcal, sotol, bacanora (solo categoría industrial)", "ojuice": "Evaporadores de jugo de naranja",
              "sugar": "Vapor de ingenio (libera bagazo)", "dairy": "Pasteurización de leche", "nixtamal": "Nixtamalización en molinos de masa",
              "berries": "Empacadoras de berries (frío)", "avocado": "Empacadoras de aguacate (frío)", "lime": "Empacadoras de limón (frío)",
              "chile_verde": "Chile verde (frío)", "veg": "Jitomate, chile pimiento, papaya (frío)",
              "shade": "Casas sombra del Bajío: calor nocturno y deshumidificación", "shrimp": "Laboratorios de camarón y harina de subproductos"}
    UNIT_ES = {"t dry": "t secas", "t cherry": "t cereza", "t green": "t verde", "t": "t", "L": "L", "t oranges": "t naranja",
               "t cane": "t caña", "t milk": "t leche", "t maize": "t maíz", "t produce": "t producto"}
    for key, label, grp, qty, unit, mwh_u, reach, fuel, src in I.AGRIFOOD:
        u = U[key]
        rows.append([label if E else LAB_ES[key], f"{qty:,.0f} {unit if E else UNIT_ES[unit]}", f"{mwh_u:g}", f"{100 * reach:.0f}",
                     FUEL_N[fuel], f"{u['value_usd_per_mwh_rej']:.0f}", f"{u['served_twh']:.3f}", SRC.get(src, src)])
    table(d, "Table S9. Food uses of reactor reject heat: quantity, heat (or cooling) per unit in MWh, share within 30 km of a hub, "
             "fuel displaced, net value (USD per MWh of reject heat) and heat served in LC (TWh yr-1)." if E else
             "Cuadro S9. Usos alimentarios del calor residual: cantidad, calor (o frío) por unidad en MWh, porcentaje a menos de 30 km "
             "de un nodo, combustible desplazado, valor neto (USD por MWh de calor residual) y calor atendido en LC (TWh al año).",
          ["Use" if E else "Uso", "Quantity" if E else "Cantidad", "MWh/unit" if E else "MWh/unidad", "Reach %" if E else "Alcance %",
           "Fuel" if E else "Combustible", "Value" if E else "Valor", "LC TWh", "Source" if E else "Fuente"], rows, size=7)
    T_ = I.AGRIFOOD_TECH
    para(d, (f"Heat-pump coefficient of performance {T_['hp_cop_steam']}, absorption chiller {T_['abs_cop']}, electric chiller "
             f"{T_['chiller_cop']}, electricity USD {T_['elec_usd_mwh']:.0f} MWh-1, delivery USD {T_['delivery_usd_mwh']:.0f} and equipment "
             f"USD {T_['equipment_usd_mwh']:.0f} per MWh of reject heat (assumptions). Reach shares and heat intensities are assumptions; "
             f"quantities are sourced as listed.") if E else
            (f"Coeficiente de desempeño de la bomba de calor {T_['hp_cop_steam']}, enfriador de absorción {T_['abs_cop']}, enfriador "
             f"eléctrico {T_['chiller_cop']}, electricidad a {T_['elec_usd_mwh']:.0f} USD/MWh, entrega {T_['delivery_usd_mwh']:.0f} y equipo "
             f"{T_['equipment_usd_mwh']:.0f} USD por MWh de calor residual (supuestos). Los alcances y las intensidades térmicas son "
             f"supuestos; las cantidades tienen la fuente indicada."))
    rows = []
    for k in ("LC", "NNN", "RE100", "NUC50", "SF", "DES"):
        nu = sc[k]["nutrients"]
        rows.append([k] + [f"{nu['removed_kt'][e]:.0f} / {nu['recovered_from_routes_kt'][e] + nu['marine_supply_kt'][e]:.0f} / "
                           f"{nu['purchased_kt'][e]:.0f}" for e in "npk"] + [f"{nu['purchase_cost_bn']:.2f}"])
    table(d, "Table S10. Nutrient balance (kt yr-1): removed / returned by conversion routes and marine biomass / purchased." if E else
             "Cuadro S10. Balance de nutrientes (kt al año): extraído / devuelto por las rutas de conversión y la biomasa marina / comprado.",
          ["Scenario" if E else "Escenario", "N", "P", "K", "Fertilizer USD bn" if E else "Fertilizante mil MUSD"], rows)
    review_section(d, E); lp_section(d, E)
    heading(d, "S12. Changes from MX V1.1 and MX V1.2" if E else "S12. Cambios respecto a MX V1.1 y MX V1.2", 1)
    for line in (CHANGES_EN if E else CHANGES_ES)(N): bullet(d, line)
    heading(d, "S13. Reproducibility" if E else "S13. Reproducibilidad", 1)
    para(d, (f"Python 3.13 with numpy 2.5.3, scipy 1.18.1 and matplotlib 3.11.2 (requirements-mx13.txt). RUN_MX13.sh runs mx1_model.py, "
             f"mx1_analysis.py (512 draws, seed 1010), mx1_figures.py, mx1_maps.py and mx1_validate.py ({N_CHECKS} checks) and "
             f"writes MX13_SHA256.csv. Boundaries, coastline and highways: Natural Earth 10m, 1:10,000,000 scale (public domain); maps are schematic.") if E else
            (f"Python 3.13 con numpy 2.5.3, scipy 1.18.1 y matplotlib 3.11.2 (requirements-mx13.txt). RUN_MX13.sh ejecuta mx1_model.py, "
             f"mx1_analysis.py (512 sorteos, semilla 1010), mx1_figures.py, mx1_maps.py y mx1_validate.py ({N_CHECKS} verificaciones) "
             f"y escribe MX13_SHA256.csv. Límites, línea de costa y carreteras: Natural Earth 10m, escala 1:10,000,000 (dominio público); los mapas son esquemáticos."))
    moved_items(d, E)
    name = "MX13_Supplementary_Information_EN.docx" if E else "MX13_Informacion_Suplementaria_ES.docx"
    d.save(OUTD / name); return name


# ------------------------------------------------------------------------------------------------ title page, editor comments
def title_page(lang):
    E = lang == "en"; d = base_doc(line_numbers=False)
    para(d, EN.TITLE if E else ES.TITLE, bold=True, size=14, align="left")
    para(d, ("Running title: " if E else "Título corto: ") + (EN.RUNNING if E else ES.RUNNING), italic=True, size=11, align="left")
    author_block(d, lang)
    para(d, (f"Article type: Research article. Version: {VER}. {N_FIG} figures and {N_TAB} tables in the main text; "
             f"{N_FIG_S} supplementary figures. Graphical abstract (13 x 10 cm) supplied. Funding: none. Competing interests: none. Final approval and CRediT roles of C. Pahl and "
             f"P. Valdés Bacallao pending.") if E else
            (f"Tipo de artículo: Artículo de investigación. Versión: {VER}. {N_FIG} figuras y {N_TAB} cuadros en el texto principal; "
             f"{N_FIG_S} figuras suplementarias. Resumen gráfico (13 x 10 cm) incluido. Financiamiento: ninguno. Conflictos de intereses: ninguno. Pendientes la "
             f"aprobación final y los roles CRediT de C. Pahl y P. Valdés Bacallao."), align="left")
    name = "MX13_Title_Page_EN.docx" if E else "MX13_Portada_ES.docx"; d.save(OUTD / name); return name




# ------------------------------------------------------------------------------------------------ Nature Energy (MX V1.3)
def para_sup(d, text, size=None, align="justify"):
    """Paragraph whose {{n,m}} markers become superscript reference numbers."""
    p = d.add_paragraph()
    for k, piece in enumerate(re.split(r"\{\{([\d,]+)\}\}", text)):
        if not piece: continue
        r = p.add_run(piece); r.font.superscript = (k % 2 == 1)
        if size: r.font.size = Pt(size)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY, "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    p.paragraph_format.space_after = Pt(6)
    return p


NE_STATS = {}


def ne_manuscript():
    d = base_doc(); c = NE.Citer()
    para(d, NE.TITLE, bold=True, size=14, align="left")
    author_block(d, "en"); d.add_page_break()
    heading(d, "Abstract", 1); para(d, NE.abstract(N))
    main = NE.main(N); T = EN.tables(N)
    words = 0; table_done = False
    for kind, *rest in main:
        if kind == "h2":
            heading(d, rest[0], 2)
        elif kind == "h1":
            heading(d, rest[0], 1)
        elif kind == "p":
            t = c(rest[0]); words += len(re.sub(r"\{\{[\d,]+\}\}", "", t).split()); para_sup(d, t)
        elif kind == "fig":
            p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(PNG / rest[0]), width=Cm(16)); para_sup(d, c(rest[1]), size=10)
            if not table_done and rest[0].endswith("Figure_1.png"):
                t3 = T[2]; table(d, "Table 1 | " + t3[0].split(". ", 1)[1], t3[1], t3[2], size=7); table_done = True
    heading(d, "Methods", 1)
    for kind, txt in NE.methods(N):
        if kind == "h2": heading(d, txt, 2)
        else: para_sup(d, c(txt))
    heading(d, "Use of artificial intelligence", 2)
    para(d, "Artificial Inventor/Synthetic Scientist V63 (version 63) was used to write and run the model code, to prepare figures, "
            "maps and tables, to format references and to draft the text of all sections. Every number is generated by the released "
            "code and checked by 170 automated validation tests and a clean-copy reproduction. The authors reviewed and revised all "
            "content and take full responsibility for it.")
    heading(d, "Data availability", 1)
    para(d, "All input data are tabulated with their sources in the model repository and the Supplementary Information.")
    heading(d, "Code availability", 1)
    para(d, f"The {VER} model, results, uncertainty draws, validation script and figure code will be deposited as a flat repository "
            f"at {REPO_URL} (run with RUN_MX13.sh or RUN_MX13.bat; SHA-256 manifest included).")
    heading(d, "References", 1)
    for i, ref in enumerate(c.references(), 1):
        q = para(d, f"{i}. {ref}", size=10, align="left"); q.paragraph_format.left_indent = Cm(0.75); q.paragraph_format.first_line_indent = Cm(-0.75)
    heading(d, "Acknowledgements", 1)
    para(d, "The authors received no specific funding for this work.")
    heading(d, "Author contributions", 1)
    para(d, "J.K.B. conceived the study, built the model and wrote the manuscript. C.P. and P.V.B.: contributions to be confirmed by "
            "each author before submission. All authors must approve the final manuscript.")
    heading(d, "Competing interests", 1)
    para(d, "J.K.B. is associated with Cloud Wash Laundry Corporation (not yet incorporated). The other authors declare no competing "
            "interests. [To be completed for every author added before submission.]")
    NE_STATS.update(words=words, refs=len(c.references()), abstract=len(NE.abstract(N).split()),
                    display=len([b for b in main if b[0] == "fig"]) + 1)
    name = "MX13_Manuscript_NatureEnergy_EN.docx"; d.save(OUTD / name); return name


def ne_title_page():
    d = base_doc(line_numbers=False)
    para(d, NE.TITLE, bold=True, size=14, align="left"); author_block(d, "en")
    para(d, (f"Article type: Article. Version: {VER}. Abstract {NE_STATS['abstract']} words (limit 150); main text "
             f"{NE_STATS['words']} words excluding abstract, Methods, references and legends (limit about 3,000); "
             f"{NE_STATS['display']} display items (7 figures and 1 table; limit 8); {NE_STATS['refs']} references (guideline 50). "
             f"Supplementary Information supplied."), align="left")
    name = "MX13_Title_Page_NatureEnergy_EN.docx"; d.save(OUTD / name); return name


def ne_cover_letter():
    d = base_doc(line_numbers=False)
    para(d, "Cover letter", bold=True, size=13, align="left")
    para(d, "The Editor, Nature Energy", align="left")
    for t in [
        f"We submit the Article \"{NE.TITLE}\" for consideration in Nature Energy.",
        f"Mexico's NDC 3.0 commits the country to net-zero emissions by 2050, and transport uses half of its final energy. Using an "
        f"open national model, we compare renewable, fission and fusion supply for a Mexican transport system without petroleum, "
        f"together with the country's own uranium and thorium and the biomass needed for aviation. A mostly renewable system costs "
        f"US${N['LC_cost']} billion per year against US${N['pet_low']}-{N['pet_high']} billion for petroleum, but only if battery cars "
        f"become no more than US${N['bev_be']} per year dearer to own than combustion cars; nuclear power is useful mainly as heat for "
        f"methane pyrolysis, and Mexico's uranium could not fuel a nuclear-led fleet. Matching NDC 3.0 by 2035 needs adoption well "
        f"ahead of a linear path. These conditional results bear directly on current energy and climate decisions in a large "
        f"emerging economy and should interest Nature Energy's policy and systems readership.",
        "The manuscript is original and not under consideration elsewhere. The model, data, validation tests and figure code will be "
        "released openly. Use of artificial intelligence is described in Methods.",
        "Suggested reviewers (e-mail addresses to be verified; to our knowledge none has a relationship with the authors):"]:
        para(d, t)
    for nm, inst, topic in [("Idania Valdez-Vázquez", "Instituto de Ingeniería, UNAM", "bioenergy from Mexican crop residues"),
                            ("Julio Javier Martinell Benito", "Instituto de Ciencias Nucleares, UNAM", "plasma physics and fusion"),
                            ("Octavio Alonso Castelán-Ortega", "Universidad Autónoma del Estado de México", "cattle methane in Mexico")]:
        q = d.add_paragraph(style="List Bullet"); q.add_run(f"{nm}, {inst} ({topic}); e-mail: [to be verified]")
    para(d, "Sincerely,", align="left"); para(d, "Jonathan Karl Bily, on behalf of all authors", align="left")
    name = "MX13_Cover_Letter_NatureEnergy_EN.docx"; d.save(OUTD / name); return name



def response_to_review(lang):
    """Point-by-point response to the independent review of MX V1.1 (all numbers from the model outputs)."""
    E = lang == "en"; d = base_doc(line_numbers=False)
    para(d, "Response to the independent review of MX V1.1" if E else "Respuesta a la revisión independiente de MX V1.1", bold=True,
         size=13, align="left")
    para(d, (f"Manuscript: \"{EN.TITLE}\". Revised version: {VER}. Every number below is computed by the released code.") if E else
            (f"Manuscrito: \"{ES.TITLE}\". Versión revisada: {VER}. Cada número se calcula con el código publicado."), italic=True, size=11)
    R = [("Journal fit and AI policy" if E else "Revista y política de IA",
          ("Atmósfera's policy limits AI to minor language tasks and excludes AI-made figures, which conflicts with our full disclosure. "
           "The package is now journal-neutral; the disclosure naming Artificial Inventor/Synthetic Scientist V63 is kept unchanged, "
           "and the paper will go to a journal whose policy accepts that disclosure.") if E else
          ("La política de Atmósfera limita la IA a tareas menores de redacción y excluye figuras hechas con IA, lo que choca con nuestra "
           "declaración completa. El paquete es ahora neutral respecto a la revista; se conserva sin cambios la declaración que nombra a "
           "Artificial Inventor/Synthetic Scientist V63, y el artículo se enviará a una revista cuya política acepte esa declaración.")),
         ("Prior Mexican work" if E else "Trabajos mexicanos previos",
          ("Chávez-Baeza and Sheinbaum-Pardo (2014) and Solís Ávila and Sheinbaum Pardo (2016) are now cited and described in the "
           "Introduction.") if E else
          ("Ahora se citan y describen en la Introducción Chávez-Baeza y Sheinbaum-Pardo (2014) y Solís Ávila y Sheinbaum Pardo (2016).")),
         ("Aviation baseline" if E else "Línea base de aviación",
          (f"Confirmed. The whole baseline was rebuilt from BNE 2023 Table 3.17: road {N['b_road']}, aviation {N['b_air']} "
           f"({N['b_air_share']}%), rail and navigation {N['b_resid']} PJ. The rail/marine split of the residual still uses the IMT ratio "
           f"and is flagged until Table 3.18 is entered. 2050 jet demand rose from {N['old_jet']} to {N['eu_jet']} TWh.") if E else
          (f"Confirmado. Toda la línea base se reconstruyó con el Cuadro 3.17 del BNE 2023: autotransporte {N['b_road']}, aviación "
           f"{N['b_air']} ({N['b_air_share']}%), ferrocarril y navegación {N['b_resid']} PJ. La división ferroviaria-marítima del residuo "
           f"aún usa la proporción del IMT y queda señalada hasta capturar el Cuadro 3.18. La turbosina de 2050 subió de "
           f"{N['old_jet']} a {N['eu_jet']} TWh.")),
         ("Diesel IEPS" if E else "IEPS del diésel",
          f"Confirmed and corrected: cuota 0.7981 MXN L-1 (Acuerdo 173/2026); pre-tax diesel USD {N['dsl_l']} L-1." if E else
          f"Confirmado y corregido: cuota de 0.7981 pesos por litro (Acuerdo 173/2026); diésel sin impuestos {N['dsl_l']} USD por litro."),
         ("Fusion cap" if E else "Límite de fusión",
          (f"Confirmed coding error; the cap is now 15% of total generation, with a validation check. Break-even: USD {N['fus_lc']} "
           f"(LC, NNN) and {N['fus_re']} (RE100) MWh-1.") if E else
          (f"Error de codificación confirmado; el límite es ahora 15% de la generación total, con verificación. Equilibrio: "
           f"{N['fus_lc']} (LC, NNN) y {N['fus_re']} (RE100) USD por MWh.")),
         ("Electricity additionality, hourly adequacy, transmission" if E else "Adicionalidad eléctrica, suficiencia horaria, transmisión",
          (f"New NEWGEN and NNN_NEWGEN scenarios exclude existing hydro, geothermal and Laguna Verde (+USD {N['NEWGEN_dLC']} bn yr-1 "
           f"for LC); an opportunity-cost case adds USD {N['s_opp_d']} bn; a transmission case USD {N['s_tx_d']} bn. A representative-day "
           f"screen shows up to {N['h_LC_max']} GWh d-1 of storage shifting the annual LP did not buy; its cost adder is USD "
           f"{N['h_LC_add']} bn yr-1 for LC. Full hourly dispatch remains future work.") if E else
          (f"Los nuevos escenarios NEWGEN y NNN_NEWGEN excluyen la hidroeléctrica, la geotérmica y Laguna Verde existentes (+{N['NEWGEN_dLC']} "
           f"mil MUSD al año en LC); un caso de costo de oportunidad agrega {N['s_opp_d']}; uno de transmisión {N['s_tx_d']}. Un tamizaje "
           f"de días representativos muestra hasta {N['h_LC_max']} GWh diarios de almacenamiento que el PL anual no compró; su cargo es "
           f"de {N['h_LC_add']} mil MUSD al año en LC. El despacho horario completo queda como trabajo futuro.")),
         ("Battery-car ownership and stress tests" if E else "Propiedad de autos eléctricos y pruebas de estrés",
          (f"Break-even USD +{N['bev_be']} per vehicle-year; at +300 and +600 LC costs USD {N['s_bev300']} and {N['s_bev600']} bn yr-1, "
           f"above the cheapest petroleum case. The joint draws now span -400 to +600; {N['j_LC_share']}% of LC draws save money (was "
           f"100%). The abstract and conclusions state this condition.") if E else
          (f"Equilibrio de +{N['bev_be']} USD por vehículo al año; con +300 y +600 LC cuesta {N['s_bev300']} y {N['s_bev600']} mil MUSD "
           f"al año, por encima del petróleo más barato. Los sorteos abarcan ahora de -400 a +600; ahorran {N['j_LC_share']}% de los "
           f"sorteos de LC (antes 100%). El resumen y las conclusiones enuncian esta condición.")),
         ("Solid carbon" if E else "Carbono sólido",
          (f"Revenue USD {N['c_rev']} bn yr-1 in LC. Zero value +USD {N['s_c0_d']} bn, 25% value +{N['s_c25_d']}, storage only "
           f"+{N['s_cst_d']}; LC stays cheapest. End-of-life oxidation without displacement could return up to {N['c_eol']} Mt CO2 "
           f"yr-1, reported outside the partial boundary. Carbon value is also drawn in the joint uncertainty.") if E else
          (f"Ingreso de {N['c_rev']} mil MUSD al año en LC. Valor cero +{N['s_c0_d']}, 25% del valor +{N['s_c25_d']}, solo "
           f"almacenamiento +{N['s_cst_d']}; LC sigue siendo el más barato. La oxidación al final de la vida sin desplazamiento podría "
           f"devolver hasta {N['c_eol']} Mt CO2 al año, reportados fuera del límite parcial. El valor del carbono también se sortea.")),
         ("Jet-fuel qualification" if E else "Calificación de la turbosina",
          (f"All jet now pays upgrading (USD 10 MWh-1, 0.8 kg H2 MWh-1). JETQ counts only ASTM D7566 routes plus 5% D1655 co-processing: "
           f"+USD {N['JETQ_dLC']} bn yr-1, {N['JETQ_em']} Mt CO2e yr-1.") if E else
          (f"Toda la turbosina paga ahora su mejora (10 USD por MWh, 0.8 kg H2 por MWh). JETQ cuenta solo rutas ASTM D7566 más 5% de "
           f"coprocesamiento D1655: +{N['JETQ_dLC']} mil MUSD al año, {N['JETQ_em']} Mt CO2e al año.")),
         ("Fertilizer, double counting, water, land-use change" if E else "Fertilizante, doble conteo, agua, cambio de uso del suelo",
          ("Purchased N-P-K for bamboo and hemp is now in the objective; residue prices already include nutrient replacement, so "
           "nothing is counted twice. Water for electrolysis is reported; irrigation water and land-use-change emissions are not "
           "modelled and are stated as limitations (bamboo is placed on degraded pasture and former orchards, hemp on non-arid land).") if E else
          ("El N-P-K comprado para bambú y cáñamo está ahora en la función objetivo; los precios de los residuos ya incluyen la "
           "reposición, así que nada se cuenta dos veces. Se reporta el agua de electrólisis; el agua de riego y las emisiones por "
           "cambio de uso del suelo no se modelan y se declaran como limitaciones.")),
         ("Heat cascade geography and heat-pump electricity" if E else "Geografía de la cascada de calor y electricidad de bombas",
          (f"Sales are limited to built sites: LC builds {N['sites_n']} ({N['sites_names']}), reaching {N['sites_share']}% of the market; "
           f"heat sold {N['old_heat']} to {N['ag_sold']} TWh. Heat-pump electricity is a system load; CO2 avoided is {N['ag_co2']} Mt gross "
           f"and {N['ag_co2_net']} Mt net.") if E else
          (f"Las ventas se limitan a los sitios construidos: LC construye {N['sites_n']} ({N['sites_names'].replace(' and ', ' y ')}), que "
           f"alcanzan {N['sites_share']}% del mercado; calor vendido de {N['old_heat']} a {N['ag_sold']} TWh. La electricidad de las "
           f"bombas es carga del sistema; el CO2 evitado es {N['ag_co2']} Mt bruto y {N['ag_co2_net']} Mt neto.")),
         ("Asparagopsis heat" if E else "Calor para Asparagopsis",
          (f"Now in the LP: {N['asp_twh']} TWh yr-1, {N['asp_hub']} from hubs and {N['asp_hp']} from heat pumps.") if E else
          (f"Ahora en el PL: {N['asp_twh']} TWh al año, {N['asp_hub']} de los nodos y {N['asp_hp']} de bombas de calor.")),
         ("\"Petroleum-free\" versus fossil" if E else "\"Sin petróleo\" frente a fósil",
          (f"Title, abstract, text and figures now say \"without petroleum\" and report fossil gas: {N['fg_tot']} TWh yr-1 in LC "
           f"(pyrolysis {N['fg_pyro']}, compressors {N['fg_pipe']}).") if E else
          (f"El título, el resumen, el texto y las figuras dicen ahora \"sin petróleo\" y reportan el gas fósil: {N['fg_tot']} TWh al "
           f"año en LC (pirólisis {N['fg_pyro']}, compresores {N['fg_pipe']}).")),
         ("NDC 3.0, 2035, modal shift, pollutants, energy security" if E else "NDC 3.0, 2035, cambio modal, contaminantes, seguridad energética",
          (f"A 2035 screen shows a linear path cuts transport emissions {N['ndc_lin_cut']}% below 2023; a proportional NDC 3.0 cut needs "
           f"{N['ndc_x_lo']}-{N['ndc_x_hi']}% adoption by 2035. MODAL (transit, e-buses, rail freight) is added (+USD {N['MODAL_dLC']} bn "
           f"at assumed costs, without co-benefits). Energy security is discussed via gas use. Urban pollutants remain unquantified "
           f"and are named as the next step.") if E else
          (f"Un tamizaje de 2035 muestra que una trayectoria lineal reduce {N['ndc_lin_cut']}% las emisiones del transporte respecto a "
           f"2023; un recorte proporcional a la NDC 3.0 exige {N['ndc_x_lo']}-{N['ndc_x_hi']}% de adopción en 2035. Se agrega MODAL "
           f"(transporte público, autobuses eléctricos, carga ferroviaria; +{N['MODAL_dLC']} mil MUSD con costos supuestos, sin "
           f"cobeneficios). La seguridad energética se discute mediante el uso de gas. Los contaminantes urbanos siguen sin cuantificarse.")),
         ("Formatting and figures" if E else "Formato y figuras",
          (f"Title page counts {N_FIG} figures and {N_TAB} tables; graphical abstract exactly 13 x 10 cm; Fig. S1 carries 300 dpi "
           "metadata; Fig. 7 shows hemp and built versus candidate sites and zones; Natural Earth is stated as 1:10,000,000 and maps "
           "as schematic; the full LP formulation is in SM S11; new references were checked against their records.") if E else
          (f"La portada cuenta {N_FIG} figuras y {N_TAB} cuadros; el resumen gráfico mide exactamente 13 x 10 cm; la Fig. S1 lleva "
           "metadatos de 300 dpi; la Fig. 7 muestra el cáñamo y los sitios y zonas construidos frente a candidatos; Natural Earth se "
           "indica a 1:10,000,000 y los mapas como esquemáticos; la formulación completa del PL está en el MS S11."))]
    for k, (t, txt) in enumerate(R, 1):
        heading(d, f"{k}. {t}", 2); para(d, txt)
    name = "MX13_Response_to_Review_EN.docx" if E else "MX13_Respuesta_a_la_Revision_ES.docx"; d.save(OUTD / name); return name


def letters():
    """Mexican-Spanish letters: personal invitation to President Sheinbaum, and invitation to Mexican researchers."""
    out = []
    d = base_doc(line_numbers=False)
    para(d, "[Lugar], [fecha]", align="left")
    para(d, "Dra. Claudia Sheinbaum Pardo\nPresidenta Constitucional de los Estados Unidos Mexicanos\nPalacio Nacional, Ciudad de México",
         align="left")
    para(d, "Asunto: invitación personal a participar como coautora de un artículo para Nature Energy", bold=True, align="left")
    para(d, "Estimada doctora Sheinbaum:", align="left")
    for t in [
        f"Me permito invitarla personalmente a participar como coautora del artículo \"{NE.TITLE}\" ({VER}), que preparamos para "
        f"la revista Nature Energy con un modelo abierto del sistema energético del transporte mexicano. Le escribo a usted en lo "
        f"personal porque su trabajo académico, en particular Chávez-Baeza y Sheinbaum-Pardo (2014) y Solís Ávila y Sheinbaum Pardo "
        f"(2016), es antecedente directo de este análisis, que ahora citamos.",
        f"Con costos tecnológicos meta, el sistema de mínimo costo costaría {N['LC_cost']} mil millones de dólares al año, frente a "
        f"{N['pet_low']}-{N['pet_high']} mil millones con petróleo, y reduciría las emisiones parciales del transporte de {N['pet_em']} a "
        f"{N['LC_em']} Mt CO2e al año. Es mayoritariamente renovable; excluir nuevas centrales nucleares, como hace la política actual, "
        f"cuesta {N['NNN_dLC']} mil millones al año más. El ahorro depende de que poseer un auto eléctrico no cueste más de {N['bev_be']} "
        f"dólares al año por encima de uno de gasolina, y el sistema de mínimo costo aún usa gas fósil para producir hidrógeno.",
        f"Respecto de la NDC 3.0, una adopción lineal reduciría las emisiones del transporte {N['ndc_lin_cut']}% respecto a 2023 en "
        f"2035; un recorte proporcional a la meta nacional requeriría convertir {N['ndc_x_lo']}-{N['ndc_x_hi']}% del sistema para "
        f"ese año.",
        "El modelo y los borradores se prepararon con apoyo de Artificial Inventor/Synthetic Scientist V63, una herramienta de "
        "inteligencia artificial que desarrollé; los autores revisamos todo el contenido y asumimos la responsabilidad por él.",
        "Este manuscrito forma parte de una serie de unos veinte manuscritos que se encuentran en preparación o en evaluación. Todos "
        "los resultados de este estudio son tamizajes condicionales, no pronósticos, y el código, los datos y las verificaciones se "
        "publicarán de forma abierta.",
        "Las normas de autoría de Nature piden que cada autor haga una contribución sustancial (por ejemplo, la revisión crítica de "
        "los escenarios de demanda, de la lectura de la NDC 3.0 y de las implicaciones de política), apruebe la versión final y "
        "responda por el trabajo. Su cargo actual se declararía como posible conflicto de intereses, como exige la revista. Si su "
        "agenda no lo permite, con gusto reconoceríamos sus comentarios, o los de quien usted designe, en los agradecimientos.",
        "También invitaremos a especialistas mexicanos, entre ellos el Dr. Juan Carlos Solís Ávila y el Dr. Carlos Chávez Baeza, a "
        "revisar el modelo. Le adjunto el manuscrito en inglés y la edición completa en español."]:
        para(d, t)
    para(d, "Atentamente,", align="left")
    para(d, "Jonathan Karl Bily\nCloud Wash Laundry Corporation (en constitución)\njonathan@cloudwashlaundry.com", align="left")
    name = "MX13_Carta_Presidenta_Sheinbaum_ES.docx"; d.save(OUTD / name); out.append(name)
    d = base_doc(line_numbers=False)
    para(d, "[Lugar], [fecha]", align="left")
    para(d, "Dr. Juan Carlos Solís Ávila [institución por confirmar]\nDr. Carlos Chávez Baeza [institución por confirmar]", align="left")
    para(d, "Asunto: invitación a revisar un modelo abierto de transporte sin petróleo para México", bold=True, align="left")
    para(d, "Estimados doctores:", align="left")
    for t in [
        f"Sus trabajos con la Dra. Claudia Sheinbaum Pardo sobre energía y emisiones del autotransporte (Chávez-Baeza y "
        f"Sheinbaum-Pardo, 2014; Solís Ávila y Sheinbaum Pardo, 2016) son antecedentes directos de nuestro estudio \"{ES.TITLE}\" "
        f"({VER}), y los citamos en él. Nos gustaría invitarlos a revisar el modelo y el manuscrito antes de su envío a una revista.",
        f"El modelo reconstruye la línea base de 2023 con el Cuadro 3.17 del Balance Nacional de Energía 2023 y compara once "
        f"escenarios renovables, nucleares y de fusión hacia 2050, con un tamizaje del hito de 2035 de la NDC 3.0. Su experiencia en "
        f"modelación de abajo hacia arriba del autotransporte sería muy valiosa para revisar la demanda, el cambio modal y los "
        f"supuestos de propiedad vehicular, que son los que más influyen en el resultado.",
        "Podemos compartir el repositorio completo (código, datos, validación y sumas SHA-256) y los manuscritos en español y en "
        "inglés. El modelo se preparó con apoyo de Artificial Inventor/Synthetic Scientist V63, lo que se declara en el manuscrito.",
        "Si les interesa, con gusto acordamos la forma de participación que prefieran, sea como revisores o como colaboradores."]:
        para(d, t)
    para(d, "Atentamente,", align="left")
    para(d, "Jonathan Karl Bily\njonathan@cloudwashlaundry.com", align="left")
    name = "MX13_Carta_Investigadores_ES.docx"; d.save(OUTD / name); out.append(name)
    return out


if __name__ == "__main__":
    out = [ne_manuscript(), ne_title_page(), ne_cover_letter(), manuscript("es"), sm("en"), sm("es"), title_page("es"),
           response_to_review("en"), response_to_review("es")] + letters()
    print(NE_STATS)
    print(out)
