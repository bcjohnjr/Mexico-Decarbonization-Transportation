#!/bin/sh
set -eu
cd "$(dirname "$0")"
# weather pre-processing (needs weather_data/ from weather_data.zip and pvlib); its outputs are shipped:
# python mx3_calibrate.py weather_data && python mx3_weather.py weather_data && python mx3_profiles.py
# python mx4_sitetemps.py weather_data   (MX V2.4: tank heat at the cascade sites -> mx24_site_heating.csv)
python3 mx1_model.py
python3 mx1_analysis.py
python3 mx2_figures.py
python3 mx2_sweetspot.py
python3 mx2_desert.py
python3 mx2_fig_sweet.py
python3 mx3_fig_weather.py
python3 mx4_fig_cascade.py
python3 mx1_maps.py
python3 mx1_validate.py
python3 MAKE_MANIFEST_MX24.py
