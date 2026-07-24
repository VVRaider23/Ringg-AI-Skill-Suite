# RinggAI Platform Reference (verified facts only)

> **CANONICAL SOURCE.** This file (`platform/ringg-platform-reference.md`) is the
> master. The two skill copies
> (`skills/ringg-flow-generator/references/platform-reference.md` and
> `skills/ringg-eval-generator/references/platform-reference.md`) are **byte-for-byte
> mirrors** — after editing the master, re-sync with:
> `cp platform/ringg-platform-reference.md skills/ringg-flow-generator/references/platform-reference.md && cp platform/ringg-platform-reference.md skills/ringg-eval-generator/references/platform-reference.md`
> Verify with `md5` that all three match. Never edit a skill copy directly.
>
> **This file is the single source of truth for both skills.** If a fact is not
> in here with a source tag, the skills must NOT use it. Do not add anything from
> general knowledge of other voice platforms (Retell / Vapi / Bland are **not**
> evidence). Unverified items live in `TO_VERIFY.md`, never here.
>
> **Source tags:** `[docs]` = docs.ringg.ai · `[loom-1]` / `[loom-2]` = walkthrough
> videos · `[dashboard]` = observed live in the builder during the Day-1 audit.
> Every line below is tagged. Re-verify `[loom-*]` items while watching the full
> videos; promote `TO_VERIFY.md` findings in here with a `[dashboard]` tag.

Last verified: **Day-1 audit (2026-07-21)** + **live build & validation
(2026-07-22/23)** — Multi Prompt node palette, Start/Agent/Speak/Router/Action
configs, on-call tool model, variable-rendering + routing rules, Call settings, and
the web-call test form all confirmed `[dashboard]` by building and publishing a
working agent (see §3, §6, §6b, §9). Owner: VV.

---

## 1. Agent types

- `agent_type` enum: `inbound`, `outbound`, `outbound_inbound`. `[docs]`
- The Create-Agent API produces a **single prompt-based flow** agent.
  Workflow-type (multi-agent) agents are a **separate, dashboard-side
  construct** — not created through that API. `[docs]`
- For outbound agents, `callee_name` and `mobile_number` are auto-included
  variables. `[docs]`

## 2. Single-prompt agent anatomy

A single-prompt assistant is composed of these fields (with API char limits): `[docs]`

| Field (API name) | UI label | Char limit |
|---|---|---|
| `agent_name` | Agent name | 100 |
| `intro_message` | First Message | 500 |
| `introduction_and_objective` | Objective | 2000 |
| `response_guidelines` | Response Guidelines | 3000 |
| `task` | Task | 1500 |
| `faq` | FAQs | 5000 |
| `sample_conversations` | Sample Conversations | 5000 |

- First Message has an **Interruptible** toggle. `[loom-1]`
- Loom-1 additionally shows **Guardrails** and **FAQs** sections and a set of
  templates, including a **cart-recovery template**. `[loom-1]`

## 3. Workflows (multi-agent) = "Multi Prompt" — CONFIRMED `[dashboard]`

- In the UI, the multi-agent workflow builder is created via **Create Assistant →
  "Multi Prompt"** ("Create from scratch, for complex workflows"). Single-agent is
  **"Single Prompt"**. The workflow editor URL carries `?orchestration=multi`. `[dashboard]`
- The builder is a **node canvas** starting from a **Start** node; each node has a
  `+` to add the next node (that connection is the transition/edge). `[dashboard]`
- **Node palette (verbatim, from the add-node menu):** `[dashboard]`
  | Node | Description in UI |
  |---|---|
  | **Agent** | Free-form conversation |
  | **Speak** | Send a scripted message |
  | **Router** | Ask the caller or branch on data |
  | **Action** | Call an API or knowledge base |
  | **Keypad Menu** | Press a key to choose a branch (DTMF) |
  | **Collect** | Capture a value from the caller |
  | **Widget** | Show a widget to the caller (8th type, observed in the build-session sweep 2026-07-22) |
  | **End** | Finish the call |
  > Naming maps: our old "conversation node" = **Agent**; "extract node" =
  > **Collect**; branching = **Router**; per-node API call = **Action**;
  > terminal = **End**. Use these real names in all outputs.
- **Agent node config panel:** Prompt · Voice · Context strategy · Knowledge base ·
  **On-call tools** · End call. Node shows `KB: n · Tools: n` chips. `[dashboard]`
- **Speak node config:** per-node **Language** selector, a **Phrase** text area
  (supports multiple messages), an **Interruptible** toggle; note in UI: "This line
  is spoken to the caller exactly as written. Use `@` to insert custom variables or
  pre-call API outputs." `[dashboard]`
- **Router node — two sub-types** `[dashboard]`:
  - **LLM Router** — "Ask the caller, decide on reply" (LLM chooses a branch from
    the conversation; semantic).
  - **Logic Router** — "Branch on existing data" (deterministic branch on
    variables / prior outputs).
  - Each Router has a **CONDITIONS** list (add via `+`) and an explicit
    **FALLBACK → "When nothing matches → Pick a node"** — this is the default/
    fallback edge. Every branch point therefore has a native default.
  - Constraint: the **Start node cannot open directly into an LLM Router** — it
    must go into a **Logic Router or an Agent** first.
  - Exact condition-authoring form (NL vs expression vs variable-comparison) still
    to capture (open the `+` add-condition dialog).
- **Workflow-level settings panel (right side):** Voice · Attach number · Custom
  variables · Knowledge base · **Custom analysis** · Keywords boosting · Call
  (settings) · Events subscription · **Pre-call tools** · Embed & widgets ·
  **Post-call tools**. `[dashboard]`
- **Test agent** button exists on workflow agents (answers "can workflows be
  test-called": **yes**). `[dashboard]`
  - **Web-call test form** shows an input for each **custom variable**
    (`callee_name`, `cart_id`, `cart_value`, …) but **no `mobile_number` field**.
    So failure triggers keyed off the phone (e.g. a 500 on a specific number)
    **cannot be injected from the test UI** — force them **mock-side** instead
    (temporarily hard-return the error, restart the mock, run, then revert). Leaving
    a field blank makes the agent fetch it (pre-call API) or ask for it. `[dashboard]`
  - **The web-call widget does not reset between calls in one page load** (2nd call
    hangs on "Reasoning…") → **reload the page before each web call**. `[dashboard]`
- Publish model: edits sit as **Draft** with a "This workflow has not yet been
  published" banner → **Discard changes** / **Publish**. `[dashboard]`
- **Node ordering constraints (from UI tooltips) — CONFIRMED `[dashboard]`:**
  - Start must open with a **Speak or Agent** node (also a Logic Router is allowed;
    an **LLM Router cannot** directly follow Start).
  - Start **cannot** open with a **Keypad Menu** or **Collect** node.
  - Start **cannot** transition **directly to End** (need ≥1 node between).
  - **After an Agent node, only a Router or End are legal next steps** (Speak /
    Action / Collect are greyed). **Consequence for flow design:** any API a
    conversational agent must call becomes an **on-call tool ON that Agent node**
    (not a following Action node), and the agent's **closing line is baked into its
    prompt** (you cannot append a Speak node after it). Verified live 2026-07-22.
    `[dashboard]`
  - All 7 node types are available on this plan; greyed items in the add-node menu
    are **position-gated, not plan-gated**.
- Still to confirm (field-level): the Router `+ add condition` form (NL vs
  expression), Action node API config fields, Collect variable schema/re-ask,
  whether a Transfer-to-human node exists (not seen in the palette). See
  `TO_VERIFY.md` items 3, 4, 5, 7.
- Contact-list APIs remain "hidden until Workflows is live" → build via
  **dashboard**; expect **no public API** for flow creation. `[docs]`

## 4. Languages

- Supported locale enum: `en-US`, `en-IN`, `hi-IN`, `ta-IN`, `te-IN`, `bn-IN`,
  `mr-IN`, `kn-IN`, `ka-IN`. `[docs]`
- The selected voice must support the chosen language; a
  `VOICE_LANGUAGE_MISMATCH` error exists. `[docs]`

## 5. Variables

- Syntax in prompts: `@{{variable_name}}`. `[docs]`
- Variable names **must exactly match CSV column names** used in campaigns. `[docs]`
- `callee_name` and `mobile_number` are auto-included for outbound. `[docs]`

## 6. Tools / APIs

- Single-prompt agents: tools configured at **assistant level** in three phases:
  **pre-call**, **on-call**, **post-call** APIs, each with dynamic inputs. `[loom-2]`
- **Workflow (Multi Prompt) tool model — CONFIRMED `[dashboard]`:**
  - **Pre-call tools** and **Post-call tools** attach at the **workflow level**
    (right settings panel).
  - **On-call tools attach per Agent node** (Agent node config panel → "On-call
    tools"; node shows a `Tools: n` chip).
  - A standalone **Action** node ("Call an API or knowledge base") can also invoke
    an API inline as its own step. So an API call can be either an on-call tool on
    an Agent node OR a dedicated Action node.
  - **API config fields (On-call API / Action node) — CONFIRMED `[dashboard]`:**
    `Name` · method dropdown (GET/POST/…) · `api_url` · tabs **Headers / Path /
    Query / Body / Response / Settings**. Headers/Path/Query/Body are key-value
    (Add Row); Body content-type `application/json` (Pretty/Editor). **Response is
    transformed with `jq`** ("type `.` to browse keys") to map response fields to
    outputs. **Settings → Timeout (seconds), default 10.** Buttons: Examples,
    **Test API**, **Add to assistant**. `@` inserts variables into field values.
  - **Query param types (Add Row dropdown):** Static Query · Variable Query · JQ
    Query. Use **Variable Query** to bind a param to a variable. `[dashboard]`
  - **Response tab:** after Test API, tick the checkbox next to each response field
    to capture it. **Gotcha (verified live 2026-07-22):** the tick stores the value
    under an **extracted var named after the ACTION** (e.g. `get_rx_status`), NOT
    into a same-named custom variable. Two consequences:
    - **For Logic Routers:** with an **empty jq** the extracted var is the **whole
      JSON object**, so `== true/false` comparisons never match and every branch
      falls to Fallback (silent mis-route). **Reduce to a scalar via jq** (e.g.
      `.rx_on_file | tostring` → `"true"`), then compare. `[dashboard]`
    - **For prompts (spoken values):** a `@{{cart_value}}` **custom-variable** chip
      renders **EMPTY** — the value lives under the API-output namespace, so you must
      insert the **API-output chip** instead (see §6b). `[dashboard]`
  - **CRITICAL — API param variable picker is limited `[dashboard]`:** in a
    pre-call / on-call API Query/Body/Path variable dropdown you can ONLY select
    `custom_args.*` (campaign vars: `callee_name`, `mobile_number`) and
    `call_data.*` (system call fields). **Runtime-extracted variables (e.g.
    `cart_id`, `cart_value` captured from a pre-call response) do NOT appear in the
    API param picker** — but they DO work inside node *prompts* via `@`. Design
    rule: **key on-call API calls off `mobile_number`**, not chained cart_id. (Our
    mock endpoints were re-keyed to accept `phone`=mobile_number for this reason.)

## Build-session UI details (from live node-building 2026-07-22) `[dashboard]`

- **Add-node menu full list:** Agent, Speak, Router (→ LLM Router / Logic Router),
  Action, Keypad Menu, Collect, **Widget** ("show a widget to the caller"), End.
- **Agent node fields** (not a single prompt box): **Objective**, **Response
  Guidelines**, **Conversation flow**, **FAQs** — plus Voice, Context strategy,
  Knowledge base, On-call tools, End call. The **entry** Agent (first after Start)
  additionally shows an **Intro Message** field; downstream agents were observed
  **without** it (their opening line goes in Conversation flow / Objective). So a
  flow's greeting belongs on the entry agent's Intro Message. Variables inserted via
  `@` render as chips — `{}` custom-var vs `</>` API-output (see §6b). `[dashboard]`
- **LLM Router:** CONDITIONS list (natural language, "When the caller…") +
  EXTRACT VARIABLES; each condition becomes a branch you connect to a target node
  on the canvas.
- **Logic Router:** CONDITIONS (variable + operator + value) + explicit FALLBACK
  ("when nothing matches → pick a node", existing nodes only).
- **Action node** has two outputs on the canvas: **On success** / **On failure**;
  clicking it opens the On-Call API form.
- Router/branch connection: set condition(s), then connect each branch to its
  target via the node's `+`/handle on the canvas (creates or links a node).

## 6b. Variable rendering rule — buildability-critical `[dashboard]`

The `@` picker inside a node prompt / Speak phrase exposes **three distinct value
namespaces, and they are NOT interchangeable:**

- **`{}` CUSTOM VARIABLE chip** — holds only what the caller/campaign passes in
  (`custom_args.*` such as `callee_name`, `mobile_number`) or what a Collect node
  writes. A ticked API Response field does **NOT** populate a same-named custom var,
  so a `{}` chip for it renders **empty** at runtime.
- **`</>` PRE-CALL API OUTPUT chip** — references a **workflow-level pre-call tool's**
  response field, listed under **"PRE-CALL API SETTINGS"** (e.g. `Get Cart ·
  cart_value`), reached by drilling the `>` next to the pre-call API name. This is the
  namespace the spoken `cart_value` / `abandon_stage` values live in.
- **`</>` ACTION API OUTPUT chip** — references an inline **Action node's** response
  field, listed under **"ACTION API SETTINGS"** (e.g. `Get Order Status ·
  already_purchased`), reached the same way off the Action's name. This is the
  namespace a Logic Router reads for a deterministic gate (SC-026).

**Rule: any value the agent must SPEAK that originates from an API must be inserted
as the `</>` API-output chip, never the `{}` custom-var chip.** This was the root
cause of the live "the amount shown in your cart" bug — the fix was deleting the
`{}` Cart Value chip and inserting the `</>` Get Cart · cart_value chip; the agent
then spoke "four hundred ninety rupees" in both English and Hindi. The **Logic
Router** picker is richer than the API-param picker — it exposes custom vars +
extracted vars + pre-call outputs + a Custom Formula — but the **spoken-value rule
above still governs prompts.** `[dashboard]`

## 7. Custom Analysis (post-call extraction)

- Post-call structured extraction with **typed fields** (example seen: Boolean
  `order_placed`), a custom extraction prompt, and a **Test Analysis** button. `[docs][loom-2]`
- **Custom analysis is available at the workflow level** for Multi Prompt agents
  (right settings panel → "Custom analysis"). `[dashboard]`
- **Confirmed available types:** String, Number, Boolean `[dashboard]`; datetime `[loom-2]`.
- **Default dispositions (auto-provided on every call):** key points, a short call
  summary, and action items — in addition to your custom fields. `[loom-2]`
- Analysis fields export via History download with `include_analysis=true`. `[docs]`

## 8. Inbound continuation

- Enabling inbound lets customers **call back and resume**; cited as driving
  ~30-40% inbound per campaign. `[loom-2]`
- How an inbound call-back **enters a workflow** (same start node vs dedicated
  entry) is NOT verified for workflow agents. See `TO_VERIFY.md` item 12. `[loom-2]`

## 9. Call settings

Available settings include: `[docs]`

- max call duration
- inactivity duration
- timezone
- noise filtering
- voicemail detection
- leave-voicemail
- retry-on-voicemail
- silence-during-intro
- silence-while-speaking
- background audio
- graceful-exit warning

**`[dashboard]` (verified 2026-07-23):** in a Multi-Prompt assistant these live in
the right-panel **Call** section. **Inactivity Duration** is a dropdown
(**selectable 15-45s**; the platform default of **10s** fires the "Are you still
there?" nudge too eagerly — it can splice into the agent's own turn when the caller
takes a beat). **Set 15-20s** for considered-purchase flows; beyond ~25-30s feels
like dead air on a real phone call. Same panel also holds **Maximum Call Duration**,
**Timezone**, **Noise Filtering**, **Voicemail detection**, **Retry call**, and
**Interruption sensitivity** (Sensitive = agent yields as soon as the caller
speaks). This section is **assistant-level**, reached from the assistant page — NOT
the workspace gear (that opens Members / Billing).

## 10. Knowledge Base

- Limits: 2 MB per file, 5 MB total, ≤10 files, ≤20 URLs per request; attached
  per assistant. `[docs]`
- Two KB kinds: **non-deterministic** = unstructured (PDFs); **deterministic** =
  structured (Excel/spreadsheets). Uploaded in the KB tab, then used in an
  assistant. `[loom-1]`
- **`[dashboard]` (2026-07-23):** Create KB = Name (saved `lowercase_underscores`) +
  tabs **Upload files** / **Add URLs**; accepts **CSV / TSV / PDF, max 20MB/file**;
  UI advises **structured CSV** ("helps the AI find and match answers faster than
  unstructured text"). **Discrepancy:** dashboard says **20MB/file**; `[docs]` above
  says 2MB/file, 5MB total — trust the live 20MB for build planning, flag docs as
  stale. API: `/kb/create`, `/kb/edit`, `/kb/delete` (§12).
- **Not needed for the pharma MVP** (all P0 passed with 0 KBs). Any pharma KB must be
  **logistics/policy only, never clinical** (a clinical KB would undercut the
  medical-advice refusal, SC-013).

## 11. Campaigns

- CSV upload with variable mapping and scheduling. `[docs]`
- Large-campaign beta path for 5k+ rows. `[docs]`

## 12. API surface (enumerated from `docs.ringg.ai/llms.txt`, 2026-07-23) `[docs]`

- Base URL: `https://prod-api.ringg.ai/ca/api/v0`; auth header `X-API-KEY` (the
  **workspace** key, from Settings → API Key; copy / reveal / **Regenerate**). `[docs][dashboard]`
- **CRITICAL — no multi-prompt creation via API.** The only assistant-creation
  endpoint is **`POST /assistant`**, which the docs state creates **"a single
  prompt-based flow."** There is **NO** endpoint for workflows / nodes / routers /
  tool-wiring — **multi-prompt (Multi Prompt) design is dashboard-only.** This
  confirms (not just infers) the manual-build constraint. `[docs]`
- **Full enumerated endpoint map** `[docs]`:
  | Category | Endpoints |
  |---|---|
  | Assistants | `POST /assistant` (single-prompt only), `PUT /assistant`, `GET /assistant/{id}`, `GET /assistants`, `GET /assistant/voices` |
  | Calling | `POST /calls/individual`, `/calls/individual-v2` (one outbound call; needs `from_number_id` or `from_number`) |
  | Campaigns | `/campaigns`, `POST /campaigns/start`, `/campaigns/start-v2` (managed number-pool rotation + spam-skip), `/campaigns/{id}/upload`, `/campaigns/large/upload`, `/campaigns/large/status`, `/campaigns/large/calls`, `/campaigns/large/balance` |
  | History | `/history/calls`, `/history/calls/{id}`, `/history/download` (with `include_analysis`) |
  | Analytics | `/analytics/classification`, `/analytics/drill-down`, `/analytics/duration`, `/analytics/numbers`, `/analytics/platform` |
  | Knowledge Base | `/kb`, `/kb/{id}`, `/kb/create`, `/kb/edit`, `/kb/delete` |
  | Numbers | `/numbers/workspace` |
  | Workspace | `/workspace`, `/workspace/info`, `/workspace/users`, `/workspace/api-key` |
  | Termination | `/terminate/agent/{id}`, `/terminate/calls`, `/terminate/campaign/{id}`, `/terminate/campaign-numbers`, `/terminate/numbers` |
- **Design consequence:** the flow is *built* once on the dashboard, but the whole
  **run / scale / monitor** loop is API-automatable (trigger calls, run campaigns,
  upload lists, pull history+analysis, manage KB/numbers, terminate). Skill A's R2
  `single_prompt` fallback maps directly to `POST /assistant` and is **API-deployable
  today**; the multi-prompt output waits on a future create endpoint (for which
  `flow.json` is already the payload).
- Webhooks: call status, recording, transcript, analysis events. `[docs]`
- **RinggLabs STT SDK is a SEPARATE product** (`pip install ringglabs`, v0.1.1 BETA,
  MIT, Python 3.10+; base `prod-api.ringg.ai`; keys `rk_live_...`): speech-to-text
  only (`transcribe()` REST + `stream()` WebSocket). It does **NOT** create agents or
  flows — not a workflow API. Evidence Ringg ships mature typed SDKs, nothing more. `[sdk]`

## 13. Company / market facts (for D0 + write-up framing only — not flow logic)

> These are **context**, never encoded into flow rules. Each carries a source
> and a directional label per Appendix B item 9.

- Ringg raised a **$5.5M Series A (Jan 2026), led by Arkam Ventures**, with
  Groww Founder Fund, Kunal Shah, Whitecap Ventures, Capital2B participating. `[press: YourStory / Entrackr, 2026]`
- Handles **~1.5M+ customer conversations/month**; **24,576 assistants** deployed
  in 2025. `[Ringg funding blog]`
- **~three-quarters (~77%) resolved end-to-end** without human intervention —
  directional, press-sourced (YourStory: "about three-quarters resolved
  end-to-end"); Ringg's own blog does not state a precise %. `[press: YourStory — directional]`
- Public **pricing: ~$0.06/min (enterprise, 100k+ min/mo) to ~$0.10/min
  (flexible), ~$0.08 all-in** per connected minute, bundling voice+LLM+telephony. `[Ringg pricing page — verify current]`
- **Roadmap (press-sourced):** YourStory's Jan-2026 funding coverage explicitly
  lists **"a marketplace for pre-built conversational workflows"** (and voice
  follow-up agents) among Ringg's planned launches; the funding blog separately
  frames "complex multi-step voice workflows … with less custom engineering." So the
  marketplace framing in this submission is **press-sourced, not merely inferred** —
  still directional (a stated plan, not a shipped feature). `[press: YourStory, Jan 2026 — directional]`

## 14. Dashboard sweep — monitoring & ops surfaces (live 2026-07-23) `[dashboard]`

Full left-nav IA (canonical): **Assistants** · MONITOR (**History, Campaigns,
Analytics, Evals, Alerts**) · INVENTORY (**Knowledge Base, Numbers, Integrations**) ·
LABS (**STT**) · Report a Bug · Settings. These are the "run & watch" half our two
skills' design/instrumentation feed into.

- **History → Call Analysis** (per call): tabs **Call Details / Client Analysis /
  Transcript**. Call Details shows Call Latency (+ "first utterance began at Ns"),
  Duration, Custom Variables (incl. system `Call Status Reason` e.g. `agent_hangup`),
  Call Origin (`API` for a webcall), Status, a call id, share-link + **download**.
  **Client Analysis** = where the flow's `custom_analysis_fields` land per call.
  **Recording is captured and playable + downloadable here even for web calls** →
  the earlier "no agent audio on web call" was a **live-widget-only** issue; the
  recording is fine and can be reviewed after the fact.
- **Campaigns:** columns Campaign/Status/Campaign Time/Total Calls; **Create = 2-step
  wizard** (1 Upload details: name + select assistant + **upload CSV calling list,
  max 20MB**; 2 Configure campaign — variable mapping/scheduling, not yet inspected →
  TO_VERIFY). **Manage Concurrency:** workspace-level split (tabs Campaigns / Workspace
  Concurrency; sliders API % vs Campaigns %; default "equally distributed"). CSV
  column names must match `@{{variable}}` names (§5).
- **Analytics:** date-filterable KPIs — Total calls, Calls Connected, Connectivity %,
  Avg Duration, **Total Cost**, Registered, Voicemail Detected, Workspace Numbers;
  Call Status Distribution donut (Completed/Failed); Calls by Day; Assistants In
  Action (per-agent call counts + connected). *Measured sample (16 web test calls):
  ₹120 total → ~₹7.5/call, ~₹10/connected call at ~68s avg ≈ ~$0.10/connected min,
  consistent with §13 pricing. NB: test-call "connectivity %" is a harness artifact,
  NOT a product KPI — do not present it as one.*
- **Alerts:** threshold alerting → notify on **Email / Slack / webhook** when a
  metric crosses a threshold. Create Alert = Name + Time config (check every N /
  for last M) + Metric Condition (metric + `is above` + value) + Agent filter +
  Notify-via. Whether **custom-analysis fields** are selectable as alert metrics (vs
  only built-in rates like disconnection/hangup) → TO_VERIFY. Skill A's
  `metrics_instrumentation` is the upstream source.
- **Numbers:** workspace numbers (live: a US +1 and an **India +91** Ringg number)
  with columns ID/Country/Number/Provider/Pool/Added/Used-By/Tags; **Number Pools**
  rotate calls + skip spam-flagged numbers. So a **real outbound campaign on an
  Indian number is feasible** (web calls were only a test harness).
- **Integrations** ("connect apps into your assistants") — **every stub in our flow
  maps to a native integration:** MESSAGING **Slack** (alerts), **WhatsApp Business**
  ("send approved templates or free-form replies **mid-call and post-call**") →
  **de-stubs** our `notify_whatsapp_rx` + the SC-007 "WhatsApp payment link" fallback
  + journey-map WhatsApp legs (subject to Meta/BSP approved-template setup);
  PRODUCTIVITY **Google Sheets** (data logging); SCHEDULING **Cal.com / Calendly /
  Google Calendar** → real backing for `schedule_callback`. So flow stubs are
  "buildable via native integration X (pending setup)", not hand-waved.
- **Evals (native):** "Monitor and improve the quality of your agents'
  interactions." Post-hoc **production monitoring** on real traffic (Select agent +
  date range + Configure). **Not inspectable in this workspace** (Failed to load; only
  date + rerun active — likely needs real campaign traffic and/or is gated) →
  Configure/criteria format is TO_VERIFY. This is the **production-monitor
  counterpart** to Skill B (pre-launch gate); Skill B's judgment criteria are meant
  to seed it (deployment note in Skill B).
- **Settings:** WORKSPACE (Members — Invite/roles, Owner; Company Details; Workspace
  Logs) · ACCESS (**API Key** — X-API-KEY, Regenerate) · BILLING (Billing Plan) ·
  Contact us · Logout. **Report a Bug:** in-app form (Summary, Details, Severity
  Critical/High/Medium/Low, Attachments ≤4MB). Reached from the workspace gear (NOT
  the assistant-level Call settings — see §9).
- **Routing to branch on DATA — CRITICAL (verified live 2026-07-24) `[dashboard]`:**
  a **Logic Router can ONLY follow an Action node**; after an **Agent** node only an
  **LLM Router or End** is offered (Logic Router is greyed). An **LLM Router branches
  on the CONVERSATION, not on a background/pre-call variable** (it cannot gate on a
  variable), and a **prompt-level "if var then end" gate inside an Agent is
  unreliable** (the agent transitions before acting). So to branch DETERMINISTICALLY
  on a variable/pre-call value, use the chain **Agent → LLM-router (single
  pass-through condition) → Action (produces a scalar via jq `… | tostring`) → Logic
  Router (strict equals)** — exactly how the working Rx gate (`get_rx_status` Action →
  `route_rx` Logic Router) does it. Also: a Logic Router's **FALLBACK dropdown may not
  create a *reachable* edge** — Publish surfaces "X not reachable from start"; wire the
  fallback edge manually.
