# Building an Automated Nifty and Bank Nifty Options Trading System With Zerodha and OpenAI

## Executive summary

This report evaluates whether it is **technically, economically, and operationally feasible** to build an automated system that trades **index options** (Nifty and Bank Nifty), executes orders via **Kite Connect**, and uses **OpenAI API calls** together with time-series + “news/context” data to generate signals—under a **small account size (₹10,000–₹20,000)** and **India-based regulatory constraints**.

It is **technically feasible** to build such a system end-to-end with robust engineering controls (data ingestion → features → signal generation → risk checks → execution → monitoring). Kite Connect supports REST endpoints for orders/portfolio/margins, WebSocket market data, and postbacks/webhooks for order updates. Rate limits and market data batching limits are well-defined. citeturn2view0turn9view0turn46view0turn20view0turn6view1turn6view2

It is **operationally constrained** by (a) **small capital**, (b) derivatives **contract sizes** and margin mechanics, (c) the absence of a **true broker sandbox**, and (d) **retail algo trading compliance** effective **Apr 1, 2026** for all brokers (your system must be designed to comply with the framework, especially around API orders being treated as “algo orders” and exchange/broker controls such as tagging/static IP/market-order restrictions that may apply). citeturn29view5turn30view0turn30view2turn40view1

It is **unlikely to be profitable** for most retail traders without a genuinely validated edge. A key “base rate” warning is that a large majority of individual derivatives traders in India have historically lost money (SEBI-reported patterns, widely summarized by major financial reporting). citeturn24news39  
That does not make profitability impossible, but it implies that any profitability expectation should be **conservative**, with strong emphasis on **risk limits, cost modeling, and out-of-sample validation**.

**Core design principle:** keep the LLM *advisory and constrained*, never “free-form controlling execution.” Use deterministic validators and risk gates, require structured JSON outputs, and make execution idempotent and auditable (order tags, immutable logs, replayable decisions). OpenAI’s “Structured Outputs” is specifically intended to enforce JSON schema conformance for reliable downstream automation. citeturn22search0turn22search4

**Unspecified assumptions (must be clarified by you):** account segment permissions, allowed automation per broker settings, whether you qualify under broker/exchange definitions as a “tech-savvy investor,” acceptable order frequency (OPS), whether you can procure a static IP, acceptable strategies (buy-only vs spreads), daily max loss tolerance, and whether you will use licensed market/news feeds vs public website data (which may have terms restrictions). citeturn30view2turn38view0turn39view0

## Feasibility and constraints

### Market structure constraints that directly affect design

**Contract size and account size.** With ₹10k–₹20k, you are effectively limited to:
- **Buying options (debit trades)** where worst-case loss ≈ premium paid (plus fees/slippage), or
- **Defined-risk spreads** *only if* margins fit—which must be checked dynamically via the margin APIs pre-trade. Kite Connect exposes order-wise and basket margin calculators for this purpose. citeturn20view0

**Recent lot size revisions matter.** Index derivative lot sizes were revised effective late 2025/early 2026; e.g., Nifty and Bank Nifty lots in the period relevant to this question changed (example: Nifty 65, Bank Nifty 30). citeturn11view0  
Your system must ingest lot sizes from the instrument master daily and not hardcode them. Kite’s instrument dump includes `lot_size` per contract. citeturn46view0

### Expiry day, product availability, and timing

**Expiry day (current exchange rules).** NSE’s contract specifications indicate index derivatives expiry is **Tuesday of the expiry period**, moving to the **previous trading day** if Tuesday is a trading holiday. citeturn13view0turn29view0  
This explains why Nifty contracts can show a Monday expiry when Tuesday (e.g., Holi) is a holiday. citeturn14search0turn13view0

**Weekly vs monthly availability.** NSE’s contract specifications indicate **Nifty 50 options have weekly contracts**, while other indices such as Nifty Bank are shown with **monthly expiries** under the “trading cycle” rules (and exchange circulars have modified expiry conventions over time). citeturn13view0turn29view0  
Implication: “Bank Nifty weekly scalping” assumptions may no longer hold; you must build strategy logic that uses whatever expiries exist at run-time (pulled from instrument master). citeturn46view0turn13view0

**Trading hours.** NSE lists equity derivatives normal market as **09:15–15:30**, with a trade modification end time later. citeturn32view0  
Your automation must strictly respect trading session boundaries and broker auto-square-off cutoffs for intraday products. citeturn41search0turn40view0

### Regulatory feasibility for “API-driven retail algo” in India

A pivotal feasibility point is that **API order flow is treated as algo order flow** under exchange framework clarifications, with operational requirements such as tagging and (for “tech-savvy investor using API”) static IP requirements. citeturn30view2turn29view6  
Additionally, SEBI’s timeline indicates the framework becomes applicable for all brokers by **Apr 1, 2026**. citeturn29view5

Practical implications for system behavior (design constraints):
- Prefer **limit/trigger-based** orders (not blind “market orders”) if exchange/broker rules restrict market orders for algo flows. citeturn30view2turn3view0
- Maintain **order tagging** and auditing to align with traceability requirements. citeturn30view2turn30view1
- Plan for **broker-side risk controls** (RMS) and potential order rejections, and treat them as expected states (not exceptions).

## Technical design and required components

### Architecture overview

Below is a reference architecture that keeps the LLM “inside the sandbox” (i.e., it cannot directly place orders without passing deterministic checks).

```mermaid
flowchart LR
  subgraph DataSources[Data sources]
    KITE_WS[Market data: WebSocket ticks]
    KITE_REST[Broker REST: quotes, margins, positions, orders]
    NSE_PUBLIC[Exchange public data: bhavcopy, FII/DII, VIX]
    NEWS[News/context feeds]
  end

  subgraph Ingestion[Ingestion & storage]
    STREAM[Tick normalizer]
    REF[Reference data loader]
    TSDB[(Time-series store)]
    FEAT[(Feature store)]
    DOCS[(News/doc store)]
  end

  subgraph Intelligence[Signal generation]
    TS_MODEL[Time-series / statistical models]
    LLM[LLM: summarise, classify regime, explain]
    POLICY[Strategy selector + constraints]
  end

  subgraph Controls[Risk & execution controls]
    RISK[Risk engine: limits, margin, exposure]
    VALID[Schema validation + sanity checks]
    EXEC[Order executor: idempotent place/modify/cancel]
  end

  subgraph Observability[Monitoring]
    OMS[Order updates: postbacks / websocket]
    LOG[(Immutable audit log)]
    ALERTS[Alerts: SMS/Email/Slack]
    DASH[Dashboard]
  end

  DataSources --> Ingestion
  KITE_WS --> STREAM --> TSDB
  KITE_REST --> REF --> FEAT
  NSE_PUBLIC --> REF
  NEWS --> DOCS

  TSDB --> TS_MODEL --> POLICY
  DOCS --> LLM --> POLICY
  POLICY --> VALID --> RISK --> EXEC --> OMS
  OMS --> LOG --> DASH
  OMS --> ALERTS
```

This separation is important because Kite Connect provides the mechanical tools to trade, but you must be resilient to missing data, throttling, partial fills, and regulatory constraints. citeturn2view0turn46view0turn6view2turn20view0

### Core components you must implement

**Market data subsystem**
- WebSocket subscriber for required instruments; Kite’s WebSocket supports multiple “modes” and provides order updates; there are instrument subscription and connection limits. citeturn6view1turn46view0
- Fallback REST polling for OHLC/LTP snapshots (but note separate rate limits for quote endpoints). citeturn2view0turn46view0

**Instrument master & contract resolver**
- Daily download of `instruments` gzipped CSV; store by `(exchange, tradingsymbol)` rather than token because tokens may be reused after expiry. citeturn46view0
- Resolver that, given “NIFTY next expiry ATM call,” finds the exact tradingsymbols, lot size, tick size, strike spacing, etc. citeturn46view0turn13view0

**Signal layer**
- A deterministic time-series pipeline (technical indicators, volatility estimators, regime classifiers).
- An LLM pipeline used for: news summarization, event classification, translating narrative into structured “risk flags.” Prefer Structured Outputs so the LLM must emit schema-valid JSON for downstream evaluation. citeturn22search0turn22search4

**Risk and portfolio layer**
- Real-time available margin, open positions, and pending orders from portfolio endpoints. citeturn19view0turn9view0
- Pre-trade margin simulation for candidate orders and spreads via `/margins/orders` or `/margins/basket`. citeturn20view0

**Execution layer**
- Idempotent “intent → order” translation, using order tags, strict symbol validation, and safe price logic.
- Order updates and reconciliation using postbacks/webhooks and/or WebSocket order updates. citeturn6view2turn6view1

**Audit, monitoring, and incident handling**
- Immutable event log (inputs, features, model outputs, decisions, risk checks, orders, broker responses).
- Alerts for throttling, unexpected rejects, drift, and P&L/margin thresholds.

## Data sources and model inputs and outputs

### Data sources prioritized for this use case

The goal is to source each feature from the most reliable place with acceptable latency and clear usage rights.

**Important legal/data-usage nuance:** the NSE **Option Chain** page explicitly warns against aggregating/copying site information and states IV is computed for reference only, using fixed intervals and parameters; it also mentions a fixed interest rate assumption (10%) for IV computation on the site. citeturn38view0turn38view1  
For production systems, prefer licensed exchange data (NSE Data & Analytics / authorized vendors) or broker-provided market data rather than scraping public webpages. citeturn39view0turn38view0

### Comparison table of candidate data feeds

| Data type | Suggested source | Access method | Update cadence | Notes / pitfalls |
|---|---|---|---|---|
| Tradable instruments (symbols, strikes, expiries, lot sizes) | Kite instruments master | `/instruments` CSV dump | Daily | Dump is generated once per day; tokens may be reused after expiry; store by `(exchange, tradingsymbol)` not token. citeturn46view0 |
| Live prices, OHLC, depth, OI | Kite market quotes | `/quote`, `/quote/ohlc`, `/quote/ltp` | On demand | `/quote` supports up to 500 instruments and includes depth & OI; `/ohlc` & `/ltp` up to 1000. citeturn46view0turn2view0 |
| Tick-level streaming | Kite WebSocket | WebSocket | Real-time | Subscription/connection scaling constraints apply; design batching and minimize instrument universe. citeturn6view1turn46view0 |
| Historical candles (underlyings & options you subscribed to) | Kite historical | `/instruments/historical/:token/:interval` (per docs) | Batch | Rate-limited differently than quotes; options backtests require careful token handling and long-term storage. citeturn2view0turn7view0 |
| Option chain IV/OI view (reference) | NSE Option Chain | Website | Near real-time | IV is “reference only” & computed at fixed intervals; NSE site restricts aggregation/copying; avoid scraping for production. citeturn38view0turn38view1 |
| India VIX (volatility index) | NSE India VIX | NSE reports + methodology | Daily/intraday (depending on feed) | Methodology uses NIFTY options order book and reflects expected 30-day volatility. citeturn29view7turn15search6 |
| FII/DII flows | NSE FII/FPI & DII report | NSE reports (CSV download available) | Daily | Data is provisional; final FII/FPI data references NSDL/CDSL. citeturn33view0 |
| FPI flows (final / detailed) | entity["organization","National Securities Depository Limited","indian securities depository"] and entity["organization","Central Depository Services Limited","indian securities depository"] | Depository reports | Daily/periodic | Use for confirmation / research; align definitions with NSE provisional series. citeturn33view0turn15search1 |
| Licensed exchange real-time feeds | entity["company","NSE Data & Analytics Limited","nse market data vendor"] | Dedicated leased line / vendor | Real-time | Official real-time products, depth levels, and tariffs exist; likely overkill for ₹10k–₹20k account, but relevant for scale. citeturn39view0 |
| News/context | Official circulars + licensed news APIs | RSS/API | Minutes-hours | Treat as “risk flags,” not predictive alpha; ensure rights to redistribute/store. citeturn38view0turn39view0 |

### Model inputs/outputs specification

A practical approach is to treat the system as a **state machine** where LLM output is *one* structured input to a deterministic selector.

**Recommended model input (features):**
- Time: timestamp, session (pre-open/normal), “days to expiry”
- Underlying: spot, returns, realized vol (RV), intraday trend metrics, gap metrics
- Options: ATM IV estimate, skew proxy, OI concentration, OI change, bid-ask spread, liquidity metrics
- Market context: India VIX level and delta, FII/DII net flow, holiday/expiry anomalies
- News flags: macro event today (RBI policy, CPI/WPI, budget), geopolitical shock flag (binary), “high-impact window” confidence score

**Recommended model output (strict schema):**
- `trade_intent`: {NONE | ENTER | EXIT | MODIFY}
- `strategy_family`: {LONG_CALL, LONG_PUT, DEBIT_SPREAD, STRADDLE, STRANGLE, HEDGE_ONLY}
- `legs`: array of `{symbol, side, qty_lots, limit_price, trigger_price(optional), order_type}`
- `risk`: `{max_loss_inr, stop_logic, time_stop, max_slippage_bps}`
- `rationale`: short text (stored for audit; never used as executable code)
- `confidence`: numeric plus calibration bucket

For reliability, require schema validation using OpenAI Structured Outputs so the model cannot emit arbitrary text where the executor expects JSON. citeturn22search0turn22search4

## Strategy selection suitable for small margin

### Practical realities with ₹10k–₹20k

With small capital, the system must assume **limited capacity**:
- You may only be able to trade **1 lot** of certain contracts depending on premium.
- Option buying is **theta-negative**; you need tight selectivity and limited trade frequency.
- Defined-risk spreads can reduce theta cost, but **margin may still exceed expectations** unless the broker/exchange recognizes the hedge benefit; always pre-check with `/margins/basket`. citeturn20view0turn46view0

### Candidate strategy comparison

| Strategy | Typical use | Margin profile | Worst-case loss | Complexity | Fit for ₹10k–₹20k |
|---|---|---|---|---|---|
| Long Call / Long Put (near ATM) | Directional | Premium only | Premium paid | Low | Often feasible; high theta risk |
| Long OTM option (“lottery”) | Breakout / tail hedge | Premium only (small) | Premium paid | Low | Feasible but low hit-rate; needs strict rules |
| Long Straddle / Strangle | Volatility expansion | 2× premium | Premium sum | Medium | Often too expensive vs capital; risk of decay |
| Debit spread (bull call / bear put) | Directional with capped loss | Premium + possible margin add-ons; must verify | Net debit (theoretical) | Medium | Potentially feasible, but margin may still be >₹20k; must gate via `/margins/basket` citeturn20view0 |
| Credit spreads / iron condor | Range / mean reversion | Margin heavy (short legs) | Defined but usually large | Medium-high | Usually infeasible for small capital |
| Calendar spreads | Vol + term structure | Requires short leg margin | Potentially large | High | Generally not fit with small margin + new retail algo controls |

### Strategy selection logic recommended for automation

A robust automated system typically does *not* let an LLM invent strategies. Instead:
- Maintain a **small strategy library** (2–4 strategies).
- Use deterministic regime classification:
  - **Trend regime** → long option or debit spread
  - **Volatility spike** → avoid new long premium unless you have edge; consider “no-trade”
  - **Event day (expiry/holiday/RBI)** → reduced size, harder stops, or no-trade
- Let the LLM only: (a) summarize context into flags, (b) propose which pre-approved strategy to apply, (c) provide auditable rationale.

This is especially important because exchange/broker compliance frameworks treat API orders as algo orders and may restrict certain order types or behaviors; predictable behavior is safer. citeturn30view2turn29view5turn3view0

### Risk management checklist for small accounts

Because losses compound quickly at this account size, risk must be explicit and mechanized:
- **Per-trade risk budget:** cap total premium-at-risk (e.g., 5–10% of account) and disallow adding to losing trades.
- **Daily loss limit:** if breached, hard-disable further entries for the day.
- **Liquidity filters:** minimum volume/OI, maximum bid-ask spread, avoid illiquid far strikes.
- **Time stop:** exit long premium trades before rapid theta windows (late day or deep into expiry) unless the strategy is explicitly designed for that.
- **Margin guardrails:** always compute worst-case and available cash before sending orders using `/user/margins` + `/margins/orders` or `/margins/basket`. citeturn9view0turn20view0

## Backtesting, paper testing, and live rollout

### Backtesting approach that is realistic for options

Options backtesting is **data-hungry**:
- You need synchronized underlying + option prices, OI, and ideally bid/ask to model slippage.
- You must handle strike listings that change, expiries that roll, and tokens that may be reused after expiry (hence reliance on your stored contract identifiers). citeturn46view0turn7view0

Recommended method:
- Start with **event-driven backtesting** (bar-based, e.g., 1-min or 5-min) using stored ticks converted into candles.
- Use **walk-forward** evaluation: train/optimize on a window, test on the next window.
- Include: brokerage/fees (use `/charges/orders` where feasible), realistic spreads, and partial fill logic. citeturn20view0turn46view0

### Live testing and “sandbox” constraints

A key constraint: **no official API sandbox** is provided. citeturn40view1  
Therefore:
- Build an internal **paper broker** module that simulates order states.
- Use Zerodha’s official mock-response repository for integration/unit tests of response handling. citeturn42view0
- Then do “penny testing” in production with minimal size (subject to lot constraints), focusing on correctness of lifecycle handling (place → partial fill → cancel/replace → exit).

### Rollout stages

Stage recommendations:
- Stage A: market data + feature logging only (no orders)
- Stage B: signals generated and stored; “shadow trading” (no execution)
- Stage C: execute only exits / hedges (risk reducing)
- Stage D: single-strategy live, strict caps
- Stage E: multi-strategy, with full monitoring and incident playbooks

## Order execution via Kite Connect

### API capabilities that matter most

Kite Connect provides:
- **Session/auth:** login flow and access token generation; access tokens expire (notably around next day cutoffs). citeturn9view0
- **Quotes & instruments:** instrument master CSV; quote endpoints with depth and OI; and explicit per-request instrument limits. citeturn46view0
- **Orders:** place/modify/cancel and order types such as LIMIT/MARKET/SL/SL-M with varieties (regular/amo/etc.). citeturn3view0
- **Portfolio:** positions endpoints for derivatives state. citeturn19view0
- **Margins:** order-wise and basket margins, plus charges computation. citeturn20view0
- **Streaming + order updates:** WebSocket + postbacks/webhooks. citeturn6view1turn6view2

### Rate limits and request shaping

Kite Connect documents explicit rate limits by endpoint category (quotes, historical, orders, other), plus order/day caps. citeturn2view0  
Execution design implications:
- Use WebSocket for realtime, not REST polling.
- Batch quote requests within `/quote` and `/quote/ohlc` limits. citeturn46view0
- Implement exponential backoff and idempotency keys at the “trade intent” layer even if the broker API is not natively idempotent.

### Product types and intraday cutoffs

Zerodha product types:
- MIS for intraday leverage (includes equity F&O) and auto-square-off if not closed by broker cutoffs. citeturn40view0turn41search0
- NRML for carry-forward derivatives positions. citeturn40view0

Auto-square-off for intraday positions exists (equity F&O at ~3:26 PM per Zerodha support/bulletins, subject to change). citeturn41search0turn41search2  
Your system must:
- stop entering new MIS trades well before the cutoff,
- prefer explicit exits (don’t rely on RMS), and
- treat potential RMS square-offs as a failure mode you must reconcile.

Cover Orders are explicitly described as **not available on F&O segments** in Zerodha support, so you should not assume you can enforce SL logic via CO for index options. citeturn41search11  
Instead, rely on SL/SL-M orders and explicit exit logic where permissible. citeturn3view0

### Required Kite Connect endpoints table

| Function | Kite endpoint(s) | Used for | Notes |
|---|---|---|---|
| Auth/session | `/session/token` + request token flow | Daily login → access token | Token expiry requirements must be handled operationally. citeturn9view0 |
| Instruments master | `/instruments`, `/instruments/:exchange` | Contract discovery | Prefer once/day download; tokens may be reused after expiry. citeturn46view0 |
| Quotes snapshots | `/quote`, `/quote/ohlc`, `/quote/ltp` | Option chain snapshots, liquidity filters | `/quote` up to 500 instruments; OHLC/LTP up to 1000. citeturn46view0 |
| Streaming data | WebSocket | Real-time ticks | Instrument & connection constraints apply. citeturn6view1turn46view0 |
| Orders | Orders endpoints (place/modify/cancel) | Execution | Use tags for audit; prefer limit/trigger where required. citeturn3view0turn30view2 |
| Positions | `/portfolio/positions` | Exposure, P&L, netting | Crucial for reconciliation. citeturn19view0 |
| Margins & charges | `/margins/orders`, `/margins/basket`, `/charges/orders` | Pre-trade feasibility + cost modeling | Mandatory gating for small accounts. citeturn20view0 |
| Order updates | Postbacks/webhooks + order update streams | State truth | Use for reconciliation and alerts. citeturn6view2turn6view1 |

## Compliance, security, monitoring, and failure modes

### India compliance and broker policy considerations

The strongest compliance driver is SEBI’s retail algo framework and exchange operational modalities:
- SEBI’s circular establishes the framework for safer retail algo participation. citeturn30view0turn30view1
- SEBI extended timelines and indicates the framework applies broadly to all brokers by **Apr 1, 2026**. citeturn29view5
- NSE FAQs clarify operational constraints such as static IP for tech-savvy API users, tagging expectations, API orders being treated as algo orders, and restrictions on market orders for algo flow. citeturn30view2turn29view6

**Design consequence:** treat compliance constraints as *requirements* in your system configuration:
- configurable order types allowed,
- OPS throttles,
- static IP / network design,
- audit retention policy,
- kill switch.

### Data licensing and website scraping risk

NSE’s Option Chain page includes explicit restrictions against aggregating/copying/duplicating content, and warns IV is for reference and dynamically computed at intervals. citeturn38view0turn38view1  
For production:
- rely on broker-provided market data (within broker terms), or
- procure licensed exchange data via NSE’s data products / authorized vendors. citeturn39view0

### Credential handling and operational security

Kite Connect security guidance emphasizes not exposing secrets client-side and includes signed checksum-based login flows. citeturn9view0turn6view2  
Minimum controls:
- Store API secrets and access tokens in a secrets manager (not in code, not in logs).
- Rotate credentials when staff changes or machines are compromised.
- Limit outbound network paths; pin DNS; monitor for abnormal order placement patterns.
- Use a dedicated execution host/IP where required by exchange/broker modalities. citeturn30view2turn29view6

For the LLM layer, use Structured Outputs and strict schema validation to prevent prompt injection or malformed JSON from reaching execution logic. citeturn22search0turn22search4

### Monitoring and alerts

At minimum, alert on:
- API throttling / rate-limit exceptions (quotes vs orders). citeturn2view0turn46view0
- Order rejects and RMS square-offs (especially near 15:26). citeturn41search0turn6view2
- Margin shortfall risk before entry and continuously during open positions. citeturn20view0turn19view0turn9view0
- Data feed gaps (WebSocket disconnects), stale instrument master, wrong expiry calendar.

### Failure modes to engineer for

Common high-impact failure modes in this system class include:
- **Stale or wrong contract selection** (wrong expiry/strike/lot size) → prevented by instrument-master resolution and checks. citeturn46view0turn13view0
- **LLM hallucination** (invented symbols/strategies) → prevented by schema validation + symbol whitelist.
- **Partial fills and leg risk** in spreads → mitigated by sequential execution rules and cancellation logic.
- **Exchange holiday/expiry shifts** causing behavior changes → mitigated by using the exchange holiday calendar and expiry rule. citeturn14search0turn13view0
- **No sandbox** leading to unsafe testing → mitigated by mocks + staged penny testing. citeturn40view1turn42view0

### Development effort, cost, and profitability likelihood

#### Estimated development effort (single experienced engineer)

| Phase | Scope | Typical effort |
|---|---|---|
| MVP execution + data | Kite auth, instruments master, quotes, single-strategy, risk caps, paper broker | ~3–5 weeks |
| Backtest + evaluation | Data capture, option chain storage, slippage model, walk-forward, dashboards | ~4–8 additional weeks |
| News/context + LLM | Ingestion, RAG store, structured outputs, policy gating, monitoring | ~2–4 additional weeks |
| Production hardening | Incident playbooks, kill-switches, audit trails, retries, security hardening | ~2–4 additional weeks |

This yields ~11–21 weeks total for a robust v1, depending on backtest data requirements (options data is usually the critical path).

#### Ongoing costs (order of magnitude)

- Kite Connect pricing has a “personal free” tier (orders/portfolio) and a paid plan for data; Zerodha support notes ₹500/month per API key for the paid plan including live + historical data. citeturn45search8turn45search0turn45search4turn45search6
- NSE licensed data products can be substantial (depending on depth/tick-by-tick; includes additional infrastructure such as leased lines) and usually do not make economic sense for a small personal account unless you are building a broader product. citeturn39view0
- OpenAI API costs depend heavily on call frequency and model choice; design to minimize calls (cache, summarize infrequently, avoid per-tick LLM use).

#### Likelihood of profitability (with explicit assumptions)

A disciplined estimate must acknowledge very high uncertainty. Under the assumptions that:
- you trade only liquid index options,
- you use strict caps on loss and frequency,
- you include full costs and slippage in backtests,
- you do not rely on scraping restricted data sources,
- and your system uses the LLM only as a constrained context classifier (not an unconstrained trader),

…the **probability of sustained profitability** for a retail trader remains **low** on base rates, because a large majority of individual derivatives traders have historically incurred losses in aggregate. citeturn24news39

A reasonable (but still speculative) belief distribution for a well-engineered retail system might look like:
- **0–6 months:** profitability unlikely; focus on correctness and capital preservation.
- **6–12 months:** modest chance of edge if the strategy is simple, low frequency, and validated; still most outcomes are flat-to-negative.
- **>12 months:** if and only if you can demonstrate stable out-of-sample performance and adaptivity without overfitting, probability improves, but still competing against sophisticated participants.

This is not a statement about what *you* will achieve; it is a caution that the system must be evaluated as an experiment with a strong possibility of negative returns.

## What you must provide

To turn this into an implementable build spec, you must specify (or decide):

**Account and permissions**
- Derivatives segment enabled? Index options enabled (NFO)?
- Kite Connect plan: **Personal (free orders/portfolio)** vs **paid data plan** for live/historical. citeturn45search8
- Whether you are permitted/comfortable to run automation under broker/exchange “retail algo” framework constraints (static IP, allowed order types, OPS thresholds, tagging). citeturn30view2turn29view5

**Credentials and technical setup**
- Kite Connect `api_key`, `api_secret`, redirect URL, and postback URL.
- Secure hosting environment (preferably with static IP if required).
- Where audit logs will be stored and for how long.

**Trading policy**
- Risk tolerance: max loss per trade (₹), max loss per day/week, max open positions, max lots.
- Allowed instruments: Nifty only vs Nifty+Bank Nifty; allowed expiries (weekly/monthly), min/max DTE.
- Allowed strategies (buy-only vs allow spreads; whether short legs are allowed at all).
- Trading hours and whether positions may be held overnight (NRML) or intraday only (MIS). citeturn40view0turn41search0

**Data policy**
- Which sources are permitted by terms/license (avoid scraping restricted pages for production). citeturn38view0turn39view0
- Whether you want to procure a paid news feed or limit to official announcements.

**LLM usage scope**
- Do you want the LLM to (a) summarize news only, (b) select among fixed strategies, (c) tune parameters within strict bounds?
- Required explainability and audit detail per trade.

## Sample prompt templates and safe execution pseudocode

### Prompt template for constrained signal generation (Structured Output)

```text
SYSTEM:
You are a trading signal generator for Indian index options. You must output JSON only.
You are not allowed to invent symbols. You must choose from the provided symbol universe.
If insufficient information exists, output trade_intent="NONE".

USER:
Context:
- Timestamp (IST): {timestamp}
- Underlying: {underlying_snapshot}
- Volatility: {vix_snapshot}
- Option chain features: {option_chain_features}
- Calendar: {expiry_calendar_flags}
- News summary (already curated): {news_digest}

Constraints:
- Allowed strategies: {allowed_strategies}
- Max premium at risk (INR): {max_risk_inr}
- Allowed order types: LIMIT, SL, SL-M
- Order must include: symbol, side, qty_lots, limit_price, optional trigger_price
- Output must match schema exactly.

Return JSON with:
{ ... schema fields ... }
```

Use Structured Outputs (JSON schema enforcement) to ensure the model cannot emit arbitrary text. citeturn22search0turn22search4

### Prompt template for execution review (LLM as “second checker,” not controller)

```text
SYSTEM:
You are a risk reviewer. You do NOT create trades. You only approve or reject the proposed trade JSON.
Output JSON only: { "approve": boolean, "reasons": [string], "required_changes": [string] }.

USER:
Proposed trade JSON:
{proposed_trade}

Account snapshot:
- Available cash: {cash}
- Margin requirements (precomputed): {margin_calc}
- Open positions: {positions}
- Open orders: {orders}
- Risk limits: {risk_limits}
```

### Safe execution pseudocode (state machine)

```pseudo
function main_loop():
  load_config()
  refresh_instruments_once_daily()
  while market_is_open():
    ticks = read_ticks()
    update_features(ticks)

    if time_to_evaluate():
      account = kite.get_margins_positions_orders()
      candidate_symbols = build_symbol_universe(instruments, expiry_rules)

      signal = llm_generate_signal_strict_json(features, news_flags, candidate_symbols, constraints)
      if signal.trade_intent != "ENTER":
        continue

      # Deterministic validation layer (must pass)
      assert signal.strategy_family in allowed_strategies
      assert all legs symbols in candidate_symbols
      assert all leg qty_lots * lot_size within limits
      assert order_types allowed (no MARKET if disallowed by policy)
      assert limit prices within price bands / sanity

      # Margin gating (must pass)
      margin = kite.margins_basket_or_orders(signal.legs)
      if margin.total_required > account.available_margin:
        reject("insufficient margin")
        continue

      # Risk gating (must pass)
      if signal.risk.max_loss_inr > config.max_loss_per_trade:
        reject("risk too high")
        continue
      if account.daily_drawdown > config.daily_stop:
        disable_trading_for_day()
        continue

      # Execution (idempotent)
      trade_id = create_trade_id(signal, timestamp)
      if trade_already_executed(trade_id):
        continue

      place_legs_sequentially_with_reconciliation(signal.legs, trade_id)

    reconcile_orders_positions_via_postbacks_and_polling()
    if anomalies_detected():
      trigger_kill_switch_and_alert()
```

This structure aligns with Kite API realities (quotes batching, explicit margin calculators, postbacks for order truth) and with retail algo controls (predictable, auditable flows). citeturn46view0turn20view0turn6view2turn30view2