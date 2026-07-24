# CHANGE ORDER — Final Submission Fixes

**For Claude Code.** Read fully before editing anything. Tasks are tagged **[CC]**
(you execute) or **[VV]** (human-owned — never fake these; leave clear TODO markers
where a VV step gates you). Work in the order listed. After each [CC] task, state
what changed in one line. Do not touch files outside the listed targets.

**Context:** external review found the submission strong but with truth-chain
inconsistencies between WRITEUP.md, BUILD_SHEET.md (v2), flow.json (v3), README.md,
TO_VERIFY.md, and platform-reference.md. The submission's brand is "verified,
never overclaimed" — these fixes make every document agree with reality.

---

## P0-1 — Order-status gate: make truth match claim [CC + VV]

**Problem:** WRITEUP says the gate is "Built live"; flow.json v3 records it as a
*decision to build* (`"status": "BUILD LIVE"`); BUILD_SHEET v2 has no gate nodes;
the session log says the live build is still open.

**Decision (VV, already made): BUILD IT.** Sequence:

1. **[CC]** `mock-apis/flask_fallback/app.py` + `mock-apis/API_CONTRACTS.md`:
   add `GET /order/status?phone=` returning
   `{ "already_purchased": bool, "cart_state": "active|already_purchased|expired|out_of_stock|price_changed" }`.
   Deterministic triggers: phone ending `8888` → `already_purchased: true,
   cart_state: "already_purchased"`; ending `6666` → `false, "price_changed"`;
   default → `false, "active"`. Keep all existing triggers untouched.
2. **[CC]** Regenerate `samples/pharma-cart-abandonment/BUILD_SHEET.md` to **v3**,
   derived from flow.json v3's nodes, preserving the v2 "4 rules" header verbatim.
   New/changed sections: workflow-level pre-call tool `get_order_status`
   (Query `phone` = `[[var: mobile_number]]`; Response jq
   `.already_purchased | tostring → already_purchased` (scalar!), `.cart_state →
   cart_state`); `intro_agent` loses the pitch (greet + right-party only);
   new `route_order_status` **Logic Router** after `intro_agent`
   (`already_purchased equals "true"` → `already_sorted_speak`; `equals "false"` →
   `pitch_agent`; **Fallback → `pitch_agent`** — fail-open, per flow.json: never
   tell a caller their order is placed on an error); new `already_sorted_speak`
   **Speak** ("Looks like you're all set — that order's already taken care of.
   Thanks, and have a good day.") → `end_call`; new `pitch_agent` **Agent**
   carrying the stage-keyed pitch moved out of intro (chips per rule 1), →
   `route_intent`. Verify ordering legality in the sheet: Agent → Router only;
   Speak → End.
3. **[VV]** Dashboard: make those changes, **Publish**, then run TWO calls:
   (a) gate test — real call to your own phone via `POST /calls/individual` from a
   number ending `8888` (real calls make phone-keyed triggers injectable; web-form
   can't set phone), or mock-side force if needed; (b) happy-path regression
   (SC-001) to confirm the pitch split broke nothing. Log both in `results_log.md`
   with a new SC id for the gate.
4. **[CC — gated on step 3]** Update WRITEUP §4 (keep the narrative, now true),
   §6 row → "**Proven live (SC-0xx)**", §7 table add the gate row; ensure
   `eval_dataset.json` contains the already-purchased scenario (add if missing,
   `injection_method: entry_variable-via-real-call | mock_side`); flow.json
   edge-case map `"BUILD LIVE"` → `"LIVE PASS (SC-0xx)"`.

**Fallback only if VV cannot build:** [CC] re-tense WRITEUP §4/§6 to "designed
(v3), building next" and remove every "Built live" claim for the gate. Honesty
over scope.

## P0-2 — README rewrite (evaluator's landing page) [CC]

Replace the **Status** block: FINAL v2 · live agent
`6fa4b008-03bb-4348-92d9-6f72f1579486` · SC-001/007/011/012/013/017 PASS (+ gate
SC once P0-1 lands) · audit complete, residual verify-while-building items listed
in TO_VERIFY. Remove "build pending", "full DRAFT set", "Monday→Friday skeleton".
Fix **Layout**: add `RUNBOOK.md`; one line each disambiguating `PRD.md`
(assignment PRD, canonical) vs `PRD_ringg_skill_suite.md` (original authored
spec — kept as provenance). Add a **"Reviewer start here"** reading order:
README → writeup/WRITEUP.md → samples/.../BUILD_SHEET.md → flow.json →
platform/ringg-platform-reference.md → TEST_CARDS.md + results_log.md. Update
"How to run" step 3 to name the deployed always-on mock URL (placeholder
`{DEPLOYED_BASE}` until P0-4).

## P0-3 — TEST_CARDS ↔ eval_dataset sync [CC]

Re-emit `TEST_CARDS.md` from the current `eval_dataset.json` (25 scenarios; 26 if
P0-1 adds the gate case). Every card carries `injection_method` and the
reload-page reminder. Preserve the existing `results_log.md` entries for executed
scenarios. Verify count parity and state it.

## P0-4 — Always-on mock deploy [VV, CC assists]

**[VV]** Deploy `flask_fallback/app.py` (incl. P0-1 endpoint) to PythonAnywhere;
repoint every dashboard tool's `{BASE}`; one smoke test call. **[CC]** Add a short
"Always-on deploy (PythonAnywhere)" subsection to `mock-apis/beeceptor-setup.md`
(or a new `DEPLOY.md`): upload app.py, WSGI config, verify with curl, note that
the laptop-tunnel setup is test-only and MUST NOT be the submitted URL. Replace
`{DEPLOYED_BASE}` placeholders in README + WRITEUP submission block once VV
supplies the URL.

## P0-5 — workspace_id [VV]

`curl -H "X-API-KEY: <key>" https://prod-api.ringg.ai/ca/api/v0/workspace/info` →
paste the id into WRITEUP submission block and TO_VERIFY item 10 (tick with
evidence). [CC] leave a clearly marked `TODO(VV): workspace_id` until supplied.

---

## P1-6 — Number-type reconciliation [CC]

platform-reference §7 confirms **String, Number, Boolean `[dashboard]`**. Align
downstream: TO_VERIFY analysis-types table → Numeric ✔ verified `[dashboard]`
(evidence: §7 sweep 2026-07-23); flow.json → delete the "Numeric unverified"
grounding_gap; `recovered_value` prompt note → "String kept as-built; Number type
is available (platform-ref §7)". BUILD_SHEET A.3 note likewise. Decision: keep the
field String — no dashboard rework.

## P1-7 — delivery_slot chip contradicts §6b [CC + VV]

§6b: `{}` chips hold only campaign vars or **Collect**-written vars. An
"agent_captured" `{}` chip likely renders empty (the live pass worked from
conversational context, not the chip). **[CC]** BUILD_SHEET confirm_agent
Conversation flow: remove `[[var: delivery_slot]]`; rewrite the repeat-back as an
instruction ("repeat back the delivery slot they chose, in words, then the total
…"). flow.json `delivery_slot` entry: `source: "conversational_context"` + note
"never insert as a {} chip (renders empty per §6b)". Add a Skill A invariant in
`output-schema.md` + SKILL.md self-check: *never emit a `{}` chip for a value not
written by campaign CSV or a Collect node.* **[VV]** delete the chip from the live
confirm_agent prompt if present (1 minute, before the P0-1 regression call).

## P1-8 — TO_VERIFY hygiene [CC + VV]

**[CC]** Fill the [P1] hypotheses table from evidence already on file: transfer
node → **absent** (item 7); logic split → **Logic Router** (item 3); DTMF →
**Keypad Menu** (item 1); global prompt → **No** (item 6); SMS node → **absent;
superseded by WhatsApp Business native integration** (ref §14); reusable
components → **not observed — honestly unconfirmed**. Close item 11 with §14
evidence (History → Client Analysis tab; `include_analysis` export) and note D6's
`last_stage_reached` fallback stands. Item 12 stays `[~]` honestly. Tick the
acceptance boxes that are now true. **[VV]** Loom watch log: tick ONLY if actually
watched end-to-end; otherwise watch tonight — `[loom-*]` facts are load-bearing.

## P1-9 — Marketplace citation upgrade [CC]

platform-reference §13: replace "the candidate's inference" with the accurate,
stronger sourcing — YourStory's Jan-2026 funding coverage explicitly listed "a
marketplace for pre-built conversational workflows" among planned launches. Tag
`[press: YourStory, Jan 2026 — directional]`. Mirror the wording in WRITEUP §11.

## P1-10 — WRITEUP surgical edits [CC]

(a) Add to §7: "**6 of 25** scenarios executed live — all P0 safety/outcome
cases; the remaining 19 ship as runnable cards (TEST_CARDS.md)." Adjust counts if
P0-1 adds the gate scenario. (b) Trim the glossary to three entries: the two
skills + "the proving ground". (c) Add the naming-map line: "the assignment's
'extract node' is Ringg's **Collect** node; this flow deliberately captures values
in-agent because Collect's internals are unverified — logged as a grounding gap."
(d) Add the web-test sentence: "the web test form exposes no phone field, so the
mocks are keyed to `phone=mobile_number` and phone-keyed failures were forced
mock-side; on real calls the triggers inject naturally." (e) Add a short "how
this maps to your week" paragraph in §11: Monday = discovery brief · Wednesday =
build sheet on the dashboard · Thursday = test calls, four fixes · Friday =
funnel + break-even. (f) §10: soften "routinely clears" → sourced/directional
("voice programs report recovery well above this bar — vendor-sourced,
directional"), and label the email baseline "~6%, industry-reported,
directional". (g) §10: "17% of the carts you call" → "17% of **connected
right-party calls**". (h) Submission block: fields for workspace_id,
`{DEPLOYED_BASE}`, repo, Loom link — keep TODO markers until VV supplies.

---

## P2 — polish [CC unless noted]

- **P2-11** platform-reference §3 palette table: add the 8th observed type —
  **Widget** ("show a widget to the caller"), noted as observed in the
  build-session sweep; keeps the table consistent with the build-session list.
- **P2-12** Both wrap Speak phrases → short bilingual line, e.g. "Thanks for your
  time — dhanyavaad! You'll get what we agreed shortly. Goodbye." (flow.json +
  BUILD_SHEET). **[VV]** mirror the phrase on the dashboard.
- **P2-13** **[VV]** File the KB docs discrepancy (docs: 2MB/file, 5MB total vs
  live builder: 20MB/file) via the in-app **Report a Bug** form, severity Low.
  **[CC]** then add one WRITEUP line ("found and reported a docs-vs-product
  discrepancy while building") and a "reported <date>" note at the §10 KB
  discrepancy in platform-reference.
- **P2-14** **[VV]** Loom (2 min): open on one REAL +91 call (happy path or the
  gate catching an already-purchased cart), end on History → Client Analysis /
  Analytics. No [CC] action.

---

## Final self-check before handing back [CC]

1. Grep-level consistency: no remaining "Built live" for anything not in
   results_log; no "DRAFT", "build pending", or "skeleton" in README; TEST_CARDS
   count == eval_dataset count; every `{}` chip in BUILD_SHEET is campaign- or
   Collect-sourced; no "Numeric unverified" anywhere.
2. The three docs agree on the node count and node names: flow.json v3 ==
   BUILD_SHEET v3 == WRITEUP §4 narrative.
3. List every remaining `TODO(VV):` marker so the human has a single punch list:
   workspace_id · deployed mock URL · repo link · Loom link · gate test-call SC
   id · Loom-watch ticks · bug-report date.
4. Do not fabricate any SC result, URL, id, or date. If a VV input is missing,
   the TODO stays visible.

## Ship rule

They review submissions as they arrive and are hiring two people. When the P0s
are green and the TODO list is down to links, **submit** — a shipped 95% beats a
polished tomorrow.
