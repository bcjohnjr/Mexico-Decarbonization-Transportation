"""MX V2.0 Nature Energy Article (English). Citations are written as [@key] or [@key1;key2] and become numbered, superscript
references in order of first appearance. Every result is formatted from model outputs (n20.load())."""
import re
import mx_text_en as OLD

TITLE = "Solar heat, domestic gas or fusion for Mexican transport without petroleum or new fission"
SHORT_TITLE = "Mexican transport without petroleum or new fission"


def _old(prefix):
    hits = [r for r in OLD.REFERENCES if r.startswith(prefix)]
    assert len(hits) == 1, prefix
    return hits[0]


REF = {
    "sener25a": _old("SENER. 2025a"), "sener25b": _old("SENER. 2025b"), "inecc": _old("INECC. 2025"), "mbn26": _old("MBN. 2026"),
    "semarnat": _old("SEMARNAT. 2025"), "wna26": _old("WNA. 2026a"), "chavez": _old("Chávez-Baeza"), "solis": _old("Solís Ávila"),
    "valdez": _old("Valdez-Vázquez"), "molina": _old("Molina-Guerrero"), "sanchez": _old("Sánchez-Bastardo"), "wendt": _old("Wendt"),
    "cne": _old("CNE. 2026"), "shcp": _old("SHCP. 2026"), "banxico": _old("Banxico"), "highs": _old("Huangfu"), "scipy": _old("Virtanen"),
    "gaceta": _old("Gaceta UNAM"), "mnd": _old("MND. 2025"), "aguirre": _old("Aguirre-Cadena"), "schlomer": _old("Schlömer"),
    "natearth": _old("Natural Earth"), "astm": _old("ASTM International"), "neaiaea": _old("NEA and IAEA"), "uthdepo": _old("IAEA. 2026"),
    "llnl": _old("LLNL"), "iter": _old("ITER Organization"), "banks": _old("Banks M"), "helion": _old("S&P Global"),
    "cfs": _old("Virginia Office"), "bohnlein": _old("Böhnlein"), "araiinejad": _old("Araiinejad"), "inegi": _old("INEGI. 2025a"),
    "zertuche": _old("Zertuche"), "wright": _old("Wright TP"), "sict": _old("SICT. 2025"),
    "ingenhoven": "Ingenhoven P, Lee L, Saw W, Rafique MM, et al. 2023. Techno-economic assessment from a transient simulation of a "
                  "concentrated solar thermal plant to deliver high-temperature industrial process heat. Renewable and Sustainable "
                  "Energy Reviews 185: 113626. https://doi.org/10.1016/j.rser.2023.113626",
    "wang": "Wang Y, et al. 2024. Techno-economic analysis of concentrating solar thermal for supplying high-temperature industrial "
            "process heat. Asia-Pacific Solar Research Conference, Sydney, 3-5 December 2024. Australian PV Institute.",
    "stengler": "Stengler J, Bülow M, Pitz-Paal R. 2025. Concentrating solar technologies for low-carbon energy. Nature Reviews Clean "
                "Technology 1: 719-733. https://doi.org/10.1038/s44359-025-00096-4",
    "alvarez": "Alvarez RA, Zavala-Araiza D, Lyon DR, et al. 2018. Assessment of methane emissions from the U.S. oil and gas supply "
               "chain. Science 361: 186-188. https://doi.org/10.1126/science.aar7204",
    "secihti": "Comité Científico sobre Soberanía Energética y Yacimientos de Gas Natural no Convencional. 2026. Resultados del análisis "
               "del Comité Científico sobre yacimientos de gas natural no convencional (6 August 2026). Secretaría de Ciencia, "
               "Humanidades, Tecnología e Innovación, Mexico City. https://secihti.mx/wp-content/uploads/2026/08/Analisis_Grupo_Gas_No_Convencional_VF.pdf",
    "mbnshale": "Mexico Business News. 2026. Committee narrows Mexico's shale options to two basins. Mexico Business News, Mexico City, "
                "August 2026.",
    "argus": "Argus Media. 2026. Mexico fracking report sets limits on development. Argus Media, London, August 2026.",
    "semar": "Publimetro. 2026. Semar reforzará combate al sargazo con buques y 50 kilómetros de barreras. Publimetro México, "
             "30 July 2026 (Secretaría de Marina figures).",
    "iaea26": "International Atomic Energy Agency. 2026. IAEA World Fusion Outlook 2026, 4th edn. IAEA, Vienna.",
    "iaea25": "Anikeev A, et al. 2025. IAEA World Fusion Outlook 2025. International Atomic Energy Agency, Vienna. "
              "https://doi.org/10.61092/iaea.agh6-zpih",
    "nrc": "U.S. Nuclear Regulatory Commission. 2026. Regulatory framework for fusion machines; proposed rule. Federal Register 91: "
           "9476-9498, 26 February 2026.",
    "typeone": "Type One Energy. 2025. TVA and Type One Energy accelerate fusion commercialization in Tennessee. Press release, "
               "19 September 2025.",
    "iata": "International Air Transport Association. 2026. Global outlook for air transport, December 2026 (jet fuel US$156 per "
            "barrel in 2026 and US$90 in 2025; sustainable aviation fuel US$3,090 per tonne). IATA, Geneva, 8 December 2026.",
    "epa": "U.S. Environmental Protection Agency. 2025. Sargassum inundation events (SIEs): impacts on the economy. US EPA, Washington, DC.",
    "poresto": "Por Esto. 2026. Quintana Roo registra más de 156 mil toneladas de sargazo recolectadas en 2026. Por Esto, Mérida, "
               "28 October 2026 (Secretaría de Marina figures).",
    "nmas": "N+. 2026. Sargazo en Tulum, factor para la crisis de turismo. N+ Quintana Roo, December 2026 (federal budget of 2,600 "
            "million pesos for Sargassum in 2027; hotel clean-up costs).",
    "forbes": "Forbes México. 2026. Hoteles del Caribe mexicano invierten contra el sargazo. Forbes México, September 2026 (EFE).",
    "pehl": "Pehl M, Arvesen A, Humpenöder F, Popp A, Hertwich EG, Luderer G. 2017. Understanding future emissions from low-carbon "
            "power systems by integration of life-cycle assessment and integrated energy modelling. Nature Energy 2: 939-945. "
            "https://doi.org/10.1038/s41560-017-0032-9",
    "rodriguez": "Rodríguez-Martínez RE, Torres-Conde EG, Jordán-Dahlgren E. 2023. Pelagic Sargassum cleanup cost in Mexico. Ocean & "
                 "Coastal Management 237: 106542.",
    "mndsarg": "Mexico News Daily. 2026. Sargassum season's official over, a month later than last year. Mexico News Daily, "
               "9 November 2026 (Quintana Roo Ministry of Ecology and Environment figures).",
    "usf": "PBS NewsHour. 2026. Huge blankets of seaweed are smothering coastlines from the Caribbean to Mexico (University of South "
           "Florida Optical Oceanography Lab estimates). PBS, 2026.",
    "rao": "Rao P, et al. Energy considerations associated with increased adoption of seawater desalination in the United "
           "States. Lawrence Berkeley National Laboratory, Berkeley, CA.",
    "ieadesal": "International Energy Agency. 2025. Wired for water: how electrification is transforming desalination. IEA, Paris.",
    "aalborg": "Aalborg University. 2025. Techno-economic assessment of seawater reverse osmosis and minimal-liquid-discharge "
               "desalination (Moroccan case; conventional SWRO 0.70 USD m-3 at 3.8 kWh m-3). Open-access article, Aalborg University.",
    "saki": "Saki M, et al. 2025. Assessing solid carbon from methane cracking as a soil amendment: effects on soil hydraulic "
            "properties, soil biology and heavy metal mobility. EGUsphere preprint egusphere-2025-3866.",
    "ibrahimi": "Ibrahimi K, Alghamdi AG. 2022. Available water capacity of sandy soils as affected by biochar application: a "
                "meta-analysis. FAO AGRIS record, 2022.",
    "sanquintin": "Primera Hora (EFE). 2018. Usarán agua de mar en México para enfrentar la sequía. Primera Hora, San Juan.",
    "longmott": "World Nuclear News. 2026. US issues landmark construction permit for Texas SMR plant (Dow and X-energy, Long Mott "
                "Generating Station, four Xe-100 HTGRs). World Nuclear News, November 2026.",
    "abou": _old("Abou-Jaoude"),
    "roque21": "Roque, B. M. et al. Red seaweed (Asparagopsis taxiformis) supplementation reduces enteric methane by over 80 percent "
               "in beef steers. PLoS ONE 16, e0247820 (2021).",
    "roque19": "Roque, B. M., Salwen, J. K., Kinley, R. & Kebreab, E. Inclusion of Asparagopsis armata in lactating dairy cows' diet "
               "reduces enteric methane emission by over 50 percent. J. Clean. Prod. 234, 132-138 (2019).",
    "stefenoni": "Stefenoni, H. A. et al. Effects of the macroalga Asparagopsis taxiformis and oregano leaves on methane emission, "
                 "rumen fermentation, and lactational performance of dairy cows. J. Dairy Sci. 104, 4157-4173 (2021).",
    "meofilho": "Meo-Filho, P. et al. Mitigating methane emissions in grazing beef cattle with a seaweed-based feed additive: "
                "implications for climate-smart agriculture. Proc. Natl Acad. Sci. USA 121, e2410863121 (2024).",
    "resetarits": "Resetarits, H. M., Dishon, G. & Agarwal, V. The effects of temperature and CO2 enrichment on the red seaweed "
                  "Asparagopsis taxiformis from Southern California with implications for aquaculture. J. Phycol. 60, 1567-1584 (2024).",
    "vucko": "Vucko, M. J. et al. The effects of processing on the in vitro antimethanogenic capacity and concentration of secondary "
             "metabolites of Asparagopsis taxiformis. J. Appl. Phycol. 29, 1577-1586 (2017).",
    "tan23": "Tan, S. et al. Shelf-life stability of Asparagopsis bromoform in oil and freeze-dried powder. J. Appl. Phycol. 35, "
             "291-299 (2023).",
    "roest": "van der Roest, E. et al. Utilisation of waste heat from PEM electrolysers - unlocking local optimisation. Int. J. "
             "Hydrogen Energy 48, 27872-27891 (2023).",
    "talukdar": "Talukdar, M. et al. Techno-economic analysis of underground hydrogen storage in Europe. iScience 27, 108771 (2024).",
    "shrimp26": "El Imparcial. Denuncian que ingreso irregular de camarón ecuatoriano está desplomando el precio del producto mexicano. "
                "El Imparcial, 2 June 2026; and Acuacultores tomaron las oficinas de Conapesca en Mazatlán. 14 July 2026.",
    "totoaba": "Mexico News Daily. 40,000 totoaba released in Gulf of California; species' survival 'guaranteed' (farmed totoaba meat "
               "about 280 pesos per kilogram).",
    "era5": "Hersbach, H. et al. The ERA5 global reanalysis. Q. J. R. Meteorol. Soc. 146, 1999-2049 (2020).",
    "pvlib": "Holmgren, W. F., Hansen, C. W. & Mikofski, M. A. pvlib python: a python package for modeling solar energy systems. "
             "J. Open Source Softw. 3, 884 (2018).",
    "staffell": "Staffell, I. & Pfenninger, S. Using bias-corrected reanalysis to simulate current and future wind power output. "
                "Energy 114, 1224-1239 (2016).",
    "nasapower": "NASA Langley Research Center. POWER (Prediction Of Worldwide Energy Resources) hourly data, 2010-2025. "
                 "https://power.larc.nasa.gov (accessed December 2026).",
    "ghcnh": "NOAA National Centers for Environmental Information. Global Historical Climatology Network hourly (GHCNh), "
             "Mexican stations 2010-2025 (accessed December 2026).",
    "expwind": "Expansión. La energía eólica retrocede en México: su participación cae al nivel de 2019 (generation 19.9 million "
               "MWh in 2024). Expansión, 11 November 2025.",
    "expoax": "Expansión. Tamaulipas busca desplazar a Oaxaca como la capital eólica del país (Oaxaca 2,758 MW, Tamaulipas "
              "1,715 MW). Expansión, 15 December 2025.",
    "onexpo": "Expansión. 2026. Gasolineros piden reconocer inflación, salarios y regulación (Onexpo Nacional: average operating "
              "margin 2.78 pesos per litre of diesel). Expansión, 9 December 2026; and Operan con pérdidas gasolineras que venden "
              "menos de 200,000 litros (average diesel margin 1.50 pesos per litre). Expansión, 23 June 2026.",
    "profeco": "Expansión. 2026. Cumplimiento del tope al precio de la gasolina regular y el diésel (Profeco examples, margin up to "
               "4.69 pesos per litre; diesel IEPS stimulus 100%). Expansión, 19 October 2026.",
    "bne23": "Secretaría de Energía. 2025. Balance Nacional de Energía 2023, Table 3.18: final energy consumption of transport by "
             "mode (rail, maritime, electric transport). SENER, Mexico City.",
    "bily": "Bily JK, Pahl C, Valdés Bacallao P. 2026. Renewable, fission and fusion pathways to transport without petroleum in Mexico, "
            "MX V1.3 model and manuscript. Unpublished.",
}


class Citer:
    def __init__(self): self.order = []

    def __call__(self, text):
        def rep(m):
            nums = []
            for k in m.group(1).split(";"):
                k = k.strip(); assert k in REF, k
                if k not in self.order: self.order.append(k)
                nums.append(self.order.index(k) + 1)
            return "{{" + ",".join(str(x) for x in sorted(set(nums))) + "}}"
        return re.sub(r"\[@([^\]]+)\]", rep, text)

    def references(self): return [REF[k] for k in self.order]


def strip(text): return re.sub(r"\[@[^\]]+\]", "", text)


