# D0 — Client Discovery Brief

> The "Monday sitting with the client" artifact. One page, produced **before** the
> flow, consumed by Skill A as its preferred input. Section 1 is a reusable
> **template**; Section 2 is the **filled pharma version**. Every hypothesis here
> must trace to a branch, script line, or campaign setting in the built flow.

---

## Section 1 — Template (reuse for any vertical)

**Client / vertical:**
**Objective (one sentence):**

1. **Funnel & drop-off hypotheses** — where do carts/leads actually die? For each,
   the observable signal and the opener it implies.
   | Drop-off hypothesis | Signal (data field) | Opener it implies |
   |---|---|---|
   | | | |
2. **Segmentation & call-priority scoring** — who gets called first? Define the
   score.
   `priority = f(value, recency, <asset_on_file>, stage_reached)`
3. **Timing decision** — the recovery window and what it means for scheduling.
4. **Channel rationale** — why voice leads; where a follow-up channel helps.
5. **Success preview** — the north-star metric and baselines shown on Friday.

---

## Section 2 — Filled: Pharma Cart Abandonment (India)

**Client / vertical:** Online pharmacy (Rx + OTC), India. PolicyBazaar-scale
outbound ops team, but pharma-regulated.
**Objective:** Recover abandoned pharmacy carts with a compliant voice agent that
converts where it can, routes Rx cases correctly, and never breaks TRAI or
Schedule-H rules.

### 1. Funnel & drop-off hypotheses

| Drop-off hypothesis | Signal (`GET /cart` field) | Opener it implies |
|---|---|---|
| Payment gateway failed at checkout | `abandon_stage = payment_failed` | "Your payment didn't go through — I can send a fresh link right now." |
| Rx-upload friction on a prescription item | `abandon_stage = rx_pending`, item `rx_required:true` | Rx branch: explain requirement, offer upload link / pharmacist callback. |
| Price comparison vs local chemist | `abandon_stage = browsing`, high `cart_value` | Value-first: reminder + free delivery; hold coupon for a stated price objection. |
| Delivery-ETA doubt | `abandon_stage = browsing` | Lead with concrete ETA and slot confirmation. |
| COD unavailability | (not in mock; note as hypothesis) | Offer prepaid link + reassurance; flag for product. |

Each hypothesis maps to a branch or objection script — not a generic pitch.
`abandon_stage=payment_failed` → the payment-recovery opener, **not** "you left
something in your cart."

### 2. Segmentation & call-priority scoring

`priority = cart_value × recency × rx_on_file_bonus × stage_weight`

- High-AOV carts first.
- Abandoned **under 2 hours** ago ranked highest (recovery window, §3).
- `rx_on_file = true` carts are cleaner conversions (no Rx block) → slight bonus.
- `stage = payment_failed` weighted up (closest to purchase).

Top of queue: **high-AOV, abandoned-under-2-hours, payment-stage** carts.

### 3. Timing decision (campaign requirement, not trivia)

Call **inside the recovery window** and inside the compliant calling window.
- Early recovery matters: reminders are conventionally fired **1-2 hours** after
  abandonment because intent decays fast (directional; vendor guidance on cart
  recovery sequences — Klaviyo/Flowium abandoned-cart benchmark posts). *The
  specific "~45% of recoveries within 2 hours" figure could not be cleanly
  sourced — treated as directional and NOT asserted as fact.*
- **Compliance overlay:** restrict scheduling to the TCCCPR commercial window
  (conservative default **10:00-21:00 IST**; verify voice-call specifics — see
  compliance pack §1). This becomes a **campaign scheduling setting**, not a
  suggestion.

### 4. Channel rationale

- **Voice leads:** objection handling, Rx nuance, and real-time confirmation are
  hard to do over text; a live call can recover a failed payment in one turn.
- **WhatsApp follows** (stubbed, [P2]): payment links, Rx-upload links, and
  confirmations — things better tapped than spoken. Handoffs live in the journey
  map; no real message is sent in this build.

### 5. Success preview (shown Friday)

- **North-star:** `recovery_rate = order_confirmed / right_party_confirmed calls`.
- **Baselines for comparison (all directional / vendor-sourced):** ~70% average
  cart abandonment (Baymard, ~70.2%); email-only recovery commonly ~5-10%
  (standard templates lower, ~4-6%); email+SMS programs higher (SMS alone often
  15-40% in vendor data). See `metrics-and-experiments.md` for full sourcing and
  the unit-economics break-even.
- **The Friday line:** "At your AOV and margin, this agent breaks even at X%
  recovery; email alone gets ~6%; here's what our calls actually measured."

> **Traceability:** payment_failed → payment-recovery opener node; rx_pending →
> Rx branch; price objection → coupon node (held, not led); timing → campaign
> schedule window; opt-out → terminal DND path. All five appear in `flow.json`.
