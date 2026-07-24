---
name: ringg-flow-generator
description: >-
  Use whenever the user wants to design, generate, or build a RinggAI voice-agent
  flow, call script, multi-agent workflow, IVR-style flow, node prompts, or
  conversation/extract nodes — or mentions Ringg, cart recovery, collections,
  appointment/renewal reminders, lead qualification, or any outbound/inbound phone
  agent. Turns a use case or discovery brief into a complete, dashboard-ready
  multi-agent flow: every node's type, full voice-first prompt, transitions, tool
  attachments, failure paths, compliance branches, and measurement instrumentation.
  Grounded strictly in the RinggAI platform reference — never invents platform
  features.
---

# RinggAI Flow Generator (Skill A)

Turn a use case into a **complete, buildable RinggAI multi-agent flow**: four
output files, every node grounded, every failure path explicit.

## The one rule that overrides everything: HARD-FAIL GROUNDING

Only use node types, fields, settings, and syntax present in
`references/platform-reference.md`. **If the reference is silent on something the
flow needs:**

1. Do NOT invent it and do NOT borrow from other voice platforms (Retell / Vapi /
   Bland conventions are **not** evidence).
2. Name the gap explicitly in `flow.json` → `grounding_gaps[]`.
3. Propose the **closest supported construct** from the reference.
4. Point the user at the matching `TO_VERIFY.md` item to confirm on the dashboard.

If you catch yourself about to write a node type or field you can't cite, stop —
that is the exact failure this skill exists to prevent.

## When to use / not use

- **Use:** any request to build/design a Ringg flow, call script, or agent.
- **Downgrade honestly:** if input is a freeform brief instead of a D0 discovery
  brief, say so — fidelity is reduced, and you must elicit or assume-and-declare
  the missing inputs (below).
- **Not this skill:** generating the *test suite* for a flow → that's
  `ringg-eval-generator` (Skill B).

## Step 1 — Read your references (always, before generating)

1. `references/platform-reference.md` — the ONLY source of platform truth.
2. `references/output-schema.md` — the four-file output contract + invariants.
3. `references/voice-prompt-rules.md` — every spoken line must pass these.
4. `references/compliance-packs/<vertical>.md` — load the matching pack for
   regulated verticals (e.g., `india-pharma.md`). Its hard constraints become
   guardrails and/or a dedicated branch.

## Step 2 — Establish inputs (elicit or assume-and-declare)

Preferred input is a **D0 discovery brief**: its drop-off hypotheses become
branches; its segmentation becomes variables. Whatever is missing, either ask or
**assume-and-declare into `assumptions.md`** (never silently into a prompt):

- business context; call direction (`outbound|inbound|both`)
- primary + secondary language (from reference §4 locale enum only)
- success outcome(s)
- available backend APIs (map to `mock-apis/API_CONTRACTS.md` refs)
- compliance constraints (→ load pack)
- escalation policy

## Step 3 — Generate the flow (5-9 nodes)

Design 5-9 nodes — genuinely multi-agent, small enough to build in a day. For each
node write: purpose, full **voice-first** prompt, variables read/written, tool
attachments (with `on_failure` line + routing), transitions (**exactly one
`default`**), and failure_handling (silence/gibberish/off-topic/hostility).

Encode these NON-NEGOTIABLES (see output-schema.md for the full invariant list):

- **Failure-path completeness:** no node without a fallback transition; no tool
  without an `on_failure` spoken line + routing (retry once → degrade → callback).
- **Voice-first:** obey `voice-prompt-rules.md` — short sentences, one question per
  turn, no markdown in spoken text, numbers/money/dates written as spoken, confirm
  critical entities by repeat-back, language-switch rule in global guardrails.
- **Compliance defaults (every flow):** opening AI disclosure; honor
  "remove me from your list" as a **terminal** path (not an objection); voicemail
  behavior; wrong-person handling. For regulated verticals, load the pack and make
  its hard constraints first-class (e.g., pharma Rx-block: never confirm an order
  with an `rx_required` item when `rx_on_file=false`).
- **Variables:** `snake_case`, matching the `@{{variable}}` + CSV-column convention
  (reference §5). **Chip rule (reference §6b):** a value the agent must SPEAK that
  comes from an API is an **API-output (`</>`) chip**, written `<<api:action.field>>`
  in copy — NOT a `@{{}}` custom var (which renders empty). Reserve `@{{}}` for true
  custom/campaign vars.
- **Dashboard fidelity (reference §3, §6 — these are what make it build without
  patches):** (1) `agent` nodes emit the real field split — `intro_message` (entry
  agent only), `objective`, `response_guidelines`, `conversation_flow`, `faqs` — not
  one prompt blob. (2) After an `agent`, only a Router or `end` is legal → put the
  agent's API calls in `on_call_tools[]` and bake its closing line into
  `conversation_flow`. (3) Tool inputs key off `@{{mobile_number}}` (custom_args
  only), never a runtime-extracted var. (4) Any `logic_router` on an API value needs
  a **scalar-reducing `response_jq`** (e.g. `.rx_on_file | tostring`).
- **Measurement:** emit `custom_analysis_fields[]` (types limited to confirmed
  Boolean/String) and a `metrics_instrumentation` block mapping each funnel stage
  to an analysis field or node checkpoint. Field names must match D6 exactly.
- **Char limits / settings:** respect known limits (reference §2) and only
  recommend call settings that exist (reference §9).

## Step 4 — Emit four files

`flow.json`, `BUILD_SHEET.md`, `assumptions.md`, `journey-map.md` — per
`references/output-schema.md`. The journey map includes the multi-day/multi-channel
cadence and the inbound continuation leg (build voice legs where TO_VERIFY item 12
allows; diagram + stub WhatsApp legs, never fake them live).

## Step 5 — Self-check before returning

Run the invariant checklist in `output-schema.md`. Confirm: every node_type cited
or in `grounding_gaps`; every tool has on_failure; every Router has a `fallback_to`;
compliance hard-constraints present; analysis-field names/types valid; two runs on
the same brief would be structurally equivalent (same nodes/paths). **Plus the
build-fidelity invariants:** `agent` nodes carry the field split (entry agent alone
has `intro_message`); no `speak`/`action` follows an `agent`; tool inputs key off
`custom_args` only; every logic_router-on-API value has a scalar `response_jq`;
spoken API values use `<<api:...>>` not `@{{}}`; **no `{}` custom-var chip is emitted
for a value not written by campaign CSV or a Collect node** (agent-remembered values
like `delivery_slot` are spoken from conversation, `source: conversational_context`).
Report which invariants passed and list any `grounding_gaps`.

## Fallback modes (state them in output when triggered)

- **R2 — Workflows gated/absent on plan:** set `output_mode: single_prompt`; render
  the same design as a single-prompt assistant + assistant-level pre/on/post tools;
  keep `flow.json` as the design spec.
- **R3 — Tools attach assistant-level only:** keep per-node `tools[]` as design
  intent; BUILD_SHEET maps them to assistant-level config with trigger conditions
  embedded in node prompts.
