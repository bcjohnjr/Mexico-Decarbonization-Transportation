"""MX V2.2 maps (schematic) drawn from Natural Earth 10m (1:10,000,000) boundaries, coastline and roads (public domain) and model outputs.

    python mx1_maps.py   -> MX31_Figure_7.tif (national system), MX31_Figure_S6.tif (electric highways),
                            MX31_Figure_S7.tif (seaweed and Sargassum), MX31_Figure_S8.tif (bamboo, hemp, residues)

Locations of hubs, farms and corridors are schematic candidates, not siting decisions. No labels are drawn on top of
mapped elements: names and totals sit in legends and side panels.
"""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Patch
from matplotlib.lines import Line2D
import heapq
import mx1_inputs as I

OUT = Path(__file__).resolve().parent
LAND, SEA, EDGE = "#F2EFE9", "#E3EEF6", "#9A9A9A"
SOLAR = ["MX-SON", "MX-CHH", "MX-BCS", "MX-COA", "MX-DUR", "MX-BCN"]
WIND_SITES = [(-94.9, 16.5, "Isthmus of Tehuantepec"), (-98.0, 25.6, "Tamaulipas / Nuevo Leon"), (-89.3, 21.1, "Yucatan coast"),
              (-97.6, 19.5, "Puebla / Veracruz highlands"), (-101.6, 22.6, "San Luis Potosi / Zacatecas")]
GEO_SITES = [(-115.25, 32.4), (-100.67, 19.78), (-97.45, 19.68), (-104.6, 21.0)]
LV = (-96.41, 19.72)
HUB_SITES = [(-99.34, 20.05, "Tula"), (-101.19, 20.57, "Salamanca"), (-99.98, 25.59, "Cadereyta"), (-95.2, 16.17, "Salina Cruz"),
             (-93.2, 18.42, "Dos Bocas"), (-97.4, 20.95, "Tuxpan"), (-103.27, 20.52, "El Salto (Jalisco)")]
BAMBOO = {"MX-VER": 0, "MX-PUE": 0, "MX-OAX": 1, "MX-CHP": 1, "MX-TAB": 2, "MX-CAM": 2, "MX-JAL": 3, "MX-COL": 3, "MX-MIC": 3}
HEMP = {"MX-GUA": 0, "MX-JAL": 0, "MX-MIC": 0, "MX-TAM": 1, "MX-NLE": 1}   # MX V1.1: no hemp on arid northern land
AGRO = ["MX-JAL", "MX-VER", "MX-TAB", "MX-MIC", "MX-YUC", "MX-COL", "MX-SLP", "MX-CHP"]   # agave, cane, coffee, cacao, avocado, henequen, coconut
RESIDUE = ["MX-SIN", "MX-JAL", "MX-TAM", "MX-GUA", "MX-MIC", "MX-MEX", "MX-CHH", "MX-VER", "MX-SLP"]
SARG_BOX = (-87.2, 18.2, 0.6, 3.4)
# Coastal ports pinned by the author (Mexican sites only), WGS84 city coordinates
PORTS = [(-116.62, 31.85, "Ensenada"), (-111.04, 27.96, "San Carlos"), (-111.34, 26.01, "Loreto"), (-110.31, 24.17, "La Paz"),
         (-109.90, 22.88, "Cabo San Lucas"), (-106.39, 23.19, "Mazatlan"), (-105.24, 20.66, "Puerto Vallarta"),
         (-104.30, 19.07, "Manzanillo"), (-101.55, 17.64, "Zihuatanejo"), (-99.90, 16.84, "Acapulco"),
         (-96.13, 15.77, "Huatulco"), (-86.85, 21.16, "Cancun")]
SPECIES = {"bcp": "native giant kelp + Eisenia", "goc": "native Gracilariopsis", "teh": "native species to confirm",
           "tam": "native species to confirm", "yuc": "native Gracilaria cornea + Eucheumatopsis"}
SHORT = {"bcp": "Baja California Pacific", "goc": "Upper Gulf of California", "teh": "Gulf of Tehuantepec", "tam": "Tamaulipas shelf", "yuc": "Campeche Bank"}


def style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "legend.fontsize": 7, "axes.titlesize": 9,
                         "axes.titlelocation": "left", "legend.frameon": False})


def geoms(path):
    d = json.loads((OUT / path).read_text()); out = []
    for f in d["features"]:
        g = f["geometry"]; props = f["properties"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out.append((props, [np.array(p[0]) for p in polys]))
    return out


def lines(path):
    d = json.loads((OUT / path).read_text()); out = []
    for f in d["features"]:
        g = f["geometry"]; parts = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
        out += [(f["properties"], np.array(p)) for p in parts if len(p) > 1]
    return out


def hav(a, b):
    la1, la2 = np.radians(a[1]), np.radians(b[1]); dl = np.radians(b[0] - a[0])
    h = np.sin((la2 - la1) / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin(dl / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(h))


_GRAPH = None
def road_graph():
    """Natural Earth 10 m Mexican highways as a graph; vertices merged at ~1 km, dangling ends joined within 8 km."""
    global _GRAPH
    if _GRAPH is not None: return _GRAPH
    key = lambda p: (round(p[0] / 0.01) * 0.01, round(p[1] / 0.01) * 0.01)
    adj = {}
    def add(a, b):
        d = float(hav(a, b))
        if a == b: return
        adj.setdefault(a, {}); adj.setdefault(b, {})
        if d < adj[a].get(b, 1e9): adj[a][b] = d; adj[b][a] = d
    ends = []
    for props, xy in lines("mx_roads_ne10m.geojson"):
        if props.get("type") == "Ferry Route": continue
        ks = [key(p) for p in xy]
        for a, b in zip(ks[:-1], ks[1:]): add(a, b)
        ends += [ks[0], ks[-1]]
    E = np.array(ends)
    for i, e in enumerate(ends):
        d = np.hypot(E[:, 0] - e[0], E[:, 1] - e[1]) * 111.0
        for j in np.where((d > 0) & (d < 8.0))[0]: add(e, ends[j])
    nodes = list(adj); _GRAPH = (adj, nodes, np.array(nodes)); return _GRAPH


def route(pts):
    """Shortest highway path through the corridor waypoints; returns (polyline, km)."""
    adj, nodes, N = road_graph(); path = []; km = 0.0
    snap = lambda p: nodes[int(np.argmin(np.hypot(N[:, 0] - p[0], N[:, 1] - p[1])))]
    for a, b in zip(pts[:-1], pts[1:]):
        s, t = snap(a), snap(b); dist = {s: 0.0}; prev = {}; q = [(0.0, s)]
        while q:
            d, u = heapq.heappop(q)
            if u == t: break
            if d > dist[u]: continue
            for v, w in adj[u].items():
                if d + w < dist.get(v, 1e18): dist[v] = d + w; prev[v] = u; heapq.heappush(q, (d + w, v))
        if t not in dist: raise RuntimeError(f"no highway path {a} -> {b}")
        seg = [t]
        while seg[-1] != s: seg.append(prev[seg[-1]])
        seg.reverse(); km += dist[t]; path += seg if not path else seg[1:]
    return np.array(path), km


def corridors():
    return [(name, km, *route(pts)) for name, km, pts in I.ERS_CORRIDORS]


def draw_roads(ax, lw=1.0):
    for props, xy in lines("mx_roads_ne10m.geojson"):
        t = props.get("type")
        if t == "Ferry Route": continue
        major = t in ("Major Highway", "Beltway")
        ax.plot(xy[:, 0], xy[:, 1], color="#8A8A8A" if major else "#B5B5B5", lw=(0.45 if major else 0.25) * lw, zorder=1.5)


def basemap(ax, roads=False):
    ax.set_facecolor(SEA)
    for props, polys in geoms("neighbours_ne50m.geojson"):
        for ring in polys: ax.add_patch(Polygon(ring, closed=True, fc="#E6E6E6", ec="#BDBDBD", lw=0.3))
    states = geoms("mx_states_ne10m.geojson")
    for props, polys in states:
        for ring in polys: ax.add_patch(Polygon(ring, closed=True, fc=LAND, ec=EDGE, lw=0.35))
    for _, xy in lines("mx_coastline_ne10m.geojson"):
        ax.plot(xy[:, 0], xy[:, 1], color="#4F6D7A", lw=0.45, zorder=1.6)
    if roads: draw_roads(ax)
    ax.set_xlim(-118.6, -86.2); ax.set_ylim(14.2, 33.0); ax.set_aspect(1 / math.cos(math.radians(23.5)))
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_visible(True); s.set_color("#BDBDBD"); s.set_linewidth(0.5)
    return states


def fill_states(ax, states, codes, **kw):
    for props, polys in states:
        if props["iso"] in codes:
            for ring in polys: ax.add_patch(Polygon(ring, closed=True, **kw))


def load():
    S = json.loads((OUT / "MX31_Scenarios.json").read_text()); return S


def side_text(fig, x, y, lines, size=7.5):
    fig.text(x, y, "\n".join(lines), fontsize=size, va="top", ha="left", linespacing=1.45)


# ------------------------------------------------------------------------------------------------ Figure 7 (MX V2.2)
CSP_STATES = ["MX-SON", "MX-CHH", "MX-COA", "MX-DUR", "MX-BCS"]   # direct normal irradiance >~6.5 kWh/m2/day [A]
SHALE_BOXES = [((-102.6, 26.2, 2.6, 3.2), "Sabinas-Burro-\nPicachos", True), ((-100.3, 24.6, 2.6, 3.2), "Burgos", True),
               ((-98.9, 19.6, 2.3, 2.9), "Tampico-Misantla\n(excluded)", False)]   # schematic outlines [S58]
BEACH_SARG_LINE = [(-86.75, 21.45), (-86.95, 20.85), (-87.30, 20.40), (-87.45, 19.80), (-87.55, 19.00), (-87.75, 18.30)]


def fig7(S):
    sc = S["scenarios"]; sd = sc["SDG"]
    fig = plt.figure(figsize=(6.8, 4.4)); ax = fig.add_axes([0.0, 0.0, 0.66, 1.0])
    states = basemap(ax, roads=True)
    fill_states(ax, states, SOLAR, fc="#FBE7A1", ec=EDGE, lw=0.35)
    fill_states(ax, states, CSP_STATES, fc="none", ec="#C77C02", lw=0, hatch="xxx")
    fill_states(ax, states, list(BAMBOO), fc="none", ec="#2E7D32", lw=0, hatch="////")
    fill_states(ax, states, list(HEMP), fc="none", ec="#B8860B", lw=0, hatch="\\\\\\\\")
    for name, km, xy, rkm in corridors():
        ax.plot(xy[:, 0], xy[:, 1], color="#C62828", lw=1.6, solid_capstyle="round", zorder=3)
    for (x0, y0, w, h), nm, ok in SHALE_BOXES:
        ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec="#4A4A4A" if ok else "#9E9E9E", lw=1.1, ls="-" if ok else ":"))
    for x, y, _ in WIND_SITES: ax.plot(x, y, marker="^", ms=7, color="#0072B2", mec="white", mew=0.5)
    for x, y in GEO_SITES: ax.plot(x, y, marker="P", ms=6, color="#D55E00", mec="white", mew=0.4)
    ax.plot(*LV, marker="*", ms=11, color="#6A3D9A", mec="white", mew=0.6)
    for x, y, _ in HUB_SITES: ax.plot(x, y, marker="h", ms=7, color="#D55E00", mec="black", mew=0.5, zorder=5)
    bx, by = zip(*BEACH_SARG_LINE); ax.plot(bx, by, color="#8B5A2B", lw=3.0, solid_capstyle="round", zorder=4)
    x0, y0, w, h = SARG_BOX; ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec="#8B5A2B", lw=1.2, ls=":"))
    handles = [Patch(fc="#FBE7A1", ec=EDGE, label="Solar PV belt"),
               Patch(fc="none", ec="#C77C02", hatch="xxx", label="Concentrated solar heat (SDG)"),
               Line2D([], [], marker="^", ls="none", color="#0072B2", label="Wind clusters"),
               Line2D([], [], marker="P", ls="none", color="#D55E00", label="Geothermal fields"),
               Line2D([], [], marker="*", ls="none", ms=10, color="#6A3D9A", label="Laguna Verde (kept)"),
               Line2D([], [], marker="h", ls="none", ms=7, color="#D55E00", mec="black", label="HTGR hub candidates (HTG model)"),
               Patch(fc="none", ec="#4A4A4A", label="Shale basins studied (SDG, HTG)"),
               Patch(fc="none", ec="#9E9E9E", ls=":", label="Tampico-Misantla (excluded)"),
               Line2D([], [], color="#C62828", lw=1.6, label="Electric-highway corridors"),
               Line2D([], [], color="#8A8A8A", lw=0.6, label="Federal highways"),
               Patch(fc="none", ec="#2E7D32", hatch="////", label="Bamboo states"),
               Patch(fc="none", ec="#B8860B", hatch="\\\\\\\\", label="Hemp states"),
               Line2D([], [], color="#8B5A2B", lw=3.0, label="Beach-cast Sargassum coast"),
               Patch(fc="none", ec="#8B5A2B", ls=":", label="Offshore Sargassum interception")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.665, 0.99), handlelength=1.4)
    hs_ = json.loads((OUT / "MX31_Analysis.json").read_text())["h2_closure"]["SDG"]   # MX V2.7: final gas and emissions
    side_text(fig, 0.67, 0.22, ["SDG in 2050 (the model mapped)", f"Solar {sd['gw']['solar']:.0f} GW; wind {sd['gw']['onshore_wind']:.0f} GW",
                                f"Solar process heat {sd['heat_sources_twh']['csp_high'] + sd['heat_sources_twh']['csp_mid']:.0f} TWh$_{{th}}$/yr",
                                f"Shale gas {hs_['gas_pyrolysis_tcf_yr']:.2f} Tcf/yr", f"Hydrogen {sd['h2_total_mt'] + hs_['lp_extra_h2_mt']:.2f} Mt/yr",
                                f"Emissions {hs_['emissions_by_lca_mt']['present'] + hs_['carbon_eol_co2_mt']:.1f} Mt CO$_2$e/yr"], size=7)
    return fig, "MX31_Figure_S14.tif"


# ------------------------------------------------------------------------------------------------ S6 electric highways
def figS6(S):
    fig = plt.figure(figsize=(7.2, 4.2)); ax = fig.add_axes([0.0, 0.0, 0.68, 1.0]); basemap(ax, roads=True)
    cols = ["#C62828", "#0072B2", "#009E73", "#E69F00", "#CC79A7", "#56B4E9"]; ls = ["-", "--", "-.", ":", "-", "--"]
    handles = []
    routed = 0.0
    for i, (name, km, xy, rkm) in enumerate(corridors()):
        ax.plot(xy[:, 0], xy[:, 1], color=cols[i], lw=1.8, ls=ls[i], zorder=3); routed += rkm
        short = name.split(" - "); handles.append(Line2D([], [], color=cols[i], ls=ls[i], lw=1.8, label=f"{short[0]} - {short[-1]} ({km:,} km)"))
    handles.append(Line2D([], [], color="#8A8A8A", lw=0.6, label="Other federal highways"))
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.685, 0.95), handlelength=2.0, fontsize=6.6)
    lc = S["scenarios"]["CP"]
    side_text(fig, 0.69, 0.36, [f"Total {sum(c[1] for c in I.ERS_CORRIDORS):,} km of catenary,",
                                "routed on the federal highway network",
                                f"Wire electricity {lc['ers_wire_twh']:.1f} TWh/yr (all models)",
                                f"{I.VEH['ers_trucks_m']*1e3:.0f} thousand catenary trucks (assumed)"])
    return fig, "MX31_Figure_S6.tif"


# ------------------------------------------------------------------------------------------------ S7 marine
def figS7(S):
    des = S["scenarios"]["DES"]
    fig = plt.figure(figsize=(7.2, 4.2)); ax = fig.add_axes([0.0, 0.0, 0.62, 1.0]); basemap(ax)
    cols = {"giant_kelp": "#1B5E20", "red_green": "#AD1457"}; handles = []
    for z in I.SEAWEED:
        x0, y0, w, h = z[11]
        ax.add_patch(Rectangle((x0, y0), w, h, fc=cols[z[12]], alpha=0.35, ec=cols[z[12]], lw=1.0))
        handles.append(Patch(fc=cols[z[12]], alpha=0.5, label=f"{SHORT[z[0]]}: {SPECIES[z[0]]}\n"
                             f"{z[9]:.0f} GW; {des['seaweed_mt_dry'][z[0]]:.2f} Mt/yr"))
    x0, y0, w, h = SARG_BOX; ax.add_patch(Rectangle((x0, y0), w, h, fc="#8B5A2B", alpha=0.35, ec="#8B5A2B"))
    for x, y, _ in PORTS: ax.plot(x, y, marker="v", ms=5, color="#E69F00", mec="#5A3A00", mew=0.5, zorder=4)
    handles.append(Line2D([], [], marker="v", ls="none", color="#E69F00", mec="#5A3A00", label="Coastal landing ports"))
    handles.append(Patch(fc="#8B5A2B", alpha=0.5, label=f"Quintana Roo Sargassum\ninterception; {des['sargassum_mt_dry']:.2f} Mt/yr"))
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.625, 0.97), fontsize=7, handlelength=1.2, title="Design build (DES), dry mass", title_fontsize=7)
    side_text(fig, 0.63, 0.22, ["No model selects offshore wind,", "seaweed or Sargassum fuel at least", "cost; beach-cast Sargassum adds", "USD 0.1 bn/yr when forced."], size=7)
    return fig, "MX31_Figure_S7.tif"


# ------------------------------------------------------------------------------------------------ S8 land biomass
def figS8(S):
    lc = S["scenarios"]["CP"]
    fig = plt.figure(figsize=(7.2, 4.2)); ax = fig.add_axes([0.0, 0.0, 0.64, 1.0]); states = basemap(ax)
    fill_states(ax, states, list(BAMBOO), fc="#A5D6A7", ec=EDGE, lw=0.35)
    fill_states(ax, states, list(HEMP), fc="none", ec="#B8860B", lw=0, hatch="\\\\\\\\")
    for props, polys in states:
        if props["iso"] in RESIDUE:
            ring = max(polys, key=len); cx, cy = ring[:, 0].mean(), ring[:, 1].mean()
            ax.plot(cx, cy, "o", ms=5, color="#E69F00", mec="white", mew=0.5)
        if props["iso"] in AGRO:
            ring = max(polys, key=len); cx, cy = ring[:, 0].mean(), ring[:, 1].mean()
            ax.plot(cx + 0.45, cy - 0.35, "D", ms=4.5, color="#7B3294", mec="white", mew=0.5)
    handles = [Patch(fc="#A5D6A7", ec=EDGE, label="Bamboo (clumping\nGuadua, B. oldhamii)"),
               Patch(fc="none", ec="#B8860B", hatch="\\\\\\\\", label="Hemp (grain + stalk,\n<=1% THC)"),
               Line2D([], [], marker="o", ls="none", color="#E69F00", label="Main maize, sorghum\nand wheat residue states"),
               Line2D([], [], marker="D", ls="none", color="#7B3294", label="Agave, cane, coffee, cacao,\navocado, henequen, coconut")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.645, 0.95), handlelength=1.4)
    bm = lc["biomass_mt"]
    side_text(fig, 0.65, 0.62, ["2050 land biomass (same in all models)",
                                f"Bamboo {bm['Bamboo']:.1f} Mt dry on {lc['bamboo_mha']:.2f} Mha",
                                f"Hemp stalk {bm['Hemp stalk']:.1f} Mt on {lc['hemp_mha']:.2f} Mha",
                                f"Field crop residues {sum(lc['biomass_mt'][t[0]] for t in I.BIOMASS['tiers'][:2]):.1f} Mt dry",
                                f"Agro-industrial residues {sum(lc['biomass_mt'][t[0]] for t in I.BIOMASS['tiers'][2:14]):.1f} Mt dry",
                                f"HTL liquids {lc['liquids_twh']['htl_land']:.0f} TWh/yr",
                                ], size=7)
    return fig, "MX31_Figure_S8.tif"


def graphical_abstract(S):
    """Graphical abstract, exactly 13 x 10 cm at 600 dpi (saved without a tight bounding box)."""
    HC = json.loads((OUT / "MX31_Analysis.json").read_text())["h2_closure"]   # MX V2.7: hourly-firmed costs and final emissions
    pet = S["petroleum"]; low = min(v["cost_bn"] for v in pet.values())
    fig = plt.figure(figsize=(13 / 2.54, 10 / 2.54)); ax = fig.add_axes([0.0, 0.20, 0.58, 0.70]); states = basemap(ax)
    fill_states(ax, states, SOLAR, fc="#FBE7A1", ec=EDGE, lw=0.3)
    fill_states(ax, states, CSP_STATES, fc="none", ec="#C77C02", lw=0, hatch="xxx")
    fill_states(ax, states, list(BAMBOO), fc="none", ec="#2E7D32", lw=0, hatch="////")
    draw_roads(ax, lw=0.8)
    for name, km, xy, rkm in corridors():
        ax.plot(xy[:, 0], xy[:, 1], color="#C62828", lw=1.2, zorder=3)
    for (x0, y0, w, h), nm, ok in SHALE_BOXES:
        if ok: ax.add_patch(Rectangle((x0, y0), w, h, fc="none", ec="#4A4A4A", lw=0.9))
    bx, by = zip(*BEACH_SARG_LINE); ax.plot(bx, by, color="#8B5A2B", lw=2.4, zorder=4)
    ax.plot(*LV, marker="*", ms=9, color="#6A3D9A", mec="white", mew=0.5)
    for x, y, _ in HUB_SITES: ax.plot(x, y, marker="h", ms=5, color="#D55E00", mec="black", mew=0.4, zorder=5)
    fig.text(0.02, 0.97, "Paths to Mexican transport without petroleum, at 2050 target costs", fontsize=8.5, fontweight="bold", va="top")
    lines = [f"Petroleum: USD {low:.0f}-{max(v['cost_bn'] for v in pet.values()):.0f} bn/yr", ""]
    for k, nm in (("CP", "Current policy"), ("REN", "Renewable only"), ("SDG", "Solar + domestic gas"), ("HTG", "HTGR + domestic gas"), ("FUSE", "Fusion, early"),
                  ("FUSM", "Fusion, mature")):
        lines += [nm, f"  USD {HC[k]['cost_closed_bn']:.1f} bn/yr, {HC[k]['emissions_by_lca_mt']['present'] + HC[k]['carbon_eol_co2_mt']:.0f} Mt CO$_2$e"]
    fig.text(0.60, 0.86, "\n".join(lines), fontsize=7, va="top", linespacing=1.3)
    be = json.loads((OUT / "MX31_Analysis.json").read_text())["fusion_breakeven_lcoe"]
    fig.text(0.02, 0.165, "\n".join(["Solar heat and reactor heat (HTGR) tie on cost with domestic gas.",
                                     f"The renewable-only model uses no gas; with deep supply chains models emit "
                                     f"{min(HC[k]['emissions_by_lca_mt']['deep'] + HC[k]['carbon_eol_co2_mt'] for k in ('CP','REN','SDG','HTG','FUSE','FUSM')):.0f}-"
                                     f"{max(HC[k]['emissions_by_lca_mt']['deep'] + HC[k]['carbon_eol_co2_mt'] for k in ('CP','REN','SDG','HTG','FUSE','FUSM')):.0f} Mt.",
                                     f"Fusion is chosen only below about USD {max(be.values())}/MWh and cannot help before 2040."]),
             fontsize=7, va="top", linespacing=1.35)
    return fig, "MX31_Graphical_Abstract.tif"


ALL = [fig7, figS6, figS7, figS8, graphical_abstract]


def main():
    style(); S = load(); out = []
    for f in ALL:
        fig, name = f(S)
        bb = None if f is graphical_abstract else "tight"   # MX V2.2: the graphical abstract keeps its exact 13 x 10 cm canvas
        fig.savefig(OUT / name, dpi=600, pil_kwargs={"compression": "tiff_lzw"}, bbox_inches=bb); plt.close(fig); out.append(name)
    return out


if __name__ == "__main__":
    print(main())
