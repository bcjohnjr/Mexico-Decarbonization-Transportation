"""MX V2.3: national hourly renewable profiles (2010-2025) from the site capacity factors of mx3_weather.py.

National portfolios are fixed capacity weights over the reanalysis sites [A], favouring the best resource zones that a planner
would develop first (Tehuantepec, Tamaulipas, Sonora, Baja California for wind; Sonora, Chihuahua, Baja California, the
Comarca Lagunera, Durango and the Bajio for solar). Writes mx31_national_profiles.csv.gz (hourly capacity factors, UTC) and
mx31_renewables.json (annual means by weather year, 16-year means, worst and best years, monthly means, solar-heat DNI).
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
W_PV = {"son_hermosillo": 0.12, "son_penasco": 0.10, "chh_chihuahua": 0.10, "chh_juarez": 0.08, "bcn_mexicali": 0.08,
        "bcs_lapaz": 0.06, "coa_torreon": 0.10, "dur_durango": 0.08, "slp_zac": 0.08, "gua_salamanca": 0.06,
        "sin_culiacan": 0.04, "jal_elsalto": 0.04, "yuc_coast": 0.04, "tam_ne": 0.02}
W_ONW = {"oax_ventosa": 0.20, "tam_ne": 0.20, "oax_salina": 0.10, "son_penasco": 0.10, "bcn_sanquintin": 0.08,
         "slp_zac": 0.08, "roo_cancun": 0.06, "cam_campeche": 0.06, "chh_juarez": 0.06, "yuc_coast": 0.06}
W_FIX = {"off_tam": 0.4, "off_yuc": 0.4, "off_goc": 0.2}
W_FLT = {"off_teh": 0.6, "off_bcp": 0.4}
CSP = ["son_hermosillo", "chh_chihuahua", "chh_juarez", "coa_torreon", "dur_durango", "bcn_mexicali"]


def main():
    s = pd.read_csv(HERE / "mx31_site_cf.csv.gz"); t = pd.to_datetime(s.timestamp_utc, utc=True)
    for w in (W_PV, W_ONW, W_FIX, W_FLT): assert abs(sum(w.values()) - 1) < 1e-9
    nat = pd.DataFrame({"timestamp_utc": s.timestamp_utc,
                        "pv": sum(w * s[f"pv|{k}"] for k, w in W_PV.items()),
                        "onw": sum(w * s[f"onw|{k}"] for k, w in W_ONW.items()),
                        "osw_fixed": sum(w * s[f"fixed|{k}"] for k, w in W_FIX.items()),
                        "osw_float": sum(w * s[f"floating|{k}"] for k, w in W_FLT.items()),
                        "dni_kw_m2": sum(s[f"dni|{k}"] for k in CSP) / len(CSP)})
    nat.round(5).to_csv(HERE / "mx31_national_profiles.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    yr = nat.drop(columns="timestamp_utc").groupby(t.dt.year).mean()
    mo = nat.drop(columns="timestamp_utc").groupby(t.dt.month).mean()
    sm = pd.read_csv(HERE / "mx31_site_summary.csv").set_index("site")
    out = dict(years=[int(y) for y in yr.index], hours=len(nat),
               cf_mean={c: float(nat[c].mean()) for c in ("pv", "onw", "osw_fixed", "osw_float")},
               cf_by_year={c: {int(y): float(v) for y, v in yr[c].items()} for c in ("pv", "onw", "osw_fixed", "osw_float")},
               cf_min_year={c: float(yr[c].min()) for c in ("pv", "onw", "osw_fixed", "osw_float")},
               cf_max_year={c: float(yr[c].max()) for c in ("pv", "onw", "osw_fixed", "osw_float")},
               cf_month={c: [float(v) for v in mo[c]] for c in ("pv", "onw", "osw_fixed", "osw_float")},
               onw_uncalibrated=float(sum(w * sm.loc[k, "cf_onw_uncal"] for k, w in W_ONW.items())),
               csp_dni_kwh_m2_yr=float(nat.dni_kw_m2.mean() * 8766), wind_solar_hourly_corr=float(nat.pv.corr(nat.onw)),
               weights=dict(pv=W_PV, onw=W_ONW, osw_fixed=W_FIX, osw_float=W_FLT, csp=CSP))
    (HERE / "mx31_renewables.json").write_text(json.dumps(out, indent=1))
    return nat, out


if __name__ == "__main__":
    print(json.dumps(main()[1]["cf_mean"]))
