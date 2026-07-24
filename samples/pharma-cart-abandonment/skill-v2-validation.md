# Skill A v2 — Buildability Validation (patches-per-build → 0)

> **What this is.** After the 2026-07-22/23 live build surfaced real gaps, Skill A
> (`ringg-flow-generator`) and the shared `platform-reference.md` were upgraded, then
> **re-run** on the same pharma brief to regenerate `flow.json` (v2). This note is
> the buildability metric from the skill-evaluation model
> (`ProductBrain/.../Product/skill-evaluation-model.md`, layer 3): *can a human build
> the output without patching?* We measure it as **patches-per-build**, and show each
> live patch is now **pre-baked** into the generated flow.

## The four patches we hit LIVE (v1 output → manual fixes during the build)

| # | What broke live | Root cause | Manual patch we applied on the dashboard |
|---|---|---|---|
| 1 | `route_rx` sent the happy path to the wrong branch | Action `response_jq` was `.rx_on_file` (kept whole/typed object); an empty-ish jq stores a non-scalar → Logic Router `== true/false` never matched → everything fell to Fallback | Set jq to `.rx_on_file \| tostring` → scalar `"true"` |
| 2 | Agent spoke "the amount shown in your cart", not "₹490" | Prompt used a `@{{cart_value}}` **custom-var** chip; the value lives under the **pre-call API output** namespace, so the custom-var chip rendered empty | Deleted the `{}` chip, inserted the `</> Get Cart · cart_value` API-output chip |
| 3 | Tools couldn't bind their inputs | Tool bodies keyed off `@{{cart_id}}` / `@{{delivery_slot}}` — runtime-extracted vars the API param picker does **not** expose (only `custom_args`/`call_data`) | Re-keyed every tool to `@{{mobile_number}}`; mock resolves the rest server-side |
| 4 | "Are you still there?" spliced mid-sentence | Call → Inactivity Duration defaulted to 10s | Set to 20s |

(Plus one mock bug, not a flow patch: null-phone crash — fixed in `app.py`.)

## How v2 pre-bakes each one (so the next builder never hits them)

| # | v2 mechanism in `flow.json` / the skill | Verify |
|---|---|---|
| 1 | `rx_check_action.api.response_jq.rx_on_file = ".rx_on_file \| tostring"`; new **invariant** "every logic_router-on-API value has a scalar `response_jq`" | `rx jq: .rx_on_file \| tostring` ✓ |
| 2 | Spoken API values are `<<api:action.field>>` markers (9 in the flow); BUILD_SHEET expands each into "insert the `</>` API-output chip, not the `{}` custom var (§6b)"; new **invariant** enforces it | `<<api:...>> markers: 9` ✓ |
| 3 | Every tool input keys off `@{{mobile_number}}`; `workflow_settings.input_var_rule` states the picker limit; `custom_variables[].picker_visible` flags which vars are bindable; new **invariant** "tool inputs reference custom_args only" | `tool inputs NOT keyed off custom_args: NONE` ✓ |
| 4 | `call_settings_recommendations.inactivity_duration_sec = 20` with a note citing §9 | present ✓ |

Bonus fidelity v2 also fixes:
- **Agent field split** — all 4 agents emit `objective` / `response_guidelines` /
  `conversation_flow` / `faqs`; only the **entry** agent has `intro_message`
  (matches the dashboard's Agent panel, so BUILD_SHEET maps field-to-field). ✓
- **Agent → Router/End** — API calls sit in each agent's `on_call_tools[]`, closing
  lines live in `conversation_flow` (no illegal Speak/Action after an Agent). ✓

## Invariant self-check (run 2026-07-23, all green)

```
flow.json: VALID JSON
agents with agent_fields: True
only intro has intro_message: ['intro_agent']
tool inputs NOT keyed off custom_args: NONE (all clean)
rx jq: .rx_on_file | tostring
<<api:...>> markers: 9
```

## Buildability verdict

- **v1 (pre-live) → 4 manual dashboard patches** to reach a working, published agent.
- **v2 (post-upgrade) → 0 of those 4 patches needed** — each is now generated
  correctly or explicitly instructed in the BUILD_SHEET.
- Remaining `grounding_gaps[]` are honest platform-verification items (Collect
  internals, numeric analysis type, inbound-continuation toggle, transfer node),
  **not** build blockers.

This is the skill's KPI moving from **4 → 0 patches-per-build** on the one sample we
have hard evidence for (n=1). Scaling this check across ≥3 briefs in CI is the
proposed next step in the skill-evaluation model.
