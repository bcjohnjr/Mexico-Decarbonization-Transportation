@echo off
cd /d "%~dp0"
python mx1_model.py || exit /b 1
python mx1_analysis.py || exit /b 1
python mx2_figures.py || exit /b 1
python mx2_sweetspot.py || exit /b 1
python mx2_desert.py || exit /b 1
python mx2_fig_sweet.py || exit /b 1
python mx3_fig_weather.py || exit /b 1
python mx4_fig_cascade.py || exit /b 1
python mx1_maps.py || exit /b 1
python mx1_validate.py || exit /b 1
python MAKE_MANIFEST_MX24.py
