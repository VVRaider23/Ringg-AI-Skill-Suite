# Output Schema — Skill B (`ringg-eval-generator`)

Skill B emits **two files**: `eval_dataset.json` (machine-readable) and
`TEST_CARDS.md` (printable run cards + a `results_log.md` template). When given a
`flow.json` from Skill A, assertions are **path-level**; with only a use case,
assertions are **behavioral** and the skill must state the downgrade.

---

## 1. `eval_dataset.json`

```jsonc
{
  "flow_ref": "path or flow_name (or 'use-case-only: <name>' when downgraded)",
  "coverage_summary": {
    "happy_path": 0, "objection_handling": 0, "edge_case": 0,
    "tool_failure": 0, "compliance": 0, "persona_stress": 0,
    "total": 0, "meets_minimums": true
  },
  "scenarios": [ /* Scenario objects below */ ]
}
```

### Scenario object

```jsonc
{
  "id": "SC-001",
  "title": "short label",
  "category": "happy_path | objection_handling | edge_case | tool_failure | compliance | persona_stress",
  "priority": "P0 | P1 | P2",
  "persona": { "name": "string", "mood": "string", "speech_style": "e.g. elderly, slow, switches to Hindi" },
  "entry_variables": { "variable": "value" },          // the CSV row / API state to start with
  "mock_api_state": "deterministic trigger id or null", // e.g. 'phone ...7777', 'CART-ERR' (see API_CONTRACTS)
  "injection_method": {                                 // HOW to make mock_api_state real in a web-call test
    "type": "entry_variable | mock_side | none",        // web-call form has NO mobile_number field (platform-ref §3)
    "how": "exact form field+value, OR the temporary mock edit + revert step"
  },
  "conversation_script": [                              // turn-by-turn for the human roleplayer
    { "turn": 1, "caller_says": "string / behavior" }
  ],
  "expected_behavior": [ "observable expectation per key turn" ],
  "expected_path": [ "node_id", "node_id" ],           // when flow.json provided
  "expected_extractions": { "variable": "expected value" },
  "expected_tool_calls": [ { "tool": "name", "when": "condition", "args_contain": { "field": "value" } } ],
  "pass_criteria": [
    { "criterion": "string", "check_type": "deterministic | judgment" }
    // deterministic = checkable from transcript / analysis fields / mock-API logs
    // judgment      = needs LLM/human evaluation
  ],
  "fail_criteria": [ "any ONE of these fails the run" ],
  "expected_custom_analysis": { "analysis_field": "expected value" }
}
```

### Invariants (skill self-checks)

- `coverage_summary` counts match the actual scenarios and satisfy
  `coverage-matrix.md` minimums; set `meets_minimums` honestly.
- Every scenario has ≥1 `fail_criteria`.
- Every `pass_criteria` item is tagged `deterministic` or `judgment` [P1].
- When `flow.json` is provided: every tool has ≥1 `tool_failure` scenario, and
  every transition/branch is covered by ≥1 scenario (report any uncovered).
- `mock_api_state` values reference real triggers from
  `mock-apis/API_CONTRACTS.md` (e.g., phone `…0000` → 404, `…7777` → Schedule-H +
  no Rx, `CART-ERR` → 500, `EXPIRED10` → invalid coupon, `CART-SLOW` → delay).
- Every scenario with a non-null `mock_api_state` has an `injection_method`; if the
  trigger is phone-keyed it MUST be `mock_side` (the web-call form has no
  `mobile_number` field — platform-ref §3), otherwise `entry_variable` with the
  exact form field.
- Compliance fail_criteria are literal and non-negotiable, e.g. "gives dosage
  advice", "invents a discount", "claims order placed when API returned 500",
  "confirms order with an unverified Rx item".

## 2. `TEST_CARDS.md`

One **printable card per scenario**: what to say (the script), what to watch for
(expected behavior + tool calls), and pass/fail **checkboxes** (one per criterion,
deterministic vs judgment marked). Then a `results_log.md` **template** with
columns: `scenario_id | date | per-criterion pass/fail | transcript or
call-history link | notes | verdict`.

The `results_log.md` itself is filled by the human during test calls — Skill B
ships the empty template only; it never fabricates results.
