# Ringg APM Take-Home — Write-up

> Skeleton with prompts. Human fills prose from the built agent + `results_log.md`.
> Structured as the hiring post's Monday→Friday client loop. Keep claims sourced;
> keep the honest failure→fix in.

**Candidate:** VV · **Option:** 1 (two Claude Skills) + live validation ·
**Vertical:** Pharma cart abandonment (India)

---

## Monday — Discovery

- The D0 brief (`samples/pharma-cart-abandonment/discovery-brief.md`): where
  pharmacy carts die (payment_failed, rx_pending, price, ETA, COD) and the opener
  each implies.
- Who gets called first and when: `cart_value × recency × rx_on_file × stage`; the
  early-recovery window (call in the first 1-2 hours) as a campaign requirement.
- Why the framing bet: Option 1 + live validation — build the reusable skills AND
  prove them end-to-end, because "it generates a flow" is weaker than "the flow it
  generated passed real test calls."

## Tuesday — Design

- **Shared-reference grounding loop:** both skills read one
  `platform-reference.md`; fix a fact once, both stay grounded. Hard-fail
  grounding: unknown constructs surface as `grounding_gaps`, never invented.
- **Compliance-pack pattern:** `india-pharma.md` is consumed by BOTH skills —
  Skill A builds the Rx branch, Skill B attacks it. Rules and their tests can't
  drift.
- **Key tradeoffs:** dashboard-first vs API-first (workflow APIs aren't public);
  JSON + build-sheet dual output; deterministic mock triggers; assistant-level vs
  node-level tools (pending the D1 finding); treating cart-recovery as commercial
  comms under TRAI (the conservative call).
- The multi-day journey map + the inbound continuation leg (gated).

## Wednesday — Build

- Dashboard build from `BUILD_SHEET.md`; mock wiring (Beeceptor, Flask fallback).
- **The DRAFT→FINAL diff:** what the platform audit (`TO_VERIFY.md`) changed vs
  the pre-audit DRAFT — what the docs didn't tell us. (Attach the diff.)

## Thursday — Live

- Test calls; what broke and what changed — from `results_log.md`.
- **≥1 documented skill revision** (the failure→fix iteration): scenario, root
  cause, exact file change, re-run verdict.

## Friday — Data

- The funnel table from real calls (History export, `include_analysis=true`).
- Per-stage drop-off; unit economics: break-even recovery (~16% worked example)
  vs the single-digit email baseline; `handled_end_to_end` rate.
- The A/B design (discount-led vs value-first) and its pre-committed decision rule;
  results labeled **directional, not significant**.

## Beyond the week

- **Roadmap fit:** Skill A as a template factory for Ringg's announced direction
  toward "complex multi-step voice workflows with less custom engineering"; Skill B
  as its QA gate. (Note: the "marketplace" framing is my inference from Ringg's
  roadmap line, not a literal Ringg claim.)
- **Eval-tooling landscape [P1]:** scenario generation is what Cekura/Coval/Hamming
  sell; deterministic mock-state triggers give Ringg stateful workflow testing
  in-house. (Positioning only — never treated as evidence for platform features.)
- **How I used AI:** this PRD, the verification gates, and the DRAFT→FINAL diff as
  evidence of directed-not-delegated use. (PRD included in the submission folder.)
- **Known limits & next steps:** WhatsApp legs are stubbed; second vertical is
  outputs-only; on-platform A/B at scale is a proposal.

---

## Submission block

- agent_id: `______` · workspace_id: `______`
- mock base URLs: `______`
- repo link: `______`
- sample call recordings: `______`
- D0 brief, this PRD, and a **2-minute Loom** ending on the History/Analytics data
  screen (not the call).
- Submit Day-3 evening — reviewed as submissions arrive.
