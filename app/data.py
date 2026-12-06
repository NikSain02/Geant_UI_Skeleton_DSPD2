"""Sample data layer.

Every function here returns plain dicts/lists. Replace the bodies with real
queries (SQL, InfluxDB, Elasticsearch, ...) and the views/API/templates
will not need to change.
"""
import math
from datetime import datetime, timedelta

MINUS = "\u2212"
DATE = datetime(2025, 6, 18)
EXPERIMENTS = ["ATLAS", "CMS", "LHCb", "ALICE"]
COLORS = {"ATLAS": "#2F6FBE", "CMS": "#6FB0CF", "LHCb": "#8E9AB5", "ALICE": "#14284B"}

SUMMARY = {
    "traffic": "2.84 PB", "traffic_delta": "+8.2% vs previous day",
    "flows": "18.6 M", "flows_delta": "+5.4% vs previous day",
    "scitags": 24, "experiments": 8,
}

SCITAGS = [
    dict(tag=65, experiment="ATLAS", activity="Data transfer", route="CERN \u2192 Amsterdam",
         src="CERN", src_loc="Geneva, Switzerland", src_full="CERN \u00b7 Geneva, CH",
         dst="SURF", dst_loc="Amsterdam, Netherlands", dst_full="SURF \u00b7 Amsterdam, NL",
         traffic_pb=1.24, flows_m=7.8, avg_gbps=114.8, scale=1.0, mean_fc=125.9),
    dict(tag=66, experiment="CMS", activity="Data replication", route="CERN \u2192 London",
         src="CERN", src_loc="Geneva, Switzerland", src_full="CERN \u00b7 Geneva, CH",
         dst="London", dst_loc="United Kingdom", dst_full="London, UK",
         traffic_pb=0.96, flows_m=6.4, avg_gbps=88.9, scale=0.62, mean_fc=78.0),
    dict(tag=67, experiment="LHCb", activity="Analysis", route="Paris \u2192 Frankfurt",
         src="Paris", src_loc="France", src_full="Paris, FR",
         dst="Frankfurt", dst_loc="Germany", dst_full="Frankfurt, DE",
         traffic_pb=0.64, flows_m=4.4, avg_gbps=59.3, scale=0.38, mean_fc=47.5),
    dict(tag=68, experiment="ALICE", activity="Data processing", route="CERN \u2192 Milan",
         src="CERN", src_loc="Geneva, Switzerland", src_full="CERN \u00b7 Geneva, CH",
         dst="Milan", dst_loc="Italy", dst_full="Milan, IT",
         traffic_pb=0.31, flows_m=2.1, avg_gbps=28.7, scale=0.25, mean_fc=31.0),
]

ATLAS_24H = [80, 88, 83, 105, 98, 115, 143, 133, 153, 140, 160, 177,
             165, 155, 172, 148, 130, 143, 152, 137, 122, 115, 105, 98]


def pct(x):
    return f"{'+' if x >= 0 else MINUS}{abs(x):.1f}%"


def filter_scitags(experiment="", route=""):
    tags = sorted(SCITAGS, key=lambda t: -t["traffic_pb"])
    return [t for t in tags
            if (not experiment or t["experiment"] == experiment)
            and (not route or t["route"] == route)]


def routes_list():
    return sorted({t["route"] for t in SCITAGS})


def get_scitag(tag):
    return next((t for t in SCITAGS if t["tag"] == tag), None)


# ---------- Dashboard ----------
def traffic(experiment="", route=""):
    tags = filter_scitags(experiment, route)[:3]
    labels = [f"{h:02d}:00" for h in range(24)]
    labels[-1] = "23:59"
    return {
        "labels": labels, "ticks": [0, 4, 8, 12, 16, 20, 23],
        "yMax": 200, "yTicks": [0, 50, 100, 150, 200],
        "series": [{"name": f"{t['experiment']} \u00b7 {t['tag']}",
                    "values": [round(v * t["scale"], 1) for v in ATLAS_24H],
                    "color": COLORS[t["experiment"]]} for t in tags],
    }


# ---------- Forecasting ----------
def forecast(tag):
    t = get_scitag(tag)
    if not t:
        return None
    k = t["scale"]
    start = datetime(2025, 6, 17, 12)
    hist = [k * (92 + 28 * i / 24 + 6 * math.sin(i / 2.2)) for i in range(25)]
    raw = [math.sin(j / 3.5) * 6 * k for j in range(1, 25)]
    shift = t["mean_fc"] - sum(raw) / 24
    fc = [hist[-1]] + [r + shift for r in raw]
    n = 49
    pad = [None] * 24

    def band(width, mult):
        w = [0] + [k * (6 + 0.45 * j) * mult for j in range(1, 25)]
        return ([round(f - x, 1) for f, x in zip(fc, w)],
                [round(f + x, 1) for f, x in zip(fc, w)])

    lo80, hi80 = band(0, 1)
    lo95, hi95 = band(0, 1.55)
    return {
        "tag": t,
        "labels": [(start + timedelta(hours=i)).strftime("%-d %b %H:%M") for i in range(n)],
        "ticks": [0, 12, 24, 36, 48], "yMax": 200, "yTicks": [0, 50, 100, 150, 200],
        "historical": [round(v, 1) for v in hist] + [None] * 24,
        "forecast": pad + [round(v, 1) for v in fc],
        "lo80": pad + lo80, "hi80": pad + hi80, "lo95": pad + lo95, "hi95": pad + hi95,
        "shadeFrom": 24,
        "mean": f"{t['mean_fc']:.1f} Gbps",
        "horizon": "24 hours", "horizon_range": "18 Jun 12:00 \u2192 19 Jun 12:00 UTC",
        "model": "Seasonal ARIMA", "model_note": "Hourly data \u00b7 7-day seasonal pattern",
        "generated": "Generated 18 Jun 2025, 12:00 UTC",
    }


# ---------- Anomaly detection ----------
EVENTS = [
    dict(id="EVT-20250618-001", time="10:15", tag=65, deviation=42.5, baseline=120, dur=30, kind="Elevated traffic"),
    dict(id="EVT-20250618-002", time="08:42", tag=66, deviation=-31.2, baseline=90, dur=30, kind="Reduced traffic"),
    dict(id="EVT-20250618-003", time="06:08", tag=67, deviation=28.7, baseline=60, dur=24, kind="Elevated traffic"),
]

HISTORY = [
    dict(start="17 Jun 14:20", exp="ATLAS \u00b7 65", dev=35.1, dur="24 min", status="Reviewed"),
    dict(start="17 Jun 09:12", exp="CMS \u00b7 66", dev=-27.4, dur="18 min", status="Reviewed"),
    dict(start="16 Jun 22:03", exp="ALICE \u00b7 68", dev=30.8, dur="32 min", status="Reviewed"),
    dict(start="16 Jun 16:47", exp="LHCb \u00b7 67", dev=-26.2, dur="12 min", status="Reviewed"),
]
for h in HISTORY:
    h["dev_txt"] = pct(h["dev"])

SHAPE = [0, 0.03, -0.02, 0.04, 0.55, 1, 0.3, 0.04, 0]


def detected_events():
    out = []
    for e in EVENTS:
        t = get_scitag(e["tag"])
        out.append({**e, "exp": f"{t['experiment']} \u00b7 {t['tag']}", "route": t["route"],
                    "dev_txt": pct(e["deviation"])})
    return out


def anomaly(event_id):
    e = next((x for x in EVENTS if x["id"] == event_id), None)
    if not e:
        return None
    t = get_scitag(e["tag"])
    start = DATE + timedelta(hours=int(e["time"][:2]), minutes=int(e["time"][3:]))
    end = start + timedelta(minutes=e["dur"])
    b, d = e["baseline"], e["deviation"] / 100
    obs = [round(b * (1 + d * s), 1) for s in SHAPE]
    y_max = math.ceil(max(obs + [b]) * 1.1 / 50) * 50
    labels = [(start + timedelta(minutes=15 * (i - 5))).strftime("%H:%M") for i in range(9)]
    fmt = lambda x: x.strftime("%-d %b %Y, %H:%M UTC")
    return {
        "id": e["id"], "kind": e["kind"], "dev_txt": pct(e["deviation"]),
        "observed_txt": f"{round(b * (1 + d))} Gbps observed / {b} Gbps baseline",
        "experiment": f"{t['experiment']} \u00b7 SciTag {t['tag']}", "activity": t["activity"],
        "source": t["src_full"], "destination": t["dst_full"],
        "start": fmt(start), "end": fmt(end),
        "subtitle": f"{t['experiment']} \u00b7 SciTag {t['tag']} \u00b7 18 Jun 2025 \u00b7 Gbps",
        "chart": {"labels": labels, "ticks": [0, 2, 4, 6, 8], "yMax": y_max,
                  "yTicks": [round(y_max * i / 4) for i in range(5)],
                  "observed": obs, "baseline": [b] * 9,
                  "marker": {"index": 5, "text": f"{e['time']} \u00b7 {pct(e['deviation'])}"}},
    }


# ---------- Map ----------
SITES = {
    "Stockholm": dict(lon=18.07, lat=59.33, label=[10, 4, "start"], full="Stockholm, SE"),
    "Amsterdam": dict(lon=4.90, lat=52.37, label=[-6, -9, "middle"], full="SURF \u00b7 Amsterdam, NL"),
    "London": dict(lon=-0.13, lat=51.50, label=[-10, -2, "end"], full="London, UK"),
    "Frankfurt": dict(lon=8.68, lat=50.11, label=[10, 4, "start"], full="Frankfurt, DE"),
    "Paris": dict(lon=2.35, lat=48.86, label=[-8, 16, "end"], full="Paris, FR"),
    "CERN": dict(lon=6.15, lat=46.20, label=[-9, 16, "end"], full="CERN \u00b7 Geneva, CH"),
    "Milan": dict(lon=9.19, lat=45.46, label=[8, 16, "start"], full="Milan, IT"),
    "Madrid": dict(lon=-3.70, lat=40.40, label=[-8, 20, "end"], full="Madrid, ES"),
}

_R = [  # src, dst, experiment, tag, activity, PB, flows (M)
    ("CERN", "Amsterdam", "ATLAS", 65, "Data transfer", 1.24, 7.8),
    ("CERN", "London", "CMS", 66, "Data replication", 0.52, 3.3),
    ("Paris", "Frankfurt", "LHCb", 67, "Analysis", 0.34, 2.1),
    ("London", "Paris", "ALICE", 68, "Data processing", 0.24, 1.5),
    ("CERN", "Paris", "ATLAS", 65, "Data transfer", 0.18, 1.1),
    ("CERN", "Frankfurt", "CMS", 66, "Data replication", 0.12, 0.8),
    ("CERN", "Milan", "ALICE", 68, "Data processing", 0.09, 0.6),
    ("Amsterdam", "Stockholm", "LHCb", 67, "Analysis", 0.06, 0.4),
    ("Paris", "Madrid", "CMS", 66, "Data replication", 0.03, 0.2),
    ("London", "Amsterdam", "ATLAS", 65, "Data transfer", 0.02, 0.1),
]


def map_data(experiment=""):
    routes = []
    for i, (s, d, exp, tag, act, pb, fl) in enumerate(_R, 1):
        if experiment and exp != experiment:
            continue
        routes.append(dict(id=i, src=s, dst=d, name=f"{s} \u2192 {d}", experiment=exp, tag=tag,
                           activity=act, volume=pb, flows=fl,
                           gbps=round(pb * 1e15 * 8 / 86400 / 1e9, 1),
                           src_full=SITES[s]["full"], dst_full=SITES[d]["full"]))
    return {"sites": SITES, "routes": routes,
            "total": round(sum(r["volume"] for r in routes), 2)}
