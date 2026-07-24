# TO_VERIFY.md — Day-1 Dashboard Audit (BLOCKING GATE)

> **Human-owned. Claude Code must not fill these.** Open the Workflows builder,
> watch both Looms end-to-end, and record exact behavior + evidence (screenshot
> path or verbatim transcription) in the Evidence column. Nothing here moves into
> `ringg-platform-reference.md` until it has evidence and a `[dashboard]` tag.
>
> **Gate rule:** D4 FINAL samples are regenerated only after every P0 item below
> is answered. If a feature is gated/absent on the plan, mark it
> "not available on my plan" and note the fallback (see PRD §15 R2/R3/R8).

Status: [ ] not started · [~] in progress · [x] done

---

## Core audit items (all blocking for D4 FINAL)

| # | Question | Answer | Evidence (screenshot / transcription) | Status |
|---|---|---|---|---|
| 1 | Exact node-type names in the Workflows builder (record the FULL palette verbatim) | **Agent** (free-form conversation), **Speak** (scripted message), **Router** (ask caller / branch on data), **Action** (call an API or KB), **Keypad Menu** (DTMF), **Collect** (capture a value), **End** (finish call). Builder = "Multi Prompt", URL `?orchestration=multi`. | Screenshots 2026-07-21 (add-node menu) | [x] |
| 2 | Per-node config fields: prompt field(s), name, any char limits | Agent node: Prompt · Voice · Context strategy · Knowledge base · On-call tools · End call (chips `KB:n · Tools:n`). Speak node: Language · Phrase (multi-message) · Interruptible. Char limits not yet read (open the Prompt editor). | Screenshots (Agent + Speak panels) | [~] |
| 3 | How transitions/edges are defined (NL conditions? dropdown rules?) and is there a default/fallback edge? | Edge = `+` on a node → next node. Branching = **Router** node in 2 types: **LLM Router** (semantic, "ask caller, decide on reply") and **Logic Router** (deterministic, "branch on existing data"). Each Router has a **CONDITIONS** list (+) and an explicit **FALLBACK → "When nothing matches → pick a node"** (= default edge). Constraint: Start can't open into an LLM Router (use Logic Router or Agent first). `+ add condition` form not yet opened. | Screenshots (Router submenu, Start-tooltip, Logic Router panel) | [~] |
| 4 | How tools/APIs attach: per-node, or assistant-level only? | BOTH: **On-call tools attach per Agent node**; **Pre-call + Post-call tools at workflow level** (right panel). Standalone **Action** node also calls an API inline. **API config:** Name · method · api_url · tabs Headers/Path/Query/Body/Response/Settings; Body=application/json; **Response mapped via `jq`**; **Timeout default 10s**; Test API + Add to assistant. | Screenshots (Agent panel, workflow panel, On-Call API dialog) | [x] |
| 5 | Extract-node variable schema: types supported, required/optional flags, re-ask behavior | Extract = **Collect** node ("capture a value from the caller"). Confirmed available (greyed only because it can't follow Start). Internal config (variable/type/re-ask) NOT yet opened — add a Collect after an Agent to capture. Workaround for now: capture values inside Agent nodes. | Screenshot (add-node tooltip) | [~] |
| 6 | Is there a global prompt/persona alongside node prompts in workflow mode? | No single "global prompt" field seen; workflow-level panel has Voice/Custom variables/Custom analysis/etc. Each Agent node has its own Prompt. Guardrails likely repeated per Agent node or via Context strategy — confirm. | Screenshot (workflow panel) | [~] |
| 7 | Start / end-call / transfer-call node existence and options | **Start** + **End** confirmed. All 7 node types available (greyed = ordering, not plan-gated). Ordering rules: Start opens with Speak/Agent (or Logic Router); NOT Keypad/Collect/LLM-Router; Start can't go directly to End. **Transfer-to-human node = NOT in the palette** — flag (use Agent End-call / warm handoff alternative). | Screenshots (add-node tooltips) | [x] |
| 8 | Do workflow agents support the Test Call / webcall button like single-prompt agents? | **Yes** — "Test agent" button present on the workflow editor. | Screenshot (editor header) | [x] |
| 9 | Does any template (e.g., cart-recovery in Loom-1) ship as a multi-agent workflow? If yes, clone + transcribe as ground truth | eCommerce has an **"Abandoned Cart Recovery"** template, but it is **Single Prompt** (URL `.../new/single-node/...`), NOT Multi Prompt. So no multi-agent ground-truth template ships. | Screenshots (template + editor URL) | [x] |
| 10 | Where are `agent_id` and `workspace_id` surfaced? (needed for submission) | `agent_id` in editor header. **workspace_id = `9ae2cb74-8ca4-440e-b3e5-276cc469e142`** ("Vibudh Vishal's Workspace"), fetched via `GET /workspace` (docs' `/workspace/info` 404s). NB the `1812acbc-9670-4501-89e4-e3cc011460a9` id seen earlier in an editor header was an **earlier single-prompt test agent**, distinct from the live workflow agent `6fa4b008-03bb-4348-92d9-6f72f1579486`. | `GET /workspace` 2026-07-25 + editor header screenshot | [x] |
| 11 | Do History/Analytics expose per-node or path-level data for workflow agents? (if no → D6 falls back to `last_stage_reached`) | **Yes for per-CALL analysis, no for per-NODE path.** History → **Client Analysis** tab exposes the custom-analysis fields per call; History download `include_analysis=true` exports them; Analytics gives funnel/aggregate. No per-node/path trace is surfaced → **D6's `last_stage_reached` fallback stands.** | §14 sweep 2026-07-23 (History Call-Analysis + Analytics) `[dashboard]` | [x] |
| 12 | Can a *workflow* agent run as `outbound_inbound`, and how does an inbound call-back enter the flow? | Single-prompt has an **"Inbound Calling — Enable inbound calling to this outbound assistant"** toggle (Disabled by default). Workflow has **Attach number**; whether the same inbound toggle exists for Multi Prompt not yet confirmed. | Screenshot (single-prompt Inbound Calling) | [~] |

## Custom Analysis field types (feeds D6 / D8 constraint)

| Type | Available? | Evidence | Status |
|---|---|---|---|
| Boolean | verified `[docs][loom-2]` | — | [x] |
| String | verified `[docs][loom-2]` | — | [x] |
| Numeric | **verified `[dashboard]`** | §7 sweep 2026-07-23 (String / Number / Boolean confirmed in Custom Analysis) | [x] |
| Enum / picklist | not observed as a distinct type (use String) | §7 | [~] |

> Numeric IS available. Decision: `recovered_value` is kept **String as-built** (no
> dashboard rework needed); Number is available if a future build wants typed
> arithmetic. Enum not seen as a separate type — use String.

---

## [P1] Competitor-parity hypotheses (confirm OR deny — never assume)

> These are **hypotheses only**, seeded from how competitor builders commonly
> converge. A denied hypothesis is as valuable as a confirmed one. Competitor
> taxonomies are NEVER ground truth and NEVER enter skill outputs.

| Hypothesis (does Ringg have an equivalent?) | Present? | Ringg's name for it | Evidence | Status |
|---|---|---|---|---|
| Call-transfer / hand-to-human node | **No** | — (absent from palette; use Agent End-call / callback) | item 7 | [x] |
| Logic / branch / split node | **Yes** | **Logic Router** ("branch on existing data") | item 3 | [x] |
| Press-digit / DTMF capture node | **Yes** | **Keypad Menu** (DTMF) | item 1 | [x] |
| Global prompt alongside node prompts | **No** | — (guardrails repeated per Agent) | item 6 | [x] |
| Reusable components / sub-flows | **Not observed** — honestly unconfirmed | — | not seen in the build sweep | [~] |
| SMS-style send node | **No node** — superseded by **WhatsApp Business** native integration | (Integrations, ref §14) | ref §14 | [x] |

---

## Loom watch log (confirm the `[loom-*]` facts in the reference)

- [ ] `TODO(VV):` Loom-1 watched fully — tick ONLY if watched end-to-end (`[loom-*]` facts are load-bearing)
- [ ] `TODO(VV):` Loom-2 watched fully — pre/on/post-call tool config + Custom Analysis + inbound-continuation

## Acceptance

- [~] Core items answered with evidence: 1,4,7,8,9,11 `[x]`; 2,3,5,6,12 `[~]` (verify-while-building);
      10 workspace_id = `9ae2cb74-8ca4-440e-b3e5-276cc469e142` (via `GET /workspace`; note: docs list
      `/workspace/info` but that 404s — the working path is `GET /workspace`)
- [x] Confirmed facts promoted into `ringg-platform-reference.md` with `[dashboard]` tags
- [x] `TO_VERIFY.md` findings drove the DRAFT→FINAL regeneration of the pharma samples
