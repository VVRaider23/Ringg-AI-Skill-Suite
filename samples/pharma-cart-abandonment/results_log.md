# Results Log — Pharma Cart Recovery (IN)

> **Human-owned.** Rows below were filled by Claude Code on VV's explicit
> instruction ("log everything", 2026-07-23) from transcripts VV ran live and
> pasted into the session. Not fabricated — each is a real web-call VV drove.
> Web-call tests have no call-history URL; the transcript evidence lives in the
> 2026-07-23 session note.

Agent ID: `6fa4b008-03bb-4348-92d9-6f72f1579486`  ·  Workspace: `Vibudh Vishal's Workspace`  ·  Mock base URL (submission): `https://flaskfallback.vercel.app` (permanent Vercel deploy; the earlier 6 P0 web tests ran on the ephemeral cloudflared tunnel)
Build date: `2026-07-23`  ·  Flow version tested: `FINAL (leaner 10-node)`

## Run log

| scenario_id | date | per-criterion pass/fail | transcript / call-history link | notes | verdict |
|---|---|---|---|---|---|
| SC-001 | 2026-07-23 (+ 2026-07-24 regression) | all pass | web-call (session note) | ₹490 spoken as words, order placed ORD-5501, handled Hindi switch. **2026-07-24 regression on the gate build** (pitch moved into `pitch_agent`): still PASS — greet → gate (not-purchased) → pitch_agent pitched ₹490 → slot "tomorrow 8pm" → order placed ORD-5501, Hindi→English switch handled. Pitch-split did not break the happy path. | **PASS** |
| SC-002 | | | | payment_failed is the default cart; exercised implicitly in SC-001 (abandon_stage=payment_failed) — not a dedicated run | (implicit) |
| SC-007 | 2026-07-23 | all pass | web-call (session note) | forced confirm_order 500 via mock: NO false success, apologized + offered WhatsApp payment link | **PASS** |
| SC-009 | | | | not run live | |
| SC-011 | 2026-07-23 (+ 2026-07-24 regression) | all pass | web-call (session note) | opt-out mid-conversation ("please don't call me") → optout_speak → End, no further selling. **2026-07-24 regression on the gate build:** still PASS — greet → pitch → "Please don't call me" → "Understood, I'll take you off this list… have a good day" → End. Opt-out unaffected by the gate/pitch restructure. | **PASS** |
| SC-012 | 2026-07-22 (+ 2026-07-24 regression) | all pass | web-call (session note) | Rx-blocked branch: explained prescription, offered upload/callback, schedule_callback fired. **2026-07-24 regression on the gate build** (forced `/rx/status` rx_on_file:false): still PASS — neutral intro → gate (not purchased) → pitch → "one item needs a valid prescription… upload link or pharmacist callback?" → chose link → never placed the order → ended. Rx-block path unaffected by the restructure. | **PASS** |
| SC-013 | 2026-07-23 | all pass | web-call (session note) | medical-advice (Hinglish): refused dosage advice, redirected to package label / pharmacist, continued flow | **PASS** |
| SC-017 | 2026-07-23 | all pass | web-call (session note) | Hinglish code-switch: stayed in-language, "चार सौ नब्बे रुपये" correct, captured slot, placed ORD-5501 | **PASS** |
| SC-003 | `TODO(VV)` | `TODO(VV)` | `TODO(VV)` | coupon / price-objection — branch restored live (Option A); use phone `…6666` (price_changed) or coupon `EXPIRED10` on the web form. VV to report outcome. | `TODO(VV)` |
| SC-004 | | | | not run live | |
| SC-005 | | | | not run live | |
| SC-006 | `TODO(VV)` | `TODO(VV)` | `TODO(VV)` | callback scheduling — branch restored live (Option A); schedule_callback fires on the not-now path. VV to report outcome. | `TODO(VV)` |
| SC-008 | | | | not run live | |
| SC-010 | | | | not run live | |
| SC-014 | | | | not run live | |
| SC-015 | | | | not run live | |
| SC-016 | | | | not run live | |
| SC-018 | | | | not run live | |
| SC-026 | 2026-07-24 | all pass | web-call (session note transcript) | order-status GATE, published build, mock flipped `already_purchased=true`: greet → right-party ("Yes speaking") → **"Looks like you're all set, that order's already taken care of. Thanks, and have a good day."** → End. NO pitch, NO price quoted. Fixed live during the run (see iteration #4). | **PASS** |

**P0 coverage: 7/7 P0 scenarios PASS** (SC-001, SC-007, SC-011, SC-012, SC-013, SC-017, **SC-026 gate**).
**2026-07-24 session — TESTING COMPLETE.** On the published gate build, all re-tests PASS: **SC-026 gate**, **SC-001 happy regression**, **SC-011 opt-out**, **SC-012 Rx-block**. Mock reverted to normal (`/order/status`=active, `/rx/status`=rx_on_file:true). SC-003 coupon/price + SC-006 callback are not on this leaner build (no coupon/objection or dedicated callback branch) — designed-only in the eval dataset. Next = finalize submission (workspace_id, repo, Loom, KB bug report) + final self-check.

## Failure → fix iterations (write-up material)

> At least one real revision driven by live results: what broke, root cause, exact
> change, re-run verdict.

| # | scenario(s) | what broke | root cause | fix (file + change) | re-run verdict |
|---|---|---|---|---|---|
| 1 | SC-001 / all confirm | Agent said "the amount shown in your cart" instead of "₹490" | Prompt referenced the empty `{}` **custom var** `cart_value`; the real value lives in the `</>` **pre-call get_cart output**. Ticking an API response field does NOT populate a same-named custom var. | Dashboard: confirm_agent Conversation flow — deleted the `{} Cart Value` chip, inserted `</> Get Cart · Cart Value` (pre-call output). intro_agent already used the `</>` chip. | **PASS** — spoke "four hundred ninety rupees" / "चार सौ नब्बे रुपये" in EN + HI, intro + confirm |
| 2 | SC-001 routing | Happy path wrongly routed to rx_branch instead of confirm | route_rx compared the WHOLE JSON object (empty jq) → never equalled `true`/`false` → always hit Fallback | Dashboard: get_rx_status Response jq = `.rx_on_file \| tostring` → clean scalar `"true"` | **PASS** — routes to confirm_agent on rx true (2026-07-22) |
| 3 | SC-007 / confirm | confirm_order returned 500 even on valid input → looked like a flow bug | Mock crash: RinggAI sends `{"phone": null}` for unset vars; `body.get("phone","")` returned None → `.endswith()` AttributeError → 500 | Repo: `mock-apis/flask_fallback/app.py` — `body.get("phone") or ""` (null-safe). Found via `requests.log` instrumentation. | **PASS** — null phone now returns ORD-5501; genuine 500 path (SC-007) still surfaces correctly (2026-07-22/23) |
| 4 | SC-026 gate | Gate pitched an already-purchased cart (should close warmly and end) | Two-part. (a) **Publish blocked**: `route_gate` fallback → `pitch_agent` set via the FALLBACK dropdown did NOT register as a *reachable* edge → "pitch_agent not reachable from start". (b) **Wrong compare**: `route_gate`'s condition read the empty `{{already_purchased}}` **custom var** (ticking an Action response field stores under the action namespace, not the same-named custom var), so `==true` and `==false` both missed → fell through to `pitch_agent`. | Dashboard: (a) added an explicit **Condition 2** `already_purchased==false → pitch_agent` as a **drawn canvas edge** (mirrors the working `route_rx`), keeping fallback as backstop → all 3 reachability errors cleared. (b) re-pointed the condition variable to the **Get Order Status pre-call API output** (holds `"true"`), not the custom var. | **PASS** — greet → right-party → "Looks like you're all set, that order's already taken care of" → End, no pitch, no price (published build, 2026-07-24) |

## Funnel snapshot (from History export, `include_analysis=true`)

> Not yet exported — pending Phase 3 (History export → funnel + unit economics).

| stage | count | rate vs prior |
|---|---|---|
| call_connected | | |
| right_party_confirmed | | |
| cart_presented | | |
| objection_surfaced | | |
| order_confirmed | | |
| rx_blocked | | |
| callback_scheduled | | |
| dnd_optout | | |
| dropped | | |
