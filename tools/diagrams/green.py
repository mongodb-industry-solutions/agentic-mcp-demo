"""'Can this cell sleep?' for IT leaders, at the moment of the night's surprise: what Atlas reads
for one capacity cell at Penn Station (left), and two answers at 01:10 (right). By the network's
own numbers the cell may keep sleeping; the transit alert, data from outside the network, is what
wakes it before the crowd arrives.

Part of tools/diagrams (render.py draws every diagram into web/help_img/). The left side comes
from web/ran_network.py's documents. The right side is the live answer of
/api/network/can-sleep?minute=430 (01:10) and /api/network/alert-cells, checked on 2026-12-01:
NYC-MTN-0412-N77-B safe to sleep (load 9.4, forecast 9.7, coverage after offload 35.7, no
promise), 51 of 59 capacity cells safe; the alert touches 6 cells within 300 m (Penn Station's
3 capacity cells at 0 m, back in 60 s; 3 small cells at 121 to 190 m, back in 20 s); the
night page wakes all six at 01:11; the counters read 42.8 at 01:15 and 84.7 at 01:30. Check it
against the endpoints when the data changes."""
import html, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from web import ran_network as fn

out = sys.argv[1]
docs = fn.documents()
E = html.escape
CELL = "NYC-MTN-0412-N77-B"
c = next(x for x in docs["ran_cells"] if x["_id"] == CELL)
pm = next(x for x in docs["ran_pm_counters"] if x["meta"]["cell_id"] == CELL and x["ts"] == fn.iso(420))
fc = next(x for x in docs["ran_load_forecast"] if x["cell_id"] == CELL)
slice_ = next(x for x in docs["service_commitments"] if x["_id"] == "SC-SLICE-ENT-0042")
alert = docs["transit_alerts"][0]
hl = fc["hourly_load_pct"]
next_hour = max(hl[7:9])   # 01:00 to 03:00, the window the query reads at 01:10

def k(x): return f'<span class="k">{E(x)}</span>: '
def s(v): return f'<span class="s">"{E(v)}"</span>'
def n(v): return f'<span class="n">{v}</span>'
def d(v): return f'<span class="d">ISODate("{v.astimezone(fn.NY).strftime("%Y-%m-%dT%H:%M")}-05:00")</span>'
def cm(t): return f'<span class="cm">// {E(t)}</span>'

head = alert["header_text"]
cards = [
    ("#00ED64", "1", "How busy is it now?", "live 3GPP counters · time series", f"{round(pm['RRU.PrbTotDl'])}%", [
        "{ " + k("ts") + d(pm["ts"]) + ",",
        "  " + k("meta") + "{ " + k("cell_id") + s(CELL) + " },",
        "  " + s("RRU.PrbTotDl") + ": " + n(pm["RRU.PrbTotDl"]) + " }   " + cm("share of capacity in use")]),
    ("#6EA8FE", "2", "How busy will it be next hour?", "the operator's forecast", f"{round(next_hour)}%", [
        "{ " + k("cell_id") + s(CELL) + ",",
        "  " + k("hourly_load_pct") + f"[{n(hl[0])}, {n(hl[1])}, … {n(hl[7])}, {n(hl[8])}] }}",
        cm("made at noon: planned events in, incidents not")]),
    ("#B98CFF", "3", "Who takes over its users?", "the cell in the inventory", "36%", [
        "{ " + k("_id") + s(CELL) + ", " + k("layer") + s(c["layer"]) + ",",
        "  " + k("isESCoveredBy") + "[" + s(c["isESCoveredBy"][0]) + "] }",
        cm("the coverage cell beside it: 36% with its users")]),
    ("#F5B83D", "4", "Does a customer promise depend on it?", "service commitments", "none", [
        "{ " + k("_id") + s(slice_["_id"]) + ", " + k("rule") + s(slice_["rule"]) + ",",
        "  " + k("cell_ids") + "[" + s(slice_["cell_ids"][0]) + ", " + s(slice_["cell_ids"][1]) + "] }",
        cm("the hospital slice: not on this cell")]),
    ("#FF7A7A", "", "From outside the network", "transit alert · GTFS-realtime", "0 m", [
        "{ " + k("effect") + s(alert["effect"]) + ", " + k("header_text") + s(head[:24] + "…") + ",",
        "  " + k("active_period") + "{ " + k("start") + d(alert["active_period"]["start"]) + ", … },",
        "  " + k("location") + "{ " + k("type") + s("Point") + ", " + k("coordinates") +
        f'[{n(alert["location"]["coordinates"][0])}, {n(alert["location"]["coordinates"][1])}] }} }}']),
]
left = "".join(
    f'<div class="card" style="border-left-color:{col}">'
    f'<div class="ch">{f"<span class=num style=background:{col}>{num}</span>" if num else ""}'
    f'<b>{E(title)}</b><i>{E(src)}</i><span class="val" style="color:{col}">{E(val)}</span></div>'
    + "".join(f'<div class="ln">{ln}</div>' for ln in lines) + "</div>"
    for col, num, title, src, val, lines in cards)

checks = [
    ("#00ED64", "1", "How busy is it now?", "9%", "limit 15%"),
    ("#6EA8FE", "2", "How busy next hour?", "10%", "limit 15%"),
    ("#B98CFF", "3", "Can the coverage cell take its users?", "36%", "limit 55%"),
    ("#F5B83D", "4", "Does a customer promise depend on it?", "none", ""),
]
rows = "".join(
    f'<tr><td><span class="num" style="background:{col}">{num}</span></td><td class="q">{E(q)}</td>'
    f'<td class="v">{E(v)}</td><td class="lim">{E(lim)}</td><td class="ok">✓ yes</td></tr>'
    for col, num, q, v, lim in checks)

steps = [("01:00", "9%", "quiet", "#93A9B8"), ("01:10", "alert", "the train stops", "#FF7A7A"),
         ("01:11", "6 cells", "the agent wakes them", "#00ED64"), ("01:15", "43%", "the crowd arrives", "#F5B83D"),
         ("01:30", "85%", "capacity already awake", "#F5B83D")]
strip = "".join(f'<div class="tp"><div class="tt">{t}</div><div class="tv" style="color:{col}">{E(v)}</div>'
                f'<div class="td">{E(desc)}</div></div>' for t, v, desc, col in steps)

page = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Lexend+Deca:wght@400;500;600&family=Source+Code+Pro:wght@400;500&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;background:#0D1B26;width:960px;height:540px;overflow:hidden;font-family:"Lexend Deca","Helvetica Neue",Arial,sans-serif;color:#E6EEF2}}
.wrap{{display:flex;height:540px}}
.left{{flex:none;width:500px;background:#0A141C;padding:16px 16px 14px;box-sizing:border-box;display:flex;flex-direction:column;justify-content:space-between}}
.eyebrow{{font-size:10px;font-weight:600;letter-spacing:.09em;color:#00ED64}}
.left .eyebrow{{color:#93A9B8}}
.card{{background:#0F1E2A;border-left:3px solid;border-radius:5px;padding:7px 11px 8px}}
.ch{{display:flex;align-items:center;gap:7px;margin-bottom:4px}}
.ch b{{font-size:12px;font-weight:500}} .ch i{{font-style:normal;font-size:9.5px;color:#6B8394}}
.ch .val{{margin-left:auto;font-size:14px;font-weight:600}}
.ln{{white-space:pre;font-family:"Source Code Pro",Menlo,monospace;font-size:10.4px;line-height:14.6px;color:#C9D4DC}}
.k{{color:#4FD8EB}} .s{{color:#7EE787}} .n{{color:#F2CC60}} .d{{color:#A5B4FC}} .cm{{color:#6B8394;font-style:italic}}
.num{{flex:none;display:inline-flex;width:17px;height:17px;border-radius:50%;font-size:9.5px;font-weight:600;align-items:center;justify-content:center;color:#0D1B26}}

.right{{flex:1;padding:16px 22px 12px 24px;box-sizing:border-box;display:flex;flex-direction:column}}
h1{{font-size:21px;font-weight:600;margin:3px 0 1px}}
.sub{{font-size:10.5px;color:#93A9B8;line-height:1.4;margin-bottom:9px}}
.sec{{font-size:9.5px;font-weight:600;letter-spacing:.08em;color:#93A9B8;margin:0 0 3px}} .sec span{{font-weight:400;letter-spacing:0;color:#6B8394}}
table{{border-collapse:collapse;width:100%;font-size:10.8px}}
td{{padding:3px 5px;border-bottom:1px solid #1A2E3D;white-space:nowrap}}
td.q{{white-space:normal}} td.v{{font-weight:600;text-align:right}} td.lim{{color:#6B8394;font-size:9.5px}}
.ok{{color:#00ED64;font-weight:600}}
.say{{margin-top:6px;font-size:10.8px;line-height:1.4;border-left:3px solid;border-radius:4px;padding:6px 10px}}
.say b{{font-weight:600}}
.say.yes{{background:rgba(147,169,184,.10);border-color:#93A9B8}} .say.yes b{{color:#E6EEF2}}
.say.wake{{background:rgba(255,122,122,.10);border-color:#FF7A7A}} .say.wake b{{color:#FF7A7A}}
.gap{{height:10px}}
.alert td{{font-size:10.8px}} .alert .m{{text-align:right;font-weight:600}}
.strip{{margin-top:10px;display:flex;gap:2px}}
.tp{{flex:1;background:#12222F;padding:5px 7px 6px}} .tp:first-child{{border-radius:5px 0 0 5px}} .tp:last-child{{border-radius:0 5px 5px 0}}
.tt{{font-size:9px;color:#6B8394}} .tv{{font-size:13px;font-weight:600;margin:1px 0}} .td{{font-size:9px;color:#93A9B8;line-height:1.25}}
.foot{{margin-top:auto;font-size:8.6px;color:#6B8394;line-height:1.4}} .foot b{{color:#93A9B8;font-weight:500}}
</style></head><body><div class="wrap">
<div class="left">
  <div class="eyebrow">WHAT ATLAS READS FOR PENN STATION · SECTOR B · 01:10</div>
  {left}
</div>
<div class="right">
  <div class="eyebrow">ONE DATA LAYER ON MONGODB ATLAS · 01:10</div>
  <h1>Can this cell sleep?</h1>
  <div class="sub">Asked every 15 minutes for each of Midtown's 59 5G capacity cells: four checks in one query, and the answer comes with its reasons.</div>
  <div class="sec">THE NETWORK'S OWN DATA <span>· Penn Station, sector B</span></div>
  <table>{rows}</table>
  <div class="say yes"><b>Yes, it can keep sleeping.</b> The cell is quiet, the forecast says it stays quiet, and no promise depends on it. Nothing in the network knows that the train has stopped.</div>
  <div class="gap"></div>
  <div class="sec">THE OUTSIDE SIGNAL <span>· which cells does this alert touch?</span></div>
  <table class="alert">
    <tr><td>Penn Station · capacity cells A, B, C</td><td class="m">0 m</td><td class="lim">back in 60 s</td></tr>
    <tr><td>3 small cells around the station</td><td class="m">121–190 m</td><td class="lim">back in 20 s</td></tr>
  </table>
  <div class="say wake"><b>Wake them now.</b> The alert reaches the agent within a minute; a night like this at Grand Central says wake within 300 m. At 01:11 the agent wakes all six, before the crowd.</div>
  <div class="strip">{strip}</div>
  <div class="foot"><b>In MongoDB terms:</b> "Can this cell sleep?" is one aggregation over the cells: $lookup into the counters' time series ($percentile), the forecast and the promises; $graphLookup over the coverage relation. "Which cells does this alert touch?" is $geoNear from the alert. Same database, no data copied.</div>
</div></div></body></html>"""
open(out, "w").write(page)
print(Path(out).name)
