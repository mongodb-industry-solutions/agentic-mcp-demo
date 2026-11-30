# Energy agent on Atlas Agent Engine

Plan, 2026-11-30 (rewritten the same day). No code yet. Builds on PR #86:
the alert-driven night (the agent wakes cells before the crowd, the radios'
own wake-up is the safety net, three hero queries live on Atlas) and its
honest labels (the agent's decisions are a replay in the page).

## Why not the whole night on Agent Engine

A first draft put every decision of the night on a real agent: a
server-side night simulator, a clock that waits for the agent, about 30 LLM
turns per night, eight days. We dropped it:

- **The query already decides.** "Can this cell sleep?" returns a verdict;
  waking within 300 m and re-sleeping when the alert closes are rules. An
  LLM making those calls adds latency, cost and randomness, not better
  decisions. A customer would ask why this needs an LLM, and be right.
- **Most of it is plumbing.** Porting a working simulation to the server
  and pausing a clock for the agent shows the audience the same night,
  slower.
- **Not stable enough for a stage.** About 10 to 30 turns of 8 to 25 s
  across three services; the platform is in preview (503 "all agent
  instances are currently busy" with three visitors on 2026-11-13); every
  run would be a slightly different night, so the blog's numbers could
  drift live.
- **IBN already proves the basics.** The real ibn-agent shows L4
  self-healing, NOC approvals, memory and A2A on Agent Engine.

## What Agent Engine is for, in front of a customer

1. **The agent runs next to the operator's data.** Its tools run in
   sandboxes beside Atlas, egress denied or allow-listed; network data is
   not copied to an outside agent platform.
2. **The audit trail is the same database.** The agent's trace, memory and
   approvals and the network's evidence records are documents in one
   place: "why did this cell wake at 01:11?" is one query that joins the
   agent's reasoning with the data it saw. That is the argument for moving
   from autonomy level 3 to 4.
3. **Durable human approval.** A paused decision survives restarts and
   resumes by its interrupt id: the NOC step is real, not a prompt.
4. **Governed multi-agent.** A2A with named allowed callers lets each team
   own an agent with a clear contract.

The two steps below show these where an LLM earns its place: reading free
text, finding a similar case by meaning, writing a lesson, and settling a
conflict between two goals.

---

## Step 2: the alert moment, for real (about 2.5 days)

Only the surprise runs on Agent Engine; the rest of the night stays the
deterministic replay of #86.

### The beat

1. The replay reaches 01:10. The page asks the network dashboard to post
   the MTA alert into the lane's `s_<token>_transit_alerts`, and pauses.
2. A change stream on that collection, in the Agent Engine shell's
   per-session responder, hands the alert to `energy-agent` (real, with
   the lane header).
3. The agent reads the alert's free text ("A C E trains suspended between
   34 St–Penn Station and 59 St–Columbus Circle"), decides it is a
   suspension at a hub and not a planned closure, runs "Which cells does
   this alert touch?" and "Have we seen a night like this before?", and
   wakes the cells the lesson advises with one tool call. The tool writes
   the cell states and one evidence record to Atlas.
4. A change stream on the lane's `energy_actions` brings that decision back
   to the page; the replay resumes with the agent's choice of cells. The
   decisions log shows the agent's own words and a link to its Agent
   Engine trace; the evidence popup turns from SIMULATED to FROM ATLAS.
5. At 02:25 the replay closes the alert (an update on the same document).
   The responder hands the close to the agent, which reads the night's
   radio wake-ups (the page posts them as network events), writes the
   lesson to `ran_knowledge` and proposes the 500 m rule.
6. The proposal pauses the agent in a NOC review (`oss_tools.approvals`).
   The shell shows the approval card; approving resumes the paused run by
   its interrupt id and writes the lane's policy override, so the next
   night's alert wakes within 500 m.

If Agent Engine doesn't answer within 45 s, or the page was opened without
a shell session, the replay continues as today and the log says
"agent unavailable: replay". The demo never depends on the agent.

### Pieces

| Piece | Where | Notes |
|---|---|---|
| `energy-agent` | `agent-engine/agents/energy-agent`, catalog prompt in `agents/catalog/` | `build_domain_graph` with `review=approvals`, memory on, replicas 8, `agent_idle_ttl_seconds: 60`, A2A off in this step |
| Tools | `oss_tools/energy/alert.py` | `read_alert`, `cells_near_alert`, `similar_nights` (the #86 builders), `wake_cells(cells, reason, alert_id, lesson_id)` (only capacity and small cells, at most 1 km from the alert, writes `ran_cell_state` + `energy_actions`), `night_events(alert_id)`, `record_lesson(text, proposal)` |
| Network db | `oss_tools/_ctx.py` | a second handle for `NETWORK_DB` (`network_twin`); the lane prefix as today |
| Endpoints | `web/network_dashboard.py` | `POST /api/network/alert` (post or close the lane's alert), `POST /api/network/events` (the replay's radio wake-ups), `WS /ws/network/actions?session=` (change stream on the lane's `energy_actions`) |
| Responder | `web/twin_shell.py` | `_respond_to_alerts(sess)` next to the self-healing responder: change stream on the lane's `transit_alerts` (insert, close), claim with `find_one_and_update`, `ae_client.invoke(ENERGY_WS, …)`, an `autonomous` panel in the chat |
| Lessons | `ran_knowledge` | lane-tagged (`lane` becomes a filter field of `ran_knowledge_index`); `similar_nights` keeps the seeded lessons and the lane's own; Reset deletes the lane's |
| Page | `web/network.html` | pause at 01:10 until the action arrives or 45 s pass; take the agent's cells; show its words and trace link; Replay labels as now |
| Docs | help page, CLAUDE.md, CHANGES.md, diagrams | help diagrams keep coming from the replay, so they stay deterministic |

### Plan

| Day | Scope |
|---|---|
| 1 | tools + direct tests against oss-demos (no LLM), the agent, deploy to IST Telco |
| 1.5 | endpoints, responder, page pause and resume, fallback |
| 2 | lesson, NOC approval and the policy override |
| 2.5 | help page and docs; staging, then prod with a release |

### What it shows a customer

- A real change stream on outside data hands an alert to an agent in
  seconds (points 1 and 2).
- The agent reads free text and finds a similar night by meaning, things
  a rule can't do.
- Its decision, trace, evidence and lesson are documents next to the
  network's data, one query apart (point 2).
- The NOC approves a policy change, and the paused agent resumes (point 3).

### Stability

Two agent turns per night (alert, close) plus the NOC resume, each about
10 to 20 s; a 45 s timeout with fallback to the replay; one session per
night; the radios' wake-up stays in the replay, so safety never waits for
the agent.

---

## Step 3: energy intents against service intents (next version, about 6 to 8 days)

The strongest Agent Engine story, and the one the Green Autonomous Networks
proposal is about: two agents, owned by two teams, with goals that pull
against each other, governed and audited in one database.

### The idea

- **energy-agent** owns the energy intent (save 15% at night).
- **ibn-agent** owns the service intents: the hospital group's slice, the
  plan guarantees, the coverage rule, as TMF921 intents with their own SLOs
  and live compliance.
- Before a large sleep decision, or when it proposes a new rule (500 m),
  energy-agent consults ibn-agent over A2A: "these cells would sleep from
  01:15 to 06:00; is any service intent at risk?" ibn-agent answers from
  its intents and their live compliance, not from the energy policy.
- When the two disagree, `noc-coordinator` settles it by the intents'
  priorities (service above energy, as the energy intent itself says), and
  anything outside the envelope goes to the NOC as one review with both
  agents' reasoning.

What a rules engine can't give you: each team changes its own agent and
intents without touching the other's, the contract between them is the A2A
card with named allowed callers, and the negotiation is one audit trail in
Atlas.

### What it needs

- **One geography.** The IBN demo's sites are retail stores in Germany;
  the night shift is Midtown Manhattan. Either the Midtown service
  commitments become IBN service intents (a hospital-slice intent on the
  two sectors, the plan guarantee, the coverage rule) with telemetry from
  the night's counters, or the energy agent moves to the IBN geography.
  The first keeps the map; it is the bigger part of the work.
- **ibn-agent:** a tool such as `intents_at_risk(cells, window)` over the
  Midtown intents and their compliance; `energy-agent` in its
  `allowed_callers`.
- **energy-agent:** `consult_agent` to ibn-agent (depth 1, as between ibn
  and dtw today), A2A on, the coordinator in its `allowed_callers`.
- **noc-coordinator:** a new domain `energy` in Stage 1 and the agent card
  in `agent_cards`, so "how much did we save tonight, and did any customer
  notice?" in the shell spans both agents.
- **Page and help:** the A2A exchange shown on the map's log and in the
  shell's Agent Log, with both traces.

### Open questions for step 3

1. Midtown service intents in IBN, or the energy agent in the IBN
   geography?
2. Which conflict do we stage? For example, the hospital group's intent
   tightens its latency SLO for a night of planned surgery, and two
   sectors that the energy policy would allow to sleep must stay awake.
3. Does a disagreement always go to the NOC, or may the coordinator decide
   inside an envelope (L4)?

---

## Order and gates

1. #86 (the alert-driven night, honest labels): in review.
2. Step 2 when the demo needs an Agent Engine moment in the green story;
   about 2.5 days, each part its own PR to staging.
3. Step 3 when a customer conversation asks for it, or with the Green
   Autonomous Networks proposal; decide the open questions first.
