"""MX V2.3: calibrates reanalysis wind speed against the reported output of Mexico's wind fleet, and checks it against
NOAA ISD/GHCNh station winds. Writes mx31_wind_calibration.json and mx31_wind_station_check.csv.

Target: 19.9 TWh of wind generation in 2024 [S81] from about 7.5 GW [S82] -> fleet capacity factor 0.303 (net of curtailment).
The fleet is modelled with 2010s-vintage turbines (80 m hub, 340 W/m2) [A] at reanalysis cells weighted by installed capacity:
Oaxaca 2,758 MW and Tamaulipas 1,715 MW [S82]; the rest split among Yucatan, Baja California, San Luis Potosi-Zacatecas and
Chihuahua [A]. Nuevo Leon and Puebla farms sit on ridges that a 0.25 degree cell cannot resolve (cell means < 3 m/s), so they are
left out and the resolved cells are calibrated to the fleet average. A single speed factor applies to all onshore cells.
Usage: python mx3_calibrate.py PATH/TO/weather_data
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import brentq
import mx3_weather as WX

HERE = Path(__file__).resolve().parent
OBS_TWH, FLEET_GW = 19.9, 7.5
FLEET = {"oax_ventosa": 0.185, "oax_salina": 0.185, "tam_ne": 0.23, "yuc_coast": 0.08, "bcn_sanquintin": 0.04,
         "slp_zac": 0.06, "chh_juarez": 0.03}
LEG = dict(hub=80.0, sp_w_m2=340.0, cp=0.45, cut_in=3.5, cut_out=25.0, losses=0.15, sigma=0.10)


def fleet_cf(D, cal, years):
    tot = sum(FLEET.values()); out = 0.0
    for s, w in FLEET.items():
        d = D[s]; m = d.t.dt.year.isin(years).values
        v10 = np.maximum(d.wind_speed_10m.values[m], .1); v100 = np.maximum(d.wind_speed_100m.values[m], .1)
        a = np.clip(np.log(v100 / v10) / np.log(10), 0, .45); v = v100 * (LEG["hub"] / 100) ** a * cal
        out += w / tot * WX.wind_cf(v, WX.air_density(d)[m], LEG).mean()
    return out


def station_check(W):
    st = pd.read_csv(W / "NOAA/site_station_assignments.csv"); rows = []
    for _, r in st[st.distance_km < 10].iterrows():
        fs = sorted((W / f"NOAA/stations/{r.station_id}").glob("*.psv.gz"))
        if not fs: continue
        n = pd.concat([pd.read_csv(f, sep="|", usecols=["DATE", "wind_speed"], low_memory=False) for f in fs])
        n = n[n.wind_speed.notna()]
        n["t"] = pd.to_datetime(n.DATE, utc=True, errors="coerce").dt.floor("h")
        n = n.dropna(subset=["t"]).groupby("t").wind_speed.mean()
        e = WX.load_site(W, r.site).set_index("t").wind_speed_10m
        j = pd.concat([n.rename("obs"), e.rename("era5")], axis=1, join="inner").dropna(); j = j[j.obs < 40]
        rows.append(dict(site=r.site, station=str(r["name"]).strip(), km=r.distance_km, hours=len(j), obs_mean=j.obs.mean(),
                         era5_mean=j.era5.mean(), ratio=j.obs.mean() / j.era5.mean(), corr=j.corr().iloc[0, 1]))
    return pd.DataFrame(rows)


def solar_check(W):
    """ERA5 global horizontal irradiance against NASA POWER (satellite-based) at the nine northern sites, 2010-2025."""
    rows = []
    for d in sorted((W / "NASA_POWER").iterdir()):
        n = pd.concat([pd.read_csv(f) for f in sorted(d.glob("*.csv.gz"))])
        n["t"] = pd.to_datetime(n.timestamp_utc, utc=True); n = n.set_index("t").ALLSKY_SFC_SW_DWN.clip(lower=0)
        e = WX.load_site(W, d.name).set_index("t").shortwave_radiation
        j = pd.concat([n.rename("nasa"), e.rename("era5")], axis=1, join="inner").dropna()
        rows.append(dict(site=d.name, hours=len(j), nasa_kwh_m2_yr=j.nasa.mean() * 8.766, era5_kwh_m2_yr=j.era5.mean() * 8.766,
                         ratio_era5_to_nasa=j.era5.mean() / j.nasa.mean(), hourly_corr=j.corr().iloc[0, 1]))
    return pd.DataFrame(rows)


def main(W):
    W = Path(W); D = {s: WX.load_site(W, s) for s in FLEET}
    obs = OBS_TWH * 1e6 / (FLEET_GW * 1e3 * 8760)
    cal = brentq(lambda c: fleet_cf(D, c, (2023, 2024)) - obs, 0.8, 1.6)
    chk = {f"{a}-{b}": fleet_cf(D, cal, (a, b)) for a, b in ((2018, 2019), (2021, 2022), (2023, 2024))}
    sc = station_check(W); sc.round(3).to_csv(HERE / "mx31_wind_station_check.csv", index=False)
    so = solar_check(W); so.round(4).to_csv(HERE / "mx31_solar_check.csv", index=False)
    out = dict(factor={"_onshore": round(cal, 4), "_offshore": 1.0}, observed_fleet_cf=obs, fleet_cf_by_period=chk,
               solar_era5_to_nasa_median=float(so.ratio_era5_to_nasa.median()), solar_hourly_corr_median=float(so.hourly_corr.median()),
               station_median_ratio=float(sc.ratio.median()), isthmus_station_ratio=float(sc.loc[sc.site == "oax_salina", "ratio"].iloc[0]),
               note="onshore reanalysis wind x factor; offshore uncorrected")
    (HERE / "mx31_wind_calibration.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "weather_data"))
