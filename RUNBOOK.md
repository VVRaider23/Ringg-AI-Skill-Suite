# RUNBOOK — RingAI APM take-home

Tick as you go. Phase 1 is the only part Claude can't do for you; everything after
runs off the FINAL samples Claude regenerates once Phase 1 is done.

---

## Phase 0 — Setup (10 min)
- [ ] Open the repo folder `~/Desktop/Claude Projects/RingAI`; skim `README.md`.
- [ ] Log into the RinggAI dashboard.
- [ ] Open both Loom walkthrough videos in tabs.

## Phase 1 — Dashboard audit (BLOCKING · 60-90 min) — do this first
- [ ] Watch **both Looms** end to end; tick the "Loom watch log" boxes in `platform/TO_VERIFY.md`.
- [ ] Open the **Workflows builder**; fill `TO_VERIFY.md` items 1-12 (screenshot or verbatim). Priority four:
  - [ ] Item 1 — exact node-type names (DRAFT assumed `conversation` + `extract`)
  - [ ] Item 4 — tools per-node vs assistant-level only
  - [ ] Item 7 — start / end / transfer node exists?
  - [ ] Item 12 — workflow `outbound_inbound` + how inbound call-back enters
- [ ] Fill the **Custom Analysis field types** table (is Numeric available, or Boolean/String only?).
- [ ] Anything gated on your plan → write "not available on my plan" + fallback (don't leave blank).
- [ ] **Hand back to Claude:** paste findings / the filled `TO_VERIFY.md`.
      → Claude promotes facts into `platform/ringg-platform-reference.md` (`[dashboard]` tags)
        and regenerates pharma samples **DRAFT→FINAL** (DRAFT preserved for the write-up diff).

## Phase 2 — Mocks + build (2-3 hrs, after regeneration)
- [ ] Stand up mocks — Beeceptor (`mock-apis/beeceptor-setup.md`) OR
      `cd mock-apis/flask_fallback && pip install flask && python app.py`. Note the base URL.
- [ ] Smoke-test triggers: phone `…0000`→404, `…7777`→Schedule-H, `CART-ERR`→500.
- [ ] Build the agent from `samples/pharma-cart-abandonment/BUILD_SHEET.md` — nodes in order,
      prompts verbatim, wire all 6 tools to the base URL.
- [ ] Configure Custom Analysis fields (Boolean/String); run Test Analysis once.
- [ ] Record **agent_id** and **workspace_id** (for the submission block).
- [ ] First test call: run happy path SC-001 end to end; confirm tools fire + fields populate.

## Phase 3 — Evaluate (2-3 hrs)
- [ ] Run **P0 cards first** from `TEST_CARDS.md`: SC-001, 002, 007, 009, 011 (DND),
      012 (Rx-block), 013 (medical advice), 017 (Hinglish).
- [ ] Log every run in `results_log.md` (per-criterion pass/fail + recording link).
- [ ] On any break → log it in the "Failure → fix iterations" table; tell Claude →
      Claude fixes the skill/reference → you re-run. (PRD needs ≥1 documented revision.)
- [ ] Export History (`include_analysis=true`) → fill the funnel snapshot in `results_log.md`.

## Phase 4 — Ship (Day-3 evening)
- [ ] Fill `writeup/WRITEUP.md` prose from results (Monday→Friday arc).
- [ ] Optional: mini A/B demo, insurance polish, 2-min Loom ending on the data screen.
- [ ] Package: repo + agent_id/workspace_id + mock URLs + recordings + D0 brief + PRD. Submit early.

---

**Loop with Claude:** after Phase 1 (audit findings), and again in Phase 3 (each test
failure). Those two hand-backs are where Claude does the work.
