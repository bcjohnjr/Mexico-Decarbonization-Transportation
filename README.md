# Renewable, fission and fusion pathways for petroleum-free transport in Mexico — MX V2.4

Flat-directory screening model of Mexico's 2050 transport energy system comparing five technology families on equal terms:

- **REN — renewable only** (new in V2.2): solar heat, electrolysis, no fission (Laguna Verde excluded), no fossil gas,
  electric pipeline compressors.
- **CP — current policy**: renewables, existing hydro, geothermal and Laguna Verde, electrolysis hydrogen; no new fission.
- **SDG — solar + domestic gas**: concentrated solar heat (>800 °C towers for methane pyrolysis, ~400 °C for HTL) with pyrolysis of
  Mexican shale gas from Burgos and Sabinas-Burro-Picachos (Tampico-Misantla excluded), 2.3% leakage (1-4% in draws).
- **HTG — HTGR + domestic gas**: the same gas and pyrolysis, with heat from high-temperature gas-cooled reactor hubs (no new LWR/SMR);
  unavailable in Mexico before 2035. References: HTGE (HTGR + electrolysis) and LC (HTGR + imported gas).
- **FUS-E / FUS-M — fusion**: 10% of generation at US$100-145/MWh or 30% at US$45-80/MWh, with blanket heat; not before 2040.

Emissions are reported for present, partly and deeply decarbonized supply chains (life-cycle factors applied to every technology,
including solar-heat and HTGR-heat plants, allocated by thermal output), and pyrolysis carbon is reported as stored, end-of-life
oxidized or all oxidized. Unit fuel costs (LP shadow prices) are compared with 2026 prices, including a dedicated diesel comparison
(retail, pre-tax, substitute marginal cost, and delivered with logistics and station margins). A desert-reclamation screen compares reverse osmosis with
multi-effect distillation driven by solar or HTGR heat for Baja California and Sonora. Beach-cast Sargassum uses 2026 SEMA data; its result is the gate fee at which a processor takes it.

V2.4 (waste-heat cascade and hydrogen closure): the hydrogen the backup turbines burn is added to the annual LP and iterated
with the 16-year dispatch, and salt caverns are sized from the hourly inventory (mx4_h2close.py). Low-temperature waste heat from
electrolysers, pyrolysis and HTL plants, HTGR hubs and condensers is cascaded to crop and Asparagopsis dryers, covered shrimp and
fish tanks and Asparagopsis tanks (mx4_cascade.py); tank heat comes from a daily energy balance on ERA5 temperature and
irradiance at eight sites (mx4_sitetemps.py -> mx24_site_heating.csv). Cattle methane avoided by Asparagopsis is a co-benefit,
not part of transport emissions. Figures: mx4_fig_cascade.py. The ERA5 acquisition index and download manifest (with
checksums and URLs) are shipped as mx24_weather_era5_index.csv and mx24_weather_manifest.csv.

V2.3 (2010-2025 weather): solar and wind output from 16 years of hourly ERA5 reanalysis, 32 cells downloaded and 24 used in the national profiles (mx3_weather.py, pvlib),
onshore wind calibrated to the reported output of Mexico's wind fleet and checked against NOAA stations and NASA POWER
(mx3_calibrate.py), national profiles (mx3_profiles.py), and a 16-year hourly dispatch of every model with flexible
electrolysers, hydro, batteries and hydrogen turbines (mx3_dispatch.py, called by mx1_analysis.py; figures by
mx3_fig_weather.py). The weather archive (weather_data.zip) is not redistributed; the derived hourly profiles are included, so
RUN_MX24.sh reproduces every result without it. To rebuild the profiles: unzip the archive here and run
`python mx3_calibrate.py weather_data && python mx3_weather.py weather_data && python mx3_profiles.py && python mx4_sitetemps.py weather_data` (needs pvlib).

V2.2 (second referee report): rail and maritime from BNE 2023 Table 3.18; liquid-fuel life-cycle emissions split into
components; storage-adjusted costs; carbon-permanence cost pairs; beach Sargassum excluded from all jet rows.
Byte-for-byte reproduction holds with Python 3.13.18, NumPy 2.5.3, SciPy 1.18.1, pandas 3.0.5 and Matplotlib 3.11.2; other versions agree
to solver tolerance.

```
python -m pip install -r requirements-mx24.txt
sh RUN_MX24.sh          # Windows: RUN_MX24.bat
```

| Script | Output |
|---|---|
| `mx1_inputs.py` | All inputs, tagged [S] sourced (see `SOURCES`), [D] derived, [A] assumption, [C] carried from the U.S. model |
| `mx1_model.py` | `MX24_Scenarios.json`, `mx24_scenarios.csv` (annual LP, HiGHS via SciPy) |
| `mx1_analysis.py` | `MX24_Analysis.json`: fusion sweep, 512 joint draws (seed 1010), sensitivities, transition, NDC 3.0 2035 and hourly screens; 16-year dispatch |
| `mx2_figures.py` | `MX24_Figure_1.tif`, `MX24_Figure_3.tif`, `MX24_Figure_4.tif` (main), `MX24_Figure_S16.tif` (2035 and transition), `MX24_Figure_S10-S13.tif` (S12 sensitivity, S13 fusion sweep) |
| `mx2_sweetspot.py` | `MX24_SweetSpot.json`, `mx24_fuel_costs.csv`, `mx24_sweet_*.csv`: unit fuel costs (LP shadow prices) against 2026 prices; sweet spots for shale gas use, gas price, leakage, fusion share and the clean-up value of beach-cast Sargassum |
| `mx2_desert.py` | `MX24_Desert.json`, `mx24_desert_water.csv`, `mx24_desert_crops.csv`: desert reclamation screen |
| `mx2_fig_sweet.py` | `MX24_Figure_5.tif`, `MX24_Figure_7.tif` (diesel and jet; prospective emissions), `MX24_Figure_S19.tif` (sweet spots), `MX24_Figure_S15.tif` |
| `mx1_figures.py` | plotting helpers imported by `mx2_figures.py` |
| `mx1_maps.py` | `MX24_Figure_S14.tif` (national map), `MX24_Figure_S6-S8.tif`, `MX24_Graphical_Abstract.tif` |
| `mx3_calibrate.py` | `mx24_wind_calibration.json`, `mx24_wind_station_check.csv`, `mx24_solar_check.csv` (needs the weather archive) |
| `mx3_weather.py` | `mx24_site_cf.csv.gz`, `mx24_site_summary.csv`: hourly capacity factors per site (needs the archive and pvlib) |
| `mx3_profiles.py` | `mx24_national_profiles.csv.gz`, `mx24_renewables.json`: national hourly profiles and capacity factors |
| `mx3_dispatch.py` | 16-year hourly dispatch, called by `mx1_analysis.py`: `mx24_dispatch16.csv`, `mx24_dispatch_grid.csv`, `mx24_dispatch_sensitivity.csv` |
| `mx3_fig_weather.py` | `MX24_Figure_2.tif` (weather and dispatch), `MX24_Figure_S17.tif`, `MX24_Figure_S18.tif` |
| `mx4_sitetemps.py` | `mx24_site_heating.csv`: covered-tank heat at eight cascade sites from ERA5 (needs the archive) |
| `mx4_h2close.py` | hydrogen closure, called by `mx1_analysis.py`: `mx24_h2_closure.csv`, `mx24_h2_storage_options.csv`, `mx24_h2_inventory_daily.csv` |
| `mx4_cascade.py` | waste-heat cascade and cattle methane, called by `mx1_analysis.py`: `mx24_cascade.csv`, `mx24_cascade_uses.csv`, `mx24_dryers_vs_gas.csv`, `mx24_cattle.csv` |
| `mx4_fig_cascade.py` | `MX24_Figure_6.tif` (waste heat and cattle), `MX24_Figure_S20.tif` (hydrogen caverns), `MX24_Figure_S21.tif` (tank heat) |
| `mx1_validate.py` | `MX24_VALIDATION.txt` |
| `MAKE_MANIFEST_MX24.py` | `MX24_SHA256.csv` |

Boundaries, coastline and highways: Natural Earth 10m (1:10,000,000, public domain); maps are schematic. Shale-basin outlines are
schematic. Results are conditional screens, not forecasts.
