# D6 — Measurement & Experimentation (Pharma Cart Recovery)

> A flow that "works" is table stakes; a flow you can measure and improve is the
> TPM signal. Skill A's `metrics_instrumentation` block implements this spec per
> flow. All market figures below carry a source and a **directional / vendor-
> sourced** label (Appendix B item 9); none are presented as Ringg data.

## Funnel definition

`call_connected → right_party_confirmed → cart_presented → objection_surfaced → outcome`

`outcome ∈ {order_confirmed, callback_scheduled, rx_blocked, declined, dnd_optout, dropped}`

## Instrumentation (native Custom Analysis fields — no external stack)

Each stage maps to a typed Custom Analysis field (post-call extraction, verified
`[docs][loom-2]`). Types are limited to **Boolean/String** until the audit
confirms numeric (TO_VERIFY analysis-types).

| Field | Type | Measures |
|---|---|---|
| `right_party` | Boolean | right_party_confirmed stage |
| `cart_presented` | Boolean | cart_presented stage |
| `primary_objection` | String | price / trust / timing / already_bought / other |
| `coupon_offered` / `coupon_accepted` | Boolean | offer economics |
| `rx_blocked` | Boolean | Schedule-H compliance guardrail |
| `language_used` | String | english / hindi / hinglish |
| `outcome` | String | terminal outcome |
| `last_stage_reached` | String | fallback if per-node analytics absent (TO_VERIFY 11) |
| `recovered_value` | String* | rupees recovered (*numeric if confirmed, else String) |
| `handled_end_to_end` | Boolean | mirrors Ringg's ~77% headline metric |

Fields export via History download (`include_analysis=true`) → a funnel table is a
pivot away.

## North-star & guardrails

- **North-star:** `recovery_rate = order_confirmed / right_party_confirmed calls`.
- **Guardrails:** opt-out rate; `rx_blocked` handled-correctly rate; average call
  duration vs the max-duration ceiling.
- **Coupon economics:** track **margin-adjusted recovery** — a recovered order at
  10% off is not equal to a full-price recovery.

## Unit economics [P0] — the outcome argument in rupees

- `cost_per_connected_call ≈ Ringg all-in per-minute rate × average call duration`.
  Ringg's public pricing is **~$0.06/min (enterprise) to ~$0.10/min (flexible),
  ~$0.08 all-in** per connected minute (bundles voice+LLM+telephony).
  `[Ringg pricing page — verify current]`
  - Worked example: a 3-minute connected call ≈ **$0.18-0.30** (~₹15-25 at ~₹83/$).
- `break_even_recovery_rate = cost_per_connected_call ÷ (AOV × contribution_margin)`.
  - Worked example: AOV ₹490, contribution margin 25% → margin per recovered order
    ≈ ₹122. At ~₹20/call, break-even recovery ≈ **20/122 ≈ 16% of connected calls**
    convert to cover call cost. (Illustrative — plug in the client's real AOV/margin.)

### Baselines for the Friday comparison (all directional / vendor-sourced)

| Benchmark | Figure | Source |
|---|---|---|
| Average cart abandonment | ~70.2% | Baymard Institute, 50-study meta-analysis [baymard.com/lists/cart-abandonment-rate] |
| Email-only recovery (standard) | ~4-10% (strong ≈5-10%) | Klaviyo / Flowium abandoned-cart benchmarks; Omnisend 2025 conv ~1.5%/email |
| SMS / email+SMS recovery | ~15-40% (SMS higher) | Geysera / CartBoss email-vs-SMS benchmarks |
| Early-recovery timing | reminders conventionally sent 1-2h after abandonment | Klaviyo/Flowium recovery-sequence guidance |

> **Honesty note:** the specific "~45% of recoveries within 2 hours" figure from
> the PRD could not be cleanly sourced; it is NOT asserted here. The defensible
> claim is that intent decays fast, so early calls (first 1-2 hours) matter —
> which is why D0 makes call timing a campaign requirement.

**The Friday line:** "At your AOV and margin, this agent breaks even at ~16%
recovery; email alone typically gets single digits; here's what our calls actually
measured."

## A/B experiment design (proposal + mechanics demo)

- **Arm A (discount-led):** opener includes "…and I can apply ten percent off right
  now."
- **Arm B (value-first, default):** reminder + free delivery; coupon held for a
  stated price objection.
- **Implementation on-platform:** two agent variants (or two campaign lists)
  sharing every node except the offer behavior in `handle_objection`; identical
  analysis fields make arms directly comparable.
- **Decision rule (pre-committed):** at production volume, compare `recovery_rate`
  and **margin-adjusted recovery** after ~200 connected right-party calls per arm.
  For this assignment, run a handful of calls per arm to demonstrate the mechanics
  and **explicitly label results directional, not significant.** Honest statistics
  beat fake certainty.

## Acceptance

- [ ] Analysis fields configured on the live agent (Boolean/String)
- [ ] ≥6 eval calls produce populated fields
- [ ] Write-up includes the resulting funnel table + the A/B design and its
      decision rule (results labeled directional)
