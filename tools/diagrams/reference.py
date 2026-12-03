"""The Solutions Library item's reference architecture: what we built, in the style of the
published Solutions Library diagrams (white 960x540 canvas, MongoDB Atlas as the card in the
middle, the agents in a dashed green group, the applications in a lavender one).

Left to right: the data sources write into one operational data layer on MongoDB Atlas;
the agents on Atlas Agent Engine sense its events, decide with its queries, act within the
limits it stores, record their decisions in it and learn from it (the numbered steps are the
agent loop of the item's S2); the applications show the agents' work to the NOC and the fleet.
The energy and network agents of the network map are drawn dotted: the page replays their
decisions, while the queries they call run live on Atlas.

Part of tools/diagrams: render.py draws it into web/help_img/reference-architecture.png,
svg.py into reference-architecture.svg. The icons in icons/ are from the MongoDB brand kit."""
import base64, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
out = sys.argv[1]


def icon(name: str, h: int = 26) -> str:
    data = base64.b64encode((HERE / "icons" / f"{name}.png").read_bytes()).decode()
    return f'<img src="data:image/png;base64,{data}" style="height:{h}px">'


def tile(ic: str, title: str, sub: str) -> str:
    return f'<div class="tile"><div class="th">{icon(ic + "_green", 20)}<b>{title}</b></div><i>{sub}</i></div>'


def item(title: str, sub: str) -> str:
    return f'<div class="item"><b>{title}</b><i>{sub}</i></div>'


def step(n: int, text: str) -> str:
    return f'<span class="step">{n}</span>{text}'


page = f"""<!doctype html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Lexend+Deca:wght@400;500;600&display=swap" rel="stylesheet">
<style>
  :root {{ --slate: #001E2B; --forest: #00684A; --spring: #00ED64; --mist: #E3FCF7; --mint: #C0FAE6;
           --lav: #F9EBFF; --lavline: #B39BC8; --gray: #5C6C75; }}
  html, body {{ margin: 0; width: 960px; height: 540px; overflow: hidden; background: #fff; color: var(--slate);
               font-family: "Lexend Deca", "Helvetica Neue", Arial, sans-serif; }}
  .abs {{ position: absolute; box-sizing: border-box; }}
  .pill {{ position: absolute; left: 50%; top: -12px; transform: translateX(-50%); white-space: nowrap; background: var(--spring);
           color: var(--slate); border: 1.2px solid var(--forest); border-radius: 12px; padding: 2px 14px; font-size: 12px; font-weight: 600; }}
  .group {{ border-radius: 16px; }}
  .src {{ background: var(--lav); border: 1.4px dotted var(--lavline); }}
  .apps {{ background: var(--lav); border: 1.4px dotted var(--lavline); }}
  .ae {{ background: #F2FDF8; border: 1.4px dashed var(--forest); }}
  .item {{ background: var(--mist); border: 1px solid var(--forest); border-radius: 8px; padding: 6px 9px; margin-bottom: 7px; box-sizing: border-box; }}
  .src .item {{ height: 88px; margin-bottom: 22px; padding-top: 10px; }}
  .item b {{ display: block; font-size: 11.5px; font-weight: 600; }}
  .item i {{ display: block; font-style: normal; font-size: 9.5px; line-height: 1.3; color: var(--gray); margin-top: 1px; }}
  .atlas {{ background: #fff; border: 1.6px solid var(--slate); border-radius: 16px; box-shadow: 5px 5px 0 var(--slate); padding: 14px 12px 10px; }}
  .atlas .sub {{ font-size: 10px; color: var(--gray); margin: 3px 0 10px 2px; }}
  .tiles {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
  .tile {{ border: 1px solid var(--mint); background: #fff; border-radius: 9px; padding: 8px 8px 6px; height: 92px; box-sizing: border-box; }}
  .th {{ display: flex; align-items: center; gap: 6px; margin-bottom: 5px; }}
  .tile b {{ font-size: 11.5px; font-weight: 600; line-height: 1.15; }}
  .tile i {{ display: block; font-style: normal; font-size: 9.5px; line-height: 1.3; color: var(--gray); }}
  .chips {{ display: flex; gap: 8px; margin-top: 10px; }}
  .chip {{ flex: 1; display: flex; align-items: center; gap: 6px; background: var(--forest); color: #fff; border-radius: 8px; padding: 5px 8px;
           font-size: 10.5px; font-weight: 500; }}
  .chip img {{ filter: brightness(0) invert(1); }}
  .agent {{ background: #fff; border: 1px solid var(--forest); border-radius: 9px; padding: 6px 9px; display: flex; gap: 8px; align-items: center; }}
  .agent b {{ display: block; font-size: 11.5px; font-weight: 600; }}
  .agent i {{ display: block; font-style: normal; font-size: 9.5px; line-height: 1.3; color: var(--gray); }}
  .agent.replay {{ border-style: dotted; background: transparent; }}
  .bar {{ background: var(--forest); color: #fff; border-radius: 8px; font-size: 10.5px; font-weight: 500; padding: 7px 10px; text-align: center; }}
  .bar small {{ display: block; font-size: 9px; font-weight: 400; opacity: .85; margin-top: 1px; }}
  .lab {{ position: absolute; font-size: 9.5px; line-height: 1.25; color: var(--forest); white-space: nowrap; }}
  .step {{ display: inline-block; width: 14px; height: 14px; line-height: 14px; border-radius: 7px; background: var(--spring); color: var(--slate);
           text-align: center; font-size: 9px; font-weight: 600; margin-right: 4px; border: 1px solid var(--forest); }}
  .user {{ text-align: center; font-size: 11px; font-weight: 600; }}
  .user i {{ display: block; font-style: normal; font-weight: 400; font-size: 9.5px; color: var(--gray); }}
  svg {{ position: absolute; left: 0; top: 0; }}
</style></head><body>
<svg width="960" height="540"><g stroke="#00684A" stroke-width="1.2" fill="#00684A">
  <!-- sources -> Atlas -->
  {"".join(f'<line x1="172" y1="{y}" x2="196" y2="{y}"/><circle cx="172" cy="{y}" r="2.6"/><circle cx="196" cy="{y}" r="2.6"/>' for y in (114, 224, 334, 444))}
  <!-- Atlas <-> Agent Engine -->
  <line x1="486" y1="96" x2="592" y2="96"/><circle cx="486" cy="96" r="2.6"/><polygon points="592,92 600,96 592,100"/>
  <line x1="486" y1="170" x2="592" y2="170"/><polygon points="486,170 494,166 494,174"/><polygon points="592,166 600,170 592,174"/>
  <line x1="486" y1="244" x2="592" y2="244"/><polygon points="486,244 494,240 494,248"/><circle cx="592" cy="244" r="2.6"/>
  <!-- Atlas -> applications -->
  <line x1="486" y1="420" x2="592" y2="420"/><circle cx="486" cy="420" r="2.6"/><polygon points="592,416 600,420 592,424"/>
  <!-- applications <-> Agent Engine -->
  <line x1="636" y1="290" x2="636" y2="324"/><polygon points="632,290 636,282 640,290"/><polygon points="632,324 636,332 640,324"/>
  <!-- applications <-> people -->
  <line x1="832" y1="378" x2="866" y2="378"/><circle cx="832" cy="378" r="2.6"/><circle cx="866" cy="378" r="2.6"/>
  <line x1="832" y1="472" x2="866" y2="472"/><circle cx="832" cy="472" r="2.6"/><circle cx="866" cy="472" r="2.6"/>
</g></svg>

<div class="abs group src" style="left:12px; top:44px; width:160px; height:458px; padding:26px 9px 0">
  <div class="pill">Data sources</div>
  {item("Radio network", "cells and sites, 3GPP counters every 15 minutes, energy meters")}
  {item("Operator systems", "forecasts, service promises, energy intents (TMF921), limits")}
  {item("Outside signals", "transit alerts (GTFS-realtime), grid prices")}
  {item("Partner fleet", "vehicles, update campaign, candidate routes, no passenger data")}
</div>

<div class="abs atlas" style="left:196px; top:30px; width:290px; height:472px">
  {icon("mongodb_logo_slate", 26)}
  <div class="sub">MongoDB Atlas: the operational data layer</div>
  <div class="tiles">
    {tile("document_model", "Inventory", "cells, sites, and links as documents, GeoJSON with 2dsphere")}
    {tile("time_series", "Measurements", "MongoDB Time Series, p95 in the database")}
    {tile("search_nodes", "Relations", "coverage and backhaul links, walked with $graphLookup")}
    {tile("secure_by_default", "Promises and limits", "commitments, intents, autonomy policy")}
    {tile("audit", "Decisions", "every offer, sleep, wake, and approval with its data")}
    {tile("search", "Agent memory", "lessons and runbooks, MongoDB Vector Search")}
  </div>
  <div class="chips">
    <div class="chip">{icon("stream_processing_green", 18)}Change streams</div>
    <div class="chip">{icon("aggregation_pipeline_green", 18)}Aggregations as tools</div>
  </div>
  <div class="sub" style="margin:9px 0 0 2px">Automated Embedding with Voyage AI by MongoDB (voyage-4)</div>
</div>

<div class="lab" style="left:498px; top:66px">{step(1, "Sense")}<br>change streams</div>
<div class="lab" style="left:498px; top:140px">{step(2, "Decide")}<br>queries as tools</div>
<div class="lab" style="left:498px; top:196px">{step(4, "Record")}<br>{step(5, "Learn")}<br>decisions, lessons</div>
<div class="lab" style="left:498px; top:378px">live pages: change<br>streams, hero queries</div>

<div class="abs group ae" style="left:600px; top:20px; width:346px; height:262px; padding:22px 11px 0">
  <div class="pill">Atlas Agent Engine</div>
  <div style="display:grid; grid-template-columns: 150px 1fr; gap: 8px 8px">
    <div class="agent" style="grid-row: span 2">{icon("automation_green", 26)}<div><b>NOC coordinator</b><i>splits a request and delegates it over A2A</i></div></div>
    <div class="agent">{icon("ai_green", 18)}<div><b>IBN agent</b><i>self-healing, level 4</i></div></div>
    <div class="agent">{icon("ai_green", 18)}<div><b>Digital twin agent</b><i>what-if simulations</i></div></div>
    <div class="agent">{icon("ai_green", 18)}<div><b>LLM</b><i>OpenAI-compatible endpoint</i></div></div>
    <div class="agent replay">{icon("ai_green", 18)}<div><b>Energy and network agents</b><i>replayed in the network map</i></div></div>
  </div>
  <div class="bar" style="margin-top:9px">{step(3, "")}Act within limits: NOC review, pause and resume
    <small>platform memory · guardrail redacts subscriber IDs · tools in a sandbox</small></div>
</div>
<div class="lab" style="left:644px; top:298px">Agent Engine API: turns and approvals</div>

<div class="abs group apps" style="left:600px; top:332px; width:232px; height:196px; padding:22px 9px 0">
  <div class="pill">Applications</div>
  {item("Agent shell", "chat, approval cards, self-healing panel")}
  {item("Network map", "night shift, OTA downloads, connected rides")}
  {item("IBN and digital twin dashboards", "data model, hero queries")}
</div>

<div class="abs user" style="left:866px; top:350px; width:86px">{icon("person_green", 30)}<br>NOC engineer<i>approves, sets policy</i></div>
<div class="abs user" style="left:866px; top:442px; width:86px">{icon("users_green", 30)}<br>Fleet and ride platform<i>partner</i></div>
</body></html>
"""
Path(out).write_text(page)
