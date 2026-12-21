"""MX V2.4 response to the third (independent) referee report on MX V2.3, point by point. Numbers from n24.load().
Internal document: not part of the journal submission."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import lib13 as L, n24
N = n24.load(); OUTD = HERE / "out"


def main():
    d = L.base_doc(line_numbers=False)
    L.para(d, "Response to the independent referee report on MX V2.3 (MX V2.3 → MX V2.4)", bold=True, size=13, align="left")
    L.para(d, "Internal document for the authors; it is not part of the journal submission. We thank the referee for an "
              "independent reproduction of the repository and for a precise diagnosis of the hydrogen gap. Each point is answered "
              "below with the change made. Version 2.4 also adds the authors' own extension: a cascade of the plants' waste heat to "
              "dryers, shrimp and fish tanks and Asparagopsis tanks, with the seaweed fed to cattle.", align="left")
    items = [
        ("1. Costs and emissions not reconciled",
         f"Reconciled. Costs and emissions in the abstract, text and Table 1 now come from the same closed solution: the annual "
         f"model is re-solved with the turbines' hydrogen added to its demand and iterated with the 16-year dispatch until it "
         f"converges. Closed costs are US${N['ccost_min']}-{N['ccost_max']} billion yr-1 and emissions {N['cpres_min']}-"
         f"{N['cpres_max']} Mt (present) and {N['cdeep_min']}-{N['cdeep_max']} Mt (deep). The SDG and HTG emissions in Table 1 are "
         f"those with stored carbon; the end-of-life and all-oxidized rows, and the cost with permanent storage, are kept beside "
         f"them so the two assumptions are not mixed."),
        ("2. Weather data",
         "ERA5 is now described as reanalysis throughout (text, Fig. 2, Methods, letters); 'measured' is used only for station and "
         "fleet data. The Methods distinguish the 32 cells downloaded from the 24 used in the national profiles (14 solar, 10 onshore "
         "wind, 5 offshore, 6 solar-heat), state that the wind correction was fitted to 2023-24 and checked only for 2018-19 and "
         "2021-22, and that the NASA POWER check covers global horizontal irradiance, not the direct normal irradiance used for "
         "solar heat. The Methods name both ERA5 distributions (Open-Meteo and the Earthmover Icechunk archive); the repository "
         "ships the per-site, per-year acquisition manifest. As advised, no further weather was downloaded."),
        ("3. Hydrogen storage and electricity dispatch",
         f"Done. Hour by hour over 2010-2025 the turbines draw hydrogen from salt caverns; the store is refilled either by the main "
         f"hydrogen plants at the past 12 months' average draw (which the annual model then builds, powers, waters and counts in "
         f"its emissions) or by dedicated electrolysers on curtailed power, whichever is cheaper. In every model the main plants "
         f"are cheaper: dedicated electrolysers would run too few hours. The turbines burn {N['ch2_min']}-{N['ch2_max']} Mt a year "
         f"(close to the referee's 0.17-0.34 Mt) and need {N['store_kt_min']}-{N['store_kt_max']} kt of working gas, "
         f"{N['store_d_min']}-{N['store_d_max']} days of average draw, because bad wind years cluster (Supplementary Fig. 20). The "
         f"firming adder rises to US${N['cadd_min']}-{N['cadd_max']} billion yr-1 without fusion (V2.3 method "
         f"{N['hadd23_min']}-{N['hadd23_max']}); HTG ({N['HTG_ccost']}) and SDG ({N['SDG_ccost']}) now differ by "
         f"{N['SDG_HTG_gap_pct']}%. Electrolyser and compression water and emissions are included. Solar process heat is still "
         f"treated annually, with storage costed per MWh; an hourly solar-heat model is listed as a limitation."),
        ("4. Prospective emissions",
         "Agreed that the deep-case reductions are assumptions rather than results of an industrial supply-chain model; the Methods "
         "and limitations say so. Technology-specific manufacturing inventories are left for future work."),
        ("5. Diesel", "Retained as the referee recommends: parity at the pump, not a discount."),
        ("6. HTGR", f"Kept. With hydrogen closed, the two heat sources differ by {N['SDG_HTG_gap_pct']}%; neither is declared superior."),
        ("7. Electric-highway maps",
         "Not changed in this version: rebuilding the corridors on the Red Nacional de Caminos or OpenStreetMap needs data the "
         "working environment could not download. The map is labelled schematic and installation lengths are not used for costs."),
        ("8. Reproducibility",
         f"{N['n_checks']} checks now pass, including new heat-cascade, hydrogen-inventory and cattle checks. The local run.log is "
         f"no longer listed in the checksum manifest. The raw weather archive is not redistributed; the derived profiles and the "
         f"tank-heat table are."),
        ("9. Submission requirements",
         "Figures are renumbered in order of citation (weather Fig. 2, electricity and heat Fig. 3, uncertainty Fig. 4, waste heat "
         "Fig. 6; sweet spots moved to Supplementary Fig. 19, keeping eight display items). Table 1 repeats its header row on every "
         "page. This response is kept out of the journal folder. Affiliations, contributions and e-mails of C. Pahl and P. Valdés "
         "Bacallao, and reviewer e-mails, still need each person's confirmation. A sensitivity on the 2024 national energy balance "
         "is not yet run."),
        ("10. Invitation to President Sheinbaum",
         "Updated with the V2.4 results and the waste-heat cascade. The number of manuscripts under review remains in brackets until "
         "the corresponding author confirms it; the two paragraphs on Artificial Inventor/Synthetic Scientist V63 are kept as "
         "written, for the corresponding author to consolidate."),
    ]
    for h, t in items:
        L.heading(d, h, 2); L.para(d, t, align="left")
    name = "MX24_Response_to_Referee_EN.docx"; d.save(OUTD / name); return name


if __name__ == "__main__":
    print(main())
