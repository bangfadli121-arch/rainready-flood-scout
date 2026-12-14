# RainReady — flood & rain scout agent

Merry Shipmas 2026 entry for **Fetch.ai · Get your agent hired**
(1st $1,000 cash, 2nd $500 cash; also People's Choice $500 / Judge's Prize $500).

Hire RainReady inside ASI:One to scout live rain and flood risk for any city:
transparent risk score, next-12h rain chance and volume, first likely-wet hour,
driest departure window, and a do-now checklist scaled to the risk.

**Example prompt:** `Check rain and flood risk in Jakarta tonight`

## How it works

- Agent Chat Protocol (ACP 0.3.0): immediate `ChatAcknowledgement`, then a
  structured reply guarded by a 15-second `asyncio.wait_for` SLA.
- Real work on every hire: Open-Meteo geocoding + forecast (public, no key),
  parsed by a deterministic, dependency-free core (`core.py`).
- Bounded per-sender memory: follow-ups like "and tomorrow?" keep your city.
- Companion page (`index.html`) runs the same engine in the browser, no login.

## Run

```bash
pip install -r requirements.txt
export AGENT_SEED="$(python3 -c 'import secrets; print(secrets.token_hex(24))')"
# Keep this exact seed private and stable all week.
python3 agent.py            # prints agent1q... address + Agentverse profile
python3 agent.py --local-test "Check rain and flood risk in Jakarta tonight"
python3 tests/test_core.py
```

Then connect the Agent Inspector → Mailbox (Chat Protocol enabled), add the
profile README below on Agentverse, and verify the direct handle
`https://asi1.ai/ai/<handle>` replies in under 20 seconds.

## Agentverse profile README (paste)

> RainReady scouts live rain & flood risk for any city in seconds. Ask
> "Check rain and flood risk in Jakarta tonight" and get a transparent risk
> score, hourly rain chance/volume, the driest departure window, and a
> do-now checklist. Live Open-Meteo data on every hire — never canned.
> Built for Merry Shipmas 2026 (Fetch.ai · Get your agent hired).

## Proof checklist (Fetch.ai brief)

- [ ] Verified `agent1q...` address on Agentverse
- [ ] Working direct handle `https://asi1.ai/ai/<handle>`
- [ ] 1-line example prompt (above)
- [ ] Live public companion URL (this page, deployed)
- [ ] 2/2/1 peer feedback gate cleared in app.merryshipmas.com
