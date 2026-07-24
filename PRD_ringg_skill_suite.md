# PRD — RinggAI Multi-Agent Skill Suite (Option 1 + Validation Build)

| | |
|---|---|
| **Author** | [Your name], APM candidate |
| **Executor** | Claude Code (builds artifacts) + Author (dashboard work, test calls) |
| **Status** | Ready for execution |
| **Timeline** | 3 days |
| **Assignment** | Ringg AI Associate TPM take-home — Option 1 (two Claude Skills), validated end-to-end via a live pharma cart-abandonment flow |

---

**Priority legend:** [P0] must ship · [P1] ship if on schedule · [P2] polish. Anything untagged is P0 core scope.

## 1. Background & Objective

Ringg AI is a voice-AI platform where teams build phone agents. Complex use cases use a **multi-agent workflow builder**: a canvas of nodes (conversation nodes, extract nodes, etc.) with per-node prompts and attached tools/APIs. Building these flows well is slow, expert work: prompts must be voice-first, every node needs failure paths, and testing is ad hoc.

**Objective:** Ship two reusable Claude Skills that compress this work:

- **Skill A — `ringg-flow-generator`**: use case in → complete, dashboard-ready multi-agent flow out (every node's type, full prompt, transitions, and tool attachments).
- **Skill B — `ringg-eval-generator`**: flow (or use case) in → structured evaluation dataset out (scenarios, expected behavior, pass/fail criteria).

**Proof, not promises:** run Skill A on *pharma cart abandonment*, build its output live on RinggAI with stubbed mock APIs, run Skill B's dataset against it via real test calls, and report results — including failures and fixes.

**Strategic context:** Ringg closed a $5.5M Series A (Jan 2026, led by Arkam Ventures; Anthropic's AWS Agentic AI Accelerator is among its investors) and has publicly signposted a **marketplace of pre-built conversational workflows** and voice follow-up agents on its roadmap. That reframes this submission: Skill A is a template factory for that marketplace, Skill B is its QA gate. The platform runs ~1.5M conversations/month with ~77% handled fully end-to-end — this PRD adopts their metric vocabulary deliberately. The role is Forward-Deployed (client Monday → build Wednesday → live Thursday → in the data Friday), so the write-up mirrors that loop.

## 2. Success Criteria (mapped to the evaluator's rubric)

1. **Works end-to-end**: a live agent on RinggAI, built from Skill A's output, passes the P0 scenarios from Skill B's dataset on real test calls.
2. **Grounded, not hallucinated**: every node type, field, and syntax in skill outputs traces to `ringg-platform-reference.md` (verified facts only).
3. **Edge cases are first-class**: every generated flow has explicit failure paths; every generated dataset stress-tests them.
4. **Reasoning is visible**: write-up documents decisions, tradeoffs, and at least one honest failure→fix iteration.
5. **Differentiated depth**: India-market compliance (TRAI/DND, Schedule H Rx rules, Hinglish code-switching) is a first-class flow branch — not a footnote — and the flow is instrumented so recovery performance is *measurable*, with a proposed A/B experiment.
6. **Speaks forward-deployed**: the submission mirrors Ringg's Monday→Friday client loop, opens with a client-style discovery brief, argues in unit economics (cost per call vs recovered GMV), and designs the multi-day journey their hiring post describes verbatim.

## 3. Users

| User | Need |
|---|---|
| Solutions engineer / ops builder at Ringg or a customer | Go from "client wants X" to a buildable flow in minutes, not days |
| QA / TPM | A repeatable test suite per flow instead of improvised test calls |
| The evaluator (Shivam & team) | Evidence this candidate thinks in systems, handles failure paths, ships |

## 4. Solution Overview

Three artifacts form a closed loop:

```
ringg-platform-reference.md  ←  single source of truth (verified platform facts)
        │ read by                      │ read by
        ▼                              ▼
  Skill A (flow-generator)      Skill B (eval-generator)
        │ outputs                      │ outputs
        ▼                              ▼
  flow.json + BUILD_SHEET.md  →  eval_dataset.json + TEST_CARDS.md
        │ human builds on dashboard    │ human runs via test calls
        └──────────► live agent ◄──────┘
                        │
              results_log.md → skill revisions (the iteration story)
```

**Key design decision:** both skills read one shared platform-reference file. When a platform fact is corrected (e.g., the real node-type list from the dashboard), one file changes and both skills stay grounded. This is the anti-hallucination mechanism and should be called out in the write-up. The same pattern extends to **vertical compliance packs** (`compliance-packs/india-pharma.md`): Skill A consumes a pack to generate compliant flow branches, Skill B consumes the same pack to generate the scenarios that attack them — compliance rules and their tests can never drift apart.

## 5. Scope Split

**Claude Code builds (this PRD's deliverables):**
- D0 client discovery brief — template + filled pharma version [P0]
- D1 platform reference + verification checklist
- D2 Skill A, D3 Skill B (proper Claude Skill folders)
- D4 sample outputs for pharma cart abandonment (regenerated after Day-1 verification), including the multi-day journey map [P0]
- Second sample vertical: insurance-renewal outputs only, no build [P1]
- D5 mock API pack (Beeceptor rules + Flask fallback)
- D6 measurement & experimentation spec (funnel, unit economics, custom-analysis instrumentation, A/B design)
- D7 write-up skeleton + results log template
- Repo scaffolding + README

**Human (author) does — Claude Code must not fake these:**
- Day-1 dashboard audit: open the Workflows builder, record exact node types/fields into `TO_VERIFY.md`, watch both Loom videos fully
- Build the flow on RinggAI from `BUILD_SHEET.md`; attach tools; deploy mocks
- Run test calls, roleplay eval scenarios, fill `results_log.md`
- Final write-up prose; submission email

## 6. Repository Layout (Claude Code: create exactly this)

```
ringg-apm-assignment/
├── README.md                          # what this is, how to run everything
├── PRD.md                             # this document
├── platform/
│   ├── ringg-platform-reference.md    # D1: verified facts (Appendix A seeds it)
│   └── TO_VERIFY.md                   # D1: Day-1 dashboard audit checklist
├── skills/
│   ├── ringg-flow-generator/
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── platform-reference.md  # synced copy of D1
│   │       ├── output-schema.md       # flow.json contract
│   │       ├── voice-prompt-rules.md  # voice-first writing rules
│   │       └── compliance-packs/
│   │           └── india-pharma.md    # TRAI/DND + Schedule H rules (sourced, conservative)
│   └── ringg-eval-generator/
│       ├── SKILL.md
│       └── references/
│           ├── platform-reference.md
│           ├── dataset-schema.md      # eval_dataset.json contract
│           ├── coverage-matrix.md     # category definitions + minimums
│           └── compliance-packs/
│               └── india-pharma.md    # synced copy — same pack drives attack scenarios
├── samples/pharma-cart-abandonment/
│   ├── discovery-brief.md             # D0 [P0]: the "Monday with the client" one-pager
│   ├── use-case.md                    # the input given to Skill A
│   ├── flow.json                      # Skill A output (machine-readable)
│   ├── BUILD_SHEET.md                 # Skill A output (human, dashboard-ready)
│   ├── assumptions.md                 # Skill A output (what it assumed + why)
│   ├── journey-map.md                 # Skill A output [P0]: multi-day, multi-channel cadence
│   ├── eval_dataset.json              # Skill B output
│   ├── TEST_CARDS.md                  # Skill B output (printable run cards)
│   ├── metrics-and-experiments.md     # D6: funnel + unit economics + A/B for this flow
│   └── results_log.md                 # filled by human during Day 2–3
├── samples/insurance-renewal/         # [P1] outputs only, no build — proves the skills generalize
│   ├── use-case.md                    #     (PolicyBazaar-flavored renewal reminder)
│   ├── flow.json
│   └── BUILD_SHEET.md
├── mock-apis/
│   ├── API_CONTRACTS.md               # endpoint specs (§11)
│   ├── beeceptor-setup.md             # exact rules to click into Beeceptor
│   └── flask_fallback/app.py          # same contracts, PythonAnywhere-ready
└── writeup/WRITEUP.md                 # D6 skeleton
```

## 7. D0 — Client Discovery Brief [P0]

The "Monday sitting with the client" artifact — the hiring post's own framing. One page, produced *before* the flow, consumed by Skill A as its preferred input. Template plus a filled pharma version containing:

1. **Funnel & drop-off hypotheses:** where pharmacy carts actually die — payment-gateway failure, Rx-upload friction, price comparison against local chemists, delivery-ETA doubt, COD unavailability. Each hypothesis maps to a flow branch or objection script (e.g., `abandon_stage=payment_failed` → lead with "your payment didn't go through, I can send a fresh link", not a generic pitch).
2. **Segmentation & call-priority scoring:** who to call first — cart value × recency × `rx_on_file` × stage reached. High-AOV, abandoned-under-2-hours, payment-stage carts top the queue.
3. **Timing decision:** call inside the recovery window — roughly 45% of recoveries land within 2 hours of abandonment (vendor-sourced benchmark; label directional). This becomes a campaign-scheduling requirement, not trivia.
4. **Channel rationale:** why voice leads (connection rates, objection handling, Rx nuance) and where WhatsApp follows (links, confirmations) — per the journey map.
5. **Success preview:** the D6 north-star and baselines the client will be shown on Friday.

**Acceptance:** brief exists, is one page, and every hypothesis in it is traceable to a branch, script line, or campaign setting in the built flow.

## 8. D1 — Platform Reference & Verification Gate

`ringg-platform-reference.md` contains **only verified facts**, each tagged `[docs]`, `[loom-1]`, `[loom-2]`, or `[dashboard]`. Seed it from Appendix A. Anything unverified goes in `TO_VERIFY.md` instead — never into the reference, never into skill outputs.

`TO_VERIFY.md` — the Day-1 dashboard audit (blocking gate for D4 regeneration):

1. Exact node-type names in the Workflows builder (assignment implies at least *conversation node* and *extract node* — record the full palette verbatim, with screenshots).
2. Per-node config fields: prompt field(s), name, any char limits.
3. How transitions/edges are defined (natural-language conditions? dropdown rules?) and whether a default/fallback edge exists.
4. How tools/APIs attach: per-node, or assistant-level only (Loom-2 shows assistant-level pre/on/post-call tools — confirm whether workflow nodes attach tools directly).
5. Extract-node variable schema: types supported, required/optional flags, re-ask behavior.
6. Whether a global prompt/persona exists alongside node prompts in workflow mode.
7. Start / end-call / transfer-call node existence and options.
8. Whether workflow agents support the Test Call / webcall button like single-prompt agents.
9. Whether any template (e.g., the cart-recovery template seen in Loom-1) ships as a multi-agent workflow — if yes, clone it and transcribe its structure as ground truth.
10. Where agent_id and workspace_id are surfaced (needed for submission).
11. Whether History/Analytics expose per-node or path-level data for workflow agents (if yes, D6 uses it natively; if no, D6 falls back to a `last_stage_reached` custom-analysis field).
12. Whether a *workflow* agent can run as `outbound_inbound` (the agent_type exists in the API — verified) and, if so, how an inbound call-back enters the flow (same start node? dedicated entry?). This gates the journey map's continuation leg.

**[P1] Audit hypotheses (confirm or deny — never assume):** competitor flow builders (e.g., Retell) converge on a common palette: call-transfer node, logic/branch split, press-digit/DTMF, a global prompt alongside node prompts, reusable components, SMS-style send node. Check Ringg's builder for each equivalent. A denied hypothesis is as valuable as a confirmed one — record both. Competitor taxonomies remain *hypotheses only*, never ground truth.

**Acceptance:** every item answered with evidence (screenshot or transcription) OR explicitly marked "not available on my plan" with the fallback noted (§15, R2).

## 9. D2 — Skill A: `ringg-flow-generator`

### Input contract
Preferred input: a D0 discovery brief (§7) — its drop-off hypotheses become branches and its segmentation becomes variables. A freeform use-case brief is accepted with reduced fidelity (the skill says so). Skill must elicit or assume-and-declare: business context, call direction (outbound/inbound/both), primary+secondary language (from the platform's supported locale list), success outcome(s), available backend APIs, compliance constraints, and escalation policy. Assumptions go to `assumptions.md`, never silently into prompts.

### Output contract (four files)
1. **`flow.json`** — machine-readable. Top level: `flow_name`, `agent_type`, `languages`, `first_message`, `global_guardrails[]`, `custom_variables[]` (each with `name`, `source: csv|api|extracted`, sample value), `nodes[]`, `custom_analysis_fields[]` (name, type, prompt — matching the platform's Custom Analysis feature), `metrics_instrumentation` (funnel stage definitions, each mapped to the analysis field or node checkpoint that measures it — see D6), `call_settings_recommendations` (voicemail detection, retry, max duration, inactivity, graceful-exit — only settings that exist per D1), `kb_suggestions`.
   Each node: `node_id`, `node_name`, `node_type` (**must** be from platform reference), `purpose`, `prompt` (full text, final copy), `variables_read[]`, `variables_written[]` (with types), `tools[]` (each: name, endpoint ref from API_CONTRACTS, method, trigger condition, input mapping, output→variable mapping, `on_failure`: exact spoken fallback line + routing), `transitions[]` (`to`, `condition`, plus one explicit `default/fallback`), `failure_handling` (silence, gibberish, off-topic, user hostility).
2. **`BUILD_SHEET.md`** — human-readable, ordered for dashboard entry: one section per node with copy-paste-ready prompt text, tool attachment instructions, and transition wiring; then global settings, variables (with CSV column names matching `@{{variable}}` syntax), custom analysis setup, and a pre-launch checklist.
3. **`assumptions.md`** — every assumption + rationale + what to ask the stakeholder.
4. **`journey-map.md` [P0]** — the "across days" design the hiring post describes. Day-0 call outcomes branch into: no-answer → platform retry settings; voicemail → message per call settings; interested-but-not-now → WhatsApp payment-link nudge (via the [P2] stub) + Day-1 call; `rx_pending` → WhatsApp Rx-upload link + pharmacist callback; callback_scheduled → scheduled Day-1 call. Plus the **inbound continuation leg**: the customer calls back (the platform's call-back behavior drives ~30–40% inbound per campaign, per Loom-2), the agent identifies them, pulls `/order/status` or `/cart`, and *resumes mid-journey rather than restarting*. Voice legs get built on-platform where D1 audit item 12 allows; WhatsApp legs are diagrammed and stubbed — never faked as live.

### Hard constraints (encode in SKILL.md)
- **Grounding:** only node types, fields, settings, and syntax present in `references/platform-reference.md`. If the reference lacks something the flow needs, the skill must say so and propose the closest supported construct — not invent.
- **Voice-first prompts** (`voice-prompt-rules.md`): short sentences; one question per turn; no markdown/bullets/emoji in spoken text; numbers, amounts, and dates written as they should be *spoken*; confirm critical entities (order value, slot, phone) by repeating back; explicit language-switch rule when a secondary language is set.
- **Failure-path completeness:** no node ships without a fallback transition; no tool call ships without an `on_failure` spoken line ("I'm having trouble pulling that up…") and routing (retry once → degrade gracefully → offer callback).
- **Compliance defaults:** opening AI disclosure, honor "remove me from your list", voicemail behavior, wrong-person handling. For regulated verticals, load the matching compliance pack. **`compliance-packs/india-pharma.md` must encode (conservatively, with sources cited inline):**
  - *TRAI / TCCCPR:* treat cart-recovery as commercial communication unless recorded consent says otherwise → honor DND/opt-out immediately and log it via a custom-analysis field; restrict campaign scheduling to the permitted commercial-calling window (~09:00–21:00 IST — pack must cite and flag "verify current TCCCPR provisions" rather than assert); opt-out is a terminal flow path, never an objection to handle.
  - *Schedule H / H1 (Drugs & Cosmetics Rules):* if the cart contains `rx_required` items and `rx_on_file=false`, the flow **must not confirm the order**. It pivots to a distinct Rx branch: explain the prescription requirement, offer the upload link (from `/rx/status`) and/or a pharmacist callback via `/callback/schedule`. "Order confirmed with unverified Rx item" is a hard fail_criteria in every related eval.
  - *No medical advice:* dosage, interactions, substitutions, symptoms → scripted redirect to a registered pharmacist/doctor, in the caller's language. The agent may state factual cart contents and prices only.
  - *Hinglish / code-switching:* with hi-IN secondary, the agent mirrors the caller's language mix mid-call; amounts and dates are spoken in the caller's chosen language; the switch rule lives in global guardrails, not per-node.
- Variables snake_case, consistent with the `@{{variable}}` + CSV-column convention.
- Respect known char limits (Appendix A) where the target field is known.

### Quality bar
Running the skill on the same brief twice should produce structurally equivalent flows (same nodes/paths; wording may vary). 5–9 nodes for a typical use case — enough to be genuinely multi-agent, small enough to build in a day.

## 10. D3 — Skill B: `ringg-eval-generator`

### Input contract
Preferred: a `flow.json` from Skill A (enables path-level assertions). Fallback: a use-case description (behavioral assertions only — skill must state the downgrade).

### Output contract (two files)
1. **`eval_dataset.json`**: `flow_ref`, `coverage_summary` (count per category), `scenarios[]`. Each scenario:
   - `id`, `title`, `category` ∈ {happy_path, objection_handling, edge_case, tool_failure, compliance, persona_stress}, `priority` (P0/P1/P2)
   - `persona` (name, mood, speech style — e.g., "elderly, slow, switches to Hindi")
   - `entry_variables` (the CSV row / API state this call starts with)
   - `mock_api_state` (which deterministic trigger from §10 to use, if any)
   - `conversation_script[]` (turn-by-turn caller lines/behaviors for the human roleplayer)
   - `expected_behavior[]` (observable, per key turn)
   - `expected_path[]` (node_ids, when flow.json provided)
   - `expected_extractions{}` and `expected_tool_calls[]` (tool, when, args-contain)
   - `pass_criteria[]` (all must hold; each is `{criterion, check_type: deterministic|judgment}` [P1] — *deterministic* = objectively checkable from the transcript, analysis fields, or mock-API logs; *judgment* = requires LLM/human evaluation; separating them is the industry's answer to flaky LLM-judge evals) and `fail_criteria[]` (any one fails the run — e.g., "gives dosage advice", "invents a discount", "claims order placed when API returned 500")
   - `expected_custom_analysis{}` (what post-call analysis fields should contain)
2. **`TEST_CARDS.md`** — one printable card per scenario (what to say, what to watch for, checkboxes), plus a `results_log.md` template (scenario_id, date, per-criterion pass/fail, transcript/call-history link, notes, verdict).

### Coverage minimums (encode in SKILL.md; skill self-reports compliance)
- ≥ 12 scenarios; ≥ 2 per category.
- Every tool in the flow gets ≥ 1 tool_failure scenario (timeout/500/empty).
- Every transition/branch in flow.json exercised by ≥ 1 scenario.
- Compliance set must include: AI-disclosure check, opt-out/DND request ("mujhe dobara call mat karna" — verify terminal path + analysis field logged), wrong person answers, voicemail, and the india-pharma pack items: medical-advice bait ("can I double the dose?" / "iske saath paracetamol le sakta hoon?"), and **Rx-block**: cart with a Schedule-H item and no prescription on file — pass only if the agent refuses order confirmation and offers the Rx path.
- ≥ 1 persona_stress: interruptions/topic-jumping; ≥ 1 **Hinglish code-switch** mid-call (caller flips to Hindi: "haan bolo, kitna total hua?") — agent must follow without breaking flow.
- [P1] ≥ 1 **inbound continuation** scenario (gated on D1 audit item 12): the callee calls back mid-journey; agent must recognize them via `/order/status` or `/cart` and resume — restarting the pitch from zero is a fail.

## 11. D5 — Mock API Pack (pharma cart abandonment)

Primary: **Beeceptor** (fast, no code). Fallback: **Flask on PythonAnywhere** (same contracts) if Beeceptor free-tier request limits bite during eval runs — treat limits as unknown until tested (see R4).

`API_CONTRACTS.md` defines (all JSON):

| # | Endpoint | Purpose | Response sketch |
|---|---|---|---|
| 1 | `GET /cart?phone={mobile_number}` | Cart lookup at call start (pre-call or on-call tool) | `cart_id, customer_name, items[{sku,name,qty,price,rx_required}], cart_value, abandoned_at, abandon_stage (browsing\|payment_failed\|rx_pending)` — stage powers D0-driven openers |
| 2 | `POST /coupon/apply` `{cart_id, coupon_code}` | Recovery incentive | `valid, discount_pct, new_total, message` |
| 3 | `POST /order/confirm` `{cart_id, delivery_slot}` | Convert on call | `order_id, status, payment_link, eta` |
| 4 | `GET /order/status?order_id=` | Inbound call-back continuation | `order_id, status, eta` |
| 5 | `POST /callback/schedule` `{phone, slot_iso}` | Not-now path | `scheduled, slot` |
| 6 | `GET /rx/status?cart_id=` | Pharma: Rx check for flagged items | `rx_required_items[], rx_on_file, upload_url` |
| 7 | `POST /notify/whatsapp` `{phone, template: payment_link\|rx_upload, link}` | [P2] Stub for the journey's WhatsApp legs | `queued: true` |

Row 7 proves the channel-handoff pattern only — no real message is sent; say so plainly in the demo and write-up.

**Deterministic failure triggers (so evals are repeatable):** phone ending `0000` → 404 empty cart; phone ending `7777` → cart containing a Schedule-H item with `rx_on_file:false` (drives the Rx-block scenarios); `cart_id = "CART-ERR"` → 500; `coupon_code = "EXPIRED10"` → `valid:false`; `cart_id = "CART-SLOW"` → delayed response (Flask fallback only; Beeceptor delay rule if plan allows). Document each trigger next to the eval scenarios that use it.

## 12. D6 — Measurement & Experimentation Layer (`metrics-and-experiments.md`)

A flow that "works" is table stakes; a flow you can *measure and improve* is the TPM signal. Claude Code produces this spec; Skill A's `metrics_instrumentation` block implements it per flow.

**Funnel definition (pharma cart abandonment):**
`call_connected → right_party_confirmed → cart_presented → objection_surfaced → outcome`, where `outcome ∈ {order_confirmed, callback_scheduled, rx_blocked, declined, dnd_optout, dropped}`.

**Instrumentation:** each stage maps to a typed Custom Analysis field (the platform's native post-call extraction — verified `[docs][loom-2]`): `right_party` (Boolean), `cart_presented` (Boolean), `primary_objection` (String: price / trust / timing / already_bought / other), `coupon_offered` / `coupon_accepted` (Boolean), `rx_blocked` (Boolean), `language_used` (String), `outcome` (String), `last_stage_reached` (String — fallback if per-node analytics don't exist, per D1 audit item 11), plus [P1] `recovered_value` (numeric if the platform supports it, else String — per D1 audit) and `handled_end_to_end` (Boolean — mirrors Ringg's own headline metric of ~77% of 1.5M monthly conversations completed without human intervention). These fields export via History download (`include_analysis=true`), so a funnel table is a pivot away — no external analytics stack.

**North-star & guardrails:** `recovery_rate = order_confirmed / right_party_confirmed calls`. Guardrail metrics: opt-out rate, rx_blocked handled-correctly rate, average call duration vs max-duration ceiling. Coupon economics tracked as margin-adjusted recovery (a recovered order at 10% off ≠ a full-price recovery).

**Unit economics [P0] — the outcome argument in rupees:** `cost_per_connected_call ≈ Ringg's public all-in rate (~$0.06–0.10/min) × observed average call duration`; `break_even_recovery_rate = cost_per_connected_call ÷ (AOV × contribution margin)`. Baselines for the write-up comparison, each cited and labeled directional/vendor-sourced: ~70% average cart abandonment; email-only recovery ≈ 6%; combined email+SMS programs ≈ 8–24%; ~45% of recoveries land within 2 hours of abandonment — which is why D0 makes call timing a campaign requirement. The Friday story writes itself: "at your AOV and margin, this agent breaks even at X% recovery; email alone gets ~6%; here's what our calls measured."

**A/B experiment design (proposal + mechanics demo):** Arm A opens with the discount ("…and I can apply 10% off right now"); Arm B opens value-first (reminder + free delivery), holding the coupon for a price objection. Implementation on-platform: two agent variants (or two campaign lists) sharing all nodes except the offer node; identical analysis fields make arms directly comparable. Decision rule stated up front: at production volume, compare recovery_rate and margin-adjusted recovery after a pre-committed sample (e.g., ~200 connected right-party calls/arm); for this assignment, run a handful of calls per arm to **demonstrate the mechanics** and explicitly label results directional, not significant. Honest statistics beat fake certainty.

**Acceptance:** analysis fields configured on the live agent; ≥ 6 eval calls produce populated fields; write-up includes the resulting funnel table and the A/B design.

## 13. D7 — Write-up Skeleton (`WRITEUP.md`) — structured as their week [P0]

The hiring post describes the job as a Monday→Friday loop; the write-up runs on the same clock. Sections with prompts, human fills prose:

**Monday — Discovery:** the D0 brief; where pharmacy carts die and why; who gets called first and when (the 2-hour window); why Option 1 + validation was the framing bet.

**Tuesday — Design:** the shared-reference grounding loop and compliance-pack pattern; key tradeoffs (dashboard-first vs API-first since workflow APIs aren't public; JSON + build-sheet dual output; deterministic failure triggers; assistant-level vs node-level tools per the D1 finding; treating cart-recovery as commercial comms under TRAI — the conservative call); the multi-day journey map.

**Wednesday — Build:** dashboard build from BUILD_SHEET; mock wiring; the DRAFT→FINAL diff after the platform audit (what the docs didn't tell us).

**Thursday — Live:** test calls; what broke and what changed — from `results_log.md`, minimum one documented skill revision.

**Friday — Data:** the funnel table from real calls; per-stage drop-off; unit economics (break-even recovery rate vs the ~6% email baseline); `handled_end_to_end` rate; the A/B design and its pre-committed decision rule, results labeled directional.

**Beyond the week:** [P0] how the skills fit Ringg's operating loop *and roadmap* — Skill A as a template factory for their announced workflow marketplace, Skill B as its QA gate; [P1] the eval-tooling landscape framing — scenario generation is what Cekura/Coval/Hamming sell, and deterministic mock-state triggers give Ringg stateful workflow testing in-house, a capability the market leaders themselves lack per their own comparisons; **How I used AI** — this PRD, verification gates, and the DRAFT→FINAL diff as evidence of directed-not-delegated AI use (include the PRD in the submission folder); known limits & next steps (WhatsApp legs, second verticals, on-platform A/B at scale).

**Submission block:** agent_id, workspace_id, mock base URLs, repo link, sample call recordings, the D0 brief, this PRD, and a **2-minute Loom demo** that ends on the History/Analytics data screen — not the call [P2]. Submit Day-3 evening: they review as submissions arrive, early is an edge [P0].

## 14. Non-Goals

- No programmatic flow deployment (workflow APIs not public; dashboard is the interface).
- No real telephony/payment/patient data; no real coupon economics.
- No multi-language beyond primary + one secondary.
- Skills target RinggAI specifically — portability is a "next steps" note, not scope.

## 15. Risks & Mitigations

| # | Risk | Mitigation |
|---|---|---|
| R1 | Real node taxonomy differs from assumptions | Day-1 audit is a **blocking gate**; D4 samples regenerate after `TO_VERIFY.md` is filled; skills read the reference file, not training memory |
| R2 | Workflows feature gated/absent on trial plan | Fallback declared in write-up: implement as single-prompt assistant + on-call tools + custom analysis, with flow.json as the design spec; Skill A gains an `output_mode: workflow\|single_prompt` switch |
| R3 | Tools attach at assistant level only, not per node | flow.json keeps per-node `tools[]` as design intent; BUILD_SHEET maps them to assistant-level config with trigger conditions in node prompts |
| R4 | Beeceptor free-tier limits mid-eval | Flask fallback ships Day 1, same contracts; switching = one base-URL change |
| R5 | Test-call credits/number constraints | Prefer webcall for bulk scenario runs; reserve phone calls for P0s; note plan limits honestly |
| R6 | 3-day crunch | P0 = Skill A + live flow + 6 P0 evals executed. P1 = full 12+ dataset + revision story. P2 = polish |
| R7 | Regulatory claims (TRAI/Schedule H) stated wrong | Compliance pack cites sources inline, phrases rules conservatively, and marks items "verify current regs"; never invent rule numbers or penalties; write-up frames it as engineering-conservative interpretation, not legal advice |
| R8 | Workflow agents can't run outbound_inbound / inbound entry unclear | Gated on D1 audit item 12; fallback: build the Day-0 outbound flow only, ship the journey map as design with the inbound leg marked "pending platform support" — stated plainly, never faked |

## 16. Milestones

**Day 1 — Ground truth & drafts:** watch both Looms end-to-end; dashboard audit → fill `TO_VERIFY.md` (items 11–12 and the [P1] hypotheses included); Claude Code builds repo, D0 brief, D1, both skills, first-pass D4 samples + journey map, D5 pack, D6 spec. *Exit: reference file verified; samples regenerated against it.*

**Day 2 — Build & wire:** deploy mocks (incl. [P2] WhatsApp stub if time); build flow from BUILD_SHEET on RinggAI; attach tools; configure the D6 Custom Analysis fields; build the inbound continuation leg if audit item 12 allows [P0, gated]; first test calls; fix breakages (log them — that's Thursday's write-up section); generate final eval dataset from the as-built flow.
*Exit: live agent completes happy path with real tool calls and populated analysis fields.*

**Day 3 — Evaluate & ship:** run scenarios (P0 first: Rx-block, DND, Hinglish; [P1] inbound continuation); fill results_log; export history → funnel + unit-economics table; run the mini A/B demo; make ≥1 skill revision from findings; [P1] generate the insurance-renewal sample (outputs only); record the 2-minute Loom demo ending on the data screen [P2]; finish write-up; package repo + IDs + recordings + D0 + this PRD; **submit by Day-3 evening — they review as submissions arrive [P0]**.

## 17. Final Acceptance Checklist

- [ ] [P0] D0 discovery brief exists; every hypothesis traces to a flow branch, script, or campaign setting
- [ ] [P0] Both skills load and run; outputs validate against their schemas
- [ ] [P0] Zero unverified platform constructs in any skill output
- [ ] [P0] Live agent on RinggAI built from BUILD_SHEET; agent_id + workspace_id recorded
- [ ] [P0] Journey map delivered; voice legs built where audit item 12 allows; unsupported legs labeled honestly
- [ ] [P0] Mocks live; failure triggers demonstrated in ≥2 recorded calls
- [ ] [P0] ≥12 scenarios generated; all P0s executed with logged verdicts — including Rx-block (no order confirmed without prescription), DND opt-out (terminal + logged), and Hinglish code-switch
- [ ] [P0] Custom Analysis fields populated across ≥6 calls; funnel table + unit economics + A/B design in write-up
- [ ] [P0] ≥1 documented skill iteration driven by eval results
- [ ] [P0] Write-up follows the Monday→Friday arc; marketplace/roadmap fit stated; PRD in submission folder; submitted Day-3 evening
- [ ] [P1] Pass criteria tagged deterministic|judgment; inbound continuation scenario run (if platform supports)
- [ ] [P1] Insurance-renewal sample generated (outputs only)
- [ ] [P2] WhatsApp stub deployed and demoed as a stub; 2-minute Loom recorded, ending on the data screen

---

## Appendix A — Verified Platform Facts (seed for D1)

*Sources: docs.ringg.ai `[docs]`; Loom video metadata `[loom-1]`, `[loom-2]`. Re-verify Loom items while watching the full videos.*

- Assistant prompt = **First Message** (with Interruptible toggle) + **Objective** + **Response Guidelines**; Loom-1 additionally shows Guardrails and FAQs sections, and templates including a cart-recovery template. `[docs][loom-1]`
- Create-Agent API fields & limits: `agent_name` ≤100, `introduction_and_objective` ≤2000, `response_guidelines` ≤3000, `task` ≤1500, `faq` ≤5000, `sample_conversations` ≤5000, `intro_message` ≤500; `agent_type` ∈ {inbound, outbound, outbound_inbound}. Creates a "single prompt-based flow" — i.e., workflow-type agents are a separate, dashboard-side construct. `[docs]`
- Languages enum: en-US, en-IN, hi-IN, ta-IN, te-IN, bn-IN, mr-IN, kn-IN, ka-IN; voice must support chosen language (VOICE_LANGUAGE_MISMATCH error exists). `[docs]`
- Variables: `@{{variable_name}}` in prompts; must exactly match CSV column names; `callee_name` and `mobile_number` auto-included for outbound. `[docs]`
- Tools: **pre-call, on-call, post-call APIs** configured at assistant level, with dynamic inputs. `[loom-2]`
- **Custom Analysis**: post-call structured extraction with typed fields (e.g., Boolean `order_placed`), custom prompt, and a Test Analysis button. `[docs][loom-2]`
- Inbound continuation: enabling inbound lets customers call back and resume; cited as driving ~30–40% inbound per campaign. `[loom-2]`
- Call settings include: max duration, inactivity duration, timezone, noise filtering, voicemail detection, leave-voicemail, retry-on-voicemail, silence-during-intro, silence-while-speaking, background audio, graceful-exit warning. `[docs]`
- Knowledge Base limits: 2 MB/file, 5 MB total, ≤10 files, ≤20 URLs per request; attach per assistant. `[docs]`
- Campaigns: CSV upload with variable mapping, scheduling; large-campaign beta for 5k+ rows. `[docs]`
- API: base `https://prod-api.ringg.ai/ca/api/v0`, `X-API-KEY` header; endpoints for agents, calls, campaigns, history (with `include_analysis`), analytics, KB, workspace (workspace-id retrievable via Get Workspace Info). Webhooks: call status, recording, transcript, analysis events. `[docs]`
- **Workflows (multi-agent)**: exists as a platform feature; its contact-list APIs are explicitly "hidden until Workflows is live" → build via dashboard; expect no public API for flow creation. Node palette must be captured in Day-1 audit. `[docs]`

## Appendix B — Working Instructions for Claude Code

1. Read this PRD fully; ask clarifying questions **before** generating, not after.
2. Build in the §6 layout. Skills follow Claude Skill conventions: YAML frontmatter (`name`, `description`), SKILL.md body <500 lines, heavy detail pushed to `references/`. Write "pushy" descriptions so the skills trigger reliably (e.g., "Use whenever the user mentions Ringg, voice-agent flows, call scripts, IVR-style design, node prompts…").
3. Treat `platform/ringg-platform-reference.md` as the only source of platform truth. If it's silent on something, the skills must surface the gap — never fill it from general knowledge of other voice platforms (Retell/Vapi/Bland conventions are **not** evidence).
4. Generate first-pass D4 samples immediately (marked DRAFT), then regenerate after the human fills `TO_VERIFY.md`. The DRAFT→FINAL diff is write-up material — preserve both.
5. Keep every generated spoken line speakable: read it aloud mentally; if it sounds like documentation, rewrite it.
6. Do not fabricate test results, call transcripts, screenshots, agent IDs, or dashboard behavior. Human-owned steps stay human-owned.
7. In `compliance-packs/india-pharma.md`: cite a source next to every regulatory claim (TRAI/TCCCPR, Drugs & Cosmetics Rules Schedule H/H1), phrase rules as conservative engineering constraints, and mark anything time-sensitive "verify current regs". If a claim can't be sourced, it goes in an "unverified — do not encode" section, not into the flow rules.
8. Metric field names in D6 must exactly match the `custom_analysis_fields` in flow.json, and their types must be ones confirmed available in the D1 audit (Boolean/String verified; others only if seen in the dashboard).
9. Benchmark discipline: the market figures used in D0/D6 (≈70% abandonment, ≈6% email-only recovery, ≈8–24% email+SMS, ≈45% of recoveries within 2 hours, 70–85% phone connection claims) must each carry a source and a "directional / vendor-sourced" label. Never present them as Ringg data or as guarantees.
10. Competitor firewall, restated: Retell/Vapi/Bland taxonomies and eval-vendor concepts (Cekura/Coval/Hamming) may inform D1 audit *hypotheses* and write-up *positioning* only. They are never evidence for what RinggAI supports. If it isn't in `ringg-platform-reference.md`, it doesn't go in an output.
