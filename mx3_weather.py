"""MX V2.3: hourly renewable output from 16 years of reanalysis weather (2010-2025).

Reads the ERA5 site files (Open-Meteo / Earthmover Icechunk extracts) from the weather_data archive and converts them, site by
site, into hourly capacity factors:
  * solar PV: single-axis north-south trackers with backtracking (pvlib solar position, Hay-Davies transposition, Faiman cell
    temperature), DC/AC 1.25, -0.35 %/C, 14 % system losses [A];
  * onshore wind: 120 m hub, shear from the 10 m and 100 m winds, a 280 W/m2 turbine (Cp 0.45, cut-in 3, cut-out 25 m/s)
    smoothed for a wind farm, air density from temperature and pressure, 15 % wake/availability/electrical losses [A];
  * offshore wind: 150 m hub, 330 W/m2 turbine, 12 % losses [A];
  * concentrated solar heat: direct normal irradiance (kWh/m2) as the resource for solar towers.
A wind-speed calibration factor (mx31_wind_calibration.json) is applied to the reanalysis wind, set in mx3_calibrate.py against the
reported output of Mexico's existing wind fleet and checked against NOAA station winds.

Writes mx31_site_cf.csv.gz (hourly CF per site and technology, UTC) and mx31_site_summary.csv.
Usage: python mx3_weather.py PATH/TO/weather_data
"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
import pvlib

HERE = Path(__file__).resolve().parent
YEARS = range(2010, 2026)

# Site roles [A]. Lat/lon are the reanalysis grid cells listed in era5_complete_index.csv.
PV_SITES = ["son_hermosillo", "son_penasco", "chh_chihuahua", "chh_juarez", "bcn_mexicali", "bcs_lapaz", "coa_torreon",
            "dur_durango", "slp_zac", "gua_salamanca", "sin_culiacan", "jal_elsalto", "yuc_coast", "tam_ne"]
WIND_SITES = ["oax_ventosa", "oax_salina", "tam_ne", "yuc_coast", "bcn_sanquintin", "chh_juarez", "son_penasco", "slp_zac",
              "cam_campeche", "roo_cancun", "coa_torreon"]   # Nuevo Leon and Puebla ridges are not resolved by 0.25 deg cells
OFF_SITES = {"off_tam": "fixed", "off_yuc": "fixed", "off_goc": "fixed", "off_bcp": "floating", "off_teh": "floating"}
CSP_SITES = ["son_hermosillo", "chh_chihuahua", "chh_juarez", "coa_torreon", "dur_durango", "bcn_mexicali"]

PV = dict(axis_tilt=0, axis_azimuth=180, max_angle=60, gcr=0.35, dc_ac=1.25, gamma=-0.0035, losses=0.14, albedo=0.25)
ONW = dict(hub=120.0, sp_w_m2=280.0, cp=0.45, cut_in=3.0, cut_out=25.0, losses=0.15, sigma=0.10)
OFW = dict(hub=150.0, sp_w_m2=330.0, cp=0.47, cut_in=3.0, cut_out=28.0, losses=0.12, sigma=0.08, alpha=0.11)


def load_site(W, site):
    d = pd.concat([pd.read_csv(W / f"ERA5/{site}/{y}.csv.gz") for y in YEARS], ignore_index=True)
    d["t"] = pd.to_datetime(d.timestamp_utc, utc=True)
    return d


def pv_cf(d, lat, lon):
    """Hour-ending means: solar geometry at the hour midpoint (t - 30 min)."""
    tm = pd.DatetimeIndex(d.t - pd.Timedelta(minutes=30))
    sp = pvlib.solarposition.get_solarposition(tm, lat, lon, method="nrel_numpy")
    zen, az = sp.apparent_zenith.values, sp.azimuth.values
    trk = pvlib.tracking.singleaxis(sp.apparent_zenith, sp.azimuth, axis_tilt=PV["axis_tilt"], axis_azimuth=PV["axis_azimuth"],
                                    max_angle=PV["max_angle"], backtrack=True, gcr=PV["gcr"])
    ghi = d.shortwave_radiation.values.astype(float); dhi = np.minimum(d.diffuse_radiation.values.astype(float), ghi)
    dni = d.direct_normal_irradiance.values.astype(float)
    dni = np.where(zen < 89.5, dni, 0.0)
    dni_extra = pvlib.irradiance.get_extra_radiation(tm).values
    poa = pvlib.irradiance.get_total_irradiance(trk.surface_tilt.fillna(0).values, trk.surface_azimuth.fillna(180).values, zen, az,
                                                dni, ghi, dhi, dni_extra=dni_extra, model="haydavies", albedo=PV["albedo"])
    g = np.nan_to_num(poa["poa_global"].values if hasattr(poa["poa_global"], "values") else poa["poa_global"], nan=0.0)
    g = np.clip(g, 0, 1400)
    tc = pvlib.temperature.faiman(g, d.temperature_2m.values, d.wind_speed_10m.values)
    pdc = g / 1000.0 * (1 + PV["gamma"] * (tc - 25.0)) * (1 - PV["losses"])     # per kW_dc
    pac = np.minimum(pdc, 1.0 / PV["dc_ac"]) * PV["dc_ac"]                       # per kW_ac, clipped at inverter
    return np.clip(pac, 0, 1)


def wind_cf(v_hub, rho, P):
    """P(v) = min(1, 0.5 rho Cp v^3 / specific power), cut-in/cut-out; farm smoothing by convolving with N(0, sigma*v)."""
    vg = np.linspace(0, 40, 801)
    base = np.clip(0.5 * 1.225 * P["cp"] * vg ** 3 / P["sp_w_m2"], 0, 1); base[(vg < P["cut_in"]) | (vg >= P["cut_out"])] = 0
    # farm curve: expectation over v' ~ N(v, (sigma v)^2)
    sm = np.empty_like(base)
    for i, v in enumerate(vg):
        s = max(P["sigma"] * v, 0.3); w = np.exp(-0.5 * ((vg - v) / s) ** 2); sm[i] = (w * base).sum() / w.sum()
    v_eq = v_hub * (rho / 1.225) ** (1 / 3)          # density-equivalent speed
    return np.interp(v_eq, vg, sm) * (1 - P["losses"])


def air_density(d):
    return d.surface_pressure.values * 100.0 / (287.05 * (d.temperature_2m.values + 273.15))


def onshore(d, cal=1.0):
    v10 = np.maximum(d.wind_speed_10m.values, 0.1); v100 = np.maximum(d.wind_speed_100m.values, 0.1)
    alpha = np.clip(np.log(v100 / v10) / np.log(10.0), 0.0, 0.45)
    v = v100 * (ONW["hub"] / 100.0) ** alpha * cal
    return wind_cf(v, air_density(d), ONW), v


def offshore(d, cal=1.0):
    v = np.maximum(d.wind_speed_100m.values, 0.1) * (OFW["hub"] / 100.0) ** OFW["alpha"] * cal
    return wind_cf(v, air_density(d), OFW), v


def main(W, cal_file=HERE / "mx31_wind_calibration.json"):
    W = Path(W); idx = pd.read_csv(W / "era5_complete_index.csv").drop_duplicates("site").set_index("site")
    cal = json.loads(Path(cal_file).read_text())["factor"] if Path(cal_file).exists() else {}
    cols = {}; summ = []
    sites = sorted(set(PV_SITES) | set(WIND_SITES) | set(OFF_SITES) | set(CSP_SITES))
    t = None
    for s in sites:
        d = load_site(W, s); lat, lon = idx.loc[s, "grid_lat"], idx.loc[s, "grid_lon"]
        if t is None: t = d.t
        assert (d.t.values == t.values).all(), s
        row = dict(site=s, lat=lat, lon=lon, hours=len(d), ws100=d.wind_speed_100m.mean(),
                   ghi_kwh_m2_yr=d.shortwave_radiation.mean() * 8.766, dni_kwh_m2_yr=d.direct_normal_irradiance.mean() * 8.766)
        if s in PV_SITES:
            cols[f"pv|{s}"] = pv_cf(d, lat, lon); row["cf_pv"] = cols[f"pv|{s}"].mean()
        if s in WIND_SITES:
            c = cal.get(s, cal.get("_onshore", 1.0)); cols[f"onw|{s}"], v = onshore(d, c)
            row.update(cf_onw=cols[f"onw|{s}"].mean(), v_hub=v.mean(), wind_cal=c, cf_onw_uncal=onshore(d, 1.0)[0].mean())
        if s in OFF_SITES:
            c = cal.get(s, cal.get("_offshore", 1.0)); cols[f"{OFF_SITES[s]}|{s}"], v = offshore(d, c)
            row.update(cf_off=cols[f"{OFF_SITES[s]}|{s}"].mean(), v_hub=v.mean(), wind_cal=c, off_type=OFF_SITES[s])
        if s in CSP_SITES:
            cols[f"dni|{s}"] = d.direct_normal_irradiance.values / 1000.0     # kW/m2
        summ.append(row)
    df = pd.DataFrame(cols); df.insert(0, "timestamp_utc", t.dt.strftime("%Y-%m-%dT%H:%MZ").values)
    df.round(4).to_csv(HERE / "mx31_site_cf.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    pd.DataFrame(summ).round(4).to_csv(HERE / "mx31_site_summary.csv", index=False)
    return df, pd.DataFrame(summ)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else HERE / "weather_data")
