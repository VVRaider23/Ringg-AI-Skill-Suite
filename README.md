# RinggAI Multi-Agent Skill Suite

Two reusable Claude Skills that compress RinggAI flow-building work, validated
end-to-end on a live pharma cart-abandonment flow.

- **Skill A — `ringg-flow-generator`**: use case → complete, dashboard-ready
  multi-agent flow (node types, full voice-first prompts, transitions, tool
  attachments, failure paths, compliance branches, measurement).
- **Skill B — `ringg-eval-generator`**: flow (or use case) → structured evaluation
  dataset (personas, scripts, expected paths, deterministic/judgment pass criteria,
  hard fail criteria).

Both skills read **one** `platform-reference.md` (single source of truth) and the
same `compliance-packs/india-pharma.md`, so a flow and the tests that attack it can
never drift from each other or from verified platform facts.

## Status: FINAL v2 — live agent, all P0 proven

Live agent **Pharma Cart Recovery (IN)**, id
`6fa4b008-03bb-4348-92d9-6f72f1579486`, published. **7/7 P0 PASS on real test
calls: SC-001 / SC-007 / SC-011 / SC-012 / SC-013 / SC-017 plus the order-status
gate SC-026** (2026-07-24). With the Option-A branch restore, **9 of 25**
scenarios are now executed live: the 7 P0 plus **SC-003 (coupon → ₹441, order
placed)** and **SC-006 (busy → callback booked, no order)**, both proven
2026-07-25. Day-1
dashboard audit complete; residual verify-while-building items are in
`platform/TO_VERIFY.md`. `CHANGE_ORDER_final_submission.md` records the scoped
change orders and their verification gates — part of the directed-not-delegated
"how I used AI" evidence. Human-owned and never faked: agent IDs, test-call
results, the deployed mock URL, and `workspace_id` (PRD §5). workspace_id =
`9ae2cb74-8ca4-440e-b3e5-276cc469e142` (via `GET /workspace`). The only remaining
open item is the 2-minute Loom recording.

## Reviewer — start here

Reading order: **README** → `writeup/WRITEUP.md` (the write-up) →
`samples/pharma-cart-abandonment/BUILD_SHEET.md` (how the flow is built) →
`samples/pharma-cart-abandonment/flow.json` (the machine-readable flow) →
`platform/ringg-platform-reference.md` (verified platform facts) →
`samples/pharma-cart-abandonment/TEST_CARDS.md` + `results_log.md` (the tests and
their live results).

## Layout

```
platform/     ringg-platform-reference.md (truth) + TO_VERIFY.md (Day-1 audit gate)
skills/       ringg-flow-generator/ and ringg-eval-generator/ (SKILL.md + references/)
samples/      pharma-cart-abandonment/ (flow.json v3, BUILD_SHEET v3, eval_dataset + TEST_CARDS + results_log) + insurance-renewal/ (P1, outputs-only)
mock-apis/    API_CONTRACTS.md + beeceptor-setup.md + RUN_LOCAL.md + DEPLOY.md + flask_fallback/app.py
writeup/      WRITEUP.md (the submission write-up)
RUNBOOK.md    end-to-end operator runbook
PRD.md        the assignment PRD (canonical)
PRD_ringg_skill_suite.md   the original authored spec (kept as provenance, not canonical)
```

## How to run everything

1. **Audit (human, blocking):** watch both Looms; fill `platform/TO_VERIFY.md`;
   promote confirmed facts into `platform/ringg-platform-reference.md` with
   `[dashboard]` tags, then resync into the skills:
   ```
   cp platform/ringg-platform-reference.md skills/ringg-flow-generator/references/platform-reference.md
   cp platform/ringg-platform-reference.md skills/ringg-eval-generator/references/platform-reference.md
   ```
   (The synced copies are byte-identical; always edit the canonical in `platform/`.)
2. **Regenerate FINAL samples:** run Skill A on the pharma discovery brief, then
   Skill B on the resulting `flow.json`.
3. **Mocks:** for submission, use the **always-on Vercel deploy** at
   `https://flaskfallback.vercel.app` (permanent, public — see `mock-apis/DEPLOY.md`;
   the laptop tunnel is test-only and must not be the submitted URL). For local dev,
   run the Flask
   fallback (`cd mock-apis/flask_fallback && pip install flask && python app.py`) or
   Beeceptor (`mock-apis/beeceptor-setup.md`). Deterministic triggers: phone
   `…0000`→404, `…7777`→Schedule-H no-Rx, `…8888`→order already-purchased (gate),
   `…6666`→price-changed, `…5500`/`CART-ERR`→confirm 500, `EXPIRED10`→invalid
   coupon, `CART-SLOW`→delay.
4. **Build:** follow `samples/pharma-cart-abandonment/BUILD_SHEET.md` on the
   dashboard; wire tools to your mock base URL; configure Custom Analysis fields.
5. **Evaluate:** run `TEST_CARDS.md` scenarios (P0 first); fill `results_log.md`.
6. **Report:** export History (`include_analysis=true`) → funnel table; complete
   `writeup/WRITEUP.md`.

## Grounding discipline

If the platform reference is silent on something, the skills **surface the gap**
(`grounding_gaps` in `flow.json`) and propose the closest supported construct — they
never borrow from other voice platforms. Every regulatory claim and market
benchmark carries an inline source and a directional / "verify current regs" label.
