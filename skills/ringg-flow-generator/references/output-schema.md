# Output Schema — Skill A (`ringg-flow-generator`)

Skill A emits **four files**. `flow.json` is the machine-readable contract below;
the other three are human-facing. Every `node_type`, field, setting, and syntax
used MUST exist in `platform-reference.md`. If the reference lacks something the
flow needs, the skill **surfaces the gap and proposes the closest supported
construct** — it never invents (hard-fail grounding).

---

## 1. `flow.json`

### Real RinggAI node model (Day-1 audit — use these exact `node_type` values)

| `node_type` | Ringg node | Use for |
|---|---|---|
| `start` | Start | flow entry (one per flow) |
| `agent` | Agent | free-form conversation; holds **on-call tools**, KB, End-call |
| `speak` | Speak | a scripted line (Language + Phrase + Interruptible); `@` variables |
| `llm_router` | Router → LLM Router | branch semantically from the conversation |
| `logic_router` | Router → Logic Router | branch on data/variables; has CONDITIONS + FALLBACK |
| `action` | Action | call an API/KB inline (or attach the API as an Agent on-call tool) |
| `collect` | Collect | capture a value from the caller (extract) |
| `keypad_menu` | Keypad Menu | DTMF branch |
| `end` | End | finish the call |

Rules baked into this model:
- **Branching is a Router node, not a per-node condition.** Represent each decision
  as an `llm_router` (semantic) or `logic_router` (data). Every Router carries a
  `fallback_to` (the "when nothing matches → pick a node" edge) — that replaces the
  old per-node `default` transition.
- **Start cannot open directly into an LLM Router** — put an `agent` or
  `logic_router` first.
- **API calls** are either an `action` node or an Agent's `on_call_tools[]`. Each
  carries: `name`, `method`, `api_url`, `headers[]`/`path[]`/`query[]`/`body{}`,
  `response_jq` (jq expression → variable), `timeout_sec` (default 10).
- `agent` nodes hold `on_call_tools[]`; `speak` nodes hold `phrase` + `language` +
  `interruptible`; routers hold `conditions[]` + `fallback_to`.
- **After an `agent` node only a Router or `end` is legal** (Speak/Action greyed —
  reference §3). So a conversational agent that must call an API carries it as an
  `on_call_tools[]` entry, and its **closing line lives in
  `agent_fields.conversation_flow`** — never a following `speak`/`action` node.
- **Tool inputs key off `custom_args` (`mobile_number`, `callee_name`) or
  `call_data` only** — the API param picker does not expose runtime-extracted vars
  (reference §6). Never chain a captured `cart_id` into a later call's body; key it
  off `mobile_number`.
- **A `logic_router` comparing an API-extracted value needs a SCALAR:** set the
  source Action's `response_jq` to reduce to one (e.g. `.rx_on_file | tostring`); an
  empty jq stores the whole JSON object and every branch silently falls to
  `fallback_to` (reference §6).
- **Spoken values that come from an API must render as the API-output (`</>`) chip,
  not a `{}` custom var** (reference §6b). In `flow.json` prompt/`agent_fields` copy,
  write such a value as the placeholder **`<<api:action_id.field>>`** (NOT `@{{}}`);
  the BUILD_SHEET expands it into the exact "insert the `</>` chip" clicks.
  `@{{custom_var}}` stays reserved for true custom/campaign variables.

```jsonc
{
  "flow_name": "string",
  "agent_type": "outbound | inbound | outbound_inbound",   // from reference §1
  "languages": { "primary": "en-IN", "secondary": "hi-IN | null" }, // reference §4
  "first_message": "string (voice-first, ≤500 chars — reference §2 intro_message)",
  "global_guardrails": [ "string" ],       // AI disclosure, opt-out, lang-switch, no-medical-advice
  "custom_variables": [
    { "name": "snake_case", "source": "csv | api | extracted", "type": "String|Boolean|...",
      "sample": "value" }                  // csv names must match @{{name}} + CSV columns (reference §5)
  ],
  "nodes": [ /* see Node below; 5-9 for a typical use case */ ],
  "custom_analysis_fields": [
    { "name": "snake_case", "type": "Boolean | String", "prompt": "extraction instruction" }
    // types limited to those confirmed in reference §7 / TO_VERIFY
  ],
  "metrics_instrumentation": {
    "funnel_stages": [
      { "stage": "string", "measured_by": "analysis_field_name | node_checkpoint" }
    ]
  },
  "call_settings_recommendations": {
    // ONLY settings that exist in reference §9
    "voicemail_detection": true,
    "leave_voicemail": true,
    "retry_on_voicemail": { "max_retries": 2 },
    "max_call_duration_sec": 300,
    "inactivity_duration_sec": 15,
    "graceful_exit_warning": true
  },
  "kb_suggestions": [ "string" ],          // per reference §10 limits
  "output_mode": "workflow | single_prompt", // R2 fallback switch; default workflow
  "grounding_gaps": [
    { "needed": "string", "reference_status": "absent | unverified",
      "closest_supported": "string", "action": "verify in TO_VERIFY item N" }
  ]
}
```

### Node object

```jsonc
{
  "node_id": "snake_case_unique",
  "node_name": "Human label",
  "node_type": "start|agent|speak|llm_router|logic_router|action|collect|keypad_menu|end (real palette, reference §3)",
  "purpose": "one line",
  // `prompt` = spoken copy for SPEAK nodes + router condition text. For
  // node_type=agent use `agent_fields` instead (maps 1:1 to the dashboard Agent
  // panel). Any spoken value sourced from an API is written as <<api:action_id.field>>
  // (expanded by BUILD_SHEET into a </> API-output chip — reference §6b), never @{{}}.
  "prompt": "full final spoken copy (speak / router) — passes voice-prompt-rules.md",
  "agent_fields": {                          // REQUIRED when node_type=agent (omit otherwise)
    "intro_message": "entry agent ONLY (first after start); omit for downstream agents — reference §3",
    "objective": "what this agent must achieve",
    "response_guidelines": "voice-first style + this agent's guardrails",
    "conversation_flow": "step-by-step spoken script INCLUDING the closing line",
    "faqs": "optional Q/A pairs (or omit)"
  },
  "variables_read": [ "name" ],
  "variables_written": [ { "name": "snake_case", "type": "String|Boolean|..." } ],
  "tools": [
    {
      "name": "string",
      "endpoint_ref": "API_CONTRACTS #n",   // ties to mock-apis/API_CONTRACTS.md
      "method": "GET | POST",
      "trigger_condition": "when to call it",
      "input_mapping": { "api_field": "@{{variable}}" },
      "output_mapping": { "response_field": "variable_written" },
      "on_failure": { "spoken_line": "cover line", "routing": "retry_once|degrade|callback|to:node_id" }
    }
  ],
  "transitions": [
    { "to": "node_id", "condition": "natural-language or rule" },
    { "to": "node_id", "condition": "default", "default": true }   // EXACTLY one default per node
  ],
  "failure_handling": {
    "silence": "action", "gibberish": "action", "off_topic": "action", "hostility": "action"
  }
}
```

### Structural invariants (skill self-checks before emitting)

- Every node has **exactly one** `default: true` transition (fallback completeness).
- Every tool has a non-empty `on_failure.spoken_line` **and** `routing`.
- Every `node_type` appears in the platform reference (or is listed in
  `grounding_gaps` with `closest_supported`).
- Every variable name is `snake_case` and, if `source: csv`, is echoed in the
  BUILD_SHEET's CSV column list.
- Every `custom_analysis_fields[].type` is a confirmed type (Boolean/String until
  audit confirms more).
- For a regulated vertical, the matching compliance pack's hard constraints appear
  as guardrails and/or a dedicated branch (e.g., Rx branch).
- Every `agent` node carries `agent_fields` (not a bare `prompt`); exactly the
  **entry** agent has `intro_message`, downstream agents omit it (reference §3).
- **No `speak`/`action`/`collect` node directly follows an `agent`** — only a router
  or `end` (reference §3). An agent's API calls are in its `on_call_tools[]`.
- Every `tools[].input_mapping` value references only a `custom_args` /`call_data`
  variable (typically `@{{mobile_number}}`), never a runtime-extracted var
  (reference §6).
- Every `logic_router` condition on an API-extracted value has a **scalar-reducing
  `response_jq`** on its source `action` (reference §6).
- Every spoken API-sourced value is written `<<api:action_id.field>>`, never
  `@{{}}` (reference §6b).
- **Never emit a `{}` custom-var chip (`@{{name}}`) for a value NOT written by
  campaign CSV or a Collect node** — it renders empty (reference §6b). API values use
  `<<api:...>>`; agent-remembered values (e.g. a spoken delivery slot) are spoken from
  conversation memory, never chipped. Mark such vars `source: conversational_context`.

---

## 2. `BUILD_SHEET.md` (human, **click-level**, dashboard-entry order)

Written so a builder reproduces the flow **without patching** (the buildability
metric). One section per node, in build order. Each section is explicit about which
field/tab/picker to use — not just "paste the prompt":

- **Node header:** "Add node → <palette name>" (Agent / Speak / Router→LLM|Logic /
  Action / Collect / Keypad / End), then rename.
- **Agent nodes:** paste into the **four/five real fields separately** —
  **Intro Message** (entry agent only), **Objective**, **Response Guidelines**,
  **Conversation flow**, **FAQs** — never one blob. For each `<<api:action.field>>`
  marker in the copy, give the exact insert: *"type `@` → PRE-CALL / ACTION API
  SETTINGS → `<Api Name>` → drill `>` → `<field>` (the `</>` chip). Do NOT pick the
  `{}` custom var of the same name — it renders empty (reference §6b)."*
- **On-call tool (on an Agent):** On-call tools → Add new tool → API → set Name,
  method, `api_url`; **Body** row keys off `@{{mobile_number}}` (custom_args only);
  **Response** tab → Test API → tick fields → set the **jq** (give the exact
  expression, e.g. `.rx_on_file | tostring`) → Add to assistant. Include the
  `on_failure` spoken line and where it routes.
- **Logic Router:** for each condition give **variable + operator + value** (state
  that the variable is the source Action's extracted var, reduced by jq to a
  scalar), then the target node; then the explicit **Fallback → pick a node**.
- **LLM Router:** each natural-language condition ("When the caller…") → target node.
- **Transition wiring:** which handle connects to which node.

Then: **global settings** (Voice + primary/secondary language; note
`VOICE_LANGUAGE_MISMATCH` if unset), full **variable list with CSV column names**,
**pre-call/post-call tool** setup (workflow-level), **Custom Analysis** fields,
**Call settings** (incl. **Inactivity Duration 15-20s**, reference §9), KB
suggestions, and a **pre-launch checklist** (Publish; reload page before each web
test; web-call form has no `mobile_number` field so trigger any failure cases
mock-side — reference §3). If `output_mode: single_prompt` (R2 fallback), map nodes
to a single-prompt assistant + assistant-level pre/on/post tools with trigger
conditions embedded in the prompt.

## 3. `assumptions.md`

Every assumption + rationale + the exact question to ask the stakeholder. Nothing
assumed silently enters a prompt.

## 4. `journey-map.md` [P0]

Day-0 outcomes branch across days/channels (retry, voicemail, WhatsApp nudge,
Rx-upload link, scheduled callback) plus the **inbound continuation leg** (customer
calls back → identify → pull `/order/status` or `/cart` → resume mid-journey, not
restart). Voice legs are built on-platform where TO_VERIFY item 12 allows; WhatsApp
legs are diagrammed and **stubbed**, never faked as live.
