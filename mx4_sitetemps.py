"""MX V2.4: heat that covered aquaculture and Asparagopsis tanks need at the eight cascade sites, from 2010-2025 ERA5 weather.

Reads the user's weather archive (not redistributed) and writes mx31_site_heating.csv, which ships with the repository.
Daily energy balance of a greenhouse-covered tank, per m2 of water surface:
    heat need = max(0, U * (T_set - T_air,day) - tau_alpha * GHI_day)
U lumps convection, radiation and evaporation under a cover; tau_alpha is the share of sunlight the water keeps.
Thermal mass carries heat within a day, so a daily balance is used (an hourly one would overstate night peaks).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SITES = {   # cascade site -> ERA5 site in the archive
    "El Salto (Jalisco)": "jal_elsalto", "Salamanca": "gua_salamanca", "Tula": "hid_tula", "Cadereyta": "nle_cadereyta",
    "Tuxpan": "ver_tuxpan", "Dos Bocas": "tab_dosbocas", "Salina Cruz": "oax_salina", "Laguna Verde": "ver_laguna"}
COASTAL = {"Tuxpan", "Dos Bocas", "Salina Cruz", "Laguna Verde"}
TANK = dict(U_w_m2k=10.0, tau_alpha=0.45)   # [A] covered raceway; cover transmittance 0.75 x water absorptance 0.8 x shading 0.75
USES = dict(shrimp=29.0, fish=24.0, asparagopsis=24.0)   # set points, deg C: L. vannamei grow-out; totoaba/yellowtail; A. taxiformis
ASP_MAX = 26.0   # [S91] above 26 C Asparagopsis taxiformis is stressed


def load(W, site):
    fs = sorted((W / "ERA5" / site).glob("20*.csv.gz"))
    d = pd.concat([pd.read_csv(f, usecols=["timestamp_utc", "temperature_2m", "shortwave_radiation"]) for f in fs])
    d["t"] = pd.to_datetime(d["timestamp_utc"], utc=True).dt.tz_convert(None) - pd.Timedelta(hours=6)   # local standard time
    return d.drop(columns="timestamp_utc").drop_duplicates("t").set_index("t").sort_index()


def main(W):
    W = Path(W); rows = []
    for name, site in SITES.items():
        d = load(W, site); day = d.resample("D").mean().dropna()
        day = day[(day.index.year >= 2010) & (day.index.year <= 2025)]
        row = dict(site=name, era5_site=site, coastal=name in COASTAL, days=len(day), t_mean=day["temperature_2m"].mean(),
                   t_coldest_month=day["temperature_2m"].groupby(day.index.month).mean().min(),
                   ghi_w_m2=day["shortwave_radiation"].mean())
        for use, ts in USES.items():
            loss = TANK["U_w_m2k"] * (ts - day["temperature_2m"])
            q = np.maximum(0.0, loss - TANK["tau_alpha"] * day["shortwave_radiation"])
            row[f"{use}_kwh_m2_yr"] = q.mean() * 8.766                       # W/m2 mean -> kWh/m2/yr
            row[f"{use}_kwh_m2_yr_no_sun"] = np.maximum(0.0, loss).mean() * 8.766
        row["asp_hot_days_share"] = float((day["temperature_2m"] > ASP_MAX).mean())
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(HERE / "mx31_site_heating.csv", index=False, float_format="%.4f")
    print(out.to_string())
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "weather_data")
